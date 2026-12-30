# xmap.py: shared helpers to map PES4 code/data addresses into another build
import struct
def mask(w):
    op=w>>26
    if op in (2,3): return 0xFC000000
    if op==0x0F: return 0xFFFF0000
    if (w>>21)&31==28: return 0xFFFF0000
    return 0xFFFFFFFF
class Map:
    def __init__(s,ref,tgt,refgp=0x332A70,tspan=0x600000,rspan=0x400000):
        # tspan/rspan: how much of the target image is searched and of the source image indexed (PES1 runs at 00E6B000..)
        s.R=open(ref,'rb').read(); s.T=open(tgt,'rb').read()[:tspan]; s.refgp=refgp; s.tgp=None
        s.RW=struct.unpack('<%dI'%(rspan//4),s.R[:rspan])
    def code(s,a,B=12,F=12):
        ws=struct.unpack_from('<%dI'%(B+F),s.R,a-4*B); ms=[mask(w) for w in ws]; T=s.T
        cands=set(); full=[k for k in range(B+F) if ms[k]==0xFFFFFFFF and ws[k] not in (0,0x03E00008,0x27BD0010,0x27BDFFF0)]
        for k in full[::2][:8]:
            pat=struct.pack('<I',ws[k]); j=0
            while True:
                j=T.find(pat,j+1)
                if j<0 or len(cands)>6000: break
                if j%4==0: cands.add(j-4*(k-B))
        best=[]
        for t in cands:
            if t<4*B or t+4*F>len(T): continue
            xs=struct.unpack_from('<%dI'%(B+F),T,t-4*B)
            best.append((sum((w&m)==(x&m) for w,m,x in zip(ws,ms,xs)),t))
        best.sort(reverse=True)
        if not best or best[0][0]<B+F-6 or (len(best)>1 and best[1][0]>=best[0][0]-2): return None,best[:2]
        return best[0][1],best[:2]
    def w(s,m,a): return struct.unpack_from('<I',m,a)[0]
    def absrefs(s,A):
        hi=((A+0x8000)>>16)&0xFFFF; lo=A&0xFFFF; out=[]
        for i,w in enumerate(s.RW):
            if (w>>26)==0x0F and (w&0xFFFF)==hi:
                rt=(w>>16)&31
                for k in range(1,8):
                    x=s.RW[i+k]
                    if ((x>>21)&31)==rt and (x&0xFFFF)==lo and (x>>26) in (0x09,0x23,0x2B,0x24,0x28,0x20,0x25,0x31,0x39): out.append((i*4,(i+k)*4)); break
        return out
    def data(s,A,n=4):
        """map an absolute (lui/lo) data address via code that uses it"""
        res={}
        for lu,us in s.absrefs(A)[:n]:
            t,_=s.code(lu)
            if t is None: continue
            d=us-lu; w=s.w(s.T,t); x=s.w(s.T,t+d)
            if (w>>26)!=0x0F or (x>>21)&31!=(w>>16)&31: continue
            v=(((w&0xFFFF)<<16)+(((x&0xFFFF)^0x8000)-0x8000))&0xFFFFFFFF
            res[v]=res.get(v,0)+1
        return res
    def gpdata(s,A,n=4):
        off=A-s.refgp; res={}
        refs=[i*4 for i,w in enumerate(s.RW) if (w>>21)&31==28 and (w>>26) in (0x23,0x2B,0x24,0x20,0x28) and (((w&0xFFFF)^0x8000)-0x8000)==off][:n]
        for r in refs:
            t,_=s.code(r)
            if t is None: continue
            x=s.w(s.T,t)
            if (x>>21)&31!=28: continue
            o=((x&0xFFFF)^0x8000)-0x8000; res[o]=res.get(o,0)+1
        return res
