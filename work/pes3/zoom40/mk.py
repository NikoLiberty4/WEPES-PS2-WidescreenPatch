# mk.py: add the TV zoom-out (TV1 1800 -> 1285.71, TV2/TV3 1760 -> 1256, i.e. /1.4) back to the PES3-family camera pnaches,
# keeping the current heights/aim. Hook, cave and kick-off lines come from bak_cam_p3_1010 (per-game addresses).
# These are the exact values that were still in the RAM of PES3 savestate 2, which NikoLiberty4 approved in the comparisons.
import sys,glob,os,re
from pathlib import Path; REPO=str(Path(__file__).resolve().parents[3])  # the project folder
W=REPO; out=sys.argv[1] if len(sys.argv)>1 else None
REP=[('3C0244CC //00000000 (v0 = 1636.36)','3C0244A0 //00000000 (v0 = 1285.71 = 1800/1.4)'),
     ('34428BA3 //00000000','3442B6DB //00000000'),
     ('3C0244C8 //3C0244DC','3C02449D //3C0244DC (TV2/TV3 1760 -> 1256)'),
     ('3C0344C8 //3C0344DC (TV2: 1760 -> 1600)','3C03449D //3C0344DC (TV2: 1760 -> 1256)'),
     ('3C0344C8 //3C0344E1 (TV3: 1600)','3C03449D //3C0344E1 (TV3: 1256)')]
for cur in sorted(glob.glob(W+'/PES3/*/*_camera.pnach')):
    b=os.path.basename(cur); old=[l for l in open(W+'/work/bak_cam_p3_1010/'+b) if l.startswith('patch') and ',short,' not in l]
    assert len(old)==24,b
    new=[]
    for l in old:
        for a,c in REP: l=l.replace(a,c)
        new.append(l)
    t=open(cur).read()
    assert '000FF2' not in t
    for a in ('3C0244CC','34428BA3','44C8'): assert not any(a in l for l in new),(b,a)
    t=t.replace('sit 5% higher and 10% closer and TV1 aims slightly lower','zoom out 40% from a camera 5% higher and 10% closer, with TV1 aimed slightly lower')
    t=t.replace('later; the zoom and the other cameras are unchanged','later; the other cameras are unchanged')
    t=t.replace('//               the play like the Broadcasting camera of PES4 and later; the zoom and the other cameras are unchanged.','//               the play like the Broadcasting camera of PES4 and later; the other cameras are unchanged.')
    t=t.replace('TV cameras 5% higher and 10% closer, TV1 aimed lower','TV cameras zoomed out 40%, 5% higher and 10% closer, TV1 aimed lower')
    t=t.replace("""//         PES4 and later; on the 16:9 screen they need no extra zoom-out, only a camera that is slightly higher and
//         closer.""","""//         PES4 and later, and on the 16:9 screen they show too little of the pitch.""")
    t=re.sub(r"// Change: TV1, TV2 and TV3 are 5% higher and 10% closer, and TV1 aims slightly lower: at kick-off the centre circle\n//         has the same size, shape and place on screen as in PES4, PES5 and PES6 with their camera patch \(the same gap\n//         above the radar\)\. The zoom of every camera and the Close, Normal, Far, Wide, Zoom and Vertical cameras are\n//         unchanged\.",
"""// Change: TV1, TV2 and TV3 show a 40% wider view from a camera 5% higher and 10% closer, and TV1 aims slightly
//         lower: at kick-off the centre circle has the same size, shape and place on screen as in PES4, PES5 and PES6
//         with their camera patch (the same gap above the radar). The Close, Normal, Far, Wide, Zoom and Vertical
//         cameras are unchanged.""",t)
    assert 'show a 40% wider view' in t,b
    t=t.replace("//         distance 16640 -> 14976.\n","""//         distance 16640 -> 14976. Zoom: the live-play focal length (lui v0,0x44E1 = 1800.0) is loaded by a call to a
//         small routine at 000FF200 that returns 1285.71 (1800/1.4) for TV1 and 1800 for the other types; TV2 and TV3
//         load their own 1760, now 1256 (1760/1.4), at five places; the pre-kickoff zoom target uses the same values.
""")
    assert 'Zoom: the live-play' in t,b
    lines=t.rstrip('\n').split('\n')
    t='\n'.join(lines)+'\n'+''.join(new)
    open(out+'/'+b if out else cur,'w').write(t)
    print(b,'ok')
