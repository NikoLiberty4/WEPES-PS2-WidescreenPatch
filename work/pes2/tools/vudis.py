# vudis.py mem.bin addr count : VU1 micro disassembler (subset)
import sys,struct
def dest(w): return ''.join(c for i,c in enumerate('xyzw') if w>>(24-i)&1)
BC='xyzw'
def upper(w):
    ft=(w>>16)&31; fs=(w>>11)&31; fd=(w>>6)&31; d=dest(w); fl=''.join(f for f,b in (('I',31),('E',30),('M',29),('D',28),('T',27)) if w>>b&1)
    op=w&0x3F; s=''
    if op<0x3C:
        names={0:'addbc',1:'addbc',2:'addbc',3:'addbc',4:'subbc',5:'subbc',6:'subbc',7:'subbc',8:'maddbc',9:'maddbc',10:'maddbc',11:'maddbc',12:'msubbc',13:'msubbc',14:'msubbc',15:'msubbc',16:'maxbc',17:'maxbc',18:'maxbc',19:'maxbc',20:'minibc',21:'minibc',22:'minibc',23:'minibc',24:'mulbc',25:'mulbc',26:'mulbc',27:'mulbc',
               0x1C:'mulq',0x1D:'maxi',0x1E:'muli',0x1F:'minii',0x20:'addq',0x21:'maddq',0x22:'addi',0x23:'maddi',0x24:'subq',0x25:'msubq',0x26:'subi',0x27:'msubi',0x28:'add',0x29:'madd',0x2A:'mul',0x2B:'max',0x2C:'sub',0x2D:'msub',0x2E:'opmsub',0x2F:'mini'}
        n=names.get(op,'?%02X'%op)
        if n.endswith('bc'): n=n[:-2]+BC[op&3]; s=f'{n}.{d} vf{fd},vf{fs},vf{ft}{BC[op&3]}'
        elif n[-1] in 'qi' and n not in('maxi','mini'): s=f'{n}.{d} vf{fd},vf{fs}'
        else: s=f'{n}.{d} vf{fd},vf{fs},vf{ft}'
    else:
        op2=((w>>6)&31)<<2|(w&3)
        n={0:'addaX',4:'subaX',8:'maddaX',12:'msubaX',0x10:'itof0',0x11:'itof4',0x12:'itof12',0x13:'itof15',0x14:'ftoi0',0x15:'ftoi4',0x16:'ftoi12',0x17:'ftoi15',0x18:'mulaX',0x1C:'mulaq',0x1D:'abs',0x1E:'mulai',0x1F:'clip',0x20:'addaq',0x21:'maddaq',0x22:'addai',0x23:'maddai',0x28:'adda',0x29:'madda',0x2A:'mula',0x2E:'opmula',0x2F:'nop'}
        bcbase={0:'adda',4:'suba',8:'madda',12:'msuba',0x18:'mula'}
        b=op2&~3
        if b in bcbase and op2<0x1C: s=f'{bcbase[b]}{BC[op2&3]}.{d} ACC,vf{fs},vf{ft}{BC[op2&3]}'
        elif op2==0x2F: s='nop'
        else: s=f"{n.get(op2,'?u%02X'%op2)}.{d} vf{ft},vf{fs}"
    return s+(' ['+fl+']' if fl else '')
def lower(w):
    if w>>25==0x40:
        op=w&0x3F; ft=(w>>16)&31; fs=(w>>11)&31; fd=(w>>6)&31; d=dest(w)
        if op<0x3C:
            n={0x30:'iadd',0x31:'isub',0x32:'iaddi',0x34:'iand',0x35:'ior'}.get(op,'?l%02X'%op)
            if op==0x32: imm=(w>>6)&31; imm=imm-32 if imm&16 else imm; return f'iaddi vi{ft},vi{fs},{imm}'
            return f'{n} vi{fd},vi{fs},vi{ft}'
        op2=((w>>6)&31)<<2|(w&3)
        n={0x30:'move',0x31:'mr32',0x34:'lqi',0x35:'sqi',0x36:'lqd',0x37:'sqd',0x38:'div',0x39:'sqrt',0x3A:'rsqrt',0x3B:'waitq',0x3C:'mtir',0x3D:'mfir',0x3E:'ilwr',0x3F:'iswr',0x40:'rnext',0x41:'rget',0x6C:'xgkick',0x70:'esadd',0x72:'eleng',0x7B:'waitp',0x0C:'?'}.get(op2,'?L%02X'%op2)
        if op2==0x2F or op2==0x33: return 'nop' if op2==0x33 else '?'
        if op2 in(0x34,0x36): return f'{n}.{d} vf{ft},(vi{fs}{"++" if op2==0x34 else "--"})'
        if op2 in(0x35,0x37): return f'{n}.{d} vf{fs},(vi{ft}{"++" if op2==0x35 else "--"})'
        if op2==0x38: return f'div Q,vf{fs}{BC[(w>>21)&3]},vf{ft}{BC[(w>>23)&3]}'
        if op2==0x6C: return f'xgkick vi{fs}'
        return f'{n}.{d} {ft},{fs}'
    op=w>>25; it=(w>>16)&31; is_=(w>>11)&31; imm11=w&0x7FF; imm11=imm11-0x800 if imm11&0x400 else imm11
    d=dest(w)
    if op==0x00: return f'lq.{d} vf{it},{imm11}(vi{is_})'
    if op==0x01: return f'sq.{d} vf{is_},{imm11}(vi{it})'
    if op==0x04: return f'ilw.{d} vi{it},{imm11}(vi{is_})'
    if op==0x05: return f'isw.{d} vi{it},{imm11}(vi{is_})'
    if op==0x08: imm=(w&0x7FFF); return f'iaddiu vi{it},vi{is_},{imm}'
    if op==0x09: imm=(w&0x7FFF); return f'isubiu vi{it},vi{is_},{imm}'
    if op==0x10: return f'fceq'
    if op==0x20: return f'b {imm11}'
    if op==0x24: return f'jr vi{is_}'
    if op==0x28: return f'ibeq vi{it},vi{is_},{imm11:+}'
    if op==0x29: return f'ibne vi{it},vi{is_},{imm11:+}'
    if op==0x2C: return f'ibltz vi{is_},{imm11:+}'
    if op==0x2D: return f'ibgtz vi{is_},{imm11:+}'
    if op==0x2E: return f'iblez vi{is_},{imm11:+}'
    if op==0x2F: return f'ibgez vi{is_},{imm11:+}'
    if op==0x10>>0: pass
    return '?op%02X %08X'%(op,w)
m=open(sys.argv[1],'rb').read(); a=int(sys.argv[2],16); n=int(sys.argv[3])
for i in range(n):
    lo,up=struct.unpack_from('<II',m,a+8*i)
    l='loi %08X'%lo if (up>>31)&1 else lower(lo)
    print('%03X  %08X %08X  %-36s %s'%(i,up,lo,upper(up),l))
