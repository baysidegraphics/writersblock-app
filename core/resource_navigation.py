"""Public reference presentation only; never changes application session state."""
from html import escape

GROUPS = (
    ('ABOUT WBS & MEMBERSHIP', (
        ('The WBS Writing Philosophy', 'writing-philosophy.html'),
        ('WritersBlock Quick Overview', 'writersblock-quick-overview.html'),
        ('7-Day Free Trial Guide', 'trial-guide.html'),
        ('Trial vs Full Version', 'trial-vs-full-version.html'),
    )),
    ('GET READY', (
        ('Basic Setup Requirements', 'basic-setup-requirements.html'),
        ('Google API Key Setup', 'google-api-key-setup.html'),
        ('Typical Google API Usage', 'google-api-usage.html'),
    )),
    ('PLAN YOUR PROJECT', (
        ('Free Writing Project Starter Kit', 'free-writing-project-starter-kit.html'),
        ('Project Planning Sheet', 'project-planning-sheet.html'),
    )),
    ('USE THE WRITING STUDIO', (
        ('Six Stage Development Tutorial', 'six-stage-development-tutorial.html'),
        ('Using Quill', 'using-quill.html'),
    )),
)
DOMAIN='https://writersblockstudios.com/'

TRIAL_NOTICE=('**25 free Writer Credits or 7 days — whichever comes first.** '
              '[Limited stages available](https://writersblockstudios.com/trial-guide.html). '
              'When credits run out, use your own Gemini key or '
              '[get one](https://writersblockstudios.com/google-api-key-setup.html). '
              '**Upgrade after 7 days to continue.**')

TRIAL_GUIDE_HTML='''
<h2>7-Day Free Trial Guide</h2>
<p>Your Trial includes 25 free Writer Credits for Short Story development.</p>
<p>Free funded AI use ends when the included credits run out or seven days pass, whichever comes first. If credits run out before day seven, use your own Gemini API key or get one to continue eligible AI use for the remaining Trial period. Your key does not extend the seven-day Trial.</p>
<h3>Available stages</h3>
<ol><li>Concept Development</li><li>Plot Architecture</li><li>Scene Scripting</li></ol>
<p>Use Quill within these stages. Save and reopen one project; your saved work is preserved for paid continuation.</p>
<p>Additional revisions, importing, AI rewrites, editorial and publisher assessments, printing and exports require eligible paid access.</p>
<p>Trial access always ends after seven days. Upgrade to Developer or Studio to continue. You can use the same personal Gemini API key after upgrading; Google charges for its use separately.</p>
<button type="button" data-wbs-close>Close Page</button>
'''

STYLE='''<style>
.wbs-header-resource-menu{max-height:min(76vh,760px)!important;overflow-y:auto!important;}
.wbs-resource-group-title{display:block!important;color:#00AEF0!important;-webkit-text-fill-color:#00AEF0!important;font:400 12px/1.4 "Segoe UI",Arial,sans-serif!important;padding:10px 10px 4px!important;margin:5px 0 0!important;border-top:1px solid #393c42!important;cursor:default!important;}
.wbs-resource-group-title:first-child{border-top:0!important;margin-top:0!important;}
.wbs-login-resource-navigation{position:fixed;right:30px;top:26px;z-index:1000;font:400 14px/1.4 "Segoe UI",Arial,sans-serif;color:#f5f5f5;}
.wbs-login-resource-navigation details{position:relative;border:0;background:transparent;}
.wbs-login-resource-navigation summary{list-style:none;cursor:pointer;padding:9px 12px;border-radius:6px;}
.wbs-login-resource-navigation summary::-webkit-details-marker{display:none;}
.wbs-login-resource-navigation summary:hover{background:#303236;}
.wbs-login-resource-navigation .wbs-header-resource-menu{position:absolute;right:0;top:calc(100% + 8px);min-width:280px;background:#242629;border:1px solid #393c42;border-radius:7px;padding:6px;box-shadow:0 10px 28px #0008;}
.wbs-login-resource-navigation a{display:block;color:#f5f5f5!important;text-decoration:none;padding:9px 10px;font:400 14px/1.4 "Segoe UI",Arial,sans-serif;}
.wbs-login-resource-navigation a:hover{background:#303236;}
@media(max-width:800px){.wbs-login-resource-navigation{top:90px;right:20px;}}

/* Full header hit targets; keep decorative layers below native links. */
html body:has(.wbs-master-theme[data-format]):has(.wbs-master-theme[data-format]):has(.wbs-master-theme[data-format]):has(.wbs-master-theme[data-format]) .wbs-header-navigation{z-index:2000000!important;pointer-events:auto!important;}
html body:has(.wbs-master-theme[data-format]):has(.wbs-master-theme[data-format]):has(.wbs-master-theme[data-format]):has(.wbs-master-theme[data-format]) [data-testid=stElementContainer]:has(> [data-testid=stMarkdown] .wbs-header-navigation){z-index:2000000!important;pointer-events:none!important;}
html body:has(.wbs-master-theme[data-format]):has(.wbs-master-theme[data-format]):has(.wbs-master-theme[data-format]):has(.wbs-master-theme[data-format]) .wbs-header-navigation :is(a,summary){min-height:44px!important;min-width:44px!important;padding:12px 14px!important;box-sizing:border-box!important;pointer-events:auto!important;touch-action:manipulation;}
html body:has(.wbs-master-theme[data-format]):has(.wbs-master-theme[data-format]):has(.wbs-master-theme[data-format]):has(.wbs-master-theme[data-format]) .wbs-header-navigation :is(a,summary)>*{pointer-events:none!important;}
.wbs-login-resource-navigation summary{min-height:44px;min-width:44px;padding:12px 14px;box-sizing:border-box;touch-action:manipulation;}
:is(.st-key-wbs_quill_collapse_v32,.st-key-wbs_quill_collapse_v34,.st-key-wbs_quill_open_v32) button{min-width:40px!important;min-height:40px!important;margin-left:0!important;margin-right:auto!important;touch-action:manipulation;}
</style>'''

