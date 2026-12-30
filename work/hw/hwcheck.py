# hwcheck.py: classify every pnach line of every game against its original ELF
import glob,os,struct,re,collections
from pathlib import Path; REPO=str(Path(__file__).resolve().parents[2])  # the project folder
ROOT=REPO; H=ROOT+'/work/hw'
def segs(p):
    d=open(p,'rb').read(); phoff=struct.unpack_from('<I',d,0x1C)[0]; n=struct.unpack_from('<H',d,0x2C)[0]
    return [struct.unpack_from('<6I',d,phoff+32*i)[1:] for i in range(n) if struct.unpack_from('<I',d,phoff+32*i)[0]==1]
for g in sorted(os.listdir(H)):
    if not os.path.isdir(H+'/'+g): continue
    fam,game=g.split('_',1); d=f'{ROOT}/{fam}/{game}'
    elf=[f for f in os.listdir(H+'/'+g) if f!='SYSTEM.CNF'][0]; S=segs(f'{H}/{g}/{elf}')
    lo=min(va for off,va,pa,fs,ms in S); hi=max(va+ms for off,va,pa,fs,ms in S)
    C=collections.Counter(); ex=collections.defaultdict(list)
    for p in sorted(glob.glob(d+'/*.pnach')):
        k=os.path.basename(p).rsplit('_',1)[-1][:-6] if fam!='PES1' else 'all'
        for l in open(p):
            l=l.split('//')[0].strip()
            if not l.startswith('patch='): continue
            f=[x.strip() for x in l.split(',')]; a=int(f[2],16); typ=f[3]
            if f[0]!='patch=1': c='patch0'
            elif typ=='extended' or a>>28: c='extended'
            else:
                c=None
                for off,va,pa,fs,ms in S:
                    if va<=a<va+fs: c='file'
                    elif va+fs<=a<va+ms: c='BSS'
                if c is None: c='cave' if a<lo else 'above-ELF'
            C[(k,c)]+=1
            if c not in('file','cave'): ex[(k,c)].append(f[2])
    print('%-18s %s lo %08X hi %08X | %s'%(g,elf,lo,hi,' '.join('%s:%s=%d'%(k,c,n) for (k,c),n in sorted(C.items()) if c not in('file','cave'))))
    for kc,v in ex.items():
        if kc[1] in('BSS','above-ELF'): print('     ',kc,v[:6],'...' if len(v)>6 else '')
