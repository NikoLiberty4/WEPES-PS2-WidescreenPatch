# gen3.py [log]: PES3 per-vertex 2D converters (the game converts one vertex per call, through the pointer at gp-0x6B50).
# Prints pnach lines. Input vertex: 16 bytes (x, y, z as 12.4 fixed, GS centre 0x8000); output: 64-bit GS XYZ in v0.
# The converters are called once per vertex, usually 4 in a row from one sprite's vertex array (16 bytes apart), so the
# per-sprite rules are decided at the first vertex of a group (address not 16 after the previous one, or 4 vertices done)
# from all 4 corners, kept in a small state block, and applied to the rest of the group.
# 'log' adds a vertex log at 0xA0000 (x, y, z, ra|mode; count at 0xA7FF0), read with p3 dlog3.py.
import sys,re; sys.path.insert(0,sys.argv[0].rsplit('/',1)[0]); import mips2
LOG='log' in sys.argv[1:] or 'logtl' in sys.argv[1:]
LOGTL='logtl' in sys.argv[1:]   # test only: log just the vertices in the top-left corner (x < -103, y < -120)
NOSCALE='noscale' in sys.argv[1:]   # test only: no squeeze/offset (original placement), for logging the unpatched HUD
# 'map=<file.json>' builds the converters for another PES3-engine build (WE7, WE7 International): {PES3 address: target}
import json
MAP={int(k,16):int(v,16) for a in sys.argv[1:] if a.startswith('map=') for k,v in json.load(open(a[4:])).items()}
G=lambda a:MAP.get(a,a)
def LA(r,a):   # lui/ori pair loading the (mapped) code address a into r
    a=G(a); return ['lui %s,0x%04X'%(r,a>>16),'ori %s,%s,0x%04X'%(r,r,a&0xFFFF)]
RA_TXT,RA_MENU,RA_BG,RA_ATL=0x010F5FB4,0x010FAA94,0x010E9120,0x010E92AC
assert -0x8000<=G(RA_BG)-G(RA_ATL)<0
CAVE=0xFE000
# 'maskxy' (WE7 builds): WE7's main menu passes x (and sometimes y) words with bit 16 set; the GS uses only the low 16
# bits, so the original converters ignore it, but the squeeze and the rules here would see a coordinate 4096 px off.
# With maskxy every x/y word read from the vertex array is masked to 16 bits.
MASK='maskxy' in sys.argv[1:]
ST=-0x2100   # state block at 000FDF00 (from lui 0x10): previous vertex, group count, x offset, y offset, no-squeeze flag
L=['A:','b C','li t5,0','B:','li t5,1','C:']
if LOG:
    L+=(['lw t8,0(a0)','sltiu t8,t8,0x7990','beq t8,zero,NL','lw t8,4(a0)','sltiu t8,t8,0x7880','beq t8,zero,NL','nop'] if LOGTL else [])
    L+=['lui t6,0xA','lw t7,0x7FF0(t6)','sltiu t8,t7,0x7FF0','beq t8,zero,NL','addu t7,t7,t6',
        'lw t8,0(a0)','sw t8,0(t7)','lw t8,4(a0)','sw t8,4(t7)','lw t8,8(a0)','sw t8,8(t7)','or t8,ra,t5','sw t8,12(t7)',
        'lw t8,0x7FF0(t6)','addiu t8,t8,16','sw t8,0x7FF0(t6)','NL:']
L+=['lui t6,0x10','lw t7,%d(t6)'%ST,'addiu t8,t7,16','bne t8,a0,NEW','lw t9,%d(t6)'%(ST+4),'sltiu t8,t9,4','bne t8,zero,OLD','nop',
    'NEW:','li t9,0','li t2,0','li t4,0','li t3,0',
    # [MENU] full-width bottom bar (e.g. the button-prompt bar of the half-time menu, -256..+256 px from 010E9344): a quad
    # whose first corner is at the left screen edge, last corner at the right edge and top at +150 px or lower keeps its
    # full width (t3 = 1: no squeeze), so the bar fills the 16:9 screen
    'lw t8,0(a0)','sltiu t8,t8,0x7001','beq t8,zero,NFW','lw t8,48(a0)','ori t7,zero,0x9000','sltu t8,t8,t7','bne t8,zero,NFW',
    # The same goes for full-screen quads (top at -223 px or above, bottom at +223 px or below): the white background of
    # the boot logo screens (JFA, Konami) and full-screen fades fill 16:9, while the logo pictures stay at 4:3
    'lw t8,4(a0)','ori t7,zero,0x8960','sltu t7,t8,t7','beq t7,zero,FW','sltiu t7,t8,0x7211','beq t7,zero,NFW',
    'lw t8,52(a0)','ori t7,zero,0x8DF0','sltu t8,t8,t7','bne t8,zero,NFW','nop',
    'FW:','b SET','li t3,1',
    'NFW:',
    # [MENU] edge rule (as PES4/PES5): a quad at least 128 px wide that reaches the 4:3 edge (a corner 254..300 px from the
    # centre; the kit selection's name bar line ends at 254.9 px) keeps its edge corners unsqueezed (t3 = 2, decided per vertex below), so backgrounds, bars and panels reach
    # the 16:9 edges while everything inside stays at 4:3 proportions. Not for quads narrower than 384 px whose inner end
    # is more than 115 px from the centre (side panels). Only for the menu sprite routine 010FAA94 and the full-screen
    # backdrops from 010E9120: the match HUD boxes and banners (010FD7E0, 010E9344) keep their 4:3 size
    *LA('t8',RA_MENU),'beq ra,t8,EGO',*LA('t8',RA_BG),'bne ra,t8,NEDGE','nop',
    'EGO:','lw v1,0(a0)','or a1,v1,zero']
