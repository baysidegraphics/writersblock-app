"""Stage 3 illustration-ready planning, separate from stored art and exports."""
from copy import deepcopy
from html import escape
from .page_turns import author_source, pages, TOKEN, working_key
from core.manuscript_structure import values
from core.structure_ui import widget_key
from core.children_publication import SIZES, selected

KEY = 'picture_book_stage3_plan'
TITLES = {1:'Illustration Left',2:'Illustration Right',3:'Full Spread',4:'Illustrations Above',5:'Illustrations Below',6:'Mixed Layout'}
NATIVE = {1:'Illustration Left — Text Right',2:'Text Left — Illustration Right',3:'Two-Page Illustration — Text Overlay',4:'Full Illustration — Text Top',5:'Full Illustration — Text Bottom',6:'Spot Illustration — Open Text Area'}


def saved_plan(state):
    saved = values(state).get(KEY)
    if saved:return deepcopy(saved)
    result = dict(version=1,size=selected(state),page_count=32,layouts={},descriptions={})
    inverse = {v:k for k,v in NATIVE.items()}
    # Preserve original spread records verbatim; reconcile their concepts without
    # overwriting the legacy layout or manufacturing incompatible facing pages.
    result['legacy_spreads'] = deepcopy(state.get('picture_book_layout_spreads') or [])
    for spread in result['legacy_spreads']:
        number = int(spread.get('spread_number') or 0)
        layout = inverse.get(spread.get('template'))
        for page in (number*2-1,number*2):
            if not 1 <= page <= 32:continue
            if layout and layout != 3:result['layouts'][str(page)] = layout
            direction = str(spread.get('illustration_direction') or '')
            if direction:result['descriptions'][str(page)] = direction
    return result


def work(state):
    key = widget_key(state,'picture_planning_work')
    if key not in state:state[key] = saved_plan(state)
    return state[key]


def partner(number,count):
    # Native book pagination: the cover is recto; interior facing pages are
    # even/odd pairs. Neither cover nor final verso can start a full spread.
    other = number+1 if number%2==0 else number-1
    return other if 2 <= number < count and 2 <= other <= count else None


def assign(plan,number,layout):
    if not 1 <= number <= plan['page_count']:raise ValueError('Inactive pages cannot receive layout assignments.')
    if layout not in (0,*TITLES):raise ValueError('Unknown illustration layout.')
    updated = deepcopy(plan); layouts = updated['layouts']; old = layouts.get(str(number),0)
    facing = partner(number,plan['page_count'])
    if layout == 3:
        if facing is None:raise ValueError('Full Spread requires an interior pair of facing pages; the cover and last page remain single pages.')
        if layouts.get(str(facing),0) not in (0,3):raise ValueError('The facing page already has another layout. Clear that assignment before choosing Full Spread.')
        layouts[str(facing)] = 3
    elif old == 3 and facing is not None and layouts.get(str(facing)) == 3:
        layouts.pop(str(facing),None)
    if layout:layouts[str(number)] = layout
    else:layouts.pop(str(number),None)
    return updated


def validate(plan):
    if plan.get('size') not in SIZES or plan.get('page_count') not in (16,32):raise ValueError('Select a supported book size and 16 or 32 pages.')
    for number,layout in plan.get('layouts',{}).items():
        n = int(number)
        if not 1 <= n <= 32 or layout not in TITLES:raise ValueError('Invalid page layout assignment.')
        if n <= plan['page_count'] and layout == 3:
            other = partner(n,plan['page_count'])
            if other is None or plan['layouts'].get(str(other)) != 3:raise ValueError('A full-spread layout must use one coordinated facing-page pair.')
    return True


def counts(source,plan):
    return dict(words=sum(len(p.split()) for p in pages(source)),story_pages=len(pages(source)),active=plan['page_count'],assigned=sum(str(n) in plan['layouts'] for n in range(1,plan['page_count']+1)))


def clean(state):
    return work(state) == saved_plan(state) and state.get(working_key(state),author_source(state)) == author_source(state)


