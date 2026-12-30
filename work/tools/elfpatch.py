# elfpatch.py [--keep-sections] in.elf out.elf a.pnach [b.pnach ...]: bake pnach patches into a PS2 game ELF, for real hardware.
# - patch=1,EE,<addr>,word|short|byte,<value> lines (every section) are read in order.
# - Writes inside the ELF's file-backed segments are applied to the file directly.
# - Writes elsewhere (code caves in free RAM such as 000C0000 / 000FE000-000FFFFF) are collected into a table that is
#   appended to the end of the first PT_LOAD segment (inside its BSS, so the load address range does not change),
#   together with a small boot stub. e_entry points at the stub: it copies the table to RAM, flushes the data and
#   instruction caches (FlushCache 0 and 2) and jumps to the original entry point. The game's crt0 clears its BSS after
#   that, which wipes the table and stub (they are no longer needed).
# - The section header table (debug/link info, never used by the PS2 loader) is dropped unless --keep-sections, so the
#   patched ELF is normally no larger than the original and can replace it on the disc without moving other files.
# - Conditional codes (pnach "extended" E0nnvvvv 0aaaaaaa: if the halfword at aaaaaaa equals vvvv, do the next nn
#   lines; those lines 0/1/2aaaaaaa = 8/16/32-bit write) are re-applied every frame by PCSX2, typically for game code
#   or data that is only loaded later (e.g. the match overlay). With --frame=SITE (a "jal" in the main loop that runs once
#   per frame) they become a routine at 000FFE00 that does the same checks and writes, then jumps to the site's original
#   call target (after the pnach writes, so it chains with a hook already there). Without --frame they are refused.
import sys,struct
# - Games from PES3 on reboot the IOP early at start-up (an IOPRP image such as DNAS300.IMG), which zeroes EE memory
#   0x84000-0xFFFFF, where the new code lives. With --reboot=SITE (the "jal" that calls the game's IOP-reboot function)
#   a re-installer and a second copy of the table are kept at --stash=ADDR (default 01F80000, high RAM the games leave
#   unused); the call is redirected to the re-installer, which calls the original function, copies the table to RAM
#   again and flushes the caches.
FRAME=next((int(a.split('=')[1],16) for a in sys.argv[1:] if a.startswith('--frame=')),None); POLL=0x000FFE00
REBOOT=next((int(a.split('=')[1],16) for a in sys.argv[1:] if a.startswith('--reboot=')),None)
STASH=next((int(a.split('=')[1],16) for a in sys.argv[1:] if a.startswith('--stash=')),0x01F80000)
FINST='--frame-install' in sys.argv[1:]
# --relocate: every RAM write in 000C0000-000FFFFF (the code caves, which the IOP reboot wipes and which sit next to OPL's
# resident EE core at 0x84000-0xD0000) is moved by +01EC0000 (to 01F80000-01FBFFFF, high RAM these games leave alone; the
# PES3-PES2008 caves 000FE000-000FFFFF land at 01FBE000-01FBFFFF, clear of the --frame-install stash at 01F80000). The move
# is a multiple of 0x10000, so only two kinds of word change, in the caves and in game-code writes alike:
#  - j/jal whose target is in the caves;
#  - "lui reg,0x000C..0x0010" whose following uses of reg (addiu/ori/loads/stores, up to the next write of reg, looked up
#    in the pnach writes and then in the ELF) all address the caves. If the uses are mixed or none is found the build
#    stops: such a lui needs a look by hand. (E.g. PES5-PES2008 game code reads a float from the caves with lui v1,0x0010 +
#    lwc1 f2,-0x474(v1).)
# The boot stub then copies the caves once; with --frame-install the per-frame routine only re-installs if they go missing.
RELOC='--relocate' in sys.argv[1:]; RLO,RHI,RD=0x000C0000,0x00100000,0x01EC0000
def rel_jump(w):
    if w>>26 in(2,3):
        t=(w&0x3FFFFFF)<<2
        if RLO<=t<RHI: return (w&0xFC000000)|((t+RD)>>2)
    return w
