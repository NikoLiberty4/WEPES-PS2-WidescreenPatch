# heapfind.py ADDR...: map data addresses from the Italian image to the English one through the lui/lo pairs that use them
import sys,struct,os
sys.path.insert(0,'tools'); import xmap
M=xmap.Map('pes1en/ref.bin','pes1en/elf.bin')
R=open('pes1en/ref.bin','rb').read(); T=M.T
w=lambda B,a:struct.unpack_from('<I',B,a)[0]
def refs(B,A,lo=0xE6B000,hi=0x1210000):
    out=[]
    for i in range(lo,hi,4):
        x=w(B,i)
        if x>>26!=0x0F: continue
        rt=(x>>16)&31
        for k in range(1,8):
            y=w(B,i+4*k)
            if (y>>21)&31==rt and (y>>26) in (0x09,0x23,0x2B,0x24,0x28,0x20,0x25,0x31,0x39,0x0D,0x37,0x3F,0x21,0x29):
                v=((x&0xFFFF)<<16)+((((y&0xFFFF)^0x8000)-0x8000) if (y>>26)!=0x0D else (y&0xFFFF))
                out.append((i,i+4*k,v)); break
    return out
RR=refs(R,0); SPAN=int(os.environ.get("SPAN","64"),0)
for A in [int(a,16) for a in sys.argv[1:]]:
    res={}
    for lu,us,v in [p for p in RR if abs(p[2]-A)<SPAN]:
        t,_=M.code(lu)
        if t is None: continue
        x=w(T,t); y=w(T,t+(us-lu))
        if x>>26!=0x0F: continue
        nv=((x&0xFFFF)<<16)+((((y&0xFFFF)^0x8000)-0x8000) if (y>>26)!=0x0D else (y&0xFFFF))
        res[A+nv-v]=res.get(A+nv-v,0)+1
    print('%08X ->'%A, {('%08X'%k):c for k,c in sorted(res.items(),key=lambda kv:-kv[1])})
