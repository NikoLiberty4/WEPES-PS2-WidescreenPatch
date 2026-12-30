# mkcam.py: build PES1/SLES-50462_2685910B_camera.pnach (PES2's Broadcasting camera ported to PES1)
# PES1: camera object [gp-31064] (0121C680 at gp 0120BF70), type byte +0x50 (4-6 = TV1-TV3), zoom +0x5C;
# view-scale setters 00F326C0 / 00F32730; view builder eye-height load 00F380C8 (f7 is live there: the cave uses f6)
from pathlib import Path; REPO=str(Path(__file__).resolve().parents[2])  # the project folder
import sys; sys.path.insert(0,REPO+'/work/tools'); import mips2,docfmt
G=sys.argv[1] if len(sys.argv)>1 else 'pes1'   # pes1, we5fe or we5
D=REPO
C={'pes1':dict(title='Pro Evolution Soccer [SLES-50462] (E) CRC 2685910B',out=D+'/PES1/PES1IT/SLES-50462_2685910B_camera.pnach',ws='SLES-50462_2685910B_widescreen.pnach',
               s1=0x00F326C0,s2=0x00F32730,h1=0x00F326F4,h2=0x00F32770,vb=0x00F38090,eye=0x00F380C8,cam=' (0121C680)',h3=(0x00F332C4,0x00F332F0,0xE7A10038),bld_disabled=0x00EDE2D0,vptr=0x0121E7A8,sret=(0x00F32718,0x00F32794)),   # section 4 (pause menu) disabled 2026-12-06: it compounded while paused
   'we5fe':dict(title='World Soccer Winning Eleven 5 Final Evolution [SLPM-62113] (J) CRC 8DADF10E',out=D+'/PES1/WE5FE/SLPM-62113_8DADF10E_camera.pnach',ws='SLPM-62113_8DADF10E_widescreen.pnach',
               s1=0x00EF25C0,s2=0x00EF2630,h1=0x00EF25F4,h2=0x00EF2670,vb=0x00EF7FB4,eye=0x00EF7FEC,cam='',h3=(0x00EF3204,0x00EF3230,0xE7A10038)),
   'we5':dict(title='World Soccer Winning Eleven 5 [SLPM-62053] (J) CRC 6C059F18',out=D+'/PES1/WE5/SLPM-62053_6C059F18_camera.pnach',ws='SLPM-62053_6C059F18_widescreen.pnach',
               s1=0x001B6C50,s2=0x001B6CC0,h1=0x001B6C84,h2=0x001B6D00,vb=0x001BC420,eye=0x001BC45C,cam='',gp=-31248,ieye=True,tvn=1,h3=(0x001B781C,0x001B7848,0xE7A10048))}[G]
TVN=C.get('tvn',3)
TVS='TV camera' if TVN==1 else 'TV1, TV2 and TV3 cameras'
TVT='4 TV (WE5: 0 C.Near, 1 C.Middle, 2 C.Far, 3 Stadium, 4 TV, 5 S.Zoom, 6-8 Vert 1-3)' if TVN==1 else '4 TV1, 5 TV2, 6 TV3 (the same numbering as PES2)'
TYP='type 4' if TVN==1 else 'types 4-6'   # number of TV camera types from type 4 (WE5 has one: 0 C.Near, 1 C.Middle, 2 C.Far, 3 Stadium, 4 TV, 5 S.Zoom, 6-8 Vert 1-3)
GP=C.get('gp',-31064)
OUT=C['out']
P=lambda c:['patch=1,EE,%08X,word,%08X'%(a,w) for a,w in c]
Z=['add.s f1,f2,f1','lbu t0,80(v1)','addiu t0,t0,-4','sltiu t0,t0,%d'%TVN,'beq t0,zero,R','nop',
   'lui t0,0x3FA7','ori t0,t0,0xAE14','mtc1 t0,f4','mul.s f1,f1,f4','R:','jr ra','nop']
H=['lwc1 f5,4(a0)','lw t0,%d(gp)'%GP,'lbu t0,80(t0)','addiu t0,t0,-4','sltiu t0,t0,%d'%TVN,'beq t0,zero,R2','nop',
   'lui t0,0x3FA0','ori t0,t0,0x0000','mtc1 t0,f6','mul.s f5,f5,f6','R2:','jr ra','nop']
if C.get('ieye'):   # WE5 keeps the eye as integers: lw v0,4(a0); v0 * 160/128 (1.25)
    H=['lw v0,4(a0)','lw t0,%d(gp)'%GP,'lbu t0,80(t0)','addiu t0,t0,-4','sltiu t0,t0,%d'%TVN,'beq t0,zero,R2','nop',
       'li t1,160','.word 00491018','sra v0,v0,7','R2:','jr ra','nop']
