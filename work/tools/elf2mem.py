# elf2mem.py elf out: lay the ELF's loadable bytes into a 32 MB EE memory image
import sys,struct
d=open(sys.argv[1],'rb').read(); m=bytearray(32<<20)
phoff=struct.unpack_from('<I',d,0x1C)[0]; n=struct.unpack_from('<H',d,0x2C)[0]
for i in range(n):
    t,off,va,pa,fs,ms=struct.unpack_from('<6I',d,phoff+i*32)
    if t==1 and fs: m[va:va+fs]=d[off:off+fs]
open(sys.argv[2],'wb').write(m)
