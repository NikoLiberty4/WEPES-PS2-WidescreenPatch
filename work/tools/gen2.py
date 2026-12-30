# gen2.py [log] [noscale]: PES2 (SLES-51114) 2D squeeze done on the EE, per primitive, when a 2D packet is closed.
# PES2 (PES1 engine) builds every 2D draw in scratchpad as chunks: DMA cnt tag (+ITOP prim count, STCYCL), a qword of
# VIF codes ending in UNPACK V4-32 (num = vertex qwords), then 4 qwords per vertex (x, y, z floats, st, colour, unused),
# then FLUSH/MSCAL. Primitives have 2 vertices (line/sprite microprogram) or 3 (triangle microprogram). The VU adds the
# view offset (template qword 1017, EE copy at 0179C670; 1728 = 2048-320 for the whole 640x512 frame) to x/y.
# The 12 emitters (01557758, 015578C8, 01557A80..01559130) all open the packet through 01556A60 and close it through
# 01557310, so the open end records where the chunks start and the close walks them and squeezes each primitive:
# X' = 0.75*X + 80 (X = frame x = x + view offset - 1728), unless a menu rule keeps it wide.
# Prints pnach lines (cave + hooks).
# 'log' adds a primitive log at 00096000 (count at +0, records of 32 bytes from +0x10: x0 y0 x1 y1 x2 y2, nverts, view x).
import sys; sys.path.insert(0,sys.argv[0].rsplit('/',1)[0]); import mips2
LOG='log' in sys.argv[1:]
LOGBIG=any(a in sys.argv[1:] for a in ('logbig','logedge','logall','logsq'))   # test only: log, after the rule is chosen, the primitives at least 300 px wide (+ rule, close count)
NOSCALE='noscale' in sys.argv[1:]
W5='we5' in sys.argv[1:]   # WE5 (SLPM-62053): an earlier build of the PES1 engine, NTSC, code from 00100000
FE5='we5fe' in sys.argv[1:]   # WE5 Final Evolution (SLPM-62113): PES1's code at other addresses, NTSC
P1='pes1' in sys.argv[1:] or FE5 or W5   # PES1 (SLES-50462): the same engine (PAL only), different addresses
WE6='we6' in sys.argv[1:]   # WE6 (SLPM-62159): same engine, 448-line 2D at 60 Hz natively, different addresses
US='we6us' in sys.argv[1:]   # WE6 International (SLUS-20623): PES2's code at 60 Hz (NTSC), 448-line 2D like WE6
NTSC='nontsc' not in sys.argv[1:] and not WE6 and not US and not FE5 and not W5   # 2D y is scaled by screen height / 512 ([018C9E88]: 512 PAL = no change, 448 with the 60 Hz patch)
NOR=[r for r in ('nor1','nor2','nor3') if r in sys.argv[1:]]   # test only: disable menu rule 1/2/3
CAVE=0xFE000
ST=-0x2100   # state block at 000FDF00 (from lui 0x10): +0 chunk start
OPEN_RET=0x01556C1C; CLOSE_RET=0x01557318
OPEN_HOOK=0x01556C14; CLOSE_HOOK=0x01557310
TPL=(0x017A,-14736)   # 2D view offset template 0179C670 (lui, offset)
if US: TPL=(0x017A,-15376)   # template 0179C3F0; packet hooks at the same addresses as PES2
HA=(0x018D,-24952)   # screen height H (018C9E88; PES1 0121E788)
GPK=-31616; SPA=-16   # packet pointer (gp offset); stack adjust replaced by the close hook
# PES1-family callers (return address saved at 256(sp)): ball pattern tiles, menu panel frame, menu panel fill
CT,CPF,CPB=0x00F61D40,0x00FE1484,0x00FE11AC
if FE5: CT,CPF,CPB=0x00F21C10,0x00FA25C4,0x00FA22EC
if W5: CT=CPF=CPB=None   # not identified in WE5 yet
if W5: OPEN_HOOK,OPEN_RET,CLOSE_HOOK,CLOSE_RET,TPL,GPK,SPA=0x0016F2F0,0x0016F2F8,0x0016F9A0,0x0016F9A8,(0x0027,26640),-31592,-32   # template 00276810
elif FE5: OPEN_HOOK,OPEN_RET,CLOSE_HOOK,CLOSE_RET,TPL,GPK,SPA=0x00ECBD04,0x00ECBD0C,0x00ECC400,0x00ECC408,(0x0107,-32656),-31536,-48   # template 01068070
elif P1: OPEN_HOOK,OPEN_RET,CLOSE_HOOK,CLOSE_RET,TPL,GPK,SPA,HA=0x00F0BDF4,0x00F0BDFC,0x00F0C4F0,0x00F0C4F8,(0x010A,-11408),-31536,-48,(0x0122,-6264)   # template 0109D370
if WE6: OPEN_HOOK,OPEN_RET,CLOSE_HOOK,CLOSE_RET,TPL=0x015C8CA4,0x015C8CAC,0x015C93A0,0x015C93A8,(0x0180,-16784)   # template 017FBE70
import struct
FB=lambda v: struct.unpack('<I',struct.pack('<f',v))[0]
RB=320 if P1 else 321   # radar box bottom (PES1's box is one line shorter)
RY=-32 if (WE6 or US or W5 or FE5) else 0   # (WE5/WE5FE: box y 162..288)
NPY=0x43BE0000 if (W5 or FE5) else 0x43DC0000   # PES1 family: bottom band that does not clear the radar flag starts at y 440 (WE5/WE5FE 448-line layout: nameplates at 391, so 380)
# WE6's 448-line layout centres the radar 32 px higher (box y 162..289)
def cop1(fn,fd,fs,ft): return '.word %08X'%(0x46000000|(ft<<16)|(fs<<11)|(fd<<6)|fn)
MIN=lambda d,s,t: cop1(0x29,d,s,t)
MAX=lambda d,s,t: cop1(0x28,d,s,t)
CEQ=lambda s,t: cop1(0x32,0,s,t)
CVTW=lambda d,s: cop1(0x24,d,s,0)
def MFC1(rt,fs): return '.word %08X'%(0x44000000|(mips2.R[rt]<<16)|(fs<<11))
def FC(reg,val,tmp='t2'): return ['lui %s,0x%04X'%(tmp,val>>16)]+(['ori %s,%s,0x%04X'%(tmp,tmp,val&0xFFFF)] if val&0xFFFF else [])+['mtc1 %s,f%d'%(tmp,reg)]
L=['OPEN:','lw t9,%d(gp)'%GPK,'lui t8,0x10','sw t9,%d(t8)'%ST,'j 0x%X'%OPEN_RET,'addiu v0,zero,1',
   # close (v0 = 0x017A0000 from the hooked delay slot must survive; t*, a*, v1 and f0-f19 are free)
   'CLOSE:','lui t8,0x10','lw t0,%d(t8)'%ST,'lw t1,%d(gp)'%GPK,
   *(['lw t2,%d(t8)'%(ST+4),'addiu t2,t2,1','sw t2,%d(t8)'%(ST+4)] if LOGBIG else []),
   # f1 = 0.75, f3 = view x offset in frame pixels (template x - 1728), f2 = 80 - 0.25*f3 (squeeze about the frame centre),
   # f8 = 0.5 / f9 = 639.5 (frame edges), f10 = 448 (tall background height)
   *FC(1,0x3F400000),'lui t2,0x%04X'%TPL[0],'lwc1 f3,%d(t2)'%TPL[1],*FC(0,0x44D80000),'sub.s f3,f3,f0',
   *FC(0,0x3E800000),'mul.s f0,f0,f3',*FC(2,0x42A00000),'sub.s f2,f2,f0',
   *FC(8,0x3F000000),*FC(9,0x441FE000),*FC(10,0x43E00000),
   *(['lui t2,0x%04X'%HA[0],'lw t2,%d(t2)'%HA[1],'mtc1 t2,f15','.word 46807BE0',   # f15 = screen height H ([018C9E88], cvt.s.w)
      *FC(0,0x42800000),'sub.s f10,f15,f0',*FC(0,0x40000000),'sub.s f16,f15,f0',
      *FC(0,0x41000000),'sub.s f18,f15,f0',*FC(0,0x3F800000),'add.s f19,f15,f0'] if NTSC else []),
   'CH:','sltu t2,t0,t1','beq t2,zero,DONE',
   'lw t3,0(t0)','srl t2,t3,28','li t4,1','bne t2,t4,DONE','andi t3,t3,0xFFFF',
   'lw t4,28(t0)','srl t2,t4,24','andi t2,t2,0x6F','li t9,0x6C','bne t2,t9,NEXT',
   'srl t4,t4,16','andi t4,t4,0xFF','srl t4,t4,2',
   'lhu t5,8(t0)','andi t5,t5,0x3FF','addiu t6,t0,32',
   'sll t2,t5,1','beq t2,t4,PL','li t7,2','addu t2,t2,t5','bne t2,t4,NEXT','li t7,3',
   'PL:','beq t5,zero,NEXT','nop']
