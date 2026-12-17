"""Shared Stage 4/5 visual standard. No assessment or workflow functions."""

def stylesheet(stage):
    if stage=='publisher':
        root='#wbs-publisher-stacked74'*104
        selectors={
            'panel':'.wbs-publisher-panel','heading':'.wbs-publisher-heading',
            'title':'.wbs-publisher-heading > p:first-child','score':'.wbs-publisher-heading-score',
            'group':'.wbs-publisher-group','subheading':'.wbs-publisher-subheading',
            'response':'.wbs-publisher-group > p:not(.wbs-publisher-subheading)',
            'quote':'.wbs-publisher-evidence','meter':'[role="meter"]',
        }
    elif stage=='editorial':
        root='body:has(#wbs-editorial-project-title)'+':not(#wbs-report-format76)'*104+' .st-key-wbs_editorial_reporting'
        selectors={
            'panel':'[class*="st-key-wbs_editorial_criterion_"]','heading':'.wbs-editorial-score-heading',
            'title':'.wbs-editorial-score-title','score':'.wbs-editorial-score-value',
            'group':'.wbs-editorial-response','subheading':'.wbs-editorial-response-heading',
            'response':'.wbs-editorial-response-text','quote':'.wbs-editorial-evidence','meter':'[role="meter"]',
        }
    else:raise ValueError('Unknown reporting stage')
    rules={
        selectors['panel']:'box-sizing:border-box!important;display:block!important;width:100%!important;border:1px solid #42657D!important;border-radius:8px!important;background:#17191B!important;padding:16px!important;margin:0 0 16px!important;gap:0!important',
        selectors['heading']:'display:flex!important;align-items:baseline!important;justify-content:space-between!important;gap:12px!important;margin:0!important;padding:0!important',
        selectors['title']:'font:700 16px/20px Arial,sans-serif!important;color:#F3F4F6!important;-webkit-text-fill-color:#F3F4F6!important;background:transparent!important;margin:0!important;padding:0!important',
        selectors['score']:'font:700 14px/20px Arial,sans-serif!important;color:#F3F4F6!important;-webkit-text-fill-color:#F3F4F6!important;white-space:nowrap!important;flex-shrink:0!important;text-align:right!important;margin:0!important;padding:0!important',
        selectors['group']:'background:transparent!important;border:0!important;padding:0!important;margin:12px 0 0!important',
        selectors['subheading']:'font:700 14px/20px Arial,sans-serif!important;color:#F3F4F6!important;-webkit-text-fill-color:#F3F4F6!important;margin:0 0 4px!important;padding:0!important',
        selectors['subheading']+' strong':'font:inherit!important;color:inherit!important;-webkit-text-fill-color:inherit!important',
        selectors['response']:'font:400 14px/20px Arial,sans-serif!important;color:#F3F4F6!important;-webkit-text-fill-color:#F3F4F6!important;margin:0!important;padding:0!important',
        selectors['quote']:'font:italic 700 14px/20px Arial,sans-serif!important;color:#E5E7EB!important;-webkit-text-fill-color:#E5E7EB!important;border:0!important;border-left:2px solid #38A9F5!important;border-radius:0!important;background:transparent!important;box-shadow:none!important;padding:0 0 0 12px!important;margin:12px 0 0!important;white-space:pre-wrap!important',
        selectors['meter']:'height:10px!important;background:#34383D!important;border-radius:3px!important;margin:12px 0!important',
        selectors['meter']+' > div':'height:10px!important;border-radius:3px!important',
    }
    if stage=='publisher':
        rules.update({
            '':'display:block!important;width:100%!important',
            'p':'font:400 14px/20px Arial,sans-serif!important;color:#F3F4F6!important;-webkit-text-fill-color:#F3F4F6!important;margin:0!important;padding:0!important',
            '.wbs-publisher-score':'margin:0!important',
            '[data-kind="overall"] .wbs-publisher-heading-score':'font:700 24px/28px Arial,sans-serif!important',
            '.wbs-score-green':'background:#16A34A!important',
            '.wbs-score-red':'background:#DC2626!important',
        })
    else:
        rules.update({
            # Streamlit normally adds a gap around every Markdown component.
            # Groups carry their own exact spacing, just like Stage 5 HTML panels.
            '[class*="st-key-wbs_editorial_criterion_"] > [data-testid="stVerticalBlock"]':'gap:0!important',
            '[class*="st-key-wbs_editorial_criterion_"] [data-testid="stElementContainer"]':'margin:0!important;padding:0!important',
            '[class*="st-key-wbs_editorial_criterion_"] [data-testid="stMarkdownContainer"]':'margin:0!important;padding:0!important',
            '.st-key-wbs_editorial_current_report':'gap:0!important',
            '.wbs-editorial-quotation':'background:transparent!important;border:0!important;margin:0!important;padding:0!important',
            '.wbs-editorial-location':'font:400 14px/20px Arial,sans-serif!important;color:#F3F4F6!important;-webkit-text-fill-color:#F3F4F6!important;margin:12px 0 0!important;padding:0!important',
            '.wbs-editorial-score[data-overall="true"] .wbs-editorial-score-value':'font:700 24px/28px Arial,sans-serif!important',
        })
    return '<style>'+''.join(root+' '+selector+'{'+rule+'}' for selector,rule in rules.items())+'</style>'
