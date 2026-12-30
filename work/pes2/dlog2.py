# dlog2.py [secs]: reset the gen2 primitive log, wait, print unique primitives (x/y in 640x512 frame pixels)
from pathlib import Path; REPO=str(Path(__file__).resolve().parents[2])  # the project folder
import sys,time,struct; sys.path.insert(0,REPO+'/work/tools'); import pine
s=pine.conn(); pine.w32(s,0x96000,0); time.sleep(float(sys.argv[1]) if len(sys.argv)>1 else 0.3)
n=pine.r32(s,0x96000)//32; seen=set(); out=[]
for i in range(n):
    w=[pine.r32(s,0x96010+32*i+4*k) for k in range(8)]
    f=struct.unpack('<6f',struct.pack('<6I',*w[:6])); nv=w[6]; ra=w[7]
    if nv==2: f=f[:4]
    key=(tuple(round(x,1) for x in f),nv,ra)
    if key in seen: continue
    seen.add(key); xs=f[0::2]; ys=f[1::2]
    out.append('%08X n%d x %7.1f..%7.1f y %6.1f..%6.1f  %s'%(ra,nv,min(xs),max(xs),min(ys),max(ys),' '.join('%.1f'%v for v in f)))
print(n,'records,',len(out),'unique'); print('\n'.join(out))
