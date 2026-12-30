# camzoom5.py <camera.pnach>...: extend the TV1 focal routine so camera types 0-3 (Close, Normal, Far, Wide) get 1430/1.05
import sys,re
NEW=[(0x10,'2C610004','(sltiu at,v1,4: Close, Normal, Far or Wide?)'),(0x14,'10200003',''),(0x18,'2463FFFB',''),
     (0x1C,'3C0244A2','(v0 = 1300.0)'),(0x20,'34428000',''),(0x24,'14600003','(Broadcasting?)'),(0x28,'00000000',''),
     (0x2C,'3C02447F','(v0 = 1021.43)'),(0x30,'34425B6E',''),(0x34,'03E00008',''),(0x38,'00000000','')]
for f in sys.argv[1:]:
    L=open(f).read().split('\n')
    P=[i for i,l in enumerate(L) if l.startswith('patch=')]
    base=int(L[P[2]].split(',')[2],16)
    idx=[i for i in P if base+0x10<=int(L[i].split(',')[2],16)<base+0x40]
    old=[L[i].split(',')[4][:8] for i in idx]
    assert old==['2463FFFB','14600003','00000000','3C02447F','34425B6E','03E00008','00000000'],(f,old)
    new=['patch=1,EE,%08X,word,%s //00000000%s'%(base+o,w,' '+c if c else '') for o,w,c in NEW]
    L[idx[0]:idx[-1]+1]=new
    t='\n'.join(L)
    # comments
    m=re.search(r'(// passes 1021\.4 instead \(1430 / 1\.4, a 40% wider view\) when the camera type at [0-9A-F]{8} is [^.\n]*\.)',t)
    assert m,(f,'comment')
    t=t.replace(m.group(1),m.group(1)+'\n// Close, Normal, Far and Wide (types 0-3) go through the same code; for them the routine passes 1300.0 instead\n// (1430 / 1.1, a 10% wider view).',1)
    t=t.replace('camera types zoom out 40% from a 25% higher camera (other camera types unchanged)','camera types zoom out 40% from a 25% higher camera; Close, Normal, Far and Wide zoom out 10%')
    t=t.replace('camera types zoom out 40% from a 25% higher camera, and','camera types zoom out 40% from a 25% higher camera, Close, Normal, Far and Wide zoom out 10%, and')
    t=t.replace('camera types zoom out 40% from a 25% higher camera\n','camera types zoom out 40% from a 25% higher camera; Close, Normal, Far and Wide zoom out 10%\n')
    open(f,'w').write(t); print('ok',f)
