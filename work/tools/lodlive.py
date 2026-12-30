# lodlive.py base stride n tab: sample LOD level (+0x1BA) and distance (+0x1D4) of n model objects, several times
import sys,struct,time; sys.path.insert(0,sys.argv[0].rsplit('/',1)[0]); import pine
s=pine.conn(); b,st,n,tab=int(sys.argv[1],16),int(sys.argv[2],16),int(sys.argv[3]),int(sys.argv[4],16)
f=lambda v:struct.unpack('<f',struct.pack('<I',v))[0]
print('table',[round(f(pine.r32(s,tab+4*k)),1) for k in range(5)])
for t in range(4):
    lv=[];ds=[]
    for k in range(n):
        o=b+k*st
        if pine.r32(s,o+0x1C0)!=tab: lv.append('-'); ds.append('-'); continue
        lv.append((pine.r32(s,o+0x1B8)>>16)&0xFF); ds.append(round(f(pine.r32(s,o+0x1D4)),1))
    print('levels',lv); print('dist  ',ds); time.sleep(1.5)
