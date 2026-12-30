# luipairs.py pnach: list lui/lo address pairs (hi < 0x0200) in a pnach's word patches
import sys
L=[l for l in open(sys.argv[1]) if l.startswith('patch=1,EE,') and ',word,' in l]
W={int(l.split(',')[2],16):int(l.split(',')[4][:8],16) for l in L}
for a in sorted(W):
    w=W[a]
    if w>>26!=0xF or (w&0xFFFF)>=0x200: continue
    rt=(w>>16)&31; found=[]
    for k in range(1,12):
        x=W.get(a+4*k)
        if x is None: break
        if ((x>>21)&31)==rt and (x>>26) in (0x09,0x0D,0x23,0x2B,0x24,0x28,0x20,0x25,0x31,0x39,0x37,0x3F,0x21,0x29):
            lo=x&0xFFFF; v=((w&0xFFFF)<<16)+(lo if x>>26==0x0D else ((lo^0x8000)-0x8000))
            found.append('%08X+%d -> %08X'%(a+4*k,k,v&0xFFFFFFFF))
        if ((x>>16)&31)==rt and (x>>26) in (0x09,0x0D,0x0F,0x23,0x37,0x31) and x>>26!=0x2B: 
            if not found: pass
            break
    print('%08X lui %04X: %s'%(a,w&0xFFFF,'; '.join(found) or '(no pair)'))
