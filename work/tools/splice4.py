# splice4.py pnach gen.txt out: replace the 4-vertex converter hooks and the old cave (000FF860-000FFA67) with gen output
import sys,re
p,g,o=sys.argv[1:]
gen=[l for l in open(g).read().splitlines() if l.startswith('patch')]
hooks={l.split(',')[2]:l for l in gen if l.split(',')[2].startswith('001D55')}
cave=[l for l in gen if not l.split(',')[2].startswith('001D55')]
out=[];inserted=False
for l in open(p).read().splitlines():
    m=re.match(r'patch=1,EE,([0-9A-F]{8}),',l)
    if m:
        a=m.group(1); ai=int(a,16)
        if a in hooks: out.append(hooks[a]); continue
        if 0xFF860<=ai<0xFFA68 or 0xFE000<=ai<0xFF000:
            if not inserted: out+=cave; inserted=True
            continue
    out.append(l)
open(o,'w').write('\n'.join(out)+'\n')
