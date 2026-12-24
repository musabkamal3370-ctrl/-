import json,sys;sys.path.insert(0,'tts')
from lines import L,EN
import re
T=json.load(open('marks.json'));tx=dict(L);O=[]
SP={'a2':.60,'b1':.62,'b2':.55,'b3':.50,'c1':.55,'c2':.55,'c3':.52,'d1':.62,'d2':.5,'e1':.62,'e2':.5,'f1':.36}
for n,t,d in T['vo']:
    e=EN[n];a=t-.05;b=t+d+.45
    if len(e)==1: O.append((a,b,e[0],n))
    else: m=t+d*SP[n];O+= [(a,m,e[0],n),(m,b,e[1],n)]
json.dump([(round(a,2),round(b,2),s,n) for a,b,s,n in O],open('subs.json','w'))
