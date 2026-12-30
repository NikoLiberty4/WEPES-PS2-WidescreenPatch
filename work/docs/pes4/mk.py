import sys; sys.path.insert(0,'..'); from common import *
def W(we8):
    # ordinal ranges (PES4/PES4IT/WE8I layout, or WE8/WE8LE layout where the edge-aware code comes first)
    if we8: conv=[P(3,4),P(273,293)];single=P(294,308);pconv=[P(5,6),P(309,330)];psingle=P(331,349);radx=P(350,364);hook=P(365,366);sc=P(367,390);ed=P(391,414);edge=P(7,272);help_=P(415,418);rad=P(419,421)
    else:   conv=[P(3,25)];single=P(26,40);pconv=[P(41,64)];psingle=P(65,83);radx=P(84,98);hook=P(99,100);sc=P(101,124);ed=P(125,148);edge=P(149,414);help_=P(415,417);rad=P(418,420)
    a=dict(ptr='00C05A90',sc='001D0F0C',b='001D4190',p='001D4230',tab='00BDFAA0',chk='00BC667C',val='FAA0',boot='by the boot-screen routine') if we8 else \
      dict(ptr='00BF50A0',sc='001D226C',b='001D5500',p='001D55A0',tab='00BCF080',chk='00BB5B9C',val='F080',boot='by 001D7270')
    return ['gametitle=X','comment=X','',
 *about('The 3D fills the 16:9 screen; menus and backgrounds reach the screen edges; the HUD, text and icons keep their 4:3 proportions; the scoreboard and set-piece icon move toward the corners.',
   'the long runs at 000FE000 and 000FF780-000FFB0F are new code placed in unused memory.',extra=['// Optional:     x'],tags=''),
 *banner('[3D] 3D RENDERING'),
 *change('[3D] Hor+ widescreen projection',change='Every 3D scene (match, replays, the 3D player models in menus) fills the 16:9 screen with a wider view instead of a stretched 4:3 picture. No 2D sprite is touched.',
   how='From the PCSX2 database patch by El_Patas (the horizontal axis and a render fix).'),
 'gsaspectratio=16:9',P(1,2),
 *banner('[UI/HUD] 2D RENDERING (menus, boot screens and the in-match HUD)'),
 *change('[UI+HUD] 2D squeeze in the sprite vertex converters',why='After the hor+ 3D the game still draws its 2D sprites for a 4:3 screen, so on a 16:9 screen they would look stretched.',
   change='Every 2D sprite (menu panels, text, icons, scoreboard, radar...) is squeezed to 3/4 width around the screen centre, so the 2D keeps its 4:3 proportions. The changes after this one make exceptions.',
   how='The squeeze is done in the game\'s sprite vertex converters (x\' = 0.75x + 0x2000 around the GS centre), one part each below.'),
 '// Part:   bilinear-mode 4-vertex converter',*conv,'','// Part:   bilinear-mode single-vertex converter',single,'','// Part:   point-sampled-mode 4-vertex converter',*pconv,'',
 '// Part:   point-sampled single-vertex converter (calls the loop above), with the player-marker helper of the next change',psingle,'',
 *change('[HUD] Player markers stay over the players',why='The markers above the players are 2D sprites placed at the players\' 3D screen positions, which are already hor+; squeezed, they would drift toward the centre.',
   change='The markers stay over the players.',how='In the helper above: if the sprite\'s layer is the marker layer (pointer at %s), pos.x is multiplied by 4/3 so the squeeze cancels out.'%a['ptr']),'',
 *change('[HUD] Radar dots and shot power bar are still squeezed',why='The marker helper also caught the radar (player dots 06500010/06500120, ball 06E00120) and the shot power bar (07A00010), which sit in the marker layer but at fixed screen positions; with the side radar of the vertical cameras the dots drifted out of the radar box.',
   change='The radar dots stay inside the radar box and the power bar stays in place.',how='Sprites with these texture origins (+0xD8) skip the 4/3 (new code at 000FFAA0).'),radx,'',
 '// Part:   hook in the sprite vertex recompute (jumps to the player-marker helper)',hook,'',
 *change('[UI] Clip boxes of list panels are squeezed too',why='List panels (team selection etc.) set a GS SCISSOR clip rectangle in unsqueezed pixels, so squeezed sprites near the panel\'s inner edge (e.g. position badges) were clipped away.',
   change='The clip rectangles are squeezed the same way, so badges are not cut off. Full-width clip rectangles (0..511) are left alone.',
   how='The clip-node emitter\'s "ld a2,0x30(s1)" at %s calls a routine at 000FF800 that loads the scissor and squeezes x0/x1 (x\' = 0.75x + 64 around pixel 256).'%a['sc']),sc,'',
 *change('[UI] Edit mode: the clip box around the 3D player model is squeezed',why='The edit screen clips the 3D player model to a 2D box that was left at its 4:3 position, cutting the model off.',
   change='The box is squeezed the same way as the rest of the 2D, so the model is not cut off.',how='Only the menu\'s 2D clip rectangle changes; the model itself is drawn by section 1.'),ed,'',
 *change('[UI+HUD] Edge-aware converters: menus fill 16:9, HUD moves to the corners',
   why='With everything squeezed, backgrounds and full-width bars stop at the 4:3 frame, and the scoreboard sits far from the corners of the 16:9 screen.',
   change=['One routine with several rules:',
     '[UI] quads whose first and last vertex reach both 4:3 edges (backgrounds, full-width bars) are drawn unsqueezed, so they fill the screen;',
     '[UI] a vertex at or just past a 4:3 edge (|x| 255..300 px, e.g. the ends of menu title bars; 255..262 px in the low menu layers such as the game mode names) is not squeezed either, except in quads narrower than 128 px (text glyphs, menu icons sliding past the edge) and in quads whose inner end is more than 115 px from the centre (e.g. the mode name on the right of the game mode carousel);',
     '[UI] in bilinear mode the squeezed x is rounded to a whole pixel, so menu bars made of several pieces (e.g. the bar behind the game mode name) have no light seams;',
     '[UI] quads narrower than 2 px (1 px border lines, e.g. the left edge of the memory card panel) keep their width and only their position is squeezed;',
     '[HUD] during a match the scoreboard (flags, score, half and clock at the top right) moves 52 px right and 10 px down, as in PES5;',
     '[HUD] the set-piece icon (free kick etc.) and the added-time board at the top left move 52 px left and 10 px down, mirroring the scoreboard;',
     '[HUD] the pre-match banner (team names, crests, competition), drawn at the same depth and height, stays as in the unpatched game; only the small scoreboard pieces, the set-piece icon and the highlights box ("Jugadas destacadas") move;',
     '[UI] quads entirely past a 4:3 edge (off screen in the unpatched game, e.g. the neighbouring panels in the team select screen) are moved out of the frame instead of being pulled into the side areas; help-bar text (y >= 150 px) is kept, so it still scrolls to the screen edges;',
     '[UI] the tilted background strips of the half-time menu are drawn unsqueezed, so that background fills the 16:9 screen; quads drawn unsqueezed are never hidden by the rule above;',
     '[UI] boot screens: the Konami logo strips and the two halves of the adidas notice (sprites drawn %s that are not full height) keep their 4:3 proportions; the full-screen white sprite behind them still fills the 16:9 screen (as in PES5).'%a['boot']],
   how='The two 4-vertex converters (bilinear at %s, point-sampled at %s) jump to edge-aware copies at 000FE000. Everything not covered by a rule keeps the 3/4 squeeze.'%(a['b'],a['p'])),edge,'',
 *change('[UI] Scrolling help text reaches the screen edges',change='The scrolling help text runs all the way to the 16:9 screen edges instead of stopping at the 4:3 frame.'),help_,'',
 *change('[HUD] Side radar of the vertical cameras moves out',why='The side radar sits at x 144 (right) or -239 (left), inside the scoreboard once the 2D is squeezed.',
   change='The radar moves 44 px outward (52 px like the scoreboard, less 8 px), so its outer edge lines up with the scoreboard crests.',
   how='The match code keeps a radar layout table at %s (x, y, width, height for the bottom, top, right and left radar); the side entries become x 202.67 / -297.67 (44 px / 0.75, because the 2D is squeezed afterwards). The box is built from the table when the radar is set up, and the dots every frame. The table is only in memory during a match, so the two writes only happen when the radar code is loaded (16-bit check: the instruction at %s reads %s).'%(a['tab'],a['chk'],a['val'])),rad,'']
