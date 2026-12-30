# mkrelease4.py <game|all> [version]: build <family>/Releases/<version>/<NAME>_WidescreenPatch_PCSX2_<version>.zip with a README (all 15 games)
import sys,os,shutil,subprocess,tempfile,re,textwrap,glob
from pathlib import Path; REPO=str(Path(__file__).resolve().parents[2])  # the project folder
ROOT=REPO
MAC='ARMSX2 (macOS)'
G={'pes3':dict(fam='pes3',first=['First release. The 3D fills the 16:9 screen; menus, boot screens and backgrounds reach the edges, and the HUD, text and icons keep their 4:3 proportions.','During play the scoreboard and the advantage icon move out toward the corners of the 16:9 screen, and the side radar of the vertical cameras moves out with them.','Optional patches: "Always 60 Hz (NTSC)", "Max level of detail" and "Broadcasting camera".'],cam='"TV1"',name='PES3',dir='PES3/PES3',base='SLES-51912_32DC1660',camdesc='The TV1, TV2 and TV3 cameras zoom out 40% from a camera 5% higher and 10% closer, with TV1 aimed slightly lower, so they frame the play like the Broadcasting camera of PES4 and later. The other cameras are unchanged.',
               title='Pro Evolution Soccer 3',region='PAL (Europe)',serial='SLES-51912',crc='32DC1660',tested=MAC),
   'pes3it':dict(fam='pes3',first='Made from the Pro Evolution Soccer 3 (PAL) patch v0.5 at the code addresses of this version',cam='"TV1"',name='PES3IT',dir='PES3/PES3IT',base='SLES-51915_1839DEA1',camdesc='The TV1, TV2 and TV3 cameras zoom out 40% from a camera 5% higher and 10% closer, with TV1 aimed slightly lower, so they frame the play like the Broadcasting camera of PES4 and later. The other cameras are unchanged.',
                 title='Pro Evolution Soccer 3 (Italian)',region='PAL (Italy)',serial='SLES-51915',crc='1839DEA1',
                 tested='Not tested in game. Ported from the PES3 (SLES-51912) patch to the code\n  addresses of this version'),
   'we7':dict(fam='pes3',first='Ported from the Pro Evolution Soccer 3 (PAL) patch v0.5 to the code addresses of this version',cam='"TV1"',name='WE7',dir='PES3/WE7',base='SLPM-62356_A5658C76',camdesc='The TV1, TV2 and TV3 cameras zoom out 40% from a camera 5% higher and 10% closer, with TV1 aimed slightly lower, so they frame the play like the Broadcasting camera of PES4 and later. The other cameras are unchanged.',
              title='World Soccer Winning Eleven 7',region='NTSC-J (Japan)',serial='SLPM-62356',crc='A5658C76',tested='ARMSX2 (macOS): live play, scoreboard, radar and main menu'),
   'we7le':dict(fam='pes3',first='Ported from the Pro Evolution Soccer 3 (PAL) patch v0.5 to the code addresses of this version',cam='"TV1"',name='WE7LE',dir='PES3/WE7LE',base='SLPM-65498_BBE23D6E',camdesc='The TV1, TV2 and TV3 cameras zoom out 40% from a camera 5% higher and 10% closer, with TV1 aimed slightly lower, so they frame the play like the Broadcasting camera of PES4 and later. The other cameras are unchanged.',
                title='World Soccer Winning Eleven 7 International',region='NTSC-J (Japan)',serial='SLPM-65498',crc='BBE23D6E',tested='ARMSX2 (macOS): live play, scoreboard, radar and main menu'),
   'we7us':dict(fam='pes3',first='Ported from the Pro Evolution Soccer 3 (PAL) patch v0.5 to the code addresses of this version',cam='"TV1"',name='WE7US',dir='PES3/WE7US',base='SLUS-20863_E851F797',camdesc='The TV1, TV2 and TV3 cameras zoom out 40% from a camera 5% higher and 10% closer, with TV1 aimed slightly lower, so they frame the play like the Broadcasting camera of PES4 and later. The other cameras are unchanged.',
                title='World Soccer Winning Eleven 7 International',region='NTSC-U (USA, English/Spanish)',serial='SLUS-20863',crc='E851F797',tested='ARMSX2 (macOS): live play, scoreboard, radar and main menu'),
   'pes4':dict(fam='pes4',name='PES4',dir='PES4/PES4',base='SLES-52760_2E68B673',cam='"Broadcasting"',
               title='Pro Evolution Soccer 4',region='PAL (Europe)',serial='SLES-52760',crc='2E68B673',tested=MAC),
   'we8':dict(fam='we8port',name='WE8',dir='PES4/WE8',base='SLPM-65657_DA5E3804',cam='"Broadcasting"',src='PES4',
              title='World Soccer Winning Eleven 8',region='NTSC-J (Japan)',serial='SLPM-65657',crc='DA5E3804',tested=MAC),
   'we8le':dict(fam='we8port',name='WE8LE',dir='PES4/WE8LE',base='SLPM-65788_0468C10A',cam='"Broadcasting"',src='PES4',
                title='Winning Eleven 8 Liveware Evolution',region='NTSC-J (Japan)',serial='SLPM-65788',crc='0468C10A',tested=MAC),
   'we8i':dict(fam='we8port',name='WE8I',dir='PES4/WE8I',base='SLUS-21117_8B645E10',cam='"Broadcasting"',src='PES4',
               title='World Soccer Winning Eleven 8 International',region='NTSC-U (USA, English/Spanish)',serial='SLUS-21117',crc='8B645E10',tested=MAC),
   'pes5':dict(fam='pes5',crowd='seats',name='PES5',dir='PES5/PES5',cam='"Broadcasting" ("TV 1" in Spanish)',base='SLES-53544_83D55674',
               title='Pro Evolution Soccer 5',region='PAL (Europe)',serial='SLES-53544',crc='83D55674',tested='ARMSX2 (macOS) and ARMSX2 (Android)'),
   'we9':dict(fam='pes5',crowd='seats',name='WE9',dir='PES5/WE9',cam='"Broadcasting"',base='SLPM-66009_48CC9C58',
              title='World Soccer Winning Eleven 9',region='NTSC-J (Japan)',serial='SLPM-66009',crc='48CC9C58',tested=MAC),
   'we9le':dict(fam='pes5',crowd='seats',name='WE9LE',dir='PES5/WE9LE',cam='"Broadcasting"',base='SLKA-25359_E0AE3D96',
                title='Winning Eleven 9 Liveware Evolution',region='NTSC-K (Korea)',serial='SLKA-25359',crc='E0AE3D96',tested=MAC),
   'we9us':dict(fam='portnew',crowd='seats',name='WE9US',dir='PES5/WE9US',cam='"Broadcasting"',base='SLUS-21220_4429BEFE',src='PES5',
                title='World Soccer Winning Eleven 9',region='NTSC-U (USA, English/Spanish)',serial='SLUS-21220',crc='4429BEFE',tested=MAC),
   'pes6es':dict(fam='pes6',crowd=True,name='PES6ES',dir='PES6/PES6ES',base='SLES-54362_2D2AF931',cam='"Broadcasting" ("TV 1" in Spanish)',
                 title='Pro Evolution Soccer 6 (Spanish)',region='PAL (Europe, Spanish)',serial='SLES-54362',crc='2D2AF931',tested=MAC),
   'pes6en':dict(fam='pes6',crowd=True,name='PES6',dir='PES6/PES6',base='SLES-54203_7D2AF924',cam='"Broadcasting"',
                 title='Pro Evolution Soccer 6 (English)',region='PAL (Europe, English)',serial='SLES-54203',crc='7D2AF924',
                 tested='ARMSX2 (macOS). Made from the Spanish PES6 patch (SLES-54362);\n  only the 60 Hz patch needed different addresses'),
   'we10':dict(fam='pes6',crowd=True,name='WE10',dir='PES6/WE10',base='SLPM-66374_B6559BFF',cam='"Broadcasting"',
               title='World Soccer Winning Eleven 10',region='NTSC-J (Japan)',serial='SLPM-66374',crc='B6559BFF',tested=MAC),
   'wepes2007':dict(fam='portnew',crowd=True,name='WEPES2007',dir='PES6/WEPES2007',base='SLUS-21464_DE67BB91',cam='"Broadcasting"',src='PES6 (Spanish)',
                    title='Winning Eleven: Pro Evolution Soccer 2007',region='NTSC-U (USA)',serial='SLUS-21464',crc='DE67BB91',tested=MAC),
   'pes4it':dict(first='Ported from the Pro Evolution Soccer 4 (PAL) patch v0.5',fam='we8port',name='PES4IT',dir='PES4/PES4IT',base='SLES-52800_F44E20C2',cam='"Broadcasting"',src='PES4',
                 title='Pro Evolution Soccer 4 (Italian)',region='PAL (Italy)',serial='SLES-52800',crc='F44E20C2',tested='Not tested in game. Ported from the PES4 (SLES-52760) patch to the code\n  addresses of this version'),
   'pes5it':dict(first='Made from the Pro Evolution Soccer 5 (PAL) patch v0.5',fam='portnew',crowd='seats',name='PES5IT',dir='PES5/PES5IT',cam='"Broadcasting"',base='SLES-53545_BFFE582D',src='PES5',
                 title='Pro Evolution Soccer 5 (Italian)',region='PAL (Italy)',serial='SLES-53545',crc='BFFE582D',tested='Not tested in game. Made from the PES5 (SLES-53544) patch: every address\n  it patches holds the same code in this version'),
   'pes6fr':dict(first='Made from the PES6 (English) patch v0.5',fam='portnew',crowd=True,name='PES6FR',dir='PES6/PES6FR',base='SLES-54360_7DAE4259',cam='"Broadcasting"',src='PES6 (English)',
                 title='Pro Evolution Soccer 6 (French)',region='PAL (France)',serial='SLES-54360',crc='7DAE4259',tested='Not tested in game. Made from the PES6 English (SLES-54203) patch: every address\n  it patches holds the same code in this version'),
   'pes6de':dict(first='Made from the PES6 (English) patch v0.5',fam='portnew',crowd=True,name='PES6DE',dir='PES6/PES6DE',base='SLES-54361_592B6A75',cam='"Broadcasting"',src='PES6 (English)',
                 title='Pro Evolution Soccer 6 (German)',region='PAL (Germany)',serial='SLES-54361',crc='592B6A75',tested='Not tested in game. Made from the PES6 English (SLES-54203) patch: every address\n  it patches holds the same code in this version'),
   'pes6it':dict(first='Ported from the PES6 (English) patch v0.5',fam='portnew',crowd=True,name='PES6IT',dir='PES6/PES6IT',base='SLES-54204_6709D043',cam='"Broadcasting"',src='PES6 (English)',
                 title='Pro Evolution Soccer 6 (Italian/Polish, v2.00)',region='PAL (Europe, Italian/Polish)',serial='SLES-54204',crc='6709D043',tested='Not tested in game. Ported from the PES6 English (SLES-54203) patch to the code\n  addresses of this version'),
   'pes2008':dict(fam='pes2008',crowd=True,name='PES2008',dir='PES2008/PES2008US',base='SLUS-21685_0109EF97',cam='"Broadcasting"',
                  title='Pro Evolution Soccer 2008',region='NTSC-U (USA)',serial='SLUS-21685',crc='0109EF97',tested=MAC),
   'pes2008eu':dict(fam='port2008',crowd=True,name='PES2008EU',dir='PES2008/PES2008EU',base='SLES-54913_99D51FA8',cam='"Broadcasting"',
                    title='Pro Evolution Soccer 2008 (Europe)',region='PAL (Europe, English/Spanish)',serial='SLES-54913',crc='99D51FA8',tested=MAC),
   'we2008':dict(fam='port2008',crowd=True,name='WE2008',dir='PES2008/WE2008',base='SLPM-66885_BF410FEB',cam='"Broadcasting"',
                 title='World Soccer Winning Eleven 2008',region='NTSC-J (Japan, English/Japanese)',serial='SLPM-66885',crc='BF410FEB',tested=MAC)}

