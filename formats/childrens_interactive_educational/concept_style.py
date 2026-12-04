"""Children's Interactive Educational Books: Concept page presentation only."""
from html import escape


def note(st,text,kind):
    color='#D9EAF7'
    return st.markdown('<div class="wbs-edu-attached-note wbs-edu-'+kind+'-note" style="display:block;width:100%;background:'+color+';color:#000000;padding:.45rem .7rem;border-radius:0 0 5px 5px;margin:0;line-height:1.35;font-size:.85rem;font-weight:400;white-space:pre-wrap;overflow-wrap:anywhere;box-sizing:border-box;">'+escape(str(text))+'</div>',unsafe_allow_html=True)


def render(context,content):
    st=context['st']
    st.markdown('<span class="wbs-edu-concept-page" style="display:none"></span>',unsafe_allow_html=True)
    st.markdown('<style>'+CSS.replace('<style>','').replace('</style>','').replace('\n',' ')+'</style>',unsafe_allow_html=True)
    from core.children_arrangements import STYLES,DEFAULT
    labels={label+(' — Recommended' if key==DEFAULT else '') for key,label in STYLES.items()}
    # Give the landscape sample a portrait-height transparent canvas so its
    # artwork bottom and caption align with the other four samples.
    import re
    original_image=st.image
    prior_image=st.__dict__.get('image')
    had_image='image' in st.__dict__
    def image(value,*a,**kw):
        if isinstance(value,str) and 'aria-label="Double-Page Spread sample illustration' in value:
            match=re.match(r'<svg[^>]*width="([0-9.]+)" height="([0-9.]+)"',value)
            if match:
                width,height=map(float,match.groups())
                value='<svg xmlns="http://www.w3.org/2000/svg" width="'+str(width)+'" height="'+str(height*2)+'" viewBox="0 0 '+str(width)+' '+str(height*2)+'"><g transform="translate(0 '+str(height)+')">'+value+'</g></svg>'
        return original_image(value,*a,**kw)
    st.image=image
    original=st.caption
    prior=st.__dict__.get('caption')
    had='caption' in st.__dict__
    def caption(text,*a,**kw):
        value=str(text)
        if value in labels:
            return st.markdown('<div class="wbs-edu-layout-caption" style="color:#000000;font-weight:700;font-size:.85rem;line-height:1.35;">'+escape(value)+'</div>',unsafe_allow_html=True)
        if value=='Age-specific learning units retain choices, questions and printable activities.':return None
        if value.startswith('Zero means unspecified.'):return None
        if value.startswith('Selected Page Size:'):return note(st,value,'size')
        if value.startswith('Story-Adaptive uses saved storyline'):return note(st,value,'layout')
        return original(text,*a,**kw)
    st.caption=caption
    try:return content()
    finally:
        if had_image:st.image=prior_image
        else:st.__dict__.pop('image',None)
        if had:st.caption=prior
        else:st.__dict__.pop('caption',None)


CSS='''<style>
/* This marker exists only on this format's Concept page. */
body:has(.wbs-edu-concept-page) [data-testid="stElementContainer"]:has(.wbs-edu-concept-page) {display:none!important;}

body:has(.wbs-edu-concept-page) [data-testid="stMainBlockContainer"] .wbs-edu-layout-caption.wbs-edu-layout-caption {
 color:#000000!important;-webkit-text-fill-color:#000000!important;font-weight:700!important;
}
body:has(.wbs-edu-concept-page) [data-testid="stMainBlockContainer"] .wbs-edu-attached-note.wbs-edu-attached-note {
 color:#000000!important;-webkit-text-fill-color:#000000!important;font-weight:400!important;height:auto!important;
}
body:has(.wbs-edu-concept-page) [data-testid="stElementContainer"]:has(.wbs-edu-attached-note) {
 margin-top:calc(-.65rem - 1px)!important;
}
body:has(.wbs-edu-concept-page) .st-key-wbs_center_starting_point.st-key-wbs_center_starting_point {
 padding-top:.6rem!important;
}
body:has(.wbs-edu-concept-page) .st-key-wbs_center_starting_point [data-testid="stElementContainer"]:has(hr) {
 display:none!important;
}
body:has(.wbs-edu-concept-page) .st-key-wbs_center_starting_point h3 {
 margin-top:0!important;
}
/* Leave breathing room before the next section without detaching notes above. */
body:has(.wbs-edu-concept-page) [data-testid="stElementContainer"]:has(.wbs-edu-size-note),
body:has(.wbs-edu-concept-page) [data-testid="stElementContainer"]:has(.wbs-edu-layout-note),
body:has(.wbs-edu-concept-page) [data-testid="stElementContainer"]:has(.wbs-edu-output-note) {
 margin-bottom:1rem!important;
}
</style>'''
