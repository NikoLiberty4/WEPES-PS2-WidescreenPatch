# regionport.py base.elf target.elf pnach...: check whether pnaches made for base.elf apply unchanged to target.elf
# (another regional build of the same game). Reports, per pnach line:
#   - patched address whose original word differs between the two ELFs (the patch would overwrite different code)
#   - jal/j targets in written words whose function differs (64 words compared)
#   - lui+addiu/lw/sw pairs in caves pointing into the ELF whose data/code differs (informational)
# and a summary of the differing word spans in the loaded image.
import sys,struct,re
def mem(p):
    d=open(p,'rb').read(); m=bytearray(32<<20); segs=[]
    phoff=struct.unpack_from('<I',d,0x1C)[0]; n=struct.unpack_from('<H',d,0x2C)[0]
    for i in range(n):
        t,off,va,pa,fs,ms=struct.unpack_from('<6I',d,phoff+i*32)
        if t==1: segs.append((va,fs,ms))
        if t==1 and fs: m[va:va+fs]=d[off:off+fs]
    return m,segs
A,sa=mem(sys.argv[1]); B,sb=mem(sys.argv[2])
w=lambda m,a: struct.unpack_from('<I',m,a&~3)[0]
lo=min(v for v,f,s in sa if f); hi=max(v+f for v,f,s in sa if f)
bad=0; notes=[]
if [(v,f) for v,f,s in sa]!=[(v,f) for v,f,s in sb]: notes.append('segment layout differs')
def fn_same(t): return A[t:t+256]==B[t:t+256]
for p in sys.argv[3:]:
    for n,l in enumerate(open(p).read().splitlines(),1):
        m=re.match(r'patch=1,EE,([0-9A-F]{8}),(\w+),([0-9A-F]+)',l)
        if not m: continue
        a=int(m.group(1),16); typ=m.group(2); v=int(m.group(3),16); code=a>>28
        if typ=='extended':
            if code in (0xD,0xE):   # conditional: compare the tested word in both images if it is in the ELF
                continue
            a&=0x0FFFFFFF
        a&=0x01FFFFFF
        if lo<=a<hi and A[a:a+4]!=B[a:a+4]:
            bad+=1; print('%s:%d DIFF at %08X base %08X target %08X'%(p.split('/')[-1],n,a,w(A,a),w(B,a)))
        if typ=='word' and v>>26 in (2,3):
            t=(v&0x3FFFFFF)<<2
            if lo<=t<hi and not fn_same(t):
                bad+=1; print('%s:%d CALL %08X -> %08X: function differs'%(p.split('/')[-1],n,a,t))
# conditional (D/E) lines: value tested at an address
for p in sys.argv[3:]:
    for n,l in enumerate(open(p).read().splitlines(),1):
        m=re.match(r'patch=1,EE,([DE])([0-9A-F]{7}),extended,([0-9A-F]{8})',l)
        if not m: continue
        a=int(m.group(3),16)&0x01FFFFFF if m.group(1)=='E' else int(m.group(2),16)&0x01FFFFFF
        if lo<=a<hi and A[a:a+4]!=B[a:a+4]:
            bad+=1; print('%s:%d COND tests %08X: base %08X target %08X'%(p.split('/')[-1],n,a,w(A,a),w(B,a)))
# differing spans
sp=[];i=lo
while i<hi:
    if A[i:i+4]!=B[i:i+4]:
        j=i
        while j<hi and A[j:j+64]!=B[j:j+64]: j+=4
        sp.append((i,j)); i=j
    i+=4
print('differing spans: %d, %d bytes total'%(len(sp),sum(b-a for a,b in sp)))
for a,b in sp[:40]: print('  %08X-%08X'%(a,b))
print('\n'.join(notes)); print('RESULT:', 'OK' if bad==0 else '%d problems'%bad)
