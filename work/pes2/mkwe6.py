# mkwe6.py: build PES2/WE6/SLPM-62159_BE6878CC_widescreen.pnach (WE6 port of the PES2 widescreen patch) and install it
import subprocess,shutil,os,re,sys
X=sys.argv[1:]   # extra gen2 args (test builds); with args, writes to sys.argv[-1]... see below
from pathlib import Path; REPO=str(Path(__file__).resolve().parents[2])  # the project folder
D=REPO
TEST=[a for a in X if not a.endswith('.pnach')]; OUT=[a for a in X if a.endswith('.pnach')]
g=subprocess.run(['python3','-I',D+'/work/tools/gen2.py','we6',*TEST],capture_output=True,text=True,check=True)
end=int(re.search(r'cave ends ([0-9A-F]{8})',g.stderr).group(1),16)
j=lambda t:'%08X'%((2<<26)|(t>>2)); jal=lambda t:'%08X'%((3<<26)|(t>>2))
head=f'''gametitle=World Soccer Winning Eleven 6 [SLPM-62159] (J) CRC BE6878CC
comment=16:9 widescreen: 3D hor+, 2D kept at 4:3 proportions, menu backgrounds and bars filling the 16:9 screen (port of the PES2 patch)

// =====================================================================================================================
// ABOUT THIS FILE
// =====================================================================================================================
// What it does: Port of the PES2 patch. The 3D fills the 16:9 screen; menus, boot screens and backgrounds reach the screen edges; the HUD, text and icons keep their 4:3 proportions; the scoreboard, clock and vertical-camera radar move toward the corners.
// Optional:     SLPM-62159_BE6878CC_camera.pnach (Broadcasting camera).
// Reading it:   Each change below has a numbered heading and the fields Why (the problem), Change (what you see) and How (technical details). Lines ending in //XXXXXXXX show the original value at that address; addresses 000C0000-000C001B and 000FDF00-000FFFFF are unused memory that holds the new code.
// Tags:         [3D] 3D rendering, [UI] menus and boot screens, [HUD] in-match overlay, [UI+HUD] code shared by both.
//
// CONTENTS

// =====================================================================================================================
// SECTION 1 - [3D] 3D RENDERING
// =====================================================================================================================

// ---- [3D] Hor+ widescreen projection ----
// Change: The 3D (match, replays, menus) fills the 16:9 screen with a wider view instead of a stretched 4:3 picture.
// How:    The view's x scale is multiplied by 0.75 before the projection is built (hook 0159D148, new code at 000C0000), as in the PES2 patch.
gsaspectratio=16:9
patch=1,EE,0159D148,word,08030000 //C6010068
patch=1,EE,000C0000,word,3C013F40 //00000000
patch=1,EE,000C0004,word,4481F000 //00000000
patch=1,EE,000C0008,word,C6010068 //00000000
patch=1,EE,000C000C,word,C602006C //00000000
patch=1,EE,000C0010,word,461E0843 //00000000
patch=1,EE,000C0014,word,E6010068 //00000000
patch=1,EE,000C0018,word,{j(0x0159D150)} //00000000

// =====================================================================================================================
// SECTION 2 - [UI/HUD] 2D RENDERING (menus, boot screens and the in-match HUD)
// =====================================================================================================================

// ---- [HUD] "1" player marker stays over the controlled player ----
// Why:    The marker is placed from the player's projected position (+664), which is already 16:9 (hor+ 3D); the 2D squeeze below would pull it toward the centre a second time.
// Change: The marker stays over the controlled player.
// How:    The marker code reads the projected x at 0163D190; the hook at 0163D198 (new code at 000FF140) unsqueezes it there, x = (x - 80) * 4/3, so the squeeze puts it back over the player.
patch=1,EE,000FF140,word,3C013FAA //00000000
patch=1,EE,000FF144,word,3421AAAB //00000000
patch=1,EE,000FF148,word,44811000 //00000000
patch=1,EE,000FF14C,word,46020842 //00000000
patch=1,EE,000FF150,word,3C0142D5 //00000000
patch=1,EE,000FF154,word,34215555 //00000000
patch=1,EE,000FF158,word,44811000 //00000000
patch=1,EE,000FF15C,word,46020841 //00000000
patch=1,EE,000FF160,word,03E00008 //00000000
patch=1,EE,000FF164,word,93A200A0 //00000000
patch=1,EE,0163D198,word,{jal(0xFF140)} //93A200A0
'''
out=OUT[0] if OUT else D+'/PES2/WE6/SLPM-62159_BE6878CC_widescreen.pnach'
import sys as _s; _s.path.insert(0,D+'/work/tools'); import docfmt
open(out,'w').write('\n'.join(docfmt.fmt((head+g.stdout).split('\n'))))
if OUT: sys.exit(print('test build',out))
shutil.copy(out,os.path.expanduser('~/Library/Application Support/ARMSX2/patches/'))
print(g.stderr.strip(),'->',out)