IMM_USE=(0x08,0x09,0x0D,0x1E,0x1F,0x20,0x21,0x23,0x24,0x25,0x27,0x28,0x29,0x2B,0x31,0x37,0x39,0x3F)   # addi(u), ori, lq/sq, loads, stores, lwc1/swc1, ld/sd
def lui_uses(a,w,word_at):
    rt=(w>>16)&31; hi=w&0xFFFF; uses=[]
    for k in range(1,257):   # straight on through branches (the register keeps its value), until it is overwritten
        x=word_at(a+4*k)
        if x is None: break
        o=x>>26; rs=(x>>21)&31; rd=(x>>16)&31
        if rs==rt and o in IMM_USE:
            lo=x&0xFFFF; uses.append((hi<<16)+(lo if o==0x0D else lo-0x10000 if lo&0x8000 else lo))
        if o in(0x08,0x09,0x0A,0x0B,0x0C,0x0D,0x0E,0x0F,0x1A,0x1B,0x1E,0x20,0x21,0x22,0x23,0x24,0x25,0x26,0x27,0x37) and rd==rt: break   # I-type overwrites reg
        if o==0 and ((x>>11)&31)==rt: break                                            # R-type writes reg
    return uses
A=[a for a in sys.argv[1:] if a not in('--keep-sections','--frame-install','--relocate','--no-cond') and not a.startswith(('--frame=','--reboot=','--stash='))]; STRIP='--keep-sections' not in sys.argv[1:]
src,dst,pn=A[0],A[1],A[2:]
d=bytearray(open(src,'rb').read())
entry=struct.unpack_from('<I',d,0x18)[0]; phoff=struct.unpack_from('<I',d,0x1C)[0]; phn=struct.unpack_from('<H',d,0x2C)[0]
segs=[]
for i in range(phn):
    t,off,va,pa,fs,ms=struct.unpack_from('<6I',d,phoff+32*i)
    if t==1: segs.append([i,off,va,fs,ms])
def fileoff(a,n):
    for i,off,va,fs,ms in segs:
        if va<=a and a+n<=va+fs: return off+a-va
    return None
W={}  # out-of-file writes: byte address -> value
nin=nout=0
COND=[]   # [(check address, value, [(size, address, value, original value from the //comment or None), ...])]
WR=[]     # plain writes in order: (address, size, value)
for p in pn:
    pend=0
    for l in open(p):
        cm=l.split('//')[1].strip()[:8] if '//' in l else ''
        orig=int(cm,16) if len(cm)==8 and all(c in '0123456789abcdefABCDEF' for c in cm) else None
        l=l.split('//')[0].strip()
        if not l.startswith('patch=1,EE,'): continue
        _,_,a,typ,v=[x.strip() for x in l.split(',')[:5]]
        a=int(a,16); v=int(v,16)
        if typ=='extended':
            if pend:
                t=a>>28; assert t in(0,1,2),'unsupported extended write: '+l
                COND[-1][2].append(({0:1,1:2,2:4}[t],a&0x0FFFFFFF,v,orig)); pend-=1; continue
            assert a>>24==0xE0 and v>>28==0,'unsupported extended code: '+l
            COND.append((v&0x0FFFFFFF,a&0xFFFF,[])); pend=(a>>16)&0xFF; continue
        assert not pend,'conditional group cut short before: '+l
        n={'word':4,'short':2,'byte':1}[typ]
        if a>>28: raise SystemExit('conditional/extended code not supported: '+l)
        WR.append((a,n,v))
# --no-cond (v0.7-test3, 2026-12-22): leave the conditional codes out. A real-PS2 tester showed that the side-radar
# table writes (the only E-codes) make the radar disappear on a fat PS2 even when done uncached; without them it is back.
if '--no-cond' in sys.argv[1:]:
    print('conditional codes left out: %d groups (%s)'%(len(COND),' '.join('%08X'%ca for ca,cv,ws in COND))); COND=[]
