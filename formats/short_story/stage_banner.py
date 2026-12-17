"""Owner supplied stage artwork, used only by Short Story pages."""
from pathlib import Path
import base64

def render(st, stage):
    if stage not in range(1,7):raise ValueError('Unknown stage')
    compact=st.session_state.get('active_format_id')=='short_story'
    asset=Path(__file__).resolve().parents[2]/'assets'/'short_story'/( f'stage-{stage}-shallow.svg' if compact else f'stage-{stage}.svg')
    mime='image/svg+xml'
    data=base64.b64encode(asset.read_bytes()).decode('ascii')
    size='width:100%;max-width:1100px' if compact else 'width:88%;max-width:960px'
    background='background:#f0e9df;' if compact else ''
    st.markdown(f'<img class="wbs-short-story-stage-banner" alt="Stage {stage}" src="data:{mime};base64,{data}" style="display:block;{size};height:auto;{background}margin:0 auto 1.25rem;">',unsafe_allow_html=True)

    if compact and stage==1:
        from html import escape
        st.markdown('<div class="wbs-current-project-label">Title / Project</div><div class="wbs-current-project-title">'+escape(str(st.session_state.get('project_title') or 'Untitled Project'))+'</div>',unsafe_allow_html=True)
