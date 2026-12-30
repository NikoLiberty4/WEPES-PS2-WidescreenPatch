# fm2.py ref tgt lo hi win addr...: vote-based fuzzy match (masked words of a +-win window) anywhere in tgt[lo:hi]
import sys,struct,collections
R=open(sys.argv[1],'rb').read(); T=open(sys.argv[2],'rb').read(); lo=int(sys.argv[3],16); hi=int(sys.argv[4],16); W=int(sys.argv[5])
def mask_old(w):
    op=w>>26
    if op in (2,3): return 0xFC000000
    if op in (0x0F,0x09,0x0D,0x23,0x2B,0x31,0x39,0x24,0x28,0x25,0x29,0x27,0x37,0x3F,0x1E,0x1F,4,5,1,0x14,0x15,0x0A,0x0B,0x0C): return 0xFFFF0000
    return 0xFFFFFFFF
def mask(w):
    op=w>>26
    if op==0: return 0xFC00003F
    if op in (0x11,0x12): return 0xFFE0003F
    if op==0x0F: return 0xFC00FFFF
    if op in (0x23,0x2B,0x31,0x39,0x24,0x28,0x25,0x29,0x27,0x37,0x3F,0x1E,0x1F): return 0xFC00FFFF
    return 0xFC000000
idx=collections.defaultdict(list)
for a in range(lo,hi,4):
    w=struct.unpack_from('<I',T,a)[0]
    if w==0: continue
    idx[w&mask(w)].append(a)
for s in sys.argv[6:]:
    a=int(s,16); votes=collections.Counter()
    for k in range(-W,W+1):
        w=struct.unpack_from('<I',R,a+4*k)[0]
        if w==0: continue
        L=idx.get(w&mask(w),[])
        if len(L)>3000: continue
        for t in L: votes[t-4*k]+=1
    print(s,' '.join('%08X(%d)'%(t,v) for t,v in votes.most_common(3)),'/',2*W+1)
