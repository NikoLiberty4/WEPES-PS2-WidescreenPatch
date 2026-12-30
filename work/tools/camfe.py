# camfe.py: WE6 Final Evolution (SLPM-62268) Broadcasting camera patch lines (TV1 = type 4, TV2/TV3 = 5/6; type byte =
# camera object +0x3C, camera object = [gp-32684]). WE6FE (early PES3/WE7 engine) turns the camera zoom (+0x48) into a
# focal length (zoom * -2750) and passes it to the setter 013108E0; the hook at 000FF200 divides it by 1.31 for types 4-6
# (31% wider view). Height: the view builder 01229B60 reads the eye height (cam +4) at
# 01229B74; the hook at 000FF240 multiplies it by 1.25 for types 4-6 (25% higher). Aim: the view builder reads the aim
# height (cam +0x10, -288) at 01229B88; the hook at 000FF280 adds 160 for types 4-6 (-128, as in PES3; 2026-12-06).
import sys; sys.path.insert(0,sys.argv[0].rsplit('/',1)[0]); import mips2
F=['lw t0,-32684(gp)','lbu t0,60(t0)','addiu t0,t0,-4','sltiu t0,t0,3','beq t0,zero,RET','nop',
   'lui t0,0x3F43','ori t0,t0,0x6B7B','mtc1 t0,f1','.word 46016302',   # mul.s f12,f12,f1
   'RET:','lui at,0x0177','j 0x013108E8','nop']
H=['lwc1 f13,4(s0)','lbu t0,60(s0)','addiu t0,t0,-4','sltiu t0,t0,3','beq t0,zero,RET2','nop',
   'lui t0,0x3FA0','ori t0,t0,0x0000','mtc1 t0,f1','.word 46016B42',   # mul.s f13,f13,f1
   'RET2:','jr ra','nop']
A=['lwc1 f13,16(s0)','lbu t0,60(s0)','addiu t0,t0,-4','sltiu t0,t0,3','beq t0,zero,RET3','nop',
   'lui t0,0x4320','ori t0,t0,0x0000','mtc1 t0,f1','add.s f13,f13,f1',   # +160.0
   'RET3:','jr ra','nop']
out=[]
for base,L in ((0xFF200,F),(0xFF240,H),(0xFF280,A)):
    code,_=mips2.assemble(base,L); out+=['patch=1,EE,%08X,word,%08X'%(a,w) for a,w in code]
out.append('patch=1,EE,013108E0,word,%08X //3C010177 (j 000FF200)'%((2<<26)|(0xFF200>>2)))
out.append('patch=1,EE,01229B74,word,%08X //C60D0004 (jal 000FF240)'%((3<<26)|(0xFF240>>2)))
out.append('patch=1,EE,01229B88,word,%08X //C60D0010 (jal 000FF280)'%((3<<26)|(0xFF280>>2)))
print('\n'.join(out))
