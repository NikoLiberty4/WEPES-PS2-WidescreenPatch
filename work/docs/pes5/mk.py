import sys; sys.path.insert(0,'..'); from common import *
CONV=lambda a,b,c,d,e:[
 *change('[UI+HUD] 2D squeeze in the vertex converters',
   why='After the hor+ 3D the game still draws its 2D sprites for a 4:3 screen, so on a 16:9 screen they would look stretched.',
   change='All 2D graphics are squeezed to 3/4 width around the screen centre, so they keep their 4:3 shape. The changes after this one make exceptions (backgrounds that fill 16:9, HUD elements that follow 3D positions or move to the corners, clip rectangles).',
   how='The squeeze is done in the game\'s four 2D vertex converters, one part each below.'),
 '// Part:   converter (normal mode)',P(a,b-1),'','// Part:   single-vertex converter (normal mode)',P(b,c-1),'',
 '// Part:   converter (point-sampled mode)',P(c,d-1),'','// Part:   single-vertex converter (point-sampled mode), with the player-marker helper used by the next change',P(d,e),'']
MARK=lambda a,b:[*change('[HUD] Player markers stay over the players',why='The markers (the cursor and the "1" above players) follow the 3D players, which are already placed for 16:9.',
   change='The markers are not squeezed, so they stay over the players.'),P(a,b),'']
CLIP=lambda a,b:[*change('[UI] Clip boxes of list panels are squeezed too',why='List panels (team selection etc.) clip their contents to a box; with the contents squeezed but not the box, badges near the panel edges were cut off.',
   change='The clip boxes are squeezed the same way, so badges are not cut off.'),P(a,b),'']
def HUD(a,b,px,logos,icons='the set-piece icon (free kick etc.)'):
    return [*change('[UI+HUD] Main HUD routine: corner moves and menu exceptions',
   change=['Besides squeezing, this routine:',
     '[HUD] moves the clock, score and flags %d px outward and 10 px down (only during a match);'%px,
     '[HUD] moves the added-time board and %s %d px left and 10 px down;'%(icons,px),
     '[UI] stretches backgrounds and full-width bars to the screen edges;',
     '[UI+HUD] hides graphics that were off-screen in 4:3, so the squeeze does not pull them into view;',
     '[UI] '+logos+';',
     '[HUD] keeps the shot power bar in place above the player name;',
     '[HUD] keeps the radar dots inside the radar box (side radar of the vertical cameras).'],
   how='New code at 000FF000 and 000FF860.'),P(a,b),'']
EDITCLIP=lambda a,b:[*change('[UI] Edit mode: the clip box around the 3D player model is squeezed',why='The edit screen clips the 3D player model to a 2D box that was left at its 4:3 position, cutting the model off.',
   change='The box is squeezed the same way as the rest of the 2D, so the model is not cut off.',
   how='Only the menu\'s 2D clip rectangle changes; the model itself is drawn by section 1.'),P(a,b),'']
def RADAR(a,b,px,tab,chk,val,xr,xl):
    return [*change('[HUD] Side radar of the vertical cameras moves out',why='The side radar sits at x 144 (right) or -239 (left), inside the scoreboard once the 2D is squeezed.',
   change='The radar moves %d px outward (%d px like the scoreboard, less 8 px), so its outer edge lines up with the scoreboard crests.'%(px-8,px),
   how='The match code keeps a radar layout table at %s (x, y, width, height for the bottom, top, right and left radar); the side entries become x %s / %s (%d px / 0.75, because the 2D is squeezed afterwards). The box is built from the table when the radar is set up, and the dots every frame. The table is only in memory during a match, so the two writes only happen when the radar code is loaded (16-bit check: the instruction at %s reads %s).'%(tab,xr,xl,px-8,chk,val)),P(a,b),'']
