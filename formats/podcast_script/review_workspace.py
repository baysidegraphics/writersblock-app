"""Podcast Stage 4 presentation over the existing structured integrity/approval workflow."""
from html import escape

class ReviewUI:
    def __init__(self,ui):self.ui=ui
    def __getattr__(self,name):return getattr(self.ui,name)
    def header(self,*args,**kwargs):return None
    def caption(self,body,*args,**kwargs):
        if str(body).startswith(('Episodes contain','Podcast recording script','Structure checks use every planned')):return None
        return self.ui.caption(body,*args,**kwargs)

    def button(self,label,*args,**kwargs):
        if label=='Approve And Save Editorial Review':return False
        return self.ui.button(label,*args,**kwargs)
    def markdown(self,body,*args,**kwargs):
        if 'Working Manuscript Word Count:' in str(body):return None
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


def run(namespace):
    from core.workflow_runtime import format_context
    context=format_context('podcast_script',namespace);st=context['st'];s=st.session_state
    context['project_integrity_review_applies']=lambda:True
    st.markdown('<style>'+CHECKBOX_CSS+'</style>',unsafe_allow_html=True)
    if s.get('show_saved_version_manager'):
        from core.saved_version_manager import render
        return render(context)
    from core.shared_presentation import render as shared
    from core.format_presentation import render_style
    from core.structure_ui import project_header,_review
    from .scene_workspace import CSS
    shared(st);render_style(st)
    st.markdown('<style>.st-key-wbs_podcast_review_panel{background:#E3DACA!important;border-color:#A79D8C!important;border-radius:12px;padding:12px!important;}'+CSS.replace('.st-key-wbs_podcast_stage3','.st-key-wbs_podcast_stage4').replace('podcast_stage3_','podcast_stage4_').replace('\n',' ')+'</style>',unsafe_allow_html=True)
    project_header(context,show=False)
    from quill.modular_context import prepare
    prepare(s,context.get('_wbs_display_revision'))
    with st.container(key='wbs_format_visual_surface',border=False):
        main,quill=st.columns([2.65,1.15],gap='large')
        with main,st.container(key='wbs_podcast_stage4'):
            from formats.short_story.stage_banner import render as banner
            banner(st,4)
            revision=context.get('_wbs_display_revision');label='V-'+str(revision) if revision is not None else 'Unsaved'
            st.markdown('<div class="wbs-podcast-title">'+escape(str(s.get('project_title') or 'Untitled Project'))+' | '+escape(label)+'</div>',unsafe_allow_html=True)
            with st.container(key='wbs_podcast_review_panel',border=True):
                review=dict(context);review['st']=ReviewUI(st)
                _review(review)
        with quill:
            from core.format_services import coach
            coach(context)
    from core.save_continue import save,clean,requirements,continue_stage,MODES
    with st.container(key='wbs_podcast_navigation',border=True):
        with st.container(key='wbs_podcast_nav_row',horizontal=True,gap='small'):
            clicked=st.button('SAVE',type='primary',key='podcast_stage4_save')
            go=st.button('Continue to Next Stage',key='podcast_stage4_continue',disabled=not(clean(context,'editorial_review') and requirements(context,'editorial_review')))
        if clicked and save_approval(context):st.rerun()
        if go:continue_stage(context,'editorial_review')


CHECKBOX_CSS="""
body .st-key-wbs_podcast_stage4 [data-testid=stCheckbox] [data-baseweb=checkbox] > span:first-child {background-color:#fff!important;border:2px solid #000!important;border-radius:2px!important;}
body .st-key-wbs_podcast_stage4 [data-testid=stCheckbox] [data-baseweb=checkbox]:has(input:checked) > span:first-child {background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 20 20'%3E%3Cpath d='M4 10l4 4 8-9' fill='none' stroke='black' stroke-width='3'/%3E%3C/svg%3E")!important;background-size:contain!important;}
body .st-key-wbs_podcast_stage4 [data-testid=stCheckbox] svg {color:#000!important;fill:none!important;stroke:#000!important;}
"""
