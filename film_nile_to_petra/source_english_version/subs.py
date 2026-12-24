import json,sys;sys.path.insert(0,'tts')
from lines import L,EN
import re
T=json.load(open('marks.json'));tx=dict(L);O=[]
import soundfile as sf,numpy as np
def cut(n,e):
    x,sr=sf.read(f'tts/vo/{n}.wav');w=int(.02*sr);r=np.sqrt((x[:len(x)//w*w].reshape(-1,w)**2).mean(1));q=r<.012;D=len(x)/sr;f=len(e[0])/(len(e[0])+len(e[1]))*D
    R=[];a=None
    for k,v in enumerate(list(q)+[False]):
        if v and a is None:a=k
        if not v and a is not None:
            R.append(((k-a)*.02,(a+k)*.01));a=None
    b=max(R,key=lambda z:min(z[0],.5)*3-abs(z[1]-f)*1.);print(n,round(f,2),round(b[1],2),round(b[0],2));return b[1]/D
for n,t,d in T['vo']:
    e=EN[n];a=t-.05;b=t+d+.45
    if len(e)==1: O.append((a,b,e[0],n))
    else: m=t+d*cut(n,e);O+= [(a,m,e[0],n),(m,b,e[1],n)]
json.dump([(round(a,2),round(b,2),s,n) for a,b,s,n in O],open('subs.json','w'))
