"""Owner supplied stage artwork, used only by Short Story pages."""
from pathlib import Path
import base64

def render(st, stage):
    if stage not in range(1,7):raise ValueError('Unknown stage')
    asset=Path(__file__).resolve().parents[2]/'assets'/'short_story'/f'stage-{stage}.svg'
    data=base64.b64encode(asset.read_bytes()).decode('ascii')
    st.markdown(f'<img class="wbs-short-story-stage-banner" alt="Stage {stage}" src="data:image/svg+xml;base64,{data}" style="display:block;width:88%;max-width:960px;height:auto;margin:0 auto 1.25rem;">',unsafe_allow_html=True)
