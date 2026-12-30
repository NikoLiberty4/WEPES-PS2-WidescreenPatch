# mk2.py out.pnach [gen2 args]: test pnach = 3D lines of the current PES2 pnach + original words for the old VU/template
# HUD patch (savestates hold the patched RAM) + gen2 cave
import sys,subprocess,re
from pathlib import Path; REPO=str(Path(__file__).resolve().parents[2])  # the project folder
src=open(REPO+'/work/pes2/bak_pre_next/SLES-51114_768D7B3C.pnach').read().split('\n')
out=[]; hud=False
for l in src:
    if l.startswith('// ---- HUD fix'): hud=True
    if not hud: out.append(l); continue
    m=re.match(r'patch=1,EE,([0-9A-F]{8}),word,([0-9A-F]{8}) //([0-9A-F]{8})',l)
    if m: out.append('patch=1,EE,%s,word,%s'%(m.group(1),m.group(3)))
g=subprocess.run(['python3','-I',REPO+'/work/tools/gen2.py']+sys.argv[2:],capture_output=True,text=True,check=True)
sys.stderr.write(g.stderr)
open(sys.argv[1],'w').write('\n'.join(out)+'\n'+g.stdout)