if RELOC:
    WM={a:v for a,n,v in WR if n==4}
    def word_at(x):
        if x in WM: return WM[x]
        o=fileoff(x,4); return int.from_bytes(d[o:o+4],'little') if o is not None else None
    nl=nj=0; out=[]; DATA=set()
    for a,n,v in WR:
        if n==4:
            w=rel_jump(v); nj+=w!=v
            if w>>26==0x0F and 0x000C<=(w&0xFFFF)<=0x0010:
                u=lui_uses(a,w,word_at); inc=[x for x in u if RLO<=x<RHI]
                if inc and len(inc)==len(u): w=(w&0xFFFF0000)|((w&0xFFFF)+(RD>>16)); nl+=1; DATA.update(x&~3 for x in inc)
                elif inc or (not u and RLO<=a<RHI): raise SystemExit('--relocate: lui at %08X (%08X) needs a look: uses %s'%(a,w,' '.join('%08X'%x for x in u) or 'none found'))
            v=w
        if RLO<=a<RHI: a+=RD
        out.append((a,n,v))
    for ca,cv,ws in COND:
        for sz,wa,wv,_ in ws:
            if RLO<=wa<RHI or (sz==4 and rel_jump(wv)!=wv) or (sz==4 and wv>>26==0x0F and 0x000C<=(wv&0xFFFF)<=0x0010): raise SystemExit('--relocate: conditional write %08X=%X touches the caves'%(wa,wv))
    # data the moved code addresses but no pnach writes (state words that started as zero in low RAM): write the zero
    # explicitly, since high RAM is not cleared for us
    written={a+k for a,n,v in WR for k in range(n)}
    zeros=sorted(x for x in DATA if not any(x+k in written for k in range(4)))
    out+=[(x+RD,4,0) for x in zeros]
    WR=out
    print('relocated by +%08X: %d lui, %d j/jal, %d zero-initialised data words%s'%(RD,nl,nj,len(zeros),(' ('+' '.join('%08X'%(x+RD) for x in zeros)+')') if zeros else ''))
for a,n,v in WR:
    o=fileoff(a,n)
    if o is not None:
        d[o:o+n]=v.to_bytes(n,'little'); nin+=1
    else:
        for k in range(n): W[a+k]=(v>>(8*k))&0xFF
        nout+=1
if FINST and RELOC: assert all(a>=0x01F80000+0x8000 for a in W),'relocated caves overlap the stash'

# Conditional writes on real hardware (2026-12-22, real-PS2 radar bug): the written data (the radar table in the match
# overlay) is loaded by DMA, which bypasses the EE data cache. A plain (cached) store leaves a dirty cache line holding
# the 64 bytes around the target as they were BEFORE the DMA; when that line is written back later it overwrites the
# freshly loaded data (the bottom radar record shares the line: no radar on a fat PS2, a blotch mid-screen via OPL).
# Emulators have no data cache, so the pnach works there. Each write is therefore done like this:
#   cache DHWBIN on the target (write back + drop any cached copy), sync.l, uncached read through the 0x20000000 mirror,
#   and only when it holds the original value (from the pnach //comment, i.e. the DMA'd table is really there) or the
#   new value is missing, an uncached store (sync.l after it). No dirty line of ours is left behind.
def condcode(h):
    c=[]
    for ca,cv,ws in COND:
        body=[]; cur=None
        for sz,wa,wv,orig in ws:
            ua=wa|0x20000000; lo=wa&0xFFFF
            if h(wa)!=cur: body+=[0x3C080000|h(wa),0x3C0C0000|h(ua)]; cur=h(wa)   # t0 = cached base, t4 = uncached base
            ld={1:0x918B0000,2:0x958B0000,4:0x8D8B0000}[sz]     # lbu/lhu/lw t3,lo(t4)
            st={1:0xA1890000,2:0xA5890000,4:0xAD890000}[sz]     # sb/sh/sw t1,lo(t4)
            b=[0xBD180000|lo,0x0000000F,ld|lo]                   # cache DHWBIN,lo(t0) ; sync.l ; load t3 (uncached)
            if orig is not None and orig!=wv:
                b+=[0x3C0A0000|(orig>>16)]+([0x354A0000|(orig&0xFFFF)] if orig&0xFFFF else [])   # t2 = original value
                b+=[0x156A0000|4,0x3C090000|(wv>>16),0x35290000|(wv&0xFFFF)]   # bne t3,t2,skip ; t1 = new value (lui in the delay slot)
            else:
                b+=[0x3C090000|(wv>>16),0x35290000|(wv&0xFFFF),0x11690000|3,0x00000000]   # t1 = new value ; beq t3,t1,skip
            b+=[st|lo,0x0000000F]                                # store (uncached) ; sync.l
            body+=b
        c+=[0x3C080000|h(ca),0x95090000|(ca&0xFFFF),0x340A0000|cv,0x152A0000|(len(body)+1),0x00000000]+body
    return c

