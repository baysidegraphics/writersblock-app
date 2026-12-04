"""Novel/Novella Concept presentation only; established storage and controls retained."""
def development_options(context):
    # Organization targets share the single planning expander in work_type.controls.
    # Reuse the existing publication controls, without their redundant instruction.
    from core.publication_choices import controls
    class PublicationUI:
        def __init__(self,ui):self.ui=ui
        def __getattr__(self,name):return getattr(self.ui,name)
        def caption(self,*a,**kw):return None
        def button(self,label,*a,**kw):
            from core.structure_ui import widget_key
            if kw.get('key')==widget_key(self.ui.session_state,'save_publication_style'):return False
            return self.ui.button(label,*a,**kw)

        def image(self,image,*a,**kw):
            from html import escape
            label=kw.pop('caption',None)
            with self.ui.container(horizontal=True,horizontal_alignment='center'):
                self.ui.image(image,*a,**kw)
            if label:self.ui.markdown('<div class="wbs-novel-layout-caption" style="text-align:center;font-weight:700;color:#000;width:100%">'+escape(str(label))+'</div>',unsafe_allow_html=True)
    controls(dict(context,st=PublicationUI(context['st'])))

def style(st):
    st.markdown('<span class="wbs-novel-concept-cleanup" style="display:none"></span><style>'+CSS.replace('\n',' ')+'</style>',unsafe_allow_html=True)

CSS="""
body:has(.wbs-novel-concept-cleanup) [data-testid="stMainBlockContainer"][data-testid="stMainBlockContainer"] .st-key-wbs_format_visual_surface [data-testid="stCaptionContainer"][data-testid="stCaptionContainer"] *:not(div[data-testid="stColumn"]:has(.wbs-quill-v18-marker) *) {
 color:#000!important;-webkit-text-fill-color:#000!important;
}
body:has(.wbs-novel-concept-cleanup) .st-key-wbs_format_visual_surface [data-testid="stSelectbox"] [role="combobox"][aria-expanded="false"] svg:last-child {transform:rotate(0deg)!important;}
body:has(.wbs-novel-concept-cleanup) .st-key-wbs_format_visual_surface [data-testid="stSelectbox"] [role="combobox"][aria-expanded="true"] svg:last-child {transform:rotate(180deg)!important;}
body:has(.wbs-novel-concept-cleanup) [data-baseweb="popover"]:has([role="listbox"]),
body:has(.wbs-novel-concept-cleanup) [role="listbox"],
body:has(.wbs-novel-concept-cleanup) [role="option"] {background:#71685D!important;color:#fff!important;}
body:has(.wbs-novel-concept-cleanup) [role="listbox"] * {color:#fff!important;-webkit-text-fill-color:#fff!important;}
"""

CSS += """
body:has(.wbs-novel-concept-cleanup) .wbs-novel-layout-caption {text-align:center!important;font-weight:700!important;color:#000!important;-webkit-text-fill-color:#000!important;width:100%!important;}
"""
