"""Picture Book Stage 1 organization notes only."""
from html import escape

def render(context,content):
    st=context['st']
    st.markdown(CSS,unsafe_allow_html=True)
    original=st.caption
    prior=st.__dict__.get('caption');had='caption' in st.__dict__
    def caption(text,*args,**kwargs):
        value=str(text)
        if value.startswith(('Author-controlled page boundaries','Zero means unspecified.')):
            kind='description' if value.startswith('Author-controlled') else 'target'
            return st.markdown('<div class="wbs-picture-organization-note wbs-picture-'+kind+'-note" style="background:#D9EAF7;color:#000000;font-weight:400;padding:.45rem .7rem;line-height:1.35;font-size:.85rem;box-sizing:border-box;">'+escape(value)+'</div>',unsafe_allow_html=True)
        return original(text,*args,**kwargs)
    st.caption=caption
    try:return content()
    finally:
        if had:st.caption=prior
        else:st.__dict__.pop('caption',None)

CSS='''<style>
body [data-testid="stMainBlockContainer"] .wbs-picture-organization-note.wbs-picture-organization-note {
 background:#D9EAF7!important;color:#000000!important;-webkit-text-fill-color:#000000!important;font-weight:400!important;height:auto!important;
}
body [data-testid="stElementContainer"]:has(.wbs-picture-target-note) {margin-top:calc(-.65rem - 1px)!important;}
body [data-testid="stExpanderDetails"]:has(.wbs-picture-description-note) {padding-top:0!important;}
body [data-testid="stElementContainer"]:has(.wbs-picture-description-note) {margin-top:0!important;}
</style>'''
