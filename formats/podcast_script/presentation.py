"""Podcast presentation reuses the locked Short Story artwork and master CSS."""
from pathlib import Path
from html import escape
import base64


def banner(st,stage):
    asset=Path(__file__).resolve().parents[2]/'assets/short_story'/f'stage-{stage}-shallow.svg'
    svg=asset.read_text(encoding='utf-8').replace('Short Story','Podcast Script')
    st.markdown('<img class="wbs-short-story-stage-banner wbs-podcast-stage-banner" alt="Stage '+str(stage)+'" src="data:image/svg+xml;base64,'+base64.b64encode(svg.encode()).decode()+'" style="display:block;width:100%;max-width:1100px;height:auto;margin:0 auto 1.25rem;">',unsafe_allow_html=True)


def title(context):
    s=context['st'].session_state;revision=context.get('_wbs_display_revision')
    label='V-'+str(revision) if revision is not None else 'Revision unverified'
    context['st'].markdown('<p class="wbs-podcast-project-label">Podcast Script / Project Title/Revision</p><div class="wbs-podcast-title">'+escape(str(s.get('project_title') or 'Untitled Project'))+' — '+escape(label)+'</div>',unsafe_allow_html=True)


def install(st):
    # All visual declarations live in themes/short_story_overlay.css.
    st.markdown('<span class="wbs-podcast-master57" style="display:none"></span>',unsafe_allow_html=True)


def rename(context):
    # Retain the native Rename/Save Title callbacks; render Quill only in its
    # assigned column, not a second time inside the title-banner helper.
    from types import FunctionType
    native=context['render_project_title_banner']
    ns=dict(native.__globals__);ns['st']=context['st'];ns['render_quill_for_current_stage']=lambda **kw:None
    FunctionType(native.__code__,ns,native.__name__,native.__defaults__,native.__closure__)('step_5_script_lock')


def integrity_html(report):
    import re
    groups=[]
    for block in re.split(r'\n\s*\n',str(report).strip()):
        lines=block.splitlines();first=lines[0].strip()
        if first.upper().startswith('OVERALL STATUS:'):
            groups.append('<div class="wbs-podcast-integrity-status">'+escape(first)+'</div>');continue
        heading=first==first.upper() and len(first)<140
        body='\n'.join(lines[1:] if heading else lines)
        groups.append('<div class="wbs-podcast-report-group">'+('<div class="wbs-podcast-report-heading">'+escape(first)+'</div>' if heading else '')+'<div class="wbs-podcast-report-response">'+escape(body).replace('\n','<br>')+'</div></div>')
    return '<div class="wbs-integrity-report">'+''.join(groups)+'</div>'


def coach(context):
    """Keep Quill's native submit form independent of manuscript SAVE adapters."""
    class Surface:
        def __init__(self,ui):self.ui=ui
        def __getattr__(self,name):return getattr(self.ui,name)
        def form(self,*args,**kwargs):
            import streamlit
            return streamlit.form(*args,**kwargs)
        def form_submit_button(self,*args,**kwargs):
            import streamlit
            return streamlit.form_submit_button(*args,**kwargs)
    from core.format_services import coach as native
    return native({**context,'st':Surface(context['st'])})
