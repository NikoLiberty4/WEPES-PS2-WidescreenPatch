# extract.sh: copy SYSTEM.CNF and the boot ELF of each game disc into hw/<family>_<game>/ (CHDs via a temporary ISO)
REPO=$(cd "$(dirname "$0")/../.." && pwd)  # the project folder
cd "$REPO"
S=$(mktemp -d)
H=work/hw
while IFS='|' read -r g disc; do
  [ -z "$g" ] && continue; o=$H/$g; [ -f $o/SYSTEM.CNF ] && { echo "have $g"; continue; }; mkdir -p $o
  iso="$disc"
  case "$disc" in *.chd) chdman extractdvd -i "$disc" -o $S/tmp.iso -f >/dev/null 2>&1 || chdman extractcd -i "$disc" -o $S/tmp.cue -ob $S/tmp.iso -f >/dev/null 2>&1; iso=$S/tmp.iso;; esac
  bsdtar -xf "$iso" -C $o SYSTEM.CNF 2>/dev/null
  elf=$(grep -a BOOT2 $o/SYSTEM.CNF | sed 's/.*cdrom0:\\\(.*\);1.*/\1/' | tr -d '\r ')
  bsdtar -xf "$iso" -C $o "$elf"
  echo "$g $elf $(python3 work/tools/elfcrc.py $o/$elf | head -1)"
  rm -f $S/tmp.iso $S/tmp.cue
done <<'L'
PES1_PES1|PES1/(2001-2) Pro Evolution Soccer 1 (En,Fr,De).chd
PES1_PES1IT|PES1/(2001-2) Pro Evolution Soccer 1.chd
PES1_WE5|PES1/(2001-1) Winning Eleven 5.chd
PES1_WE5FE|PES1/(2001-2) Winning Eleven 5 Final Evolution.chd
PES3_PES3|PES3/(2003-2) Pro Evolution Soccer 3.chd
PES3_PES3IT|PES3/Pro Evolution Soccer 3 (Italy).iso
PES3_WE7|PES3/(2003-1) Winning Eleven 7.chd
PES3_WE7LE|PES3/(2004-1) Winning Eleven 7 International J.chd
PES3_WE7US|PES3/World Soccer Winning Eleven 7 - International (USA) (En,Es).iso
PES4_PES4|PES4/(2004-2) Pro Evolution Soccer 4.chd
PES4_PES4IT|PES4/Pro Evolution Soccer 4 (Italy).iso
PES4_WE8|PES4/(2004-1) Winning Eleven 8.chd
PES4_WE8LE|PES4/(2005-1) Winning Eleven 8 Liveware Evolution.chd
PES4_WE8I|PES4/World Soccer Winning Eleven 8 - International (USA) (En,Es).iso
PES5_PES5|PES5/(2005-2) Pro Evolution Soccer 5.chd
PES5_PES5IT|PES5/Pro Evolution Soccer 5 (Italy).iso
PES5_WE9|PES5/(2005-1) Winning Eleven 9.chd
PES5_WE9LE|PES5/(2006-1) Winning Eleven 9 Liveware Evolution.chd
PES5_WE9US|PES5/World Soccer Winning Eleven 9 (USA) (En,Es).iso
PES6_PES6|PES6/Pro Evolution Soccer 6 (Europe).iso
PES6_PES6DE|PES6/PES 6 - Pro Evolution Soccer (Germany).iso
PES6_PES6ES|PES6/p2SLES_543.62.Pro Evolution Soccer 6.chd
PES6_PES6FR|PES6/PES 6 - Pro Evolution Soccer (France).iso
PES6_PES6IT|PES6/PES 6 - Pro Evolution Soccer (Europe) (It,Pl) (v2.00).iso
PES6_WE10|PES6/(2006-1) Winning Eleven v10.chd
PES6_WEPES2007|PES6/Winning Eleven - Pro Evolution Soccer 2007 (USA) (En,Fr,De,Es,It).iso
PES2008_PES2008EU|PES2008/Pro Evolution Soccer 2008 (Europe) (En,Es).iso
PES2008_PES2008US|PES2008/Pro Evolution Soccer 2008 (USA) [Licensed].chd
PES2008_WE2008|PES2008/World Soccer Winning Eleven 2008 (Japan) (En,Ja).iso
PES2_PES2|PES2/(2002-2) Pro Evolution Soccer 2.chd
PES2_WE6|PES2/(2002-1) Winning Eleven 6.chd
PES2_WE6US|PES2/World Soccer Winning Eleven 6 - International (USA).iso
PES2_WE6FE|PES2/(2003-1) Winning Eleven 6 Final Evolution.chd
L
