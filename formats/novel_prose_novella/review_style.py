"""Novel Stage 4 presentation using the approved WBS surface and colors."""
from html import escape
class PreviewUI:
    def __init__(self,ui):self.ui=ui
    def __getattr__(self,name):return getattr(self.ui,name)
    def caption(self,text,*args,**kwargs):
        if 'Preview uses export typography' not in str(text):return self.ui.caption(text,*args,**kwargs)
def title(context):
    state=context['st'].session_state;revision=context.get('_wbs_display_revision')
    label=str(state.get('project_title') or 'Untitled Project')+' — '+('V-'+str(revision) if revision is not None else 'Revision unverified')
    context['st'].markdown('<div class="wbs-novel-review-title-label">Current Project Title/Version</div>',unsafe_allow_html=True)
    context['st'].markdown('<div class="wbs-novel-review-title">'+escape(label)+'</div>',unsafe_allow_html=True)
def install(st):
    st.markdown('<div class="wbs-novel-review-marker"></div><style>'+CSS.replace('\n',' ')+'</style>',unsafe_allow_html=True)
CSS="""
body:has(.wbs-novel-review-marker) .st-key-wbs_format_visual_surface .wbs-novel-review-title {display:table;background:#71685D!important;color:#fff!important;-webkit-text-fill-color:#fff!important;padding:10px 14px;border-radius:5px;font-weight:700;margin:0 0 16px;text-align:left;}
body:has(.wbs-novel-review-marker) .st-key-wbs_format_visual_surface .wbs-novel-review-count {color:#000!important;-webkit-text-fill-color:#000!important;font-weight:700;margin:8px 0 16px;}
body:has(.wbs-novel-review-marker) .st-key-wbs_format_visual_surface [data-testid="stColumn"]:has(.wbs-novel-review-title) [data-testid="stCheckbox"] [data-baseweb="checkbox"] > span:first-child {background-color:#fff!important;border:2px solid #000!important;border-radius:2px;}
body:has(.wbs-novel-review-marker) .st-key-wbs_format_visual_surface [data-testid="stCheckbox"] [data-baseweb="checkbox"]:has(input:checked) > span:first-child {background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 20 20'%3E%3Cpath d='M4 10l4 4 8-9' fill='none' stroke='black' stroke-width='3'/%3E%3C/svg%3E")!important;background-size:contain!important;}
body:has(.wbs-novel-review-marker) .st-key-wbs_format_visual_surface [data-testid="stColumn"]:has(.wbs-novel-review-title) [data-testid="stCheckbox"] svg {color:#000!important;fill:none!important;stroke:#000!important;}
body:has(.wbs-novel-review-marker) .st-key-wbs_format_visual_toolbar {margin-top:16px;border:1px solid #A79D8C!important;background:#F0EBE3!important;}
body:has(.wbs-novel-review-marker) .st-key-wbs_save_continue_footer {background:#F0EBE3!important;padding:12px 18px;border-radius:12px;}
"""
