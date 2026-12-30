# cam2.py: PES2 (SLES-51114) Broadcasting camera patch lines (TV1 = type 4, TV2/TV3 = 5/6; type byte = [gp-31140]+0x3C)
# PES2 sets the view scale (bigger = wider) to 0.7 + zoom (zoom = camera +0x48) in 0157BA70 and 0157BBC0.
# The cave at 000FF200 multiplies it by 1.31 for types 4-6 (31% wider).
import sys,struct; sys.path.insert(0,sys.argv[0].rsplit('/',1)[0]); import mips2
ZF=float(sys.argv[1]) if len(sys.argv)>1 else 1.31   # view-scale factor for TV1-3 (bigger = wider); x1.5 was tried on 2026-12-03 and reverted (NikoLiberty4)
ZB=struct.unpack('<I',struct.pack('<f',ZF))[0]
CAVE=0xFF200
L=['add.s f1,f2,f1','lbu t0,60(v1)','addiu t0,t0,-4','sltiu t0,t0,3','beq t0,zero,RET','nop',
   'lui t0,0x%04X'%(ZB>>16),'ori t0,t0,0x%04X'%(ZB&0xFFFF),'mtc1 t0,f4','mul.s f1,f1,f4',
   'RET:','jr ra','nop']
code,lab=mips2.assemble(CAVE,L)
out=['patch=1,EE,%08X,word,%08X'%(a,w) for a,w in code]
jal='%08X'%((3<<26)|(CAVE>>2))
# 0157BA70: lwc1 f1,72(v1) / add.s / swc1 f1,24(sp) / lwc1 / add.s / div.s f0,f1,f0 / nop / nop / jal 0152B090
for a,w,o in ((0x0157BAA4,jal,'46011040'),(0x0157BAA8,'00000000','E7A10018'),(0x0157BAAC,'E7A10018','C4610048'),
              (0x0157BAB0,'46000803','46011040'),(0x0157BAB4,'00000000','46000803'),
              # 0157BBC0: f1 = [cam+0x48] already loaded at 0157BBF4, v1 = cam
              (0x0157BC1C,jal,'46011040'),(0x0157BC20,'00000000','E7A10018'),(0x0157BC24,'E7A10018','C4C10000'),
              (0x0157BC28,'46000803','46011040'),(0x0157BC2C,'00000000','46000803')):
    out.append('patch=1,EE,%08X,word,%s //%s'%(a,w,o))
# Height: the view builder 01580BB0 reads the camera eye from [gp-31140] +0/+4/+8 (y = height, -4096 for TV1 in live play)
# once; its load of the eye height (01580C00) now calls 000FF240, which loads it and multiplies it by 1.25 for types 4-6
# (25% higher). The camera object itself is left alone (the game eases the eye towards its target each frame).
H=0xFF240
L2=['lwc1 f5,4(a0)','lw t0,-31140(gp)','lbu t0,60(t0)','addiu t0,t0,-4','sltiu t0,t0,3','beq t0,zero,RET2','nop',
    'lui t0,0x3FA0','ori t0,t0,0x0000','mtc1 t0,f7','mul.s f5,f5,f7',
    'RET2:','jr ra','nop']
code2,_=mips2.assemble(H,L2)
out+=['patch=1,EE,%08X,word,%08X'%(a,w) for a,w in code2]
out.append('patch=1,EE,01580C00,word,%08X //C4850004'%((3<<26)|(H>>2)))
# part 3 (zoom-out after a switch to a TV camera): tools/camwatch.py
print('\n'.join(out))
