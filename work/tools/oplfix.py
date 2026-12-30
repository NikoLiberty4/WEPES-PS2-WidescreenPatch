# oplfix.py in.elf out.elf: make an OPL build that launches games in ARMSX2/PCSX2.
# PCSX2's IOP HLE (IopBios.cpp open_HLE) intercepts every "host<digits>:" open, so OPL's imgdrv device "host0:"
# (the IOPRP image handed to UDNL in ee_core ResetIopSpecial) can't be opened and game launch hangs (purple debug colour,
# log "file 'host0:' can't open"). This unpacks the ps2-packer LZMA ELF, renames the device to "imgd" (same length;
# "host0:" in ee_core -> "imgd0:", imgdrv name "host" -> "imgd") and writes an uncompressed ELF.
import sys,struct,lzma
src,dst=sys.argv[1:3]
d=open(src,'rb').read()
ph=struct.unpack_from('<I',d,0x1C)[0]; t,off,va,pa,fs,ms,fl,al=struct.unpack_from('<8I',d,ph)
seg=d[off:off+fs]
entry,nsec,usize,_,vaddr,zsize=struct.unpack_from('<6I',seg,0); assert nsec==1 and seg[24]==0x5D,'unexpected packer header'
u=bytearray(lzma.LZMADecompressor(lzma.FORMAT_ALONE).decompress(seg[24:29]+struct.pack('<Q',usize)+seg[29:]))
assert len(u)==usize
def rep(old,new,ctx):
    i=[k for k in range(len(u)) if u[k:k+len(ctx)]==ctx]; assert len(i)==1,(old,len(i))
    k=i[0]+ctx.index(old); u[k:k+len(old)]=new; print('%08X: %r -> %r'%(vaddr+k,old,new))
rep(b'host0:\0',b'imgd0:\0',b'Browser\0host0:\0')
rep(b'host\0',b'imgd\0',b'\0host\0\0\0\0\0\0\0\0\0\0\0\0imgdrv')
O=0x1000
hdr=bytearray(d[:0x34]); struct.pack_into('<I',hdr,0x18,entry); struct.pack_into('<I',hdr,0x1C,0x34); struct.pack_into('<I',hdr,0x20,0)
struct.pack_into('<HHH',hdr,0x2C,1,0,0)
out=hdr+struct.pack('<8I',1,O,vaddr,vaddr,usize,usize,7,0x10)
out=out.ljust(O,b'\0')+u
open(dst,'wb').write(out); print('%s: entry %08X, %X bytes at %08X'%(dst,entry,usize,vaddr))
