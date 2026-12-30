import os,re,glob,filecmp,sys
from pathlib import Path; REPO=str(Path(__file__).resolve().parents[2])  # the project folder
ROOT=REPO
INST=os.path.expanduser('~/Library/Application Support/ARMSX2/patches')
COPY=os.environ.get('PNACH_COPY','')   # optional: a folder with a second copy of the Android files
PL=re.compile(r'^patch=(\d),(EE),([0-9A-Fa-f]{8}),(byte|short|word|extended),([0-9A-Fa-f]+)')
def parse(p):
    out=[];bad=[]
    for i,l in enumerate(open(p,encoding='utf-8',errors='replace').read().splitlines(),1):
        s=l.strip()
        if s.startswith('patch='):
            m=PL.match(s)
            if not m: bad.append((i,s)); continue
            out.append((m.group(3).upper(),m.group(4),m.group(5).upper(),i))
    return out,bad
games=sorted(d for d in glob.glob(ROOT+'/PES*/*/') if glob.glob(d+'*_widescreen.pnach'))
for d in games:
    ws=glob.glob(d+'*_widescreen.pnach')[0]; b=os.path.basename(ws)[:-len('_widescreen.pnach')]
    print('==',d[len(ROOT)+1:],b)
    files={f:parse(f) for f in glob.glob(d+b+'_*.pnach')}
    for f,(pl,bad) in files.items():
        for x in bad: print('  BAD LINE',os.path.basename(f),x)
        txt=open(f,'rb').read()
        if not txt.endswith(b'\n'): print('  no trailing newline',os.path.basename(f))
        if b'\r' in txt: print('  CR in',os.path.basename(f))
        if b'gametitle' not in txt: print('  no gametitle',os.path.basename(f))
        seen={}
        for a,t,v,i in pl:
            if t=='extended': continue
            if (a,t) in seen and seen[(a,t)]!=v: print('  dup addr differing',os.path.basename(f),a,seen[(a,t)],v,'line',i)
            seen[(a,t)]=v
    # cross-file overlap
    W={}
    for f,(pl,_) in files.items():
        for a,t,v,i in pl:
            if t=='extended': continue
            W.setdefault(a,{})[os.path.basename(f)[len(b)+1:-6]]=v
    for a,m in W.items():
        if len(m)>1 and len(set(m.values()))>1: print('  CONFLICT',a,m)
        elif len(m)>1 and not a.startswith('000FF'): pass
    # android coverage
    af=d+'android/'+b+'.pnach'
    if os.path.exists(af):
        apl,abad=parse(af)
        for x in abad: print('  BAD LINE android',x)
        aset={(a,t,v) for a,t,v,i in apl}
        for f,(pl,_) in files.items():
            k=os.path.basename(f)[len(b)+1:-6]
            miss=[(a,t,v) for a,t,v,i in pl if (a,t,v) not in aset]
            if miss: print('  android missing from',k,len(miss),miss[:3])
        dset={(a,t,v) for f,(pl,_) in files.items() for a,t,v,i in pl}
        extra=[x for x in aset if x not in dset]
        if extra: print('  android extra',len(extra),sorted(extra)[:4])
        if os.path.isdir(COPY):
            n=os.path.join(COPY,b+'.pnach')
            print('  COPY', 'same' if os.path.exists(n) and filecmp.cmp(af,n,False) else 'DIFFERENT/MISSING')
    else: print('  (no android file)')
    for f in files:
        i=os.path.join(INST,os.path.basename(f))
        if not (os.path.exists(i) and filecmp.cmp(f,i,False)): print('  installed differs/missing',os.path.basename(f))
    # camera spec
    cam=d+b+'_camera.pnach'
    if os.path.exists(cam):
        t=open(cam).read()
        # zoom-out: TV1 1430/1.35, TV2/3 lui 44B5 = 1448; PES3 family: TV1 1800/1.4 (cave 000FF200), TV2/3 1256 (449D), TV cameras 5% higher and 10% closer
        if 'short,EA7A //EB80' in t: ok=all(s in t for s in ['short,FF80 //FEE0','short,3C4D //4300','short,F14D //F200','short,3A80 //4100','3C0244A0','3442B6DB','3C03449D']) and t.count('3C02449D //3C0244DC')==5; tv='449D //'
        else: ok=all(s in t for s in ['3C024484','3442684C','ED46']) and ('EE80' in t or 'C58C0000' in t); tv='44B5 //'
        print('  camera spec', 'OK' if ok else 'MISMATCH', 'TV2/3 sites',t.count(tv))
    print('  files:',sorted(os.path.basename(f)[len(b)+1:-6] for f in files))
