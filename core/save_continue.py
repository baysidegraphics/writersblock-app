"""Universal explicit save/navigation UI over existing owned checkpoint services."""
from core.stage_navigation import saved_project_review
from copy import deepcopy
from contextlib import nullcontext, contextmanager

STAGES={'concept_development':('Storyline','Sandbox',2),'plot_architecture':('Plot','Plot Architect',3),
        'scene_scripting':('Scenes','Isolation Guardrail',4),'editorial_review':('Editorial Changes','Publisher Assessment',4),
        'publisher_assessment':('Assessment','Isolation Guardrail',4),'final_manuscript':('Manuscript',None,5)}
MODES=('Save Current Changes','Save as New Version')
REPLACED={'wbs_stage1_save_or_continue','wbs_stage2_save_current','wbs_stage2_save_new',
 'wbs_stage2_saved_continue','wbs_stage2_saved_choice_only_continue','wbs_stage2_novel_saved_continue',
 'bio_to_review','edu_to_review','wbs_skip_optional_assessment'}


class ScreenComplete(BaseException):
    """A format-owned presentation stop, not an authentication stop."""


class WorkingUI:
    """Retire exact redundant UI actions; distinct writing/approval actions pass through."""
    def __init__(self,ui,stage):self.ui=ui;self.stage=stage;self.main=None;self._editorial_form_key=None;self.can_approve=None
    def __getattr__(self,name):return getattr(self.ui,name)
    def _stage_notice(self,kind,body,**kwargs):
        if self.stage!='concept_development':return getattr(self.ui,kind)(body,**kwargs)
        from core.concept_sections import render_stage_notice
        # __getattr__ forwards to Streamlit, so keep the private counter local.
        index=self.__dict__.get('_stage_notice_index',0)
        self._stage_notice_index=index+1
        return render_stage_notice(self.ui,body,key=f'wbs_shared_notice_{self.stage}_{index}',
            icon=kwargs.get('icon'),width=kwargs.get('width','stretch'))
    def info(self,body,**kwargs):return self._stage_notice('info',body,**kwargs)
    def warning(self,body,**kwargs):return self._stage_notice('warning',body,**kwargs)
    @property
    def session_state(self):return self.ui.session_state
    def stop(self):raise ScreenComplete()
    @contextmanager
    def form(self,key,*a,**kw):
        # Editorial text must reach session state before the external SAVE
        # button. Preserve the distinct existing correction submit action.
        if str(key).startswith('wbs_stage4_entire_story_editor_'):
            with self.ui.container(border=True):
                self._editorial_form_key=str(key)
                try:yield
                finally:self._editorial_form_key=None
        else:
            with self.ui.form(key,*a,**kw):yield
    def form_submit_button(self,label,*a,**kw):
        key=getattr(self,'_editorial_form_key',None)
        if key:
            kw['key']=key+'_corrections_submit'
            return self.ui.button(label,*a,**kw)
        return self.ui.form_submit_button(label,*a,**kw)
    def columns(self,spec,*a,**kw):
        result=self.ui.columns(spec,*a,**kw)
        if self.main is None and isinstance(spec,(list,tuple)) and list(spec)==[2.65,1.15]:self.main=result[0]
        return result
    def popover(self,label,*a,**kw):
        if self.stage=='scene_scripting' and str(label).startswith('Save Scene ') and 'And Continue To' in str(label):
            # Existing scene selection and universal Continue own navigation.
            # The explicit next-scene generation action remains available.
            return nullcontext()
        return self.ui.popover(label,*a,**kw)
    def button(self,label,*a,**kw):
        key=str(kw.get('key') or '')
        if self.stage=='scene_scripting':
            if (key=='wbs_ss_save_stage' or key.startswith('wbs_ss_save_return_integrity_')
                    or (key.startswith('format_field_structure_') and key.endswith('_save_complete'))):
                return False
            if key.startswith('wbs_ss_go_'):
                if '_generate_' not in key:return False
                blocked=bool(self.can_approve and not self.can_approve())
                kw['disabled']=bool(kw.get('disabled') or blocked)
                clicked=self.ui.button(label,*a,**kw)
                return bool(clicked and not blocked)
        if key in REPLACED or key.startswith('wbs_save_edited_source_'):return False
        if key=='generate_sandbox_paths':
            # No unusable writing action above SAVE before account activation.
            # Authenticated writing/generation and its approval gates stay intact.
            if not (self.session_state.get('licensed') or self.session_state.get('demo_mode')):return False
            if str(label).startswith('Continue'):return False
        approval=key.startswith('wbs_stage4_accept_') or key=='wbs_ss_save_stage' or key.endswith('_accept_review')
        blocked=bool(approval and self.can_approve and not self.can_approve())
        if blocked:
            kw['disabled']=True;kw.pop('on_click',None)
        clicked=self.ui.button(label,*a,**kw)
        if blocked:return False
        if clicked and self.stage=='plot_architecture' and key.startswith('wbs_stage2_select_'):
            state=self.session_state
            state['_wbs_universal_plot_scope']=(state.get('active_format_id'),str(state.get('current_project_id') or ''),str(state.get('_wbs_active_saved_session_row_id') or ''))
        return clicked
    def markdown(self,value,*a,**kw):
        if 'text-align:center' in str(value) and '>Save To Revision<' in str(value):return
        return self.ui.markdown(value,*a,**kw)


