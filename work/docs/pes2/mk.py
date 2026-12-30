# writes the PES2-family camera and 60 Hz documentation templates (applied with tools/redoc.py)
BAR='// '+'='*117
READ='// Reading it:   Each change below has a numbered heading and the fields Why (the problem), Change (what you see) and How (technical details). Lines ending in //XXXXXXXX show the original value at that address; addresses %s are unused memory that holds the new code.'
def about(what,typ,use,mem,extra=()):
    return [BAR,'// ABOUT THIS FILE',BAR,'// What it does: '+what,'// Type:         '+typ,'// Use with:     '+use,*extra,READ%mem,'//','// CONTENTS','']
def cam(comment,desc,base,typeinfo,zoomhow,heighthow,P1,P2,port=None,mem='000FF200-000FF273'):
    return ['gametitle=X',comment,'',*about('The TV1, TV2 and TV3 cameras zoom out 35% from a 15% higher camera, as in PES3. The Close, Normal, Far, Wide, Zoom and Vertical cameras keep their original view.',
        '[3D] camera only; no effect on menus or the HUD.','the widescreen pnach (%s_widescreen.pnach).'%base,mem,[port] if port else []),
       '[Broadcasting camera]','author=NikoLiberty4','description='+desc,'',
       '// ---- [3D] TV1, TV2 and TV3 zoom out 35% ----',
       '// Why:    On the wider 16:9 screen the TV cameras still frame the play as tightly as on 4:3; zooming out shows more of the pitch around the ball. The amount is the same as in the PES3 camera patch.',
       '// Change: The TV1, TV2 and TV3 views are 35% wider; the other camera types keep their view.',
       '// How:    '+typeinfo+' '+zoomhow,*P1,'',
       '// ---- [3D] TV1, TV2 and TV3 camera 15% higher ----',
       '// Why:    A wider view from the same height looks flatter, so the camera is raised too (the same amount as in the PES3 camera patch).',
       '// Change: The TV1, TV2 and TV3 cameras are 15% higher.',
       '// How:    '+heighthow,*P2,'']
C2='comment=Broadcasting camera: the TV1, TV2 and TV3 camera types zoom out 35% from a 15% higher camera, as in PES2 and PES3'
D2='The TV1, TV2 and TV3 camera types zoom out 35% from a 15% higher camera, as in PES2 and PES3'
TYPES='0-3 Close, Normal, Far and Wide, 4 TV1, 5 TV2, 6 TV3, 7 Zoom, 8-10 Vertical.'
T={}
T['PES2_camera']=cam('comment=Broadcasting camera: the TV1, TV2 and TV3 camera types zoom out 35% from a 15% higher camera, as in PES3',
  'The TV1, TV2 and TV3 camera types zoom out 35% from a 15% higher camera, as in PES3','SLES-51114_768D7B3C',
  'The camera type is byte +0x3C of the camera object [gp-31140] (018C85CC): '+TYPES,
  'PES2 has no focal length: 0157BA70 and 0157BBC0 set the view scale (bigger = wider view) to 0.7 + zoom (camera +0x48: -0.52, or -0.46 for TV2/TV3). Both now call new code at 000FF200 (hooks 0157BAA4-0157BAB4 and 0157BC1C-0157BC2C) that multiplies the scale by 1.35 for types 4-6.',
  'The view setup (01580BB0) reads the camera eye height (-4096 for TV1 in live play) once per frame; that load (01580C00) now calls new code at 000FF240 that multiplies it by 1.15 for types 4-6. The camera object itself is left alone (the game eases the eye toward its target each frame).',
  ['@@ P 1-22 @@'],['@@ P 23-36 @@'])
T['WE6_camera']=cam(C2,D2,'SLPM-62159_BE6878CC','The camera type is byte +0x3C of the camera object [gp-31144]: '+TYPES,
  'The view scale (0.7 + camera zoom) is set in 015ED350 and 015ED4A0; both now call new code at 000FF200 (hooks 015ED384-015ED394 and 015ED4E8, with 015ED4FC and 015ED508 made nops) that multiplies it by 1.35 for types 4-6.',
  'The view builder (015F2040) loads the eye height at 015F206C; that load now calls new code at 000FF240 that multiplies it by 1.15 for types 4-6. The camera object itself is left alone.',
  ['@@ P 1-12 @@','@@ P 26-33 @@'],['@@ P 13-25 @@','@@ P 34-34 @@'],port='// Port:         Port of the PES2 patch (same code, WE6 addresses).')
