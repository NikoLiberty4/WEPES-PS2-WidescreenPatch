# mkws.py GAME [gen2 args] [out.pnach]: build the widescreen pnach of the PES1 family (PES1 engine; gen2.py does the 2D)
#   GAME = pes1 (SLES-50462), we5fe (SLPM-62113) or we5 (SLPM-62053). Without out.pnach it writes the game folder's file and installs it.
import sys,os,shutil,subprocess
from pathlib import Path; REPO=str(Path(__file__).resolve().parents[2])  # the project folder
D=REPO; W=D+'/work'
sys.path.insert(0,W+'/tools'); import mips2,docfmt
G=sys.argv[1]; X=sys.argv[2:]; OUT=[a for a in X if a.endswith('.pnach')]; ARGS=[a for a in X if not a.endswith('.pnach')]
P={'pes1':dict(title='Pro Evolution Soccer [SLES-50462] (E) CRC 2685910B',base='SLES-50462_2685910B',dir=D+'/PES1/PES1IT',
               hor=0x00EDE2C8,hcave=0x01092B50,hcave_note='01092B50 (zero bytes in the game\'s data)',db=' From the PCSX2 database patch by Arapapa (SLES-50462_0C4D62D7; the same code at these addresses).',
               mk=0x00F8F1DC,mkx=524,mky=528,opt='SLES-50462_2685910B_camera.pnach (Broadcasting camera) and SLES-50462_2685910B_60Hz.pnach (60 Hz)',
               ntsc_note=None,cleanup=True),
   'we5fe':dict(title='World Soccer Winning Eleven 5 Final Evolution [SLPM-62113] (J) CRC 8DADF10E',base='SLPM-62113_8DADF10E',dir=D+'/PES1/WE5FE',
               hor=0x00E9E1D8,hcave=0x000C0000,hcave_note='000C0000',db=' The same code as the PES1 patch (from the PCSX2 database patch by Arapapa).',
               mk=0x00F4EE7C,mkx=528,mky=532,opt='SLPM-62113_8DADF10E_camera.pnach (Broadcasting camera)',
               ntsc_note='WE5 Final Evolution is an NTSC game (640x448, 60 Hz); it runs the PES1 engine at other addresses.',cleanup=False),
   'we5':dict(title='World Soccer Winning Eleven 5 [SLPM-62053] (J) CRC 6C059F18',base='SLPM-62053_6C059F18',dir=D+'/PES1/WE5',
               hor=0x00144688,hcave=0x000C0000,hcave_note='000C0000',db=' The same code as the PES1 patch (from the PCSX2 database patch by Arapapa).',
               mk=0x0021F798,mkx=460,mky=464,opt='SLPM-62053_6C059F18_camera.pnach (Broadcasting camera)',
               ntsc_note='Winning Eleven 5 is an NTSC game (640x448, 60 Hz); it runs an earlier build of the PES1 engine.',cleanup=False)}[G]
j=lambda t,op=2:'%08X'%((op<<26)|(t>>2))
hc,_=mips2.assemble(P['hcave'],['lui at,0x3F40','mtc1 at,f30','lwc1 f1,104(s0)','lwc1 f2,108(s0)','.word 461E0843','swc1 f1,104(s0)','j 0x%X'%(P['hor']+8)])
if G=='we5':   # WE5 converts x through 001B6A78 (x loaded into f12 in the call's delay slot): the call goes to the new code
    mc,_=mips2.assemble(0xFF140,['lui at,0x3FAA','ori at,at,0xAAAB','mtc1 at,f13','.word 460D6302','lui at,0x42D5','ori at,at,0x5555','mtc1 at,f13','.word 460D6301','j 0x001B6A78','nop'])
