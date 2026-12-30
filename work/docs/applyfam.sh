# applyfam.sh FAMILY REFGAME KIND:TEMPLATE[:REF2:GAMES...] ... : restore the family's pnaches from the pre-rewrite backup and
# apply its templates (docs/<fam>/<template>.txt, written by docs/<fam>/mk.py). KIND = widescreen/camera/LOD/60Hz.
# Without REF2/GAMES a template is applied to every game of the family that has that kind of file.
REPO=$(cd "$(dirname "$0")/../.." && pwd)  # the project folder
cd "$REPO/work"
F=$1; REF=$2; shift 2; f=$(echo $F | tr A-Z a-z); (cd docs/$f && python3 mk.py)
B=bak_docs_20261204; R=tools/redoc.py
for x in $B/$F/*/*.pnach; do case $x in */android/*) continue;; esac; cp $x ../${x#$B/}; done
for spec in "$@"; do
  IFS=: read -r k t ref2 games <<< "$spec"; r=${ref2:-$REF}
  if [ -n "$games" ]; then T=$(for g in ${games//,/ }; do ls ../$F/$g/*_$k.pnach; done); else T=$(ls ../$F/*/*_$k.pnach); fi
  python3 $R apply $B/$F/$r/*_$k.pnach docs/$f/$t.txt $T
done
python3 docs/fixups.py >/dev/null
