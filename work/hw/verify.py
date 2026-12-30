# verify.py: simulate loading each patched executable (segments + the boot stub's table copy) and compare with the
# original executable + every pnach write. Reports: missing/wrong patch words, unexpected changes, the per-frame routine.
import os,glob,struct,subprocess
from pathlib import Path; REPO=str(Path(__file__).resolve().parents[2])  # the project folder
D=REPO; W=D+'/work'
def image(p):
    d=open(p,'rb').read(); phoff=struct.unpack_from('<I',d,0x1C)[0]; n=struct.unpack_from('<H',d,0x2C)[0]; M={}
    for i in range(n):
        t,off,va,pa,fs,ms=struct.unpack_from('<6I',d,phoff+32*i)
        if t==1 and fs:
            for k in range(0,fs,4): M[va+k]=struct.unpack_from('<I',d,off+k)[0]
    return M,struct.unpack_from('<I',d,0x18)[0]
def run_stub(M,entry):
    # stub: lui t0 / addiu t0 = table; table: dest, count, words..., 0
    hi=M[entry]&0xFFFF; lo=M[entry+4]&0xFFFF; t=((hi<<16)+(lo-0x10000 if lo&0x8000 else lo))&0xFFFFFFFF
    R={}
    while M.get(t,0):
        dst,cnt=M[t],M[t+4]; t+=8
        for k in range(cnt): R[dst+4*k]=M[t]; t+=4
    return R
import re
for h in sorted(glob.glob(W+'/hw/*_*/')):
    fam,game=os.path.basename(h[:-1]).split('_',1)
    src=[h+f for f in os.listdir(h) if f!='SYSTEM.CNF'][0]; name=os.path.basename(src)
    gd=f'{D}/{fam}/{game}'; dst=gd+'/'+name
    O,_=image(src); P,entry=image(dst); R=run_stub(P,entry)
    mem=dict(P); mem.update(R)
    # expected: original + pnach writes (same set of files as mkhw_all)
    out=subprocess.run(['python3','-c','import sys;__file__="%s/hw/mkhw_all.py";sys.argv=["x","%s"];exec(open(__file__).read().replace("r=subprocess.run(args","print(\\"PN\\",pn);continue;r=subprocess.run(args"))'%(W,game)],capture_output=True,text=True).stdout
    pn=eval(out.split('PN',1)[1].strip()) if 'PN' in out else []
    exp=dict(O); bad=0; nw=0; ext=0
    for p in pn:
        for l in open(p):
            l=l.split('//')[0].strip()
            if not l.startswith('patch=1,EE,'): continue
            f=[x.strip() for x in l.split(',')]; a=int(f[2],16); v=int(f[4],16)
            if f[3]=='extended': ext+=1; continue
            sz={'word':4,'short':2,'byte':1}[f[3]]; wa=a&~3; sh=(a&3)*8; m=((1<<(8*sz))-1)<<sh
            exp[wa]=(exp.get(wa,0)&~m)|((v<<sh)&m); nw+=1
    diffs=[a for a in set(exp)|set(mem) if a<0x02000000 and exp.get(a,0)!=mem.get(a,0) and not (0xFFE00<=a<0x100000)]
    stub=[a for a in diffs if a>=entry-0x10 and a<entry+0x2000 and a not in O]   # stub + table in the BSS
    other=[a for a in diffs if a not in stub]
    poll=[mem.get(0xFFE00+4*k,0) for k in range(16)]
    print('%-10s writes %4d ext %d  unexpected %d %s  routine %s'%(game,nw,ext,len(other),['%08X'%a for a in sorted(other)[:6]],'yes' if poll[0] else '-'))