# conditional codes -> per-frame routine at POLL, called from the FRAME site
if COND and not FINST:
    if FRAME is None: raise SystemExit('conditional codes need --frame=SITE (%d groups)'%len(COND))
    o=fileoff(FRAME,4); site=int.from_bytes(d[o:o+4],'little'); assert site>>26==3,'frame site is not a jal: %08X'%site
    T=(site&0x3FFFFFF)<<2; hi=lambda x:((x+0x8000)>>16)&0xFFFF
    # lui t0,hi(ca) ; lhu t1,lo(ca)(t0) ; ori t2,zero,cv ; bne t1,t2,skip ; nop ; body (cache-safe writes, see condcode)
    code=condcode(hi)
    code+=[0x08000000|(T>>2),0x00000000]   # j original target (ra still returns after the site)
    for k,w in enumerate(code):
        for j in range(4):
            assert POLL+4*k+j not in W,'000FFE00 area already used'
            W[POLL+4*k+j]=(w>>(8*j))&0xFF
    d[o:o+4]=(0x0C000000|(POLL>>2)).to_bytes(4,'little')
    print('per-frame routine: %d conditional groups, %d words at %08X, site %08X (jal %08X -> %08X)'%(len(COND),len(code),POLL,FRAME,T,POLL))
# group out-of-file bytes into word-aligned runs
words={}
for a,b in W.items():
    wa=a&~3; words.setdefault(wa,[0,0,0,0]); words[wa][a&3]=b
runs=[]
for wa in sorted(words):
    w=int.from_bytes(bytes(words[wa]),'little')
    if runs and runs[-1][0]+4*len(runs[-1][1])==wa: runs[-1][1].append(w)
    else: runs.append([wa,[w]])
