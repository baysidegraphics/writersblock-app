"""Compact Stage 1 publication gallery; standard SAVE retains layout settings."""
from html import escape
from base64 import b64encode
from core.publication_choices import choices, selected, thumbnail
from core.image_placement import settings, KEY
from core.structure_ui import widget_key


def render(context):
    st=context['st'];state=st.session_state;options=choices(state)
    st.subheader('Publication layout')
    gallery(st,options)
    options=[('','Keep existing saved layout')]+options
    current=selected(state)
    value=st.selectbox('Overall publication layout',[key for key,label in options],format_func=lambda key:dict(options)[key],index=[key for key,label in options].index(current),key=widget_key(state,'publication_style'))
    if value!=current:
        raw=settings(state);raw['layout_style']=value;state[KEY]=raw


def gallery(st,options,bold=False):
    cards=''.join('<div class="wbs-yt-layout-card">'+'<img alt="'+escape(label)+'" src="data:image/svg+xml;base64,'+b64encode(thumbnail(key,label).encode()).decode()+'">'+'<div>'+escape(label)+'</div></div>' for key,label in options)
    st.html("""<style>
    .wbs-yt-layout-gallery{display:flex;justify-content:center;gap:48px;align-items:flex-start;margin:4px 0 14px;flex-wrap:wrap;}
    body .wbs-yt-layout-gallery .wbs-yt-layout-card{width:190px;text-align:center;color:#000!important;-webkit-text-fill-color:#000!important;}
    body .wbs-yt-layout-gallery .wbs-yt-layout-card>div{color:#000!important;-webkit-text-fill-color:#000!important;line-height:1.4;margin-top:8px;}
    body .wbs-yt-final-gallery .wbs-yt-layout-card>div{font-weight:700!important;}
    .wbs-yt-layout-card img{width:160px;height:208px;display:block;margin:auto;}
    </style>"""+'<div class="wbs-yt-layout-gallery '+('wbs-yt-final-gallery' if bold else '')+'">'+cards+'</div>')
