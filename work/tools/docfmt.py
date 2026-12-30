# docfmt.py file.pnach [...]: normalise the documentation layout of pnach files (patch lines are never touched).
# Layout (see work/docs/STYLE.txt):
#   - section banners:   BAR / '// SECTION n - [TAG] TITLE' / BAR          (n renumbered 1, 2, ...)
#   - change headings:   '// ---- n.k [TAG] Title ----'                     (n.k renumbered inside each section;
#                         just 'k' in files without sections)
#   - field lines:       '// Change: ...', '// Why:    ...', '// How:    ...' (any '// Word:' label up to 13 characters)
#   - '// CONTENTS' block: everything after that line up to the next blank or non-comment line is regenerated
#     from the section banners and change headings.
#   - comment lines longer than 120 characters are wrapped; continuation lines are indented under the text of a
#     field label or a '- ' bullet.
import sys,re,textwrap
W=120
BAR='// '+'='*117
SEC=re.compile(r'^// SECTION (\d+) - (\[[^\]]+\]) ?(.*)$')
CHG=re.compile(r'^// ---- (?:[0-9]+(?:\.[0-9]+)? )?(\[[^\]]+\]) (.*?) ----$')
FIELD=re.compile(r'^(//\s*(?:[A-Z][A-Za-z0-9 /+]{0,12}):\s+)(\S.*)$')
BUL=re.compile(r'^(//\s+(?:-|\*|\d+\.)\s+)(\S.*)$')
def wrap(l):
    if len(l)<=W or not l.startswith('//'): return [l]
    m=FIELD.match(l) or BUL.match(l)
    if m: first,rest=m.group(1),m.group(2); sub='//'+' '*(len(first)-2)
    else:
        m=re.match(r'^(//\s*)(.*)$',l); first,rest=m.group(1),m.group(2); sub=first
    return textwrap.wrap(rest,W,initial_indent=first,subsequent_indent=sub,break_long_words=False,break_on_hyphens=False)
def fmt(L):
    # renumber
    out=[];sec=0;chg=0;secs=[]
    for l in L:
        m=SEC.match(l)
        if m:
            sec+=1;chg=0; l='// SECTION %d - %s %s'%(sec,m.group(2),m.group(3)); secs.append([l[3:],[]])
        m=CHG.match(l)
        if m:
            chg+=1; num='%d.%d'%(sec,chg) if sec else '%d'%chg
            l='// ---- %s %s %s ----'%(num,m.group(1),m.group(2))
            if not secs: secs.append([None,[]])
            secs[-1][1].append('%s %s %s'%(num,m.group(1),m.group(2)))
        out.append(l)
    # contents
    if '// CONTENTS' in out:
        i=out.index('// CONTENTS'); j=i+1
        while j<len(out) and out[j].startswith('//') and out[j].strip()!='//': j+=1
        C=[]
        for s,ch in secs:
            if s: C.append('//   '+s.replace('SECTION','Section',1))
            C+=[('//     ' if s else '//   ')+c for c in ch]
        out[i+1:j]=C
    # wrap; a blank line before every change heading and section banner
    o2=[]
    for k,l in enumerate(out):
        if l.startswith('patch='): o2.append(l); continue
        head=CHG.match(l) or (l==BAR and k+1<len(out) and SEC.match(out[k+1]))
        if head and o2 and o2[-1].strip(): o2.append('')
        if not l.strip() and o2 and not o2[-1].strip(): continue   # no double blank lines
        o2+=wrap(l.rstrip())
    return o2
if __name__=='__main__':
    for p in sys.argv[1:]:
        L=open(p,encoding='utf-8').read().split('\n'); N=fmt(L)
        assert [l for l in L if l.startswith('patch=')]==[l for l in N if l.startswith('patch=')]
        if N!=L: open(p,'w',encoding='utf-8').write('\n'.join(N)); print('formatted',p)
