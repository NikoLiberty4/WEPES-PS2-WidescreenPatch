# fmatch.py refmem tgtmem addr [range]: best fuzzy match of the code around addr (12+12 words) in the target
import sys,struct
R=open(sys.argv[1],'rb').read(); T=open(sys.argv[2],'rb').read(); a=int(sys.argv[3],16); rg=int(sys.argv[4],16) if len(sys.argv)>4 else 0x30000
def mask(w):
    op=w>>26
    if op in (2,3): return 0xFC000000
    if op==0x0F: return 0xFFFF0000
    if (w>>21)&31==28: return 0xFFFF0000
    return 0xFFFFFFFF
ws=struct.unpack_from('<24I',R,a-48); ms=[mask(w) for w in ws]
best=[]
for t in range(max(0x100000,a-rg),a+rg,4):
    xs=struct.unpack_from('<24I',T,t-48)
    s=sum((w&m)==(x&m) for w,m,x in zip(ws,ms,xs))
    if s>=17: best.append((s,t))
best.sort(reverse=True); print(' '.join('%08X(%d)'%(t,s) for s,t in best[:3]))