def concept_bottom_columns(st):
    """Do not lay out an empty row for the retired Concept save controls.

    The format-owned generation button, when needed, still renders normally.
    Protected legacy/inspection renderers keep their existing columns.
    """
    if isinstance(st,WorkingUI) and st.stage=='concept_development':
        return nullcontext(),nullcontext()
    return st.columns(2,gap='small')


def scene_bottom_columns(st):
    """No empty row for replaced scene save/navigation actions."""
    if isinstance(st,WorkingUI) and st.stage=='scene_scripting':
        return nullcontext(),nullcontext()
    return st.columns(2,gap='small')


def stage_for(name,state):
    if name=='editorial_review' and state.get('export_view'):return 'final_manuscript'
    return name if name in STAGES else None


def prepare(context,name):
    stage=stage_for(name,context['st'].session_state)
    if not stage or context['st'].session_state.get('show_saved_version_manager'):return None
    ui=WorkingUI(context['st'],stage);context['st']=ui
    context['_wbs_universal_stage']=stage
    ui.can_approve=lambda:clean(context,stage)
    context['render_save_as_named_version_control']=lambda *a,**kw:None
    return stage


def scope(state,stage):
    return '_wbs_save_continue_'+stage+'_'+str(state.get('current_project_id') or 'new')+'_'+str(state.get('_wbs_active_saved_session_row_id') or 'draft')


