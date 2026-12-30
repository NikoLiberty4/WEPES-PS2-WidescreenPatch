# portx.py cfg.json : port a set of pnaches from a source build to a close target build (same engine, code moved a little).
# cfg: ref (source EE dump), tgt (target EE image: ELF image or dump), title, files [[src,dst],...], heap {srcaddr: tgtaddr},
#      keep [srcaddr...] (cave words copied unchanged), wordfix {srcaddr: hexword}
#  - sites outside the code cave are found in the target by fuzzy code matching (xmap.Map.code), or by an exact
#    byte window for data;
#  - j/jal targets and lui/lo address pairs inside patched words are mapped the same way; heap/overlay addresses
#    (not in the executable) come from cfg.heap and must be measured on a running target;
#  - the source dump's patched words are first restored from the pnach comments;
#  - every "//original" comment is taken from the target image.
import sys,re,struct,json,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import xmap
C=json.load(open(sys.argv[1]))
H=lambda d:{int(k,16):(int(v,16) if isinstance(v,str) else v) for k,v in d.items()}
heap=H(C.get('heap',{})); drop={int(x,16) for x in C.get('drop',[])}; origof=H(C.get('origof',{})); wordfix=H(C.get('wordfix',{})); keep={int(x,16) for x in C.get('keep',[])}
CAVE_LO,CAVE_HI=0xF0000,0x100000
HEAPMIN=int(C.get('heapmin','800000'),16)   # addresses from here up are taken as heap/overlay (PES1's ELF runs at 00E6B000..01447000)
R=bytearray(open(C['ref'],'rb').read())
SRC=[(s,d) for s,d in C['files']]
# restore the source dump to the unpatched game
for s,_ in SRC:
    for l in open(s):
        m=re.match(r'patch=1,EE,([0-9A-F]{8}),word,[0-9A-F]{8} //([0-9A-F]{8})',l)
        if m:
            a=int(m[1],16)
            if not CAVE_LO<=a<CAVE_HI: struct.pack_into('<I',R,a,int(m[2],16))
        m=re.match(r'patch=1,EE,([0-9A-F]{8}),short,[0-9A-F]{4} //([0-9A-F]{4})',l)
        if m: struct.pack_into('<H',R,int(m[1],16),int(m[2],16))
rp=os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])),'ref_restored.bin'); open(rp,'wb').write(R)
M=xmap.Map(rp,C['tgt'],tspan=int(C.get('span','600000'),16),rspan=int(C.get('span','400000'),16)); T=M.T
rd=lambda a:struct.unpack_from('<I',T,a)[0]
rdh=lambda a:struct.unpack_from('<H',T,a)[0]
memo={}; how={}; CT=[]
def dwin(a,n=24):
    """exact byte window search for data"""
    for k in (n,32,48,64):
        lo=a-a%4-k; pat=bytes(R[lo:lo+2*k])
        if pat.count(0)>len(pat)*0.6: continue
        hits=[m.start() for m in re.finditer(re.escape(pat),T)]
        if len(hits)==1: return hits[0]+(a-lo)
    return None
def maddr(a,data=False):
    if CAVE_LO<=a<CAVE_HI: return a
    if a in heap: return heap[a]
    if a in memo: return memo[a]
    if a>=HEAPMIN: raise SystemExit('heap/overlay address %08X needs cfg.heap'%a)
    for b,t in list(memo.items()):
        if abs(b-a)<0x100 and how[b]=='code' and not data:
            c=t+(a-b); w=struct.unpack_from('<I',R,a)[0]
            if rd(c)&xmap.mask(w)==w&xmap.mask(w): memo[a]=c; how[a]='near'; return c
    t=None
    if not data: t,best=M.code(a)
    if t is not None: memo[a]=t; how[a]='code'; return t
    if not data:
        t,best=M.code(a,B=24,F=24)
        if t is None and len(best)>1 and best[0][0]>=26 and best[1][0]<=best[0][0]-12:
            t=best[0][1]; memo[a]=t; how[a]='loose%d/%d'%(best[0][0],best[1][0]); return t
        if t is not None: memo[a]=t; how[a]='code48'; return t
    t=dwin(a)
    if t is not None: memo[a]=t; how[a]='dwin'; return t
    v=M.data(a)
    if v:
        t=max(v,key=v.get); memo[a]=t; how[a]='xref%s'%dict((('%X'%k),c) for k,c in v.items()); return t
    v=nearxref(a)
    if v: t=max(v,key=v.get); memo[a]=t; how[a]='nearxref%s'%dict((('%X'%k),c) for k,c in v.items()); return t
    raise SystemExit('cannot map %08X'%a)
