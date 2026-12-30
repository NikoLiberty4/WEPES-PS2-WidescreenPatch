# sbs.py refmem tgtmem refaddr tgtaddr nwords_before nwords_after : side-by-side disassembly
import sys,subprocess
r,t=int(sys.argv[3],16),int(sys.argv[4],16); b,a=int(sys.argv[5]),int(sys.argv[6])
from pathlib import Path; REPO=str(Path(__file__).resolve().parents[3])  # the project folder
D=lambda m,x: subprocess.run(['python3',REPO+'/work/tools/mdis.py',m,'%08X'%(x-4*b),'%08X'%(x+4*a)],capture_output=True,text=True).stdout.splitlines()
for x,y in zip(D(sys.argv[1],r),D(sys.argv[2],t)):
    print('%-48s %s %s'%(x,'|' if x[18:]==y[18:] else '*',y))
