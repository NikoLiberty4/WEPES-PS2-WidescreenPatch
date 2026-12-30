# genfe.py [log] [logall] [xyzf] [norule]: WE6 Final Evolution (SLPM-62268) 2D squeeze.
# WE6FE (early PES3/WE7 engine) appends every 2D GS register write through two helpers, 011C4938 and 011C5158
# (a0 = packet pointer holder, a1 = GS register, a2 = 64-bit value). Sprite corners are XYZ2 (5) / XYZ3 (13) values:
# x = low 16 bits (12.4 fixed point, frame centre 2048.0 = 0x8000). Both helpers are hooked; for XYZ2/XYZ3 the new code
# squeezes x: x' = (3x + 0x8000) / 4 (0.75 around the centre), so 2D keeps 4:3 proportions after the hor+ 3D.
# [MENU] The sprite-list renderers 01291E80 / 01291F30 (return addresses 01291EF4 / 01291FEC) write a sprite's 4 corners
# in a loop (s0 = 4..1, s1 = corner pointer; corners at obj+96, 16 bytes each: x, y in 12.4 with the -8 half-pixel
# offset). At the first corner (s0 = 4) the 4 corners are read: a sprite touching both side edges (full width), or at
# least 448 px tall and touching a side edge (menu backgrounds), is left wide; the decision is kept for the other 3
# corners (state word 000FDF00).
# Prints pnach lines. 'log' adds a write log at 00096000 (count at +0, 16-byte records from +0x10: ra, reg, value lo/hi).
import sys; sys.path.insert(0,sys.argv[0].rsplit('/',1)[0]); import mips2
A=sys.argv[1:]
LOG='log' in A or 'logs1' in A or 'logsp' in A; LOGS1='logs1' in A; LOGSP='logsp' in A; LOGE='logedge' in A; LOGALL='logall' in A; XYZF='xyzf' in A; RULES='norule' not in A
CAVE=0xFE000
def isxyz(n,tr='t0',tc='t1'):   # branch to R<n> unless a1 is XYZ2/XYZ3 (or also XYZF2/XYZF3 with 'xyzf')
    return ['andi %s,a1,0xFFF7'%tr,*(['andi %s,%s,0xFFFE'%(tr,tr)] if XYZF else []),'li %s,%d'%(tc,4 if XYZF else 5),'bne %s,%s,R%s'%(tr,tc,n),'nop']
def log(n,force=False):
    return ['lui t2,0x9','lw t3,0x6000(t2)','lui t1,0x2','sltu t1,t3,t1','beq t1,zero,NL%s'%n,'addu t3,t3,t2',
            'sw ra,0x6010(t3)','sw a1,0x6014(t3)','sw a2,0x6018(t3)',*(['sw s1,0x601C(t3)'] if LOGS1 else ['lw t1,64(sp)','sw t1,0x601C(t3)'] if LOGSP else ['.word 0006483E','sw t1,0x601C(t3)']),
            'lw t3,0x6000(t2)','addiu t3,t3,16','sw t3,0x6000(t2)','NL%s:'%n] if (LOG or force) else []
SQX=['andi t0,a2,0xFFFF','sll t1,t0,1','addu t1,t1,t0','ori t2,zero,0x8000','addu t1,t1,t2','srl t1,t1,2',
     'subu t1,t1,t0','.word 00C9302D']   # daddu a2,a2,t1
