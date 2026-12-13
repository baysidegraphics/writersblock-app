"""Trial policy shared by UI, persistence and provider guards.

Database triggers remain authoritative for quotas and expiry. UI flags never
authorize a database operation or choose a commercial provider credential.
"""
from datetime import datetime, timezone

UPGRADE_URL = 'https://buy.stripe.com/bJeeVeckVeui86Vdwn5Vu0a'
WORK_STAGES = {'Intake', 'Sandbox', 'Plot Architect', 'Drafting', 'Drafting Engine',
               'Isolation Guardrail', 'Revision Engine', 'Rewrite Engine'}


class TrialAccessBlocked(PermissionError):
    pass


def paid_account(row):
    if not row or ('email_verified' in row and not row.get('email_verified')):
        return False
    if 'license_active' in row and not row['license_active']:
        return False
    if row.get('license_status') is not None and str(row['license_status']).strip().lower() not in {'active','licensed','paid','permanent','lifetime'}:
        return False
    if row.get('purchase_status') is not None and str(row['purchase_status']).strip().lower() not in {'paid','complete','completed','active'}:
        return False
    if 'license_active' not in row and row.get('license_status') is None and row.get('purchase_status') is None:
        return bool(row.get('is_active'))
    return True


def trial_account(row):
    return bool(row and row.get('demo_expires_at') and not paid_account(row))


def require_trial(row, now=None):
    try:
        expiry = datetime.fromisoformat(str(row.get('demo_expires_at')).replace('Z','+00:00'))
        valid = bool(row.get('demo_active')) and expiry.tzinfo is not None and (now or datetime.now(timezone.utc)) < expiry
    except (ValueError, TypeError, AttributeError):
        valid = False
    if not valid:
        raise TrialAccessBlocked('Trial Access Blocked — your trial has expired or is inactive. Your saved project is preserved; upgrade to resume.')


def work_restricted(state):
    """Only legacy trial restrictions on permitted Stage 1–4 work are lifted."""
    return bool(state.get('demo_mode') and
                (state.get('export_view') or state.get('project_stage','Intake') not in WORK_STAGES))


def warning(st, feature):
    from uuid import uuid4
    scope='wbs_trial_block_'+uuid4().hex
    selector='body '+('.st-key-'+scope)*8
    with st.container(key=scope):
        st.markdown('<style>'+selector+' [data-testid="stAlertContainer"]{background:#7f1d1d!important;border:2px solid #ef4444!important;padding:12px!important;}'+selector+' [data-testid="stAlertContainer"] *{color:#fff!important;-webkit-text-fill-color:#fff!important;}</style>',unsafe_allow_html=True)
        st.error('**Trial Access Blocked**\n\nFull registration is required for: ' + str(feature) + '. Your saved trial project is preserved.')
        import re
        from urllib.parse import urlencode
        click=str(st.session_state.get('affitor_click_id') or '')
        url=UPGRADE_URL+('?'+urlencode({'client_reference_id':click}) if re.fullmatch(r'[A-Za-z0-9_-]{1,200}',click) else '')
        st.link_button('Upgrade to Full Registration', url)


def validate_snapshot(snapshot):
    from template_registry import FORMAT_OPTIONS
    if snapshot.get('active_format_id') not in dict(FORMAT_OPTIONS):
        raise TrialAccessBlocked('Trial Access Blocked — choose an available writing format.')
    if snapshot.get('project_stage','Intake') not in WORK_STAGES or snapshot.get('export_view'):
        raise TrialAccessBlocked('Trial Access Blocked — Stages 5 and 6 require full registration.')
    if snapshot.get('imported_source_text') or snapshot.get('version_source_mode') in {'Replacement Draft / Manuscript','Existing Draft / Manuscript'} or snapshot.get('starting_source_mode') in {'Replacement Draft / Manuscript','Existing Draft / Manuscript'}:
        raise TrialAccessBlocked('Trial Access Blocked — importing an existing manuscript requires full registration.')


def resume_stage(snapshot):
    stage = snapshot.get('trial_resume_stage') or snapshot.get('project_stage') or 'Intake'
    return stage if stage in WORK_STAGES else 'Intake'


class TrialUI:
    """Prevent restricted imports/downloads and show an upgrade on selection."""
    def __init__(self, ui):
        self.ui = ui
    def __getattr__(self, name):
        return getattr(self.ui, name)
    @property
    def session_state(self):
        return self.ui.session_state
    def file_uploader(self, label, *args, **kwargs):
        if not any(word in str(label).lower() for word in ('manuscript','draft')):
            return self.ui.file_uploader(label,*args,**kwargs)
        warning(self.ui, 'Import Existing Manuscript')
        return None
    def download_button(self, label, *args, **kwargs):
        # Do not hand downloadable data to Streamlit's media store.
        allowed = {k:v for k,v in kwargs.items() if k in {'key','use_container_width','type'}}
        if self.ui.button(str(label) + ' 🔒', **allowed):
            warning(self.ui, 'Print, export and manuscript downloads')
        return False
    def button(self, label, *args, **kwargs):
        text = str(label).lower()
        blocked = ('save' in text and any(x in text for x in ('new version','as new','this version')))
        blocked = blocked or any(x in text for x in ('print','export','download','version manager'))
        if blocked:
            kwargs['disabled'] = False
            if self.ui.button(label, *args, **kwargs):
                warning(self.ui, str(label))
            return False
        return self.ui.button(label, *args, **kwargs)