def W(c): return '\n'.join(textwrap.wrap(c,74,initial_indent='- ',subsequent_indent='  '))
CAMCH='New optional patch "Broadcasting camera": the Broadcasting, Broadcasting 2 and Broadcasting 3 cameras zoom out 40% from a 25% higher camera, and the Close, Normal, Far and Wide cameras zoom out 10%.'
RADAR='The side radar of the vertical cameras sits further out, lined up with the scoreboard crests.'
PITCH='"Max level of detail" also keeps the pitch texture sharp in the distance.'
ANDCAM='The Android file now includes the Broadcasting camera.'
ROOF4={'pes5':'The stadium roof is hidden again during play, as in the original game. In v0.3 it could block the view with some cameras.',
       'pes6':'Stand corners at the sides of the 16:9 screen no longer vanish when the camera moves. The roof and the main stand behind the camera are still hidden during play, as in the original game.'}
CH4={'pes5':[ROOF4['pes5'],CAMCH,'"Wide camera like PES6" is now part of the "Broadcasting camera" patch, so there is one camera option instead of two.',RADAR,ANDCAM],
     'pes6':[ROOF4['pes6'],CAMCH,RADAR,PITCH,ANDCAM],
     'pes2008':['Stand corners, end stands and ad boards at the sides of the 16:9 screen no longer vanish when the camera moves. The roof and the main stand behind the camera are still hidden during play, as in the original game.',CAMCH,RADAR,PITCH,ANDCAM],
     'pes4':['First release. The menus fill the 16:9 screen with their text and icons kept at 4:3 proportions; the scoreboard and set-piece icon move out to the corners during play.',
             'Optional patches: "Always 60 Hz (NTSC)", "Max level of detail" and "Broadcasting camera". The Broadcasting camera patch also keeps the stand ends and corners at the sides of the 16:9 screen visible (the roof and the main stand behind the camera are still hidden during play, as in the original game).'],
     'we8port':['First release, ported from the Pro Evolution Soccer 4 (PAL) patch v0.4, with all its fixes and the "Max level of detail" and "Broadcasting camera" options.'],
     'portnew':None}
