# applyall.sh: rebuild the documentation of every pnach from the templates (patch lines are never changed).
# Order: PES2-family generators, PES2-family camera/60 Hz templates, PES1, the other families, fixups, Android files.
set -e
REPO=$(cd "$(dirname "$0")/../.." && pwd)  # the project folder
cd "$REPO/work"
for m in mkprod mkwe6 mkus mkfe; do python3 -I $PWD/pes2/$m.py >/dev/null; done
bash docs/pes2/apply.sh
cp bak_docs_20261204/PES1/SLES-50462_2685910B.pnach ../PES1/ && python3 tools/redoc.py apply bak_docs_20261204/PES1/SLES-50462_2685910B.pnach docs/pes1/PES1.txt ../PES1/SLES-50462_2685910B.pnach
bash docs/applyfam.sh PES3 PES3 widescreen:widescreen:PES3:PES3,PES3IT widescreen:widescreen_WE7:WE7:WE7,WE7LE,WE7US camera:camera LOD:LOD 60Hz:60Hz
bash docs/applyfam.sh PES4 PES4 widescreen:widescreen:PES4:PES4,PES4IT,WE8I widescreen:widescreen_WE8:WE8:WE8,WE8LE camera:camera LOD:LOD 60Hz:60Hz
bash docs/applyfam.sh PES5 PES5 widescreen:widescreen camera:camera LOD:LOD 60Hz:60Hz
bash docs/pes6/apply.sh
bash docs/applyfam.sh PES2008 PES2008EU widescreen:widescreen camera:camera LOD:LOD
python3 docs/fixups.py
python3 pes2/mkandroid2.py >/dev/null
python3 tools/mkandroid.py >/dev/null
