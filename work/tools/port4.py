# port4.py pes4.pnach pes4mem tgtmem: find each non-cave patch address of the PES4 pnach in another build
import sys,struct,re
pn,rf,tg=sys.argv[1:4]
R=bytearray(open(rf,'rb').read()); T=open(tg,'rb').read()
lines=[l for l in open(pn) if l.startswith('patch=')]
orig={}
for l in lines:
    m=re.match(r'patch=1,EE,([0-9A-F]{8}),word,[0-9A-F]{8} //([0-9A-F]{8})',l)
    if m: orig[int(m[1],16)]=int(m[2],16)
for a,w in orig.items(): struct.pack_into('<I',R,a,w)   # restore original PES4 words
open(rf+'.orig','wb').write(R)
def mask(w):
    op=w>>26
    if op in (2,3): return 0xFC000000
    if op==0x0F: return 0xFFFF0000                     # lui
    if (w>>21)&31==28: return 0xFFFF0000               # gp-relative
    return 0xFFFFFFFF
TW=struct.unpack('<%dI'%(0x600000//4),T[:0x600000])
def find(a,b=10,f=10):
    ws=struct.unpack_from('<%dI'%(b+f),R,a-4*b); ms=[mask(w) for w in ws]
    hits=[]
    lo=0x100000//4
    first=ws[0]&ms[0]
    for i in range(lo,len(TW)-b-f):
        if TW[i]&ms[0]!=first: continue
        if all(TW[i+k]&ms[k]==ws[k]&ms[k] for k in range(1,b+f)): hits.append((i+b)*4)
    return hits
done={}
for a in sorted(orig):
    if 0xFD000<=a<0x100000: continue
    # reuse offset from a neighbour found within 0x200 bytes
    near=[x for x in done if abs(x-a)<0x200 and done[x] is not None]
    if near:
        x=min(near,key=lambda x:abs(x-a)); t=a+done[x]-x
        if struct.unpack_from('<I',T,t)[0]&mask(orig[a])==orig[a]&mask(orig[a]): done[a]=t; print('%08X -> %08X (near %08X) orig %08X'%(a,t,x,orig[a])); continue
    h=find(a)
    if len(h)!=1:
        for bf in ((6,6),(16,4),(4,16),(24,24)):
            h=find(a,*bf)
            if len(h)==1: break
    done[a]=h[0] if len(h)==1 else None
    print('%08X -> %s orig %08X'%(a,' '.join('%08X'%x for x in h) if h else 'NOT FOUND',orig[a]))
