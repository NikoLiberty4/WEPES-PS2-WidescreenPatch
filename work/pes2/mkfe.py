# mkfe.py [genfe args] [out.pnach]: build PES2/WE6FE/SLPM-62268_FF1313A7_widescreen.pnach (header + 3D + genfe.py 2D) and install it
import subprocess,re,shutil,os,sys
from pathlib import Path; REPO=str(Path(__file__).resolve().parents[2])  # the project folder
D=REPO
X=sys.argv[1:]; OUT=[a for a in X if a.endswith('.pnach')]; ARGS=[a for a in X if not a.endswith('.pnach')]
g=subprocess.run(['python3','-I',D+'/work/tools/genfe.py',*ARGS],capture_output=True,text=True,check=True)
end=int(re.search(r'cave ends ([0-9A-F]{8})',g.stderr).group(1),16)
head=f'''gametitle=World Soccer Winning Eleven 6 Final Evolution [SLPM-62268] (J) CRC FF1313A7
comment=16:9 widescreen (work in progress): 3D hor+, 2D kept at 4:3 proportions, menu backgrounds filling the 16:9 screen

// =====================================================================================================================
// ABOUT THIS FILE
// =====================================================================================================================
// What it does: The 3D fills the 16:9 screen; menus and backgrounds reach the screen edges; the HUD, text and icons keep their 4:3 proportions; the scoreboard, clock and vertical-camera radar move toward the corners.
// Engine:       WE6 Final Evolution runs an early version of the PES3/WE7 engine, not the PES2/WE6 one, so its 3D fix is the same as PES3's and its 2D squeeze works differently from the other games in this folder.
// Optional:     SLPM-62268_FF1313A7_camera.pnach (Broadcasting camera).
// Reading it:   Each change below has a numbered heading and the fields Why (the problem), Change (what you see) and How (technical details). Lines ending in //XXXXXXXX show the original value at that address; addresses 000FDF00-000FFFFF are unused memory that holds the new code.
// Tags:         [3D] 3D rendering, [UI] menus and boot screens, [HUD] in-match overlay, [UI+HUD] code shared by both.
//
// CONTENTS

// =====================================================================================================================
// SECTION 1 - [3D] 3D RENDERING
// =====================================================================================================================

// ---- [3D] Hor+ widescreen projection ----
// Change: The 3D (match, replays, menus) fills the 16:9 screen with a wider view instead of a stretched 4:3 picture.
// How:    The horizontal projection axis is scaled by 0.75 (011C5C6C-011C5C78), from the PCSX2 database patch by Arapapa.
gsaspectratio=16:9
patch=1,EE,011C5C6C,word,3C013F40 //00000000 (increases hor. axis)
patch=1,EE,011C5C70,word,44810000 //00000000
patch=1,EE,011C5C78,word,4600C602 //00000000

// ---- [3D] Render fix (part of the same database patch) ----
// Change: Completes the hor+ view; it comes with the database patch, which calls it "render fix".
// How:    A 3D scale constant at 01311028 changes from 1.0 to 1.336 (lui 3F80 -> 3FAB, about 4/3), the same site as PES3 010D1F18 and WE7 01159D58.
patch=1,EE,01311028,word,3C023FAB //3C023F80

// =====================================================================================================================
// SECTION 2 - [UI/HUD] 2D RENDERING (menus and the in-match HUD)
// =====================================================================================================================

'''
out=OUT[0] if OUT else D+'/PES2/WE6FE/SLPM-62268_FF1313A7_widescreen.pnach'
import sys as _s; _s.path.insert(0,D+'/work/tools'); import docfmt
open(out,'w').write('\n'.join(docfmt.fmt((head+g.stdout).split('\n'))))
if not OUT: shutil.copy(out,os.path.expanduser('~/Library/Application Support/ARMSX2/patches/'))
print(g.stderr.strip(),'->',out)