open('widescreen.txt','w').write('\n'.join(W(False))); open('widescreen_WE8.txt','w').write('\n'.join(W(True)))
CAM=['gametitle=X','comment=X','',
 *about('The Broadcasting, Broadcasting 2 and Broadcasting 3 cameras zoom out 35% from a 25% higher camera; Close, Normal, Far and Wide zoom out 5%; stadium sections at the sides of the wider view stay visible, except the roof and the main stand behind the camera.',
   'the routines at 000FF100, 000FF140 and 000FF200 are new code placed in unused memory.',typ='[3D] camera and stadium visibility only; no effect on menus or the HUD.',use='the widescreen pnach.'),
 '[Broadcasting camera]','author=NikoLiberty4','description=X','',
 *change('[3D] Broadcasting zooms out 35%; Close, Normal, Far and Wide 5%',why='On the wider 16:9 screen the cameras still frame the play as tightly as on 4:3; zooming out shows more of the pitch around the ball.',
   change=['Wider views:','Broadcasting (camera type 5): 35% wider;','Close, Normal, Far and Wide (types 0-3): 5% wider.'],
   how='The camera code passes focal length 1430 to the projection setup. A routine at 000FF200 passes 1059.3 instead (1430 / 1.35) when the camera type at 005B1733 is 5, and 1361.9 (1430 / 1.05) for types 0-3, which go through the same code.'),P(1,17),'',
 *change('[3D] Broadcasting 2 and 3 zoom out 35%',change='Broadcasting 2 and 3 (camera types 6 and 7) are 35% wider.',how='They have their own camera code: focal length 1960 -> 1448 at every site.'),P(18,22),'',
 *change('[3D] Kick-off intro ends at the new zoom',why='The kick-off intro animates the zoom from 8800 down to a stored target (1960 for Broadcasting 2 and 3, 1430 for the others); with only live play patched, the view jumped when play started.',
   change='The intro ends at the patched zoom, so there is no jump at kick-off.',how='The target is set at 001F2098 to 001F20B0: Broadcasting 2 and 3 get 1448 (lui 44B5); the other types call the routine at 000FF200 and store its result (sw v0 instead of v1).'),P(23,26),'',
 *change('[3D] Broadcasting cameras 25% higher',why='A wider view from the same height looks flatter, so the camera is raised too.',change='Broadcasting, Broadcasting 2 and Broadcasting 3 are 25% higher.',
   how='Each camera type has an entry in the camera settings table; the Broadcasting entry (type 5) holds the camera height -3835, now -4794. Broadcasting 2 and 3 (types 6 and 7) have their own height, -3584 -> -4480.'),P(27,28),'',
 *change('[3D] Stadium sections stay visible in the wider view',why='During a match the camera code hides stadium sections that are outside its view, which left holes in the wider view (missing stands at the sides).',
   change='Every stadium section stays visible except the roof (object 11), which the gameplay cameras hide so it does not block the view, and the main stand behind the camera (objects 13 and 15-17), which would otherwise cover part of the screen (e.g. a dark block at the bottom, or its roof over the whole view).',
   how='Sections are hidden one at a time (setter at 00176000) and in ranges (loop at 00175FC0); both now go through new code at 000FF100 and 000FF140 that keeps the other sections visible.'),P(29,65),'']
