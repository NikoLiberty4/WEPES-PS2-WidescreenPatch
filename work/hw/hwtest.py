# hwtest.py GAME [GAME...]: boot-test the patched executables in ARMSX2. For each game: temporary ISO with the patched
# executable (tools/isopatch.py; CHDs are extracted first), game settings for its new CRC (no fast boot, 16:9), boot,
# poll the cave marker every 5 s for 70 s (wiped by the IOP reboot, then back), screenshots to pes2/shots/hwt_<game>_N.png.
# The temporary ISO and settings are deleted afterwards.
import sys,os,subprocess,time,re,struct,glob
from pathlib import Path; REPO=str(Path(__file__).resolve().parents[2])  # the project folder
D=REPO; W=D+'/work'
TMP=os.environ.get('HWTMP',W+'/hw/tmp'); os.makedirs(TMP,exist_ok=True)
GS=os.path.expanduser('~/Library/Application Support/ARMSX2/gamesettings')
discs=dict(l.split('|') for l in open(W+'/hw/extract.sh').read().split("<<'L'\n")[1].split('\nL')[0].splitlines())
sys.path.insert(0,W+'/tools'); import pine
for arg in sys.argv[1:]:
    game,_,var=arg.partition(':')   # PES3-PES2008 families: GAME tests <game>/Boot File/Better LOD/<exe>, GAME:noLOD the Original LOD one
    key=[k for k in discs if k.split('_',1)[1]==game][0]; fam=key.split('_')[0]
    h=W+'/hw/'+key; name=[f for f in os.listdir(h) if f!='SYSTEM.CNF'][0]
    exe=f'{D}/{fam}/{game}/'+(('Boot File/Original LOD/' if var else 'Boot File/Better LOD/') if fam in ('PES3','PES4','PES5','PES6','PES2008') else '')+name
    disc=D+'/'+discs[key]
    if disc.endswith('.chd'):
        iso=TMP+'/src.iso'
        cd=any(t in subprocess.run(['chdman','info','-i',disc],capture_output=True,text=True).stdout for t in ("'CHT2'","'CHTR'","'CHCD'"))
        if cd or subprocess.run(['chdman','extractdvd','-i',disc,'-o',iso,'-f'],capture_output=True).returncode:
            # CD image (e.g. the English PES1): extractcd gives raw 2352-byte sectors; keep the 2048-byte user data of each
            # Mode 2 Form 1 sector (offset 24) so isopatch.py gets a plain ISO
            raw=TMP+'/src.bin'
            subprocess.run(['chdman','extractcd','-i',disc,'-o',TMP+'/src.cue','-ob',raw,'-f'],capture_output=True,check=True)
            with open(raw,'rb') as fi, open(iso,'wb') as fo:
                while True:
                    sct=fi.read(2352)
                    if len(sct)<2352: break
                    fo.write(sct[24:2072] if sct[15]==2 else sct[16:2064])
            os.remove(raw)
    else: iso=disc
    out=TMP+'/test.iso'
    print(subprocess.run(['python3','-I',W+'/tools/isopatch.py',iso,out,name,exe],capture_output=True,text=True).stdout.strip().split('\n')[-1])
    if iso.startswith(TMP): os.remove(iso)
    crc=re.search(r'CRC ([0-9A-F]{8})',subprocess.run(['python3','-I',W+'/tools/elfcrc.py',exe],capture_output=True,text=True).stdout).group(1)
    ser=name.replace('_','-').replace('.','')
    ini=f'{GS}/{ser}_{crc}.ini'; open(ini,'w').write('[EmuCore]\nEnableFastBoot = false\n\n[EmuCore/GS]\nAspectRatio = 16:9\n')
    if fam=='PES1':   # --relocate build: the 2D cave's first word, moved from 000FE000 to 01FBE000
        w=[l for l in open(glob.glob(f'{D}/{fam}/{game}/*_widescreen.pnach')[0]) if l.startswith('patch=1,EE,000FE000,')][0]
        ma,mv=0x01FBE000,int(w.split(',')[4][:8],16)
    elif fam=='PES2':   # --relocate build since v0.7 (no IOP reboot, no stash): the first cave word of the widescreen pnach, +01EC0000
        w=[l.split(',') for l in open(glob.glob(f'{D}/{fam}/{game}/*_widescreen.pnach')[0]) if l.startswith('patch=1,EE,000F')][0]
        ma,mv=int(w[2],16)+0x01EC0000,int(w[4][:8],16)
    else:
        b=open(exe,'rb').read(); phoff=struct.unpack_from('<I',b,0x1C)[0]; t,off,va,pa,fs,ms=struct.unpack_from('<6I',b,phoff)
        e=struct.unpack_from('<I',b,0x18)[0]; rd=lambda a:struct.unpack_from('<I',b,off+a-va)[0]
        tab=((rd(e+8)&0xFFFF)<<16)+(((rd(e+12)&0xFFFF)^0x8000)-0x8000)
        # stash routine words start at tab+8: lui t0,hi(MK) / lw t1,lo(MK)(t0) / lui t2 / ori t2 at words 6..9
        w=[rd(tab+8+4*k) for k in range(10)]
        ma=((w[6]&0xFFFF)<<16)+(((w[7]&0xFFFF)^0x8000)-0x8000); mv=((w[8]&0xFFFF)<<16)|(w[9]&0xFFFF)
    subprocess.run(['zsh',W+'/tools/boot.sh',out])
    wid=subprocess.run([W+'/pes3/wid'],capture_output=True,text=True).stdout.strip()
    log=[]
    for k in range(1,15):
        time.sleep(5)
        try: s=pine.conn(); v=pine.r32(s,ma)
        except Exception: v=None
        log.append('ok' if v==mv else ('0' if v==0 else '?' if v is None else 'x'))
        if k%3==0:
            f=f'{W}/pes2/shots/hwt_{game}{var}_{k//3}.png'
            subprocess.run(['screencapture','-x','-o','-l'+wid,f]); subprocess.run(['sips','-Z','800',f,'--out',f],capture_output=True)
    print('%-10s CRC %s marker %08X: %s'%(arg,crc,ma,' '.join(log)))
    subprocess.run(['pkill','-x','ARMSX2']); time.sleep(2)
    os.remove(out); os.remove(ini)
