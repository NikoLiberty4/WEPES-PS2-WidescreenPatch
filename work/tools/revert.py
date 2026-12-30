# revert.py pnach lo hi [lo hi...]: print pnach plus original-word writes for hooked addresses in the given ranges
import sys,re
p=sys.argv[1]; R=[(int(a,16),int(b,16)) for a,b in zip(sys.argv[2::2],sys.argv[3::2])]
L=open(p).read().splitlines(); print('\n'.join(L))
for l in L:
    m=re.match(r'patch=1,EE,([0-9A-F]{8}),word,[0-9A-F]{8} //([0-9A-F]{8})',l)
    if m and any(a<=int(m.group(1),16)<b for a,b in R): print('patch=1,EE,%s,word,%s'%(m.group(1),m.group(2)))
