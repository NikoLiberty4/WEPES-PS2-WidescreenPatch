# mdis.py mem.bin start end : quick R5900 disassembler (common ops)
import sys,struct
RN='zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra'.split()
def d(pc,w):
    op=w>>26; rs=(w>>21)&31; rt=(w>>16)&31; rd=(w>>11)&31; sa=(w>>6)&31; fn=w&63
    imm=w&0xFFFF; simm=imm-0x10000 if imm&0x8000 else imm; r=RN
    bt=lambda: '%08X'%(pc+4+(simm<<2))
    if w==0: return 'nop'
    if op==0:
        n={0x21:'addu',0x23:'subu',0x24:'and',0x25:'or',0x2A:'slt',0x2B:'sltu',0x2D:'daddu',0x27:'nor',0x26:'xor',0x18:'mult',0x1A:'div'}.get(fn)
        if n: return f'{n} {r[rd]},{r[rs]},{r[rt]}'
        if fn in(0,2,3,0x38,0x3A,0x3B,0x3C,0x3E,0x3F): return f"{ {0:'sll',2:'srl',3:'sra',0x38:'dsll',0x3A:'dsrl',0x3B:'dsra',0x3C:'dsll32',0x3E:'dsrl32',0x3F:'dsra32'}[fn]} {r[rd]},{r[rt]},{sa}"
        if fn==8: return f'jr {r[rs]}'
        if fn==9: return f'jalr {r[rd]},{r[rs]}'
        if fn==0x12: return f'mflo {r[rd]}'
        if fn==0xA: return f'movz {r[rd]},{r[rs]},{r[rt]}'
        if fn==0xB: return f'movn {r[rd]},{r[rs]},{r[rt]}'
        return f'special {w:08X}'
    if op in(2,3): return ('j ' if op==2 else 'jal ')+'%08X'%((w&0x3FFFFFF)<<2)
    if op==1: return f"{ {0:'bltz',1:'bgez',2:'bltzl',3:'bgezl'}.get(rt,'regimm')} {r[rs]},{bt()}"
    bn={4:'beq',5:'bne',20:'beql',21:'bnel'}
    if op in bn: return f'{bn[op]} {r[rs]},{r[rt]},{bt()}'
    if op in(6,7,22,23): return f"{ {6:'blez',7:'bgtz',22:'blezl',23:'bgtzl'}[op]} {r[rs]},{bt()}"
    im={8:'addi',9:'addiu',10:'slti',11:'sltiu',12:'andi',13:'ori',14:'xori',24:'daddi',25:'daddiu'}
    if op in im: return f'{im[op]} {r[rt]},{r[rs]},{simm if op not in(12,13,14) else hex(imm)}'
    if op==15: return f'lui {r[rt]},0x{imm:04X}'
    ls={32:'lb',33:'lh',35:'lw',36:'lbu',37:'lhu',39:'lwu',40:'sb',41:'sh',43:'sw',55:'ld',63:'sd',30:'lq',31:'sq',49:'lwc1',57:'swc1'}
    if op in ls:
        t=('f%d'%rt) if op in(49,57) else r[rt]; return f'{ls[op]} {t},{simm}({r[rs]})'
    if op==17:
        ft,fs,fd=rt,rd,sa
        if rs==16:
            n={0:'add.s',1:'sub.s',2:'mul.s',3:'div.s',6:'mov.s',7:'neg.s',0x18:'adda.s',0x1C:'madd.s',0x34:'c.lt.s',0x36:'c.le.s',0x32:'c.eq.s',0x24:'cvt.w.s',5:'abs.s',4:'sqrt.s'}.get(fn,'cop1.s?%x'%fn)
            return f'{n} f{fd},f{fs},f{ft}'
        if rs==4: return f'mtc1 {r[rt]},f{fs}'
        if rs==0: return f'mfc1 {r[rt]},f{fs}'
        if rs==20: return f'cvt.s.w f{fd},f{fs}'
        if rs==8: return f"{ {0:'bc1f',1:'bc1t',2:'bc1fl',3:'bc1tl'}.get(rt,'bc1?')} {bt()}"
    return f'?? {w:08X}'
if __name__=='__main__':
    m=open(sys.argv[1],'rb').read(); a=int(sys.argv[2],16); e=int(sys.argv[3],16)
    while a<e:
        w=struct.unpack_from('<I',m,a)[0]; print('%08X %08X  %s'%(a,w,d(a,w))); a+=4
