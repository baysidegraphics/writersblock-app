"""Browser bridge for opaque 24-hour activation handles, never Auth tokens."""
import streamlit as st
from core.authentication import AuthController
from core.remembered_activation import ActivationStore


@st.cache_resource(show_spinner=False)
def _activation_store():
    return ActivationStore()


BRIDGE_JS = r"""
export default function(component) {
    const {data, setStateValue} = component;
    const {storageKey, command, op, handle, expiresAt} = data;
    let stored = "", storageOK = true;
    try {
        if (op === "write") localStorage.setItem(storageKey, handle);
        if (op === "clear") localStorage.removeItem(storageKey);
        stored = localStorage.getItem(storageKey) || "";
    } catch (_) { storageOK = false; }
    setStateValue("reply", {command, handle: stored, storageOK});
    // Propagate explicit logout/account switching to other open tabs.
    const onStorage = event => {
        if ((event.key === storageKey || event.key === null) && event.newValue !== handle)
            window.location.reload();
    };
    window.addEventListener("storage", onStorage);
    let timer;
    if (op === "write" && expiresAt) {
        timer = setTimeout(() => {
            try { localStorage.removeItem(storageKey); } catch (_) {}
            window.location.reload();
        }, Math.max(0, expiresAt * 1000 - Date.now()) + 500);
    }
    return () => {
        window.removeEventListener("storage", onStorage);
        if (timer) clearTimeout(timer);
    };
}
"""
_bridge = st.components.v2.component('wbs_remembered_activation', js=BRIDGE_JS)


def restore_browser_activation(st, auth):
    """Run before constructing the owned data client or rendering private UI."""
    # Synthetic local review adapters deliberately have no browser credentials.
    if not isinstance(auth, AuthController):
        return
    store = _activation_store()
    if auth.subject and auth.account and not auth._activation_handle:
        try:
            store.issue(auth)
        except PermissionError:
            # Cached stores can outlive a module reload and its exception class.
            # Every permission denial still ends access and clears the handle.
            auth.sign_out()
            st.session_state['_wbs_browser_clear'] = True
            st.session_state['_wbs_activation_expired'] = True
    handle = auth._activation_handle or ''
    clearing = bool(st.session_state.get('_wbs_browser_clear'))
    op = 'clear' if clearing else 'write' if handle else 'read'
    command = op + ':' + handle
    result = _bridge(
        key='wbs_activation_bridge', height=0,
        data=dict(storageKey='wbs.activation.' + auth._configuration[:20],
                  command=command, op=op, handle=handle,
                  expiresAt=auth._activation_expires_at),
        on_reply_change=lambda: None,
    )
    reply = result.reply if isinstance(result.reply, dict) else {}
    if reply.get('command') == command and reply.get('storageOK') is False:
        st.warning('Browser storage is unavailable. Refreshing or reopening may require email verification again.')
    if auth.subject and not clearing:
        # Server enforcement does not depend on storage being available.
        return
    if reply.get('command') != command:
        st.stop()  # Wait for the browser before displaying signed-out controls.
    if clearing:
        st.session_state.pop('_wbs_browser_clear', None)
        st.session_state['_wbs_browser_read'] = True
        return
    if not st.session_state.get('_wbs_browser_read'):
        st.session_state['_wbs_browser_read'] = True
        if reply.get('handle'):
            try:
                store.restore(auth, reply['handle'])
                from core.auth_ui import bind_workspace
                bind_workspace(st.session_state, auth)
                st.session_state['_wbs_browser_read'] = True
                st.rerun()
            except PermissionError:
                auth.sign_out()
                st.session_state['_wbs_browser_clear'] = True
                st.session_state['_wbs_activation_expired'] = True
                st.rerun()
