# mknotes4.py [version]: release notes (.md and BBCode) for the PES3, PES4, PES5, PES6 and PES2008 families, made from the
# family's v0.5 notes (written by hand) with the v0.6 changes: real PS2 consoles (patched executables in two versions,
# Better LOD / Original LOD), PS2 BIOS test line, and for PES3 the new TV camera (40% zoom-out, 5% higher, 10% closer).
import sys,os
from pathlib import Path; REPO=str(Path(__file__).resolve().parents[2])  # the project folder
ROOT=REPO
VER=sys.argv[1] if len(sys.argv)>1 else 'v0.6'
FAM={'PES3':'PES3_WE7','PES4':'PES4_WE8','PES5':'PES5_WE9','PES6':'PES6_WE10','PES2008':'PES2008_WE2008'}
HZ={'PES3','PES4','PES5','PES6'}   # families with a PAL 60 Hz patch (built into the PAL executables)
def bbcode(md):
    out=[]; depth=0
    lines=md[:]
    if lines[0].startswith('**') and lines[1].startswith('**'):
        out+=['[B]'+lines[0].strip('*'),lines[1].strip('*')+'[/B]']; lines=lines[2:]
    for l in lines:
        d=1 if l.startswith('- ') else 2 if l.startswith('  - ') else 0
        while depth>d: out.append('[/LIST]'); depth-=1
        while depth<d: out.append('[LIST]'); depth+=1
        out.append('[*]'+l.split('- ',1)[1] if d else l)
    while depth: out.append('[/LIST]'); depth-=1
    # the Markdown keeps a blank line between "Compatible games:" / "Includes ...:" and the list; BBCode does not
    res=[]
    for i,l in enumerate(out):
        if l=='' and i+1<len(out) and out[i+1]=='[LIST]' and res and res[-1].endswith(':'): continue
        res.append(l)
    return res
for fam,pre in FAM.items():
    src=f'{ROOT}/{fam}/Releases/v0.5/{pre}_WidescreenPatch_v0.5_release.md'
    md=open(src).read().rstrip('\n').split('\n'); out=[]
    for l in md:
        l=l.replace('(Status: v0.5 released)','(Status: %s released)'%VER)
        if l.startswith('- Compatible with'):
            l='- Compatible with PCSX2 Emulator for Windows/Linux/macOS, ARMSX2 Emulator for Android, and real PS2 consoles (patched executables)'
        if fam=='PES3' and 'TV1, TV2 and TV3 cameras zoomed out 35% and 15% more height' in l:
            l='  - TV1, TV2 and TV3 cameras zoomed out 40% from a camera 5% higher and 10% closer, TV1 aimed slightly lower'
        out.append(l)
        if l.startswith('Tested in ARMSX2'):
            out+=['','PS2 executables tested in ARMSX2 Emulator for macOS, booting through the PS2 BIOS'+(' (the new v0.6 TV camera tested in ARMSX2 for macOS only)' if fam=='PES3' else '')]
    out.append('- Patched game executables for real PS2 consoles, with the patches built in, in two versions: Better LOD (with the High Player LOD patch) and Original LOD (the game\'s own level of detail)'+(' (PAL versions include 60 Hz)' if fam in HZ else ''))
    rel=f'{ROOT}/{fam}/Releases/{VER}'
    open(f'{rel}/{pre}_WidescreenPatch_{VER}_release.md','w').write('\n'.join(out)+'\n')
    open(f'{rel}/{pre}_WidescreenPatch_{VER}_release_bbcode.txt','w').write('\n'.join(bbcode(out))+'\n')
    print(rel)
