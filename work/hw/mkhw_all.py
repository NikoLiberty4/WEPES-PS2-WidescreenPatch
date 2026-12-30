# mkhw_all.py: build the real-hardware executables of every game except the PES2 family (that one: pes2/mkhw.py).
# Each is the original disc executable (work/hw/<FAM>_<GAME>/) with all the game's pnaches baked in by
# tools/elfpatch.py: the same patches as the Android all-in-one file (widescreen + 60 Hz + max level of detail +
# Broadcasting camera, whichever the game has; WE9US without 60 Hz). The conditional side-radar codes become a
# per-frame routine called from the main loop's per-frame call (FRAME, found with hw/framesite.py).
# Output: <family>/<game>/<executable name>, next to the pnaches. The PES1 family uses --relocate instead of the per-frame installer.
# Since 2026-12-22 (v0.7) PES3-PES2008 use --relocate too (caves 000FE000-000FFFFF -> 01FBE000-01FBFFFF, away from the area
# the IOP reboot wipes and from OPL's EE core); the per-frame routine at 01F80000 still runs the radar E-codes.
import subprocess,os,sys,glob
from pathlib import Path; REPO=str(Path(__file__).resolve().parents[2])  # the project folder
D=REPO; W=D+'/work'
FRAME={'PES3':0x010E0488,'PES3IT':0x010E0488,'WE7':0x0116B530,'WE7LE':0x01113668,'WE7US':0x010E0488,
       'PES4':0x001204D0,'PES4IT':0x001204D0,'WE8':0x001205F0,'WE8I':0x00120560,'WE8LE':0x001209F0,
       'PES5':0x00120A88,'PES5IT':0x00120A88,'WE9':0x001209A8,'WE9LE':0x001209A0,'WE9US':0x00120A88,
       'PES6':0x001210F8,'PES6DE':0x001210F8,'PES6ES':0x001210F8,'PES6FR':0x001210F8,'PES6IT':0x00121138,'WE10':0x00120D10,'WEPES2007':0x00121138,
       'PES2008EU':0x00121148,'PES2008US':0x001211C8,'WE2008':0x00121198}
NOCOND='--no-cond' in sys.argv[1:]   # leave the side-radar E-codes out (real-PS2 radar bug, v0.7-test3)
only=[a for a in sys.argv[1:] if a!='--no-cond']
for h in sorted(glob.glob(W+'/hw/*_*/')):
    fam,game=os.path.basename(h[:-1]).split('_',1)
    if only and game not in only: continue
    if fam=='PES2': continue   # built by pes2/mkhw.py (own sources, --relocate); building it here too overwrote those files
    src=[h+f for f in os.listdir(h) if f!='SYSTEM.CNF'][0]; name=os.path.basename(src)
    gd=f'{D}/{fam}/{game}'
    b=os.path.basename(glob.glob(gd+'/*_widescreen.pnach')[0])[:-len('_widescreen.pnach')]
    parts=['widescreen']+[k for k in ('60Hz','LOD','camera') if os.path.exists(f'{gd}/{b}_{k}.pnach') and not (k=='60Hz' and game=='WE9US')]
    # PES3 to PES2008 families (NikoLiberty4, 2026-12-07): two executables, <game>/Boot File/Better LOD/ (with max level of detail) and
    # <game>/Boot File/Original LOD/ (without), for real-PS2
    # testers who want the patch without the extra load of the LOD change
    builds=([(gd+'/Boot File/Better LOD/'+name,parts),(gd+'/Boot File/Original LOD/'+name,[k for k in parts if k!='LOD'])] if fam in ('PES3','PES4','PES5','PES6','PES2008') and 'LOD' in parts else [(gd+'/'+name,parts)])
    for dst,bp in builds:
        os.makedirs(os.path.dirname(dst),exist_ok=True)
        pn=[f'{gd}/{b}_{k}.pnach' for k in bp]
        # PES1 family (PES1, WE5, WE5FE): no per-frame site; their caves are moved to high RAM instead (--relocate)
        args=['python3','-I',W+'/tools/elfpatch.py']+(['--frame=%08X'%FRAME[game],'--frame-install','--relocate']+(['--no-cond'] if NOCOND else []) if game in FRAME else ['--relocate'] if fam=='PES1' else [])+[src,dst]+pn
        r=subprocess.run(args,capture_output=True,text=True)
        if r.returncode: sys.exit(game+': '+r.stdout+r.stderr)
        o=os.path.getsize(src); n=os.path.getsize(dst)
        print('%-10s %-12s %-28s %8d -> %8d bytes (%s)'%(game+(' noLOD' if 'Original LOD' in dst else ''),name,'+'.join(bp),o,n,'fits in place' if (n+2047)//2048<=(o+2047)//2048 else 'LARGER: needs sectors'))
        for l in r.stdout.splitlines():
            if l.startswith(('per-frame','relocated')): print('           '+l)
