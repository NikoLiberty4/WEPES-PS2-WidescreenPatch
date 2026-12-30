# sigfind.py mem5 mem6 addr [before after]: find PES5 code around addr in another dump (ignoring immediates of lw/addiu gp and jal targets)
import sys,struct,re
a5=open(sys.argv[1],'rb').read(); a6=open(sys.argv[2],'rb').read()
addr=int(sys.argv[3],16); b=int(sys.argv[4]) if len(sys.argv)>4 else 8; f=int(sys.argv[5]) if len(sys.argv)>5 else 8
ws=struct.unpack_from('<%dI'%(b+f),a5,addr-4*b)
def mask(w):
    op=w>>26
    if op in(2,3): return 0xFC000000
    if (w>>21)&31==28: return 0xFFFF0000  # gp relative
    if op==15: return 0xFFFF0000
    return 0xFFFFFFFF
m=[mask(w) for w in ws]
words=struct.unpack('<%dI'%(0x2000000//4),a6[:0x2000000])
lim=0x400000//4
for i in range(0x100000//4,lim):
    if all((words[i+k]&m[k])==(ws[k]&m[k]) for k in range(len(ws))): print('%08X'%((i+b)*4))
