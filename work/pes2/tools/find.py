import sys,struct
m=open(sys.argv[1],'rb').read()
for pat in sys.argv[2:]:
    b=bytes.fromhex(pat); i=m.find(b); r=[]
    while i>=0 and len(r)<10: r.append('%08X'%i); i=m.find(b,i+1)
    print(pat, r)
