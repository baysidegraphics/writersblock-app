"""Grouped format selector presentation; returns existing canonical format IDs."""
from pathlib import Path
import hashlib
import streamlit as streamlit


GROUPS = (
    ('LITERARY WRITING', (
        ('short_story', 'Short Story'),
        ('novel_prose_novella', 'Novel / Novella'),
        ('biography_memoir', 'Biography / Autobiography / Memoir'),
        ('poetry', 'Poetry'),
    )),
    ('SCRIPT & PERFORMANCE WRITING', (
        ('screenplay', 'Screenplay'),
        ('stage_play', 'Stage Play / Theatre Script'),
        ('audiobook', 'Audiobook'),
        ('podcast_script', 'Podcast Script'),
        ('youtube_shorts', 'YouTube Shorts'),
    )),
    ("CHILDREN'S BOOKS", (
        ('childrens_picture_book', "Children's Picture Book"),
        ('childrens_interactive_educational', "Children's Interactive Educational Books"),
    )),
)

_HTML = '''<div class="format-picker">
<label class="format-label">Writing Format</label>
<button type="button" class="format-current" aria-haspopup="listbox" aria-expanded="false">
<span class="format-name"></span><span class="format-arrow" aria-hidden="true">⌄</span>
</button><div class="format-menu" popover="auto" role="listbox" aria-label="Writing Format"></div>
</div>'''

_JS = r'''
export default function(component) {
    const {parentElement, data, setTriggerValue} = component;
    const root = parentElement.querySelector('.format-picker');
    const button = root.querySelector('.format-current');
    const menu = root.querySelector('.format-menu');
    const name = root.querySelector('.format-name');
    const labels = new Map(data.groups.flatMap(group => group.items.map(item => [item.id, item.label])));
    name.textContent = labels.get(data.current) || data.current;
    menu.id = data.menuId;
    button.setAttribute('aria-controls', menu.id);
    button.setAttribute('aria-label', 'Writing Format: ' + name.textContent);
    const options = [];
    menu.replaceChildren();
    for (const group of data.groups) {
        const section = document.createElement('div');
        section.className = 'format-group';
        section.setAttribute('role', 'group');
        section.setAttribute('aria-label', group.title);
        const heading = document.createElement('div');
        heading.className = 'format-heading';
        heading.setAttribute('aria-hidden', 'true');
        heading.textContent = group.title;
        section.append(heading);
        for (const item of group.items) {
            const option = document.createElement('button');
            option.type = 'button';
            option.className = 'format-option';
            option.setAttribute('role', 'option');
            option.setAttribute('aria-selected', String(item.id === data.current));
            option.textContent = item.label;
            option.disabled = Boolean(item.disabled);
            option.onclick = () => {
                menu.hidePopover();
                button.focus();
                setTriggerValue('selected', {value: item.id, from: data.current});
            };
            if (!item.disabled) options.push(option);
            section.append(option);
        }
        menu.append(section);
    }
    function placeMenu() {
        const r = button.getBoundingClientRect();
        const width = Math.min(Math.max(r.width, 430), window.innerWidth - 24);
        const availableBelow = window.innerHeight - r.bottom - 16;
        const above = availableBelow < 560 && r.top > availableBelow;
        menu.style.width = width + 'px';
        menu.style.left = Math.max(12, Math.min(r.left, window.innerWidth - width - 12)) + 'px';
        menu.style.maxHeight = Math.min(560, above ? r.top - 16 : availableBelow) + 'px';
        menu.style.top = above ? 'auto' : r.bottom + 5 + 'px';
        menu.style.bottom = above ? window.innerHeight - r.top + 5 + 'px' : 'auto';
    }
    function openMenu(last = false) {
        placeMenu();
        menu.showPopover();
        const selected = menu.querySelector('[aria-selected="true"]');
        (last ? options.at(-1) : selected || options[0])?.focus();
    }
    button.onclick = () => menu.matches(':popover-open') ? menu.hidePopover() : openMenu();
    button.onkeydown = event => {
        if (['ArrowDown', 'ArrowUp'].includes(event.key)) {
            event.preventDefault(); openMenu(event.key === 'ArrowUp');
        }
    };
    menu.onkeydown = event => {
        const index = options.indexOf(menu.getRootNode().activeElement);
        let next;
        if (event.key === 'ArrowDown') next = (index + 1) % options.length;
        if (event.key === 'ArrowUp') next = (index + options.length - 1) % options.length;
        if (event.key === 'Home') next = 0;
        if (event.key === 'End') next = options.length - 1;
        if (next !== undefined) {event.preventDefault(); options[next].focus();}
        if (event.key === 'Escape' || event.key === 'Tab') {
            menu.hidePopover();
            if (event.key === 'Escape') {event.preventDefault(); button.focus();}
        }
    };
    menu.ontoggle = () => button.setAttribute('aria-expanded', String(menu.matches(':popover-open')));
    const onResize = () => {if (menu.matches(':popover-open')) placeMenu();};
    window.addEventListener('resize', onResize);
    return () => {window.removeEventListener('resize', onResize);};
}
'''

_picker = streamlit.components.v2.component(
    'wbs_grouped_writing_format', html=_HTML, js=_JS,
    css=(Path(__file__).resolve().parents[1] / 'themes/format_picker.css').read_text(encoding='utf-8'),
)


def select(st, current, *, key, label='Writing Format', label_visibility='visible'):
    """Render grouped choices without changing format adaptation or persistence."""
    from core.membership_access import edition
    trial=edition(st.session_state)=='trial'
    labels = {fmt: name for _, entries in GROUPS for fmt, name in entries}
    if current not in labels:
        # Historical hidden formats retain the native compatibility selector.
        from template_registry import selectable_formats
        items = selectable_formats(current)
        return st.selectbox(label, [fmt for fmt, _ in items],
                            index=[fmt for fmt, _ in items].index(current),
                            format_func=dict(items).__getitem__, key=key,
                            label_visibility=label_visibility)
    component_key = 'wbs_format_picker_' + hashlib.sha256(key.encode('utf-8')).hexdigest()[:20]
    result = _picker(
        key=component_key, height=70,
        data={'current': current, 'menuId': component_key + '_menu',
              'groups': [{'title': title, 'items': [{'id': fmt, 'label': name,'disabled':trial and fmt!='short_story'} for fmt, name in items]}
                         for title, items in GROUPS]},
        on_selected_change=lambda: None,
    )
    event = result.selected
    if isinstance(event, dict) and event.get('from') == current and event.get('value') in labels and (not trial or event.get('value')=='short_story'):
        chosen = event['value']
        st.session_state[key] = chosen
        return chosen
    return current
