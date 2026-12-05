"""Biography Concept page caption contrast; controls and other pages unchanged."""

def render(context,content):
    st=context['st']
    st.markdown('<span class="wbs-biography-concept-page" style="display:none"></span>',unsafe_allow_html=True)
    st.markdown('<style>'+CSS.replace('<style>','').replace('</style>','').replace('\n',' ')+'</style>',unsafe_allow_html=True)
    class NotesUI:
        def __getattr__(self,name):return getattr(st,name)
        def caption(self,body,*args,**kwargs):
            if str(body) in {
                'Chapters follow life events or periods and retain source references.',
                'Zero means unspecified. Targets do not create text, change completed counts or renumber saved writing.',
            }:
                from html import escape
                name='description' if str(body).startswith('Chapters follow') else 'targets'
                with st.container(key='wbs_bio_organization_note_'+name,gap=None):
                    return st.markdown('<div class="wbs-bio-organization-note">'+escape(str(body))+'</div>',unsafe_allow_html=True)
            return st.caption(body,*args,**kwargs)
    context['st']=NotesUI()
    try:return content()
    finally:context['st']=st


CSS='''<style>
body:has(.wbs-biography-concept-page) [data-testid="stElementContainer"]:has(.wbs-biography-concept-page) {display:none!important;}
/* Stronger than the shared Stage 1 white-caption rule, scoped to this page. */
body:has(.wbs-biography-concept-page) [data-testid="stMainBlockContainer"][data-testid="stMainBlockContainer"][data-testid="stMainBlockContainer"][data-testid="stMainBlockContainer"][data-testid="stMainBlockContainer"][data-testid="stMainBlockContainer"][data-testid="stMainBlockContainer"][data-testid="stMainBlockContainer"][data-testid="stMainBlockContainer"][data-testid="stMainBlockContainer"]
 :is([data-testid="stCaptionContainer"],[data-testid="stImageCaption"],figcaption),
body:has(.wbs-biography-concept-page) [data-testid="stMainBlockContainer"][data-testid="stMainBlockContainer"][data-testid="stMainBlockContainer"][data-testid="stMainBlockContainer"][data-testid="stMainBlockContainer"][data-testid="stMainBlockContainer"][data-testid="stMainBlockContainer"][data-testid="stMainBlockContainer"][data-testid="stMainBlockContainer"][data-testid="stMainBlockContainer"]
 :is([data-testid="stCaptionContainer"],[data-testid="stImageCaption"],figcaption) * {
 color:#000000!important;-webkit-text-fill-color:#000000!important;opacity:1!important;
}
body .st-key-wbs_bio_research_link.st-key-wbs_bio_research_link.st-key-wbs_bio_research_link button {
 min-height:2rem!important;padding:.3rem .9rem!important;width:auto!important;
}
body .st-key-wbs_bio_research_link.st-key-wbs_bio_research_link.st-key-wbs_bio_research_link button p {
 font-size:.85rem!important;line-height:1.3!important;
}
</style>'''

CSS += """<style>
body:has(.wbs-biography-concept-page) [data-testid="stAlert"],
body:has(.wbs-biography-concept-page) [data-testid="stAlert"] * {color:#000!important;-webkit-text-fill-color:#000!important;}
body:has(.wbs-biography-concept-page) .wbs-bio-organization-note {background:#D9EAF7;color:#000!important;-webkit-text-fill-color:#000!important;font-size:.85rem;line-height:1.4;padding:8px 12px;margin:0;box-sizing:border-box;width:100%;}
body:has(.wbs-biography-concept-page) [data-testid="stExpander"]:has(.st-key-wbs_bio_organization_note_description) [data-testid="stExpanderDetails"] {padding-top:0!important;}
body:has(.wbs-biography-concept-page) .st-key-wbs_bio_organization_note_description,
body:has(.wbs-biography-concept-page) .st-key-wbs_bio_organization_note_targets {width:100%!important;max-width:100%!important;}
body:has(.wbs-biography-concept-page) .st-key-wbs_bio_organization_note_targets {margin-top:-16px!important;}
</style>"""

CSS += """<style>
/* Extend the painted note itself beyond the expander's 16px content inset. */
body:has(.wbs-biography-concept-page) :is(.st-key-wbs_bio_organization_note_description,.st-key-wbs_bio_organization_note_targets) .wbs-bio-organization-note {width:calc(100% + 32px)!important;max-width:none!important;margin-left:-16px!important;margin-right:-16px!important;}
body:has(.wbs-biography-concept-page) .st-key-wbs_bio_organization_note_description .wbs-bio-organization-note {padding-top:12px!important;padding-bottom:12px!important;}
body:has(.wbs-biography-concept-page) .st-key-wbs_bio_organization_note_description {margin-bottom:8px!important;}
</style>"""
