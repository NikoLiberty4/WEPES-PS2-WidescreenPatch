# mk60.py: build PES1/SLES-50462_2685910B_60Hz.pnach (the PES2 60 Hz patch ported to PES1; same engine and mode table)
from pathlib import Path; REPO=str(Path(__file__).resolve().parents[2])  # the project folder
import sys; sys.path.insert(0,REPO+'/work/tools'); import mips2,docfmt
OUT=REPO+'/PES1/PES1IT/SLES-50462_2685910B_60Hz.pnach'
P=lambda c:['patch=1,EE,%08X,word,%08X'%(a,w) for a,w in c]
# marker y: the projection stores the player's y at 00F2B230 (swc1 f0,528(s0)); new code stores y * 512/448
MK=['.word 46000800','lui at,0x10','swc1 f1,-0xEC4(at)','.word 46000786','nop','nop','lui at,0x3F92','ori at,at,0x4925','mtc1 at,f1',
    '.word 4601F782','lui at,0x10','lwc1 f1,-0xEC4(at)','jr ra','.word E61E0210']
# 3 - movie at 50 Hz, then back to 60 Hz
RG=['li t0,3','bne a2,t0,K1','lui t0,0x10','li t1,1','sw t1,-0xD84(t0)','K1:','addiu sp,sp,-80','sll a0,a0,16','j 0x00E6B2F0','nop']
PD=['lui t2,0x10','lw t3,-0xD84(t2)','li t4,1','bne t3,t4,K2','nop','lw t4,28(a0)','srl t4,t4,12','andi t4,t4,0x7FF','slti t5,t4,500',
    'beq t5,zero,K2','li t4,2','sw t4,-0xD84(t2)','K2:','addiu sp,sp,-32','.word FFB00000','j 0x00E6B768','nop']
OP=['lui t2,0x10','lw t3,-0xD84(t2)','li t4,2','bne t3,t4,K3','nop','sw zero,-0xD84(t2)',
    'addiu sp,sp,-48','sw ra,0(sp)','sw a0,4(sp)','sw a1,8(sp)','sw a2,12(sp)','sw a3,16(sp)','sw t0,20(sp)',
    'li a0,1','li a1,2','jal 0x00E6CEA0','li a2,0',
    'lw ra,0(sp)','lw a0,4(sp)','lw a1,8(sp)','lw a2,12(sp)','lw a3,16(sp)','lw t0,20(sp)','addiu sp,sp,48',
    'K3:','.word 24C2000F','.word 00A62818','j 0x00F0BC48','nop']
