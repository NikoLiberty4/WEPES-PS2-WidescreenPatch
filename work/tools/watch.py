# watch.py secs addr...: print values of the given words whenever they change
import sys,time; sys.path.insert(0,sys.argv[0].rsplit('/',1)[0]); import pine
s=pine.conn(); T=float(sys.argv[1]); A=[int(a,16) for a in sys.argv[2:]]; prev=None; t0=time.time()
while time.time()-t0<T:
    v=tuple(pine.r32(s,a) for a in A)
    if v!=prev: print('%5.1f '%(time.time()-t0)+' '.join('%08X=%X'%(a,x) for a,x in zip(A,v))); prev=v
    time.sleep(0.03)