# A trusted click opens a compact independent window. No Streamlit callback,
# component trigger, parent navigation, manuscript read or session-state update.
POPUP_JS=r'''
export default function(component) {
  const doc=component.parentElement.ownerDocument;
  const view=doc.defaultView;
  const allowed=new Set(component.data.paths);
  const handler=event=>{
    const link=event.target.closest && event.target.closest('a[href]');
    if(!link || event.defaultPrevented || event.button!==0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey)return;
    let url;try{url=new URL(link.href,doc.baseURI);}catch{return;}
    if(url.origin!=='https://writersblockstudios.com' || !allowed.has(url.pathname))return;
    if(url.pathname==='/trial-guide.html'){
      event.preventDefault();
      let panel=doc.getElementById('wbs-trial-guide-dialog');
      if(!panel){
        panel=doc.createElement('dialog');panel.id='wbs-trial-guide-dialog';
        panel.setAttribute('aria-label','7-Day Free Trial Guide');
        panel.style.cssText='width:min(660px,88vw);max-height:80vh;overflow:auto;background:#171b22;color:#f5f5f5;border:1px solid #00aef0;border-radius:14px;padding:24px;font:16px/1.55 Segoe UI,Arial,sans-serif;';
        panel.innerHTML=component.data.trialGuide;
        panel.querySelector('[data-wbs-close]').addEventListener('click',()=>panel.close());
        panel.addEventListener('click',event=>{if(event.target===panel){const r=panel.getBoundingClientRect();if(event.clientX<r.left||event.clientX>r.right||event.clientY<r.top||event.clientY>r.bottom)panel.close();}});
        doc.body.appendChild(panel);
      }
      if(!panel.open)panel.showModal();
      return;
    }
    const width=Math.min(920,Math.floor(view.screen.availWidth*.78));
    const height=Math.min(760,Math.floor(view.screen.availHeight*.82));
    const left=Math.max(0,Math.floor(view.screenX+(view.outerWidth-width)/2));
    const top=Math.max(0,Math.floor(view.screenY+(view.outerHeight-height)/2));
    const popup=view.open('about:blank','_blank',`popup=yes,width=${width},height=${height},left=${left},top=${top},resizable=yes,scrollbars=yes`);
    if(!popup)return; // Original separate-tab anchor remains the blocked-popup fallback.
    event.preventDefault();
    popup.opener=null;
    const meta=popup.document.createElement('meta');meta.name='referrer';meta.content='no-referrer';popup.document.head.appendChild(meta);
    url.searchParams.set('wbs_reference','1');
    popup.location.replace(url.href);
  };
  doc.addEventListener('click',handler,true);
  return ()=>doc.removeEventListener('click',handler,true);
}
'''
_bridge=None

def menu_html(*,prelogin=False):
    selected=GROUPS[:2] if prelogin else GROUPS
    parts=[]
    for title,items in selected:
        parts.append('<div class="wbs-resource-group-title" role="presentation">'+escape(title)+'</div>')
        for label,path in items:
            parts.append('<a href="'+DOMAIN+path+'" target="_blank" rel="noopener noreferrer">'+escape(label)+'</a>')
    return ''.join(parts)

def render_popup_support(st):
    if st.session_state.get('licensed_mode') or st.session_state.get('demo_mode'):
        from core.workspace_display import install
        install(st)
        st.markdown(STYLE,unsafe_allow_html=True)
        return
    global _bridge
    import streamlit
    if _bridge is None:
        _bridge=streamlit.components.v2.component('wbs_resource_reference_windows',js=POPUP_JS)
    st.markdown(STYLE,unsafe_allow_html=True)
    _bridge(key='wbs_resource_reference_windows',height=0,
            data={'paths':['/'+path for _,items in GROUPS for _,path in items],
                  'trialGuide':TRIAL_GUIDE_HTML})

def render_login_resources(st):
    st.markdown('<nav class="wbs-login-resource-navigation" aria-label="Before you start resources">'
                '<details><summary>Resources <span aria-hidden="true">▾</span></summary>'
                '<div class="wbs-header-resource-menu">'+menu_html(prelogin=True)+'</div></details></nav>',unsafe_allow_html=True)
    render_popup_support(st)
