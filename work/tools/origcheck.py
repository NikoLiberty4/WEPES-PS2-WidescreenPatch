# origcheck.py target.elf pnach...: every "//original" comment of a word/short write inside the ELF must equal the ELF's
# word there (the first write to each address; later writes show the earlier written value)
import sys,struct,re
d=open(sys.argv[1],'rb').read(); m=bytearray(32<<20); lo,hi=1<<30,0
phoff=struct.unpack_from('<I',d,0x1C)[0]; n=struct.unpack_from('<H',d,0x2C)[0]
for i in range(n):
    t,off,va,pa,fs,ms=struct.unpack_from('<6I',d,phoff+i*32)
    if t==1 and fs: m[va:va+fs]=d[off:off+fs]; lo=min(lo,va); hi=max(hi,va+fs)
bad=0; cnt=0
for p in sys.argv[2:]:
    seen={}
    for k,l in enumerate(open(p),1):
        x=re.match(r'patch=(\d),EE,([0-9A-F]{8}),(word|short),([0-9A-F]+) //([0-9A-F]+)',l)
        if not x: continue
        a=int(x[2],16)&0x01FFFFFF
        if not lo<=a<hi: continue
        if (x[1],a) in seen: seen[(x[1],a)]=x[4]; continue
        seen[(x[1],a)]=x[4]; cnt+=1
        v=struct.unpack_from('<I' if x[3]=='word' else '<H',m,a)[0]
        if v!=int(x[5],16): bad+=1; print('%s:%d %08X comment %s, ELF %0*X'%(p.split('/')[-1],k,a,x[5],8 if x[3]=='word' else 4,v))
print('checked %d originals: %s'%(cnt,'OK' if not bad else '%d wrong'%bad))