# 'skipra=ADDR,ADDR' (test): chunks whose caller (256(sp)) is one of these are not squeezed
SKIPRA=[int(x,16) for a in sys.argv[1:] if a.startswith('skipra=') for x in a[7:].split(',')]
for r in SKIPRA: L+=['lw t2,256(sp)','lui t9,0x%04X'%(r>>16),'ori t9,t9,0x%04X'%(r&0xFFFF),'beq t2,t9,NEXT','nop']
if LOG:
  if True:
    # 'lognf' (test only): log only primitives drawn with a view offset other than the screen's (template x != 1728.0)
    if 'lognf' in sys.argv[1:]: L+=['lui a2,0x%04X'%TPL[0],'lw a3,%d(a2)'%TPL[1],'lui a2,0x44D8','beq a3,a2,NL','nop']
  if 'logband' in sys.argv[1:]:
    # 'logband' (test only, with logset): only primitives whose first vertex y is in 270..370, caller not 0160E4DC
    L+=['lw a3,4(t6)','lui a2,0x4387','slt a2,a3,a2','bne a2,zero,NL','lui a2,0x43B9','slt a2,a3,a2','beq a2,zero,NL',
        'lw a3,256(sp)','lui a2,0x0160','ori a2,a2,0xE4DC','beq a3,a2,NL','nop']
  # 'logminx=N' (test only): only primitives whose first vertex x >= N (float bits compared as ints)
  for v in [float(a[8:]) for a in sys.argv[1:] if a.startswith('logminx=')]:
    L+=['lw a3,0(t6)','lui a2,0x%04X'%(FB(v)>>16),'slt a2,a3,a2','bne a2,zero,NL','nop']
  # 'logreg256' (test only): only primitives whose first two vertices lie in x < 256, y < 256 (texture-building area)
  if 'logreg256' in sys.argv[1:]:
    L+=['lw a3,0(t6)','lui a2,0x4380','slt a2,a3,a2','beq a2,zero,NL','lw a3,4(t6)','lui a2,0x4380','slt a2,a3,a2','beq a2,zero,NL',
        'lw a3,64(t6)','lui a2,0x4381','slt a2,a3,a2','beq a2,zero,NL','lw a3,68(t6)','lui a2,0x4381','slt a2,a3,a2','beq a2,zero,NL','nop']
  # 'logca=ADDR' (test only): only primitives whose caller (256(sp)) is ADDR
  for r in [int(a[6:],16) for a in sys.argv[1:] if a.startswith('logca=')]:
    L+=['lw a3,256(sp)','lui a2,0x%04X'%(r>>16),'ori a2,a2,0x%04X'%(r&0xFFFF),'bne a3,a2,NL','nop']
  if 'logatl' in sys.argv[1:]:
    # 'logatl' (test only, with logset): only primitives whose first two vertices lie in the badge-texture area
    # x < 240, y < 96 (float bits compared as ints)
    L+=['lw a3,0(t6)','lui a2,0x4370','slt a2,a3,a2','beq a2,zero,NL','lw a3,4(t6)','lui a2,0x42C0','slt a2,a3,a2','beq a2,zero,NL',
        'lw a3,64(t6)','lui a2,0x4371','slt a2,a3,a2','beq a2,zero,NL','lw a3,68(t6)','lui a2,0x42C2','slt a2,a3,a2','beq a2,zero,NL','nop']
  if 'logset' in sys.argv[1:] and 'logleft' in sys.argv[1:]:
    L+=['lw a3,0(t6)','lui a2,0x4220','slt a2,a3,a2','beq a2,zero,NL','lw a3,64(t6)','lui a2,0x4290','slt a2,a3,a2','beq a2,zero,NL','nop']
  if 'logpos' in sys.argv[1:]:
    # 'logpos' (test only): one 32-byte entry per distinct first vertex (x0,y0): x0, y0, count, x1, y1, x2, y2, vertex
    # count; up to 1000 entries at 00096010, entry count at 00096000. Pieces redrawn every frame only raise their count
    L+=['lw t2,0(t6)','lw t9,4(t6)','lui a2,0x9','lw a3,0x6000(a2)','addiu a0,a2,0x6010','or a1,zero,zero',
        'LP:','beq a1,a3,LPN','nop','lw v1,0(a0)','bne v1,t2,LPX','lw v1,4(a0)','beq v1,t9,LPH','nop',
        'LPX:','addiu a0,a0,32','b LP','addiu a1,a1,1',
        'LPH:','lw v1,8(a0)','addiu v1,v1,1','b NL','sw v1,8(a0)',
        'LPN:','sltiu v1,a3,1000','beq v1,zero,NL','nop','sw t2,0(a0)','sw t9,4(a0)','li v1,1','sw v1,8(a0)',
        'lw v1,64(t6)','sw v1,12(a0)','lw v1,68(t6)','sw v1,16(a0)',
        # with 'logst': S0/T0 and the caller (256(sp)) instead of the third vertex and the vertex count
        *(['lw v1,16(t6)','sw v1,20(a0)','lw v1,20(t6)','sw v1,24(a0)','lw v1,256(sp)','sw v1,28(a0)'] if 'logst' in sys.argv[1:] else
          ['lw v1,128(t6)','sw v1,20(a0)','lw v1,132(t6)','sw v1,24(a0)','sw t7,28(a0)']),'addiu a3,a3,1','sw a3,0x6000(a2)','NL:']
  elif 'logset' in sys.argv[1:]:
    # 'logset' (test only): one 32-byte entry per distinct caller (256(sp)): caller, count, first primitive x0 y0 x1 y1,
    # vertex count, template x; up to 200 entries at 00096010, entry count at 00096000
    L+=['lw t2,256(sp)','lui a2,0x9','lw a3,0x6000(a2)','addiu a0,a2,0x6010','or a1,zero,zero',
        'LS:','beq a1,a3,LNEW','nop','lw v1,0(a0)','beq v1,t2,LHIT','nop','addiu a0,a0,32','b LS','addiu a1,a1,1',
        'LHIT:','lw v1,4(a0)','addiu v1,v1,1','b NL','sw v1,4(a0)',
        'LNEW:','sltiu v1,a3,200','beq v1,zero,NL','nop','sw t2,0(a0)','li v1,1','sw v1,4(a0)',
        'lw v1,0(t6)','sw v1,8(a0)','lw v1,4(t6)','sw v1,12(a0)','lw v1,64(t6)','sw v1,16(a0)','lw v1,68(t6)','sw v1,20(a0)',
        'sw t7,24(a0)','lui v1,0x%04X'%TPL[0],'lw v1,%d(v1)'%(TPL[1]+(4 if 'logtply' in sys.argv[1:] else 0)),'sw v1,28(a0)','addiu a3,a3,1','sw a3,0x6000(a2)','NL:']   # 'logtply': template y instead of x
  else:
    # 'logexcl=ADDR,...' (test only): skip primitives whose caller (256(sp)) is in the list
    for r in [int(x,16) for a in sys.argv[1:] if a.startswith('logexcl=') for x in a[8:].split(',')]:
        L+=['lw a3,256(sp)','lui a2,0x%04X'%(r>>16),'ori a2,a2,0x%04X'%(r&0xFFFF),'beq a3,a2,NL','nop']
    # 'logatlas' (test only): only caller 0160C12C (256(sp)) with first vertex y < 110
    if 'logatlas256' in sys.argv[1:]: L+=['lw a3,256(sp)','lui a2,0x0160','ori a2,a2,0xC12C','bne a3,a2,NL','lw a3,4(t6)','lui a2,0x4380','slt a2,a3,a2','beq a2,zero,NL','nop']
    if 'logatlas' in sys.argv[1:] and 'logatlas256' not in sys.argv[1:]: L+=['lw a3,256(sp)','lui a2,0x0160','ori a2,a2,0xC12C','bne a3,a2,NL','lw a3,4(t6)','lui a2,0x42DC','slt a2,a3,a2','beq a2,zero,NL','nop']
    # 'logtop' (test only): only primitives whose first vertex y is in 16..56
    if 'logtop' in sys.argv[1:]: L+=['lw a3,4(t6)','lui a2,0x4180','slt a2,a3,a2','bne a2,zero,NL','lui a2,0x4260','slt a2,a3,a2','beq a2,zero,NL','nop']
    # 'logtr' (test only): only primitives whose first vertex x > 300 and y < 100
    if 'logtr' in sys.argv[1:]: L+=['lw a3,0(t6)','lui a2,0x4396','slt a2,a3,a2','bne a2,zero,NL','lw a3,4(t6)','lui a2,0x42C8','slt a2,a3,a2','beq a2,zero,NL','nop']
    # 'logleft' (test only): only primitives whose first vertex x < 40 and second vertex x < 72 (float bits compared as ints)
    # 'logbelow' (test only): only primitives whose first vertex y >= 440 (float bits compared as ints)
    if 'logbelow' in sys.argv[1:]: L+=['lw a3,4(t6)','lui a2,0x43DC','slt a2,a3,a2','bne a2,zero,NL','nop']
    if 'logleft' in sys.argv[1:]: L+=['lw a3,0(t6)','lui a2,0x4220','slt a2,a3,a2','beq a2,zero,NL','lw a3,64(t6)','lui a2,0x4290','slt a2,a3,a2','beq a2,zero,NL','nop']
    L+=['lui a2,0x9','lw a3,0x6000(a2)','lui t2,0x2','ori t2,t2,0x9FE0','sltu t2,a3,t2','beq t2,zero,NL','addu a3,a3,a2',
        *(['lw t2,0(t6)','sw t2,0x6010(a3)','lw t2,4(t6)','sw t2,0x6014(a3)','lw t2,16(t6)','sw t2,0x6018(a3)','lw t2,20(t6)','sw t2,0x601C(a3)',
            'lw t2,64(t6)','sw t2,0x6020(a3)','lw t2,80(t6)','sw t2,0x6024(a3)'] if 'logst' in sys.argv[1:] else
          ['lw t2,0(t6)','sw t2,0x6010(a3)','lw t2,4(t6)','sw t2,0x6014(a3)','lw t2,64(t6)','sw t2,0x6018(a3)','lw t2,68(t6)','sw t2,0x601C(a3)',
           'lw t2,128(t6)','sw t2,0x6020(a3)','lw t2,132(t6)','sw t2,0x6024(a3)']),*(['lui t2,0x%04X'%TPL[0],'lw t2,%d(t2)'%TPL[1],'sw t2,0x6028(a3)'] if 'logtpl6' in sys.argv[1:] else ['sw t7,0x6028(a3)']),*(['lw t2,8(t6)'] if 'logz' in sys.argv[1:] else ['lw t2,12(t6)'] if 'logw' in sys.argv[1:] else ['lw t2,-31616(gp)'] if 'logp' in sys.argv[1:] else ['or t2,ra,zero'] if 'logra' in sys.argv[1:] else ['lw t2,160(sp)'] if 'logra2' in sys.argv[1:] else ['lw t2,176(sp)'] if 'logra3' in sys.argv[1:] else ['lw t2,192(sp)'] if 'logra4' in sys.argv[1:] else ['lw t2,256(sp)'] if 'logra5' in sys.argv[1:] else ['lw t2,352(sp)'] if 'logobj' in sys.argv[1:] else ['lw t2,208(sp)'] if 'lognode' in sys.argv[1:] else ['lui t2,0x%04X'%TPL[0],'lw t2,%d(t2)'%TPL[1]]),'sw t2,0x602C(a3)',
        'lw a3,0x6000(a2)','addiu a3,a3,32','sw a3,0x6000(a2)','NL:']
