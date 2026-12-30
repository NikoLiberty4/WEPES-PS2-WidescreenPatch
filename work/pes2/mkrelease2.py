# mkrelease2.py [version]: PES2 family release (PES2, WE6, WE6 Final Evolution, WE6 International).
# For each game: builds the Android all-in-one pnach (<game>/android/<base>.pnach: widescreen + 60 Hz (PES2) + camera),
# rebuilds the real-hardware executables (mkhw.py), and writes PES2/Releases/<version>/<NAME>_WidescreenPatch_PCSX2_<v>.zip
# (Desktop/ pnaches, Android/ all-in-one, Boot File/ patched executable, README.txt) plus the release notes (.md, BBCode).
import os,sys,re,shutil,subprocess,tempfile,textwrap,struct
from pathlib import Path; REPO=str(Path(__file__).resolve().parents[2])  # the project folder
ROOT=REPO
NOPS2='--no-ps2' in sys.argv[1:]   # leave out the patched PS2 executable (ZIP folder, README, release notes)
NO60='--no-60hz' in sys.argv[1:]   # leave out the PES2 60 Hz patch (Desktop file, Android section, README, release notes)
VER=next((a for a in sys.argv[1:] if not a.startswith('--')),'v0.6')
# hotfix releases (e.g. v0.6-hotfix1): only the games with hotfix changes are built; their README lists the hotfix
# changes first, then the base version's changes
HF='-hotfix' in VER; PV=VER.replace('-hotfix',' Hotfix '); BASEV=VER.split('-hotfix')[0]
CAMDESC='The TV1, TV2 and TV3 cameras zoom out ZOOM% from a 25% higher camera. The Close, Normal, Far, Wide, Zoom and Vertical cameras keep their original zoom.'
G=[dict(name='PES2',dir='PES2/PES2',base='SLES-51114_768D7B3C',exe='SLES_511.14',title='Pro Evolution Soccer 2',region='PAL (Europe)',serial='SLES-51114',crc='768D7B3C',
        hz=True,tested='ARMSX2 (macOS): menus, menu transitions, live play at 50 and 60 Hz, replays and vertical-camera radar'),
   dict(name='WE6',dir='PES2/WE6',base='SLPM-62159_BE6878CC',exe='SLPM_621.59',title='World Soccer Winning Eleven 6',region='NTSC-J (Japan)',serial='SLPM-62159',crc='BE6878CC',
        hz=False,tested='ARMSX2 (macOS): boot screens, live play and vertical-camera radar'),
   dict(name='WE6FE',camdesc='The TV1, TV2 and TV3 cameras zoom out ZOOM% from a 25% higher camera, aimed slightly lower. The Close, Normal, Far, Wide, Zoom and Vertical cameras keep their original zoom.',dir='PES2/WE6FE',base='SLPM-62268_FF1313A7',exe='SLPM_622.68',title='World Soccer Winning Eleven 6 Final Evolution',region='NTSC-J (Japan)',serial='SLPM-62268',crc='FF1313A7',
        hz=False,tested='ARMSX2 (macOS): main menu, team select, match setup, menu transitions, live play and vertical-camera radar'),
   dict(name='WE6US',dir='PES2/WE6US',base='SLUS-20623_59D4DF34',exe='SLUS_206.23',title='World Soccer Winning Eleven 6 International',region='NTSC-U (USA)',serial='SLUS-20623',crc='59D4DF34',
        hz=False,tested='ARMSX2 (macOS): menus, edit mode and live play')]
if NO60:
    for g in G: g['hz']=False; g['tested']=g['tested'].replace('live play at 50 and 60 Hz','live play')
BAR='// '+'='*117
def body(p):
    L=open(p).read().rstrip('\n').split('\n'); i=next(i for i,l in enumerate(L) if l.startswith('description='))
    b=[l for l in L[i+1:]]
    while b and not b[0].strip(): b.pop(0)
    return b,L[i][len('description='):]