CH4['port2008']=CH4['pes2008']
CH4['pes3']=None
# hotfixes on top of v0.4 (version argument v0.4-hotfixN; shown as "v0.4 Hotfix N")
HF1=['Kit selection screen: the blue and pink panels behind the kits now reach the edges of the 16:9 screen.',
     'Broadcasting camera patch: the camera no longer jumps out just before kick-off (when the team flags appear). The kick-off zoom-in now ends at the same zoom as live play.']
HF2=['Goal replays: the L1/R1 and arrow icons at the top right stay inside their black boxes again (they were moved with the scoreboard).',
     'The clock seconds no longer appear for a moment at the old 4:3 position (e.g. on a goal kick); they stay in the moved scoreboard.']
HF1C=[HF1[1]]   # PES5, PES6 and PES2008 families: only the camera fix
HF={'v0.4-hotfix1':dict(pes4=HF1,we8port=HF1,pes5=HF1C,portnew=HF1C,pes6=HF1C,pes2008=HF1C,port2008=HF1C),'v0.4-hotfix2':{'pes4':HF2,'we8port':HF2}}
CH3={'pes5':['The Normal (Medium/Long zoom) and Wide cameras show the crowd instead of empty seats ("Max level of detail" option).',
            'The "Stoppage Time" / "Tiem. extra" label in added time now sits where the clock is.',
            'New optional patch "Wide camera like PES6": the Wide camera shows the far stand and crowd.','Stand corners and ad boards at the sides of the 16:9 screen no longer vanish when the camera moves.'],
     'pes6':['The Normal (Medium/Long zoom) and Wide cameras show the 3D crowd instead of a flat crowd texture ("Max level of detail" option).','Ad boards at the sides of the 16:9 screen no longer vanish when the camera moves.'],
     'pes2008':['The Normal (Medium/Long zoom) and Wide cameras show the 3D crowd instead of a flat crowd texture ("Max level of detail" option).',
                'The menu help line scrolls along the whole help bar, and the "?" icon sits at the left end of the bar.',
                'The dark bar behind the button prompts in the replay menu is back.',
                'On the option file save screen, the glow behind the header ("Guardar Archivo de opciones" in Spanish) no longer stretches to the left edge.','The help bar also keeps its rounded ends and "?" icon in menus opened from the pause menu (e.g. Button Configuration).'],
     'port2008':['First release, ported from the PES2008 (USA) patch v0.3, with all its fixes: the 3D crowd with the Normal and Wide cameras, the full-width menu help line, the replay menu bar and the option file screen header.']}

