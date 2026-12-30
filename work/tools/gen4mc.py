# gen4m.py: PES4 edge-aware 4-vertex converters (menus fill 16:9). Prints pnach lines.
# Input vertices are 16 bytes (x, y, z as 12.4 fixed, GS centre x = 0x8000); output is one 64-bit GS XYZ word per vertex.
import sys; sys.path.insert(0,sys.argv[0].rsplit('/',1)[0]); import mips2
import json,os
G=json.load(open(os.environ.get('GAMECFG',sys.argv[0].rsplit('/',1)[0]+'/pes4.json')))
HI=lambda a:'0x%X'%(((a+0x8000)>>16)&0xFFFF)
LO=lambda a:str(((a&0xFFFF)^0x8000)-0x8000)
UH=lambda a:'0x%X'%(a>>16)
UL=lambda a:'0x%X'%(a&0xFFFF)
CAVE=G.get('cave',0xFE000)
# per vertex: t8 = 1 (not squeezed) for a wide quad, or when the vertex lies 255 px or more from the centre and less than
# 255 px + t3 (the per-quad edge band; 0 turns the rule off)
edge=['sll t7,a3,1','addu t7,t7,a3','sra t7,t7,2',
      'addiu t6,a3,-0x8000','subu t8,zero,t6','slt v1,t6,zero','movn t6,t8,v1','addiu t6,t6,-0xFF0','sltu t8,t6,t3','or t8,t8,t9']
pack=['andi a3,a3,0xFFFF','andi t0,t0,0xFFFF','dsll t0,t0,16','or a3,a3,t0','lw v1,8(a0)','dsll32 v1,v1,0','or v1,v1,a3','sd v1,0(a1)',
      'addiu a2,a2,-1','addiu a0,a0,16']