# primitive bounds: f4/f5 = min/max frame x, f6/f7 = min/max y
# a3 = 1: transition tile (its capture is already 448 lines in NTSC, so its y is not scaled)
L+=['li a3,0','lwc1 f4,0(t6)','mov.s f5,f4','lwc1 f6,4(t6)','mov.s f7,f6','addiu a0,t6,64','addiu a1,t7,-1',
    'BL:','lwc1 f0,0(a0)',MIN(4,4,0),MAX(5,5,0),'lwc1 f0,4(a0)',MIN(6,6,0),MAX(7,7,0),
    'addiu a1,a1,-1','bne a1,zero,BL','addiu a0,a0,64',
    'add.s f4,f4,f3','add.s f5,f5,f3','li v1,0',
    # [MENU] v1 = 1: no squeeze; 2: vertices at or beyond the frame edges keep their place, the rest is squeezed.
    # Full-width primitives (both frame edges: boot-logo white, title picture, bottom bar) and edge-touching
    # backgrounds at least 448 px tall (the two-piece menu backgrounds) are not squeezed; other primitives that touch
    # an edge (the team-select line, the formation screen's side strips) are stretched from the 16:9 edge to their
    # squeezed inner end, if they are at least 64 px wide and their inner end stays 100 px or more from the centre
    # (x <= 220 / x >= 420), so panels and strips with pictures or text (main-menu panel 0..272, top header 0..512,
    # bottom-right logo 384..640, the panel's 16 px border) keep their 4:3 shape
    # Screen transitions redraw a capture of the previous frame (already in the 16:9 layout) as a grid of 64x64
    # squares at multiples of 64: those are not squeezed, otherwise the picture drops back to 4:3 for a few frames
    # [MENU] PES1: the ball pattern of the formation/strategy and controller settings screens (128 px tiles drawn by the
    # routine whose caller is 00F61D40, saved at 256(sp)) is always squeezed, so the balls stay round; the plain blue
    # background behind it stays wide.
    # Tiles drawn beyond the 4:3 screen (x >= 640) are left where they are (still off screen) instead of being squeezed
    # into the right side of the 16:9 screen
    *(['PBL:','lw t2,256(sp)','lui t9,0x%04X'%(CT>>16),'ori t9,t9,0x%04X'%(CT&0xFFFF),'bne t2,t9,PB2','nop',
       # the same routine also draws the title screen of the English PES1 (picture x 0..512 + 512..640, full height,
       # and the 256 x 128 "PRESS ANY BUTTON" sign): pieces at least 448 px tall or 256 px wide are pictures, not ball
       # tiles (128 x 128), and stay wide so the title fills the 16:9 screen
       'sub.s f0,f7,f6',*FC(11,0x43E00000),'c.lt.s f0,f11','bc1f FULL','nop',
       # (wide and flat only: at least 256 px wide and at most 128 px tall; the Konami boot logo, 418 x 386, keeps its shape)
       # and away from the side edges: WE5FE's last legal screen is a picture split into 0..512 + 512..640, which must be
       # squeezed as a whole like other split pictures)
       'sub.s f0,f5,f4',*FC(11,0x43800000),'c.lt.s f0,f11','bc1t NPIC','sub.s f0,f7,f6',*FC(11,0x43010000),'c.lt.s f0,f11','bc1f NPIC','nop',
       *FC(11,0x41000000),'c.lt.s f11,f4','bc1f NPIC','nop',*FC(11,0x441E0000),'c.lt.s f5,f11','bc1t FULL','nop','NPIC:',
       *FC(0,0x441FC000),'c.lt.s f0,f4','bc1t FULL','nop','b SQ','nop','PB2:',
       # PES1 menu panels (frame: caller 00FE1484, fill: 00FE11AC) are always squeezed: they open with an animation that
       # briefly reaches the screen edges, and a kept-wide frame then stays in the menu's captured background picture
       'lui t3,0x%04X'%(CPF>>16),'ori t3,t3,0x%04X'%(CPF&0xFFFF),'beq t2,t3,SQP','lui t3,0x%04X'%(CPB>>16),'ori t3,t3,0x%04X'%(CPB&0xFFFF),'beq t2,t3,SQP','nop'] if P1 and CT else []),
    # [MENU] WE5: full-width bands drawn as two halves split exactly at the centre (the striped menu background: x 0..320
    # and 320..640) stay wide like the full-width pieces
    *(['HALF:','mtc1 zero,f0','c.lt.s f0,f4','bc1t HR2','nop',*FC(0,0x43A00000),CEQ(5,0),'bc1t FULL','nop',
       'HR2:',*FC(0,0x43A00000),CEQ(4,0),'bc1f HX','nop',*FC(0,0x441FC000),'c.lt.s f5,f0','bc1f FULL','nop','HX:'] if W5 else []),
    # [MENU] WE6: the menu panel routine draws 9-slice frames (callers 016A0BF4 frame, 016A090C fill, saved at 256(sp)) that
    # can reach past the 640 px frame (the player editor's flag panel: x 315..650). As edge pieces, the part past the edge
    # stayed in place while the rest of the panel was squeezed, so the panel lost its right border. These are always
    # squeezed with the panel, as PES1's menu panels are.
    *(['lw t2,256(sp)','lui t9,0x016A','ori t9,t9,0x0BF4','beq t2,t9,SQ','ori t9,t9,0x090C','beq t2,t9,SQ','nop'] if WE6 else []),
    # [MENU] WE6 International: its 448-line menus place the main-menu panel above the frame top (fill 0159CF68 at x 0..272,
    # y -20..280; 9-slice frame 01630140 from x -10), so the panel counted as anchored to the top-left corner and was kept
    # wide: its fill reached the left edge and its left and top frame lines were lost (PES2's panel starts at y 12 and is
    # squeezed). Frame and fill pieces of that routine that start above the top edge (y < 0.5) and are less than 600 px
    # wide are squeezed with their panel; the full-width bottom bar (same fill routine) and panels lower down are unchanged
    *(['lw t2,256(sp)','lui t9,0x0163','ori t9,t9,0x0140','beq t2,t9,USP','lui t9,0x0159','ori t9,t9,0xCF68','bne t2,t9,NUSP','nop',
       'USP:','sub.s f0,f5,f4',*FC(11,0x44160000),'c.lt.s f0,f11','bc1f NUSP','nop','c.lt.s f6,f8','bc1t SQ','nop','NUSP:'] if US else []),
    # test only: sqra=XXXXXXXX squeezes everything drawn for that caller (256(sp))
    *[x for a in sys.argv[1:] if a.startswith('sqra=') for x in ('lw t2,256(sp)','lui t9,0x%04X'%(int(a[5:],16)>>16),'ori t9,t9,0x%04X'%(int(a[5:],16)&0xFFFF),'beq t2,t9,SQ','nop')],
    # [MENU] PES2/WE6/WE6US: the club and national-team badges are drawn once into a badge texture (29 x 16 px tiles every
    # 30 px at x 0..210, rows every 17 px from y 0); the team-select grids then show them from that texture at their
    # original texture positions. Squeezed, the texture held shifted, overlapping badges (WE6 club selection), so 29 x 16
    # primitives exactly on that tile grid are not squeezed. Badges shown on screen are never on it (the grids sit at
    # y 290 and below, the cup entry box at x 461 and right, the team flag at x 200)
    *([*FC(0,0x41E80000),'sub.s f11,f5,f4',CEQ(11,0),'bc1f NBADGE','nop',*FC(0,0x41800000),'sub.s f11,f7,f6',CEQ(11,0),'bc1f NBADGE','nop',
       # x0 < 240 and x0 mod 30 = 0, y0 < 256 and y0 mod 17 = 0 (a0/a1 are free here; t3 still holds the chunk size)
       CVTW(0,4),MFC1('t2',0),'sltiu a0,t2,240','beq a0,zero,NBADGE','li a1,30','.word %08X'%(0x0000001A|(mips2.R['t2']<<21)|(mips2.R['a1']<<16)),   # div t2,a1
       '.word %08X'%(0x00000010|(mips2.R['t9']<<11)),'bne t9,zero,NBADGE','nop',   # mfhi t9
       CVTW(0,6),MFC1('t2',0),'sltiu a0,t2,256','beq a0,zero,NBADGE','li a1,17','.word %08X'%(0x0000001A|(mips2.R['t2']<<21)|(mips2.R['a1']<<16)),
       '.word %08X'%(0x00000010|(mips2.R['t9']<<11)),'beq t9,zero,TILE','nop','NBADGE:'] if not P1 else []),
    # [MENU] PES2: the Master League club flags are not pictures: when the club-select screen opens, routine 0159CE14 builds
    # each flag from stripes and emblem pieces inside its 29 x 16 cell of the same badge texture (8 cells per row every
    # 30 px, rows every 17 px). Squeezed, the pieces left their cells and the grid showed flags made of their neighbours'
    # pieces; scaled to 448 lines (60 Hz), the lower rows stayed half empty. Its pieces lying inside one cell of that grid
    # (x < 240, y < 96) keep their x and y (the TILE path: no squeeze, no 60 Hz scaling), as the badge tiles above do.
    # On screen that routine draws further down (the club-select screen's left panel is at y 231)
    *(['lw t2,256(sp)','lui t9,0x0159','ori t9,t9,0xCE14','bne t2,t9,NFLAG','nop',
       *FC(0,0x43700000),'c.lt.s f0,f5','bc1t NFLAG','nop',*FC(0,0x42C00000),'c.lt.s f0,f7','bc1t NFLAG','nop',
       # same cell: int(x0)/30 = int(x1-1)/30 and int(y0)/17 = int(y1-1)/17
       *FC(11,0x3F800000),
       CVTW(0,4),MFC1('t2',0),'li a1,30','.word %08X'%(0x0000001A|(mips2.R['t2']<<21)|(mips2.R['a1']<<16)),'.word %08X'%(0x00000012|(mips2.R['a0']<<11)),
       'sub.s f0,f5,f11',CVTW(0,0),MFC1('t2',0),'.word %08X'%(0x0000001A|(mips2.R['t2']<<21)|(mips2.R['a1']<<16)),'.word %08X'%(0x00000012|(mips2.R['t9']<<11)),
       'bne a0,t9,NFLAG','nop',
       CVTW(0,6),MFC1('t2',0),'li a1,17','.word %08X'%(0x0000001A|(mips2.R['t2']<<21)|(mips2.R['a1']<<16)),'.word %08X'%(0x00000012|(mips2.R['a0']<<11)),
       'sub.s f0,f7,f11',CVTW(0,0),MFC1('t2',0),'.word %08X'%(0x0000001A|(mips2.R['t2']<<21)|(mips2.R['a1']<<16)),'.word %08X'%(0x00000012|(mips2.R['t9']<<11)),
       'bne a0,t9,NFLAG','nop','b TILE','nop','NFLAG:'] if not P1 and not WE6 and not US else []),
    # [MENU] PES2: when Master League opens, routine 015ABC2C also draws each club's large flag (80 x 48 px, whole) into a
    # second flag texture, on a grid of 82 x 50 px cells (x 0, 82, 164, ...; y 0, 50, 100, ...). The waving 3D flag of the
    # team information screen shows the club's cell of that texture; squeezed (and at 60 Hz scaled to 448 lines), the
    # flags were drawn elsewhere and the waving flag showed pieces of the small flags instead. 80 x 48 primitives exactly
    # on that grid keep their place (the TILE path); nothing on screen has that size on that grid
    *([*FC(0,0x42A00000),'sub.s f11,f5,f4',CEQ(11,0),'bc1f NBIG','nop',*FC(0,0x42400000),'sub.s f11,f7,f6',CEQ(11,0),'bc1f NBIG','nop',
       CVTW(0,4),MFC1('t2',0),'sltiu a0,t2,512','beq a0,zero,NBIG','li a1,82','.word %08X'%(0x0000001A|(mips2.R['t2']<<21)|(mips2.R['a1']<<16)),
       '.word %08X'%(0x00000010|(mips2.R['t9']<<11)),'bne t9,zero,NBIG','nop',
       CVTW(0,6),MFC1('t2',0),'sltiu a0,t2,512','beq a0,zero,NBIG','li a1,50','.word %08X'%(0x0000001A|(mips2.R['t2']<<21)|(mips2.R['a1']<<16)),
       '.word %08X'%(0x00000010|(mips2.R['t9']<<11)),'beq t9,zero,TILE','nop','NBIG:'] if not P1 and not WE6 and not US else []),
    'D_TILE:',
    'sub.s f0,f5,f4',*FC(11,0x42800000),CEQ(0,11),'bc1f NTILE','sub.s f0,f7,f6',CEQ(0,11),'bc1f NTILE','nop',
    CVTW(0,4),MFC1('t2',0),'andi t2,t2,63','bne t2,zero,NTILE',CVTW(0,6),MFC1('t2',0),'andi t2,t2,63','beq t2,zero,TILE','nop',
    'NTILE:',
    # Full-screen fades are 9-slice frames: a centre 8..632 x 8..504 plus 8 px border strips and corners. Primitives
    # reaching within 16 px of both side edges, and thin pieces inside the outer 8 px that touch the top or bottom edge
    # or are at least 448 px tall, are not squeezed, so the fade covers the whole 16:9 screen
    *FC(0,0x41800000),'c.lt.s f0,f4','bc1t NFADE','nop',*FC(0,0x441C0000),'c.lt.s f5,f0','bc1f FULL','nop',
    'NFADE:',*FC(0,0x41080000),'c.lt.s f0,f5','bc1f FCOL','nop',*FC(0,0x441DE000),'c.lt.s f4,f0','bc1t NCOL','nop',
    'FCOL:','c.lt.s f6,f8','bc1t FULL','nop',*(['c.lt.s f16,f7'] if NTSC else [*FC(0,0x43FF0000),'c.lt.s f0,f7']),'bc1t FULL','nop',
    'sub.s f0,f7,f6','c.lt.s f0,f10','bc1f FULL','nop',
    'NCOL:',
    # Bands anchored to a corner (touching a side edge and the top or bottom edge, at least 64 px wide, with the inner end
    # nearer the centre or reaching more than 16 px past the frame edge: the main menu's top header 0..512 / 512..1024
    # and its bottom-right logo 384..640) are not squeezed
    # either, because the menu background picture has the same header and logo baked in and they must line up with it
    'sub.s f0,f5,f4',*FC(11,0x42800000),'c.lt.s f0,f11','bc1t SQ','nop',
    'c.lt.s f4,f8','bc1t LE','nop','c.lt.s f9,f5','bc1f SQ','nop',
    'sub.s f0,f7,f6','c.lt.s f0,f10','bc1f FULL','nop',*FC(0,0x43D20000),'c.lt.s f4,f0','bc1t CORN','nop',
    *FC(0,0x44240000),'c.lt.s f0,f5','bc1t CORN','nop',
    # the right part (x 512..640) of a 640-wide picture split into 512 + 128 pieces (WE6 boot legal text) is squeezed
    # with its left part instead of being stretched to the edge (full-height backgrounds were already left wide above)
    'D_SPLIT:',
    *FC(0,0x44000000),CEQ(4,0),'bc1t SQ','nop',
    'b SQ','li v1,%d'%(0 if 'nor3' in NOR else 2),
    'LE:','c.lt.s f9,f5','bc1t FULL','nop',
    'sub.s f0,f7,f6','c.lt.s f0,f10','bc1f FULL','nop',*FC(0,0x435C0000),'c.lt.s f0,f5','bc1t CORN','nop',
    *FC(0,0xC1800000),'c.lt.s f4,f0','bc1t CORN','nop','b SQ','li v1,%d'%(0 if 'nor3' in NOR else 2),
    'CORN:','c.lt.s f6,f8','bc1t FULL','nop',*(['c.lt.s f16,f7'] if NTSC else [*FC(0,0x43FF0000),'c.lt.s f0,f7']),'bc1t FULL','nop','b SQ','nop',
    # PES1 family: menu panel frames and fills are squeezed but never moved like the scoreboard or clock: the English
    # PES1's sound settings panel has its top border at y 28..44, the scoreboard/clock band, and its corners moved apart
    *(['SQP:','mtc1 zero,f12','b NHUD','li v1,0'] if P1 and CT else []),
    'TILE:','b FULL','li a3,1',
    'FULL:','li v1,%d'%(0 if 'nor1' in NOR else 1),
    # 60 Hz: a kept-wide piece whose bottom is at the real screen bottom (H-8..H+1) was drawn for the 448-line screen
    # (fades, backgrounds sized from the screen height): its y is not scaled again
    *(['c.lt.s f7,f18','bc1t SQ','nop','c.lt.s f19,f7','bc1t SQ','nop','li a3,1'] if NTSC else []),
    'SQ:',
    # [HUD] scoreboard (flags + score, top left, x 56..158) and clock (top right, x 566..612), both y 28..44: squeezed
    # primitives entirely inside y 24..48 with x <= 200 (170 until 2026-12-07; a two-digit score's second flag, x 146..174, has to move too)
    # / x >= 500 move towards their edge, the scoreboard 62 px and the clock 52 px (NikoLiberty4, 2026-11-30).
    # The match settings screen's top-left text (y 20..40) stays out of the band
    # [HUD] vertical-camera radar (right side): its background box (exactly x 498..606, y 194..321; PES1 194..320) is drawn first, then the
    # dots, each sprite in its own packet. The box sets a flag (state +8); while it is set, squeezed primitives inside
    # x 488..616 / y 184..331 (dots may overhang the box) move 56 px right (NikoLiberty4, 2026-11-30). The first primitive outside clears it. The
    # formation screen draws in the same area but never after that exact box
    'mtc1 zero,f12','bne v1,zero,NHUD','nop',
    *FC(0,0x43F90000),CEQ(4,0),'bc1f NRB','nop',*FC(0,0x44178000),CEQ(5,0),'bc1f NRB','nop',*FC(0,FB(194+RY)),CEQ(6,0),'bc1f NRB','nop',
    *FC(0,FB(RB+RY)),CEQ(7,0),'bc1f NRB','li t2,1','b RMOV','sw t2,%d(t8)'%(ST+8),
    'NRB:','lw t2,%d(t8)'%(ST+8),'beq t2,zero,NRAD','nop',
    *FC(0,0x43F40000),'c.lt.s f4,f0','bc1t RCLR','nop',*FC(0,0x441A0000),'c.lt.s f0,f5','bc1t RCLR','nop',
    *FC(0,FB(184+RY)),'c.lt.s f6,f0','bc1t RCLR','nop',*FC(0,FB(331+RY)),'c.lt.s f0,f7','bc1t RCLR','nop',
    'RMOV:',*FC(12,0x42600000),'b NHUD','nop',
    # PES1 draws the bottom nameplates between the box and the dots: primitives entirely below y 440 leave the flag set
    'RCLR:',*([*FC(0,NPY),'c.lt.s f6,f0','bc1f NRAD','nop'] if P1 else []),'sw zero,%d(t8)'%(ST+8),
    # (PES2 engine: the band starts at y 26; the player editor's "MODIFY PLAYER" title spans y 24..44 from x 12 and must not
    # move, or the word splits at x 170)
    'NRAD:',*FC(0,0x41C00000 if P1 else 0x41D00000),'c.lt.s f6,f0','bc1t NHUD','nop',
    # (PES2 engine: the band ends at y 45; the HUD pieces (y 28..44) end at 44, the letters of the controller screen's "CONTROLLER"
    # title (y 30..46, x 459..596) end at 46 and must not move, or the word splits at x 500)
    *FC(0,0x42400000 if P1 else 0x42340000),'c.lt.s f0,f7','bc1t NHUD','nop',
    # only pieces at least 12 px tall (the scoreboard/clock flags and digits are 15-16 px): the 8 px frame pieces of the
    # edit-mode team selector (y 34..42, x >= 500) stay in place
    'sub.s f0,f7,f6',*FC(11,0x41400000),'c.lt.s f0,f11','bc1t NHUD','nop',
    *FC(0,0x43480000),'c.lt.s f0,f5','bc1t HR','nop',*FC(12,0xC2780000),'b NHUD','nop',
    'HR:',*FC(0,0x43FA0000),'c.lt.s f4,f0','bc1t NHUD','nop',*FC(12,0x42500000),
    'NHUD:']