W=['gametitle=X','comment=X','',
 *about('The 3D fills the 16:9 screen; menus and backgrounds reach the screen edges; the HUD, text and icons keep their 4:3 proportions; the scoreboard and clock move toward the corners; stadium parts at the sides of the wider view stay visible.',
   'the long runs at 000FF000-000FF06F, 000FF100-000FF143 and 000FF780-000FFB93 are new code placed in unused memory.',
   extra=['// Optional:     x'],tags=''),
 *banner('[3D] 3D RENDERING'),
 *change('[3D] Hor+ widescreen projection',change='Every 3D scene (match, replays, the 3D player models in menus) fills the 16:9 screen with a wider view instead of a stretched 4:3 picture. No 2D sprite is touched.',
   how='From the PCSX2 database patch by El_Patas.'),
 'gsaspectratio=16:9',P(1,2),
 *banner('[UI/HUD] 2D RENDERING (menus, boot screens and the in-match HUD)'),
 *CONV(3,26,41,67,85),*MARK(86,87),*CLIP(88,110),*HUD(111,347,52,'keeps the logos on the boot and loading screens at 4:3 proportions'),*EDITCLIP(348,374),
 *RADAR(375,377,52,'00C8A340','00C71714','A340','202.67','-297.67'),
 *banner('[3D] STADIUM VISIBILITY IN THE WIDER VIEW'),
 *change('[3D] Stadium sections and ad boards stay visible at the sides',why='During a match the game hides stadium sections and the ad boards that are outside its 4:3 view (depending on the camera and where it looks). On the wider 16:9 screen this left holes at the sides (missing stand corners, vanishing ad boards).',
   change='Stadium sections are never hidden by the camera code, except the roof (object 11), which the gameplay cameras hide so it does not block the view; the ad board parts (objects 1, 7 and 21) always stay visible. The main stand behind the camera is still hidden (a different routine switches it off).',
   how='New code at 000FF100.'),P(378,398),'']
open('widescreen.txt','w').write('\n'.join(W))
def camera(ty,k=(18,22),p=(23,26),h=(27,28),wide=29,kick='',tv23h='-3584 -> -4480 (a 16-bit value)'):
    L=['gametitle=X','comment=X','',
     *about('The Broadcasting, Broadcasting 2 and Broadcasting 3 cameras zoom out 35% from a 25% higher camera; Close, Normal, Far and Wide zoom out 5%'+(', and the Wide camera follows play up to the far touchline like PES6.' if wide else '.'),
       'the routine at 000FF200 is new code placed in unused memory.',typ='[3D] camera only; no effect on menus or the HUD.',use='the widescreen pnach.'),
     '[Broadcasting camera]','author=NikoLiberty4','description=X','',
     *change('[3D] Broadcasting zooms out 35%; Close, Normal, Far and Wide 5%',why='On the wider 16:9 screen the cameras still frame the play as tightly as on 4:3; zooming out shows more of the pitch around the ball.',
       change=['Wider views:','Broadcasting (camera type 5): 35% wider;','Close, Normal, Far and Wide (types 0-3): 5% wider.'],
       how='The camera code passes focal length 1430 to the projection setup. A routine at 000FF200 passes 1059.3 instead (1430 / 1.35) when the camera type at %s is 5, and 1361.9 (1430 / 1.05) for types 0-3, which go through the same code.'%ty),P(1,17),'',
     *change('[3D] Broadcasting 2 and 3 zoom out 35%',change='Broadcasting 2 and 3 (camera types 6 and 7) are 35% wider.',how='They have their own camera code: focal length 1960 -> 1448 at every site.'),P(*k),'',
     *change('[3D] Kick-off intro ends at the new zoom',why='The kick-off intro animates the zoom from 8800 down to a stored target (1960 for Broadcasting 2 and 3, 1430 for the others); with only live play patched, the view jumped when play started.',
       change='The intro ends at the patched zoom, so there is no jump at kick-off.',how=kick),P(*p),'',
     *change('[3D] Broadcasting cameras 25% higher',why='A wider view from the same height looks flatter, so the camera is raised too.',change='Broadcasting, Broadcasting 2 and Broadcasting 3 are 25% higher.',
       how='Each camera type has an entry in the camera settings table; the Broadcasting entry (type 5) holds the camera height -3835, now -4794. Broadcasting 2 and 3 (types 6 and 7) have their own height, %s.'%tv23h),P(*h),'']
    if wide: L+=[*change('[3D] Wide camera follows play to the far touchline, like PES6',why='The Wide camera stops short of the far side of the pitch.',
       change='The Wide camera shows the far stand and crowd instead of stopping short of it.',
       how='Its entry in the camera settings table (18 bytes per camera type) is the same as in PES6 except for one value that limits how far the camera follows play toward the far side: PES5 has -2560, PES6 -5888. It now has the PES6 value.'),P(wide,wide),'']
    return L
