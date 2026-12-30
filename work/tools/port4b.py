# port4b.py pes4.pnach pes4mem tgtmem: map each non-cave patch address by best fuzzy match (window 12+12 words, search +-0x20000)
import sys,struct,re
pn,rf,tg=sys.argv[1:4]
R=bytearray(open(rf,'rb').read()); T=open(tg,'rb').read()
orig={}
for l in open(pn):
    m=re.match(r'patch=1,EE,([0-9A-F]{8}),word,[0-9A-F]{8} //([0-9A-F]{8})',l)
    if m: orig[int(m[1],16)]=int(m[2],16)
for a,w in orig.items(): struct.pack_into('<I',R,a,w)
def mask(w):
    op=w>>26
    if op in (2,3): return 0xFC000000
    if op==0x0F: return 0xFFFF0000
    if (w>>21)&31==28: return 0xFFFF0000
    return 0xFFFFFFFF
B=F=12
def score(a,t):
    s=0
    for k in range(-B,F):
        w=struct.unpack_from('<I',R,a+4*k)[0]; x=struct.unpack_from('<I',T,t+4*k)[0]; m=mask(w)
        s+= (w&m)==(x&m)
    return s
res={}
for a in sorted(orig):
    if 0xFD000<=a<0x100000: continue
    best=[]
    for t in range(max(0x100000,a-0x20000),a+0x20000,4):
        s=score(a,t)
        if s>=B+F-6: best.append((s,t))
    best.sort(reverse=True)
    top=best[:3]
    res[a]=top
    print('%08X orig %08X -> %s'%(a,orig[a],' '.join('%08X(%d)'%(t,s) for s,t in top)))