def save(context):
    """One native current-revision save; failed persistence restores author data."""
    st=context['st'];state=st.session_state;plan=deepcopy(work(state));validate(plan)
    before={k:deepcopy(state.get(k)) for k in ('format_template_values','children_publication_layout','publication_layout','picture_book_page_size')}
    try:
        current=values(state);current[KEY]=plan
        state['format_template_values']={**state.get('format_template_values',{}),state['active_format_id']:current}
        from core.children_publication import set_size
        set_size(state,plan['size'])
        from .rewrite_controls import save_working
        result=save_working(context)
        if not result:raise ValueError('Save was not confirmed. Working changes are retained.')
    except Exception:
        for key,value in before.items():
            if value is None:state.pop(key,None)
            else:state[key]=value
        raise
    return result


def diagram(layout):
    image=lambda x,y,w,h:f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#87A9BD"/>'
    text=lambda x,y,w:''.join(f'<path d="M{x} {y+i*6}h{w}" stroke="#888" stroke-width="2"/>' for i in range(7))
    drawings={1:image(6,6,82,94)+text(108,25,64),2:text(12,25,64)+image(96,6,82,94),3:image(6,6,172,94)+'<rect x="100" y="58" width="68" height="36" fill="#F3F0E8"/>'+text(107,65,52),4:image(6,6,82,54)+image(96,6,82,54)+text(12,70,64)+text(102,70,64),5:text(12,9,64)+text(102,9,64)+image(6,52,82,48)+image(96,52,82,48),6:image(6,6,82,94)+image(96,6,82,48)+text(102,65,64)}
    return '<svg viewBox="0 0 184 106" role="img" aria-label="'+escape(TITLES[layout])+'"><rect width="184" height="106" fill="#F3F0E8"/>'+drawings[layout]+'<path d="M92 0v106" stroke="#CCC"/></svg>'


def placeholder(description=''):
    return '<div class="wbs-p47-illustration"><b>ILLUSTRATION POSITION</b>'+('<div>'+escape(description)+'</div>' if description else '')+'</div>'


def page_html(number,text,layout,description,size):
    width,height=SIZES[size]
    art=placeholder(description) if layout else '<div class="wbs-p47-attention">Layout not assigned</div>'
    story='<div class="wbs-p47-prose">'+escape(text).replace('\n','<br>')+'</div>'
    content=story+art if layout==5 else art+story
    return '<article class="wbs-p47-book-page layout-'+str(layout or 0)+'" style="--book-ratio:'+str(width/height)+'" data-page="'+str(number)+'">'+content+'<div class="wbs-p47-page-number">'+str(number)+'</div></article>'


def book_html(source,plan):
    parts=pages(source);out=[];count=plan['page_count'];layouts=plan['layouts'];descriptions=plan.get('descriptions',{})
    def page(n):return page_html(n,parts[n-1] if n<=len(parts) else '',layouts.get(str(n)),descriptions.get(str(n),''),plan['size'])
    out.append('<div class="wbs-p47-facing cover"><div></div>'+page(1)+'</div>')
    for left in range(2,count+1,2):
        right=left+1
        if right<=count and layouts.get(str(left))==layouts.get(str(right))==3:
            instructions=' / '.join(dict.fromkeys(x for x in (descriptions.get(str(left),''),descriptions.get(str(right),'')) if x))
            out.append('<div class="wbs-p47-shared" data-facing-pages="'+str(left)+'-'+str(right)+'">'+placeholder(instructions)+'<div class="wbs-p47-facing">'+''.join('<article class="wbs-p47-book-page shared-text"><div class="wbs-p47-prose">'+escape(parts[n-1] if n<=len(parts) else '').replace('\n','<br>')+'</div><div class="wbs-p47-page-number">'+str(n)+'</div></article>' for n in (left,right))+'</div></div>')
        else:out.append('<div class="wbs-p47-facing">'+page(left)+(page(right) if right<=count else '<div></div>')+'</div>')
    return '<div class="wbs-p47-complete-book">'+''.join(out)+'</div>'
