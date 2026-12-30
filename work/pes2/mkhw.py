# mkhw.py: build the real-hardware ELFs of the PES2 family (pnach patches baked into the game executable with
# tools/elfpatch.py). Each goes next to its pnach files (same folder), under the executable's original disc name.
# PES2 has one build only, with 60 Hz enabled (NikoLiberty4, 2026-12-03).
# v0.7 (2026-12-22): --relocate moves the caves 000C0000-000FFFFF to 01F80000-01FBFFFF, out of the low RAM that
# OPL/Neutrino use for their EE core and module storage (0x84000-0x100000). No IOP reboot in this family, so no stash.
# Original executables (extracted from your own discs) are in work/pes2/elf, we6elf, we6us, feelf.
import subprocess,os,sys
from pathlib import Path; REPO=str(Path(__file__).resolve().parents[2])  # the project folder
D=REPO; W=D+'/work'
G=[('PES2/PES2','pes2/elf/SLES_511.14','PES2/PES2/SLES-51114_768D7B3C',['widescreen','camera','60Hz']),
   ('PES2/WE6','pes2/we6elf/SLPM_621.59','PES2/WE6/SLPM-62159_BE6878CC',['widescreen','camera']),
   ('PES2/WE6US','pes2/we6us/SLUS_206.23','PES2/WE6US/SLUS-20623_59D4DF34',['widescreen','camera']),
   ('PES2/WE6FE','pes2/feelf/SLPM_622.68','PES2/WE6FE/SLPM-62268_FF1313A7',['widescreen','camera'])]
for out,src,pn,parts in G:
    os.makedirs(D+'/'+out,exist_ok=True)
    name=os.path.basename(src); dst=D+'/'+out+'/'+name
    r=subprocess.run(['python3','-I',W+'/tools/elfpatch.py','--relocate',W+'/'+src,dst]+[D+'/%s_%s.pnach'%(pn,p) for p in parts],capture_output=True,text=True)
    if r.returncode: sys.exit(r.stdout+r.stderr)
    print('  '+[l for l in r.stdout.splitlines() if l.startswith('relocated')][0])
    o=os.path.getsize(W+'/'+src); n=os.path.getsize(dst)
    print('%-22s %-12s %s: %d -> %d bytes (%s)'%(out,name,'+'.join(parts),o,n,'fits in place' if (n+2047)//2048<=(o+2047)//2048 else 'LARGER: needs sectors'))
