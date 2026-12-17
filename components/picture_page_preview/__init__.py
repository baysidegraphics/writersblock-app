"""Fixed physical page canvas with browser-measured overflow; never edits prose."""
from pathlib import Path


def render(st,*,body,width,height,margin,font_size,page,key,estimated_overflow=False,geometry=None,review=False,fixed_layout=False):
    import streamlit as streamlit
    folder=Path(__file__).parent
    renderer=streamlit.components.v2.component('wbs_picture_physical_page',
        html='<div class="picture-preview"><div class="overflow-warning" role="alert"></div><article class="physical-page"><header></header><div class="page-content" tabindex="0" aria-label="Complete story page"></div><footer></footer></article></div>',
        css=(folder/'preview.css').read_text(encoding='utf-8'),
        js=(folder/'preview.js').read_text(encoding='utf-8'),isolate_styles=True)
    if review:key+='_editorial_review'
    current=streamlit.session_state.get(key)
    known=current.get('overflow',estimated_overflow) if isinstance(current,dict) else getattr(current,'overflow',estimated_overflow)
    result=renderer(key=key,data=dict(body=body,width=width,height=height,margin=margin,fontSize=font_size,page=page,knownOverflow=bool(known),geometry=geometry or {},review=review,fixedLayout=fixed_layout),
                    default={'overflow':estimated_overflow},on_overflow_change=lambda:None)
    value=getattr(result,'overflow',None)
    return value if isinstance(value,bool) else estimated_overflow


def spread(st,pages,key):
    import streamlit as streamlit
    folder=Path(__file__).parent
    page='<div class="spread-slot"><div class="picture-preview"><article class="physical-page"><header></header><div class="page-content" tabindex="0" aria-label="Complete story page"></div><footer></footer></article><div class="overflow-warning" role="alert"></div></div></div>'
    renderer=streamlit.components.v2.component('wbs_picture_book_spread',html='<div class="book-spread">'+page*len(pages)+'</div>',css=(folder/'preview.css').read_text(encoding='utf-8'),js=(folder/'preview.js').read_text(encoding='utf-8'),isolate_styles=True)
    return renderer(key=key,data={'pages':pages},default={'overflow':False},on_overflow_change=lambda:None)
