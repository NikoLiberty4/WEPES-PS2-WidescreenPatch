# anchor.py ADDR...: shift of the nearest uniquely matching non-zero data blocks around ADDR (Italian -> English image)
import re,sys
R=open('pes1en/ref.bin','rb').read(); T=open('pes1en/elf.bin','rb').read()
for A in [int(x,16) for x in sys.argv[1:]]:
    sh={}
    for d in (-1,1):
        a=A; n=0
        while n<5 and abs(a-A)<0x80000:
            a+=d*4; blk=R[a:a+48]
            if blk.count(0)<16:
                h=[m.start() for m in re.finditer(re.escape(blk),T)]
                if len(h)==1: s=h[0]-a; sh[s]=sh.get(s,0)+1; n+=1; a+=d*256
    print('%08X'%A, {('%+X'%k):v for k,v in sh.items()}, '-> %08X'%(A+max(sh,key=sh.get)) if sh else '')
