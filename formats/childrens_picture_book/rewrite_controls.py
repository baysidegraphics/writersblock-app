"""Picture-book page controls, using the existing page-turn save and rewrite path."""
from core.writer_credit_runtime import generate_content as credit_generate, action_scope
from copy import deepcopy
from .page_turns import author_source, working_key, pages, rewrite_page, TOKEN, save
from core.structure_ui import widget_key

MODES = ['Creative Page / Spread Rewrite', 'Simplify Language for Target Age',
         'Improve Read-Aloud Flow', 'Strengthen Rhythm and Repetition', 'Improve Rhyme',
         'Improve Character Dialogue', 'Strengthen Emotional Engagement',
         'Improve Page-Turn Anticipation', 'Strengthen Text and Illustration Balance',
         'Reinforce Story Message']
LENGTHS = ['Keep Current Length', 'Shorten Text', 'Expand Text', 'Fit Selected Page / Spread']
TREATMENTS = ['Use Current Project Style', 'Narration Forward', 'Balanced Narration and Dialogue',
              'Dialogue Forward', 'Simple Read-Aloud Style', 'Rhythmic and Repetitive Style']


def preview(context, source, numbers, options):
    """Return a proposal only. Neither the working text nor any image data is written."""
    state = context['st'].session_state
    if options['direct']:
        replacements = TOKEN.split(options['direction'])
        if len(replacements) != len(numbers) or not all(t.strip() for t in replacements):
            raise ValueError('Provide replacement text for each selected page, separated by [Page Turn] for a spread.')
    else:
        context['require_product_access']('rewrite')
        backend = state.get('backend')
        client = getattr(backend, 'client', None)
        model = getattr(backend, 'model_name', None)
        if client is None or not model:raise ValueError('The writing service is unavailable. Original text retained.')
        development = context['get_active_format_development_context']()
        from .page_budget import maximum
        limit = maximum(state)
        replacements = []
        for number in numbers:
            instruction = (
                'Rewrite this CHILDREN\'S PICTURE BOOK PAGE only. Return replacement story text only, '
                'without headings, commentary, page-turn markers or illustration instructions. '
                'Respect the project reading age, reading level, language, voice, rhythm and author instructions. '
                'Never regenerate, replace, delete or move illustrations or alter page boundaries. '
                f'Mode: {options["mode"]}. Target text length: {options["length"]}. '
                f'Narration / dialogue: {options["treatment"]}. '
                f'Preserve characters and story continuity: {options["continuity"]}. '
                f'Preserve existing illustration and page layout: {options["layout"]}. '
                f'Project development: {development}. Maximum words per page: {limit or "project requirements"}. '
                f'Author direction: {options["direction"]}. '
                f'Book context:\n{source}\n\nSELECTED PAGE {number}:\n{pages(source)[number-1]}')
            response = credit_generate(client.models, wbs_action='rewrite_unit',model=model, contents=instruction)
            replacements.append(str(getattr(response, 'text', '') or ''))
    proposal = source
    for number, replacement in zip(numbers, replacements):
        if not replacement.strip():raise ValueError('An empty rewrite was returned. Original text retained.')
        proposal = rewrite_page(proposal, number, lambda text, value=replacement: value)
    return dict(source=source, proposal=proposal, numbers=list(numbers), options=deepcopy(options))


def accept(state, proposal, source):
    if proposal['source'] != source:raise ValueError('The source text changed. Preview the rewrite again before accepting.')
    if len(pages(proposal['proposal'])) != len(pages(source)):raise ValueError('Page boundaries changed. Original text retained.')
    state[working_key(state)] = proposal['proposal']
    provenance_key = widget_key(state, 'picture_accepted_pages')
    provenance = state.get(provenance_key) or dict(source=author_source(state), numbers=[])
    provenance['numbers'] = sorted(set(provenance['numbers']) | set(proposal['numbers']))
    state[provenance_key] = provenance
    state[widget_key(state, 'editor_replacement')] = int(state.get(widget_key(state, 'editor_replacement'), 0)) + 1


