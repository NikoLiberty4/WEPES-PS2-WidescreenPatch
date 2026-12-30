# pdump.py out [start end]: dump EE RAM over PINE with batched read64 (out file is a full 32 MB image, offset = address)
import sys,struct,socket,os
s=socket.socket(socket.AF_UNIX); s.connect(os.path.join(os.environ['TMPDIR'],'pcsx2.sock'))
lo=int(sys.argv[2],16) if len(sys.argv)>2 else 0x100000; hi=int(sys.argv[3],16) if len(sys.argv)>3 else 0x2000000
img=bytearray(0x2000000); N=4096
for a in range(lo,hi,8*N):
    n=min(N,(hi-a)//8); p=b''.join(bytes([3])+struct.pack('<I',a+8*i) for i in range(n))
    s.sendall(struct.pack('<I',len(p)+4)+p)
    h=b''
    while len(h)<4: h+=s.recv(4-len(h))
    m=struct.unpack('<I',h)[0]-4; d=b''
    while len(d)<m: d+=s.recv(m-len(d))
    assert d[0]==0; img[a:a+8*n]=d[1:1+8*n]
open(sys.argv[1],'wb').write(img); print('dumped %X-%X'%(lo,hi))