# partial words: bytes not written keep 0 (the caves are free RAM that starts zeroed)
# table: dest, count, words... ; 0 terminator
tab=[]
for a,ws in runs: tab+=[a,len(ws)]+ws
tab.append(0)
if FINST:
    # --frame-install: a per-frame routine in high RAM (STASH, which the IOP reboot leaves alone) re-installs the cave
    # table whenever a marker word in the caves is missing (the IOP reboot zeroes 0x84000-0xFFFFF), then runs the
    # conditional codes, then calls the site's original target.
    assert FRAME is not None,'--frame-install needs --frame=SITE'
    o=fileoff(FRAME,4); site=int.from_bytes(d[o:o+4],'little'); assert site>>26==3,'frame site is not a jal: %08X'%site
    T=(site&0x3FFFFFF)<<2; h=lambda x:((x+0x8000)>>16)&0xFFFF
    MK,MV=next((a+4*k,w) for a,ws in runs for k,w in enumerate(ws) if w)
    LOOP=[0x8D090000,0x1120000B,0x8D0A0004,0x25080008,0x8D0B0000,0xAD2B0000,0x25080004,0x25290004,0x254AFFFF,0x1540FFFA,0x00000000,0x1000FFF4,0x00000000]
    def poll(tabva):
        c=[0x27BDFFD0,0xFFA40000,0xFFA50008,0xFFA60010,0xFFA70018,0xFFBF0020,          # save a0-a3, ra
           0x3C080000|h(MK),0x8D090000|(MK&0xFFFF),0x3C0A0000|(MV>>16),0x354A0000|(MV&0xFFFF),
           0x112A0000|(2+len(LOOP)+8+1),0x00000000,                                    # beq t1,t2,OK
           0x3C080000|h(tabva),0x25080000|(tabva&0xFFFF)]+LOOP+[
           0x24030064,0x24040000,0x0000000C,0x00000000,0x24030064,0x24040002,0x0000000C,0x00000000]   # FlushCache 0, 2
        # OK: conditional codes
        c+=condcode(h)
        c+=[0xDFA40000,0xDFA50008,0xDFA60010,0xDFA70018,0xDFBF0020,0x27BD0030,0x08000000|(T>>2),0x00000000]
        return c
    n=len(poll(0)); ST=poll(STASH+4*n)+tab
    SECOND=STASH+4*n   # the boot stub copies routine + table to the stash, then installs the caves from that table
    tab=[STASH,len(ST)]+ST+[0]
    d[o:o+4]=(0x0C000000|(STASH>>2)).to_bytes(4,'little')
    print('per-frame installer at %08X (%d words with its table; marker %08X=%08X, %d conditional groups), site %08X (jal %08X -> %08X)'%(STASH,len(ST),MK,MV,len(COND),FRAME,T,STASH))
if REBOOT is not None:
    o=fileoff(REBOOT,4); w=int.from_bytes(d[o:o+4],'little'); assert w>>26==3,'reboot site is not a jal: %08X'%w
    F=(w&0x3FFFFFF)<<2
    LOOP=[0x8D090000,0x1120000B,0x8D0A0004,0x25080008,0x8D0B0000,0xAD2B0000,0x25080004,0x25290004,0x254AFFFF,0x1540FFFA,0x00000000,0x1000FFF4,0x00000000]
    def inst(tabva):
        h=lambda x:((x+0x8000)>>16)&0xFFFF
        return [0x27BDFFE0,0xFFBF0000,0x0C000000|(F>>2),0x00000000,0xFFA20008,0xFFA30010,   # call the reboot function, keep v0/v1
                0x3C080000|h(tabva),0x25080000|(tabva&0xFFFF)]+LOOP+[                        # copy the table again
                0x24030064,0x24040000,0x0000000C,0x00000000,0x24030064,0x24040002,0x0000000C,0x00000000,   # FlushCache 0, 2
                0xDFA20008,0xDFA30010,0xDFBF0000,0x03E00008,0x27BD0020]
    n=len(inst(0)); ST=inst(STASH+4*n)+tab
    tab=tab[:-1]+[STASH,len(ST)]+ST+[0]   # the boot stub also copies re-installer + table to the stash
    d[o:o+4]=(0x0C000000|(STASH>>2)).to_bytes(4,'little')
    print('re-installer at %08X (%d words with its table), reboot site %08X (jal %08X -> %08X)'%(STASH,len(ST),REBOOT,F,STASH))