cz,_=mips2.assemble(0xFF200,Z); ch,_=mips2.assemble(0xFF240,H)
import subprocess
# section 3: the camera watcher (tools/camwatch.py, shared with the PES2 family)
WATCH=subprocess.run(['python3',REPO+'/work/tools/camwatch.py',G],capture_output=True,text=True,check=True).stdout.split('\n')
# section 4 (PES1): the projection builder 00EDE2A0 inverts the view's x scale at BLD (div.s f1,f0,f1, after the 3D
# widescreen fix has applied its 0.75); for the match view and a TV camera, when the caller is not one of the two
# view-scale setters (which apply the zoom-out themselves), the scale is multiplied by 1.31 there: the pause menu sets
# the view scale through another caller
BL=[]
if C.get('bld'):
    v=C['vptr']; hi=((v+0x8000)>>16)&0xFFFF; lo=v-(hi<<16)
    BL=['lw t2,16(sp)','lui t0,0x%04X'%(C['sret'][0]>>16),'ori t1,t0,0x%04X'%(C['sret'][0]&0xFFFF),'beq t2,t1,RB','ori t1,t0,0x%04X'%(C['sret'][1]&0xFFFF),'beq t2,t1,RB','nop',
        'lui t0,0x%04X'%hi,'lw t0,%d(t0)'%lo,'bne t0,s0,RB','nop',
        'lw t0,%d(gp)'%GP,'lbu t0,80(t0)','addiu t0,t0,-4','sltiu t0,t0,%d'%TVN,'beq t0,zero,RB','nop',
        'lui t0,0x3FA7','ori t0,t0,0xAE14','mtc1 t0,f3','mul.s f1,f1,f3','swc1 f1,104(s0)',
        'RB:','jr ra','.word 46010043']
    cb,_=mips2.assemble(0xFE980,BL); assert cb[-1][0]<0xFEA00