T['WE6US_camera']=cam(C2,D2,'SLUS-20623_59D4DF34','The camera type is byte +0x3C of the camera object [gp-31140]: '+TYPES,
  'The view scale (0.7 + camera zoom) is set in 0157BA20 and 0157BB70; both now call new code at 000FF200 (hooks 0157BA54-0157BA64 and 0157BBCC-0157BBDC) that multiplies it by 1.35 for types 4-6.',
  'The view builder (01580B60) loads the eye height at 01580BB0; that load now calls new code at 000FF240 that multiplies it by 1.15 for types 4-6. The camera object itself is left alone.',
  ['@@ P 1-22 @@'],['@@ P 23-36 @@'],port='// Port:         Port of the PES2 patch (same code, 0x50 bytes lower).')
T['WE6FE_camera']=cam(C2,D2,'SLPM-62268_FF1313A7','The camera type is byte +0x3C of the camera object [gp-32684] (014F5340): '+TYPES,
  'The game turns the camera zoom (+0x48) into a focal length (zoom x -2750) and sets it through 013108E0; that call now goes to new code at 000FF200 that divides the focal length by 1.35 for types 4-6 (a shorter focal length = a wider view).',
  'The view builder (01229B60) reads the eye height at 01229B74; that load now calls new code at 000FF240 that multiplies it by 1.15 for types 4-6. The camera object itself is left alone.',
  ['@@ P 1-13 @@','@@ P 26-26 @@'],['@@ P 14-25 @@','@@ P 27-27 @@'],port='// Engine:       WE6 Final Evolution runs an early PES3/WE7 engine, so this camera code differs from PES2 and WE6.')
T['PES2_60Hz']=['gametitle=X','comment=60 Hz: the game runs in its NTSC 640x448 display mode instead of PAL 640x512','',
  *about('The game runs at 60 Hz in its NTSC 640x448 display mode instead of 50 Hz PAL 640x512. Game speed is unchanged (checked in game).',
         '[Other] video mode; not a rendering fix.','the widescreen pnach (SLES-51114_768D7B3C_widescreen.pnach), which scales the PAL 2D layout to the 448 lines by itself.',
         '000FF100-000FF117',['// Note:         Needs a cold boot: savestates made at 50 Hz stay at 50 Hz.']),
  '[60 Hz]','author=NikoLiberty4',
  'description=Runs the game at 60 Hz (NTSC 640x448) instead of 50 Hz PAL. Needs a cold boot: savestates made at 50 Hz stay at 50 Hz. The widescreen patch scales the PAL 2D layout to the 448 lines by itself.','',
  '// ---- [Other] NTSC 640x448 display mode ----',
  '// Change: The game boots in the 640x448 60 Hz mode that WE6 uses.',
  '// How:    The boot code (0156CEE0) picks the display mode from the 88-entry table at 0179BA80 (0-43 PAL 256/512 lines, 44-87 NTSC 224/448): PAL asks for 38 (640x512), now 82 (640x448) as in WE6 (0156CF28). The screen height kept at 018C9E80 becomes 448 instead of 512 (0156CEC0). The game recomputes the 2D view offset, the 3D view and the GS display by itself.',
  '@@ P 1-2 @@','',
  '// ---- [HUD] "1" player marker stays on the player at 60 Hz ----',
  '// Why:    The widescreen patch scales every 2D vertex\'s y by screen height / 512 so the PAL layout fits 448 lines. The player markers are placed from each player\'s projected screen position, which the projection already works out in real 448-line pixels, so they would be scaled twice and float above the player.',
  '// Change: The "1" marker stays on the player.',
  '// How:    The projection (0156E7E0) stores the player\'s y (player +672; x is +668) as y * 512/448 (8/7) instead (hook 0156E860, new code at 000FF100), so after the 2D scale the marker is on the player. The game\'s own tests on that y (0156E868, off-screen at 0156F384) still use the unscaled value.',
  '@@ P 3-9 @@','']
for k,v in T.items(): open(k+'.txt','w').write('\n'.join(v))
print('templates:',', '.join(T))
