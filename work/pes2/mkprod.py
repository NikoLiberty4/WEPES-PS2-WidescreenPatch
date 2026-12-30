# mkprod.py: rebuild PES2/PES2/SLES-51114_768D7B3C_widescreen.pnach = prod_head.txt (header, 3D, original words, comments) + gen2 output,
# and install it in the ARMSX2 patches folder
import subprocess,re,shutil,os
from pathlib import Path; REPO=str(Path(__file__).resolve().parents[2])  # the project folder
D=REPO
g=subprocess.run(['python3','-I',D+'/work/tools/gen2.py'],capture_output=True,text=True,check=True)
head=open(D+'/work/pes2/prod_head.txt').read()
end=int(re.search(r'cave ends ([0-9A-F]{8})',g.stderr).group(1),16)
out=D+'/PES2/PES2/SLES-51114_768D7B3C_widescreen.pnach'
import sys; sys.path.insert(0,D+'/work/tools'); import docfmt
open(out,'w').write('\n'.join(docfmt.fmt((head+g.stdout).split('\n'))))
shutil.copy(out,os.path.expanduser('~/Library/Application Support/ARMSX2/patches/'))
print(g.stderr.strip(),'->',out)
