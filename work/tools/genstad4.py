# genstad4.py mask setter tableHI tableLO: stadium setter hook; objects whose bit is set in mask may still be hidden by the game
import sys; sys.path.insert(0,sys.argv[0].rsplit('/',1)[0]); import mips2
mask=int(sys.argv[1],0); setter=int(sys.argv[2],16); thi=int(sys.argv[3],16); tlo=int(sys.argv[4],16)
L=['lui t6,0x%X'%(mask>>16),'ori t6,t6,0x%X'%(mask&0xFFFF),'nop','andi t6,t6,1','sltiu t6,t6,1','or a1,a1,t6',
   'lui at,0x%X'%thi,'j 0x%X'%(setter+8),'sll v1,a0,1']
out,lab=mips2.assemble(0xFF100,L)
print('patch=1,EE,%08X,word,%08X //3C01%04X (j 000FF100)'%(setter,(2<<26)|(0xFF100>>2),thi))
print('patch=1,EE,%08X,word,00000000 //00041840'%(setter+4))
out=[(a,0x008E7006 if i==2 else w) for i,(a,w) in enumerate(out)]   # srlv t6,t6,a0
for a,w in out: print('patch=1,EE,%08X,word,%08X //00000000'%(a,w))
