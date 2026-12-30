# padpress.py <button> [secs]: hold a PES2 pad-1 button by rewriting the libpad buffers (0192F0D0/0192F100, +2 = buttons,
# active low) over PINE for <secs>, then release. Buttons: start cross circle tri square up down left right select
from pathlib import Path; REPO=str(Path(__file__).resolve().parents[2])  # the project folder
import sys,time,struct; sys.path.insert(0,REPO+'/work/tools'); import pine
B={'select':0,'start':3,'up':4,'right':5,'down':6,'left':7,'l2':8,'r2':9,'l1':10,'r1':11,'tri':12,'circle':13,'cross':14,'square':15}
n=0; v=0xFFFF&~(1<<B[sys.argv[1]]); s=pine.conn(); t=time.time()+float(sys.argv[2] if len(sys.argv)>2 else 0.3)
def w16(a,x): pine.tx(s,bytes([5])+struct.pack('<IH',a,x))
while time.time()<t:
    for a in (0x0192F0D2,0x0192F102,0x0192F182): w16(a,v)
    n+=1
for a in (0x0192F0D2,0x0192F102,0x0192F182): w16(a,0xFFFF)
print(n,"writes")
