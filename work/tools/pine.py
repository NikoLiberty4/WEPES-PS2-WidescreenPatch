# minimal PINE client: pine.py cmd args
import socket,struct,sys,os,glob
def conn():
    s=socket.socket(socket.AF_UNIX); s.connect(os.path.join(os.environ['TMPDIR'],'pcsx2.sock')); return s
def tx(s,payload):
    s.sendall(struct.pack('<I',len(payload)+4)+payload)
    h=b''
    while len(h)<4: h+=s.recv(4-len(h))
    n=struct.unpack('<I',h)[0]-4; d=b''
    while len(d)<n: d+=s.recv(n-len(d))
    if d[0]!=0: raise Exception('PINE fail')
    return d[1:]
def r32(s,a): return struct.unpack('<I',tx(s,bytes([2])+struct.pack('<I',a)))[0]
def w32(s,a,v): tx(s,bytes([6])+struct.pack("<II",a,v))
def status(s): return struct.unpack('<I',tx(s,bytes([0x0F])))[0]
def save(s,slot): tx(s,bytes([0x09,slot]))
def load(s,slot): tx(s,bytes([0x0A,slot]))
if __name__=='__main__':
    s=conn(); c=sys.argv[1]
    if c=='status': print(status(s))
    elif c=='load': load(s,int(sys.argv[2]))
    elif c=='save': save(s,int(sys.argv[2]))
    elif c=='r':
        a=int(sys.argv[2],16); n=int(sys.argv[3]) if len(sys.argv)>3 else 1
        print(' '.join('%08X'%r32(s,a+4*i) for i in range(n)))
    elif c=='w': w32(s,int(sys.argv[2],16),int(sys.argv[3],16))