if LOGBIG:
    L+=(['bne v1,zero,NLB','sub.s f0,f5,f4',*FC(11,0x43960000),'c.lt.s f0,f11','bc1f LBY','sub.s f0,f7,f6',*FC(11,0x43C80000),'c.lt.s f0,f11','bc1t NLB','nop','LBY:'] if 'logsq' in sys.argv[1:] else
        [] if 'logall' in sys.argv[1:] else ['c.lt.s f4,f8','bc1t LBY','nop','c.lt.s f9,f5','bc1f NLB','nop','LBY:'] if 'logedge' in sys.argv[1:] else
        ['sub.s f0,f5,f4',*FC(11,0x43960000),'c.lt.s f0,f11','bc1t NLB','nop'])
    L+=[
        'lui a2,0x9','lw a3,0x6000(a2)','lui t2,0x2','ori t2,t2,0x9FE0','sltu t2,a3,t2','beq t2,zero,NLB','addu a3,a3,a2',
        'lw t2,0(t6)','sw t2,0x6010(a3)','lw t2,4(t6)','sw t2,0x6014(a3)','lw t2,64(t6)','sw t2,0x6018(a3)','lw t2,68(t6)','sw t2,0x601C(a3)',
        *(['lw t2,16(t6)','sw t2,0x6020(a3)','lw t2,20(t6)','sw t2,0x6024(a3)'] if 'logst' in sys.argv[1:] else
          ['lw t2,128(t6)','sw t2,0x6020(a3)','lw t2,132(t6)','sw t2,0x6024(a3)']),'sll t2,v1,8','or t2,t2,t7','sw t2,0x6028(a3)',
        'lui t8,0x10','lw t2,%d(t8)'%(ST+4),'sw t2,0x602C(a3)',
        'lw a3,0x6000(a2)','addiu a3,a3,32','sw a3,0x6000(a2)','NLB:']
