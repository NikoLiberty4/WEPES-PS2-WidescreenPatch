# memaudit.py [GAME ...]: check the built boot files (v0.7+) against loader memory (OPL/Neutrino EE core + module storage
# 0x00080000-0x00100000, OPL/Neutrino alt module storage 0x01FC7000-0x02000000).
# Decodes the boot stub's install table (and the second table in the stash) and lists every RAM range written; then
# checks words changed in the ELF and all installed words for j/jal into, or lui 0x0008..0x0010 pointing at, low RAM.
import os,glob,struct,sys
from pathlib import Path; REPO=str(Path(__file__).resolve().parents[2])  # the project folder
D=REPO; W=D+'/work'
OK=(0x01F80000,0x01FC0000)
SRC={}
for h in glob.glob(W+'/hw/*_*/'):
    fam,game=os.path.basename(h[:-1]).split('_',1); SRC[game]=(fam,[h+f for f in os.listdir(h) if f!='SYSTEM.CNF'][0])
for g,e in (('PES2','pes2/elf/SLES_511.14'),('WE6','pes2/we6elf/SLPM_621.59'),('WE6US','pes2/we6us/SLUS_206.23'),('WE6FE','pes2/feelf/SLPM_622.68')): SRC[g]=('PES2',W+'/'+e)
def segs(d):
    ph=struct.unpack_from('<I',d,0x1C)[0]; n=struct.unpack_from('<H',d,0x2C)[0]
    return [s for s in (struct.unpack_from('<6I',d,ph+32*i) for i in range(n)) if s[0]==1]
def rd(d,S,a):
    for t,off,va,pa,fs,ms in S:
        if va<=a and a+4<=va+fs: return struct.unpack_from('<I',d,off+a-va)[0]
def addr(hiw,low): return ((hiw&0xFFFF)<<16)+(((low&0xFFFF)^0x8000)-0x8000)
bad=0; only=sys.argv[1:]
for game,(fam,src) in sorted(SRC.items()):
    if only and game not in only: continue
    name=os.path.basename(src); gd=f'{D}/{fam}/{game}'
    outs=[p for p in (gd+'/'+name,gd+'/Boot File/Better LOD/'+name,gd+'/Boot File/Original LOD/'+name) if os.path.exists(p)]
    o=open(src,'rb').read(); So=segs(o)
    for out in outs:
        d=open(out,'rb').read(); S=segs(d); e=struct.unpack_from('<I',d,0x18)[0]
        sec=addr(rd(d,S,e),rd(d,S,e+4)); tab=addr(rd(d,S,e+8),rd(d,S,e+12))
        RAM={}   # address -> word
        def walk(get,t):
            while True:
                dst=get(t)
                if not dst: return
                n=get(t+4)
                for k in range(n): RAM[dst+4*k]=get(t+8+4*k)
                t+=8+4*n
        walk(lambda a:rd(d,S,a),tab)
        if sec: walk(lambda a:RAM[a],sec)
        lo=min(RAM); hi=max(RAM)+4
        outside=sorted(a for a in RAM if not OK[0]<=a<OK[1])
        changed=[(a,w) for t,off,va,pa,fs,ms in S for a in range(va,va+fs,4)
                 if (w:=struct.unpack_from('<I',d,off+a-va)[0])!=(rd(o,So,a) if rd(o,So,a) is not None else w) and not (tab<=a<tab+0x4000 or e<=a<e+0x90)]
        refs=[]
        for a,w in list(RAM.items())+changed:
            op=w>>26
            if op in(2,3) and ((w&0x3FFFFFF)<<2)<0x00100000: refs.append('%08X jump %08X'%(a,w))
            if op==0x0F and 0x0008<=(w&0xFFFF)<=0x0010: refs.append('%08X lui %08X'%(a,w))
        st='OK ' if not outside and not refs else 'BAD'; bad+=st=='BAD'
        print('%s %-10s %-28s RAM %08X-%08X (%d words)%s%s'%(st,game,out.split(game+'/')[1],lo,hi,len(RAM),
              ' OUTSIDE: %d words from %08X'%(len(outside),outside[0]) if outside else '',' REFS: '+', '.join(refs[:4]) if refs else ''))
print('boot files with loader-memory use:',bad)