# Renderers whose corner loop keeps s0 = 4..1 and s1 = corner pointer (x, y at +0/+4, 16 bytes per corner); the rule is
# only applied to calls returning to these addresses
RA=[0x01291D60,0x01291E48,0x01291EF4,0x01291FEC,0x0127D46C,0x0127D4A4]
FR=lambda px:(1728+px)*16; FY=lambda py:(1824+py)*16   # frame pixel -> raw 12.4 GS value
def RULE(n):   # per-sprite rule; state word 000FDF00: 0 squeeze, 1 leave wide, 2 scoreboard (left), 3 clock (right), 4 radar (right)
    if not RULES: return []
    # [MENU] rectangle fill 011FEB30 (x0, y0, x1, y1 in GS pixels in s0..s3; corners written at return addresses
    # 011FEC90 / 011FECB8): fills spanning the whole frame width (the black fade of the menu screen transitions) stay wide
    L=['lui t5,0x10','lui t0,0x011F','ori t1,t0,0xEC90','beq ra,t1,FL%s'%n,'ori t1,t0,0xECB8','bne ra,t1,NF%s'%n,'nop',
       'FL%s:'%n,'slti t1,s0,1729','beq t1,zero,NF%s'%n,'slti t1,s2,2368','bne t1,zero,NF%s'%n,'nop','b R%s'%n,'nop',
       'NF%s:'%n]
    for i,r in enumerate(RA): L+=['lui t0,0x%04X'%(r>>16),'ori t0,t0,0x%04X'%(r&0xFFFF),'beq ra,t0,M%s'%n,'nop']
    L+=['b Q%s'%n,'li t4,0',
        'M%s:'%n,'li t0,4','bne s0,t0,U%s'%n,'nop',
        'lw t6,0(s1)','or t7,t6,zero','lw t8,4(s1)','or t9,t8,zero','addiu t0,s1,16','li t1,3',
        'BB%s:'%n,'lw t2,0(t0)','slt t3,t2,t6','movn t6,t2,t3','slt t3,t7,t2','movn t7,t2,t3',
        'lw t2,4(t0)','slt t3,t2,t8','movn t8,t2,t3','slt t3,t9,t2','movn t9,t2,t3',
        'addiu t1,t1,-1','bne t1,zero,BB%s'%n,'addiu t0,t0,16',
        # [MENU] gradient backgrounds drawn as a 3 x 3 grid of tiles (x -0.5 / 212.5 / 426.5 / 639.5, about 150 px tall; the
        # strategy screen): tiles 212..215 px wide and at least 140 px tall -> leave wide, so the whole grid fills 16:9
        'subu t0,t7,t6','sltiu t1,t0,%d'%(212*16),'bne t1,zero,GG%s'%n,'sltiu t1,t0,%d'%(215*16),'beq t1,zero,GG%s'%n,
        'subu t0,t9,t8','sltiu t1,t0,%d'%(140*16),'beq t1,zero,W%s'%n,'nop','GG%s:'%n,
        # [MENU] full width (both side edges), or touching a side edge, at least 448 px tall and 64 px wide -> leave wide
        'ori t0,zero,%d'%(FR(0)+1),'slt t1,t6,t0','ori t0,zero,%d'%(FR(639.5)-1),'slt t2,t0,t7',
        'and t3,t1,t2','bne t3,zero,W%s'%n,'or t3,t1,t2',
        'beq t3,zero,H%s'%n,'subu t0,t9,t8','ori t1,zero,%d'%(448*16-8),'slt t0,t0,t1','bne t0,zero,NT%s'%n,
        # [MENU] ... and at least 64 px wide (the 20 px light blue bar of the pause menu is squeezed with its panel)
        'subu t0,t7,t6','ori t1,zero,%d'%(64*16-8),'slt t0,t0,t1','beq t0,zero,W%s'%n,'nop','NT%s:'%n,
        # corner bands (touching a side edge and the top or bottom edge, 64 px or wider, at most 130 px tall: the main-menu
        # header 0..512 / 512..1024 and the bottom-right www.konami.com band) -> leave wide, as in PES2
        'subu t0,t9,t8','ori t1,zero,%d'%(130*16+1),'slt t0,t0,t1','beq t0,zero,H%s'%n,'subu t0,t7,t6','ori t1,zero,%d'%(64*16-8),'slt t0,t0,t1','bne t0,zero,H%s'%n,
        'ori t0,zero,%d'%(FY(0)+1),'slt t1,t8,t0','bne t1,zero,W%s'%n,'ori t0,zero,%d'%(FY(447.5)-1),'slt t1,t0,t9','bne t1,zero,W%s'%n,'nop',
        # [HUD] scoreboard (top left) / clock (top right): sprites entirely inside y 24..48, with x <= 170 / x >= 500
        # [HUD] vertical-camera radar (right side): its box (x 497.5..605.5, y 161.5..287.5) is drawn first, then one sprite per
        # dot. The box sets a flag (000FDF04); while it is set, sprites inside x 488..616 / y 152..299 move 56 px right (as in
        # PES2/WE6); the first sprite outside clears it
        'H%s:'%n,'ori t0,zero,%d'%FR(496),'slt t1,t6,t0','bne t1,zero,RC%s'%n,'ori t0,zero,%d'%FR(499),'slt t1,t6,t0','beq t1,zero,RC%s'%n,
        'ori t0,zero,%d'%FR(604),'slt t1,t7,t0','bne t1,zero,RC%s'%n,'ori t0,zero,%d'%FR(607),'slt t1,t7,t0','beq t1,zero,RC%s'%n,
        'ori t0,zero,%d'%FY(160),'slt t1,t8,t0','bne t1,zero,RC%s'%n,'ori t0,zero,%d'%FY(163),'slt t1,t8,t0','beq t1,zero,RC%s'%n,
        'ori t0,zero,%d'%FY(286),'slt t1,t9,t0','bne t1,zero,RC%s'%n,'ori t0,zero,%d'%FY(289),'slt t1,t9,t0','beq t1,zero,RC%s'%n,'li t0,1',
        'sw t0,-0x20FC(t5)','li t0,4','b U%s'%n,'sw t0,-0x2100(t5)',
        'RC%s:'%n,'lw t0,-0x20FC(t5)','beq t0,zero,SB%s'%n,'nop',
        'ori t0,zero,%d'%FR(488),'slt t1,t6,t0','bne t1,zero,RX%s'%n,'ori t0,zero,%d'%FR(616),'slt t1,t0,t7','bne t1,zero,RX%s'%n,
        'ori t0,zero,%d'%FY(152),'slt t1,t8,t0','bne t1,zero,RX%s'%n,'ori t0,zero,%d'%FY(299),'slt t1,t0,t9','bne t1,zero,RX%s'%n,'li t0,4',
        'b U%s'%n,'sw t0,-0x2100(t5)',
        'RX%s:'%n,'sw zero,-0x20FC(t5)',
        'SB%s:'%n,'ori t0,zero,%d'%FY(24),'slt t1,t8,t0','bne t1,zero,N%s'%n,'ori t0,zero,%d'%FY(48),'slt t1,t0,t9','bne t1,zero,N%s'%n,
        # only pieces at least 12 px tall (scoreboard/clock flags and digits are 15-16 px), not 8 px frame pieces
        'subu t0,t9,t8','ori t1,zero,%d'%(12*16),'slt t0,t0,t1','bne t0,zero,N%s'%n,'nop',
        'ori t0,zero,%d'%FR(170),'slt t1,t0,t7','beq t1,zero,SL%s'%n,'ori t0,zero,%d'%FR(500),'slt t1,t6,t0','bne t1,zero,N%s'%n,'li t0,3',
        'b U%s'%n,'sw t0,-0x2100(t5)',
        'SL%s:'%n,'li t0,2','b U%s'%n,'sw t0,-0x2100(t5)',
        'N%s:'%n,'b U%s'%n,'sw zero,-0x2100(t5)',
        'W%s:'%n,'li t0,1','sw t0,-0x2100(t5)',
        'U%s:'%n,'lw t4,-0x2100(t5)','li t1,1','beq t4,t1,R%s'%n,'nop',
        'Q%s:'%n,*([*elog('Q'+n)] if LOGE else [])]
    return L