else: mc,_=mips2.assemble(0xFF140,['lui at,0x3FAA','ori at,at,0xAAAB','mtc1 at,f2','.word 46020842','lui at,0x42D5','ori at,at,0x5555','mtc1 at,f2','.word 46020841','jr ra','.word %08X'%(0xC6200000|P['mky'])])
g=subprocess.run(['python3','-I',W+'/tools/gen2.py',G]+ARGS,capture_output=True,text=True,check=True)
L=['gametitle='+P['title'],
'comment=16:9 widescreen: 3D hor+, 2D kept at 4:3 proportions, menu backgrounds and bars filling the 16:9 screen','',
'// '+'='*117,'// ABOUT THIS FILE','// '+'='*117,
'// What it does: The 3D fills the 16:9 screen; menus and backgrounds reach the screen edges; the HUD, text and icons keep their 4:3 proportions; the scoreboard, clock and vertical-camera radar move toward the corners and the "1" marker stays over the player.',
*(['// Note:         '+P['ntsc_note']] if P['ntsc_note'] else []),
'// Optional:     '+P['opt']+'.',
'// Reading it:   Each change below has a numbered heading and the fields Why (the problem), Change (what you see) and How (technical details). Lines ending in //XXXXXXXX show the original value at that address; addresses 000FDF00-000FFFFF and %s are unused memory that holds the new code.'%P['hcave_note'],
'// Tags:         [3D] 3D rendering, [UI] menus, [HUD] in-match overlay, [UI+HUD] code shared by both, [Other] not a rendering change.',
'//','// CONTENTS','',
'// '+'='*117,'// SECTION 1 - [3D] 3D RENDERING','// '+'='*117,'',
'// ---- [3D] Hor+ widescreen projection ----',
'// Change: The 3D (match, replays, menus) fills the 16:9 screen with a wider view instead of a stretched 4:3 picture.',
'// How:    The view\'s x scale is multiplied by 0.75 before the projection is built (hook %08X, new code at %08X).%s'%(P['hor'],P['hcave'],P['db']),
'gsaspectratio=16:9','patch=1,EE,%08X,word,%s //C6010068'%(P['hor'],j(P['hcave'])),*['patch=1,EE,%08X,word,%08X //00000000'%(a,w) for a,w in hc],'',
'// '+'='*117,'// SECTION 2 - [UI/HUD] 2D RENDERING (menus and the in-match HUD)','// '+'='*117,'',
'// ---- [HUD] "1" player marker stays over the controlled player ----',
'// Why:    The marker is placed from the player\'s projected position, which is already 16:9 (hor+ 3D); the 2D squeeze below would pull it toward the centre a second time.',
'// Change: The marker stays over the controlled player.',
*(['// How:    The marker code converts the projected x (player +460, loaded into f12) to an integer through 001B6A78 (call at 0021F798); that call now goes to new code at 000FF140, which sets x = (x - 80) * 4/3 (so the squeeze puts it back over the player) and jumps to 001B6A78. The stored projection (also used by the game\'s off-screen tests) is untouched.',
   *['patch=1,EE,%08X,word,%08X //00000000'%(a,w) for a,w in mc],'patch=1,EE,0021F798,word,%s //0C06DA9E'%j(0xFF140,3),''] if G=='we5' else
  ['// How:    The marker code reads the projected x (player +%d) into f1 just before %08X; that load of y (player +%d) now calls new code at 000FF140, which sets x = (x - 80) * 4/3 (so the squeeze puts it back over the player) and loads y in its delay slot. The stored projection (also used by the game\'s off-screen tests) is untouched.'%(P['mkx'],P['mk'],P['mky']),
   *['patch=1,EE,%08X,word,%08X //00000000'%(a,w) for a,w in mc],'patch=1,EE,%08X,word,%s //%08X'%(P['mk'],j(0xFF140,3),0xC6200000|P['mky']),''])]
if P['cleanup']:
    old=[('01054498','019D03F9'),('010544C4','000002FF'),('010544CC','000002FF'),('010544F4','019D4228'),('010544FC','019D4A68'),('01054504','019D52A8'),
         ('00F0E6D0','44820800'),('00F0E6D4','00000000'),('00F0E6F0','E561D370'),('00F0E720','E4E10004'),('00F0E730','ACE00008')]+[('000FF8%02X'%(4*k),'00000000') for k in range(7)]
    L+=['// ---- [Other] Clean-up for savestates made with the previous version ----',
        '// Why:    Savestates keep the game\'s memory as it was when they were made, including the code of the previous version of this patch (a squeeze inside the VU1 2D microprogram and its template hook).',
        '// Change: Savestates made with the previous version show the 2D correctly too.',
        '// How:    The original words of the previous version\'s patch addresses are written back.',
        *['patch=1,EE,%s,word,%s'%(a,v) for a,v in old],'']
L+=g.stdout.split('\n')
out=OUT[0] if OUT else '%s/%s_widescreen.pnach'%(P['dir'],P['base'])
os.makedirs(os.path.dirname(out),exist_ok=True)
open(out,'w').write('\n'.join(docfmt.fmt(L)))
if not OUT: shutil.copy(out,os.path.expanduser('~/Library/Application Support/ARMSX2/patches/'))
print(g.stderr.strip(),'->',out)
