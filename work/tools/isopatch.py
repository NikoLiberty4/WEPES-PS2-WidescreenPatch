# isopatch.py in.iso out.iso FILE newfile: copy a PS2 ISO9660 image, replacing a root-directory file (the game ELF).
# The file keeps its LBA. If it grows past its sectors, the files that follow it up to the end of the image (normally
# only SYSTEM.CNF) are moved to the free sectors at the end of the volume; their directory records (LBA, size, both
# byte orders) are updated. Only the root directory is searched (PS2 game ELFs and SYSTEM.CNF live there).
import sys,struct,shutil,os
src,dst,name,newf=sys.argv[1:5]
new=open(newf,'rb').read()
S=2048
shutil.copyfile(src,dst)
f=open(dst,'r+b')
f.seek(16*S); pvd=bytearray(f.read(S)); assert pvd[1:6]==b'CD001'
vol=struct.unpack_from('<I',pvd,80)[0]
# any supplementary (Joliet) descriptor would also need updating: refuse
k=17
while True:
    f.seek(k*S); vd=f.read(S)
    if vd[0]==255: break
    if vd[0]==2: raise SystemExit('Joliet/supplementary descriptor present: not supported')
    k+=1
root=pvd[156:190]; rl=struct.unpack_from('<I',root,2)[0]; rs=struct.unpack_from('<I',root,10)[0]
f.seek(rl*S); dirb=bytearray(f.read(rs))
recs=[]; i=0
while i<len(dirb):
    n=dirb[i]
    if n==0: i=(i//S+1)*S; continue
    nm=dirb[i+33:i+33+dirb[i+32]].decode('latin1').split(';')[0]
    recs.append([i,nm,struct.unpack_from('<I',dirb,i+2)[0],struct.unpack_from('<I',dirb,i+10)[0]]); i+=n
byname={r[1]:r for r in recs}
if name not in byname: raise SystemExit(name+' not in root directory')
r=byname[name]; lba=r[2]
others=sorted([x for x in recs if x[2]>lba and x[1] not in ('\0','\1') and x[3]>0],key=lambda x:x[2])
limit=others[0][2] if others else vol
need=(len(new)+S-1)//S
if lba+need>limit:
    # move the following files to the end of the volume
    total=sum((x[3]+S-1)//S for x in others)
    nl=lba+need
    if nl+total>vol:
        # grow the volume by the missing sectors (volume space size in the PVD, both byte orders)
        add=nl+total-vol; vol+=add
        struct.pack_into('<I',pvd,80,vol); struct.pack_into('>I',pvd,84,vol); f.seek(16*S); f.write(pvd)
        f.seek(0,2); f.write(b'\0'*(vol*S-f.tell()))
        print('volume grown by %d sector(s) to %d'%(add,vol))
    blobs=[]
    for x in others:
        f.seek(x[2]*S); blobs.append(f.read(x[3]))
    for x,b in zip(others,blobs):
        f.seek(nl*S); f.write(b.ljust(((len(b)+S-1)//S)*S,b'\0'))
        struct.pack_into('<I',dirb,x[0]+2,nl); struct.pack_into('>I',dirb,x[0]+6,nl)
        print('moved %s: LBA %d -> %d'%(x[1],x[2],nl)); nl+=(len(b)+S-1)//S
f.seek(lba*S); f.write(new.ljust(need*S,b'\0'))
struct.pack_into('<I',dirb,r[0]+10,len(new)); struct.pack_into('>I',dirb,r[0]+14,len(new))
f.seek(rl*S); f.write(dirb)
f.close()
print('%s: %d bytes at LBA %d (%d sectors) -> %s'%(name,len(new),lba,need,dst))
