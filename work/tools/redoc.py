# redoc.py: rewrite the documentation (comment text) of pnach files without touching any patch line.
#   redoc.py extract file.pnach > template.txt
#       template = the file with each run of patch= lines replaced by one '@@ P a-b @@' marker (a..b = 1-based
#       ordinal numbers of the file's patch lines). A template may split markers (to put a comment inside a run) and
#       move them, but must use every patch line exactly once; moving is refused if the file writes an address twice.
#   redoc.py apply [--dry] old_ref.pnach template.txt target.pnach [...]
#       template = the new documentation written for old_ref. Each target must have as many patch lines as old_ref.
#       Its patch lines fill the markers. Where the target's old text differs from old_ref's (ports: other
#       addresses), the differing words are mapped (old_ref word -> target word), as is the address of each patch line
#       (old_ref line i -> target line i); the mapping is applied to the new text; mappings and anything that could not be mapped are printed for review. gametitle= is always taken
#       from the target, and so are its comment= and description= lines (UI text). The result goes through docfmt.fmt (numbering, CONTENTS, wrapping).
import sys,re,difflib,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import docfmt
MK=re.compile(r'^@@ P (\d+)-(\d+) @@$')
def read(p): return open(p,encoding='utf-8').read().split('\n')
def extract(L):
    out=[];n=0;i=0
    while i<len(L):
        if L[i].startswith('patch='):
            a=n+1
            while i<len(L) and L[i].startswith('patch='): n+=1; i+=1
            out.append('@@ P %d-%d @@'%(a,n))
        else: out.append(L[i]); i+=1
    return out
TOK=re.compile(r'[A-Za-z0-9_.+]+|[^A-Za-z0-9_.+]')
def text(L): return '\n'.join(l for l in L if not l.startswith(('patch=','gametitle=')))
def mapping(a,b):
    ta=TOK.findall(a); tb=TOK.findall(b); m={}; bad=[]
    for op,i1,i2,j1,j2 in difflib.SequenceMatcher(None,ta,tb,autojunk=False).get_opcodes():
        if op=='equal': continue
        if op=='replace' and i2-i1==j2-j1:
            for x,y in zip(ta[i1:i2],tb[j1:j2]):
                if x==y: continue
                if x in m and m[x]!=y: bad.append('conflict %s -> %s / %s'%(x,m[x],y))
                else: m[x]=y
        else: bad.append('%s [%s] -> [%s]'%(op,''.join(ta[i1:i2]).strip()[:80],''.join(tb[j1:j2]).strip()[:80]))
    return m,bad
def fill(T,P,m,title,keep=()):
    # keep: the target's own comment= / description= lines (UI text, may be version-specific), used in order
    out=[];used=[];keep=list(keep)
    for l in T:
        k=MK.match(l)
        if k:
            a,b=int(k.group(1)),int(k.group(2)); out+=P[a-1:b]; used+=range(a,b+1)
        elif l.startswith('gametitle=') and title: out.append(title)
        elif l.startswith(('comment=','description=')) and keep and keep[0].split('=')[0]==l.split('=')[0]: out.append(keep.pop(0))
        else: out.append(''.join(m.get(t,t) for t in TOK.findall(l)) if m else l)
    assert sorted(used)==list(range(1,len(P)+1)),('every patch line must be used once',len(used),len(P))
    if used!=sorted(used):   # moved lines: only allowed when no address is written twice (then the order cannot matter)
        ad=[l.split(',')[2].upper() for l in P]; assert len(set(ad))==len(ad),'lines moved in a file that writes an address twice'
    return docfmt.fmt(out)
if __name__=='__main__':
    if sys.argv[1]=='extract': sys.stdout.write('\n'.join(extract(read(sys.argv[2]))))
    elif sys.argv[1]=='apply':
        dry='--dry' in sys.argv; a=[x for x in sys.argv[2:] if x!='--dry']
        R=read(a[0]); T=read(a[1])
        for t in a[2:]:
            L=read(t); P=[l for l in L if l.startswith('patch=')]
            nR=sum(l.startswith('patch=') for l in R)
            if len(P)!=nR: print('!! %s: %d patch lines, ref has %d: skipped'%(t,len(P),nR)); continue
            m,bad=mapping(text(R),text(L))
            # patch sites: the address of ref patch line i -> the address of target patch line i
            PR=[l for l in R if l.startswith('patch=')]
            for x,y in zip(PR,P):
                ax,ay=x.split(',')[2].upper(),y.split(',')[2].upper()
                if ax!=ay:
                    if m.get(ax,ay)!=ay: bad.append('address conflict %s -> %s / %s'%(ax,m[ax],ay))
                    else: m[ax]=ay
            title=next((l for l in L if l.startswith('gametitle=')),None)
            N=fill(T,P,m,title,[l for l in L if l.startswith(('comment=','description='))])
            fx=lambda X:[l for l in X if l.strip() and not l.startswith(('//','patch=','comment=','description=','gametitle='))]
            if fx(L)!=fx(N): print('!! functional lines differ in',t,fx(L),fx(N))
            used=set(TOK.findall('\n'.join(T)))   # report only the mappings that change the new text
            print('==',t,'map:',' '.join('%s->%s'%kv for kv in m.items() if kv[0] in used) or '-')
            for b in bad: print('   UNMAPPED',b)
            if not dry: open(t,'w',encoding='utf-8').write('\n'.join(N))
