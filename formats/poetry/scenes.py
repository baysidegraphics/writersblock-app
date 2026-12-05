def completed_blocks(source):
    if not isinstance(source,dict):return {}
    return {int(n):text for n,text in source.items() if str(n).isdigit() and int(n)>0 and isinstance(text,str) and text.strip()}
def manuscript(source):
    rows=completed_blocks(source)
    return '\n\n'.join(rows[n] for n in sorted(rows))
def outline_parts(outline):return {}