PAIRS=None
def nearxref(A,span=0x400,n=12):
    """map A by the shift of absolute lui/lo references to addresses near it"""
    global PAIRS
    if PAIRS is None:
        PAIRS=[]; RW=M.RW
        for i,w in enumerate(RW):
            if (w>>26)==0x0F and 0x10<=(w&0xFFFF)<0x200:
                rt=(w>>16)&31
                for k in range(1,6):
                    x=RW[i+k]
                    if ((x>>21)&31)==rt and (x>>26) in (0x09,0x23,0x2B,0x24,0x28,0x20,0x25,0x31,0x39):
                        PAIRS.append((i*4,(i+k)*4,((w&0xFFFF)<<16)+(((x&0xFFFF)^0x8000)-0x8000))); break
    near=sorted([p for p in PAIRS if abs(p[2]-A)<span],key=lambda p:abs(p[2]-A))[:n]
    res={}
    for lu,us,v in near:
        t,_=M.code(lu)
        if t is None: continue
        w=M.w(T,t); x=M.w(T,t+(us-lu))
        if (w>>26)!=0x0F or (x>>21)&31!=(w>>16)&31: continue
        nv=(((w&0xFFFF)<<16)+(((x&0xFFFF)^0x8000)-0x8000))
        res[A+nv-v]=res.get(A+nv-v,0)+1
    return res
