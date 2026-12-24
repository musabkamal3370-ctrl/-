import json,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
T=json.load(open('timeline.json'));J=[]
for s in T['shots']:
    for k,a in ([('',s['a'])] if 'src' in s['a'] else [(k,s['a'][k]) for k in 'sj' if isinstance(s['a'].get(k),dict)]):
        if a['src'] in 'vf': J.append((s['t'],s['e']-s['t']+.9,a))
def f(j):
    t,d,a=j;p=f"dl/{a['id']}.mp4" if a['src']=='v' else f"vid/fly_{a['id']}.mp4"
    v=cv2.VideoCapture(p);v.set(0,max(0,a['at']-3)*1000);r=a.get('rate',1);o=None;C=[];n=0
    pre=min(3,a['at'])
    while n<(pre+d*r+3)*25:
        ok,x=v.read()
        if not ok:C.append(('EOF',round(n/25-pre,2)));break
        x=cv2.resize(x[:800,:1550],(64,36),interpolation=3).astype(int)
        if o is not None and np.abs(x-o).mean()>16:C.append(round(n/25-pre,2))
        o=x;n+=1
    return f"{t:7.2f} {a['id']}@{a['at']} r{r} need {d*r:.2f} cuts {C}"+('  <<<' if any((c[1] if isinstance(c,tuple) else c)>0.03 and (c[1] if isinstance(c,tuple) else c)<d*r-.3 for c in C) else '')
with ThreadPoolExecutor(4) as e: print('\n'.join(e.map(f,J)))