def render(context):
    st = context['st']; state = st.session_state; key = working_key(state)
    context['_picture_rewrite_reconcile'] = preserve_associations
    source = state.setdefault(key, author_source(state)); parts = pages(source)
    left, right = st.columns(2, gap='small')
    with left, st.expander('Page / Spread Management', expanded=False):
        unit = st.radio('Edit', ['Page', 'Spread'], horizontal=True, key=widget_key(state, 'picture_edit_unit'))
        choices = list(range(1, len(parts)+1)) if unit == 'Page' else list(range(1, (len(parts)+1)//2+1))
        selected = st.selectbox('Page selection' if unit == 'Page' else 'Spread selection', choices,
                                key=widget_key(state, 'picture_selected_'+unit.lower()))
        numbers = [selected] if unit == 'Page' else list(range(selected*2-1, min(selected*2, len(parts))+1))
        if st.button('Open Full Story / Page Turn Editor', key=widget_key(state, 'picture_full_editor')):
            state[widget_key(state, 'picture_full_editor_open')] = True; st.rerun()
    with right, st.expander('Page Layout Selection', expanded=False):
        from .recovered_spread_layout import render as recovered_layout
        recovered_layout(context)
        from .page_images import ready
        if st.button('Open Page Image Placement', key='wbs_picture_images_open', disabled=not ready(state)):
            from .image_placement_ui import route
            route(context, 'images')
    if state.get(widget_key(state, 'picture_full_editor_open')):
        if st.button('Return to Page / Spread Rewrite', key=widget_key(state, 'picture_full_editor_return')):
            state[widget_key(state, 'picture_full_editor_open')] = False; st.rerun()
        from .page_turn_ui import editor
        editor(context); return
    # Illustrated pages retain their native full-width preview, outside text columns.
    with st.expander('Selected Illustrated Page / Spread Preview', expanded=False):
        from .page_images import preview as image_preview
        from core.saved_scene_state import saved_snapshot_for_session
        snapshot = saved_snapshot_for_session(state)
        preview_columns=st.columns(2) if len(numbers)==2 else [st.container()]
        for column,number in zip(preview_columns,numbers):
            with column:image_preview(st, snapshot, number, pages(author_source(snapshot))[number-1])
    editor_col, rewrite_col = st.columns([.6, .4], gap='medium')
    proposal_key = widget_key(state, 'picture_page_proposal')
    with editor_col, st.container(key='wbs_picture_current_work', border=False):
        st.subheader('Picture Book Editor')
        for number in numbers:
            st.markdown('**Page '+str(number)+'**')
            st.text(parts[number-1])
        st.markdown('<p class="wbs-picture-rewrite-explanation">Working page text. Accept a preview, then SAVE to retain the revision. Illustrations and page layout remain associated with their pages.</p>', unsafe_allow_html=True)
        if st.button('Save Page / Spread Text', type='primary', key=widget_key(state, 'save_page_story')):
            try:save_working(context)
            except (ValueError, RuntimeError) as exc:st.error(str(exc))
            else:st.success('Accepted page text saved with its existing illustration and layout.');st.rerun()
    with rewrite_col, st.container(key='wbs_picture_rewrite_panel', border=False):
        st.subheader('Picture Book Rewrite Controls')
        mode = st.selectbox('Rewrite Mode', MODES, key=widget_key(state, 'picture_rewrite_mode'))
        length = st.selectbox('Target Text Length', LENGTHS, key=widget_key(state, 'picture_rewrite_length'))
        treatment = st.selectbox('Narration / Dialogue Treatment', TREATMENTS, key=widget_key(state, 'picture_rewrite_treatment'))
        continuity = st.checkbox('Preserve Characters and Story Continuity', value=True, key=widget_key(state, 'picture_keep_characters'))
        layout = st.checkbox('Preserve Existing Illustration and Page Layout', value=True, key=widget_key(state, 'picture_keep_layout'))
        direct = st.checkbox('Direct Script Change / Obey My Instructions Exactly', key=widget_key(state, 'picture_direct'))
        direction = st.text_area('Specific Rewrite Direction (optional)', key=widget_key(state, 'picture_direction'), height=130)
        options = dict(mode=mode, length=length, treatment=treatment, continuity=continuity, layout=layout, direct=direct, direction=direction)
        if st.button('Preview Rewritten Page / Spread', type='primary', key=widget_key(state, 'picture_rewrite_preview'), use_container_width=True):
            try:state[proposal_key] = preview(context, source, numbers, options)
            except (ValueError, RuntimeError) as exc:st.error(str(exc))
        proposal = state.get(proposal_key)
        if proposal and proposal['numbers'] == numbers:
            st.text_area('Review Proposed Page / Spread', value='\n\n[Page Turn]\n\n'.join(pages(proposal['proposal'])[n-1] for n in numbers), disabled=True, height=220, key=widget_key(state, 'picture_proposal_'+__import__('hashlib').sha256(proposal['proposal'].encode()).hexdigest()[:12]))
            a, b = st.columns(2)
            with a:
                if st.button('Accept Rewrite', key=widget_key(state, 'picture_accept'), type='primary'):
                    try:accept(state, proposal, source)
                    except ValueError as exc:st.error(str(exc))
                    else:state.pop(proposal_key, None); st.rerun()
            with b:
                if st.button('Discard', key=widget_key(state, 'picture_discard')):state.pop(proposal_key, None);st.rerun()
        with st.expander('Edit Page Text Manually', expanded=False):
            manual = st.text_area('Page / Spread Text', value='\n\n[Page Turn]\n\n'.join(parts[n-1] for n in numbers), height=220, key=widget_key(state, 'picture_manual_'+__import__('hashlib').sha256((source+str(numbers)).encode()).hexdigest()[:12]))
            if st.button('Apply Text to Working Draft', key=widget_key(state, 'picture_manual_apply')):
                try:
                    proposal = preview(context, source, numbers, {**options, 'direct':True, 'direction':manual})
                    accept(state, proposal, source)
                except ValueError as exc:st.error(str(exc))
                else:state.pop(proposal_key, None);st.rerun()


def save_working(context):
    state = context['st'].session_state
    result = save({**context, '_picture_rewrite_reconcile':preserve_associations}, state.get(working_key(state), author_source(state)))
    state.pop(widget_key(state, 'picture_accepted_pages'), None)
    return result


def preserve_associations(state, old_source, new_source, old_layout, old_publication):
    """Retain page identity only for explicitly accepted, boundary-preserving rewrites."""
    record = state.get(widget_key(state, 'picture_accepted_pages')) or {}
    if record.get('source') != old_source:return
    old, new = pages(old_source), pages(new_source)
    accepted = set(record.get('numbers') or [])
    changed = {n for n,(a,b) in enumerate(zip(old,new),1) if a != b}
    if len(old) != len(new) or not changed <= accepted:return
    from .page_images import data, fingerprint, KEY
    layout = data(state)
    for number in changed:
        item = (old_layout.get('page_images') or {}).get(str(number))
        if item is not None:layout.setdefault('page_images', {})[str(number)] = {**deepcopy(item), 'page_hash':fingerprint(new[number-1])}
        anchor = 'picture-page-'+str(number)
        if anchor in (old_layout.get('positions') or {}):layout.setdefault('positions', {})[anchor] = deepcopy(old_layout['positions'][anchor])
    # Keep prior unassigned assets; discard only new quarantine entries for the
    # accepted same-page rewrites restored above.
    for key, index in (('unassigned_page_images','former_page'), ('unassigned_illustration_positions','former_anchor')):
        prior = deepcopy(old_layout.get(key) or [])
        additions = (layout.get(key) or [])[len(prior):]
        layout[key] = prior + [x for x in additions if str(x.get(index, '')).replace('picture-page-', '') not in {str(n) for n in changed}]
    state[KEY] = layout
    publication = state.get('publication_layout') or {}
    for ident,item in (old_publication.get('insertions') or {}).items():
        if str(item.get('unit')) in {str(n) for n in changed}:
            publication.setdefault('insertions', {})[ident] = deepcopy(item)
            (publication.get('unassigned_insertions') or {}).pop(ident, None)
    state['publication_layout'] = publication
