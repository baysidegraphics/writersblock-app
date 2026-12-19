"""Personal-API launch compatibility facade. Credit source retained separately."""
from contextlib import contextmanager
from core.personal_api import PersonalModels
def enabled(secrets):return False
def generate_content(models,*,wbs_action,**kwargs):
    if isinstance(models,PersonalModels):return models.generate_content(wbs_action=wbs_action,**kwargs)
    # Noncustomer isolated inspection clients retain their ordinary interface.
    return models.generate_content(**kwargs)
@contextmanager
def action_scope(models,action):
    if isinstance(models,PersonalModels):
        with models.action_scope(action):yield
    else:yield
def stage_estimates(st,stage):return
