# dlog3.py: reset the PES3 vertex log, wait, print entries
import sys,time; sys.path.insert(0,sys.argv[1]); import pine
s=pine.conn(); pine.w32(s,0xA7FF0,0); time.sleep(float(sys.argv[2]) if len(sys.argv)>2 else 0.1)
n=min(pine.r32(s,0xA7FF0)//16,2046); px=lambda v:((v&0xFFFF)-0x8000)/16
for i in range(n):
    e=[pine.r32(s,0xA0000+16*i+4*k) for k in range(4)]
    print(i,'x %7.1f y %7.1f z %04X ra %08X m %d'%(px(e[0]),px(e[1]),e[2]&0xFFFF,e[3]&~3,e[3]&1))