# 60 Hz: y' = y * H/512 (f14; 1.0 at 50 Hz). An earlier 22-line shift (2026-12-04) only compensated for the intro movie
# leaving the GS in PAL timing; the 60 Hz patch now keeps NTSC after the movie (2026-12-05), so the plain scale is right.
L+=['or a0,t6,zero','or a1,t7,zero',*(['lui t2,0x%04X'%HA[0],'lw t2,%d(t2)'%HA[1],'mtc1 t2,f14','.word 468073A0',*FC(13,0x3B000000),'mul.s f14,f14,f13'] if NTSC else []),
    'VL:',*(['bne a3,zero,NY','lwc1 f13,4(a0)','mul.s f13,f13,f14','swc1 f13,4(a0)','NY:'] if NTSC else []),'lwc1 f0,0(a0)','li t2,1','beq v1,t2,SKIP','nop','beq v1,zero,DO','nop',
    'add.s f11,f0,f3','c.lt.s f11,f8','bc1t SKIP','nop','c.lt.s f9,f11','bc1t SKIP','nop',
    'DO:']
L+=([] if NOSCALE else ['mul.s f0,f0,f1','add.s f0,f0,f2','add.s f0,f0,f12','swc1 f0,0(a0)'])
L+=['SKIP:','addiu a1,a1,-1','bne a1,zero,VL','addiu a0,a0,64',
    'or t6,a0,zero','b PL','addiu t5,t5,-1',
    'NEXT:','sll t3,t3,4','addu t0,t0,t3','b CH','addiu t0,t0,16',
    'DONE:','j 0x%X'%CLOSE_RET,'addiu sp,sp,%d'%SPA]