def candidate(context,stage):
    """Collect active buffers without mutating state or writing anything."""
    state=context['st'].session_state;out=deepcopy(context['get_project_session_snapshot']())
    fmt=state['active_format_id']
    from core.project_state import completed_scene_blocks
    from core.saved_scene_state import session_owner
    from core.manuscript_structure import values,canonical_plan,unit_plan,KEY
    from core.structure_ui import widget_key
    writing=completed_scene_blocks(out);edited={}
    if stage=='concept_development' and state.get('version_source_mode')=='Saved Manuscript':
        old=str(state.get('saved_version_source_text') or '').strip()
        key='wbs_saved_source_edit_'+fmt+'_'+context['get_text_signature'](old)[:12]
        if key in state:
            text=str(state[key])
            if not text.strip():raise ValueError('Storyline source cannot be empty.')
            out['saved_version_source_text']=text;out['saved_version_source_word_count']=context['count_words'](text)
    if stage=='plot_architecture':
        selected=state.get('_wbs_stage2_pending_path')
        active=(fmt,str(state.get('current_project_id') or ''),str(state.get('_wbs_active_saved_session_row_id') or ''))
        if selected and tuple(state.get('_wbs_universal_plot_scope') or ())==active:
            options=state.get('sandbox_slates') or {};text=options.get(selected)
            if not isinstance(text,str) or not text.strip():raise ValueError('Choose a plot with saved source text.')
            out['chosen_option']=selected;out['chosen_option_text']=text
            if str(state.get('chosen_option') or '').split(':',1)[0]!=selected:out['plot_outline']=None
    if stage in {'scene_scripting','editorial_review'}:
        prefix=widget_key(state,'')
        buffers=state.get(prefix+'text_buffers') or {}
        edited.update({int(n):str(t) for n,t in buffers.items()})
        if fmt=='short_story' and tuple(state.get('_wbs_ss_editor_identity') or ())==(str(state.get('_wbs_active_saved_session_row_id') or ''),str(state.get('current_project_id') or ''),session_owner(state)):
            edited.update({int(n):str(t) for n,t in (state.get('_wbs_ss_edit_buffers') or {}).items()})
            key=state.get('_wbs_ss_editor_widget_key');n=state.get('_wbs_ss_selected')
            if key and key in state and n:edited[int(n)]=str(state[key])
        if fmt in {'biography_memoir','childrens_interactive_educational'}:
            from core.format_services import key
            kind='chapter' if fmt=='biography_memoir' else 'unit'
            n=state.get(key(context,fmt,kind+'_selected'))
            k=key(context,fmt,kind+'_text_'+str(n))
            if n and k in state:edited[int(n)]=str(state[k])
        if stage=='editorial_review':
            source=str(state.get('current_draft_output') or '').strip()
            tag=str(state.get('current_project_id') or '')+'_'+str(state.get('_wbs_active_saved_session_row_id') or '')+'_'+context['get_text_signature'](source)[:18]
            for n in writing:
                key='wbs_stage4_edit_scene_'+str(n)+'_'+tag
                if key in state:edited[n]=str(state[key])
        changed={n:t for n,t in edited.items() if t!=str(writing.get(n,''))}
        if changed:
            if any(not t.strip() for t in changed.values()):raise ValueError('Scenes cannot be saved as empty text.')
            assembled='\n\n'.join(writing[n] for n in sorted(writing))
            if fmt in {'podcast_script','screenplay','stage_play'}:
                from importlib import import_module
                ordered_text=import_module('formats.'+fmt+'.scenes').ordered_text
                assembled=ordered_text(out,writing)
            manuscript=str(out.get('current_draft_output') or '')
            # The original Short Story saver keeps an identified source intact
            # during partial writing. Never treat an arbitrary mismatched
            # manuscript as that source, and never combine input with scenes.
            protected_source=bool(stage=='scene_scripting' and fmt=='short_story' and manuscript.strip()
                and manuscript in {str(out.get(k) or '') for k in ('saved_version_source_text','imported_source_text')})
            if manuscript!=assembled and not protected_source:
                raise ValueError('Saved manuscript and scene mapping differ. Use the existing mapping controls first; nothing was overwritten.')
            writing.update(changed);out['scene_blocks']=writing
            if not protected_source or set(writing)=={1,2,3,4}:
                out['current_draft_output']='\n\n'.join(writing[n] for n in sorted(writing))
                if fmt in {'podcast_script','screenplay','stage_play'}:out['current_draft_output']=ordered_text(out,writing,state.get(prefix+'working_plan'))
            for k in ('project_integrity_report','project_integrity_source_signature','project_integrity_status'):out[k]=None
        plan=state.get(prefix+'working_plan')
        if plan is not None:
            canonical=canonical_plan(out,plan,writing=writing)
            current=values(out);old=current.get(KEY)
            new={**(old or {}),'format_id':fmt,'version':1,'units':canonical}
            if new!=old:
                current[KEY]=new;current.pop('structure_editorial_approval',None)
                out['format_template_values']={**(out.get('format_template_values') or {}),fmt:current}
                if fmt in {'podcast_script','screenplay','stage_play'}:
                    from importlib import import_module
                    ordered_text=import_module('formats.'+fmt+'.scenes').ordered_text
                    out['current_draft_output']=ordered_text(out,writing,canonical)
                    for k in ('project_integrity_report','project_integrity_source_signature','project_integrity_status'):out[k]=None
        # Explicit picture-book page-turn buffers have their own verified commit
        # function. Keep that distinct control; never synthesize pagination here.
        if fmt=='childrens_picture_book':
            from formats.childrens_picture_book.page_images import data as page_layout_data
            from core.saved_scene_state import saved_snapshot_for_session
            if page_layout_data(state).get('page_images',{})!=page_layout_data(saved_snapshot_for_session(state)).get('page_images',{}):
                raise ValueError('Save Page Layouts on the Page Image Placement page before saving or continuing.')
            from formats.childrens_picture_book.page_turns import working_key,author_source
            if state.get(working_key(state),author_source(state))!=author_source(state):
                raise ValueError('Save the page-turn manuscript with its existing page controls before saving this revision.')
    if stage=='publisher_assessment':
        prefix='_wbs_publisher_review_'+str(state.get('current_project_id'))+'_'
        review={str(k):v for k,v in state.items() if str(k).startswith(prefix) and isinstance(v,(str,bool))}
        if review:out['publisher_review_state']=review
    return out


