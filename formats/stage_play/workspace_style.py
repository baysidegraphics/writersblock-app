"""Approved WBS palette, banners and base navigation; stage_play Stages 2/3 only."""
CSS="""
.st-key-wbs_stage_play_workspace {background:#F0EBE3!important;min-width:0;}
.st-key-wbs_stage_play_navigator,.st-key-wbs_stage_play_card {background:#E3DACA!important;border:1px solid #A79D8C!important;border-radius:8px;padding:12px!important;min-width:0;}
body .st-key-wbs_stage_play_workspace.st-key-wbs_stage_play_workspace.st-key-wbs_stage_play_workspace .wbs-stage_play-title {display:inline-block;background:#71685D!important;color:#FFFFFF!important;-webkit-text-fill-color:#FFFFFF!important;font-weight:700;padding:10px 14px;border-radius:5px;margin-bottom:16px;}
body .st-key-wbs_stage_play_workspace.st-key-wbs_stage_play_workspace.st-key-wbs_stage_play_workspace :is(h3,h4) {background:#1B3658!important;color:#FFFFFF!important;-webkit-text-fill-color:#FFFFFF!important;padding:10px 12px;border-radius:5px;}
body .st-key-wbs_stage_play_workspace.st-key-wbs_stage_play_workspace.st-key-wbs_stage_play_workspace :is(h3,h4) * {color:#FFFFFF!important;-webkit-text-fill-color:#FFFFFF!important;}
body .st-key-wbs_stage_play_workspace.st-key-wbs_stage_play_workspace.st-key-wbs_stage_play_workspace :is([data-testid=stTextInput] input,[data-testid=stTextArea] textarea,[data-baseweb=select] > div,[data-baseweb=input],[data-baseweb=base-input]) {background:#71685D!important;color:#FFFFFF!important;-webkit-text-fill-color:#FFFFFF!important;}
.st-key-wbs_stage_play_workspace .wbs-stage_play-demo {background:#D9EAF7!important;color:#000!important;padding:7px 10px;margin:0;}
.st-key-wbs_stage_play_workspace .wbs-stage_play-guidance {background:#E3DACA!important;color:#000!important;white-space:pre-wrap;line-height:1.4;}
.st-key-wbs_stage_play_workspace .wbs-stage_play-guidance p {margin:4px 0 8px;}
.st-key-wbs_stage_play_workspace [data-testid=stRadio] [role=radiogroup] > label {display:flex!important;align-items:flex-start!important;white-space:normal!important;height:auto!important;min-height:40px;padding:7px;background:#71685D!important;color:white!important;border-radius:5px;}
body .st-key-wbs_stage_play_workspace.st-key-wbs_stage_play_workspace [data-testid=stRadio] label * {color:#FFFFFF!important;-webkit-text-fill-color:#FFFFFF!important;}
.st-key-wbs_stage_play_workspace [data-baseweb=radio] > div:first-child {width:18px!important;height:18px!important;min-width:18px!important;border:2px solid #71685D!important;border-radius:50%!important;background:#fff!important;box-sizing:border-box;}
.st-key-wbs_stage_play_workspace [data-baseweb=radio]:has(input:checked) > div:first-child {border-color:#C84242!important;}
.st-key-wbs_stage_play_workspace [data-baseweb=radio]:has(input:checked) > div:first-child > div {background:#C84242!important;}
.st-key-wbs_stage_play_workspace [data-baseweb=radio]:has(input:not(:checked)) > div:first-child > div {background:transparent!important;}
.st-key-wbs_stage_play_navigation {background:#F0EBE3!important;border:1px solid #A79D8C!important;border-radius:12px;margin-top:16px;padding:12px 18px!important;}
.st-key-wbs_stage_play_nav_row {display:flex!important;flex-direction:row!important;align-items:center!important;flex-wrap:nowrap!important;gap:16px!important;}
.st-key-wbs_stage_play_nav_row > [class*=st-key-stage_play_save_] {flex:0 0 172px!important;width:172px!important;margin-left:calc(50% - 86px)!important;}
.st-key-wbs_stage_play_nav_row > [class*=st-key-stage_play_continue_] {flex:0 1 320px!important;width:min(320px,calc(50% - 102px))!important;min-width:0!important;}
.st-key-wbs_stage_play_navigation button {height:40px!important;font-weight:700!important;background:#71685D!important;border-color:#71685D!important;color:white!important;}
.st-key-wbs_stage_play_navigation button * {color:white!important;}
.st-key-wbs_stage_play_navigation [class*=st-key-stage_play_save_] button {background:#C84242!important;border-color:#C84242!important;width:100%!important;}
.st-key-wbs_stage_play_navigation [class*=st-key-stage_play_continue_] button {width:100%!important;}
"""

CSS+="""
[class*=st-key-wbs_theatre_stage] .wbs-stage_play-title{display:inline-block;background:#71685D!important;color:#fff!important;-webkit-text-fill-color:#fff!important;font-weight:700;padding:10px 14px;border-radius:5px;}
[class*=st-key-wbs_theatre_stage] :is(h3,h4){background:#1B3658!important;color:white!important;padding:10px 12px;border-radius:5px;}
[class*=st-key-wbs_theatre_stage] :is(h3,h4) *{color:white!important;}
.st-key-wbs_theatre_navigation{background:#F0EBE3!important;border:1px solid #A79D8C!important;border-radius:12px;padding:12px 18px!important;}
.st-key-wbs_theatre_nav_row{display:flex!important;flex-direction:row!important;flex-wrap:nowrap!important;gap:16px!important;align-items:center!important;}
.st-key-wbs_theatre_nav_row > [class*=_save]{width:172px!important;flex:0 0 172px!important;margin-left:calc(50% - 86px)!important;}
.st-key-wbs_theatre_nav_row > [class*=_continue]{width:min(320px,calc(50% - 102px))!important;flex:0 1 320px!important;min-width:0!important;}
.st-key-wbs_theatre_navigation button{height:40px!important;background:#71685D!important;color:#fff!important;font-weight:700;}
.st-key-wbs_theatre_navigation button *{color:white!important;}
.st-key-wbs_theatre_navigation [class*=_save] button{background:#C84242!important;border-color:#C84242!important;width:100%!important;}
.st-key-wbs_theatre_navigation [class*=_continue] button{width:100%!important;}
"""
