# re-apply the PES6-family templates from the pre-rewrite backups
REPO=$(cd "$(dirname "$0")/../../.." && pwd)  # the project folder
cd "$REPO/work" && (cd docs/pes6 && python3 mk.py)
B=bak_docs_20261204; R=tools/redoc.py; F=PES6
for v in PES6 PES6DE PES6ES PES6FR PES6IT WE10 WEPES2007; do for k in widescreen camera LOD 60Hz; do
  f=$(ls $B/$F/$v/*_$k.pnach 2>/dev/null) || continue; cp $f ../${f#$B/}; done; done
python3 $R apply $B/$F/PES6/*_widescreen.pnach docs/pes6/widescreen.txt ../$F/*/*_widescreen.pnach
python3 $R apply $B/$F/PES6/*_camera.pnach docs/pes6/camera_A.txt ../$F/PES6{,DE,ES,FR}/*_camera.pnach
python3 $R apply $B/$F/PES6IT/*_camera.pnach docs/pes6/camera_B.txt ../$F/{PES6IT,WE10,WEPES2007}/*_camera.pnach
python3 $R apply $B/$F/PES6/*_LOD.pnach docs/pes6/LOD.txt ../$F/*/*_LOD.pnach
python3 $R apply $B/$F/PES6/*_60Hz.pnach docs/pes6/60Hz.txt ../$F/*/*_60Hz.pnach