seg=segs[0]; i,off,va,fs,ms=seg
base=va+fs; base=(base+15)&~15
pad=base-(va+fs)
SECOND=globals().get('SECOND',0)
STUB=0x90   # the stub code is 36 words; no padding (v0.7: WE6US must stay within its sectors)
stub_va=base; tab_va=base+STUB
hi=lambda x:(x+0x8000)>>16 & 0xFFFF; lo=lambda x:x&0xFFFF
# t4 = second table (installed after the first one, from where the first one put it), or 0
code=[0x3C0C0000|hi(SECOND),0x258C0000|lo(SECOND)]+[
 0x3C080000|hi(tab_va), 0x25080000|lo(tab_va),          # lui t0 / addiu t0 = table
 0x00807825,                                            # or t7,a0,zero (keep a0)
 0x8D090000, 0x1120000B, 0x8D0A0004, 0x25080008,        # L: lw t1,0(t0); beq t1,zero,DONE; lw t2,4(t0); addiu t0,8
 0x8D0B0000, 0xAD2B0000, 0x25080004, 0x25290004,        # C: lw t3,0(t0); sw t3,0(t1); addiu t0,4; addiu t1,4
 0x254AFFFF, 0x1540FFFA, 0x00000000, 0x1000FFF4, 0x00000000,  # addiu t2,-1; bne t2,zero,C; nop; b L; nop
 0x11800004, 0x00000000, 0x01804025, 0x1000FFEF, 0x00006025,   # DONE: beq t4,zero,FL; nop; or t0,t4,zero; b L; or t4,zero,zero
 0x24030064, 0x24040000, 0x0000000C, 0x00000000,        # DONE: FlushCache(0) (write back data cache)
 0x24030064, 0x24040002, 0x0000000C, 0x00000000,        # FlushCache(2) (invalidate instruction cache)
 0x01E02025, 0x3C080000|hi(entry), 0x25080000|lo(entry), 0x01000008, 0x00000000]  # restore a0; jump to entry
assert len(code)*4<=STUB
blob=b''.join(w.to_bytes(4,'little') for w in code).ljust(STUB,b'\0')+b''.join(w.to_bytes(4,'little') for w in tab)
end=base+len(blob)
if end>va+ms: raise SystemExit('table does not fit in the segment BSS')
# the segment's file data must be followed in the file only by what we append: move anything after it
fend=off+fs
tail=bytes(d[fend:])   # usually the section header table and section names (not used by the loader): moved after the blob
ALIGN=16
if STRIP:   # drop it, so the patched ELF is no larger than the original and can replace it in place on the disc
    if any(f2>0 and o2<fend<o2+f2 for _,o2,_,f2,_ in segs[1:]): raise SystemExit('a segment overlaps the end of the first one')
    # later segments with file data (e.g. a small data segment stored after the first one) are kept and moved, with
    # their offset alignment; only what follows them (the section table) is dropped
    later=[(j,o2,f2) for j,o2,_,f2,_ in segs[1:] if f2>0 and o2>=fend]
    keep=max([o2+f2 for _,o2,f2 in later],default=fend)
    for j,_,_ in later: ALIGN=max(ALIGN,struct.unpack_from('<I',d,phoff+32*j+28)[0] or 16)
    tail=bytes(d[fend:keep]); struct.pack_into('<I',d,0x20,0); struct.pack_into('<HH',d,0x30,0,0)   # e_shoff = 0, e_shnum = 0, e_shstrndx = 0
d=d[:fend]+b'\0'*pad+blob
d+=b'\0'*((-(len(d)-fend))%ALIGN)   # shift = a multiple of the moved segments' alignment
shift=len(d)-fend
d+=tail
shoff=struct.unpack_from('<I',d,0x20)[0]; shn=struct.unpack_from('<H',d,0x30)[0]
if shoff>=fend:
    shoff+=shift; struct.pack_into('<I',d,0x20,shoff)
    for k in range(shn):
        so=struct.unpack_from('<I',d,shoff+40*k+16)[0]
        if so>=fend: struct.pack_into('<I',d,shoff+40*k+16,so+shift)
struct.pack_into('<I',d,phoff+32*i+16,fs+pad+len(blob))   # p_filesz
struct.pack_into('<I',d,0x18,stub_va)                      # e_entry
# other segments with file offset beyond fend (moved data, or no data with filesz 0): shift their offset
for j,o2,v2,f2,m2 in segs[1:]:
    if o2>=fend: struct.pack_into('<I',d,phoff+32*j+4,o2+shift)
open(dst,'wb').write(d)
print('in-file writes %d, RAM writes %d (%d runs, %d bytes), stub %08X, table %08X..%08X, ELF %d -> %d bytes, entry %08X -> %08X'%(
    nin,nout,len(runs),sum(4*len(w) for _,w in runs),stub_va,tab_va,end,len(open(src,'rb').read()),len(d),entry,stub_va))
