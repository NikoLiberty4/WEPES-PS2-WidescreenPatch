# camwatch.py GAME: PES2-engine camera patch, part 3 (pes2, we6, we6us). The view scale (and with it the TV1-3 zoom-out of
# part 1) is only recomputed when the camera zoom changes; a match can switch to a TV camera without a zoom change (the
# kick-off camera has the same zoom), so the zoom-out was never applied. The per-frame eye-height hook now calls a watcher
# at 000FE800: when "type is 4-6" differs from the last value (flag 000FE7FC), it calls the view-scale setter once (all
# caller-saved registers kept), then continues into the height code at 000FF240.
import sys; sys.path.insert(0,sys.argv[0].rsplit('/',1)[0]); import mips2
G={'pes2':dict(gp=-31140,setter=0x0157BA70,hook=0x01580C00),
   'we6':dict(gp=-31144,setter=0x015ED350,hook=0x015F206C),
   'we6us':dict(gp=-31140,setter=0x0157BA20,hook=0x01580BB0),
   # PES1 family (PES1 engine): camera type byte at +0x50; WE5 has a single TV camera type (4)
   'pes1':dict(always=True,gp=-31064,setter=0x00F326C0,hook=0x00F380C8,to=80),
   'we5fe':dict(always=True,gp=-31064,setter=0x00EF25C0,hook=0x00EF7FEC,to=80),
   'we5':dict(always=True,gp=-31248,setter=0x001B6C50,hook=0x001BC45C,to=80,tvn=1)}[sys.argv[1]]
R=['at','v0','v1','a0','a1','a2','a3','t0','t1','t2','t3','t4','t5','t6','t7','t8','t9']
L=['addiu sp,sp,-240','sw ra,0(sp)']
for k,r in enumerate(R): L+=['.word %08X'%(0xFFA00000|(mips2.R[r]<<16)|(8+8*k))]   # sd r,8+8k(sp)
for k in range(20): L+=['swc1 f%d,%d(sp)'%(k,152+4*k)]
L+=['lw t0,%d(gp)'%G['gp'],'lbu t0,%d(t0)'%G.get('to',60),'addiu t0,t0,-4','sltiu t0,t0,%d'%G.get('tvn',3),'addiu t0,t0,1',
    *(['lui t1,0x10','lw t2,-0x1804(t1)','beq t0,t2,SAME','nop','sw t0,-0x1804(t1)'] if not G.get('always') else
      # PES1 family: while the camera is a TV camera the setter runs every frame (the pause menu resets the view scale
      # without changing the camera type); otherwise once, when the camera stops being a TV camera
      ['lui t1,0x10','lw t2,-0x1804(t1)','sw t0,-0x1804(t1)','li t3,2','beq t0,t3,CALL','nop','beq t0,t2,SAME','nop','CALL:']),
    'jal 0x%08X'%G['setter'],'nop','SAME:']
for k,r in enumerate(R): L+=['.word %08X'%(0xDFA00000|(mips2.R[r]<<16)|(8+8*k))]   # ld r,8+8k(sp)
for k in range(20): L+=['lwc1 f%d,%d(sp)'%(k,152+4*k)]
L+=['lw ra,0(sp)','addiu sp,sp,240','j 0x000FF240','nop']
code,_=mips2.assemble(0xFE800,L)
assert code[-1][0]<0xFF000
for a,w in code: print('patch=1,EE,%08X,word,%08X'%(a,w))
print('patch=1,EE,%08X,word,%08X //0C03FC90'%(G['hook'],(3<<26)|(0xFE800>>2)))
print('%d words, ends %08X'%(len(code),code[-1][0]+4),file=sys.stderr)