# v0.5 (2026-11-12, all games): camera 35% / 5%; PES6 family also the main-menu fix
P6={'pes6es','pes6en','we10','wepes2007','pes6fr','pes6de','pes6it'}
CH5=['The Broadcasting, Broadcasting 2 and Broadcasting 3 cameras now zoom out 35% instead of 40% ("Broadcasting camera" option).',
     'Close, Normal, Far and Wide cameras now zoom out 5% instead of 10% ("Broadcasting camera" option).']
CH5X={f:['Close camera: the far half of the pitch now also uses the full-size grass texture ("Max level of detail" option); before, only the near half was sharp.'] for f in ('pes2008','port2008')}
CH5P6=CH5+['Main menu: the player picture no longer appears twice; it now lines up with the faint copy of the player in the background picture.']
CH6=['New: a patched game executable (Boot File folder) for real PS2 consoles, with the patches built in.',
     'The explanations inside the pnach files are reorganised: every change has a numbered heading with what it fixes, what you see and how it works.']
CH6P3=['The TV1, TV2 and TV3 cameras now zoom out 40% from a camera 5% higher and 10% closer, with TV1 aimed slightly lower, instead of zooming out 35% from a 25% higher camera, so they frame the play like the Broadcasting camera of PES4 and later.']
def build(key,ver):
    g=G[key]; fam=g['fam']; b=g['base']; src=os.path.join(ROOT,g['dir'])
    pv=ver.replace('-hotfix',' Hotfix ')
    N='%s_WidescreenPatch_PCSX2_%s'%(g['name'],ver); head='%s Widescreen Patch %s'%(g['name'],pv)
    HZ=os.path.exists(f'{src}/{b}_60Hz.pnach'); WC=os.path.exists(f'{src}/{b}_widecamera.pnach')
    AF=f'{src}/android/{b}.pnach'; AND=os.path.exists(AF)
    ch4=CH4[fam] or ['First release, ported from the %s patch v0.4, with all its fixes and options.'%g.get('src')]
    if not AND: ch4=[c for c in ch4 if c!=ANDCAM]
    CHV=[('v0.4',ch4),('v0.3',CH3.get(fam))]
    if g.get('first'):
        # regional builds first released at a later version: one entry, nothing earlier
        CHV=[(pv,g['first'] if isinstance(g['first'],list) else [g['first']+', with all its fixes and options. First release for this version of the game.'])]
    elif ver in ('v0.5','v0.6'):
        # v0.5 on top of every v0.4 hotfix this family got, newest first
        hf=[('v0.4 Hotfix %d'%k,HF['v0.4-hotfix%d'%k][fam]) for k in (2,1) if fam in HF.get('v0.4-hotfix%d'%k,{})]
        CHV=[('v0.5',(CH5P6 if key in P6 else CH5)+CH5X.get('pes2008' if key in P6 else fam,[]))]+hf+CHV
    if ver=='v0.6':
        if g.get('first'): CHV=[('v0.5',g['first'] if isinstance(g['first'],list) else [g['first']+', with all its fixes and options. First release for this version of the game.'])]
        CHV.insert(0,('v0.6',CH6+(CH6P3 if fam=='pes3' else [])))
    elif ver in HF:
        # a hotfix README lists every hotfix of its base version up to this one, newest first
        base,n=ver.split('-hotfix'); assert fam in HF[ver], (key,ver)
        for k in range(1,int(n)+1): CHV.insert(0,(base+' Hotfix %d'%k,HF[base+'-hotfix%d'%k][fam]))
    PS2=ver>='v0.6'; NOLOD=False
    if PS2:
        # PES3-PES2008 families: <game>/Boot File/Better LOD/ and Original LOD/ (hw/mkhw_all.py); the others: <game>/<exe>
        exd=f'{src}/Boot File/Better LOD' if os.path.isdir(f'{src}/Boot File/Better LOD') else src
        exe=[f for f in os.listdir(exd) if re.fullmatch(r'[A-Z]{4}_\d{3}\.\d{2}',f)][0]; EX=f'{exd}/{exe}'
        ed=open(EX,'rb').read(); ecrc=0
        for i in range(0,len(ed)//4*4,4): ecrc^=int.from_bytes(ed[i:i+4],'little')
        built=['widescreen']+['60 Hz']*(HZ and key!='we9us')+['max level of detail','Broadcasting camera']
        built=', '.join(built[:-1])+' and '+built[-1]
        # PES3 family: a second executable without max level of detail
        EX2=f'{src}/Boot File/Original LOD/{exe}'; NOLOD=os.path.exists(EX2)
        if NOLOD:
            ed2=open(EX2,'rb').read(); ecrc2=0
            for i in range(0,len(ed2)//4*4,4): ecrc2^=int.from_bytes(ed2[i:i+4],'little')
            built2=', '.join(x for x in built.replace(' and ',', ').split(', ') if x!='max level of detail')
            built2=built2.rsplit(', ',1)[0]+' and '+built2.rsplit(', ',1)[1]
    changes=''.join('\n\nChanges in %s\n%s\n'%(v,'-'*len('Changes in '+v))+'\n'.join(W(c) for c in ch) for v,ch in CHV if ch)
    desk=['  %s_widescreen.pnach  Widescreen (always on)'%b]
    if HZ: desk+=['  %s_60Hz.pnach        Optional: "Always 60 Hz (NTSC)"'%b,
                  '                                        The game boots at 60 Hz and the PAL/NTSC',
                  '                                        selector is never shown.']
    desk+=['  %s_LOD.pnach         Optional: "Max level of detail"'%b,
           '                                        Players always use their most detailed',
           '                                        model, even with the camera far away.']
    if g.get('crowd')=='seats': desk+=['                                        The Normal and Wide cameras also show',
                                       '                                        the crowd, like Broadcasting (instead',
                                       '                                        of empty seats).']
    elif g.get('crowd'): desk+=['                                        The Normal and Wide cameras also show',
                                '                                        the 3D crowd, like Broadcasting',
                                '                                        (instead of a flat crowd texture).']
    if WC: desk+=['  %s_widecamera.pnach  Optional: "Wide camera like PES6"'%b,
                  '                                        The Wide camera follows play up to the',
                  '                                        far touchline and shows the stands, like',
                  '                                        the PES6 Wide camera.']
    c23='"Broadcasting 2" and "Broadcasting 3"'+(' ("TV 2"/"TV 3" in Spanish)' if 'TV 1' in g['cam'] else '')
    camdesc=f'The {g["cam"]}, {c23} cameras zoom out 35% from a 25% higher camera. The Close, Normal, Far and Wide cameras zoom out 5%.'
    if g.get('camdesc'): camdesc=g['camdesc']
    if g.get('crowd')=='seats': camdesc+=' The Wide camera also follows play up to the far touchline and shows the stands, like the PES6 Wide camera.'
    if fam in ('pes4','we8port'): camdesc+=' It also keeps the stand ends and corners at the sides of the 16:9 screen visible.'
    desk+=['  %s_camera.pnach      Optional: "Broadcasting camera"'%b]+['                                        '+l for l in textwrap.wrap(camdesc,40)]
    opts=['"Always 60 Hz (NTSC)"']*HZ+['"Max level of detail"']+['"Wide camera like PES6"']*WC+['"Broadcasting camera"']
    opts=', '.join(opts[:-1])+' and/or '+opts[-1]
    opts='\n   '.join(textwrap.wrap('Patches, then tick '+opts+'.',72))[len('Patches, then tick '):-1]
    sec=['widescreen']+['60 Hz']*HZ+['max level of detail']+['Wide camera like PES6']*WC+['Broadcasting camera']
    nfiles=['two','three','four','five'][HZ+WC+1]
    if AND:
        # sections actually present in the android file, in order
        at=open(AF).read()
        asec=['widescreen']+[s for s,k in [('60 Hz','Always 60 Hz'),('max level of detail','Max level of detail'),('Wide camera like PES6','Wide camera like PES6'),('Broadcasting camera','Broadcasting camera')] if re.search(r'^// SECTION \d+ - \[[^\]]+\] '+re.escape(k),at,re.M|re.I)]
        nws=len(re.findall(r'^// SECTION \d+ - (?!.*\(OPTIONAL)',at,re.M))   # widescreen sections (the rest are optional)
        allin='\n                                        '.join(textwrap.wrap(', '.join(asec[:-1])+' and '+asec[-1]+' in a single file.',40,initial_indent=' '*12))[12:]
        on=asec[1:]
        optnote=('\n'.join(textwrap.wrap('The '+(', '.join(on[:-1])+' and '+on[-1] if len(on)>1 else on[0])+(' options are' if len(on)>1 else ' option is')+' always on in this file.',72))+'\n'+
                 '\n'.join(textwrap.wrap(('To leave one out, open the file in a text editor and delete its section: from its "// SECTION" banner down to the next banner, or to the end of the file.'
                  if len(on)>1 else
                  'To leave it out, open the file in a text editor and delete its section: from its "// SECTION" banner to the end of the file.')+
                  ' Sections 1 to %d are the widescreen patch and must stay.'%nws,72)))
        andzip=f'\n\nAndroid/   for ARMSX2 on Android\n  {b}.pnach             All-in-one: {allin}'
        andsec=f'''

ARMSX2 on Android
-----------------
ARMSX2 on Android only loads one patch file per game, so use the single
all-in-one file.

1. Copy Android/{b}.pnach into the "patches" folder inside
   ARMSX2's data folder (the folder you chose when you first set up the
   app). Do not rename it.
2. Turn off the emulator's own widescreen patches setting, if it is on.
3. Start the game.

{optnote}'''
        plat='PCSX2 and ARMSX2'
    else:
        andzip=andsec=''; plat='PCSX2 and ARMSX2 (macOS)'
    if PS2:
        ps2zip=('\n\nBoot File/ for a real PS2 console\n  %-38s%s'%(exe,'\n                                        '.join(textwrap.wrap('The game executable with '+built.replace('60 Hz','60~Hz')+' built in.',40)))).replace('60~Hz','60 Hz')
        if NOLOD:
            col=lambda t:'\n                                        '.join(textwrap.wrap(t.replace('60 Hz','60~Hz'),40)).replace('60~Hz','60 Hz')
            ps2zip=('\n\nBoot File/ for a real PS2 console (use one of the two)\n  %-38s%s\n  %-38s%s'%('Better LOD/'+exe,col('The game executable with '+built+' built in.'),
                    'Original LOD/'+exe,col('The same with the game\'s original level of detail ('+built2+').')))
        step2=textwrap.fill('2. Replace the file '+exe+' in the root of the ISO with the one from the '+('"Better LOD" or "Original LOD" folder' if NOLOD else 'Boot File folder')+', using an ISO editor (for example UltraISO or PowerISO on Windows). The new file fits in the same space on the disc as the original.',75,subsequent_indent='   ')
        crcp=textwrap.fill(('The patched executables have different CRCs (with LOD %08X, without LOD %08X), so emulators do not load the pnach files on top of them. Do not use them together with the pnach files.'%(ecrc,ecrc2) if NOLOD else 'The patched executable has a different CRC (%08X), so emulators do not load the pnach files on top of it. Do not use it together with the pnach files.'%ecrc)+' To play the patched ISO in an emulator, set the aspect ratio to 16:9 yourself (the pnach files normally do that).',75)
        ps2sec='\n\n\nReal PS2 console\n----------------\n'+'\n'.join(textwrap.wrap(('The Boot File folder has two versions of the game\'s own executable, with the patches above built in. Boot\xa0File/Better\xa0LOD/'+exe+' has '+built+'. Boot\xa0File/Original\xa0LOD/'+exe+' has '+built2+': it keeps the game\'s original level of detail. Max level of detail makes the console draw more detail in the distance, which may slow a real PS2 down. Use one of them. There is nothing to switch on or off.'+(' Both run the game at 60 Hz (NTSC 640x448), so the TV must accept a 60 Hz signal (most PAL TVs do).' if HZ and key!='we9us' else '')) if NOLOD else ('Boot File/'+exe+" is the game's own executable with the patches above built in ("+built+'). There is nothing to switch on or off.')+(' It runs the game at 60 Hz (NTSC 640x448), so the TV must accept a 60 Hz signal (most PAL TVs do).' if HZ and key!='we9us' else ''),75))+f'''

1. Make an ISO image of your own disc of this game (serial {g['serial']}).
{step2}
3. Play the ISO with Open PS2 Loader (OPL), or burn it to a disc for a
   console that can play it.
4. Set your TV to its 16:9 (full or wide) picture mode. The PS2 sends the
   16:9 picture squeezed into a normal 4:3 signal, and the TV stretches it.

{crcp}'''
        ps2sec=re.sub(r' 60\nHz ',r'\n60 Hz ',ps2sec)   # keep "60 Hz" on one line
        ps2sec=ps2sec.replace('\xa0',' ')   # the boot file paths were kept unbroken while wrapping
        ps2note='''- The PS2 executable was tested in ARMSX2 (macOS), booting the patched ISO
  through the PS2 BIOS. It has not been tested on a real PS2 console yet.
'''
    else: ps2zip=ps2sec=ps2note=''
    readme=f'''{head}
by NikoLiberty4
{'='*len(head)}

16:9 widescreen for {g['title']} (PS2) in {plat}.
The 3D picture fills the 16:9 screen. The HUD and menus keep their original
4:3 shape instead of being stretched. Backgrounds and full-width bars still
fill the screen.{changes}

Supported game
--------------
{g['title']}, {g['region']}: serial {g['serial']}, CRC {g['crc']}.
Other versions will not load these files. To check the CRC in PCSX2:
right-click the game in the game list > Properties > Summary.


What's in the ZIP
-----------------
Desktop/   for Windows, Linux and macOS (PCSX2, or ARMSX2 on macOS)
{chr(10).join(desk)}{andzip}{ps2zip}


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
   Patches, then tick {opts}.
6. Start the game. When the patches load, a message such as
   "X game patches are active" appears at the top of the screen.

Tip: for the intro and other videos, set Game Properties > Graphics >
"FMV Aspect Ratio Override" to "Auto Standard (4:3/3:2 Progressive)".
This shows them at 4:3 instead of stretched.{andsec}{ps2sec}


Notes
-----
- {g['tested'] if g['tested'].startswith('Not tested') else 'Tested in '+g['tested']}.
{ps2note}- The patch puts new code in memory at RANGE, an area some
  loaders and cheat engines also use.
'''
    files=['widescreen']+['60Hz']*HZ+['LOD']+['widecamera']*WC+['camera']
    A=sorted(int(m,16) for s in files for m in re.findall(r'patch=1,EE,(000F[0-9A-F]{4}),',open(f'{src}/{b}_{s}.pnach').read()))
    readme=readme.replace('RANGE','%08X-%08X'%(A[0],A[-1]+3))
    tmp=tempfile.mkdtemp(); d=os.path.join(tmp,N); os.makedirs(d+'/Desktop')
    for s in files: shutil.copy(f'{src}/{b}_{s}.pnach',d+'/Desktop/')
    if AND: os.makedirs(d+'/Android'); shutil.copy(AF,d+'/Android/')
    if PS2 and NOLOD:
        os.makedirs(d+'/Boot File/Better LOD'); shutil.copy(EX,d+'/Boot File/Better LOD/'); os.makedirs(d+'/Boot File/Original LOD'); shutil.copy(EX2,d+'/Boot File/Original LOD/')
    elif PS2: os.makedirs(d+'/Boot File'); shutil.copy(EX,d+'/Boot File/')
    readme=re.sub(r' Boot\n(\s*)File/',r'\n\1Boot File/',readme)   # keep "Boot File/" on one line
    open(d+'/README.txt','w',newline='\r\n').write(readme)
    rel=os.path.join(ROOT,*g['dir'].split('/')[:2],'Releases',ver); os.makedirs(rel,exist_ok=True)
    z=f'{rel}/{N}.zip'
    if os.path.exists(z): os.remove(z)
    subprocess.run(['zip','-r','-X',z,N],cwd=tmp,check=True,stdout=subprocess.DEVNULL,env=dict(os.environ,COPYFILE_DISABLE='1'))
    shutil.rmtree(tmp); print(z)

ver=sys.argv[2] if len(sys.argv)>2 else 'v0.4'
for k in (G if sys.argv[1]=='all' else [sys.argv[1]]): build(k,ver)
# release notes (.md + BBCode) per family, from v0.6 on (tools/mknotes4.py)
if sys.argv[1]=='all' and ver>='v0.6' and '-hotfix' not in ver: subprocess.run(['python3',os.path.join(os.path.dirname(os.path.abspath(__file__)),'mknotes4.py'),ver],check=True)
