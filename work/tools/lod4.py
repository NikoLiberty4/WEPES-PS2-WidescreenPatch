# lod4.py [n]: sample PES4 player LOD level (+0x60) and camera distance (+0x90) of objects using the table at 002D8200
import sys,time,struct; sys.path.insert(0,sys.argv[0].rsplit('/',1)[0]); import pine
s=pine.conn(); base=0x1CAB104-0x64; f=lambda v:struct.unpack('<f',struct.pack('<I',v))[0]
for t in range(int(sys.argv[1]) if len(sys.argv)>1 else 4):
    lv=[];ds=[]
    for k in range(23):
        o=base+k*0x390
        if pine.r32(s,o+0x64)!=0x2D8200: continue
        lv.append(pine.r32(s,o+0x60)&0xFF); ds.append(round(f(pine.r32(s,o+0x90)),2))
    print('lv',lv); print('d ',ds); time.sleep(1.5)
