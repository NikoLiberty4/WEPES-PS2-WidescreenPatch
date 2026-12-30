# focalcheck.py <camera.pnach>: read cave, camera type and stored focal from the running game over PINE
from pathlib import Path; REPO=str(Path(__file__).resolve().parents[2])  # the project folder
import sys,struct; sys.path.insert(0,REPO+'/work/tools')
import pine
L=[l for l in open(sys.argv[1]).read().split('\n') if l.startswith('patch=')]
hook=int(L[0].split(',')[2],16); base=int(L[2].split(',')[2],16)
s=pine.conn(); r=lambda a: pine.r32(s,a)
ok=r(base+0x1C)==0x3C0244A2 and r(hook)>>26==3
lui=r(base+8)&0xFFFF; lbu=r(base+12)&0xFFFF; ta=(lui<<16)+(lbu-0x10000 if lbu&0x8000 else lbu)
typ=(r(ta&~3)>>(8*(ta&3)))&0xFF
jt=(r(hook+0xC)&0x3FFFFFF)<<2; fa=None; hi=None
for i in range(12):
    w=r(jt+4*i)
    if w>>26==15: hi=hi or {}; hi[(w>>16)&31]=(w&0xFFFF)<<16
    if w>>26==57 and (w>>16)&31==12 and hi and (w>>21)&31 in hi: lo=w&0xFFFF; fa=hi[(w>>21)&31]+(lo-0x10000 if lo&0x8000 else lo); break
f=struct.unpack('<f',struct.pack('<I',r(fa)))[0] if fa else None
exp={0:1300.0,1:1300.0,2:1300.0,3:1300.0,5:1021.43}.get(typ,1430.0)
print('cave %s  type %d  focal@%08X = %.2f  expected %.2f  %s'%('patched' if ok else 'NOT PATCHED',typ,fa or 0,f or 0,exp,'PASS' if ok and f and abs(f-exp)<0.5 else 'CHECK'))
