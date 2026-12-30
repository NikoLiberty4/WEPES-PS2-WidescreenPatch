import sys,struct
m=open(sys.argv[1],'rb').read()
for t in sys.argv[2:]:
    a=int(t,16); w=struct.pack('<I',0x0C000000|(a>>2)); i=m.find(w); r=[]
    while i>=0:
        if i%4==0: r.append('%08X'%i)
        i=m.find(w,i+1)
    print(t,len(r),r[:30])
