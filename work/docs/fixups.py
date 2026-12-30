# fixups.py: per-game details applied after the family templates (run after every apply; idempotent)
import glob,os,re,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tools')); import docfmt
from pathlib import Path; REPO=str(Path(__file__).resolve().parents[2])  # the project folder
ROOT=REPO
NAME={'60Hz':'always 60 Hz','camera':'Broadcasting camera','LOD':'max level of detail'}
SUB={  # file glob -> [(old, new)]
 'PES4/WE8LE/*_widescreen.pnach':[('(pointer at 00C05A90)','(pointer at 00C73000)')],
 'PES6/WE10/*_widescreen.pnach':[('How:    From the PCSX2 database patch by El_Patas.','How:    Adapted from the PES6 PCSX2 database patch by El_Patas.')],
}
def setline(L,label,text):
    i=next((i for i,l in enumerate(L) if l.startswith(label)),None)
    if i is None: return L
    j=i+1
    while j<len(L) and re.match(r'^//\s{14,}\S',L[j]): j+=1
    return L[:i]+[label+text]+L[j:]
for ws in sorted(glob.glob(ROOT+'/PES*/**/*_widescreen.pnach',recursive=True)):
    if '/Releases/' in ws: continue
    d=os.path.dirname(ws); b=os.path.basename(ws)[:-len('_widescreen.pnach')]
    L=open(ws).read().split('\n'); N=list(L)
    opts=[k for k in ('camera','LOD','60Hz') if os.path.exists(f'{d}/{b}_{k}.pnach')]
    nm=dict(NAME); nm['60Hz']='60 Hz' if b.startswith('SLES-51114') else NAME['60Hz']
    if opts and any(l.startswith('// Optional:') for l in N):
        t=', '.join('%s_%s.pnach (%s)'%(b,k,nm[k]) for k in opts)
        N=setline(N,'// Optional:     ',(t[::-1].replace(' ,',' dna ',1)[::-1] if len(opts)>1 else t)+'.')
    rel=os.path.relpath(ws,ROOT)
    for g,subs in SUB.items():
        if glob.fnmatch.fnmatch(rel,g):
            s='\n'.join(N)
            for a,c in subs:
                if a not in s and c not in s: print('!! fixup text not found in',rel,':',a)
                s=s.replace(a,c)
            N=s.split('\n')
    N=docfmt.fmt(N)
    if N!=L: open(ws,'w').write('\n'.join(N)); print('fixed',rel)
