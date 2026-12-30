# dlogb.py: read the gen2 'logbig' log in order (close count, rule, vertices)
from pathlib import Path; REPO=str(Path(__file__).resolve().parents[2])  # the project folder
import sys,struct; sys.path.insert(0,REPO+'/work/tools'); import pine
s=pine.conn(); n=pine.r32(s,0x96000)//32
for i in range(n):
    w=[pine.r32(s,0x96010+32*i+4*k) for k in range(8)]
    f=struct.unpack('<6f',struct.pack('<6I',*w[:6])); nv=w[6]&0xFF; mode=w[6]>>8
    print('%6d mode%d n%d  %s'%(w[7],mode,nv,' '.join('%.1f'%v for v in f[:2*nv])))