# [UI] PES2: list panels set a clip rectangle (GS SCISSOR_1, A+D register 0x40) in 4:3 frame pixels, written by three
# routines (01598C30, 01598D90, 01598F30) that pack x0 | x1<<16 | y0<<32 | y1<<48 and push it with pcpyld/sq. The text
# inside, squeezed, ran past the unsqueezed right edge and was cut (Master League schedule list: "Fi" for "Fixture 1").
# Hooks just before the push jump here: the routine's own ORs are done here, then x0' = 0.75*x0 + 80 (x0 = 0 stays at
# the left edge) and x1' = ceil(0.75*(x1+1) + 80) - 1 (x1 = 639 stays at the right edge); the full frame 0..639 is
# left alone. At 60 Hz the y range is scaled to the screen height like the 2D vertices. t7-t9 and at are free in all
# three routines; ra is saved by them and reloaded before they return.
def SPC(fn,rd,rt,sa): return '.word %08X'%((mips2.R[rt]<<16)|(mips2.R[rd]<<11)|(sa<<6)|fn)
def SCQ(r,n):
    return ['andi t8,%s,0x7FF'%r,SPC(0x3A,'t9',r,16),'andi t9,t9,0x7FF',
            'bne t8,zero,SCD%s'%n,'sltiu t7,t9,639','bne t7,zero,SCD%s'%n,'nop','b SCE%s'%n,'nop',
            'SCD%s:'%n,'beq t8,zero,SCX%s'%n,'sll t7,t8,1','addu t8,t7,t8','srl t8,t8,2','addiu t8,t8,80',
            'SCX%s:'%n,'sltiu t7,t9,639','beq t7,zero,SCP%s'%n,'nop',
            'addiu t9,t9,1','sll t7,t9,1','addu t9,t7,t9','addiu t9,t9,3','srl t9,t9,2','addiu t9,t9,79',
            'SCP%s:'%n,'sll t9,t9,16','or t9,t9,t8',   # t9 = new x0 | x1<<16
            # 60 Hz: the menus are laid out for 512 lines and every 2D vertex is scaled to the screen height H; the
            # rectangle's y gets the same scale (H = 448: y0' = y0 - y0/8, y1' = ceil(7*(y1+1)/8) - 1; H = 512: unchanged)
            SPC(0x3E,'t8',r,0),'lui t7,0x%04X'%HA[0],'lw t7,%d(t7)'%HA[1],'addiu t7,t7,-512','beq t7,zero,SCY%s'%n,'nop',
            'andi t7,t8,0x7FF','srl t8,t8,16','andi t8,t8,0x7FF',
            'srl at,t7,3','subu t7,t7,at',
            'sll at,t8,3','subu t8,at,t8','addiu t8,t8,14','srl t8,t8,3','addiu t8,t8,-1',
            'sll t8,t8,16','or t8,t8,t7',
            'SCY%s:'%n,SPC(0x3C,'t8','t8',0),SPC(0x3C,'t9','t9',0),SPC(0x3E,'t9','t9',0),'or %s,t8,t9'%r,
            'SCE%s:'%n,'jr ra','nop']
