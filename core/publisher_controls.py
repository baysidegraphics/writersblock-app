"""Visible Stage 5 request controls; existing assessment/approval engines own execution."""
from html import escape

def warning(st,text):
    # Some retained format presentation adapters suppress Streamlit alerts or
    # captions. Approval and configuration warnings must remain visible.
    st.markdown('<p class="wbs-publisher-approval-warning" role="status">'+escape(str(text))+'</p>',unsafe_allow_html=True)

def run_controls(st, *, source, approved, current_history, consent_key, button_key):
    from core.publisher_evaluation import planned_api_calls
    st.markdown('<span id="wbs-publisher-controls72"></span>'+STYLE,unsafe_allow_html=True)
    if not approved:
        warning(st,'Stage 4 editorial approval is pending, missing or stale. Review the saved assessment history below; running a new Publisher Assessment remains blocked until the current revision is approved.')
    consent=bool(st.session_state.get(consent_key))
    disabled=not approved or not consent or bool(current_history) or bool(st.session_state.get('demo_mode'))
    requested=st.button('Run Publisher Assessment',key=button_key,type='primary',disabled=disabled,use_container_width=True)
    notice='API usage: a new assessment uses approximately '+str(planned_api_calls(source))+' AI request(s), plus model/token preflight checks, and incurs provider token usage. Reopening saved assessment history makes no AI requests. No automatic retries.'
    st.markdown('<p class="wbs-publisher-api-notice">'+escape(notice)+'</p>',unsafe_allow_html=True)
    if not current_history:
        consent=st.checkbox('I understand this is an optional paid-API assessment and not a sales or acceptance guarantee.',key=consent_key)
    else:
        st.caption('An assessment under the current methodology is already saved for this exact manuscript and settings. Open it below; duplicate generation is blocked.')
    return bool(requested and approved and consent and not current_history and not st.session_state.get('demo_mode'))

STYLE='''<style>
body:has(#wbs-publisher-controls72) :is([class*="st-key-wbs_publisher_assess_"],.st-key-poetry_generate_assessment) button{background:#DC2626!important;border:1px solid #DC2626!important;color:#FFFFFF!important;-webkit-text-fill-color:#FFFFFF!important}
</style>'''
