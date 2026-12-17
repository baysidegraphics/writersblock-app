"""Theatre Stage 4 presentation over the existing structured integrity/approval workflow."""
from html import escape

def integrity_status(state,readonly=False):
    if readonly or state.get('_reference_story_preview'):return 'Read-only Preview'
    from core.text import get_text_signature
    from core.integrity_review import ready
    from core.manuscript_structure import pending_edits
    source=str(state.get('current_draft_output') or '')
    if not source or pending_edits(state):return 'Not Validated'
    signature=get_text_signature(source)
    if state.get('project_integrity_status') in {'FAIL','FAILED'} and state.get('_theatre_integrity_attempt_signature')==signature:return 'Failed'
    if not state.get('project_integrity_report') or state.get('project_integrity_source_signature')!=signature:return 'Not Validated'
    return 'Passed' if ready(state,required=True) else 'Failed'


class ReviewUI:
    def __init__(self,ui,formatter):
        self.ui=ui;self.formatter=formatter;self.status_slot=None
        self.readonly=bool(ui.session_state.get('_reference_story_preview') or type(ui).__name__=='ViewerUI')
    def update_status(self):
        if self.status_slot is not None:self.status_slot.markdown('**'+integrity_status(self.ui.session_state,self.readonly)+'**')
    def __getattr__(self,name):return getattr(self.ui,name)
    def header(self,*args,**kwargs):return None
    def warning(self,body,*args,**kwargs):
        if str(body).startswith('Integrity validation is missing, failed, stale or unsaved.'):return None
        return self.ui.html('<div class="wbs-theatre-essential-note" style="background:#D9EAF7;color:#000;padding:8px 12px;line-height:1.4;height:auto;white-space:normal">'+escape(str(body))+'</div>')
    def caption(self,body,*args,**kwargs):
        if 'Preview uses export typography' in str(body):return None
        if str(body).startswith(('Acts contain','Live theatre:','Stage play theatre script','Stage play','Stage Play','Structure checks use every planned')):return None
        return self.ui.caption(body,*args,**kwargs)

    def button(self,label,*args,**kwargs):
        if label=='Approve And Save Editorial Review':return False
        if label=='Run Project Integrity Report':
            kwargs['disabled']=bool(kwargs.get('disabled') or self.readonly)
            clicked=self.ui.button(label,*args,**kwargs)
            if clicked:
                from core.text import get_text_signature
                self.ui.session_state['_theatre_integrity_attempt_signature']=get_text_signature(self.ui.session_state.get('current_draft_output') or '')
            self.status_slot=self.ui.empty();self.update_status()
            return clicked
        return self.ui.button(label,*args,**kwargs)
    def markdown(self,body,*args,**kwargs):
        if 'Working Manuscript Word Count:' in str(body):return None
        if str(body)==str(self.ui.session_state.get('project_integrity_report') or '') and str(body).strip():return self.ui.markdown(self.formatter(str(body)),unsafe_allow_html=True)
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
    context=format_context('stage_play',namespace);st=context['st'];s=st.session_state
    context['project_integrity_review_applies']=lambda:True
    st.markdown('<style>'+CHECKBOX_CSS+'</style>',unsafe_allow_html=True)
    if s.get('show_saved_version_manager'):
        from core.saved_version_manager import render
        return render(context)
    from core.shared_presentation import render as shared
    from core.format_presentation import render_style
    from core.structure_ui import project_header,_review
    from .workspace_style import CSS
    shared(st);render_style(st)
    st.markdown('<style>.st-key-wbs_theatre_review_panel{background:#E3DACA!important;border-color:#A79D8C!important;border-radius:12px;padding:12px!important;}'+CSS.replace('.st-key-wbs_stage_play_workspace','.st-key-wbs_theatre_stage4').replace('wbs_stage_play_navigation','wbs_theatre_navigation').replace('wbs_stage_play_nav_row','wbs_theatre_nav_row').replace('stage_play_save_3','theatre_stage4_save').replace('stage_play_continue_3','theatre_stage4_continue').replace('theatre_stage3_','theatre_stage4_').replace('\n',' ')+'</style>',unsafe_allow_html=True)
    project_header(context,show=False)
    from quill.modular_context import prepare
    prepare(s,context.get('_wbs_display_revision'))
    with st.container(key='wbs_format_visual_surface',border=False):
        main,quill=st.columns([2.65,1.15],gap='large')
        with main,st.container(key='wbs_theatre_stage4'):
            from formats.short_story.stage_banner import render as banner
            banner(st,4)
            revision=context.get('_wbs_display_revision');label='V-'+str(revision) if revision is not None else 'Unsaved'
            st.markdown('<div class="wbs-stage_play-title">'+escape(str(s.get('project_title') or 'Untitled Project'))+' | '+escape(label)+'</div>',unsafe_allow_html=True)
            with st.container(key='wbs_theatre_review_panel',border=True):
                review=dict(context);review['st']=ReviewUI(st,context['render_project_integrity_report_html'])
                _review(review)
                review['st'].update_status()
            from core.stage_navigation import review_destination
            from .visual import DestinationUI
            destinations=dict(context);destinations['st']=DestinationUI(st)
            with st.container(key='wbs_stage_play_review_destination',border=False):review_destination(destinations)

        with quill:
            from core.format_services import coach
            coach(context)
    from core.save_continue import save,clean,requirements,continue_stage,MODES
    with st.container(key='wbs_theatre_navigation',border=True):
        with st.container(key='wbs_theatre_nav_row',horizontal=True,gap='small'):
            clicked=st.button('SAVE',type='primary',key='theatre_stage4_save')
            go=st.button('Continue to Next Stage',key='theatre_stage4_continue',disabled=not(clean(context,'editorial_review') and requirements(context,'editorial_review')))
        if clicked and save_approval(context):st.rerun()
        if go:continue_stage(context,'editorial_review')


CHECKBOX_CSS="""
body .st-key-wbs_theatre_stage4 [data-testid=stCheckbox] [data-baseweb=checkbox] > span:first-child {background-color:#fff!important;border:2px solid #000!important;border-radius:2px!important;}
body .st-key-wbs_theatre_stage4 [data-testid=stCheckbox] [data-baseweb=checkbox]:has(input:checked) > span:first-child {background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 20 20'%3E%3Cpath d='M4 10l4 4 8-9' fill='none' stroke='black' stroke-width='3'/%3E%3C/svg%3E")!important;background-size:contain!important;}
body .st-key-wbs_theatre_stage4 [data-testid=stCheckbox] svg {color:#000!important;fill:none!important;stroke:#000!important;}
"""
