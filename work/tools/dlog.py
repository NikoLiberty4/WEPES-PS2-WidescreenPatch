# dlog.py: reset the converter log at A0000, wait, print entries (x/y in px from centre)
import sys,time; sys.path.insert(0,sys.argv[0].rsplit('/',1)[0]); import pine
s=pine.conn(); pine.w32(s,0xA7FF0,0); time.sleep(0.3)
n=pine.r32(s,0xA7FF0)//32; px=lambda v:((v&0xFFFF)-0x8000)/16
for i in range(n):
    e=[pine.r32(s,0xA0000+32*i+4*k) for k in range(8)]
    print(i,'x %7.1f..%7.1f y %7.1f..%7.1f z %04X n %d ra %08X t5 %d'%(px(e[0]),px(e[2]),px(e[1]),px(e[3]),e[4],e[5],e[6],e[7]))
