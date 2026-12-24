import os,re,glob,numpy as np,soundfile as sf
from scipy.signal import resample_poly,fftconvolve
from fractions import Fraction
R='/home/user/sgossner/VSCO-2-CE/';SR=44100
I={'vln':('Strings/Violin Section/susVib',),'vla':('Strings/Viola Section/susvib',),'vc':('Strings/Cello Section/susvib',),
'trem':('Strings/Cello Section/trem',),'cb':('Strings/Solo Contrabass/SusVib',),'vspic':('Strings/Violin Section/Spic',),'cspic':('Strings/Cello Section/spic',),
'solo':('Strings/Solo Violin/Arco Vib',),'harp':('Strings/Harp',),'hn':('Brass/F Horn/sus',),'tp':('Brass/Trumpet/sus',),'tb':('Brass/Tenor Trombone/sus',),
'tuba':('Brass/Tuba/sus',),'pno':('Keys/Upright Nr1',),'ob':('Woodwinds/Oboe/Vib',),'fl':('Woodwinds/Flute/expvib',),'cl':('Woodwinds/Clarinet/susLong',)}
PC={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def nn(s):
    m=re.search(r'_([A-G])(#?)(-?\d)_',s)
    return PC[m[1]]+(m[2]=='#')+12*(int(m[3])+1) if m else None
def f0(x,sr,guess):
    x=x[int(.3*sr):int(.3*sr)+16384]
    if len(x)<8192: return None
    X=np.abs(np.fft.rfft(x*np.hanning(len(x)),65536*2));fr=np.fft.rfftfreq(65536*2,1/sr)
    best=None
    for c in (-12,0,12,24):
        for d in np.arange(-.6,.61,.05):
            f=440*2**((guess+c+d-69)/12)
            s=sum(np.log(1e-6+X[max(0,int(f*h/fr[1])-1):int(f*h/fr[1])+2].max()/X.max()) for h in range(1,7) if f*h<sr*.45)/max(1,sum(f*h<sr*.45 for h in range(1,7)))
            # penalise sub-octave: odd harmonics needed
            if best is None or s>best[0]: best=(s,c,d)
    return best
C={}
def load(k):
    if k in C: return C[k]
    L=[];off=[]
    for p in sorted(glob.glob(R+I[k][0]+'/*.wav')):
        n=nn(os.path.basename(p))
        if n is None: continue
        b=os.path.basename(p)
        v=re.search(r'_v(\d)',b); v=int(v[1]) if v else {'pp':1,'p':1,'mp':2,'mf':2,'f':3}.get(re.search(r'_(pp|p|mp|mf|f)[_.]',b)[1],2)
        x,sr=sf.read(p,dtype='float32',always_2d=True)
        if x.shape[1]==1:x=np.repeat(x,2,1)
        if sr!=SR:
            fr=Fraction(SR,sr);x=resample_poly(x,fr.numerator,fr.denominator,axis=0).astype('f4')
        a=np.abs(x).max(1);on=np.argmax(a>a.max()*.02);x=x[max(0,on-200):x.shape[0]]
        q=f0(x.mean(1),SR,n)
        L.append([n,v,x,q]);
        if q: off.append(q[1])
    o=max(set(off),key=off.count) if off else 0
    out=[]
    for n,v,x,q in L:
        d=q[2] if q and q[1]==o and abs(q[2])<.5 else 0
        body=x[int(.1*SR):int(1.2*SR)];r=np.sqrt((body**2).mean())+1e-6
        out.append((n+o+d,v,x/r*.1 if k not in('harp','pno','vspic','cspic') else x/np.abs(x).max()*.5))
    C[k]=(o,out);return C[k]
def note(k,m,dur,vel=.6,att=.08,rel=.5,rr=0):
    o,L=load(k)
    vs=sorted({v for _,v,_ in L});vt=vs[min(len(vs)-1,int(vel*len(vs)))]
    c=sorted(L,key=lambda e:abs(e[0]-m)+.8*abs(e[1]-vt))
    near=[e for e in c if e[0]==c[0][0] and e[1]==c[0][1]] or c[:1]
    n,v,x=near[rr%len(near)]
    ratio=2**((m-n)/12);need=int((dur+rel)*SR)
    x=x[:int(need*ratio)+SR*2]
    t=np.arange(int(len(x)/ratio)-2)*ratio;i=t.astype(int);fr=(t-i)[:,None].astype('f4')
    y=x[i]*(1-fr)+x[i+1]*fr
    if k in('harp','pno','vspic','cspic'):
        y=y[:need]
    elif len(y)<need:  # crossfade loop
        a=int(len(y)*.35);b=int(len(y)*.8);xf=min(int(.35*SR),(b-a)//2);seg=y[a:b].copy()
        out=y[:b].copy();w=np.linspace(0,1,xf,dtype='f4')[:,None]
        while len(out)<need:
            s=seg.copy();out[-xf:]=out[-xf:]*np.sqrt(1-w)+s[:xf]*np.sqrt(w);out=np.concatenate([out,s[xf:]])
        y=out[:need]
    else: y=y[:need]
    e=np.ones(len(y),'f4');a=min(int(att*SR),len(y));e[:a]=np.linspace(0,1,a)**1.3 if k not in('harp','pno','vspic','cspic') else 1
    r=min(int(rel*SR),len(y));e[-r:]*=np.cos(np.linspace(0,np.pi/2,r))**1.5
    return y*e[:,None]*vel
if __name__=='__main__':
    for k in I:
        o,L=load(k);print(k,o,len(L),round(min(e[0] for e in L),1),round(max(e[0] for e in L),1),'len',round(np.median([len(e[2]) for e in L])/SR,1))
