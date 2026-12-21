"""Existing action facade; September credits adapted over HTTPS, personal fallback retained."""
from contextlib import contextmanager
from core.personal_api import PersonalModels
from core.funded_api import FundedModels

def enabled(secrets):return secrets.get('WBS_WRITER_CREDITS_ENABLED',False) is True

def generate_content(models,*,wbs_action,**kwargs):
    if isinstance(models,(PersonalModels,FundedModels)):return models.generate_content(wbs_action=wbs_action,**kwargs)
    return models.generate_content(**kwargs)

@contextmanager
def action_scope(models,action):
    if isinstance(models,FundedModels):
        with models.credit_action(action):yield
    elif isinstance(models,PersonalModels):
        with models.action_scope(action):yield
    else:yield

def stage_estimates(st,stage):return
