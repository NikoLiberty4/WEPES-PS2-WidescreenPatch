# gpref.py refmem tgtmem refgp tgtgp addr...: map gp-relative variables via the code that uses them
import sys,struct,subprocess
R=open(sys.argv[1],'rb').read(); rg=int(sys.argv[3],16); tgp=int(sys.argv[4],16); tf=sys.argv[2]
T=open(tf,'rb').read()
RW=struct.unpack('<%dI'%(0x400000//4),R[:0x400000])
for a in [int(x,16) for x in sys.argv[5:]]:
    off=a-rg; res={}
    refs=[i*4 for i,w in enumerate(RW) if (w>>21)&31==28 and (w>>26) in (0x23,0x2B,0x24,0x20,0x09,0x25,0x21) and (((w&0xFFFF)^0x8000)-0x8000)==off][:6]
    for r in refs:
        out=subprocess.run(['python3','-I',sys.argv[0].rsplit('/',1)[0]+'/fmatch.py',sys.argv[1],tf,'%X'%r,'60000'],capture_output=True,text=True).stdout.split()
        if not out: continue
        t=int(out[0][:8],16); w=struct.unpack_from('<I',T,t)[0]
        if (w>>21)&31!=28: continue
        o=((w&0xFFFF)^0x8000)-0x8000; res.setdefault(tgp+o,[]).append('%08X->%08X'%(r,t))
    print('%08X:'%a, {('%08X'%k):v for k,v in res.items()})
