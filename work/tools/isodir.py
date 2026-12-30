# isodir.py iso: list root directory files of an ISO9660 image with LBA, size and sectors to the next file
import sys,struct
f=open(sys.argv[1],'rb'); f.seek(16*2048); pvd=f.read(2048)
root=pvd[156:156+34]; lba=struct.unpack_from('<I',root,2)[0]; size=struct.unpack_from('<I',root,10)[0]
f.seek(lba*2048); d=f.read(size); ents=[]; i=0
while i<len(d):
    n=d[i]
    if n==0: i=(i//2048+1)*2048; continue
    e=d[i:i+n]; l=struct.unpack_from('<I',e,2)[0]; s=struct.unpack_from('<I',e,10)[0]; nm=e[33:33+e[32]].decode('latin1')
    ents.append((l,s,nm)); i+=n
ents.sort()
for k,(l,s,nm) in enumerate(ents):
    nxt=ents[k+1][0] if k+1<len(ents) else None
    print('%8d %10d %-16s free after: %s'%(l,s,nm,'%d bytes'%((nxt-l)*2048-s) if nxt else '-'))
