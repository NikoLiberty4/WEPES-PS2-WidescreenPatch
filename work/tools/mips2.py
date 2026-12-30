# mips2.py: mips.py plus jal/lbu/sb/ld/lw-family and COP1 (lwc1 swc1 mtc1 add.s sub.s mul.s div.s sqrt.s)
import mips
from mips import R,I,Rt
def F(x): return int(x[1:])
def assemble(base,lines):
    labels={};pc=base;out=[]
    for l in lines:
        if l.endswith(':'): labels[l[:-1]]=pc
        else: pc+=4
    pc=base
    for l in lines:
        if l.endswith(':'): continue
        op,*a=l.replace(',',' ').split()
        mem=lambda x:(int(x[:-1].split('(')[0],0),x[:-1].split('(')[1])
        tgt=lambda t: int(t,16) if t[0].isdigit() else labels[t]
        cop=lambda fn,fd,fs,ft:(0x11<<26)|(0x10<<21)|(ft<<16)|(fs<<11)|(fd<<6)|fn
        if op=='jal': w=(3<<26)|((tgt(a[0])>>2)&0x3FFFFFF)
        elif op=='lbu': o,r=mem(a[1]); w=I(0x24,r,a[0],o)
        elif op=='sb': o,r=mem(a[1]); w=I(0x28,r,a[0],o)
        elif op=='ld': o,r=mem(a[1]); w=I(0x37,r,a[0],o)
        elif op=='lq': o,r=mem(a[1]); w=I(0x1E,r,a[0],o)
        elif op=='sq': o,r=mem(a[1]); w=I(0x1F,r,a[0],o)
        elif op=='lwc1': o,r=mem(a[1]); w=(0x31<<26)|(R[r]<<21)|(F(a[0])<<16)|(o&0xFFFF)
        elif op=='swc1': o,r=mem(a[1]); w=(0x39<<26)|(R[r]<<21)|(F(a[0])<<16)|(o&0xFFFF)
        elif op=='mtc1': w=0x44800000|(R[a[0]]<<16)|(F(a[1])<<11)
        elif op in('add.s','sub.s','mul.s','div.s'): w=cop({'add.s':0,'sub.s':1,'mul.s':2,'div.s':3}[op],F(a[0]),F(a[1]),F(a[2]))
        elif op=='sqrt.s': w=cop(4,F(a[0]),0,F(a[1]))
        elif op=='mov.s': w=cop(6,F(a[0]),F(a[1]),0)
        elif op=='c.lt.s': w=cop(0x34,0,F(a[0]),F(a[1]))
        elif op in('bc1t','bc1f'): w=(0x45010000 if op=='bc1t' else 0x45000000)|(((labels[a[0]]-(pc+4))>>2)&0xFFFF)
        else:
            o,_=mips.assemble(pc,[l] if op not in('b','beq','bne') else []) if op not in('b','beq','bne') else (None,None)
            if o is None:
                br=lambda t:((tgt(t)-(pc+4))>>2)
                w={'b':lambda:I(4,'zero','zero',br(a[0])),'beq':lambda:I(4,a[0],a[1],br(a[2])),'bne':lambda:I(5,a[0],a[1],br(a[2]))}[op]()
            else: w=o[0][1]
        out.append((pc,w)); pc+=4
    return out,labels