def clean(context,stage):
    from core.saved_scene_state import saved_snapshot_for_session
    state=context['st'].session_state;saved=saved_snapshot_for_session(state)
    if not saved.get('current_project_id') or state.get(scope(state,stage)+'_failed'):return False
    try:return context['wbs_save_state_signature'](candidate(context,stage))==context['wbs_save_state_signature'](saved)
    except (ValueError,TypeError,KeyError):return False


def continuation_ready(context,stage):
    if stage!='publisher_assessment':return clean(context,stage) and requirements(context,stage)
    # An optional checklist/consent is not manuscript work and need not be
    # saved or generated to skip assessment. All source/layout changes and
    # the exact current Stage 4 approval remain mandatory.
    if not requirements(context,stage):return False
    if not context['wbs_editorial_ready_for_assessment']():return False
    from core.saved_scene_state import saved_snapshot_for_session
    state=context['st'].session_state;saved=saved_snapshot_for_session(state)
    if not saved.get('current_project_id'):return False
    try:
        work=candidate(context,stage)
        work['publisher_review_state']=saved.get('publisher_review_state')
        return context['wbs_save_state_signature'](work)==context['wbs_save_state_signature'](saved)
    except (ValueError,TypeError,KeyError):return False


def requirements(context,stage):
    state=context['st'].session_state;fmt=state['active_format_id']
    if state.get('demo_mode') and fmt=='poetry':
        from formats.poetry.state import values,validate
        if stage=='plot_architecture':
            raw=values(state)
            return bool(str(raw.get('architecture') or '').strip())
        if stage=='scene_scripting':return not validate(state,complete=True)
    if stage=='concept_development':
        from core.extended_concept import _can_save_source
        from core.starting_storyline_preview import starting_storyline_text
        return bool(context['get_project_title']() and starting_storyline_text(state).strip() and _can_save_source(state) and not context['wbs_validate_setup_for_save'](context['get_project_session_snapshot']()))
    if stage=='plot_architecture':
        if fmt in {'biography_memoir','childrens_interactive_educational'}:
            from core.format_services import data
            field='chapters' if fmt=='biography_memoir' else 'units'
            rows=data(state,fmt).get(field) or []
            number,detail=('chapter_number','focus') if fmt=='biography_memoir' else ('unit_number','learning_goal')
            expected='\n'.join(str(r.get(number))+'. '+str(r.get('title'))+' — '+str(r.get(detail) or '') for r in rows)
            return bool(rows and state.get('chosen_option_text')==expected)
        choice=str(state.get('chosen_option') or '').split(':',1)[0].strip()
        text=str(state.get('chosen_option_text') or '')
        options=state.get('sandbox_slates') or {}
        return bool(choice and text.strip() and (options.get(choice)==text or (fmt=='novel_prose_novella' and not options)))
    if stage=='scene_scripting':
        from core.project_state import completed_scene_blocks
        writing=completed_scene_blocks(state)
        assembled=context['scene_manuscript'](writing)
        if fmt in {'podcast_script','screenplay','stage_play'}:
            from importlib import import_module
            ordered_text=import_module('formats.'+fmt+'.scenes').ordered_text
            assembled=ordered_text(state,writing)
        if not writing or assembled!=str(state.get('current_draft_output') or ''):return False
        if fmt=='short_story':return bool(state.get('plot_outline')) and set(writing)=={1,2,3,4}
        if fmt in {'biography_memoir','childrens_interactive_educational'}:
            from core.format_services import data
            field,idkey=('chapters','chapter_number') if fmt=='biography_memoir' else ('units','unit_number')
            rows=data(state,fmt).get(field) or []
            return bool(rows and {int(r[idkey]) for r in rows}<=set(writing))
        from core.manuscript_structure import canonical_plan,unit_plan,configured
        if configured(state):
            try:canonical_plan(state,unit_plan(state),complete=True);return True
            except (ValueError,TypeError):return False
        from core.registry import get_format
        from importlib import import_module
        planned=import_module('formats.'+fmt+'.scenes').outline_parts(state.get('plot_outline') or '')
        return bool(planned and set(planned)<=set(writing))
    if stage=='editorial_review':
        if fmt=='novel_prose_novella':
            from formats.novel_prose_novella.review_controls import report_status
            if report_status(state)!='PASS':return False
        return bool(context['wbs_editorial_ready_for_assessment']())
    if stage in {'publisher_assessment','final_manuscript'}:return bool(context['wbs_stage4_final_access_ready']())
    return False


