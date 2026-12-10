"""Private hosted trial verification: reject production and legacy destinations."""
from pathlib import Path
import re
import runpy
from urllib.parse import urlsplit
import streamlit as st

DENIED={'svikvmuuvqpvndsmnutf','idijclkrlojodufhfvfx'}
EXPECTED_REF='uehvjcodzikekrgnrsbx'
try:
    ref=str(st.secrets.get('WBS_STAGING_PROJECT_REF','')).strip()
    endpoint=urlsplit(str(st.secrets.get('SUPABASE_URL','')))
    marker=str(st.secrets.get('WBS_TRIAL_STAGING','')).strip().lower()
    allowed=(marker=='true' and re.fullmatch(r'[a-z]{20}',ref)
             and ref==EXPECTED_REF and ref not in DENIED and endpoint.scheme=='https'
             and endpoint.hostname==ref+'.supabase.co' and not endpoint.username
             and not endpoint.password and not endpoint.query and not endpoint.fragment
             and endpoint.path in ('','/'))
except Exception:
    allowed=False
if not allowed:
    st.error('STAGING CONFIGURATION BLOCKED. A separately identified test project is required. No connection was attempted.')
    st.stop()
# Exact commercial entrypoint, not a simulated application. No credentials or
# production data are embedded here. Staging secrets must contain no owner AI,
# Stripe, Affitor, service-role or production database credentials.
runpy.run_path(str(Path(__file__).with_name('app.py')),run_name='__main__')
