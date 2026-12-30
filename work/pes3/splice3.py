# splice3.py <pnach> <gen output>: replace the gen3 hook/cave lines in a pnach (in place)
import sys
P=open(sys.argv[1]).read().split('\n'); G=[g for g in open(sys.argv[2]).read().split('\n') if g.startswith('patch=')]
key=lambda l:int(l.split(',')[2],16) if l.startswith('patch=') else None
gen=lambda a:a is not None and (0xFE000<=a<0xFF000 or a in (0x010EBBC0,0x010EBBC4,0x010EBC00,0x010EBC04))
out=[];done=False
for l in P:
    if gen(key(l)):
        if not done: out+=G; done=True
        continue
    out.append(l)
open(sys.argv[1],'w').write('\n'.join(out))
