# port3.py cfg.json : port the PES3 pnaches (widescreen, LOD, camera) to another PES3-engine build (WE7, WE7 International J/US).
# cfg: title, src (PES3 pnach dir), mem (target ELF image from elf2mem.py), ovmem (target image with the match overlay laid at
#      its load address), files [[src name, dst path], ...],
#      seg [[pes3 start, length, offset], ...]  address ranges and how far they moved (code sites, return addresses, tables),
#      rt {pes3 addr: target addr}               runtime/heap values measured on the running target (layer table, texture,
#                                                 radar table and its overlay check),
#      gp "-0x...."                              the converter pointer's gp offset (comment text only),
#      textfix [[old, new], ...]                 plain text replacements in comments,
#      maskxy true                               converters mask x/y words to 16 bits (gen3.py maskxy; WE7's main menu needs it).
# The converters (000FE000 cave and their hooks) are rebuilt with gen3.py map=<map.json>. Everything else is mapped here:
# patch addresses, j/jal targets, the lui/lo pairs of the marker helper (000FF880) and the camera routine (000FF200),
# the radar's extended lines, and the "//original" comments (read from the target image). Addresses in comment text are
# mapped too; any 01xxxxxx/008xxxxx address that cannot be mapped is reported.
import sys,re,json,struct,os,subprocess
C=json.load(open(sys.argv[1])); here=os.path.dirname(os.path.abspath(__file__))
SEG=[(int(a,16),int(n,16),int(o,16)) for a,n,o in C['seg']]
RT={int(k,16):int(v,16) for k,v in C['rt'].items()}
T=open(C['mem'],'rb').read(); TO=open(C['ovmem'],'rb').read()
def M(a,strict=True):
    if 0xF0000<=a<0x100000: return a
    if a in RT: return RT[a]
    for s,n,o in SEG:
        if s<=a<s+n: return a+o
    if strict: raise SystemExit('unmapped %08X'%a)
    return None
rw=lambda a:struct.unpack_from('<I',T,a)[0]
rh=lambda a:struct.unpack_from('<H',T,a)[0]
# gen3 address map -> json, then rebuild the converters
gm={'%08X'%a:'%08X'%M(a) for a in (0x010F5FB4,0x010FAA94,0x010E9120,0x010E92AC,0x010EBBC0,0x010EBC00)}
mp=os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])),'gen3map.json'); json.dump(gm,open(mp,'w'))
G=[l for l in subprocess.run([sys.executable,os.path.join(here,'gen3.py'),'map='+mp]+(['maskxy'] if C.get('maskxy') else []),capture_output=True,text=True,check=True).stdout.split('\n') if l.startswith('patch=')]
isgen=lambda a:0xFE000<=a<0xFF000 or a in (0x010EBBC0,0x010EBBC4,0x010EBC00,0x010EBC04)
# lui/lo pairs (lui at A, low half at B, PES3 value, low-half kind): the low half is signed except for ori
PAIRS=[(0x010EBA88,0x000FF880,0x018EE7E0,'s'),(0x000FF894,0x000FF898,0x00873580,'u'),(0x000FF8A0,0x000FF8A4,0x0126A2F0,'s'),
       (0x000FF204,0x000FF208,0x01306D5A,'s')]
FIX={}
for a,b,v,k in PAIRS:
    n=M(v); hi=(n>>16) if k=='u' else ((n+0x8000)>>16)&0xFFFF; FIX[a]=('hi',hi); FIX[b]=('lo',n&0xFFFF)
NOTES=[]
def ctext(s):
    def f(x):
        v=int(x[0],16)
        if not (0x00800000<=v<0x02000000): return x[0]
        if v==0x018F0000: n=M(0x018EE7E0); return '%08X'%(((n+0x8000)>>16)<<16)
        n=M(v,False)
        if n is None: NOTES.append('unmapped %s in: %s'%(x[0],s.strip())); return x[0]
        return '%08X'%n
    s=re.sub(r'\b0[01][0-9A-Fa-f]{6}\b',f,s)
    s=s.replace('gp-0x6B50','gp'+C['gp']).replace('reads E550','reads %04X'%(M(0x018DE550)&0xFFFF))
    for a,b in C.get('textfix',[]): s=s.replace(a,b)
    return s
for src,dst in C['files']:
    L=open(os.path.join(C['src'],src)).read().split('\n'); out=[]; done=False
    for l in L:
        if l.startswith('gametitle='): out.append('gametitle='+C['title']); continue
        m=re.match(r'patch=1,EE,([0-9A-Fa-f]{8}),(word|short),([0-9A-Fa-f]+)( //[0-9A-Fa-f]+)?(.*)$',l)
        if m:
            a=int(m[1],16)
            if isgen(a):
                if not done: out+=G; done=True
                continue
            v=int(m[3],16); typ=m[2]; tail=m[5]
            if a in FIX:
                kind,x=FIX[a]; v=(v&0xFFFF0000)|x
            elif typ=='word' and (v>>26) in (2,3) and not 0xF0000<=((v&0x3FFFFFF)<<2)<0x100000:
                v=(v&0xFC000000)|(M((v&0x3FFFFFF)<<2)>>2)
            t=M(a)
            if 0xF0000<=t<0x100000: out.append('patch=1,EE,%08X,%s,%08X%s%s'%(t,typ,v,m[4] or '',ctext(tail))); continue
            orig='%08X'%rw(t) if typ=='word' else '%04X'%rh(t)
            out.append('patch=1,EE,%08X,%s,%s //%s%s'%(t,typ,('%08X' if typ=='word' else '%04X')%v,orig,ctext(tail)))
            if m[4] and m[4][3:].upper()!=orig: NOTES.append('original differs at %08X->%08X: PES3 %s, target %s'%(a,t,m[4][3:].upper(),orig))
            continue
        m=re.match(r'patch=1,EE,([0-9A-F]{8}),extended,([0-9A-F]{8})(.*)$',l)
        if m:
            a=int(m[1],16); v=int(m[2],16); code=a>>28
            if code==0xE:   # E0nnvvvv addr: 16-bit check of the overlay instruction's low half
                chk=M(v); tb=M(0x018DE550); a=(a&0xFFFF0000)|(tb&0xFFFF)
                assert struct.unpack_from('<H',TO,chk)[0]==tb&0xFFFF,'overlay check %08X'%chk
                out.append('patch=1,EE,%08X,extended,%08X%s'%(a,chk,ctext(m[3]))); continue
            n=M(a&0x0FFFFFFF)
            out.append('patch=1,EE,%08X,extended,%08X%s'%((a&0xF0000000)|n,v,ctext(m[3]))); continue
        out.append(ctext(l))
        if C.get('maskxy') and 'state block at 000FDF00).' in l:
            out.append('// This game\'s main menu passes some x (and y) values with bit 16 set; the GS only uses the low 16 bits, so the new')
            out.append('// code masks every x/y it reads to 16 bits (without it the squeeze and the off-frame rule threw the menu off screen).')
    os.makedirs(os.path.dirname(dst) or '.',exist_ok=True); open(dst,'w').write('\n'.join(out))
    print('wrote',dst)
for n in sorted(set(NOTES)): print(' ',n)
