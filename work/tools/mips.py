# tiny MIPS assembler for pnach caves
R={n:i for i,n in enumerate('zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra'.split())}
def I(op,rs,rt,imm): return (op<<26)|(R[rs]<<21)|(R[rt]<<16)|(imm&0xFFFF)
def Rt(fn,rs,rt,rd,sa=0): return (R[rs]<<21)|(R[rt]<<16)|(R[rd]<<11)|(sa<<6)|fn
def assemble(base,lines):
    labels={};pc=base;out=[]
    for l in lines:
        if l.endswith(':'): labels[l[:-1]]=pc
        else: pc+=4
    pc=base
    for l in lines:
        if l.endswith(':'): continue
        op,*a=l.replace(',',' ').split(); 
        def br(t): return ((labels[t]-(pc+4))>>2)
        def mem(x):
            off,r=x[:-1].split('('); return int(off,0),r
        def simm(x):
            v=int(x,0); assert -0x8000<=v<=0x7FFF,'immediate out of range: '+l; return v
        if op=='nop': w=0
        elif op=='.word': w=int(a[0],16)
        elif op=='addiu': w=I(9,a[1],a[0],simm(a[2]))
        elif op=='li': w=I(9,'zero',a[0],simm(a[1]))
        elif op=='ori': w=I(13,a[1],a[0],int(a[2],0))
        elif op=='andi': w=I(12,a[1],a[0],int(a[2],0))
        elif op=='slti': w=I(10,a[1],a[0],simm(a[2]))
        elif op=='lui': w=I(15,'zero',a[0],int(a[1],0))
        elif op=='lw': o,r=mem(a[1]); w=I(0x23,r,a[0],o)
        elif op=='lhu': o,r=mem(a[1]); w=I(0x25,r,a[0],o)
        elif op=='sw': o,r=mem(a[1]); w=I(0x2B,r,a[0],o)
        elif op=='beq': w=I(4,a[0],a[1],br(a[2]))
        elif op=='bne': w=I(5,a[0],a[1],br(a[2]))
        elif op=='b': w=I(4,'zero','zero',br(a[0]))
        elif op=='addu': w=Rt(0x21,a[1],a[2],a[0])
        elif op=='subu': w=Rt(0x23,a[1],a[2],a[0])
        elif op=='slt': w=Rt(0x2A,a[1],a[2],a[0])
        elif op=='or': w=Rt(0x25,a[1],a[2],a[0])
        elif op=='sltu': w=Rt(0x2B,a[1],a[2],a[0])
        elif op=='and': w=Rt(0x24,a[1],a[2],a[0])
        elif op=='sra': w=Rt(3,'zero',a[1],a[0],int(a[2],0))
        elif op=='movz': w=Rt(0x0A,a[1],a[2],a[0])
        elif op=='sltiu': w=I(11,a[1],a[0],simm(a[2]))
        elif op=='movn': w=Rt(0x0B,a[1],a[2],a[0])
        elif op=='dsll': w=Rt(0x38,'zero',a[1],a[0],int(a[2],0))
        elif op=='dsll32': w=Rt(0x3C,'zero',a[1],a[0],int(a[2],0))
        elif op=='sd': o,r=mem(a[1]); w=I(0x3F,r,a[0],o)
        elif op=='jr': w=Rt(8,a[0],'zero','zero')
        elif op=='sll': w=Rt(0,'zero',a[1],a[0],int(a[2],0))
        elif op=='srl': w=Rt(2,'zero',a[1],a[0],int(a[2],0))
        elif op=='j': w=(2<<26)|((int(a[0],0) if a[0][0].isdigit() else labels[a[0]])>>2&0x3FFFFFF)
        else: raise Exception(op)
        out.append((pc,w)); pc+=4
    return out,labels