assert cz[-1][0]<0xFF240 and ch[-1][0]<0xFF27C
jz='%08X'%((3<<26)|(0xFF200>>2)); jh='%08X'%((3<<26)|(0xFF240>>2))
L=['gametitle='+C['title'],
'comment=Broadcasting camera: the '+('TV camera zooms' if TVN==1 else 'TV1, TV2 and TV3 camera types zoom')+' out 31% from a 25% higher camera','',
'// '+'='*117,'// ABOUT THIS FILE','// '+'='*117,
'// What it does: The '+TVS+' zoom'+('s' if TVN==1 else '')+' out 31% from a 25% higher camera. The other camera types keep their original view.',
'// Type:         [3D] camera only; no effect on menus or the HUD.',
'// Use with:     the widescreen pnach (%s).'%C['ws'],
'// Reading it:   Each change below has a numbered heading and the fields Why (the problem), Change (what you see) and How (technical details). Lines ending in //XXXXXXXX show the original value at that address; addresses 000FE7FC-'+('000FE9DF' if C.get('bld') else '000FE97B')+' and 000FF200-000FF277 are unused memory that holds the new code.',
'//','// CONTENTS','',
'[Broadcasting camera]','author=NikoLiberty4',
'description=The '+('TV camera zooms' if TVN==1 else 'TV1, TV2 and TV3 camera types zoom')+' out 31% from a 25% higher camera','',
'// ---- [3D] '+('TV camera' if TVN==1 else 'TV1, TV2 and TV3')+' zoom'+('s' if TVN==1 else '')+' out 31% ----',
'// Why:    On the wider 16:9 screen the TV cameras still frame the play as tightly as on 4:3; zooming out shows more of the pitch around the ball.',
'// Change: The '+('TV view is' if TVN==1 else 'TV1, TV2 and TV3 views are')+' 31% wider; the other camera types keep their view.',
'// How:    The camera type is byte +0x50 of the camera object [gp%d]%s: %s. The PES1 engine has no focal length: %08X and %08X set the view scale (bigger = wider view) to 0.7 + zoom (camera +0x5C). Both now call new code at 000FF200 (hooks %08X-%08X and %08X-%08X) that multiplies the scale by 1.31 for %s.'%(GP,C['cam'],TVT,C['s1'],C['s2'],C['h1'],C['h1']+16,C['h2'],C['h2']+16,TYP)+(' A third routine, %08X, computes the scale the same way every frame while the pause menu is open; it calls the same code (hook %08X-%08X), so the match behind the pause menu keeps the zoom-out.'%(C['h3'][0],C['h3'][1],C['h3'][1]+16) if C.get('h3') else ''),
*P(cz),
*[l for h in (C['h1'],C['h2']) for l in ('patch=1,EE,%08X,word,%s //46011040'%(h,jz),'patch=1,EE,%08X,word,00000000 //E7A10018'%(h+4),'patch=1,EE,%08X,word,E7A10018 //C461005C'%(h+8),
   'patch=1,EE,%08X,word,46000803 //46011040'%(h+12),'patch=1,EE,%08X,word,00000000 //46000803'%(h+16))],
# PES1: a third routine (00F332C4) computes the match view scale the same way, storing it at 0x38(sp); it runs every frame
# while the pause menu is open, after the setters, so without this hook the match behind the menu lost its zoom-out
*([l for h in (C['h3'][1],) for l in ('patch=1,EE,%08X,word,%s //46011040'%(h,jz),'patch=1,EE,%08X,word,00000000 //%08X'%(h+4,C['h3'][2]),'patch=1,EE,%08X,word,%08X //C461005C'%(h+8,C['h3'][2]),
   'patch=1,EE,%08X,word,46000803 //46011040'%(h+12),'patch=1,EE,%08X,word,00000000 //46000803'%(h+16))] if C.get('h3') else []),'',
'// ---- [3D] '+('TV camera' if TVN==1 else 'TV1, TV2 and TV3 camera')+' 25% higher ----',
'// Why:    A wider view from the same height looks flatter, so the camera is raised too (the same amount as in PES4 and later).',
'// Change: The '+TVS+' '+('is' if TVN==1 else 'are')+' 25% higher.',
'// How:    The view setup (%08X) reads the camera eye height once per frame; that load (%08X) now calls new code at 000FF240 that multiplies it by 1.25 for %s.%s The camera object itself is left alone (the game eases the eye toward its target each frame).'%(C['vb'],C['eye'],TYP,' WE5 keeps the eye position as integers: the height is multiplied by 160/128.' if C.get('ieye') else ''),
*P(ch),'patch=1,EE,%08X,word,%s //%s'%(C['eye'],'%08X'%((3<<26)|(0xFE800>>2)),'8C820004' if C.get('ieye') else 'C4850004'),'',
'// ---- [3D] The zoom-out also applies when a match switches to a TV camera ----',
'// Why:    The game recomputes the view scale only when the camera zoom value changes. A match starts on the kick-off camera and then switches to the TV camera with the same zoom value, so the zoom-out above (which depends on the camera type) was not applied until the camera was changed in the pause menu.',
'// Change: The zoom-out is applied as soon as the camera becomes '+('the TV camera' if TVN==1 else 'a TV camera')+', stays after the pause menu, and is removed when the camera stops being one.',
'// How:    The per-frame eye-height load (%08X) now calls new code at 000FE800 first. While the camera type is %s it calls the view-scale setter %08X (camera [gp%d]) every frame, because the pause menu resets the view scale without changing the camera type; when the camera stops being a TV camera (last value kept in 000FE7FC) it calls it once more to restore the normal view. Every register the view builder still uses is kept, then the height code at 000FF240 runs. Based on the PES2 camera patch.'%(C['eye'],'4' if TVN==1 else '4-6',C['s1'],GP),
*[l for l in WATCH if l.startswith('patch=') and not l.startswith('patch=1,EE,%08X,'%C['eye'])],'',
*(['// ---- [Other] Clean-up for savestates made with a test version ----',
'// Why:    A test version of this patch hooked the projection builder at %08X; savestates keep that hook in the game\'s memory, and with this version it doubled the zoom-out while the pause menu was open.'%C['bld_disabled'],
'// Change: Savestates made with that test version show the TV cameras correctly.',
'// How:    The original instruction is written back at %08X.'%C['bld_disabled'],
'patch=1,EE,%08X,word,46010043 //46010043'%C['bld_disabled'],''] if C.get('bld_disabled') else []),
*(['// ---- [3D] The zoom-out stays while the pause menu is open ----',
'// Why:    The pause menu sets the view scale through its own path, and while it is open the per-frame code of the previous change does not run, so the match behind the menu went back to the original zoom.',
'// Change: The TV1, TV2 and TV3 zoom-out stays while the pause menu is open.',
'// How:    Every path that sets the view scale goes through the projection builder 00EDE2A0, which inverts the x scale at %08X (after the 3D widescreen fix has applied its 0.75). That instruction now calls new code at 000FE980: for the match view ([%08X]) and camera types 4-6, when the caller is not one of the two view-scale setters (return addresses %08X and %08X, which apply the zoom-out themselves), the scale is multiplied by 1.31 before it is inverted.'%(C['bld'],C['vptr'],C['sret'][0],C['sret'][1]),
*P(cb),'patch=1,EE,%08X,word,%08X //46010043'%(C['bld'],(3<<26)|(0xFE980>>2)),''] if BL else [])]
open(OUT,'w').write('\n'.join(docfmt.fmt(L)))
print('->',OUT)
