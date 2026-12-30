import sys,re
for f in sys.argv[1:]:
    print('==',f); seen=set()
    for l in open(f):
        m=re.search(r' n(\d) x +(-?[\d.]+)\.\. *(-?[\d.]+) y +(-?[\d.]+)\.\. *(-?[\d.]+)',l)
        if not m: continue
        n=int(m.group(1)); x0,x1,y0,y1=map(float,m.groups()[1:])
        if x0<=2 or x1>=638 or (x1-x0)>=300:
            k=(n,x0,x1,y0,y1)
            if k in seen: continue
            seen.add(k); print('  n%d x %7.1f..%7.1f  y %6.1f..%6.1f'%k)