c0,_=mips2.assemble(0xFF100,MK); c1,_=mips2.assemble(0xFF180,RG); c2,_=mips2.assemble(0xFF280,PD); c3,_=mips2.assemble(0xFF300,OP)
assert c0[-1][0]<0xFF13C and c1[-1][0]<0xFF1A8 and c2[-1][0]<0xFF300 and c3[-1][0]<0xFF380
j=lambda t,op=2:'%08X'%((op<<26)|(t>>2))
L=['gametitle=Pro Evolution Soccer [SLES-50462] (E) CRC 2685910B',
'comment=60 Hz: the game runs in its NTSC 640x448 display mode instead of PAL 640x512','',
'// '+'='*117,'// ABOUT THIS FILE','// '+'='*117,
'// What it does: The game runs at 60 Hz in its NTSC 640x448 display mode instead of 50 Hz PAL 640x512. The intro movie keeps playing at 50 Hz.',
'// Type:         [Other] video mode; not a rendering fix.',
'// Use with:     the widescreen pnach (SLES-50462_2685910B_widescreen.pnach), which scales the PAL 2D layout to the 448 lines by itself.',
'// Note:         Needs a cold boot: savestates made at 50 Hz stay at 50 Hz.',
'// Reading it:   Each change below has a numbered heading and the fields Why (the problem), Change (what you see) and How (technical details). Lines ending in //XXXXXXXX show the original value at that address; addresses 000FF100-000FF13F, 000FF180-000FF1A3 and 000FF27C-000FF36F are unused memory that holds the new code.',
'//','// CONTENTS','',
'[60 Hz]','author=NikoLiberty4',
'description=Runs the game at 60 Hz (NTSC 640x448) instead of 50 Hz PAL. Needs a cold boot: savestates made at 50 Hz stay at 50 Hz. The widescreen patch scales the PAL 2D layout to the 448 lines by itself.','',
'// ---- [Other] NTSC 640x448 display mode ----',
'// Change: The game boots in the 640x448 60 Hz mode of its NTSC versions.',
'// How:    The boot code (00F27C30) picks the display mode from the 88-entry table at 0109C780 (0-43 PAL 256/512 lines, 44-87 NTSC 224/448; the same table as PES2): PAL asks for 38 (640x512), now 82 (640x448) (00F27C78). The screen height kept at 0121E788 becomes 448 instead of 512 (00F27C14). The game recomputes the 2D view offset, the 3D view and the GS display by itself.',
'patch=1,EE,00F27C78,word,24040052 //24040026','patch=1,EE,00F27C14,word,240201C0 //24020200','',
'// ---- [HUD] "1" player marker stays on the player at 60 Hz ----',
'// Why:    The widescreen patch scales every 2D vertex\'s y by screen height / 512 so the PAL layout fits 448 lines. The player markers are placed from each player\'s projected screen position, which the projection already works out in real 448-line pixels, so they would be scaled twice and float above the player.',
'// Change: The "1" marker stays on the player.',
'// How:    The projection adds up the player\'s y at 00F2B22C and stores it (player +528; x is +524) at 00F2B230; the add now calls new code at 000FF100, which does the add, then stores y * 512/448 (the store at 00F2B230 runs first, in the call\'s delay slot, and is overwritten), so after the widescreen patch\'s 448/512 scale the marker is on the player.',
*P(c0),'patch=1,EE,00F2B22C,word,%s //46000800'%j(0xFF100,3),'patch=1,EE,00F2B230,word,E6000210 //E6000210 (original; restores savestates made with a first test build that hooked this store)','',
'// ---- [Other] The intro movie plays at 50 Hz, the rest of the game at 60 Hz ----',
'// Why:    The movie player resets the GS for its 640x512 picture with PAL timing (sceGsResetGraph 00E6B2E8 with mode 3). The game never sets NTSC again afterwards, so the title screen, the menus and the matches would run at 50 Hz with the 448-line picture.',
'// Change: The movie keeps its own 50 Hz 640x512 picture; when it ends, the game goes back to 60 Hz.',
'// How:    Part 1: sceGsResetGraph (00E6B2E8) jumps to 000FF180, which notes a PAL reset in the flag 000FF27C, runs the two instructions it replaced and jumps back to 00E6B2F0.',
'//         Part 2: sceGsPutDispEnv (00E6B760, which writes the display registers every frame from the vblank interrupt) jumps to 000FF280. When the flag is 1 and the display written is less than 500 lines high (the game\'s own 448-line display after the movie), it sets the flag to 2.',
'//         Part 3: the 2D packet open routine (00F0BC40, main thread, every frame) jumps to 000FF300. When the flag is 2 it clears it and calls SetGsCrt(1, 2 = NTSC, 0) (00E6CEA0), as at boot (the syscall cannot run inside the interrupt); then it runs the two instructions it replaced and jumps back to 00F0BC48.',
'// Part:   1 - PAL reset flag',*P(c1),'patch=1,EE,00E6B2E8,word,%s //27BDFFB0'%j(0xFF180),'patch=1,EE,00E6B2EC,word,00000000 //00042400',
'// Part:   2 - the game\'s display is back after the movie',*P(c2),'patch=1,EE,00E6B760,word,%s //27BDFFE0'%j(0xFF280),'patch=1,EE,00E6B764,word,00000000 //FFB00000',
'// Part:   3 - back to NTSC (main thread)',*P(c3),'patch=1,EE,00F0BC40,word,%s //24C2000F'%j(0xFF300),'patch=1,EE,00F0BC44,word,00000000 //00A62818','']
open(OUT,'w').write('\n'.join(docfmt.fmt(L)))
print('->',OUT)
