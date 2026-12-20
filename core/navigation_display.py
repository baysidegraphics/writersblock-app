"""Short-lived session-local display reads; never used by save/security gates.

The application still verifies the account on each run. Actual queries keep the
existing owned boundary and RLS. Cached results are only sidebar display data.
"""
from copy import deepcopy
import time

KEY='_wbs_navigation_display_reads'
TTL=60.0

def invalidate(state):
    state.pop(KEY,None)

def read(context,family,loader):
    state=context['st'].session_state
    owner=str(context['get_current_user_id']() or '')
    if not owner:return loader()
    cache=state.get(KEY) or {}
    if cache.get('owner')!=owner:cache={'owner':owner,'entries':{}}
    identity=() if family=='saved_list' else (
        str(state.get('current_project_id') or ''),
        str(state.get('_wbs_active_saved_session_row_id') or state.get('_wbs_loaded_saved_session_id') or ''),
        str(state.get('_wbs_loaded_manuscript_version_id') or ''),
        str(state.get('active_format_id') or ''),
    )
    key=(family,identity);now=time.monotonic()
    entries={k:v for k,v in cache['entries'].items() if now-v['at']<TTL}
    item=entries.get(key)
    if item is not None:return deepcopy(item['value'])
    value=loader()  # Fail normally; never return expired data after an error.
    entries[key]={'at':time.monotonic(),'value':deepcopy(value)}
    cache['entries']=entries;state[KEY]=cache
    return deepcopy(value)