L=(['A:','b C','li t5,0','B:','li t5,1',
   'C:','beq a2,zero,RET','nop',
   # t9 = 1 when the first and last vertex reach both 4:3 edges (|x| >= 255 px): backgrounds and full-width bars,
   # drawn fully unsqueezed so they fill the 16:9 screen
   'sll t9,a2,4','addu t9,t9,a0','lw t6,-16(t9)','lw t7,0(a0)','slt v1,t6,t7','addu t8,t7,zero','movn t8,t6,v1','addu t9,t6,zero','movn t9,t7,v1',
   # t3 = 1 for quads under 128 px (text glyphs, menu icons): no edge rule, so items moving past the 4:3 edge keep their shape
   'subu t3,t9,t8','sltiu t3,t3,0x800',
   # ...and for quads whose inner end is more than 115 px from the centre (e.g. the mode name on the right of the game
   # mode carousel): the bars this rule is for run from near the centre out past the 4:3 edge. Quads 384 px wide or more
   # are exempt (the blue/pink gradient panels behind the kits on the kit selection screen, x -264..160 and -160..264 px)
   'addiu t6,t8,-0x8000','subu t0,zero,t6','slt v1,t6,zero','movn t6,t0,v1','addiu t7,t9,-0x8000','subu t0,zero,t7','slt v1,t7,zero','movn t7,t0,v1',
   'slt v1,t7,t6','movn t6,t7,v1','slti t6,t6,0x731','sltiu t6,t6,1','subu t0,t9,t8','sltiu t0,t0,0x1800','and t6,t6,t0','or t3,t3,t6',
   # t3 = edge band: up to 300 px (bar ends just past the 4:3 edge, e.g. the Exhibicion bar), only up to 262 px for quads in
   # the low menu layers (depth z < 0x400, e.g. the mode names of the game mode carousel), none when disabled above
   'lw t6,8(a0)','sltiu v1,t6,0x400','li t6,0x2D1','li t7,0x71','movn t6,t7,v1','movn t6,zero,t3','addu t3,t6,zero',
   'slti t8,t8,0x7011','ori v1,zero,0x8FEF','slt t9,v1,t9','and t9,t9,t8',
   # boot screen sprites (caller 001D7270) that are not full height (the Konami logo strips and the two halves of the
   # adidas notice, whose textures have white margins) keep their 4:3 proportions with no edge or full-width stretching;
   # the full-screen white sprite behind them still fills the 16:9 screen (as in PES5). t3 = 0 disables the edge rule.
   'lui t6,'+UH(G['boot']),'ori t6,t6,'+UL(G['boot']),'bne ra,t6,NOFIX','sll v1,a2,4','addu v1,v1,a0',
   'lw t7,-12(v1)','lw t6,4(a0)','subu t7,t7,t6','slt v1,t7,zero','subu t6,zero,t7','movn t7,t6,v1',
   'slti t7,t7,0x1B80','movn t9,zero,t7','movn t3,zero,t7','NOFIX:',
   # tilted background strips of the half-time menu (caller 001D71A0, corners above or below the screen, |y| >= 240 px):
   # drawn fully unsqueezed like other backgrounds; the edge rule kept only their corners at x = +-256 and skewed them
   'lui t6,'+UH(G['bgcall']),'ori t6,t6,'+UL(G['bgcall']),'bne ra,t6,NOBG','lw t6,4(a0)','addiu t6,t6,-0x7100','sltiu t6,t6,0x1E00','bne t6,zero,NOBG','nop','li t9,1','NOBG:',
   # scoreboard (flags, score, half and clock at the top right during a match (match flag 0032AAC8 = 1 and live-play flag 002D0F88 = 1, 0 in replays; in replays
   # the replay bar's L1/R1 and arrow icons share the scoreboard's depth. 002D0F50 switches between 2, 5 and 8 during
   # play; 002B7C30 is the game mode, not live play; 0032B4B8 is the interlace field bit; the goal replay keeps the live-play flag
   # at 1, so the replay-mode flag set by the replay system (005BD950, 0 in live play and the half-time highlights) must be 0 too,
   # or the replay bar's L1/R1 and arrow icons moved away from their boxes): first vertex at HUD depth z 0x440..0x4BF,
   # y above -166 px, x right of +100 px; the save screen's "Espacio"/"Requer." text at -165 px has the same depth) is moved 52 px right and 10 px down (t2 = x offset, t4 = y offset), as in PES5; the
   # set-piece icon and the highlights box at the top left (same depth and height, see below) are moved 52 px left and 10 px down.
   # The pre-match banner (team names, crests, competition) is drawn at the same depth and height while both flags are already 1,
   # so: quads 200 px wide or more are left alone (the banner frame's top line), on the right the last vertex must be above
   # -166 px too (the banner's crest and name glyphs reach down to -159 px; scoreboard pieces end at -167 px). The common height
   # check is -160 px: the added-time board at the top left (same place as the set-piece icon) starts at -165 px; the right
   # side still needs the first vertex above -166 px (save screen text at -165 px)
   'li t2,0','li t4,0','addu at,zero,zero','lui t6,'+HI(G['match']),'lw t7,'+LO(G['match'])+'(t6)','li v1,1','bne t7,v1,NOSB','lui t6,'+HI(G['live']),'lw t7,'+LO(G['live'])+'(t6)','beq t7,zero,NOSB','lui t6,'+HI(G['replay']),'lw t7,'+LO(G['replay'])+'(t6)','bne t7,zero,NOSB','lw t7,8(a0)','addiu t6,t7,-0x440','sltiu t6,t6,0x80','bne t6,zero,SBZ','addiu t7,t7,-0x5BB8',
   # the clock's text glyphs are sometimes drawn at depth 0x5BB8 instead (seen at a goal kick at 72:13, and for the first
   # frames after a savestate load), which left the seconds at the unmoved spot: text (caller 001CB580) at that depth on the
   # right side counts too (the pause menu's top-right text is at 0x5BF, not 0x5BB8)
   'bne t7,zero,NOSB','lui t6,'+UH(G['text']),'ori t6,t6,'+UL(G['text']),'bne ra,t6,NOSB','lw t6,0(a0)','ori t7,zero,0x8641','sltu t6,t6,t7','bne t6,zero,NOSB','nop',
   'SBZ:','lw t6,4(a0)','sltiu t6,t6,0x7600',
   'beq t6,zero,NOSB','sll t7,a2,4','addu t7,t7,a0','lw t6,-16(t7)','lw v1,0(a0)','subu t6,t6,v1','slt t0,t6,zero','subu v1,zero,t6','movn t6,v1,t0','sltiu t6,t6,0xC80','beq t6,zero,NOSB','lw t6,0(a0)',
   'ori v1,zero,0x8641','sltu v1,t6,v1','bne v1,zero,SBL','lw v1,-12(t7)','sltiu v1,v1,0x75A0','lw t0,4(a0)','sltiu t0,t0,0x75A0','and v1,v1,t0','beq v1,zero,NOSB','nop','b SBY','li t2,0x340',
   # left: x left of -100 px and the whole quad above -185 px (the "Jugadas destacadas" highlights box at the top left,
   # lower edge -188 px; the banner's team name reaches down to -181 px), or the set-piece icon (x left of -190 px, depth below 0x470)
   'SBL:','ori t0,zero,0x79C0','sltu t0,t6,t0','beq t0,zero,NOSB','sltiu v1,v1,0x7470','lw t0,4(a0)','sltiu t0,t0,0x7470','and v1,v1,t0','bne v1,zero,SBM','ori t0,zero,0x7420',
   'sltu t0,t6,t0','beq t0,zero,NOSB','lw v1,8(a0)','sltiu v1,v1,0x470','beq v1,zero,NOSB','nop','SBM:','li t2,-0x340','SBY:','li t4,0xA0','NOSB:',
   # quads that lie entirely past a 4:3 edge (all |x| >= 256 px + edge band, so all would be squeezed) are off screen in the
   # unpatched game, but the squeeze would pull them into the side areas (e.g. the edge of the next panel in the team
   # select screen and its team list): they are moved 1024 px down, out of the frame. Text (caller 001CB580) in the help
   # bar (y >= 150 px) is kept, so the help text still scrolls to the screen edges; single vertices (a2 = 1, point-sampled
   # single-vertex converter) and quads drawn unsqueezed (t9 = 1) are left alone.
   'bne t9,zero,NOCULL','sltiu v1,a2,2','bne v1,zero,NOCULL','lui t6,'+UH(G['text']),'ori t6,t6,'+UL(G['text']),'bne ra,t6,CHK','lw t6,4(a0)','ori t7,zero,0x8960','sltu t6,t6,t7','beq t6,zero,NOCULL','CHK:',
   'sll t6,a2,4','addu t6,t6,a0','lw t6,-16(t6)','lw t7,0(a0)','slt v1,t6,t7','addu t0,t7,zero','movn t0,t6,v1','movn t6,t7,v1',
   'addiu t7,t3,0x1000','addiu v1,t0,-0x8000','slt v1,v1,t7','beq v1,zero,CULL','addiu v1,t6,-0x8000','addu v1,v1,t7','slti v1,v1,1','beq v1,zero,NOCULL','nop',
   'CULL:','li t4,0x4000','NOCULL:',
   # quads narrower than 2 px (1 px border lines, e.g. the left edge of the memory card panel): the squeeze and the
   # whole-pixel rounding could collapse them to zero width, so only their position is squeezed (not for quads already
   # drawn unsqueezed) (at = offset that moves
   # the left vertex to its squeezed, rounded x; all vertices are then drawn unsqueezed plus this offset)
   'bne t9,zero,NARX','sll t6,a2,4','addu t6,t6,a0','lw t6,-16(t6)','lw t7,0(a0)','subu v1,t6,t7','slt t0,v1,zero','subu t8,zero,v1','movn v1,t8,t0',
   'sltiu v1,v1,0x20','beq v1,zero,NARX','slt v1,t6,t7','movn t7,t6,v1',
   'sll t6,t7,1','addu t6,t6,t7','sra t6,t6,2','addu t6,t6,t2','li t0,-16','bne t5,zero,NARP','nop',
   'addiu t6,t6,0x2008','and t6,t6,t0','subu at,t6,t7','b NARS','nop',
   'NARP:','addiu t6,t6,0x2000','and t6,t6,t0','and t7,t7,t0','subu at,t6,t7',
   'NARS:','li t9,1','NARX:',
   'bne t5,zero,LP','li t1,-16',
   # bilinear: edge vertex (|x| 255..300 px) or wide quad: x-8, else 0.75x rounded to a whole pixel, -8 (pieces sharing an
   # edge then meet on a pixel boundary: fractional sprite edges left 1 px seams between menu bar pieces)
   'LB:','lw a3,0(a0)','lw t0,4(a0)']+edge+['addiu t7,t7,0x2008','addu t7,t7,t2','and t7,t7,t1','addiu t7,t7,-8','addu a3,a3,at','addiu a3,a3,-8','movz a3,t7,t8','addiu t0,t0,-8','addu t0,t0,t4']+pack+
   ['bne a2,zero,LB','addiu a1,a1,8','jr ra','nop',
   # point-sampled: edge vertex or wide quad: (x & -16) - 1, else (0.75x + 0x2000 & -16) - 1
   'LP:','lw a3,0(a0)','lw t0,4(a0)']+edge+['addiu t7,t7,0x2000','addu t7,t7,t2','addu a3,a3,at','movz a3,t7,t8','and a3,a3,t1','addiu a3,a3,-1','addu t0,t0,t4','and t0,t0,t1','addiu t0,t0,-1']+pack+
   ['bne a2,zero,LP','addiu a1,a1,8',
   'RET:','jr ra','nop'])
out,lab=mips2.assemble(CAVE,L)
J=lambda t:(2<<26)|(t>>2)
for a,w,o,c in [(G['conv4b'],J(lab['A']),'%08X'%G.get('conv4b_o',[0,0])[0],' (j %08X)'%lab['A']),(G['conv4b']+4,0,'%08X'%G.get('conv4b_o',[0,0])[1],''),
                (G['conv4p'],J(lab['B']),'%08X'%G.get('conv4p_o',[0,0])[0],' (j %08X)'%lab['B']),(G['conv4p']+4,0,'%08X'%G.get('conv4p_o',[0,0])[1],'')]:
    print('patch=1,EE,%08X,word,%08X //%s%s'%(a,w,o,c))
for a,w in out: print('patch=1,EE,%08X,word,%08X //00000000'%(a,w))
print('end %08X'%(out[-1][0]+4),file=sys.stderr)
