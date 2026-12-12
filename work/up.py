import json,subprocess
def dec(s):
    o=[]
    for t in s.split(' '):
        if '~' in t:
            v,n=t.rsplit('~',1);o+=[v]*int(n)
        else:o.append(t)
    return o
def enc(c):
    out=[];i=0
    while i<len(c):
        j=i
        while j<len(c) and c[j]==c[i]:j+=1
        n=j-i
        out.append(c[i] if n==1 else f'{c[i]}~{n}');i=j
    return ' '.join(out)
st=json.load(open('latest_state.json'));b=dec(st['F']);assert len(b)==196
assert enc(b)==st['F']
e=[]
b[1]='20';b[4]='11';e.append(('2026-12-10T00:53:19.123Z',enc(b)))
e.append(('2026-12-10T00:57:57.128Z',enc(b)))
assert b[140]=='1/1';b[140]='NA';e.append(('2026-12-10T01:02:58.117Z',enc(b)))
# check vs browser-known prefix
assert e[0][1].startswith('Y 20 5 4 11 1 14 N~2 1 N 1')
H=[{'t':t,'F':F} for t,F in e]
print(subprocess.run(['python3','append_hist.py',json.dumps(H)],capture_output=True,text=True))
json.dump({'t':e[-1][0],'F':e[-1][1]},open('latest_state.json','w'))
print(len(e[-1][1]))
