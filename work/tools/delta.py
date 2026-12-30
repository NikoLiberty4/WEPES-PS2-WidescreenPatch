# delta.py ref tgt lo hi step: offset profile of code from ref to tgt
import sys; sys.path.insert(0,sys.path[0]); import xmap
M=xmap.Map(sys.argv[1],sys.argv[2]); lo,hi,st=[int(x,16) for x in sys.argv[3:6]]
prev=None
for a in range(lo,hi,st):
    t,b=M.code(a)
    d=None if t is None else t-a
    if d!=prev: print('%08X %s'%(a,'?' if d is None else '%+X'%d)); prev=d
