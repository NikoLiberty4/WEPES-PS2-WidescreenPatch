import sys; sys.path.insert(0,'..'); from common import *
def W(we7):
    o=36 if we7 else 0   # WE7 builds have 36 more lines in the main routine (the 16-bit mask)
    a=dict(gp='gp-0x6B60',b='01176990',p='011769D0',sc='0116F3CC',ed='01264F68',lay='01963060',tex='008E7C00',hi='01960000',tab='01952F40',chk='017412FC',val='2F40') if we7 else \
      dict(gp='gp-0x6B50',b='010EBBC0',p='010EBC00',sc='010E44FC',ed='011F4E38',lay='018EE7E0',tex='00873580',hi='018F0000',tab='018DE550',chk='016CC368',val='E550')
    mask=['[UI] this game\'s main menu passes some x (and y) values with bit 16 set; the GS only uses the low 16 bits, so every x/y read is masked to 16 bits (without it the squeeze and the off-frame rule threw the menu off screen).'] if we7 else []
    return ['gametitle=X','comment=X','',
 *about('The 3D fills the 16:9 screen; menus and backgrounds reach the screen edges; the HUD, text and icons keep their 4:3 proportions; the scoreboard and some HUD icons move toward the corners.',
   'the runs at 000FE000, 000FF780 and 000FF800-000FF8FF are new code placed in unused memory.',extra=['// Optional:     x'],tags=''),
 *banner('[3D] 3D RENDERING'),
 *change('[3D] Hor+ widescreen projection',change='Every 3D scene (match, replays, the 3D player models in menus) fills the 16:9 screen with a wider view instead of a stretched 4:3 picture. No 2D sprite is touched.',
   how='From the PCSX2 database patch by El_Patas (the horizontal axis and a render fix).'),
 'gsaspectratio=16:9',P(1,4),
 *banner('[UI/HUD] 2D RENDERING (menus, boot screens and the in-match HUD)'),
 *change('[UI+HUD] 2D squeeze and per-sprite rules in the vertex converters',why='After the hor+ 3D the game still draws its 2D for a 4:3 screen, so on a 16:9 screen it would look stretched, and backgrounds would stop at the 4:3 frame.',
   change=['Every 2D sprite is squeezed to 3/4 width around the screen centre, so the 2D keeps its 4:3 proportions. Rules on top of the squeeze:',
     '[UI] full-width bottom bars (e.g. the button-prompt bar of the half-time menu) and full-screen quads (the white background of the boot logo screens, full-screen fades) keep their full width, so they fill the 16:9 screen; the logo pictures stay at 4:3;',
     '[UI] a menu quad at least 128 px wide that reaches the 4:3 edge keeps its edge corners unsqueezed, so backgrounds, bars and panels reach the 16:9 edges while everything inside stays at 4:3 proportions (not for side panels narrower than 384 px whose inner end is more than 115 px from the centre, and not for the match HUD boxes and banners);',
     '[UI] a menu quad lying entirely beyond the 4:3 picture (e.g. a repeated copy of the "P T" label in Negociaciones) is moved off screen, so the wider picture does not show it;',
     '[HUD] during a match the scoreboard (flags, score, half and clock at the top right) moves 52 px right and 10 px down, as in PES4; the pre-match line-up banner in that corner stays in place;',
     '[HUD] the advantage icon (top left while the referee plays on) moves 52 px left and 10 px down, mirroring the scoreboard;',
     '[HUD] the "Entrada"/"Salida" arrows and labels of the substitution panel move into the panel\'s dark box, next to the player numbers.',*mask],
   how='The game converts one vertex per call through a function pointer (%s) to one of two converters (bilinear at %s, point-sampled at %s). Both jump to new code at 000FE000 that squeezes x (x\' = 0.75x around the GS centre) and applies the rules. The calls come 4 in a row from one sprite\'s vertex array, so the rules are decided at a sprite\'s first vertex from all 4 corners and kept for the other 3 (state block at 000FDF00).'%(a['gp'],a['b'],a['p'])),P(5,303+o),'',
 *change('[UI] Clip boxes of list panels are squeezed too',why='List panels (team selection etc.) set a GS SCISSOR clip rectangle in unsqueezed pixels, so squeezed sprites near the panel\'s inner edge (e.g. position badges) were clipped away.',
   change='The clip rectangles are squeezed the same way, so badges are not cut off. Full-width clip rectangles (0..511) are left alone.',
   how='The clip-node emitter\'s "ld a2,0x30(s1)" at %s calls a routine at 000FF800 that loads the scissor and squeezes x0/x1 (x\' = 0.75x + 64 around pixel 256).'%a['sc']),P(304+o,327+o),'',
 *change('[UI] Edit mode: the clip box around the 3D player close-up is squeezed',why='The 3D model is drawn inside a clip box (GS SCISSOR) set in unsqueezed pixels, so the right side of the squeezed player was cut off.',
   change='The model is not cut off.',how='The scissor emit loads the box with "ld a2,0x108(s0)" at %s; that now calls a copy of the scissor routine at 000FF780 (the same squeeze as the menu panels above, as in PES4).'%a['ed']),P(328+o,351+o),'',
 *change('[HUD] Player marker stays over the player; nameplates keep their place',
   why='The match HUD layer (%s) holds both the 3D-anchored player marker and the bottom nameplates and radar. Applying pos.x *= 4/3 (which cancels the squeeze for 3D-anchored sprites) to every sprite in it kept the nameplate panels and position labels at their 4:3 positions while the player names (another layer) were squeezed, so they came apart.'%a['lay'],
   change='The marker stays over the player and the nameplates stay together.',
   how='The vertex recompute hook jumps to 000FF880, which applies the 4/3 only to HUD-layer sprites drawn with the marker arrow\'s texture (%s, in the static HUD texture area). An earlier version took every sprite whose texture differed from the layer\'s first sprite, but that also widened the goal score banner and scattered its pieces.'%a['tex']),P(352+o,367+o),
 '// Part:   the recompute hook (its delay slot loads the HUD layer pointer\'s high half, %s)'%a['hi'],P(368+o,369+o),'',
 *change('[HUD] Side radar of the vertical cameras moves out',why='The side radar sits at x 144 (right) or -239 (left), inside the scoreboard once the 2D is squeezed.',
   change='The radar moves 44 px outward (52 px like the scoreboard, less 8 px), so its outer edge lines up with the scoreboard crests.',
   how='The match code keeps a radar layout table at %s (x, y, width, height for the bottom, top, right and left radar); the side entries become x 202.67 / -297.67 (44 px / 0.75, because the 2D is squeezed afterwards). The box is built from the table when the radar is set up, and the dots every frame. The table is only in memory during a match, so the two writes only happen when the radar code is loaded (16-bit check: the instruction at %s reads %s).'%(a['tab'],a['chk'],a['val'])),P(370+o,372+o),'']
