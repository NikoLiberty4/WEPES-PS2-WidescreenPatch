# genstad5.py mask setter range tableHI: stadium visibility hooks (single-object setter + range setter loop).
# Objects whose bit is set in mask may still be hidden by the game; every other stadium object stays visible.
import sys; sys.path.insert(0,sys.argv[0].rsplit('/',1)[0]); import mips2
mask=int(sys.argv[1],0); setter=int(sys.argv[2],16); rng=int(sys.argv[3],16); thi=int(sys.argv[4],16)
SRLV=lambda rs,rt,rd:(rs<<21)|(rt<<16)|(rd<<11)|6
# single setter: object index in a0
S=['lui t6,0x%X'%(mask>>16),'ori t6,t6,0x%X'%(mask&0xFFFF),'nop','andi t6,t6,1','sltiu t6,t6,1','or a1,a1,t6','lui at,0x%X'%thi,'j 0x%X'%(setter+8),'sll v1,a0,1']
# range setter loop: a0 = object index * 96, store a2 -> 81(v1); index = ((a0>>5)*171)>>9
R=['lui t6,0x%X'%(mask>>16),'ori t6,t6,0x%X'%(mask&0xFFFF),'srl t7,a0,5','sll t8,t7,7','sll t9,t7,5','addu t8,t8,t9','sll t9,t7,3','addu t8,t8,t9','sll t9,t7,1','addu t8,t8,t9','addu t8,t8,t7','srl t8,t8,9',
   'nop','andi t6,t6,1','sltiu t6,t6,1','or t6,t6,a2','sb t6,81(v1)','addiu a0,a0,96','bne a1,zero,BACK','nop','jr ra','nop','BACK:','j 0x%X'%(rng+0x10),'nop']
o1,_=mips2.assemble(0xFF100,S); o1=[(a,SRLV(4,14,14) if i==2 else w) for i,(a,w) in enumerate(o1)]
o2,_=mips2.assemble(0xFF140,R); o2=[(a,SRLV(24,14,14) if i==12 else w) for i,(a,w) in enumerate(o2)]
print('SETTER %08X %08X'%(setter,(2<<26)|(0xFF100>>2)))
print('SETTER %08X 00000000'%(setter+4))
print('RANGE %08X %08X'%(rng+0x1C,(2<<26)|(0xFF140>>2)))
print('RANGE %08X 00641821'%(rng+0x20))
for a,w in o1+o2: print('CAVE %08X %08X'%(a,w))
