from st import *
from lines import L
import sys,json
k=int(sys.argv[1]);sid=6
t=mk(2);r=asr()
for i,(n,s) in enumerate(L):
    if i%2!=k: continue
    if len(sys.argv)>2 and n not in sys.argv[2:]: continue
    best=None
    for sp in (.96,.93,.99):
        x,sr=gen(t,s,sid,16,sp);h=rec(r,x,sr);q=sim(s,h)
        if best is None or q>best[0]: best=(q,x,h,sp)
        if q>.975: break
    q,x,h,sp=best;sf.write(f'vo/{n}.wav',x,sr);print(n,round(len(x)/sr,2),round(q,3),sp,h if q<.985 else '',flush=True)
