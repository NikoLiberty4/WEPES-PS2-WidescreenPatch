# allinone.py: build an all-in-one pnach (ARMSX2 Android) from a game's desktop pnaches, keeping their documentation.
#   build(widescreen_path, [(optional_path, '[TAG] SECTION TITLE'), ...], comment) -> list of lines
# The widescreen file is copied whole (ABOUT, CONTENTS, its sections); its '// Optional:' line in ABOUT becomes an
# '// Included:' line. Each optional file follows as one more section: a banner, then everything after its
# description= line. docfmt.fmt then renumbers the sections and changes and regenerates CONTENTS.
#   python3 allinone.py ws.pnach out.pnach 'comment=...' opt.pnach '[TAG] TITLE' [opt.pnach '[TAG] TITLE' ...]
import sys,os,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import docfmt
BAR=docfmt.BAR
def body(p):
    L=open(p,encoding='utf-8').read().split('\n'); i=next(i for i,l in enumerate(L) if l.startswith('description='))
    b=L[i+1:]
    while b and not b[0].strip(): b.pop(0)
    while b and not b[-1].strip(): b.pop()
    return b
def build(ws,opts,comment):
    W=open(ws,encoding='utf-8').read().split('\n')
    while W and not W[-1].strip(): W.pop()
    W[1]=comment
    nws=sum(1 for l in W if docfmt.SEC.match(l))
    nm=lambda t:re.sub(r'\bhz\b','Hz',re.sub(r'\s*\(.*\)$','',t.split('] ',1)[1]).lower())
    names=[nm(t)[0].upper()+nm(t)[1:] for _,t in opts]
    inc=('// Included:     All in one file. Sections 1-%d are the widescreen patch and must stay; '%nws +
         'the other sections are optional patches (%s), always on here. To leave one out, delete it from its SECTION banner '
         'to the next banner or to the end of the file.'%', '.join(names))
    i=next((i for i,l in enumerate(W) if l.startswith('// Optional:')),None)
    if i is None:   # no Optional line: put it before 'Reading it'
        i=next(i for i,l in enumerate(W) if l.startswith('// Reading it:')); W.insert(i,inc)
    else:
        j=i+1
        while j<len(W) and re.match(r'^//\s{14,}\S',W[j]): j+=1
        W[i:j]=[inc]
    out=W+['']
    for p,t in opts:
        out+=[BAR,'// SECTION 0 - '+t,BAR,'']+body(p)+['']
    return docfmt.fmt(out)
if __name__=='__main__':
    a=sys.argv[1:]; ws,dst,comment=a[:3]; opts=list(zip(a[3::2],a[4::2]))
    open(dst,'w',encoding='utf-8').write('\n'.join(build(ws,opts,comment)))
