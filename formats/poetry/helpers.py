from core.format_services import approved_saved

def wbs_stage4_final_access_ready(context):return approved_saved(context['st'].session_state,'poetry')
def wbs_editorial_ready_for_assessment(context):return approved_saved(context['st'].session_state,'poetry')
def wbs_stage4_final_status(context,*a,**kw):
    ready=approved_saved(context['st'].session_state,'poetry')
    return {'manuscript':ready,'integrity':ready,'title':ready}
