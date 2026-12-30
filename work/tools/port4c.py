# port4c.py pes4.pnach pes4mem.orig tgtmem [extra addrs...]: map non-cave patch addresses anywhere in the target (anchor words + fuzzy score)
import sys,struct,re
pn,rf,tg=sys.argv[1:4]
R=open(rf,'rb').read(); T=open(tg,'rb').read()[:0x600000]
addrs=[]
for l in open(pn):
    m=re.match(r'patch=1,EE,([0-9A-F]{8}),word',l)
    if m:
        a=int(m[1],16)
        if not (0xFD000<=a<0x100000): addrs.append(a)
addrs+= [int(x,16) for x in sys.argv[4:]]
def mask(w):
    op=w>>26
    if op in (2,3): return 0xFC000000
    if op==0x0F: return 0xFFFF0000
    if (w>>21)&31==28: return 0xFFFF0000
    return 0xFFFFFFFF
B=F=12
cache={}
for a in sorted(set(addrs)):
    ws=struct.unpack_from('<%dI'%(B+F),R,a-4*B); ms=[mask(w) for w in ws]
    cands=set()
    full=[k for k in range(B+F) if ms[k]==0xFFFFFFFF and ws[k] not in (0,0x03E00008)]
    for k in full[::3][:6]:
        pat=struct.pack('<I',ws[k]); j=0
        while True:
            j=T.find(pat,j+1)
            if j<0 or len(cands)>4000: break
            if j%4==0: cands.add(j-4*(k-B))
    best=[]
    for t in cands:
        if t<4*B or t+4*F>len(T): continue
        xs=struct.unpack_from('<%dI'%(B+F),T,t-4*B)
        s=sum((w&m)==(x&m) for w,m,x in zip(ws,ms,xs))
        best.append((s,t))
    best.sort(reverse=True)
    print('%08X -> %s'%(a,' '.join('%08X(%d)'%(t,s) for s,t in best[:2])))
