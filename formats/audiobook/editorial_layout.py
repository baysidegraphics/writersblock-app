"""Audiobook editorial presentation over existing structure/integrity services."""
from copy import deepcopy
from core.structure_ui import profile,canonical_plan,unit_plan,widget_key,pending_edits,commit
from .stage_layout import heading_group

def render(context):
    st=context['st'];state=st.session_state;spec=profile(state['active_format_id'])
    if not spec['structured_editor']:return False
    context['render_project_title_banner']('step_5_script_lock')
    heading_group(st,'Complete Manuscript — Review & Correct','The full manuscript is shown in order with permanent narration-section labels. Edit any or all sections here, then click Save Manuscript Corrections once. No AI is used when saving; run Integrity after the save.')
    try:
        plan=canonical_plan(state,unit_plan(state),complete=True)
        from core.manuscript_structure import page_writing
        writing=page_writing(state)
        if '\n\n'.join(writing[n] for n in sorted(writing))!=str(state.get('current_draft_output') or ''):
            raise ValueError('The saved text units do not match the manuscript. No text was changed.')
    except (ValueError,TypeError) as exc:
        st.warning(str(exc));plan=[]
    if plan:
        source=str(state.get('current_draft_output') or '').strip()
        tag=str(state.get('current_project_id') or '')+'_'+str(state.get('_wbs_active_saved_session_row_id') or '')+'_'+context['get_text_signature'](source)[:18]
        titles=context['scene_outline_parts'](state.get('plot_outline') or '')
        for row in plan:
            n=row['unit_id'];title=str(titles.get(n,('','',''))[0] or row.get('title') or 'Narration section')
            st.subheader('Narration Section '+str(n)+' — '+title)
            st.text_area('Narration section '+str(n)+' text',value=writing.get(n,''),height=max(200,min(500,140+len(writing.get(n,'').split())//2)),key='wbs_stage4_edit_scene_'+str(n)+'_'+tag,disabled=bool(state.get('demo_mode')))
        if st.button('Save Manuscript Corrections',key='wbs_audiobook_save_manuscript_corrections',type='primary',use_container_width=True):
            from core.save_continue import save,MODES
            if save(context,'editorial_review',MODES[0]):st.rerun()
        st.markdown('<p class="wbs-audio-centered">'+str(len(source.split()))+' words · Narration sections assembled in order · No AI regeneration or change to the saved manuscript</p>',unsafe_allow_html=True)
        st.markdown('<p class="wbs-audio-centered">Complete manuscript is ready for Project Integrity review below. Final acceptance is located after the review results.</p>',unsafe_allow_html=True)
    if spec.get('explicit_page_turns'):
        from formats.childrens_picture_book.page_turns import render_pages
        render_pages(st,state)
    else:
        from core.publication_layout import render_preview
        if state['active_format_id']=='novel_prose_novella':
            from core.image_placement import controls
            from core.publication_layout import anchors
            controls(context,anchors(state))
        render_preview(st,state)
    st.caption('Structure checks use every planned '+spec['unit'].lower()+', not an assumed four-scene or novel-chapter count.')
    pending=pending_edits(state)
    if pending:st.warning('Unsaved text edits are retained in the editor. Save them before approving this revision.')
    if st.button('Return to '+spec['plural'].lower()+' editing',key=widget_key(state,'back_to_edit')):
        context['wbs_request_stage_change']('Plot Architect',export_view=False)
    st.subheader('🛡️ Project Integrity / Final Review')
    st.caption('Whole-manuscript quality control before Final Output. This review does not rewrite or alter your manuscript.')
    if st.button('Run Project Integrity Report',key='run_project_integrity_final_review'):
        try:
            from core.integrity_review import run
            run(context)
            st.rerun()
        except Exception:st.error('Integrity review failed or could not be saved. Approval remains blocked; retry when the review service is available.')
    from core.integrity_review import ready
    if ready(state,required=context['project_integrity_review_applies']()):st.success('**Project Integrity Review: PASS**')
    if state.get('project_integrity_report'):
        report=state['project_integrity_report']
        if spec.get('explicit_page_turns'):
            from formats.childrens_picture_book.page_turns import TOKEN
            report=TOKEN.sub('\n\n---\n\n',report)
        st.markdown(context['render_project_integrity_report_html'](report),unsafe_allow_html=True)
    heading_group(st,'For Final Editorial Acceptance, Check Each Button Below','Confirm the saved project title, completed narration sections and current Integrity Report. Existing approval requirements and revision identity are preserved.')
    title_ok=st.checkbox('I confirm the saved project title.',key=widget_key(state,'accept_title'))
    text_ok=st.checkbox('I reviewed all '+spec['plural'].lower()+' and the complete manuscript.',key=widget_key(state,'accept_text'))
    required=context['project_integrity_review_applies']()
    from core.integrity_review import ready
    valid_integrity=ready(state,required=required)
    if not valid_integrity:st.warning('Integrity validation is missing, failed, stale or unsaved. Approval remains blocked; any older report shown above is not current approval evidence.')
    integrity_ok=st.checkbox('I accept the current Integrity Report.',key=widget_key(state,'accept_integrity')) if required else True
    if st.button('Approve And Save Editorial Review',key=widget_key(state,'accept_review'),disabled=not bool(plan and title_ok and text_ok and integrity_ok and valid_integrity and not pending),type='primary'):
        try:commit(context,plan,accept=True)
        except (ValueError,RuntimeError) as exc:st.error(str(exc))
        else:
            from core.stage_navigation import after_approval
            after_approval(context,4)
    return True