open('widescreen.txt','w').write('\n'.join(W(False))); open('widescreen_WE7.txt','w').write('\n'.join(W(True)))
CAM=['gametitle=X','comment=X','',
 *about('The TV1, TV2 and TV3 cameras zoom out 35% from a 15% higher camera; Close, Normal, Far and Wide keep their original zoom.',
   'the routine at 000FF200 is new code placed in unused memory.',typ='[3D] camera only; no effect on menus or the HUD.',use='the widescreen pnach.'),
 '[Broadcasting camera]','author=NikoLiberty4','description=X','',
 *change('[3D] TV1 zooms out 35%',why='On the wider 16:9 screen the cameras still frame the play as tightly as on 4:3; zooming out shows more of the pitch around the ball.',
   change='TV1 (camera type 4) is 35% wider. Close, Normal, Far, Wide and Zoom keep their view: the PES3 cameras are already slightly wider than in PES4 and later.',
   how='Camera types (byte at 01306D5A): 0-2 Close, Normal and Far, 3 Wide, 4 TV1, 5 TV2, 6 TV3, 7 Zoom, 8-10 Vertical. Types 0-4 and 7 share one case of the camera code, which passes focal length 1800 to the projection setup; a routine at 000FF200 passes 1333.3 instead (1800 / 1.35) for TV1.'),P(1,12),'',
 *change('[3D] TV2 and TV3 zoom out 35%',change='TV2 and TV3 (camera types 5 and 6) are 35% wider.',how='They have their own camera code: focal length 1760 -> 1304 at every site.'),P(13,17),'',
 *change('[3D] Kick-off intro ends at the new zoom',why='The kick-off intro animates the zoom down to a stored target (1760 for TV2 and TV3, 1800 for the others); with only live play patched, the view jumped when play started.',
   change='The intro ends at the patched zoom, so there is no jump at kick-off.',how='The target is set at 011085E8 to 01108604: TV2 and TV3 get 1304; the other types call the routine at 000FF200 and store its result.'),P(18,24),'',
 *change('[3D] TV cameras 15% higher',why='A wider view from the same height looks flatter, so the camera is raised too.',change='TV1, TV2 and TV3 are 15% higher.',
   how='Each camera type has an entry in the camera settings table (18 bytes per type, at 01268D20); the TV1 entry (type 4) holds the camera height -5248, now -6035. TV2 and TV3 have their own height, -3584 -> -4122.'),P(25,26),'']
open('camera.txt','w').write('\n'.join(CAM))
LOD=['gametitle=X','comment=X','',
 *about('Players always use their most detailed model, at any camera distance.','no new code is added.',typ='[3D] player model detail only; no effect on menus or the HUD.',use='the widescreen pnach (works without it too).'),
 '[Max level of detail]','author=NikoLiberty4','description=X','',
 *change('[3D] Players always use their most detailed model',why='The game switches players to simpler models as the camera moves away, using a table of distances (0.056, 0.667, 1.0, 1.333, 1.98).',
   change='Players keep their full-detail model at any camera distance.',how='Every distance after the first is set to 1000.'),P(1,4),'']
open('LOD.txt','w').write('\n'.join(LOD))
HZ=['gametitle=X','comment=X','',
 *about('The game boots in NTSC (60 Hz) and the PAL/NTSC video-mode selector is skipped (never shown).','addresses 000FFC00-000FFC4B are unused memory that holds the new code.',
   typ='[Other] video mode; not a rendering fix.',use='any of the other pnaches, or on its own.'),
 '[Always 60 Hz (NTSC)]','author=NikoLiberty4','description=X','',
 *change('[Other] The game boots in NTSC',change='The video setting is NTSC (60 Hz) from boot.',
   how='The start-up code (010E1880) sets the video setting (01304034) to PAL (1); it now stores 0 (NTSC), so the display mode chosen at start-up (0111E8E0) is NTSC. Also written once at load (patch=0), since this code runs before the per-frame patches are first applied.'),P(1,2),'',
 *change('[Other] The video-mode selector is skipped',why='The PAL versions ask for PAL or NTSC at every boot.',change='The selector is never shown; the screen stays black until the game starts.',
   how='The main loop\'s per-frame call to 012389D0 (at 010E0488) goes through a check at 000FFC00 first. When the selector overlay is loaded (state at 01614B58, dispatch at 01612850, setting setter call at 016128D4), is starting up or waiting for input (states 0-2, before the menu is drawn) and the setting is NTSC, it does what "Iniciar juego" does (state 14).'),P(3,22),'']
open('60Hz.txt','w').write('\n'.join(HZ))