def save(context,stage,mode):
    """One explicit existing persistence call. Refusal restores applied state."""
    st=context['st'];state=st.session_state;identity=scope(state,stage)
    if stage=='publisher_assessment' and state.get('active_format_id') in {'short_story','novel_prose_novella'}:
        callback=context.get('_wbs_stage5_save_assessment')
        if callback is None:
            st.warning('Load the verified publisher assessment page before saving.');return False
        return callback()
    if mode not in MODES:return False
    if state.get('demo_mode') and (mode==MODES[1] or stage in {'publisher_assessment','final_manuscript'}):
        from core.trial_access import warning
        warning(st,'Additional revisions and Stages 5–6');return False
    if stage=='editorial_review' and state.get('active_format_id')=='novel_prose_novella':
        try:
            from formats.novel_prose_novella.review_controls import save_approval
            result=save_approval(context)
        except (ValueError,RuntimeError) as exc:st.error(str(exc));return False
        st.success('Editorial approval saved. Continue is a separate action.');return result
    from core.registry import get_format
    try:
        proposed=candidate(context,stage)
        validator=getattr(get_format(state['active_format_id']),'validate_snapshot',None)
        errors=validator(proposed) if validator else []
        if errors:raise ValueError('; '.join(errors))
    except (ValueError,TypeError,KeyError) as exc:
        state[identity+'_failed']=True;st.error(str(exc));return False
    keys=set(context['WBS_WRITER_CHANGE_KEYS'])|{'publisher_review_state','saved_version_source_word_count'}
    missing=object();before={k:deepcopy(state.get(k)) if k in state else missing for k in keys}
    try:
        for k in keys:
            if k in proposed:state[k]=proposed[k]
        result=context['save_current_project_session_to_supabase'](
            version_name=state.get('project_version_name') or 'Original',save_as_new_version=mode==MODES[1])
        if not result:raise ValueError('The save was refused or not confirmed. Your editor buffers are retained; no stage was advanced.')
    except Exception as exc:
        for k,v in before.items():
            if v is missing:state.pop(k,None)
            else:state[k]=v
        state[identity+'_failed']=True;st.error(str(exc));return False
    state.pop(identity+'_failed',None)
    if stage in {'scene_scripting','editorial_review'} and state['active_format_id']=='short_story':
        # New scene-source hashes create fresh widgets on rerun. Seed those
        # widgets from the successful save, never an older pre-save buffer.
        from core.project_state import completed_scene_blocks
        state['_wbs_ss_edit_buffers']=deepcopy(completed_scene_blocks(state))
        state['_wbs_ss_db_scene_baseline']=deepcopy(completed_scene_blocks(state))
        state['_wbs_ss_initial_loaded_blocks']=deepcopy(completed_scene_blocks(state))
    if stage in {'concept_development','plot_architecture'} or (stage=='scene_scripting' and requirements(context,stage)):
        state['_wbs_unlocked_saved_stage']=max(int(state.get('_wbs_unlocked_saved_stage') or 1),STAGES[stage][2])
    if stage=='concept_development':
        state['_wbs_stage1_continue_approval']=(str(state.get('current_project_id') or ''),state['active_format_id'],str(state.get('_wbs_last_saved_work_signature') or ''))
    if stage=='plot_architecture':
        for k in ('_wbs_stage2_pending_path','_wbs_stage2_choose_new','_wbs_stage2_regen_unsaved','_wbs_stage2_regen_preview'):state.pop(k,None)
    if stage=='final_manuscript' and state.get('active_format_id')=='novel_prose_novella' and clean(context,stage) and requirements(context,stage):
        result=context['save_manuscript_checkpoint'](status='FINAL',stage_label='Manuscript Output',source_stage='final_output')
        if result.get('status') not in {'saved','unchanged'}:st.error('Final manuscript checkpoint was not confirmed.');return False
    st.success(STAGES[stage][0]+' saved. Continue is a separate action.')
    return True


