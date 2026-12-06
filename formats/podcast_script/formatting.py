"""Podcast speaker/cue recognition shared by recording preview and publication."""
import re
from html import escape
SPEAKER=re.compile(r'^(\s*)([^\W\d_][^:\n]*?)(\s*:)(.*)$')
CUE=re.compile(r'^\s*(?:\[(?:MUSIC|SFX|SOUND|BED|PAUSE|TRANSITION|AMBIENCE)\b|(?:MUSIC|SFX|SOUND|BED|PAUSE|TRANSITION|AMBIENCE)\s*:)',re.I)
def role_lines(text):
    result=[];speaker=''
    for line in str(text).split('\n'):
        stripped=line.strip();match=SPEAKER.match(line)
        if not stripped:style='Normal'
        elif CUE.match(line):style='WBS Cue'
        elif re.match(r'^\[?\d{1,2}:\d{2}(?::\d{2})?\]?(?:\s*[-–].*)?$',stripped):style='WBS Timing'
        elif match:
            speaker=match[2].strip().upper();style='WBS Speaker' if not match[4].strip() else 'WBS Host Dialogue' if speaker=='HOST' else 'WBS Guest Dialogue' if speaker=='GUEST' else 'WBS Narration'
        else:style='WBS Host Dialogue' if speaker=='HOST' else 'WBS Guest Dialogue' if speaker=='GUEST' else 'WBS Narration'
        result.append((line,style))
    return result

def render(st,text,label='Recording Script Preview'):
    parts=[]
    for line,style in role_lines(text):
        m=SPEAKER.match(line)
        if style=='WBS Cue':parts.append('<em>'+escape(line)+'</em>')
        elif m:parts.append(escape(m[1])+'<strong>'+escape(m[2]+m[3])+'</strong>'+escape(m[4]))
        else:parts.append(escape(line))
    st.html('<div class="wbs-podcast-script-preview" aria-label="'+escape(label,quote=True)+'" style="white-space:pre-wrap;line-height:1.5">'+'\n'.join(parts)+'</div>')