# after the squeeze: scoreboard 62 px left, clock 52 px right (NikoLiberty4's values from PES2, 2026-11-30)
def PUSH(n):
    if not RULES: return []
    return ['li t1,2','bne t4,t1,P3%s'%n,'li t1,3','b R%s'%n,'.word 64C6FC20',   # daddiu a2,a2,-992
            'P3%s:'%n,'bne t4,t1,P4%s'%n,'li t1,4','b R%s'%n,'.word 64C60340',   # daddiu a2,a2,832
            'P4%s:'%n,'bne t4,t1,R%s'%n,'nop','.word 64C60380']   # daddiu a2,a2,896 (radar 56 px)
def elog(n):   # 'logedge': log XYZ writes within 4 px of the frame's side edges (any caller), except the known idle-menu ones
    if not LOGE: return []
    L=['andi t0,a2,0xFFFF','ori t1,zero,%d'%int(FR(4)),'slt t1,t0,t1','beq t1,zero,EA%s'%n,'ori t1,zero,%d'%int(FR(-4)),'slt t1,t0,t1','beq t1,zero,E%s'%n,'nop',
       'EA%s:'%n,'ori t1,zero,%d'%int(FR(636)),'slt t1,t1,t0','beq t1,zero,EX%s'%n,'ori t1,zero,%d'%int(FR(644)),'slt t1,t0,t1','beq t1,zero,EX%s'%n,'nop','E%s:'%n]
    return L+[*log('L'+n,True),'EX%s:'%n]