SCIS=not P1 and not WE6 and not US
code,lab=mips2.assemble(CAVE,L)
# own block at 000FEA00: the main cave can grow up to the camera watcher (000FE7FC-000FE96F); 000FE970-000FF0FF is free
SCBASE=0xFEA00
if SCIS:
    sccode,sclab=mips2.assemble(SCBASE,['SCA:','or a1,a1,a2','or a0,a0,a1',*SCQ('a0','A'),
        'SCB:','or a0,a0,a1','or a1,a0,v1',*SCQ('a1','B')])
    lab.update(sclab)
# Documentation printed before the code of each rule (pnach comments; the layout is normalised by docfmt.py, which also
# numbers the '---- [TAG] Title ----' headings and wraps long lines)
GAME='WE6' if WE6 else 'WE6 International' if US else 'PES2'
H2=lambda a:'%08X'%a
DOC={'OPEN':['// ---- [UI+HUD] 2D squeeze: each 2D primitive is checked when its draw packet is closed ----',
  '// Why:    After the hor+ 3D the game still lays out its 2D (menus, text, HUD) for a 4:3 screen, so on a 16:9 screen it would look stretched.',
  '// Change: Every 2D primitive is squeezed to 3/4 width around the screen centre (x\' = 0.75x + 80 in the 640 px frame), so the 2D keeps its 4:3 proportions. The rules below keep some primitives wide (menu backgrounds, bars, transitions) or move them (scoreboard, clock, radar).',
  '// How:    The PES1 engine builds every 2D draw as a packet of triangles or 2-vertex sprites/lines, with x/y per vertex. All 12 packet emitters open the packet through %s and close it through %s. The open hook stores where the packet starts (000FDF00); the close hook walks the packet just built and measures each primitive (lowest/highest x and y) for the rules below.'%(H2(OPEN_HOOK),H2(CLOSE_HOOK))],
 'D_TILE':['// ---- [UI] Menu transitions: the captured screen stays wide ----',
  '// Why:    Screen transitions redraw a capture of the previous screen, which already has the 16:9 layout, as a grid of 64x64 squares. Squeezed, the picture dropped back to 4:3 for a few frames.',
  '// Change: These squares are not squeezed.',
  '// How:    Primitives of exactly 64x64 px placed at multiples of 64 are left as they are'+(' (and their y is not scaled at 60 Hz: the capture already has the 448-line layout).' if NTSC else '.')],
 'NTILE':['// ---- [UI] Full-width pictures and full-screen fades fill the 16:9 screen ----',
  '// Why:    Pictures that cover the whole screen (boot-logo white, title picture, bottom bar, fades) would become a 4:3 box with empty sides.',
  '// Change: They are not squeezed, so they cover the whole 16:9 screen.',
  '// How:    Primitives reaching within 16 px of both side edges are left wide. Full-screen fades are 9-slice frames (centre 8..632 x 8..504 plus 8 px borders and corners): the thin pieces in the outer 8 px that touch the top or bottom edge, or are at least 448 px tall, are left wide too (title -> main menu fade).'],
 'NCOL':['// ---- [UI] Backgrounds, bars and corner bands touching a side edge ----',
  '// Why:    Menu backgrounds, bars and header bands are drawn up to the 4:3 screen edge; squeezed, they would stop short of the 16:9 edge.',
  '// Change: Primitives at least 64 px wide that touch a side edge:',
  '//         - backgrounds at least 448 px tall are not squeezed (the two-piece menu backgrounds fill 16:9);',
  '//         - bands anchored to a corner (side edge plus top or bottom edge) whose inner end comes nearer the centre than 100 px, or that reach more than 16 px past the frame edge, are not squeezed, so they line up with the header and logo baked into the menu background (main-menu header, bottom-right www.konami.com);',
  '//         - other primitives whose inner end stays 100 px or more from the centre (x <= 220 / x >= 420) are stretched from the 16:9 edge to their squeezed inner end (team-select line, formation-screen side strips, bars);',
  '//         - the rest (panels with pictures or text, e.g. the main-menu panel 0..272) keeps its 4:3 shape.',
  *(['//         - menu panels (WE6 International): the main-menu panel starts above the top of the frame (y -20 in its 448-line layout), so it counted as anchored to the top-left corner and was kept wide, losing its left and top frame lines; its frame and fill pieces that start above the top edge (less than 600 px wide) are squeezed with the panel, as in PES2.'] if US else []),
  *(['//         - menu panels (WE6): the 9-slice frames and fills of the menu panels are always squeezed with their panel, even where they reach past the screen edge (the player editor\'s flag panel, x 315..650, kept only its right border in place and lost it).'] if WE6 else []),
  *(['//         - team badges: the club and national-team badges are drawn once into a badge texture (29 x 16 px tiles every 30 px at x 0..210, rows every 17 px from y 0), and the team-select grids show them from that texture at their original texture positions. Squeezed, the texture held shifted, overlapping badges (WE6 club selection), so 29 x 16 primitives exactly on that tile grid keep their place (no squeeze, and at 60 Hz no rescaling to 448 lines); badges shown on screen are never on it.'] if not P1 else []),
  *(['//         - Master League club flags: when the club-select screen opens, the game builds each flag from stripes and emblem pieces inside its cell of that badge texture. Squeezed, the pieces left their cells (flags made of their neighbours\' pieces) and, at 60 Hz, the lower rows stayed half empty; the pieces drawn there (routine 0159CE14, inside one 30 x 17 cell at x < 240, y < 96) now keep their place.'] if not P1 and not WE6 and not US else []),
  *(['//         - Master League large flags: when Master League opens, the game also draws each club\'s large flag (80 x 48 px) into a second flag texture on a grid of 82 x 50 px cells, which the waving 3D flag of the team information screen shows. Squeezed, the flags were drawn elsewhere and the waving flag showed pieces of several small flags; 80 x 48 primitives exactly on that grid now keep their place.'] if not P1 and not WE6 and not US else []),
  *(['// How:    The "bottom edge" and "full height" limits follow the screen height H read every frame: H - 2 and H - 64 (510 and 448 at 50 Hz; 446 and 384 at 60 Hz, when the menus, fades and transitions are drawn for 448 lines).'] if NTSC else [])],
 'D_SPLIT':['// ---- [UI] Pictures split into two pieces keep their shape ----',
  '// Why:    A 640 px picture drawn as a 512 px and a 128 px piece (the WE6 boot legal text) had its right piece stretched to the screen edge by the previous rule, so the right side of the text looked stretched.',
  '// Change: The right piece (x 512..640) is squeezed together with its left piece.',
  '// How:    A primitive touching the right edge that starts exactly at x 512 is squeezed normally (full-height backgrounds were already left wide above).'],
 'SQ':['// ---- [HUD] Side radar of the vertical cameras moves out ----',
  '// Why:    The scoreboard and clock move toward the corners (next rule); the radar on the right side of the vertical cameras moves out with them so the HUD uses the 16:9 width.',
  '// Change: The radar box and its dots move 56 px right.',
  ('// How:    The radar box (exactly x 498..606, y %d..%d) is drawn first, then each dot in its own packet. The box sets a flag (000FDF08); while it is set, squeezed primitives inside x 488..616 / y %d..%d (dots may overhang the box) move 56 px right, and the first primitive outside clears it'+(' (in the PES1 engine the bottom nameplates, drawn between the box and the dots, entirely below y %d, do not)'%(380 if (W5 or FE5) else 440) if P1 else '')+'. The formation screen draws in the same area but never right after that exact box.')%(194+RY,RB+RY,184+RY,331+RY)],
 'NRAD':['// ---- [HUD] Scoreboard and clock move toward the corners ----',
  '// Why:    Squeezed to 4:3, the scoreboard and clock would sit far from the corners of the 16:9 screen.',
  '// Change: The scoreboard (flags and score, top left) moves 62 px left and the clock (top right) 52 px right.',
  '// How:    Squeezed primitives entirely inside y '+('24..48' if P1 else '26..45')+' and at least 12 px tall move: x <= 200 (scoreboard, x 56..158; with a two-digit score its second flag reaches x 174) to the left, x >= 500 (clock, x 566..612) to the right. The 12 px minimum keeps the 8 px frame pieces of the edit-mode team selector (y 34..42) in place; the match settings screen\'s top-left text (y 20..40) is outside the band.'],
 'NHUD':['// ---- [UI+HUD] The squeeze applied to each vertex ----',
  '// Change: Each vertex gets x\' = 0.75x + 80 (plus the scoreboard, clock or radar move). Primitives kept wide are left alone; for stretched bars only the inner end is squeezed (vertices at or beyond the frame edges keep their place).'+
  (' With the 60 Hz patch the game draws 448 lines instead of 512, so every 2D vertex\'s y is also scaled by screen height / 512 (read from %08X), so the PAL layout fits the 448-line screen. Pieces kept wide whose bottom is at the real screen bottom (fades and backgrounds the game sizes from the screen height) are not scaled again.'%((HA[0]<<16)+HA[1]) if NTSC else '')]}