def android(g):
    # all-in-one file: the widescreen file whole (sections 1-2) + one section per optional patch (tools/allinone.py)
    sys.path.insert(0,ROOT+'/work/tools'); import allinone
    d=os.path.join(ROOT,g['dir']); b=g['base']
    opts=(['60Hz'] if g['hz'] else [])+['camera']
    names={'60Hz':'60 Hz (NTSC 640x448)','camera':'Broadcasting camera'}
    title={'60Hz':'[Other] 60 Hz (OPTIONAL; video mode, not a rendering fix)','camera':'[3D] BROADCASTING CAMERA (OPTIONAL)'}
    comment='comment=16:9 widescreen with an unstretched HUD, '+' and '.join(names[o] for o in opts)+' (all-in-one file for ARMSX2 Android)'
    out=allinone.build(f'{d}/{b}_widescreen.pnach',[(f'{d}/{b}_{o}.pnach',title[o]) for o in opts],comment)
    af=f'{d}/android/{b}.pnach'; os.makedirs(os.path.dirname(af),exist_ok=True)
    open(af,'w').write('\n'.join(out)+'\n'); return af
def wrap(t,ind='- ',sub='  '): return '\n'.join(textwrap.wrap(t,74,initial_indent=ind,subsequent_indent=sub))
CH=['First release for this family. The 3D fills the 16:9 screen; menus, boot screens and backgrounds reach the edges, and the HUD, text and icons keep their 4:3 proportions.',
    'During play the scoreboard and clock move out toward the corners of the 16:9 screen, the side radar of the vertical cameras moves out with them, and the "1" player marker stays over the controlled player.',
    'Optional patch "Broadcasting camera": the TV1, TV2 and TV3 cameras zoom out ZOOM% from a 25% higher camera.',
    'New: a patched game executable (Boot File folder) for real PS2 consoles, with the patches built in.']
COL=lambda s:('\n'+' '*40).join(textwrap.wrap(s,36))
def HOT(name):
    # fixes made after the v0.6 release (2026-12-07): v0.6 Hotfix 1
    h=[]
    if name=='PES2': h+=['Master League: the club flags on the club selection screen and the waving team flag of the team information screen are no longer mixed up or half empty.',
                         'List panels (e.g. the Master League schedule) show their entries whole instead of cut off after the first letters.']
    if name in ('PES2','WE6','WE6US'): h+=['Two-digit scores (e.g. 0-10): the second team\'s flag stays next to the score instead of being left behind.']
    if name=='WE6US': h+=['The main menu panel keeps its 4:3 shape and its white frame, as in Pro Evolution Soccer 2.']
    return h
