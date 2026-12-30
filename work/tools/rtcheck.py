# rtcheck.py dump.bin base_OVER.AFS target_OVER.AFS elf_end pnach...: runtime (overlay) code referenced by pnaches.
# Every 00xxxxxx address >= elf_end named in the pnach lines (E-code guards, jal targets, comments) is located in the
# base dump, its 64-byte window found in the base overlay archive, and the same entry/offset compared in the target.
import sys,struct,re
D=open(sys.argv[1],'rb').read()
def ents(p):
    d=open(p,'rb').read(); n=struct.unpack_from('<I',d,4)[0]
    return [d[o:o+s] for o,s in (struct.unpack_from('<2I',d,8+8*i) for i in range(n))]
A=ents(sys.argv[2]); B=ents(sys.argv[3]); end=int(sys.argv[4],16)
ad=set()
for p in sys.argv[5:]:
    for l in open(p):
        if not l.startswith('patch='): continue
        m=re.match(r'patch=1,EE,E[0-9A-F]{7},extended,([0-9A-F]{8})',l)
        if m: ad.add(int(m[1],16))
        c=re.sub(r'^.*?//([0-9A-F]{4,8})?','',l) if '//' in l else ''
        for x in re.findall(r'\b00[0-9A-F]{6}\b',c): ad.add(int(x,16))
        m=re.match(r'patch=1,EE,[0-9A-F]{8},word,([0-9A-F]{8})',l)
        if m and int(m[1],16)>>26 in (2,3): ad.add((int(m[1],16)&0x3FFFFFF)<<2)
bad=0
for a in sorted(x for x in ad if end<=x<0x2000000):
    a&=~3; win=D[a-32:a+32]; hit=[]
    if win.count(0)<48:
        for i,e in enumerate(A):
            k=e.find(win)
            if k>=0 and e.find(win,k+1)<0: hit.append((i,k+32))
    if len(hit)!=1: print('%08X: not overlay code (heap/runtime data, %d hits)'%(a,len(hit))); continue
    i,o=hit[0]; same=A[i][o-128:o+128]==B[i][o-128:o+128] if i<len(B) else False
    bad+=not same; print('%08X: overlay entry %d +%X %s'%(a,i,o,'same' if same else 'DIFFERS'))
print('RESULT:','OK' if not bad else '%d differ'%bad)