open('camera.txt','w').write('\n'.join(CAM))
LOD=['gametitle=X','comment=X','',
 *about('Players always use their most detailed model, at any camera distance.','no new code is added.',typ='[3D] player model detail only; no effect on menus or the HUD.',use='the widescreen pnach (works without it too).'),
 '[Max level of detail]','author=NikoLiberty4','description=X','',
 *change('[3D] Players always use their most detailed model',why='The game switches players to simpler models as the camera moves away, using a table of distances.',
   change='Players keep their full-detail model at any camera distance.',how='Every distance in the table is set to 1000, and the game code that rewrites the table each frame is turned off.'),P(1,6),'']
open('LOD.txt','w').write('\n'.join(LOD))
HZ=['gametitle=X','comment=X','',
 *about('The game boots in NTSC (60 Hz) and the PAL/NTSC video-mode selector is skipped (never shown).','addresses 000FFC00-000FFC53 are unused memory that holds the new code.',
   typ='[Other] video mode; not a rendering fix.',use='any of the other pnaches, or on its own.'),
 '[Always 60 Hz (NTSC)]','author=NikoLiberty4','description=X','',
 *change('[Other] Boots in NTSC and skips the video-mode selector',why='The PAL version asks for PAL or NTSC at every boot.',change='The game boots in NTSC (60 Hz) and the selector is never shown; the screen stays black until the game starts.',
   how='Selector: the main loop\'s per-frame call at 001204D0 goes through a check at 000FFC00. While the selector overlay is loaded (recognised by two of its instructions), is starting up or waiting for input (its state below 3) and the setting is NTSC, it sets the selector\'s state to 14, which is what "Start game" does. Boot: the call at 0011FB44 goes through a stub at 000FFC4C that sets a0 = 0 (NTSC) before the original call.'),P(1,23),'',
 *change('[Other] The boot part is also written at load',why='The boot code runs before the per-frame patches are first applied.',change='None by itself; it makes sure the NTSC setting is in place from the very first frame.',how='The boot hook and its stub are repeated as patch=0 lines (written once, when the game loads).'),P(24,26),'']
open('60Hz.txt','w').write('\n'.join(HZ))
