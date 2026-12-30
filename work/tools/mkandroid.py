# mkandroid.py [outdir]: (re)build every game's android/<base>.pnach all-in-one file from the desktop pnaches
# (tools/allinone.py: the widescreen file whole, then one section per optional patch, numbered and with CONTENTS).
# The PES2 family (PES2, WE6, WE6FE, WE6US) is built by work/pes2/mkrelease2.py instead and skipped here.
# Each existing android file keeps its comment= line. Optional sections: 60 Hz, max level of detail, Broadcasting camera
# and skip intro (in that order), when the game has that desktop file (WE9US: no 60 Hz section; skip intro: PES6 and
# PES2008 families, added 2026-12-22).
import os,glob,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import allinone
from pathlib import Path; REPO=str(Path(__file__).resolve().parents[2])  # the project folder
ROOT=REPO
OUT=sys.argv[1] if len(sys.argv)>1 else None
OPT=[('60Hz','[Other] ALWAYS 60 Hz (OPTIONAL; video mode, not a rendering fix)'),('LOD','[3D] MAX LEVEL OF DETAIL (OPTIONAL)'),('camera','[3D] BROADCASTING CAMERA (OPTIONAL)'),('skipintro','[Other] SKIP INTRO (OPTIONAL; no logos, intro movie or demo match)')]
for ws in sorted(glob.glob(ROOT+'/PES*/*/*_widescreen.pnach')):
    if '/PES2/' in ws: continue
    d=os.path.dirname(ws); b=os.path.basename(ws)[:-len('_widescreen.pnach')]; af=f'{d}/android/{b}.pnach'
    if not os.path.exists(af): print('  skip',b,'(no android file)'); continue
    comment=next(l for l in open(af).read().split('\n') if l.startswith('comment='))
    opts=[(f'{d}/{b}_{k}.pnach',t) for k,t in OPT if os.path.exists(f'{d}/{b}_{k}.pnach') and not (k=='60Hz' and b.startswith('SLUS-21220'))]
    if any(k.endswith('_skipintro.pnach') for k,t in opts) and 'skip intro' not in comment:
        comment=comment.replace(' (all-in-one',' and skip intro (all-in-one',1).replace(' and Broadcasting camera and skip intro',', Broadcasting camera and skip intro',1)
    out=allinone.build(ws,opts,comment)
    dst=os.path.join(OUT,b+'.pnach') if OUT else af
    os.makedirs(os.path.dirname(dst),exist_ok=True); open(dst,'w').write('\n'.join(out)+'\n'); print(dst)