def continue_stage(context,stage):
    from core.stage_navigation import saved_project_review
    if stage in {'editorial_review','publisher_assessment'} and saved_project_review(context['st'].session_state):
        context['wbs_request_stage_change']('Publisher Assessment' if stage=='editorial_review' else 'Isolation Guardrail',export_view=stage=='publisher_assessment')
        return True
    if context['st'].session_state.get('demo_mode') and stage in {'editorial_review','publisher_assessment','final_manuscript'}:
        from core.trial_access import warning
        warning(context['st'],'Stages 5–6');return False
    if stage=='final_manuscript' or not continuation_ready(context,stage):return False
    if stage in {'concept_development','plot_architecture','scene_scripting'}:
        state=context['st'].session_state
        state['_wbs_unlocked_saved_stage']=max(int(state.get('_wbs_unlocked_saved_stage') or 1),STAGES[stage][2])
    if stage=='concept_development' and context['st'].session_state.get('active_format_id')=='podcast_script':
        from formats.podcast_script.concept_paths import continue_from_concept
        return continue_from_concept(context)
    if stage=='concept_development' and context['st'].session_state.get('active_format_id')=='screenplay':
        from formats.screenplay.concept_paths import continue_from_concept
        return continue_from_concept(context)
    if stage=='concept_development' and context['st'].session_state.get('active_format_id')=='stage_play':
        from formats.stage_play.concept_paths import continue_from_concept
        return continue_from_concept(context)
    if stage=='concept_development' and context['st'].session_state.get('active_format_id')=='standard_manuscript':
        from formats.standard_manuscript.concept_paths import continue_from_concept
        return continue_from_concept(context)
    if stage=='concept_development' and context['st'].session_state.get('active_format_id')=='youtube_shorts':
        from formats.youtube_shorts.concept_paths import continue_from_concept
        return continue_from_concept(context)
    if stage in {'editorial_review','publisher_assessment'}:
        from core.stage_navigation import after_approval
        return after_approval(context,4 if stage=='editorial_review' else 5)
    state=context['st'].session_state;destination=STAGES[stage][1]
    context['wbs_request_stage_change'](destination,export_view=stage=='publisher_assessment')
    return True