def isaddr(v): return 0x100000<=v<0x2000000
LOOP=(0x09,0x0D,0x23,0x2B,0x24,0x28,0x20,0x25,0x31,0x39,0x21,0x29,0x37,0x3F)
for s,d in SRC:
    L=open(s).read().splitlines()
    occ={}; LW=[]
    for n,l in enumerate(L):
        m=re.match(r'patch=1,EE,([0-9A-F]{8}),word,([0-9A-F]{8})',l)
        if m: a=int(m[1],16); occ.setdefault(a,[]).append((n,int(m[2],16))); LW.append((n,a,int(m[2],16)))
    def near(a,n):
        """the write to a nearest to line n in the file (an address can be written twice: base block + override)"""
        o=occ.get(a)
        if not o: return None,None
        return min(o,key=lambda x:(abs(x[0]-n),-x[0]))
    # lui/lo pairs inside patched words (new: line number -> word)
    new={n:w for n,a,w in LW}
    for n,a,w in LW:
        if a in keep or a in wordfix or a in origof: continue
        if w>>26!=0xF or not (0x10<=(w&0xFFFF)<0x200): continue
        rt=(w>>16)&31; pairs=[]
        for k in range(1,12):
            pn,x=near(a+4*k,n)
            if x is None: break
            if ((x>>21)&31)==rt and (x>>26) in LOOP:
                lo=x&0xFFFF; pairs.append((pn,((w&0xFFFF)<<16)+(lo if x>>26==0x0D else ((lo^0x8000)-0x8000))))
                if (x>>26) not in (0x2B,0x28,0x29,0x39,0x3F,0x31,0x37) and ((x>>16)&31)==rt: break   # the pair instruction overwrote the base register
            elif ((x>>16)&31)==rt and (x>>26) in (0x09,0x0D,0x0F,0x23,0x24,0x25): break
        if not pairs:
            v=(w&0xFFFF)<<16
            if v not in heap: raise SystemExit('%s %08X lui %04X without pair: add to keep/wordfix/heap'%(s,a,w&0xFFFF))
            new[n]=(w&0xFFFF0000)|(heap[v]>>16); continue
        base=pairs[0][1]
        if CAVE_LO<=base<CAVE_HI: continue
        his=set()
        for pn,v in pairs:
            nv=heap[v] if v in heap else maddr(v); x=new[pn]
            new[pn]=(x&0xFFFF0000)|(nv&0xFFFF)
            his.add((nv>>16)&0xFFFF if x>>26==0x0D else ((nv+0x8000)>>16)&0xFFFF)   # ori zero-extends, the others sign-extend
        if len(his)!=1: raise SystemExit('%s %08X: lui shared by pairs needing different high halves %s'%(s,a,his))
        new[n]=(w&0xFFFF0000)|his.pop()
    for n,a,w in LW:
        if a in wordfix: new[n]=wordfix[a]
        if a in origof: new[n]=rd(maddr(origof[a]))
    out=[]; last={}   # an address written again: its comment shows the earlier write, as in the source
    for ln,l in enumerate(L):
        if l.startswith('gametitle='): out.append('gametitle='+C['title']); continue
        m=re.match(r'patch=1,EE,([0-9A-F]{8}),(word|short),([0-9A-F]+)(.*)$',l)
        if not m:
            m2=re.match(r'patch=1,EE,([0-9A-F]{8}),extended,([0-9A-F]{8})(.*)$',l)
            if m2:
                a=int(m2[1],16); key='%08X'%a
                if key not in C.get('extended',{}): raise SystemExit('extended line %s needs cfg.extended'%key)
                v=int(m2[2],16); v=heap.get(v,v) if key.startswith('E') else v
                out.append('patch=1,EE,%s,extended,%08X%s'%(C['extended'][key],v,m2[3])); continue
            out.append(l); continue
        a=int(m[1],16); typ=m[2]; tail=m[4]
        if a in drop: continue
        c=re.match(r' //([0-9A-F]+)(.*)$',tail); note=c[2] if c else ''
        if typ=='short':
            t=maddr(a,data=True); out.append('patch=1,EE,%08X,short,%s //%04X%s'%(t,m[3],rdh(t),note)); continue
        w=new[ln]
        if a not in keep and a not in wordfix and a not in origof and (w>>26) in (2,3):
            tg=(w&0x3FFFFFF)<<2
            if not CAVE_LO<=tg<CAVE_HI: w=(w&0xFC000000)|(maddr(tg)>>2)
        if CAVE_LO<=a<CAVE_HI: out.append('patch=1,EE,%08X,word,%08X%s'%(a,w,tail)); continue
        t=maddr(a); out.append('patch=1,EE,%08X,word,%08X //%08X%s'%(t,w,last.get(t,rd(t)),note)); last[t]=w
    def ctext(line):
        # remap addresses named in comment text
        i=line.find('//')
        if i<0: return line
        head,com=line[:i],line[i:]
        if head.startswith('patch='): com=re.sub(r'^//[0-9A-F]+','',com); pre=line[:i]+line[i:i+len(line[i:])-len(com)]
        else: pre=head
        def f(x):
            v=int(x[0],16)
            if not 0x100000<=v<0x2000000: return x[0]
            try: nv=maddr(v)
            except SystemExit: CT.append('unmapped %s in: %s'%(x[0],line.strip())); return x[0]
            if nv!=v: CT.append('%s -> %08X'%(x[0],nv))
            return '%08X'%nv
        return pre+re.sub(r'\b00[0-9A-F]{6}\b',f,com)
    out=[ctext(l) for l in out]
    for a,b in C.get('textfix',[]): out=[l.replace(a,b) for l in out]
    open(d,'w').write('\n'.join(out)+'\n')
print('comment remaps:'); [print(' ',x) for x in sorted(set(CT))]
print('mapped:')
for a,t in sorted(memo.items()): print(' %08X -> %08X %+6X %s'%(a,t,t-a,how[a]))
