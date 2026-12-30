# framesite.py: find the main loop's per-frame call (the call the PAL 60 Hz patches hook) in every game, by matching
# the code around the known PAL site (J-type targets and 16-bit immediates masked)
import struct,os,sys
H=os.path.dirname(os.path.abspath(__file__))
def load(g):
    d=[f for f in os.listdir(H+'/'+g) if f!='SYSTEM.CNF'][0]; b=open(f'{H}/{g}/{d}','rb').read()
    phoff=struct.unpack_from('<I',b,0x1C)[0]; n=struct.unpack_from('<H',b,0x2C)[0]; M={}
    for i in range(n):
        t,off,va,pa,fs,ms=struct.unpack_from('<6I',b,phoff+32*i)
        if t==1: M[va]=b[off:off+fs]
    return M
def word(M,a):
    for va,d in M.items():
        if va<=a<va+len(d): return struct.unpack_from('<I',d,a-va)[0]
def mask(w):
    op=w>>26
    if op in(2,3): return w&0xFC000000
    if op not in(0,0x10,0x11,0x12): return w&0xFFFF0000
    return w
REF={'PES3':('PES3_PES3',0x010E0488),'PES4':('PES4_PES4',0x001204D0),'PES5':('PES5_PES5',0x00120A88),'PES6':('PES6_PES6',0x001210F8),'PES2008':('PES6_PES6',0x001210F8)}
R=16
out={}
for g in sorted(x for x in os.listdir(H) if os.path.isdir(H+'/'+x) and not x.startswith('PES1')):
    rg,rs=REF[g.split('_')[0]]; RM=load(rg); sig=[mask(word(RM,rs+4*k)) for k in range(-R,R+1)]
    M=load(g); best=(0,0)
    for va,d in M.items():
        W=[mask(x) for x in struct.unpack_from('<%dI'%(len(d)//4),d)]
        for i in range(R,len(W)-R):
            if W[i]>>26!=3: continue
            s=sum(1 for k in range(-R,R+1) if W[i+k]==sig[k+R])
            if s>best[0]: best=(s,va+4*i)
    w=word(M,best[1]); out[g]=best[1]
    print('%-18s site %08X score %d/%d  jal %08X'%(g,best[1],best[0],2*R+1,(w&0x3FFFFFF)<<2))
