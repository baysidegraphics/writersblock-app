"""Educational format styling only; approved master measurements."""
from html import escape

def section(st,title):
    st.markdown('<div class="wbs-edu-section-heading">'+escape(title)+'</div>',unsafe_allow_html=True)

def stylesheet():
    root='body:has(.wbs-master-theme[data-format="childrens_interactive_educational"])'+':not(#wbs-edu-master75)'*101
    surface=' :is(.st-key-wbs_format_visual_surface,.st-key-wbs_format_visual_toolbar,.st-key-wbs_center_project_basics,.st-key-wbs_center_development,.st-key-wbs_center_starting_point)'
    exclude=':not([data-testid="stColumn"]:has(.wbs-quill-v18-marker) *):not(#wbs-publisher-stacked74 *)'
    rules={
      ' .st-key-wbs_format_visual_surface':'background:#0B0D0F!important;color:#F5F5F5!important;padding:0!important;border-radius:0!important',
      surface+' :is(p,input,textarea,[role="combobox"])'+exclude:'font:400 14px/20px Arial,sans-serif!important;color:#F5F5F5!important;-webkit-text-fill-color:#F5F5F5!important',
      surface+' .wbs-publisher-approval-warning.wbs-publisher-approval-warning'+exclude:'color:#000000!important;-webkit-text-fill-color:#000000!important',
      surface+' :is(h2)'+exclude:'font:700 28px/34px Arial,sans-serif!important;color:#F5F5F5!important;background:transparent!important;padding:0!important',
      surface+' :is(h3,h4,.wbs-edu-section-heading,.wbs-edu-heading)'+exclude:'font:700 16px/22px Arial,sans-serif!important;color:#F5F5F5!important;-webkit-text-fill-color:#F5F5F5!important;background:transparent!important;padding:0!important;margin:0 0 16px!important',
      surface+' :is([data-testid="stWidgetLabel"] p,strong)'+exclude:'font-size:14px!important;font-weight:700!important',
      surface+' :is(input:not([type="radio"]):not([type="checkbox"]),textarea,[data-baseweb="select"] > div,summary)'+exclude:'background:#242628!important;color:#F5F5F5!important;border:1px solid #3A3F46!important;border-radius:6px!important',
      surface+' :is(summary,summary p,summary span)'+exclude:'font:400 14px/20px Arial,sans-serif!important;color:#F5F5F5!important;-webkit-text-fill-color:#F5F5F5!important',
      ':has(.st-key-wbs_edu_manuscript_editor)'+surface+' summary [data-testid="stIconMaterial"]'+exclude:'font-family:"Material Symbols Rounded"!important;font-size:20px!important;line-height:20px!important',
      surface+' .wbs-edu-turn-help span'+exclude:'color:#DC2626!important;-webkit-text-fill-color:#DC2626!important;font-weight:700!important',
      surface+' :is([data-testid="stCaptionContainer"],[data-testid="stCaptionContainer"] *, .wbs-edu-note,.wbs-edu-attached-note)'+exclude:'font:400 12px/18px Arial,sans-serif!important;color:#CBD2DC!important;-webkit-text-fill-color:#CBD2DC!important;background:transparent!important;padding:0!important;margin:4px 0 12px!important',
      ' :is(.st-key-wbs_center_project_basics,.st-key-wbs_center_development,.st-key-wbs_center_starting_point)':'background:#17191B!important;border:1px solid #42657D!important;border-radius:8px!important;padding:16px!important',
      ' :is(.st-key-wbs_center_project_basics.st-key-wbs_center_project_basics.st-key-wbs_center_project_basics,.st-key-wbs_center_starting_point.st-key-wbs_center_starting_point.st-key-wbs_center_starting_point) h3'+exclude:'background:#1B3552!important;color:#FFF!important;-webkit-text-fill-color:#FFF!important;font:700 16px/22px Arial,sans-serif!important;padding:10px 12px!important;margin:0 0 16px!important;border-radius:5px!important',
      ' .st-key-wbs_center_development .wbs-development-setup-title':'background:#1B3552!important;color:#FFF!important;-webkit-text-fill-color:#FFF!important;font:700 16px/22px Arial,sans-serif!important;padding:10px 12px!important;margin:0 0 16px!important;border-radius:5px!important',
      ' .wbs-development-setup-note:empty':'display:none!important',
      surface+' [data-testid="stVerticalBlockBorderWrapper"]'+exclude:'border-color:#42657D!important;border-radius:8px!important;background:#17191B!important',
      ' [class*="st-key-wbs_edu_"]':'border-color:#42657D!important',
      ' .wbs-edu-project-title':'font:400 16px/22px Arial,sans-serif!important;background:transparent!important;color:#00AEFF!important;-webkit-text-fill-color:#00AEFF!important;padding:0!important;margin:0 0 24px!important',
      ' .wbs-stage-project-identity':'display:none!important',
      ' .wbs-edu-project-label':'font:700 14px/20px Arial,sans-serif!important;color:#F5F5F5!important;margin:0 0 16px!important',
      surface+' button'+exclude:'font:400 14px/20px Arial,sans-serif!important;color:#FFF!important;-webkit-text-fill-color:#FFF!important;background:#242628!important;border:1px solid #3A3F46!important;border-radius:6px!important',
      surface+' button[kind="primary"]'+exclude:'background:#DC2626!important;border-color:#DC2626!important;color:#FFF!important',
      ' .st-key-wbs_save_continue_footer':'background:#101214!important;padding:12px 16px!important;border-radius:8px!important',
      ' .st-key-wbs_edu_final_downloads button':'background:#DC2626!important;border-color:#DC2626!important;color:white!important;-webkit-text-fill-color:white!important',
      ' .st-key-wbs_edu_final_manuscript':'border:1px solid #42657D!important;padding:16px!important;border-radius:8px!important;background:#17191B!important',
      ' .wbs-educational-page':'color:#111!important;-webkit-text-fill-color:#111!important',
      ' .wbs-educational-page *':'color:#111!important;-webkit-text-fill-color:#111!important',
      ' .wbs-positioned-story':'font-size:14px!important;line-height:20px!important',
      ' .wbs-edu-reading':'white-space:pre-wrap!important;font:400 14px/20px Arial,sans-serif!important;color:#F5F5F5!important',
      ' .wbs-edu-marker':'color:#FF6B6B!important;-webkit-text-fill-color:#FF6B6B!important;font:inherit!important',
      ' .st-key-wbs_project_image_library_navigation':'display:none!important',
      ' [data-testid="stSidebar"] h2':'font-size:0!important;color:transparent!important;-webkit-text-fill-color:transparent!important;text-align:center!important',
      ' [data-testid="stSidebar"] h2::after':'content:"THE WRITING STUDIO"!important;display:block!important;font:500 18px/1.3 Arial,sans-serif!important;color:#38A9F5!important;-webkit-text-fill-color:#38A9F5!important;white-space:nowrap!important;text-align:center!important',
      ' [data-testid="stTooltipIcon"] svg':'color:#FFFFFF!important;fill:currentColor',
      ' [role="tooltip"]':'background:#D9EAF7!important;color:#111!important;font:400 12px/18px Arial,sans-serif!important',
      ' [role="tooltip"] *':'color:#111!important;-webkit-text-fill-color:#111!important;font:400 12px/18px Arial,sans-serif!important',
      surface+' [data-testid="stDataFrame"]':'--gdg-bg-cell:#242628;--gdg-bg-cell-medium:#242628;--gdg-bg-header:#1B3552;--gdg-text-dark:#F5F5F5;--gdg-text-medium:#F5F5F5;--gdg-text-header:#FFFFFF;border:1px solid #42657D;border-radius:6px',
    }
    return '<style>'+''.join(root+selector+'{'+style+'}' for selector,style in rules.items())+'</style>'

STYLE=stylesheet()
