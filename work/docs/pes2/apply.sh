# re-apply the PES2-family camera / 60 Hz templates from the pre-rewrite backups (run from anywhere)
REPO=$(cd "$(dirname "$0")/../../.." && pwd)  # the project folder
cd "$REPO/work" && (cd docs/pes2 && python3 mk.py >/dev/null)
B=bak_docs_20261204; R=tools/redoc.py
for x in PES2/PES2/SLES-51114_768D7B3C_camera:PES2_camera PES2/WE6/SLPM-62159_BE6878CC_camera:WE6_camera PES2/WE6US/SLUS-20623_59D4DF34_camera:WE6US_camera PES2/WE6FE/SLPM-62268_FF1313A7_camera:WE6FE_camera PES2/PES2/SLES-51114_768D7B3C_60Hz:PES2_60Hz; do
  f=${x%%:*}; g=${x##*:}; cp $B/$f.pnach ../$f.pnach; python3 $R apply $B/$f.pnach docs/pes2/$g.txt ../$f.pnach
done