# [UI] clip rectangles: SCISSOR_1/SCISSOR_2 (GS registers 0x40/0x41; x0 = bits 0-10, x1 = bits 16-26, frame pixels 0..639)
# are squeezed like the sprites, x' = 0.75x + 80 (x1 rounded up), so list panels do not clip their own squeezed sprites
# (the position badges of the strategy screen were cut off). The full-frame rectangle (x0 = 0, x1 >= 639) is left alone.
def SCI(n):
    return ['XC%s:'%n,'andi t0,a1,0xFFFE','li t1,0x40','bne t0,t1,XS%s'%n,'nop',
            'andi t0,a2,0x7FF','srl t2,a2,16','andi t2,t2,0x7FF',
            'bne t0,zero,XT%s'%n,'sltiu t1,t2,639','beq t1,zero,R%s'%n,'nop',
            'XT%s:'%n,'sll t1,t0,1','addu t1,t1,t0','addiu t1,t1,320','srl t1,t1,2','subu t1,t1,t0',
            'sll t3,t2,1','addu t3,t3,t2','addiu t3,t3,323','srl t3,t3,2','subu t3,t3,t2','sll t3,t3,16','addu t1,t1,t3',
            '.word 00C9302D','b R%s'%n,'nop',   # daddu a2,a2,t1
            'XS%s:'%n]
def body(n,rule):
    if LOGALL: return [*log(n),*SCI(n),*isxyz(n),*(RULE(n) if rule else []),*SQX,*(PUSH(n) if rule else []),'R%s:'%n]
    return [*SCI(n),*isxyz(n),*log(n),*(RULE(n) if rule else [] if not LOGE else elog(n)),*SQX,*(PUSH(n) if rule else []),'R%s:'%n]
L=['CA:','lw v0,0(a0)',*body('A',False),'j 0x011C4940','nop',
   'CB:','lw v0,0(a0)',*body('B',True),'j 0x011C5160','.word 0006183C']   # delay slot: dsll32 v1,a2,0 (moved from 011C515C)
code,lab=mips2.assemble(CAVE,L)
# [HUD] player cursor: 012CC928 places the 8 cursors (arrow = sprite 47+i, number = 55+i; top-left x at sp+112 / sp+128,
# frame pixels) from the hor+ 3D projection, so their x is already 16:9; the squeeze would move them toward the centre.
# x' = (x - 80) * 4/3 + w/6 puts the sprite centre back on the projected point after the squeeze (w = 24 arrow, 16 number).
MKC=0xFF100
MK=['MK:','lui t0,0x42A0','mtc1 t0,f1','lui t0,0x3FAA','ori t0,t0,0xAAAB','mtc1 t0,f2',
    'lwc1 f0,112(sp)','sub.s f0,f0,f1','mul.s f0,f0,f2','lui t0,0x4080','mtc1 t0,f3','add.s f0,f0,f3','swc1 f0,112(sp)',
    'lwc1 f0,128(sp)','sub.s f0,f0,f1','mul.s f0,f0,f2','lui t0,0x402A','ori t0,t0,0xAAAB','mtc1 t0,f3','add.s f0,f0,f3','swc1 f0,128(sp)',
    'addiu a0,s0,47','j 0x012CB330','addiu a1,sp,112']
