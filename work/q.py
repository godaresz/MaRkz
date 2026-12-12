import json,subprocess,sys
D='2026-12-11T'
ext=("06:36:32.661 06:37:33.673 06:38:20.675 06:39:22.671 06:40:16.671 06:41:21.667 06:42:17.668 06:42:53.667").split()
DL=[26, 26, 26, 26, 26, 26, 26, 26]
W4='N 1 Y 4 Y Y N Y Y Y N/N N N N'.split();W5N='1 2 Y 8 18 6 1 Y Y Y N/N N N N'.split();W9='N 2 Y 8 14 8 1 Y Y Y N/N 2 N N'.split();W11='N 2 Y 8 14 6 1 Y Y Y N/N 1 N N'.split();W10='N 2 Y 8 14 6 1 Y Y Y N/N 2 N N'.split();W8='N 2 Y 8 14 10 1 Y Y Y N/N 2 N N'.split();W7='N 2 Y 8 16 10 1 Y Y Y N/N 2 N N'.split();W6='N 2 Y 8 16 9 1 Y Y Y N/N 2 N N'.split();W5c='1 2 Y 8 16 9 1 Y Y Y N/N N N N'.split();W5b='1 2 Y 8 16 10 1 Y Y Y N/N N N N'.split();W5='1 2 Y 8 18 10 1 Y Y Y N/N N N N'.split()
W4b=W4[:5]+['19']+W4[6:]
E=[]
for i,t in enumerate(ext):
    d=DL[i]
    F=(W4 if i<0 else W4b) if d==24 else W11 if d==25 else ['-x']*10+['-x/-x']+['-x']*3 if d==26 else ['ERR']*14
    E.append({'t':'2026-12-12T'+t+'Z','d':d,'m':0,'F':F})
S='ERR ERR 5 2 N 9 1 N N N N 2 N 2 1 N -x ERR ERR ERR ERR ERR'.split();S2='ERR ERR 5 N N 9 1 N N N N 2 N 2 1 N -x ERR ERR ERR ERR ERR'.split()
S3='ERR ERR NA N N 9 1 N N N N 2 N 2 1 N -x ERR ERR ERR ERR ERR'.split()
C=[{'t':'2026-12-12T'+t+'Z','V':'ERR ERR NA 1 N 9 6 N N N N 2 N 2 1 N -x ERR ERR ERR ERR ERR'.split()} for t in '06:39:38.663'.split()]
NEWF=open('/tmp/newF.txt').read().strip()
st=json.load(open('latest_state.json'));print(list(st.keys()) if isinstance(st,dict) else type(st))
F={n:open('/tmp/%s.txt'%n).read().strip() for n in ('F541',)}
H=[{'t':'2026-12-12T'+t+'Z','F':F[n]} for t,n in ()]
json.dump(E,open('/tmp/e.json','w'));json.dump(C,open('/tmp/c.json','w'));json.dump(H,open('/tmp/h.json','w'))

