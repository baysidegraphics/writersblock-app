"""Podcast Stage 4 presentation over the existing structured integrity/approval workflow."""
from html import escape

class ReviewUI:
    def __init__(self,ui,report_html=None):self.ui=ui;self.report_html=report_html
    def __getattr__(self,name):return getattr(self.ui,name)
    def header(self,*args,**kwargs):return None
    def radio(self,label,*args,**kwargs):
        if str(label)=='After editorial approval and save:':kwargs['format_func']=lambda value:str(value).replace('â€”','—')
        return self.ui.radio(label,*args,**kwargs)
    def caption(self,body,*args,**kwargs):
        if str(body).startswith(('Episodes contain','Podcast recording script','Structure checks use every planned')):return None
        return self.ui.caption(body,*args,**kwargs)

    def button(self,label,*args,**kwargs):
        if label=='Approve And Save Editorial Review':return False
        return self.ui.button(label,*args,**kwargs)
    def markdown(self,body,*args,**kwargs):
        if 'Working Manuscript Word Count:' in str(body) or 'wbs-format-publication-page' in str(body):return None
        report=self.ui.session_state.get('project_integrity_report')
        if report and str(body)==str(report):
            from core.integrity_review import status
            self.ui.markdown('<div class="wbs-podcast-working-heading">Project Integrity Review: '+status(report)+'</div>',unsafe_allow_html=True)
            return self.ui.markdown(self.report_html(report),unsafe_allow_html=True)
        return self.ui.markdown(body,*args,**kwargs)


def save_approval(context):
    from core.structure_ui import widget_key
    from core.manuscript_structure import canonical_plan,unit_plan,pending_edits,commit
    from core.integrity_review import ready
    s=context['st'].session_state
    if not all(s.get(widget_key(s,name)) for name in ('accept_title','accept_text','accept_integrity')):
        context['st'].warning('Complete all three author confirmations before saving editorial approval.');return False
    if not ready(s,required=True):
        context['st'].warning('Run and save a passing Integrity Report for the current manuscript before approval.');return False
    if pending_edits(s):
        context['st'].warning('Save manuscript edits in Stage 3 and rerun Integrity before approval.');return False
    try:commit(context,canonical_plan(s,unit_plan(s),complete=True),accept=True)
    except (ValueError,RuntimeError) as exc:context['st'].error(str(exc));return False
    context['st'].success('Editorial approval saved.');return True


def manuscript(context):
    from core.manuscript_structure import unit_plan,blocks,canonical_plan,commit
    from core.structure_ui import widget_key
    from .scene_workspace import editor_key,buffers_key
    from copy import deepcopy
    st=context['st'];s=st.session_state;rows=unit_plan(s);scripts=blocks(s)
    with st.container(key='wbs_podcast_editorial_manuscript',border=False):
        st.markdown('<div class="wbs-podcast-working-heading">Complete Manuscript — Review &amp; Correct</div>',unsafe_allow_html=True)
        for row in rows:
            n=row['unit_id'];key=editor_key(s,n)
            if key not in s:s[key]=(s.get(buffers_key(s)) or {}).get(n,scripts.get(n,''))
            text=st.text_area('Episode '+str(row['group_number'])+' · Segment '+str(row['unit_number'])+' — '+row['title'],key=key,height=200)
            buf=deepcopy(s.get(buffers_key(s)) or {});buf[n]=text;s[buffers_key(s)]=buf
        if st.button('Save Manuscript Corrections',key='podcast_stage4_manuscript_save',type='primary'):
            from core.save_continue import save,MODES
            try:
                if not save(context,'editorial_review',MODES[0]):return
            except (ValueError,RuntimeError) as exc:st.error(str(exc))
            else:st.success('Manuscript corrections saved. Run Integrity Review for the corrected script.');st.rerun()
        st.caption('Save corrections once, then run Integrity Review before approving the final script.')


def run(namespace):
    from core.workflow_runtime import format_context
    context=format_context('podcast_script',namespace);st=context['st'];s=st.session_state
    context['project_integrity_review_applies']=lambda:True
    if s.get('show_saved_version_manager'):
        from core.saved_version_manager import render
        return render(context)
    from core.shared_presentation import render as shared
    from core.format_presentation import render_style
    from core.structure_ui import project_header,_review
    from .presentation import banner,title,install,rename,integrity_html
    shared(st);render_style(st);install(st);project_header(context,show=False)
    from quill.modular_context import prepare
    prepare(s,context.get('_wbs_display_revision'))
    with st.container(key='wbs_format_visual_surface',border=False):
        main,quill=st.columns([2.65,1.15],gap='large')
        with main,st.container(key='wbs_podcast_stage4'):
            banner(st,4);rename(context)
            manuscript(context)
            with st.container(key='wbs_podcast_review_panel',border=False):
                review=dict(context);review['st']=ReviewUI(st,integrity_html)
                _review(review)
            from core.stage_navigation import review_destination
            review_destination(context)
            from core.save_continue import clean,requirements,continue_stage
            with st.container(key='wbs_podcast_navigation',border=False):
                with st.container(key='wbs_podcast_nav_row',horizontal=True,gap='small'):
                    clicked=st.button('SAVE',type='primary',key='podcast_stage4_save')
                    go=st.button('Continue to Next Stage',key='podcast_stage4_continue',disabled=not(clean(context,'editorial_review') and requirements(context,'editorial_review')))
                if clicked and save_approval(context):st.rerun()
                if go:continue_stage(context,'editorial_review')
        with quill:
            from .presentation import coach
            coach(context)


CHECKBOX_CSS=''  # The master stylesheet supplies checkbox presentation.