open('camera.txt','w').write('\n'.join(camera('0055DB63',kick='The target is set at 00203B3C-00203B50: Broadcasting 2 and 3 get 1448 (lui 44B5); the other types call the routine at 000FF200 and store its result (sw v0 instead of v1).')))
LOD=['gametitle=X','comment=X','',
 *about('Players always use their most detailed model; the Normal and Wide cameras show the crowd instead of empty seats; the pitch always uses its full-size grass texture.',
   'the routine at 000FF300 is new code placed in unused memory.',typ='[3D] player model, crowd and pitch detail only; no effect on menus or the HUD.',use='the widescreen pnach (works without it too).'),
 '[Max level of detail]','author=NikoLiberty4','description=X','',
 *change('[3D] Players always use their most detailed model',why='The game switches players to simpler models as the camera moves away, using a table of distances.',
   change='Players keep their full-detail model at any camera distance.',how='Every distance in the table is set to 1000, and the game code that rewrites the table each frame is turned off.'),P(1,10),'',
 *change('[3D] Normal and Wide cameras show the crowd',why='The Normal camera with Medium or Long zoom ("Intermedia"/"Larga" in Spanish) and the Wide camera ("Amplia") hide the crowd on the four stands, so the seats look empty during play; Broadcasting, Normal with Close zoom and the replays keep the crowd.',
   change='These cameras keep the crowd visible, so the stands look the same as with Broadcasting.',how='Stand model part 2 is set visible instead of hidden.'),
 '// Part:   Normal camera, Medium and Long zoom',P(11,11),'// Part:   Wide camera',P(12,12),'',
 *change('[3D] Pitch always uses the full-size grass texture',why='The pitch is drawn in patches, and the game can give farther patches a fixed smaller version of the grass texture (mip level 1 or 2, TEX1 LCM = 1, K = 1.0 or 2.0) even when the camera shows them large, so the grass looks blurred (turning mipmapping off in the emulator hides this).',
   change='Every pitch patch uses the full-size grass texture.',
   how='The material setup at 001439D8 ORs these bits into TEX1; a routine at 000FF300 now turns any fixed level into level 0. Patches that use the GS\'s own distance-based level are left as they are. (Same code as PES6; in the tested PES5-family matches every patch already used the distance-based level.)'),P(13,21),'']
open('LOD.txt','w').write('\n'.join(LOD))
def hz(sel,boot,n,stub,cave):
    return ['gametitle=X','comment=X','',
 *about('The game boots in NTSC (60 Hz) and the PAL/NTSC video-mode selector is skipped (never shown).','the routine at 000FFC00 and the stub at %s are new code placed in unused memory.'%stub,
   typ='[Other] video mode; not a rendering fix.',use='any of the other pnaches, or on its own.'),
 '[Always 60 Hz (NTSC)]','author=NikoLiberty4','description=X','',
 *change('[Other] The video-mode selector is skipped',why='The PAL versions ask for PAL or NTSC at every boot.',change='The selector is never shown; the screen stays black until the game starts.',
   how='The main loop\'s per-frame call at %s now goes through a check at 000FFC00. While the selector overlay is loaded (recognised by two of its instructions) and is starting up or waiting for input (its state below 3), the check moves the selector straight on as if a choice had been made.'%sel),P(1,n),'',
 *change('[Other] The game boots in NTSC',change='The video setting is NTSC (60 Hz) from boot.',how='The boot call at %s goes through a stub at %s that sets a0 = 0 (NTSC) before the original call.'%(boot,stub)),P(n+1,n+3),'']
open('60Hz.txt','w').write('\n'.join(hz('00120A88','0011FD68',35,'000FFC88',None)))