for k in range(1,4):
    L+=['lw t8,%d(a0)'%(16*k),'sltu t7,t8,v1','movn v1,t8,t7','sltu t7,a1,t8','movn a1,t8,t7']
# [MENU] off-frame cull: a menu quad lying entirely beyond 300 px from the centre is outside the original picture (e.g. the
# repeated copy of the "P T" label texture past the right end of the position chart rows in Negociaciones), but the wider
# 16:9 picture would show it, so it is moved 1024 px down, off the screen
L+=['ori t7,zero,0x92C0','sltu t7,v1,t7','beq t7,zero,CULL','ori t7,zero,0x6D40','sltu t7,t7,a1','beq t7,zero,CULL','nop',
    'subu t8,a1,v1','sltiu t7,t8,0x800','bne t7,zero,NEDGE',
    'addiu t7,v1,-0x6D40','sltiu t7,t7,0x2E1','beq t7,zero,CR','nop',
    'sltiu t7,t8,0x1800','beq t7,zero,EOK','ori t7,zero,0x8731','sltu t7,a1,t7','bne t7,zero,EOK','nop',
    'CR:','ori t7,zero,0x8FE0','subu t7,a1,t7','sltiu t7,t7,0x2E1','beq t7,zero,NEDGE',
    'sltiu t7,t8,0x1800','beq t7,zero,EOK','ori t7,zero,0x78D0','sltu t7,v1,t7','bne t7,zero,NEDGE','nop',
    'EOK:','b SET','li t3,2',
    'CULL:','b SET','li t4,0x4000',
    'NEDGE:',
    # [HUD] advantage icon (yellow square with a player, top left while the referee plays on): HUD atlas sprite (010E92AC) at
    # HUD depth, all 4 corners inside its fixed box (x -226..-180, y -194..-149 px) -> 52 px left and 10 px down, the
    # mirror of the scoreboard. The fixed box keeps the player marker (same routine and depth) out of it.
    'lw t8,8(a0)','andi t8,t8,0xFFFF','addiu t8,t8,-0x440','sltiu t8,t8,0x80','beq t8,zero,NADV',
    *LA('t8',RA_ATL),'bne ra,t8,NADV','nop']
for k in range(4):
    L+=['lw t8,%d(a0)'%(16*k),'addiu t8,t8,-0x71E0','sltiu t8,t8,0x2E1','beq t8,zero,NADV',
        'lw t8,%d(a0)'%(16*k+4),'addiu t8,t8,-0x73E0','sltiu t8,t8,0x2D1','beq t8,zero,NADV','nop']
L+=['addiu t2,zero,-0x340','li t4,0xA0','b SET','nop',
    'NADV:',
    # [HUD] substitution panel, left side: the "Entrada"/"Salida" arrows and labels (HUD atlas, 010E92AC) are drawn left of the
    # panel's dark box (x -311..-265 px, box -240..-32). All 4 corners inside x -312..-264.6 and y 92..197 -> 80 px right
    # (60 px after the squeeze), inside the box next to the player numbers. The nameplate's position label (-291..-263)
    # stays out of it.
    'lw t8,8(a0)','andi t8,t8,0xFFFF','addiu t8,t8,-0x440','sltiu t8,t8,0x80','beq t8,zero,NSUB',
    *LA('t8',RA_ATL),'bne ra,t8,NSUB','nop']
for k in range(4):
    L+=['lw t8,%d(a0)'%(16*k),'addiu t8,t8,-0x6C80','sltiu t8,t8,0x2F8','beq t8,zero,NSUB',
        'lw t8,%d(a0)'%(16*k+4),'addiu t8,t8,-0x4000','addiu t8,t8,-0x45C0','sltiu t8,t8,0x691','beq t8,zero,NSUB','nop']