def render(context,stage,*,footer_outside_content=False):
    st=context['st'];state=st.session_state
    raw=st.ui if isinstance(st,WorkingUI) else st
    main=st.main if isinstance(st,WorkingUI) and not footer_outside_content else None
    with main if main is not None else nullcontext():
        with raw.container(key='wbs_save_continue_footer',gap='small'):
            if stage!='concept_development':
                from core.word_count import working_content
                try:
                    working=working_content(context,stage)
                    if stage=='concept_development' and state.get('active_format_id')=='short_story':
                        from formats.short_story.storyline_word_count import working_count
                        st.caption(f'Working Storyline Word Count: {working_count(context):,}')
                    elif not (stage in {'plot_architecture','scene_scripting','editorial_review','publisher_assessment','final_manuscript'} and state.get('active_format_id')=='novel_prose_novella'):
                        st.caption(f'{working.source}: {working.words:,} Â· includes unsaved edits')
                except (ValueError,TypeError,KeyError):
                    if not (stage in {'plot_architecture','scene_scripting','editorial_review','publisher_assessment','final_manuscript'} and state.get('active_format_id')=='novel_prose_novella'):
                        st.caption('Working Word Count: unavailable until the active source/mapping is valid.')
            columns=raw.columns([1.5,.65,1.7]) if stage!='final_manuscript' else raw.columns([1.5,.65])
            ident=scope(state,stage)
            mode=MODES[0]  # Default save action; retain the existing SAVE/Continue columns.
            with columns[1]:clicked=raw.button('SAVE',key=ident+'_save',type='primary',use_container_width=True,disabled=False)
            if clicked and save(context,stage,mode):raw.rerun()
            if stage!='final_manuscript' and not (stage=='editorial_review' and state.get('active_format_id')=='short_story'):
                ready=continuation_ready(context,stage) or (stage in {'editorial_review','publisher_assessment'} and saved_project_review(state))
                with columns[2]:go=raw.button('Continue To Final Manuscript' if stage=='publisher_assessment' and state.get('active_format_id')=='short_story' else 'Continue to Next Stage →',key=ident+'_continue',use_container_width=True,disabled=not ready and not (state.get('demo_mode') and stage=='editorial_review'))
                if go:continue_stage(context,stage)
            elif stage=='editorial_review' and state.get('active_format_id')=='short_story':
                from core.stage_navigation import short_story_review_ready
                with columns[2]:
                    go=raw.button('Continue to Publisher & Market Readiness',key=ident+'_ss_publisher_continue',use_container_width=True,disabled=not (state.get('demo_mode') or short_story_review_ready(context) or saved_project_review(state)))
                if go and state.get('demo_mode'):
                    from core.trial_access import warning
                    warning(raw,'Stage 5 — Publisher & Market Readiness')
                elif go and (short_story_review_ready(context) or saved_project_review(state)):
                    context['wbs_request_stage_change']('Publisher Assessment',export_view=False)
            elif stage=='final_manuscript' and state.get('active_format_id')!='novel_prose_novella' and raw.button('Save Final Manuscript',key=ident+'_final_checkpoint',disabled=not(clean(context,stage) and requirements(context,stage))):
                try:
                    result=context['save_manuscript_checkpoint'](status='FINAL',stage_label='Manuscript Output',source_stage='final_output')
                    if result.get('status') not in {'saved','unchanged'}:raw.error('Final manuscript checkpoint was not confirmed.')
                    elif not context['save_current_project_session_to_supabase']():raw.warning('Final checkpoint saved, but its project metadata was not confirmed; no stage advanced.')
                    else:raw.success('Final manuscript checkpoint saved. Print and export controls remain above.')
                except Exception as exc:raw.error('Final manuscript checkpoint was not confirmed: '+str(exc))

    if stage=='editorial_review' and state.get('active_format_id')=='short_story':
        with main if main is not None else nullcontext():
            from core.stage_navigation import short_story_review_destinations
            short_story_review_destinations(context,raw)
