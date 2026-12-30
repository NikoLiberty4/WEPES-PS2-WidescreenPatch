import glob,os,struct,subprocess,zipfile,sys
from pathlib import Path; REPO=str(Path(__file__).resolve().parents[2])  # the project folder
ROOT=REPO
SS=os.path.expanduser('~/Library/Application Support/ARMSX2/sstates')
def ee(p):
    z=zipfile.ZipFile(p); i=z.getinfo('eeMemory.bin'); f=open(p,'rb'); f.seek(i.header_offset); h=f.read(30)
    n,e=struct.unpack_from('<HH',h,26); f.seek(i.header_offset+30+n+e); raw=f.read(i.compress_size)
    return raw if i.compress_type==0 else subprocess.run(['zstd','-dc'],input=raw,capture_output=True,check=True).stdout
for cam in sorted(glob.glob(ROOT+'/PES*/*/*_camera.pnach')):
    b=os.path.basename(cam); ser,crc=b.split('_')[:2]
    L=[l for l in open(cam).read().split('\n') if l.startswith('patch=')]
    hook=int(L[0].split(',')[2],16); W={int(l.split(',')[2],16):int(l.split(',')[4][:8],16) for l in L if ',word,' in l}
    base=int(L[2].split(',')[2],16)
    lui=W[base+8]&0xFFFF; lbu=W[base+12]&0xFFFF; ta=(lui<<16)+(lbu-0x10000 if lbu&0x8000 else lbu)
    out=[]
    for p in sorted(glob.glob(f'{SS}/{ser} ({crc}).0[0-9].p2s')):
        try: m=ee(p)
        except Exception as e: continue
        r=lambda a: struct.unpack_from('<I',m,a)[0]
        jt=(r(hook+0xC)&0x3FFFFFF)<<2; fa=None; hi=None
        for i in range(12):
            w=r(jt+4*i)
            if w>>26==15: hi=hi or {}; hi[(w>>16)&31]=(w&0xFFFF)<<16
            if w>>26==57 and (w>>16)&31==12 and hi and (w>>21)&31 in hi: lo=w&0xFFFF; fa=hi[(w>>21)&31]+(lo-0x10000 if lo&0x8000 else lo); break
        f=struct.unpack('<f',m[fa:fa+4])[0] if fa else 0
        out.append('s%s:t%d/%.0f'%(p[-6:-4],m[ta],f))
    print(ser,crc,' '.join(out))
