# portaudit.py src.pnach out.pnach: line-by-line comparison of a ported pnach with its source; prints address shifts
# (grouped) and every written value that changed, with the source and target originals
import sys,re,collections
S=open(sys.argv[1]).read().splitlines(); O=open(sys.argv[2]).read().splitlines()
P=re.compile(r'patch=(\d),EE,([0-9A-F]{8}),(\w+),([0-9A-F]+)(?: //([0-9A-F]+))?')
s=[l for l in S if P.match(l)]; o=[l for l in O if P.match(l)]
print('patch lines: src %d out %d'%(len(s),len(o)))
sh=collections.Counter(); ch=[]
for a,b in zip(s,o):
    x=P.match(a); y=P.match(b)
    d=int(y[2],16)-int(x[2],16); sh[d]+=1
    if x[4]!=y[4]: ch.append('%s %s -> %s %s   (orig %s -> %s)'%(x[2],x[4],y[2],y[4],x[5],y[5]))
    elif x[5]!=y[5] and not x[2].startswith('000F'): ch.append('ORIG CHANGED %s %s: %s -> %s'%(x[2],x[4],x[5],y[5]))
print('address shifts:',dict(sh)); print('\n'.join(ch))
