"""Inline author page turns; original manuscript text remains the saved source."""
import re
from functools import lru_cache

TOKEN=re.compile(r'\[Page Turn\]',re.I)

def pages(text):
    return TOKEN.split(str(text or ''))

def instructions(st):
    # Use the approved Picture Book wording rather than a second instruction set.
    from formats.childrens_picture_book.page_turn_ui import HELP
    from html import escape
    body=escape(HELP).replace('### Using Page Turns','<strong>Using Page Turns</strong>')
    body=re.sub(r'\*\*(.*?)\*\*',r'<strong>\1</strong>',body)
    body=TOKEN.sub(lambda m:'<span style="color:#DC2626;-webkit-text-fill-color:#DC2626;font-weight:700">'+m.group()+'</span>',body)
    st.markdown('<div class="wbs-edu-turn-help" style="white-space:pre-wrap">'+body+'</div>',unsafe_allow_html=True)

@lru_cache(maxsize=1)
def renderer():
    import streamlit as st
    return st.components.v2.component('wbs_educational_page_turn_editor',
      html='<div class="editor"><pre aria-hidden="true"></pre><textarea aria-label="Author Learning-Unit Text" spellcheck="true"></textarea></div>',
      css=''' .editor{position:relative;height:480px;border:1px solid #3A3F46;border-radius:6px;overflow:hidden;background:#242628}
      textarea,pre{box-sizing:border-box;position:absolute;inset:0;width:100%;height:100%;margin:0;padding:12px;border:0;font:400 14px/20px Arial,sans-serif;white-space:pre-wrap;overflow-wrap:anywhere;letter-spacing:normal;tab-size:4}
      pre{overflow:hidden;pointer-events:none;color:#F5F5F5;background:#242628}
      textarea{resize:none;background:transparent;color:transparent;-webkit-text-fill-color:transparent;caret-color:white}
      textarea::selection{background:rgba(56,169,245,.3)}
      .turn{color:#DC2626;-webkit-text-fill-color:#DC2626;font-weight:400}''',
      js='''export default function(component){
        const {parentElement,data,setStateValue}=component;
        const area=parentElement.querySelector('textarea'),ink=parentElement.querySelector('pre');
        area.readOnly=!!data.readonly;
        area.parentElement.style.height=(data.height||480)+'px';
        if(area.value!==data.source)area.value=data.source;
        function paint(){
          ink.replaceChildren();let start=0;
          for(const hit of area.value.matchAll(/\\[Page Turn\\]/gi)){
            ink.append(document.createTextNode(area.value.slice(start,hit.index)));
            const token=document.createElement('span');token.className='turn';token.textContent=hit[0];ink.append(token);start=hit.index+hit[0].length;
          }
          ink.append(document.createTextNode(area.value.slice(start)+'\\n'));ink.style.width=area.clientWidth+'px';sync();
        }
        function sync(){ink.scrollTop=area.scrollTop;ink.scrollLeft=area.scrollLeft;}
        function input(){paint();setStateValue('text',area.value);}
        area.addEventListener('input',input);area.addEventListener('scroll',sync);window.addEventListener('resize',paint);paint();
        return()=>{area.removeEventListener('input',input);area.removeEventListener('scroll',sync);window.removeEventListener('resize',paint);};
      }''',isolate_styles=True)

def editor(st,source,key):
    state=st.session_state
    if key not in state:state[key]=source
    component_key=key+'_page_turn_editor'
    def changed():
        value=state.get(component_key)
        text=value.get('text') if isinstance(value,dict) else getattr(value,'text',None)
        if isinstance(text,str):state[key]=text
    renderer()(key=component_key,data={'source':state[key]},default={'text':state[key]},on_text_change=changed)
    return state[key]

def preview(st,text,key):
    renderer()(key=key,data={'source':text,'readonly':True,'height':240},default={'text':text})
