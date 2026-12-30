# mkiso.py out.iso VOLNAME file1 [file2 ...]: minimal ISO9660 (level 1, root dir only, names NAME.EXT;1)
import sys,struct,os,time
out,vol,files=sys.argv[1],sys.argv[2],sys.argv[3:]
S=2048
def both16(x): return struct.pack('<H',x)+struct.pack('>H',x)
def both32(x): return struct.pack('<I',x)+struct.pack('>I',x)
t=time.gmtime(); dt=bytes([t.tm_year-1900,t.tm_mon,t.tm_mday,t.tm_hour,t.tm_min,t.tm_sec,0])
def rec(name,lba,size,flags):
    nl=len(name); l=33+nl+(1-nl%2)
    r=bytes([l,0])+both32(lba)+both32(size)+dt+bytes([flags,0,0])+both16(1)+bytes([nl])+name
    return r+b'\0'*(l-len(r))
# layout: 16 system area, 16 PVD, 17 terminator, 18 L path table, 19 M path table, 20 root dir, 21.. files
data=[(os.path.basename(f).upper().encode()+b';1',open(f,'rb').read()) for f in files]
data.sort(key=lambda x:x[0])
lba=21; ents=[]
for n,b in data: ents.append((n,lba,len(b))); lba+=(len(b)+S-1)//S
total=lba
root=rec(b'\0',20,S,2)+rec(b'\1',20,S,2)+b''.join(rec(n,l,s,0) for n,l,s in ents); assert len(root)<=S
pt_l=bytes([1,0])+struct.pack('<I',20)+struct.pack('<H',1)+b'\0\0'
pt_m=bytes([1,0])+struct.pack('>I',20)+struct.pack('>H',1)+b'\0\0'
def strp(s,n): return s.encode().ljust(n,b' ')
ld=(time.strftime('%Y%m%d%H%M%S',t)+'00').encode()+b'\0'
pvd=(bytes([1])+b'CD001'+bytes([1,0])+strp('PLAYSTATION',32)+strp(vol,32)+b'\0'*8+both32(total)+b'\0'*32+both16(1)+both16(1)+both16(S)
     +both32(len(pt_l))+struct.pack('<I',18)+struct.pack('<I',0)+struct.pack('>I',19)+struct.pack('>I',0)+rec(b'\0',20,S,2)
     +strp('',128)*4+strp('',37)*3+ld*2+b'0'*16+b'\0'+ld[:0]+b'\0'*0)
pvd=bytearray(pvd.ljust(S,b'\0'))
# fixed offsets for dates and file structure version (in case of drift)
pvd[813:830]=ld; pvd[830:847]=ld; pvd[847:864]=b'0'*16+b'\0'; pvd[864:881]=b'0'*16+b'\0'; pvd[881]=1
img=bytearray(S*16)+pvd+(bytes([255])+b'CD001'+bytes([1])).ljust(S,b'\0')+pt_l.ljust(S,b'\0')+pt_m.ljust(S,b'\0')+root.ljust(S,b'\0')
for n,b in data: img+=b+b'\0'*((-len(b))%S)
assert len(img)==total*S
open(out,'wb').write(img); print(out,total,'sectors',[n for n,_,_ in ents])