if P1 and CT: DOC['PBL']=['// ---- [UI] Ball pattern backgrounds and menu panels keep their shape ----',
  '// Why:    The strategy and controller settings screens draw a pattern of footballs over a plain blue background; kept wide, the balls became ovals. Menu panels open with an animation that briefly reaches the screen edges, and the menu then keeps a captured picture of that moment as its background.',
  '// Change: The balls stay round, in the 4:3 area; the blue background fills the 16:9 sides. Panel frames sit exactly over the panels.',
  '// How:    Decided by the routine that sent the primitive (its return address, saved at 256(sp)): the ball tiles (%08X) are always squeezed, except tiles drawn beyond the 4:3 screen (x >= 639), which are left off screen, and pictures from the same routine (at least 448 px tall, or at least 256 px wide, at most 128 px tall and away from the side edges: the English title screen and its "PRESS ANY BUTTON" sign) stay wide, while the Konami boot logo keeps its shape; menu panel frames (%08X) and fills (%08X) are always squeezed, also while they open, and never moved like the scoreboard or clock.'%(CT,CPF,CPB)]
if W5: DOC['HALF']=['// ---- [UI] Striped menu background fills the 16:9 screen ----',
  '// Why:    The menu background\'s stripes are drawn as two halves per stripe, split exactly at the screen centre (x 0..320 and 320..640); squeezed, they stopped at the 4:3 edges while the glow behind them filled the screen.',
  '// Change: The stripes fill the 16:9 screen like the rest of the background.',
  '// How:    A primitive that touches a side edge and ends exactly at the centre (x 320) is kept wide.']
HOOKDOC=['// ---- [UI+HUD] Hooks that run the 2D code ----',
  '// How:    %s (packet open) jumps to %08X; %s (packet close) jumps to %08X. Both return to the game after their own work.'%(H2(OPEN_HOOK),lab['OPEN'],H2(CLOSE_HOOK),lab['CLOSE'])]
at={}
for k,v in DOC.items(): at.setdefault(lab[k],[]).append(v)
out=[]
for a,w in code:
    for d in at.get(a,[]): out+=(['']+d if out else d)
    out.append('patch=1,EE,%08X,word,%08X'%(a,w))
out+=['']+HOOKDOC
if SCIS:
    jl=lambda t:'%08X'%((3<<26)|(t>>2))
    out+=['','// ---- [UI] List panel clip rectangles follow the squeeze ----',
      '// Why:    List panels limit drawing to a clip rectangle (the GS SCISSOR register) given in 4:3 screen positions. The text inside is squeezed toward the centre and ran past the rectangle\'s right edge, so it was cut off: the Master League schedule list showed "Fi" instead of "Fixture 1".',
      '// Change: The clip rectangles are squeezed like the panels and text, so the text inside is shown whole. Rectangles that start at the left edge or end at the right edge still reach the screen edges, and the full-screen rectangle is unchanged. With the 60 Hz patch the rectangle is also fitted to the 448 lines, like the panel.',
      '// How:    The three routines that write the rectangle (01598C30, 01598D90, 01598F30) call %08X / %08X just before writing it: x0\' = 0.75 x0 + 80 (0 stays 0), x1\' = 0.75 (x1 + 1) + 80 - 1 rounded up (639 stays 639); when the screen height (%08X) is 448, y0\' = y0 - y0/8 and y1\' = 7 (y1 + 1)/8 - 1 rounded up. The second OR of each routine moves into the new code and is replaced by a nop.'%(lab['SCA'],lab['SCB'],(HA[0]<<16)+HA[1]),
      *['patch=1,EE,%08X,word,%08X'%(x,w) for x,w in sccode],
      'patch=1,EE,01598D10,word,%s //00A62825'%jl(lab['SCA']),'patch=1,EE,01598D18,word,00000000 //00852025',
      'patch=1,EE,01598E40,word,%s //00852025'%jl(lab['SCB']),'patch=1,EE,01598E48,word,00000000 //00832825',
      'patch=1,EE,01599014,word,%s //00852025'%jl(lab['SCB']),'patch=1,EE,0159901C,word,00000000 //00832825']
j=lambda t:'%08X'%((2<<26)|(t>>2))
out.append('patch=1,EE,%08X,word,%s //24020001'%(OPEN_HOOK,j(lab['OPEN'])))
out.append('patch=1,EE,%08X,word,%s //%08X'%(CLOSE_HOOK,j(lab['CLOSE']),0x27BD0000|(SPA&0xFFFF)))
print('\n'.join(out))
print('// cave ends %08X'%(code[-1][0]+4)+(' (clip rectangles %08X-%08X)'%(SCBASE,sccode[-1][0]+4) if SCIS else ''),file=sys.stderr)
assert code[-1][0]+4<=0xFE7FC, 'main cave reaches the camera watcher (000FE7FC)'