mcode,mlab=mips2.assemble(MKC,MK); lab.update(mlab)
# Documentation printed before the code of each part (pnach comments; numbered and wrapped by docfmt.py)
DOC={'CA':['// ---- [UI+HUD] 2D squeeze: every sprite corner sent to the GS ----',
  '// Why:    After the hor+ 3D the game still lays out its 2D (menus, text, HUD) for a 4:3 screen, so on a 16:9 screen it would look stretched.',
  '// Change: Every 2D sprite is squeezed to 3/4 width around the screen centre, so the 2D keeps its 4:3 proportions. The rules below keep some sprites wide (menu backgrounds, transition fades) or move them (scoreboard, clock, radar).',
  '// How:    Every 2D GS register write goes through one of two helpers, 011C4938 and 011C5158 (a0 = packet, a1 = GS register, a2 = value). Both are hooked. For sprite corners (registers XYZ2 / XYZ3) the x in the low 16 bits (12.4 fixed point, frame centre 0x8000) becomes (3x + 0x8000) / 4. This first block is the 011C4938 helper, which only squeezes.'],
 'CB':['// ---- [UI] Menu transitions: the black fade fills the 16:9 screen ----',
  '// Why:    When a main-menu item is selected, the transition to the next screen fills the screen with black; squeezed, the fill left the sides of the 16:9 screen uncovered.',
  '// Change: Fills that span the whole frame width are not squeezed.',
  '// How:    This block is the 011C5158 helper, which runs the rules below before squeezing. The rectangle fill routine 011FEB30 writes its corners from return addresses 011FEC90 / 011FECB8 with x0, y0, x1, y1 in s0..s3; fills from x 0 or less to x 640 or more stay wide.'],
 'XCB':['// ---- [UI] Clip rectangles squeezed with the sprites (strategy-screen position badges) ----',
  '// Why:    List panels set a clip rectangle (GS SCISSOR register) in 4:3 screen positions. With only the sprites squeezed, sprites at the edge of a panel fell outside its rectangle and were cut off: the position badges (GK, CB, ...) of the strategy screen were missing.',
  '// Change: Clip rectangles are squeezed like the sprites, so everything inside a panel stays visible. The full-screen rectangle is left as it is.',
  '// How:    In both helpers, writes to SCISSOR_1 / SCISSOR_2 (registers 0x40 / 0x41; x0 = bits 0-10, x1 = bits 16-26, screen pixels 0..639) get x\' = 0.75x + 80 (x1 rounded up). The rectangle 0..639 is skipped. The 011C4938 helper does the same before its squeeze.'],
 'NFB':['// ---- [UI] Menu backgrounds, full-width sprites and corner bands stay wide ----',
  '// Why:    Menu backgrounds and header bands are drawn up to the 4:3 screen edge; squeezed, they would stop short of the 16:9 edge.',
  '// Change: These sprites are not squeezed:',
  '//         - sprites touching both side edges (full width);',
  '//         - sprites touching a side edge that are at least 448 px tall and 64 px wide (menu backgrounds; thinner full-height bars such as the light blue bar of the pause menu are squeezed with their panel);',
  '//         - corner bands: touching a side edge and the top or bottom edge, at least 64 px wide and at most 130 px tall (main-menu header, bottom-right www.konami.com band), as in PES2;',
  '//         - gradient background tiles: the strategy screen background is a 3 x 3 grid of gradient tiles 213 px wide and 150 px tall; tiles 212 to 215 px wide and at least 140 px tall stay wide, so the whole grid fills the 16:9 screen.',
  '// How:    The rules only apply to the sprite-list renderers (return addresses %s), whose corner loop keeps s0 = 4..1 and s1 = the corner pointer (16 bytes per corner). At the first corner (s0 = 4) all four corners are read and the decision is kept in 000FDF00 for the other three.'%', '.join('%08X'%r for r in RA)],
 'HB':['// ---- [HUD] Side radar of the vertical cameras moves out ----',
  '// Why:    The scoreboard and clock move toward the corners (next rule); the radar on the right side of the vertical cameras moves out with them, as in PES2 and WE6.',
  '// Change: The radar box and its dots move 56 px right.',
  '// How:    The radar box (x 497.5..605.5, y 161.5..287.5) is drawn first, then one sprite per dot. The box sets a flag (000FDF04); while it is set, sprites inside x 488..616 / y 152..299 move, and the first sprite outside clears it.'],
 'SBB':['// ---- [HUD] Scoreboard and clock move toward the corners ----',
  '// Why:    Squeezed to 4:3, the scoreboard and clock would sit far from the corners of the 16:9 screen.',
  '// Change: The scoreboard (top left) moves 62 px left and the clock (top right) 52 px right, the same values as PES2.',
  '// How:    Sprites entirely inside y 24..48 and at least 12 px tall move: x <= 170 to the left, x >= 500 to the right. The 12 px minimum leaves thin 8 px frame pieces in place.'],
 'QB':['// ---- [UI+HUD] The squeeze and the HUD moves applied to each corner ----',
  '// How:    The corner x becomes (3x + 0x8000) / 4, then the scoreboard, clock or radar move is added (-992, +832 or +896 in 12.4 units = -62, +52 or +56 px).']}
