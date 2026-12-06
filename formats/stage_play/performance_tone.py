"""One performance-tone value over existing shared and format-specific save keys."""
from copy import deepcopy

def synchronize(state,selected=None):
    raw=deepcopy((state.get('format_template_values') or {}).get('stage_play') or {})
    development=raw.get('tone');performance=state.get('tone_style')
    if development and performance and str(development)!=str(performance) and 'legacy_tone_settings' not in raw:
        raw['legacy_tone_settings']={'development_tone':development,'performance_tone':performance}
    chosen=selected if selected is not None else performance or development
    if chosen:
        state['tone_style']=str(chosen);raw['tone']=str(chosen)
        state['format_template_values']={**(state.get('format_template_values') or {}),'stage_play':raw}
    return chosen
