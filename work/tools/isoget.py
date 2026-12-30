# isoget.py image.iso NAME out: extract a file (any directory, name case-insensitive, ;1 ignored) from an ISO9660 image.
import sys,struct
iso,name,out=sys.argv[1],sys.argv[2].upper(),sys.argv[3]; S=2048; f=open(iso,'rb')
def rd(l,n): f.seek(l*S); return f.read(n)
pvd=rd(16,S); assert pvd[1:6]==b'CD001'
def walk(lba,size):
    d=rd(lba,size); o=0
    while o<len(d):
        n=d[o]
        if n==0: o=(o//S+1)*S; continue
        l=struct.unpack_from('<I',d,o+2)[0]; sz=struct.unpack_from('<I',d,o+10)[0]; fl=d[o+25]; nm=d[o+33:o+33+d[o+32]]
        if nm not in(b'\0',b'\1'):
            s=nm.decode('latin1').split(';')[0].upper()
            if fl&2:
                r=walk(l,sz)
                if r: return r
            elif s==name: return l,sz
        o+=n
r=walk(struct.unpack_from('<I',pvd,156+2)[0],struct.unpack_from('<I',pvd,156+10)[0]); assert r,'not found'
open(out,'wb').write(rd(*r)); print(out,r[1],'bytes')
