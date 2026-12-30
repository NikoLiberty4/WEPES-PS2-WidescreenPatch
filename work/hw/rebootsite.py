# rebootsite.py: find the IOP-reboot call chain in each game: functions that reference the IOP image name string,
# their callers, and their callers' callers (jal sites).
import struct,os,sys,re
H=os.path.dirname(os.path.abspath(__file__))
def load(g):
    e=[f for f in os.listdir(H+'/'+g) if f!='SYSTEM.CNF'][0]; b=open(f'{H}/{g}/{e}','rb').read()
    phoff=struct.unpack_from('<I',b,0x1C)[0]; n=struct.unpack_from('<H',b,0x2C)[0]
    for i in range(n):
        t,off,va,pa,fs,ms=struct.unpack_from('<6I',b,phoff+32*i)
        if t==1 and fs: return va,b[off:off+fs]
def funcstart(W,va,a):
    i=(a-va)//4
    while i>0 and not ((W[i]&0xFFFF0000)==0x27BD0000 and W[i]&0x8000): i-=1   # addiu sp,sp,-N
    return va+4*i
def callers(W,va,f): return [va+4*i for i,w in enumerate(W) if w==(0x0C000000|(f>>2))]
for g in (sys.argv[1:] or sorted(x for x in os.listdir(H) if os.path.isdir(H+'/'+x))):
    va,d=load(g); W=struct.unpack_from('<%dI'%(len(d)//4),d)
    m=re.search(rb'[A-Z0-9]+\.IMG;1',d); s=va+m.start()
    # string start may be earlier (path prefix); accept refs to any address within 32 bytes before
    refs=[]
    for i,w in enumerate(W):
        if w>>26==0xF:
            rt=(w>>16)&31; hi=(w&0xFFFF)<<16
            for k in range(1,12):
                if i+k>=len(W): break
                x=W[i+k]
                if x>>26 in(9,0xD) and (x>>21)&31==rt:
                    lo=x&0xFFFF; a=(hi+(lo-0x10000 if (x>>26==9 and lo&0x8000) else lo))&0xFFFFFFFF
                    if s-32<=a<=s: refs.append(va+4*i)
                    break
    out=[]
    for r in refs[:3]:
        f=funcstart(W,va,r); c1=callers(W,va,f)
        out.append('ref %08X in %08X <- %s'%(r,f,' '.join('%08X(in %08X <- %s)'%(c,funcstart(W,va,c),','.join('%08X'%x for x in callers(W,va,funcstart(W,va,c)))) for c in c1[:3])))
    print('%-18s str %08X %s'%(g,s,' | '.join(out)))
