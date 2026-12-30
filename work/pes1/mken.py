# mken.py: build the English PES1 (SLES-50412, CRC 7220EA06) pnaches by porting the PES1IT (SLES-50462) ones with
# tools/portx.py (config work/pes1en/cfg.json), then install them. Run after changing the PES1IT pnaches.
# Corrections after the port:
#  - lines that write an original game word back (the clean-up for old savestates) keep the source build's value; the
#    English word is taken instead (00F0E6F0: E561D5F0 stores the 2D view template at the English 0109D5F0);
#  - descriptions: file names, the screen height 0121E788 -> 01222608, the match view pointer 0121E7A8 -> 01222628,
#    the 3D code cave 01092B50 -> 01092DD0.
import subprocess,re,os,shutil,sys
from pathlib import Path; REPO=str(Path(__file__).resolve().parents[2])  # the project folder
D=REPO; W=D+'/work'
os.chdir(W)
r=subprocess.run(['python3','tools/portx.py','pes1en/cfg.json'],capture_output=True,text=True)
open('pes1en/log.txt','w').write(r.stdout+r.stderr)
if r.returncode: sys.exit('port failed: '+(r.stdout+r.stderr).strip().split('\n')[-1])
sys.path.insert(0,W+'/tools'); import docfmt
for k in ('widescreen','camera','60Hz'):
    f='pes1en/out/SLES-50412_7220EA06_%s.pnach'%k; t=open(f).read().split('\n'); out=[]
    for l in t:
        m=re.match(r'patch=1,EE,([0-9A-F]{8}),word,([0-9A-F]{8}) //([0-9A-F]{8})(.*)$',l)
        # restore-original lines: value equals the source original but differs from this build's original
        if m and m[1]=='00F0E6F0': l='patch=1,EE,%s,word,%s //%s%s'%(m[1],m[3],m[3],m[4])
        out.append(l)
    s='\n'.join(out)
    s=s.replace('SLES-50462_2685910B_','SLES-50412_7220EA06_').replace('0121E788','01222608').replace('0121E7A8','01222628').replace('01092B50','01092DD0')
    s=s.replace('From the PCSX2 database patch by Arapapa (SLES-50462_0C4D62D7; the same code at these addresses).','From the PCSX2 database patch by Arapapa for the Italian version (SLES-50462), ported to this version\'s addresses.')
    s='\n'.join(docfmt.fmt(s.split('\n')))
    for d in (D+'/PES1/PES1/',os.path.expanduser('~/Library/Application Support/ARMSX2/patches/')):
        open(d+os.path.basename(f),'w').write(s)
    print('built',os.path.basename(f))