def build(g):
    d=os.path.join(ROOT,g['dir']); b=g['base']; N='%s_WidescreenPatch_PCSX2_%s'%(g['name'],VER); head='%s Widescreen Patch %s'%(g['name'],PV)
    af=android(g)
    opts=(['60Hz'] if g['hz'] else [])+['camera']
    Z=str(g.get('zoom',31)); ch=[c.replace('ZOOM',Z) for c in CH if not (NOPS2 and 'Boot File folder' in c)]
    if g['hz']: ch.insert(3,'Optional patch "60 Hz": the game runs in its NTSC 640x448 mode at 60 Hz instead of PAL 50 Hz, with the HUD fitted to the 448 lines. The intro movie keeps playing at 50 Hz.')
    hot=HOT(g['name'])
    if not HF:
        at=next((n for n,c in enumerate(ch) if 'Boot File folder' in c),len(ch)); ch[at:at]=hot
    changes=(('Changes in %s\n%s\n'%(PV,'-'*len('Changes in '+PV))+'\n'.join(wrap(c) for c in hot)+'\n\n') if HF else '')+'Changes in %s\n%s\n'%(BASEV,'-'*len('Changes in '+BASEV))+'\n'.join(wrap(c) for c in ch)
    desk=['  %s_widescreen.pnach  Widescreen (always on)'%b]
    if g['hz']: desk+=['  %s_60Hz.pnach        Optional: "60 Hz"'%b]+['                                        '+l for l in textwrap.wrap('The game runs at 60 Hz (NTSC 640x448) instead of 50 Hz. Start the game fresh: savestates made at 50 Hz stay at 50 Hz.',40)]
    desk+=['  %s_camera.pnach      Optional: "Broadcasting camera"'%b]+['                                        '+l for l in textwrap.wrap(g.get('camdesc',CAMDESC).replace('ZOOM',Z),40)]
    built='widescreen, 60 Hz and Broadcasting camera' if g['hz'] else 'widescreen and Broadcasting camera'
    tick=' and/or '.join(['"60 Hz"']*g['hz']+['"Broadcasting camera"'])
    nfiles=['','','two','three'][1+len(opts)]
    A=sorted(int(m,16) for s in ['widescreen']+opts for m in re.findall(r'patch=1,EE,(000[C-F][0-9A-F]{4}),',open(f'{d}/{b}_{s}.pnach').read()))
    rng='%08X-%08X'%(min(a for a in A if a>=0xFD000),max(A)+3)
    exe=os.path.join(d,g['exe']); ecrc=0
    e=b'' if NOPS2 else open(exe,'rb').read()
    for i in range(0,len(e)//4*4,4): ecrc^=struct.unpack_from('<I',e,i)[0]
    readme=f'''{head}
by NikoLiberty4
{'='*len(head)}

{chr(10).join(textwrap.wrap('16:9 widescreen for '+g['title']+' (PS2) in PCSX2 and ARMSX2'+('.' if NOPS2 else ', and on a real PS2.'),76))}
The 3D picture fills the 16:9 screen. The HUD and menus keep their original
4:3 shape instead of being stretched. Backgrounds and full-width bars still
fill the screen.

{changes}

Supported game
--------------
{chr(10).join(textwrap.wrap(g['title']+', '+g['region']+': serial '+g['serial']+', CRC '+g['crc']+'.',76))}
Other versions will not load these files. To check the CRC in PCSX2:
right-click the game in the game list > Properties > Summary.


What's in the ZIP
-----------------
Desktop/   for Windows, Linux and macOS (PCSX2, or ARMSX2 on macOS)
{chr(10).join(desk)}

Android/   for ARMSX2 on Android
  {b}.pnach             {COL('All-in-one: '+built+' in a single file.')}

Boot File/ for a real PS2 console
  {g['exe']}{' '*(38-len(g['exe']))}{COL('The game executable with '+built+' built in.')}


Desktop: Windows / Linux / macOS
--------------------------------
The Desktop files work with PCSX2 on Windows, Linux and macOS, and with
ARMSX2 on macOS. PCSX2 must be version 2.0 or newer.

1. Open the patches folder:
   - Fastest: in PCSX2 go to Tools > Open Data Directory and open the
     "patches" folder there (create it if it doesn't exist).
   - Windows:  Documents\\PCSX2\\patches
               (portable installs: the "patches" folder next to pcsx2-qt.exe)
   - Linux:    ~/.config/PCSX2/patches
   - macOS:    ~/Library/Application Support/PCSX2/patches
   - ARMSX2 on macOS: ~/Library/Application Support/ARMSX2/patches
2. Copy the {nfiles} files from the Desktop folder into it.
   Do not rename them.
3. Turn OFF the emulator's "Enable Widescreen Patches" option (under
   Settings > Graphics or Settings > Emulation, depending on the version).
   This patch already contains the 3D widescreen change.
4. The widescreen patch turns on by itself. Set the aspect ratio to
   "Auto Standard (4:3/3:2 Progressive)" or "Widescreen (16:9)".
5. To turn on the optional patches: right-click the game > Properties >
   Patches, then tick {tick}.
6. Start the game. When the patches load, a message such as
   "X game patches are active" appears at the top of the screen.


ARMSX2 on Android
-----------------
ARMSX2 on Android only loads one patch file per game, so use the single
all-in-one file.

1. Copy Android/{b}.pnach into the "patches" folder inside
   ARMSX2's data folder (the folder you chose when you first set up the
   app). Do not rename it.
2. Turn off the emulator's own widescreen patches setting, if it is on.
3. Start the game.

{chr(10).join(textwrap.wrap('The '+(' and '.join(['60 Hz']*g['hz']+['Broadcasting camera']))+(' options are' if g['hz'] else ' option is')+' always on in this file. To leave one out, open the file in a text editor and delete its section: from its "// SECTION" banner down to the next one, or to the end of the file. Sections 1 and 2 are the widescreen patch and must stay.',72))}


Real PS2 console
----------------
{chr(10).join(textwrap.wrap('Boot File/'+g['exe']+" is the game's own executable with the patches above built in ("+built+'). There is nothing to switch on or off.'+(' It runs the game at 60 Hz (NTSC 640x448), so the TV must accept a 60 Hz signal (most PAL TVs do).' if g['hz'] else ''),75))}

1. Make an ISO image of your own disc of this game (serial {g['serial']}).
2. Replace the file {g['exe']} in the root of the ISO with the one from the
   Boot File folder, using an ISO editor (for example UltraISO or PowerISO on
   Windows). The new file fits in the same space on the disc as the
   original.
3. Play the ISO with Open PS2 Loader (OPL), or burn it to a disc for a
   console that can play it.
4. Set your TV to its 16:9 (full or wide) picture mode. The PS2 sends the
   16:9 picture squeezed into a normal 4:3 signal, and the TV stretches it.

The patched executable has a different CRC ({ecrc:08X}), so emulators do not
load the pnach files on top of it. Do not use it together with the pnach
files. To play the patched ISO in an emulator, set the aspect ratio to
16:9 yourself (the pnach files normally do that).


Notes
-----
{wrap('Tested in '+g['tested']+'.')}
- The PS2 executable was tested in ARMSX2 (macOS), booting the patched ISO
  through the PS2 BIOS. It has not been tested on a real PS2 console yet.
- Not tested in ARMSX2 on Android.
{wrap('The patch puts new code in memory at '+rng+(' and 000C0000-000C001B' if any(0xC0000<=a<0xC0020 for a in A) else '')+', an area some loaders and cheat engines also use.')}
'''
    if NOPS2:   # drop the real-PS2 parts of the README
        readme=re.sub(r'\n\nBoot File/ .*?(?=\n\n\n)','',readme,flags=re.S)
        readme=re.sub(r'\n\nReal PS2 console\n-+\n.*?(?=\n\n\nNotes)','',readme,flags=re.S)
        readme=re.sub(r'- The PS2 executable was tested.*?yet\.\n','',readme,flags=re.S)
        assert 'Boot File/' not in readme and 'real PS2' not in readme.lower() and 'executable' not in readme
    tmp=tempfile.mkdtemp(); z=os.path.join(tmp,N); os.makedirs(z+'/Desktop'); os.makedirs(z+'/Android')
    for s in ['widescreen']+opts: shutil.copy(f'{d}/{b}_{s}.pnach',z+'/Desktop/')
    if NO60:   # the widescreen file's ABOUT lists the optional files next to it in the project: only those shipped
        w=f'{z}/Desktop/{b}_widescreen.pnach'; t=open(w).read()
        t=re.sub(r'(// Optional:     ).*?(?=\n// Reading it:)',lambda m:m.group(1)+' and '.join('%s_%s.pnach (%s)'%(b,o,{'camera':'Broadcasting camera'}[o]) for o in opts)+'.',t,flags=re.S)
        open(w,'w').write(t)
    shutil.copy(af,z+'/Android/')
    if not NOPS2: os.makedirs(z+'/Boot File'); shutil.copy(exe,z+'/Boot File/')
    readme=re.sub(r' Boot\n(\s*)File/',r'\n\1Boot File/',readme)   # keep "Boot File/" on one line
    open(z+'/README.txt','w',newline='\r\n').write(readme)
    rel=os.path.join(ROOT,'PES2','Releases',VER); os.makedirs(rel,exist_ok=True)
    zf=f'{rel}/{N}.zip'
    if os.path.exists(zf): os.remove(zf)
    subprocess.run(['zip','-r','-X',zf,N],cwd=tmp,check=True,stdout=subprocess.DEVNULL,env=dict(os.environ,COPYFILE_DISABLE='1'))
    shutil.rmtree(tmp); print(zf)
if not NOPS2:
    r=subprocess.run(['python3',ROOT+'/work/pes2/mkhw.py'],capture_output=True,text=True); print(r.stdout.strip()); assert r.returncode==0,r.stderr
for g in G:
    if HF and not HOT(g['name']): continue   # unchanged in this hotfix
    build(g)
# release notes (Markdown and BBCode), in the style of the PES3/WE7 release
games=[('PES2','SLES-51114','768D7B3C'),('WE6','SLPM-62159','BE6878CC'),('WE6 Final Evolution','SLPM-62268','FF1313A7'),('WE6 International USA','SLUS-20623','59D4DF34')]
imp=['16:9 widescreen patch with correct sized UI/HUD elements; menus and backgrounds fill the 16:9 screen',
     ('(Optional) Camera patch with:',['TV1, TV2 and TV3 cameras zoomed out 31% and 25% more height','Close/Normal/Far/Wide cameras keep their original zoom']),
     '(Optional, PES2 PAL only) 60 Hz patch: the game runs in its NTSC 640x448 mode, with the HUD fitted to it; the intro movie stays at 50 Hz',
     '(PES2) Master League: the club flags of the club selection screen and the waving team flag show the right flags; list panels (e.g. the Master League schedule) show their entries whole',
     '(WE6 International USA) The main menu panel keeps its 4:3 shape and white frame',
     '(PES2, WE6, WE6 International USA) Two-digit scores (e.g. 0-10): the second team\'s flag stays next to the score',
     'Patched game executable for real PS2 consoles, with the patches built in (PES2 includes 60 Hz)']
md=['**Widescreen Patch for Pro Evolution Soccer 2 / Winning Eleven 6 (PS2)**','**(Status: %s released)**'%PV,'','Compatible games:','']
md+=['- %s (%s, CRC %s)'%x for x in games]+['- Compatible with PCSX2 Emulator for Windows/Linux/macOS, ARMSX2 Emulator for Android, and real PS2 consoles (patched executable)','',
     'Tested in ARMSX2 Emulator for macOS (the PS2 executables through the PS2 BIOS)','','Not tested in original PS2 consoles or ARMSX2 for Android','','Includes the following improvements:','']
bb=['[B]Widescreen Patch for Pro Evolution Soccer 2 / Winning Eleven 6 (PS2)','(Status: %s released)[/B]'%PV,'','Compatible games:','[LIST]']
bb+=['[*]%s (%s, CRC %s)'%x for x in games]+['[*]Compatible with PCSX2 Emulator for Windows/Linux/macOS, ARMSX2 Emulator for Android, and real PS2 consoles (patched executable)','[/LIST]','',
     'Tested in ARMSX2 Emulator for macOS (the PS2 executables through the PS2 BIOS)','','Not tested in original PS2 consoles or ARMSX2 for Android','','Includes the following improvements:','[LIST]']
for i in imp:
    if isinstance(i,tuple):
        md+=['- '+i[0]]+['  - '+s for s in i[1]]; bb+=['[*]'+i[0],'[LIST]']+['[*]'+s for s in i[1]]+['[/LIST]']
    else: md.append('- '+i); bb.append('[*]'+i)
bb.append('[/LIST]')
if NO60:
    for L in (md,bb): L[:]=[x for x in L if '60 Hz patch' not in x]
if NOPS2:
    for L in (md,bb):
        L[:]=[x.replace(', and real PS2 consoles (patched executable)',' and ARMSX2 Emulator for macOS').replace('Compatible with PCSX2 Emulator for Windows/Linux/macOS, ARMSX2 Emulator for Android and','Compatible with PCSX2 Emulator for Windows/Linux/macOS, ARMSX2 Emulator for Android, and')
               .replace(' (the PS2 executables through the PS2 BIOS)','').replace('Not tested in original PS2 consoles or ARMSX2 for Android','Not tested in ARMSX2 for Android')
               for x in L if 'Patched game executable' not in x]
rel=os.path.join(ROOT,'PES2','Releases',VER)
if HF:
    for L,item in ((md,'- '),(bb,'[*]')):
        k=next(n for n,x in enumerate(L) if 'Final Evolution' in x); L[k]=L[k]+' (no changes in this hotfix: use v0.6)'
open(f'{rel}/PES2_WE6_WidescreenPatch_{VER}_release.md','w').write('\n'.join(md)+'\n')
open(f'{rel}/PES2_WE6_WidescreenPatch_{VER}_release_bbcode.txt','w').write('\n'.join(bb)+'\n')
print(rel)