DOC={k:v for k,v in DOC.items() if k in lab}
MKDOC=['// ---- [HUD] Player cursor stays over the player ----',
  '// Why:    The cursor above the controlled player is placed from the 3D projection, which is already 16:9 after the hor+ fix; the 2D squeeze then moved it toward the screen centre, so it drifted off the player away from the centre.',
  '// Change: The cursor (arrow and number) stays over the player anywhere on the screen, and at the screen edges when the player is off screen.',
  '// How:    012CC928 places the 8 cursors (arrow = HUD sprite 47 + n, number = 55 + n) with their top-left x at sp+112 / sp+128 and sets them at 012CCD8C / 012CCD98. 012CCD88 calls %08X, which sets x = (x - 80) * 4/3 + w/6 (w = 24 for the arrow, 16 for the number), so the squeeze puts the sprite centre back on the projected point, then jumps to the original call.'%MKC]
HOOKDOC=['// ---- [UI+HUD] Hooks that run the 2D code ----',
  '// How:    011C4938 jumps to %08X and 011C5158 to %08X; the instruction at 011C515C moves into the delay slot of the jump back (011C515C becomes a nop).'%(lab['CA'],lab['CB'])]
at={}
for k,v in DOC.items(): at.setdefault(lab[k],[]).append(v)
out=[]
for a,w in code:
    for d in at.get(a,[]): out+=(['']+d if out else d)
    out.append('patch=1,EE,%08X,word,%08X'%(a,w))
out+=['']+MKDOC+['patch=1,EE,%08X,word,%08X'%(a,w) for a,w in mcode]
out+=['patch=1,EE,012CCD88,word,%08X //2604002F (jal %08X)'%((3<<26)|(MKC>>2),MKC),'patch=1,EE,012CCD8C,word,00000000 //0C4B2CCC']
out+=['']+HOOKDOC
j=lambda t:'%08X'%((2<<26)|(t>>2))
out.append('patch=1,EE,011C4938,word,%s //8C820000 (j %08X)'%(j(lab['CA']),lab['CA']))
out.append('patch=1,EE,011C5158,word,%s //8C820000 (j %08X)'%(j(lab['CB']),lab['CB']))
out.append('patch=1,EE,011C515C,word,00000000 //0006183C')
print('\n'.join(out)); print('// cave ends %08X'%(code[-1][0]+4),file=sys.stderr)
