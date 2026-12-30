# stalecheck.py FAMILY [GAME...]: find savestates whose RAM still holds code/data from OLD versions of our patches.
# Old writes come from every release ZIP of the family, work files named after the game, and the folder in OLD_PNACHES.
# A savestate is stale at an address when the current pnaches (all sections) don't write that value there, but its RAM
# (eeMemory.bin inside the .p2s) holds an old patched value that differs from the game's original (//XXXX), at an
# address the current pnaches never write (they rewrite their own addresses every frame, so those are harmless).
import sys,os,re,glob,zipfile,struct,collections,subprocess
def eemem(st):
    # savestate entries are zstd-compressed (zip method 93): take the raw bytes and decompress with the zstd tool
    Z=zipfile.ZipFile(st); i=Z.getinfo('eeMemory.bin'); f=open(st,'rb'); f.seek(i.header_offset); h=f.read(30)
    n,e=struct.unpack_from('<HH',h,26); f.seek(i.header_offset+30+n+e); raw=f.read(i.compress_size)
    if i.compress_type==0: return raw
    return subprocess.run(['zstd','-dc'],input=raw,capture_output=True,check=True).stdout
from pathlib import Path; REPO=str(Path(__file__).resolve().parents[2])  # the project folder
D=REPO; W=D+'/work'
SS=os.path.expanduser('~/Library/Application Support/ARMSX2/sstates')
SCR=os.environ.get('OLD_PNACHES','/nonexistent')   # optional: another folder with old test files
fam=sys.argv[1]; games=sys.argv[2:] or [os.path.basename(d.rstrip('/')) for d in glob.glob(f'{D}/{fam}/*/') if os.path.basename(d.rstrip('/'))!='Releases']
R=re.compile(r'^patch=1,EE,([0-9A-Fa-f]{8}),(word|short|byte),([0-9A-Fa-f]+)(?:\s*//\s*([0-9A-Fa-f]+))?')
SZ={'word':4,'short':2,'byte':1}
def parse(text):
    out=[]; skip=0
    for l in text.splitlines():
        m=R.match(l.strip())
        if not m: continue
        a=int(m.group(1),16)
        if a>=0x02000000 or a<0x80000: continue      # E-codes and their conditional lines
        out.append((a,m.group(2),int(m.group(3),16),int(m.group(4),16) if m.group(4) else None))
    return out
for g in games:
    cur=glob.glob(f'{D}/{fam}/{g}/*.pnach')
    if not cur: continue
    base=os.path.basename(cur[0]).split('_')[0]+'_'+os.path.basename(cur[0]).split('_')[1]
    now=set(); nowaddr=collections.defaultdict(set)
    for f in cur:
        for a,t,v,o in parse(open(f,errors='replace').read()): now.add((a,t,v)); nowaddr[a].add(v)
    old={}
    texts=[]
    for z in glob.glob(f'{D}/{fam}/Releases/*/*.zip'):
        Z=zipfile.ZipFile(z)
        for n in Z.namelist():
            if base in n and n.endswith('.pnach'): texts.append(Z.read(n).decode('latin-1'))
    for f in glob.glob(f'{W}/**/{base}*.pnach',recursive=True)+glob.glob(f'{SCR}/**/*{base}*.pnach',recursive=True):
        try: texts.append(open(f,errors='replace').read())
        except Exception: pass
    for t in texts:
        for a,ty,v,o in parse(t):
            if (a,ty,v) in now: continue
            if v==0: continue
            old.setdefault((a,ty,v),o)
    serial=base.replace('_',' (',1)+')'
    states=sorted(glob.glob(f'{SS}/{serial}.*.p2s'))
    print(f'== {g} {base}: {len(texts)} old/variant files, {len(old)} old writes not in the current files, {len(states)} savestates')
    for st in states:
        try: ee=eemem(st)
        except Exception as e: print('  ',os.path.basename(st),'unreadable',e); continue
        hits=[]
        for (a,ty,v),o in old.items():
            n=SZ[ty]; ram=int.from_bytes(ee[a:a+n],'little')
            if ram==v and (o is None or ram!=o) and not any(b in nowaddr for b in range(a&~3,a+n)): hits.append((a,ty,v,o))   # the current pnaches rewrite their own addresses every frame
        # only report hits whose address the current files do not write at all, or write differently
        hits.sort()
        print('  %-30s %s'%(os.path.basename(st),'clean' if not hits else '%d stale: '%len(hits)+' '.join('%08X=%X'%(a,v) for a,t,v,o in hits[:8])+(' ...' if len(hits)>8 else '')))