L+=['li t2,0x3C0','b SET','nop',
    'NSUB:',
    # [HUD] scoreboard (flags, score, half and clock at the top right during a match): HUD depth 0x440..0x4BF (menus use
    # other depths), all 4 corners above -150 px and right of +100 px -> 52 px right and 10 px down, as in PES4.
    # The two flags drop to depth 0xD9 after a goal and while the board fades in, but the pre-match line-up banner also
    # draws its team name and waving flag at 0xD9 in that corner (y down to -152); the 0xD9 path therefore only takes
    # the flag sprites (drawn from 010E9120) with all corners above -180 px (the flags end at -186), the board pieces and the
    # pre-rendered "Tiempo de descuento" label (drawn from 010E92AC, down to -163 px) and the score and clock digits (text
    # from 010F5FB4, down to -166 px; the banner's big letters reach -152) while the board fades back in after a stoppage
    'lw t8,8(a0)','andi t8,t8,0xFFFF','addiu v1,t8,-0xD9','bne v1,zero,ZH','li v1,0x7690',
    *LA('t8',RA_ATL),'beq ra,t8,ZOK','addiu t8,t8,%d'%(G(RA_BG)-G(RA_ATL)),
    'beq ra,t8,ZF',*LA('t8',RA_TXT),'bne ra,t8,SET','li v1,0x7600','b ZOK','nop',
    'ZF:','b ZOK','li v1,0x74C0',
    'ZH:','addiu t8,t8,-0x440','sltiu t8,t8,0x80','beq t8,zero,SET','nop',
    'ZOK:','ori t7,zero,0x8641']
for k in range(4):
    L+=['lw t8,%d(a0)'%(16*k+4),'sltu t8,t8,v1','beq t8,zero,SET','lw t8,%d(a0)'%(16*k),'sltu t8,t8,t7','bne t8,zero,SET','nop']
L+=['li t2,0x340','li t4,0xA0'] if not NOSCALE else []
L+=[
    'SET:','sw t2,%d(t6)'%(ST+8),'sw t4,%d(t6)'%(ST+12),'sw t3,%d(t6)'%(ST+16),
    'OLD:','lw t2,%d(t6)'%(ST+8),'lw t4,%d(t6)'%(ST+12),'lw t3,%d(t6)'%(ST+16),'addiu t9,t9,1','sw t9,%d(t6)'%(ST+4),'sw a0,%d(t6)'%ST,
    # convert: x' = 0.75x (+ offset) around the GS centre; bilinear -8, point-sampled snapped to a whole pixel -1
    'lw v1,0(a0)','lw a1,4(a0)','lw v0,8(a0)']+(['nop','nop','nop'] if NOSCALE else ['sll t8,v1,1','addu v1,v1,t8','srl v1,v1,2','beq t3,zero,NS','li t8,1','beq t3,t8,UN','lw t8,0(a0)','addiu t7,t8,-0x6D40','sltiu t7,t7,0x2E1','bne t7,zero,UN','ori t7,zero,0x8FE0','subu t7,t8,t7','sltiu t7,t7,0x2E1','beq t7,zero,NS','nop','UN:','lw v1,0(a0)','addiu v1,v1,-0x2000','NS:'])+['addu v1,v1,t2','addu a1,a1,t4',
    'bne t5,zero,P','li t8,-16',
    'addiu v1,v1,%d'%(-8 if NOSCALE else 0x1FF8),'b PK','addiu a1,a1,-8',
    'P:','addiu v1,v1,%d'%(0 if NOSCALE else 0x2000),'and v1,v1,t8','addiu v1,v1,-1','and a1,a1,t8','addiu a1,a1,-1',
    'PK:','andi v1,v1,0xFFFF','andi a1,a1,0xFFFF','dsll a1,a1,16','or v1,v1,a1','dsll32 v0,v0,0','jr ra','or v0,v0,v1']
if MASK:   # mask every x/y load from the vertex array (offsets 0/4 within a 16-byte vertex)
    M=[]
    for l in L:
        M.append(l); m=re.match(r'lw (\w+),(\d+)\(a0\)$',l)
        if m and int(m[2])%16 in (0,4): M.append('andi %s,%s,0xFFFF'%(m[1],m[1]))
    L=M
out,lab=mips2.assemble(CAVE,L)
J=lambda t:(2<<26)|(t>>2)
print('patch=1,EE,%08X,word,%08X //8C830000 (j %08X)'%(G(0x010EBBC0),J(lab['A']),lab['A']))
print('patch=1,EE,%08X,word,00000000 //8C820008'%(G(0x010EBBC0)+4))
print('patch=1,EE,%08X,word,%08X //8C820008 (j %08X)'%(G(0x010EBC00),J(lab['B']),lab['B']))
print('patch=1,EE,%08X,word,00000000 //2405FFF0'%(G(0x010EBC00)+4))
for a,w in out: print('patch=1,EE,%08X,word,%08X //00000000'%(a,w))
print('end %08X'%(out[-1][0]+4),file=sys.stderr)
