# cam6.py: WE6 (SLPM-62159) Broadcasting camera patch lines, port of cam2.py (PES2). Camera object = [gp-31144], type byte
# +0x3C (4 TV1, 5/6 TV2/TV3). View scale = 0.7 + zoom (+0x48) in 015ED350 and 015ED4A0 (PES2 0157BA70 / 0157BBC0); both
# call 000FF200, which multiplies it by 1.31 for types 4-6. Height: the view builder 015F2040 loads the eye height at
# 015F206C; that load calls 000FF240, which multiplies it by 1.25 for types 4-6.
import sys; sys.path.insert(0,sys.argv[0].rsplit('/',1)[0]); import mips2
L=['add.s f1,f2,f1','lbu t0,60(v1)','addiu t0,t0,-4','sltiu t0,t0,3','beq t0,zero,RET','nop',
   'lui t0,0x3FA7','ori t0,t0,0xAE14','mtc1 t0,f4','mul.s f1,f1,f4','RET:','jr ra','nop']
H=['lwc1 f0,4(a0)','lw t0,-31144(gp)','lbu t0,60(t0)','addiu t0,t0,-4','sltiu t0,t0,3','beq t0,zero,RET2','nop',
   'lui t0,0x3FA0','ori t0,t0,0x0000','mtc1 t0,f7','.word 46070002','RET2:','jr ra','nop']   # mul.s f0,f0,f7
out=[]
for base,X in ((0xFF200,L),(0xFF240,H)):
    code,_=mips2.assemble(base,X); out+=['patch=1,EE,%08X,word,%08X'%(a,w) for a,w in code]
jal=lambda t:'%08X'%((3<<26)|(t>>2))
# 015ED350: lwc1 f1,72(v1) / add.s / swc1 f1,24(sp) / lwc1 / add.s / div.s f0,f1,f0 (same layout as PES2)
out+=['patch=1,EE,015ED384,word,%s //46011040'%jal(0xFF200),'patch=1,EE,015ED388,word,00000000 //E7A10018',
      'patch=1,EE,015ED38C,word,E7A10018 //C4610048','patch=1,EE,015ED390,word,46000803 //46011040',
      'patch=1,EE,015ED394,word,00000000 //46000803']
# 015ED4A0 (reordered): x = f2 + [a2] at 015ED4E8 is scaled; the second sum (015ED4FC load, 015ED508 add) is removed so
# y = scaled x / (4/3), as in PES2
out+=['patch=1,EE,015ED4E8,word,%s //46011040'%jal(0xFF200),'patch=1,EE,015ED4FC,word,00000000 //C4C10000',
      'patch=1,EE,015ED508,word,00000000 //46011040']
out.append('patch=1,EE,015F206C,word,%s //C4800004'%jal(0xFF240))
# part 3 (zoom-out after a switch to a TV camera): tools/camwatch.py
print('\n'.join(out))
