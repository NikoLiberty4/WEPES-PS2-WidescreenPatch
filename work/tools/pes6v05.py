# pes6v05.py backupdir: PES6-family v0.5 changes (all 7 builds), applied to the desktop camera and widescreen pnaches.
#  camera:     Close/Normal/Far/Wide zoom-out 10% -> 5% (cave value 1300.0 -> 1361.9), plus the set-piece/cutscene zoom:
#              a hook on the focal setter divides the focal by 1.05 in every camera scene except none (0), kick-off (2) and
#              live play (3); entering such a scene snaps to -5%, returning to live play eases back (x0.995 per call).
#  widescreen: main-menu background fix (menu sprites at depth 1 with a corner past the 4:3 edge get the full-width stretch).
# Per-build addresses: focal setter, camera scene byte (camera type byte - 0x13), menu sprite routine return address.
import sys,os,re,struct,shutil
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import mips2
from pathlib import Path; REPO=str(Path(__file__).resolve().parents[2])  # the project folder
ROOT=REPO
B={'PES6ES':('SLES-54362_2D2AF931',0x1A5670,0x592730,0x1D8C48),'PES6':('SLES-54203_7D2AF924',0x1A5670,0x592730,0x1D8C48),
   'PES6FR':('SLES-54360_7DAE4259',0x1A5670,0x592730,0x1D8C48),'PES6DE':('SLES-54361_592B6A75',0x1A5670,0x592730,0x1D8C48),
   'PES6IT':('SLES-54204_6709D043',0x1A57B0,0x596A30,0x1D90F8),'WE10':('SLPM-66374_B6559BFF',0x1A09F0,0x572130,0x1CF0A8),
   'WEPES2007':('SLUS-21464_DE67BB91',0x1A5730,0x593DB0,0x1D9078)}
fh=lambda x:struct.unpack('<I',struct.pack('<f',x))[0]
F5=fh(1430/1.05); D=fh(1-1/1.05); E=fh(0.995)
J=lambda t:(2<<26)|(t>>2)
def setpiece(setter,scene):
    L=['lui at,0x0010','swc1 f1,-0x2100(at)','lwc1 f0,-0x20FC(at)',
       'lui v1,0x%04X'%(scene>>16),'lbu v1,0x%04X(v1)'%(scene&0xFFFF),'beq v1,zero,Z','addiu v1,v1,-2','sltiu v1,v1,2','bne v1,zero,EASE','nop',
       'lui v1,0x%04X'%(D>>16),'ori v1,v1,0x%04X'%(D&0xFFFF),'mtc1 v1,f0','b APPLY','nop',
       'EASE:','lui v1,0x%04X'%(E>>16),'ori v1,v1,0x%04X'%(E&0xFFFF),'mtc1 v1,f1','nop','mul.s f0,f0,f1','b APPLY','nop',
       'Z:','mtc1 zero,f0',
       'APPLY:','swc1 f0,-0x20FC(at)','mul.s f0,f12,f0','nop','sub.s f12,f12,f0','lwc1 f1,-0x2100(at)',
       'lui v1,0x4348','j 0x%X'%(setter+8),'mtc1 v1,f0']
    out,_=mips2.assemble(0xFF240,L); assert out[-1][0]<0xFF300
    cm={0xFF240:' (data at 000FDF00: saved f1, 000FDF04: zoom-out amount d)',0xFF250:' (camera scene)',
        0xFF268:' (set piece or cutscene: d = 1 - 1/1.05)',0xFF27C:' (live play: d *= 0.995)',0xFF2A0:' (focal -= focal * d)',
        0xFF2B0:' (the setter\'s first two instructions, then back)'}
    s=['',
"// Set pieces and cutscenes: every camera view (free kick, corner, goal kick, penalty, penalty shoot-out, replays, goal",
"// celebrations, kick-off intro, results screen...) zooms out 5%. All of them set their focal length through one routine at",
"// %08X; it now runs a check at 000FF240 first. The game's camera scene byte (%08X) tells the views apart: 3 is live"%(setter,scene),
"// play and 2 the kick-off (both keep the camera types' own zoom from above), 0 means no match camera (menus, edit mode).",
"// For every other scene the focal is divided by 1.05. When live play resumes after a set piece the camera keeps going",
"// without a cut, so the extra 5% is eased out over about a second instead of jumping back.",
'patch=1,EE,%08X,word,%08X //3C034348 (lui v1,0x4348 -> j 000FF240)'%(setter,J(0xFF240)),
'patch=1,EE,%08X,word,00000000 //44830000 (mtc1 v1,f0, now done at the end of the check)'%(setter+4)]
    s+=['patch=1,EE,%08X,word,%08X //00000000%s'%(a,w,cm.get(a,'')) for a,w in out]
    return s
