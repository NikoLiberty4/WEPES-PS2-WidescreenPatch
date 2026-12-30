import sys,struct; sys.path.insert(0,sys.argv[1]); import pine
s=pine.conn(); from collections import Counter
c=Counter()
for i in range(256):
    ra=pine.r32(s,0xA0000+8*i); f=pine.r32(s,0xA0000+8*i+4)
    if ra: c[(ra,round(struct.unpack('<f',struct.pack('<I',f))[0],2))]+=1
for (ra,f),n in c.most_common(10): print('%08X %8.2f %d'%(ra,f,n))
print('focal now', struct.unpack('<f',struct.pack('<I',pine.r32(s,0x01306D20)))[0])