def menufix(ra):
    L=['addiu t3,zero,1','lw t6,8(a0)','addiu t6,t6,-1','bne t6,zero,BACK','lui t7,0x%04X'%(ra>>16),'ori t7,t7,0x%04X'%(ra&0xFFFF),'bne ra,t7,BACK',
       'addu t6,a0,zero','addu t7,a2,zero',
       'LP:','beq t7,zero,BACK','lw t8,0(t6)','andi t8,t8,0xFFFF','addiu a3,t8,-0x7000','sltiu a3,a3,0x2001','beq a3,zero,ST',
       'addiu t7,t7,-1','b LP','addiu t6,t6,16','ST:','addiu t9,zero,1','BACK:','j 0xFF95C','nop']
    out,_=mips2.assemble(0xFFD00,L)
    s=['',
"// [UI] Main menu background: the full-screen background picture (orange streaks with a large, faint copy of the player",
"// painted in) is stretched to fill 16:9, but the sharp player picture and the light streaks drawn over it were squeezed",
"// to 4:3, so the faint copy showed up beside the sharp player (two heads). Menu sprites at depth 1 (routine %08X)"%ra,
"// with a corner past the 4:3 edge (x beyond +-256 px) now get the same full-width stretch as the background, so they line",
"// up with it again; the logo and menu items stay inside the 4:3 frame and keep their proportions. The rule above's",
"// \"addiu t3,zero,1\" at 000FF958 jumps to the check at 000FFD00 and returns to 000FF95C.",
'patch=1,EE,000FF958,word,%08X //240B0001 (j 000FFD00; was addiu t3,zero,1, now done there)'%J(0xFFD00)]
    s+=['patch=1,EE,%08X,word,%08X //00000000'%(a,w) for a,w in out]
    return s
bk=sys.argv[1]; os.makedirs(bk,exist_ok=True)
for d,(base,setter,scene,ra) in B.items():
    for kind in ('camera','widescreen'):
        p=f'{ROOT}/PES6/{d}/{base}_{kind}.pnach'; shutil.copy(p,f'{bk}/{d}_{kind}.pnach')
        t=open(p).read()
        if kind=='camera':
            assert 'Close, Normal, Far and Wide zoom out 10%' in t and '000FF240' not in t, p
            t=t.replace('Close, Normal, Far and Wide zoom out 10%','Close, Normal, Far and Wide zoom out 5%, and set pieces and cutscenes zoom out 5%')
            t=t.replace('for them the routine passes 1300.0 instead\n// (1430 / 1.1, a 10% wider view).','for them the routine passes 1361.9 instead\n// (1430 / 1.05, a 5% wider view).')
            t=t.replace('patch=1,EE,000FF21C,word,3C0244A2 //00000000 (v0 = 1300.0)','patch=1,EE,000FF21C,word,3C02%04X //00000000 (v0 = 1361.9)'%(F5>>16))
            t=t.replace('patch=1,EE,000FF220,word,34428000 //00000000','patch=1,EE,000FF220,word,3442%04X //00000000'%(F5&0xFFFF))
            assert '1300' not in t and '10%' not in t, p
            t=t.rstrip('\n')+'\n'+'\n'.join(setpiece(setter,scene))+'\n'
        else:
            if '000FFD00' in t: print(d,'widescreen already has the menu fix'); continue
            L=t.split('\n'); i=next(k for k,l in enumerate(L) if '000FFB8C' in l)
            while L[i+1].startswith('patch='): i+=1
            L[i+1:i+1]=menufix(ra); t='\n'.join(L)
        open(p,'w').write(t); print('updated',d,kind)
