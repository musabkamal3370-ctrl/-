import sys,json,os,re,glob;sys.path.insert(0,'.')
import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,lfilter,fftconvolve
src=open('/home/user/-/film/source/score_sampler.py').read().replace("'/home/user/sgossner/VSCO-2-CE/'","'v/'")
open('samp.py','w').write(src)
from samp import *
T=json.load(open('../marks.json'));M=T['marks'];END=T['total'];N=int((END+4)*SR);bus={k:np.zeros((N,2),'f4') for k in('str','sol','plk','prc','brs')};rng=np.random.default_rng(11)
def put(b,x,t,g=1,pan=0):
    i=int(t*SR)
    if i<0 or i>=N:return
    x=x[:N-i]
    if x.ndim==1:x=np.repeat(x[:,None],2,1)
    bus[b][i:i+len(x)]+=(x*np.array([np.cos((pan+1)*np.pi/4)*1.414,np.sin((pan+1)*np.pi/4)*1.414])*g).astype('f4')
G=dict(vln=.6,vla=.6,vc=.75,trem=.55,cb=.8,cspic=.45,solo=.7,harp=.55,hn=.7,tb=.45,tuba=.5,fl=.75,cl=.5,ob=.5,vspic=.3)
PAN=dict(vln=-.4,vla=.15,vc=.35,trem=.3,cb=.4,cspic=.3,solo=-.1,harp=-.5,hn=-.3,tb=.3,tuba=.3,fl=-.15,cl=.1,ob=.05,vspic=-.4)
B_=dict(solo='sol',fl='sol',cl='sol',ob='sol',harp='plk',hn='brs',tb='brs',tuba='brs')
def n(k,m,t,d,v=.5,att=None,rel=None):
    b=B_.get(k,'str');put(b,note(k,m,d if k!='harp' else max(d,3),v,att if att is not None else(.25 if b=='str' else .08),rel or .7,rr=int(rng.integers(8))),t+rng.normal(0,.008),G[k],PAN[k])
# --- plucked strings (Karplus-Strong), double courses
def ks(f,dur,bright,decay,pick,seed):
    L=int(dur*SR);r=np.random.default_rng(seed);P=SR/f;Pi=int(P-.5);fr=P-.5-Pi
    e=np.zeros(L);b=r.uniform(-1,1,Pi+1);b=lfilter([bright],[1,-(1-bright)],b);b-=b.mean();e[:len(b)]=b
    k=max(1,int(P*pick));e2=e.copy();e2[k:]-=e[:-k]*.9
    g=10**(-3/(f*decay));a=np.zeros(Pi+3);a[0]=1;h=[(1-fr)*.5,(1-fr)*.5+fr*.5,fr*.5];a[Pi]-=g*h[0];a[Pi+1]-=g*h[1];a[Pi+2]-=g*h[2]
    y=lfilter([1.],a,e2);return y/np.abs(y).max()
_c={}
def pluck(kind,m,dur=2.2):
    k=(kind,m)
    if k not in _c:
        f=440*2**((m-69)/12);br,dc,pk=dict(oud=(.42,1.5,.17),lyre=(.62,2.2,.32),qan=(.85,2.6,.12))[kind]
        y=ks(f,dur,br,dc,pk,int(m*7)%99)+.8*ks(f*1.0035,dur,br,dc,pk,int(m*13)%97+100)
        if kind=='oud':  # wooden body
            y=y+.7*sosfilt(butter(2,[90,260],'band',fs=SR,output='sos'),y)+.25*sosfilt(butter(2,[380,620],'band',fs=SR,output='sos'),y);y=sosfilt(butter(2,5200,fs=SR,output='sos'),y)
            c=np.random.default_rng(1).normal(size=len(y))*np.exp(-np.arange(len(y))/SR*220);y=y/np.abs(y).max()+.10*sosfilt(butter(2,[900,3000],'band',fs=SR,output='sos'),c)
        if kind=='lyre': y=y+.5*sosfilt(butter(2,[180,420],'band',fs=SR,output='sos'),y);y=sosfilt(butter(1,4200,fs=SR,output='sos'),y)
        y*=np.minimum(1,np.arange(len(y))/60);y[-4000:]*=np.linspace(1,0,4000);_c[k]=(y/np.abs(y).max()).astype('f4')
    return _c[k]
def pk(kind,m,t,v=.5,grace=None):
    if grace is not None: put('plk',pluck(kind,grace)[:int(.07*SR)],t-.07,v*.35,PP[kind])
    put('plk',pluck(kind,m),t+rng.normal(0,.006),v*(1+rng.normal(0,.06))*.42,PP[kind])
PP=dict(oud=.28,lyre=-.32,qan=.5)
def trem(kind,m,t,d,v):  # risha tremolo
    k=int(d*11);
    for i in range(k): put('plk',pluck(kind,m)[:int(.35*SR)]*np.linspace(1,0,int(.35*SR))**.5,t+i*d/k+rng.normal(0,.004),v*.3*(.6+.4*np.sin(np.pi*i/k)),PP[kind])
# --- drums
def env(L,d):return np.exp(-np.arange(L)/SR*d)
def drum(kind):
    L=int(.9*SR);tt=np.arange(L)/SR;r=np.random.default_rng(4).normal(size=L)
    def tone(f0,f1,s,d):return np.sin(2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-tt*s))/SR)*env(L,d)
    bp=lambda a,b,x:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
    if kind=='dum': y=tone(150,92,30,7)+.35*tone(230,176,30,14)+.10*bp(200,1500,r)*env(L,60)
    if kind=='tek': y=.7*tone(420,390,50,38)+.5*tone(900,860,40,45)+.8*bp(1500,6500,r)*env(L,55)
    if kind=='ka': y=.5*tone(520,480,50,55)+.7*bp(2200,8000,r)*env(L,80)
    if kind=='dal': y=tone(118,68,18,5)+.4*tone(190,128,22,10)+.14*bp(150,900,r)*env(L,40)   # deep clay drum
    if kind=='dhi': y=tone(260,196,30,12)+.4*tone(410,330,30,20)+.25*bp(700,3000,r)*env(L,50)
    if kind=='clap':
        y=np.zeros(L)
        for i,o in enumerate((0,.009,.019,.026)): k=int(o*SR);y[k:]+=bp(900,3800,np.random.default_rng(i).normal(size=L))[:L-k]*env(L-k,48)*(.6+.2*i)
    if kind=='riq':
        y=sum(np.sin(2*np.pi*f*tt+i)*env(L,16+i*3) for i,f in enumerate((5200,6350,7480,8900)))*.3+.7*bp(5000,14000,r)*env(L,28)
    return (y/np.abs(y).max()).astype('f4')
DR={k:drum(k) for k in('dum','tek','ka','dal','dhi','clap','riq')};DP=dict(dum=0,tek=.15,ka=.2,dal=-.12,dhi=-.25,clap=-.05,riq=.4)
def dr(k,t,v):put('prc',DR[k],t+rng.normal(0,.005),v*(1+rng.normal(0,.08)),DP[k])
def perc(name,t,g=1,pan=0,maxl=6,semi=0):
    x,sr=sf.read(R+'Percussion/'+name,dtype='float32',always_2d=True)
    x=resample_poly(x,441,int(sr/100),axis=0).astype('f4') if sr!=SR else x
    x=x/np.abs(x).max();x=x[:int(maxl*SR)].copy();k=min(len(x),int(.4*SR));x[-k:]*=np.linspace(1,0,k)[:,None];put('prc',x,t,g,pan)
BD='BDrumNewhit_v5_rr1_Sum.wav'
def swell(t1,g):
    f='susCymb1-cresc-Median_v1.wav';x,sr=sf.read(R+'Percussion/'+f,always_2d=True);a=np.convolve(np.abs(x).max(1),np.ones(2000)/2000,'same');perc(f,t1-a.argmax()/sr,g)
# --- grooves: patterns on n steps
def groove(t0,t1,step,pat,v=.3,fin=2,fout=1.5):
    L=len(next(iter(pat.values())));i=0;t=t0
    while t<t1-.05:
        e=min(1,(t-t0+.3)/fin)*min(1,(t1-t)/fout)
        for k,p in pat.items():
            c=p[i%L]
            if c!='.':dr(k,t,v*e*(int(c)/9))
        i+=1;t+=step
SUD={'dal':'9.....7.4...','dhi':'...6.5...6.5','clap':'......5...5.'}        # 12/8 Sudanese swing
SUDF={'dal':'9..3..8.4..3','dhi':'..56.5..56.7','clap':'...8.....8..','ka':'3.3.3.3.3.3.'}
MAQ={'dum':'9.......8.......','tek':'..7...7.....7...','ka':'...2.2...2.2..22','riq':'4.2.4.2.4.2.4.2.'}  # maqsum
CAR={'dum':'9.....5.........','tek':'....6.....5.6...','riq':'3...3...3...3...'}   # caravan sway
DBK={'dum':'9..9....9..9....','tek':'......8.....8.8.','ka':'.2..22.2.2..2...','riq':'5.3.5.3.5.3.5.3.','clap':'....6.......6...'}
# scales, midi
def pad(notes,t,d,v=.35,att=.9):
    for i,(k,m) in enumerate(notes): n(k,m,t,d,v*(1 if i<2 else .8),att,1.4)
CH={'Dm':[('cb',38),('vc',50),('vla',57),('vla',62),('vln',65)],'Gm':[('cb',31),('vc',43),('vla',55),('vla',62),('vln',70)],'C':[('cb',36),('vc',48),('vla',55),('vla',64),('vln',67)],'F':[('cb',41),('vc',53),('vla',57),('vla',60),('vln',69)],
'Bb':[('cb',34),('vc',46),('vla',58),('vla',62),('vln',65)],'Am':[('cb',33),('vc',45),('vla',57),('vla',60),('vln',64)],'D':[('cb',38),('vc',50),('vla',57),('vla',62),('vln',66)],'D5':[('cb',38),('vc',50),('vla',57),('vln',62)],'Cm':[('cb',36),('vc',48),('vla',55),('vla',60),('vln',63)],'Eb':[('cb',39),('vc',51),('vla',58),('vla',63),('vln',67)],
'G':[('cb',31),('vc',43),('vla',55),('vla',62),('vln',71)],'A':[('cb',33),('vc',45),('vla',57),('vla',61),('vln',64)],'Bm':[('cb',35),('vc',47),('vla',54),('vla',62),('vln',66)]}
def prog(cs,t0,t1,v=.33,**k):
    b=(t1-t0)/len(cs)
    for i,c in enumerate(cs):pad(CH[c],t0+i*b,b+.25,v,**k)
def phrase(kind,s,t,beat,v=.5,oct=0):
    """s: list (midi,beats) ; midi None = rest; negative beats = tremolo"""
    for m,b in s:
        if m is not None:
            if b<0:trem(kind,m+oct,t,-b*beat,v)
            else:pk(kind,m+oct,t,v,m+oct-1 if rng.random()<.18 and kind=='oud' else None)
        t+=abs(b)*beat
    return t
# Sudanese pentatonic (D F G A C) riffs ; Jordanian maqam hijaz / bayati (E half-flat = 51.5+12)
P1=[(62,1.5),(65,.5),(67,1),(69,1.5),(67,.5),(65,1)];P2=[(69,1),(72,1),(69,.5),(67,.5),(65,1),(62,2)];P3=[(57,1),(60,1),(62,1.5),(65,.5),(62,2)];P4=[(74,1.5),(72,.5),(69,1),(67,1),(69,2)]
H1=[(62,1),(63,.5),(66,.5),(67,1),(66,.5),(63,.5),(62,-2)];H2=[(69,1),(70,.5),(69,.5),(67,.5),(66,.5),(67,1),(69,-2)];H3=[(62,.5),(63,.5),(66,.5),(67,.5),(69,1),(67,.5),(66,.5),(63,1),(62,1)]
Y1=[(62,1),(63.5,.5),(65,.5),(67,1),(65,.5),(63.5,.5),(62,2)];Y2=[(67,.5),(69,.5),(70,.5),(69,.5),(67,.5),(65,.5),(63.5,1),(62,-2)];Y3=[(69,.5),(70,.5),(72,1),(70,.5),(69,.5),(67,1),(65,.5),(63.5,.5),(62,1)]
def lyreost(t0,t1,step,v,seq=(50,57,62,57,65,62,57,60,62,57,55,57)):
    i=0;t=t0
    while t<t1: pk('lyre',seq[i%len(seq)],t,v*min(1,(t-t0+.4)/2.5)*(1.15 if i%3==0 else .8)*min(1,(t1-t)/1.5+.1));i+=1;t+=step
def loop(kind,ps,t0,t1,beat,v,gap=2,oct=0):
    i=0;t=t0
    while True:
        p=ps[i%len(ps)];L=sum(abs(b) for _,b in p)*beat
        if t+L>t1:break
        phrase(kind,p,t,beat,v,oct);t+=L+gap*beat;i+=1
def ney(ns,t,beat,v=.42):
    for m,b in ns:
        if m:n('fl',m,t,b*beat*1.05,v,.16,.35)
        t+=b*beat
m=M
# ---- A
n('cb',38,.3,m['a3'],.3,3,3);n('vc',50,1.5,m['a3']-1,.26,3,3);n('vc',45,3,m['a3']-2,.2,3,3)
perc('gongHit_mp.wav' if os.path.exists(R+'Percussion/gongHit_mp.wav') else 'gongHit_mf.wav',.4,.22,0,10)
prog(['Dm','F','C','Dm'],m['a1'],m['a3'],.24,att=1.6)
phrase('lyre',P1,m['a2']-1.2,.62,.5);phrase('lyre',P3,m['a2']+3.2,.62,.45)
phrase('oud',H1,m['a3']-1.0,.60,.62);phrase('oud',H2,m['a3']+3.4,.60,.52)
prog(['D5','Gm'],m['a3'],m['a4'],.26);prog(['Bb','C'],m['a4'],m['TITLE'],.42,att=.8)
ney([(69,2),(70,1),(69,1),(67,2),(69,3)],m['a4'],.72,.4);swell(m['TITLE'],.28)
t=m['TITLE'];perc(BD,t,.7);dr('dal',t,.5);pad(CH['Dm'],t,7.6,.62,.12);[n('hn',x,t,4.5,.5,.1,1.5) for x in(50,57,62)];n('tb',38,t,4,.45,.1,1.5)
phrase('lyre',[(62,.5),(65,.5),(67,.5),(69,1.5)],t+.8,.5,.6);phrase('oud',[(69,.5),(70,.5),(69,.5),(67,.5),(66,.5),(62,-2)],t+2.7,.5,.62)
# ---- B Sudan
a,b=m['CH1'],m['b5']-1.2;st=.205
groove(a,b,st,SUD,.30,6);lyreost(a+1,b,st*1,.26);prog(['Dm','C','Dm','F','Gm','Dm','C','Dm','F','C','Dm','Dm'],a,b+1,.30)
loop('lyre',[P2,P1,P4,P3],m['b1']+2,b-1,st*3,.40,5);ney([(74,3),(72,1),(69,4),(67,2),(69,2),(62,4)],m['b3'],.62,.34)
# ---- B Jordan
a,b=m['b5']-1.0,m['SPLIT1'];st=.185
groove(a,b,st,MAQ,.24,6);prog(['D5','Cm','D5','Gm','D5','Cm','Eb','D5','Gm','D5'],a,b,.30);loop('oud',[H1,H3,H2],a+.4,b-1,st*4*.8,.52,3)
ney([(69,2),(70,1),(69,1),(67,1),(66,1),(67,4)],m['b8'],.7,.36)
# ---- split 1 : dialogue lyre/oud
a,b=m['SPLIT1'],m['CH2'];bt=.52
prog(['Dm','Gm','Bb','A'],a,b,.42,att=.5);groove(a,b,bt/4,MAQ,.26,.8);groove(a,b,bt/3,{'dal':'9.....7.4...'},.3,.8)
t=a+.2
for i,(k,p) in enumerate((('lyre',[(62,.5),(65,.5),(67,.5),(69,1)]),('oud',[(69,.5),(70,.5),(69,.5),(67,1)]),('lyre',[(72,.5),(69,.5),(67,.5),(65,1)]),('oud',[(67,.5),(66,.5),(63,.5),(62,1)]),('lyre',[(62,.5),(65,.5),(69,.5),(74,1.5)]),('oud',[(74,.5),(72,.5),(70,.5),(69,1.5)]))):phrase(k,p,t,bt,.62);t+=bt*3.3
swell(b,.22)
# ---- C architecture : slow, monumental
a,b=m['CH2'],m['QUOTE2'];pc=['Dm','Bb','F','C','Dm','Gm','Bb','A'];prog(pc,a,b,.44,att=1);perc(BD,a,.55)
q=(b-a)/8
for i,x in enumerate([62,65,69,67,65,70,69,61]):n('hn',x-12+0,a+i*q,q,.34,.4,1)
for i,x in enumerate([(74,3),(72,1),(69,2),(72,2),(69,4),(67,2),(70,2),(69,4)]):pass
loop('harp',[],0,0,1,0) if 0 else None
for i in range(8):
    c=[x for _,x in CH[pc[i]]][1:]
    for j in range(8):n('harp',c[j%len(c)]+(12 if j>3 else 0),a+i*q+j*q/8,2,.34)
    perc('BDrumNewhit_v2_rr1_Sum.wav',a+i*q,.3)
phrase('lyre',P1,m['c1']+1,.6,.42);phrase('oud',H1,m['c2']+1,.6,.45);phrase('lyre',P2,m['c3']+.5,.55,.4);phrase('oud',Y2,m['c4']+.8,.6,.42)
a,b=m['QUOTE2'],m['CH3'];prog(['Bb','C','Dm'],a,b,.4,att=.7);ney([(74,2),(72,1),(70,1),(69,3),(67,1),(69,4)],a+.3,.62,.5)
# ---- D caravan
a,b=m['CH3'],m['CH4']-.8;st=.19
groove(a,b,st,CAR,.36,3);prog(['D5','D5','Cm','D5','Gm','D5','Bb','C','D5','Gm','C','D5'],a,b,.32)
loop('lyre',[P3,P1],m['d2'],m['d3']-1,st*4*.8,.45,2);loop('oud',[Y1,Y3,Y2],m['d3'],m['d4'],st*4*.8,.52,1)
loop('oud',[H3],m['d4'],b,st*4*.8,.45,1);phrase('lyre',P4,m['d4']+3.2,.6,.42)
i=0;t=a+1
while t<b:n('cspic',[50,57,50,57,53,57,50,55][i%8],t,.3,.32*min(1,(t-a)/5));t+=st*2;i+=1
# ---- E people
a=m['CH4'];prog(['Bb','F'],a,m['e2'],.34);phrase('lyre',P4,a+.6,.6,.42);phrase('oud',Y1,m['e1']+.6,.62,.42)
a,b=m['e2']-.4,m['e4']-.5;st=.165
groove(a,b,st,SUDF,.40,3,.5);prog(['Dm','F','Dm','C','Dm','F','C','Dm'],a,b,.28,att=.5);lyreost(a,b,st,.30,(62,65,67,69,67,65,62,60,62,57,60,62));loop('lyre',[P4,P2,P1],a+1,b-1,st*3,.55,1,0)
t=m['SUDDANCE'];groove(t,b,st,{'clap':'9..9..9..9..','dhi':'9.79.79.79.7'},.26,.3,.4)
a,b=m['e4']-.4,m['CH5']-1;st=.147
groove(a,b,st,DBK,.40,2,2.5);prog(['D5','Cm','D5','Gm','D5','Cm','D5','D5'],a,b,.28,att=.5);loop('oud',[H3,Y1,H1,Y3],a+.3,b-1.5,st*4*.8,.60,.5)
t=m['DABKE'];ney([(74,.5),(75,.5),(74,.5),(72,.5),(70,.5),(69,.5),(70,1),(69,.5),(67,.5),(66,.5),(67,.5),(69,1)],t,st*4,.62)
# ---- F renewal (warm major with both colours)
a,b=m['CH5'],m['f3']-.4;st=.19
prog(['G','D','Bm','A','G','D'],a,b,.36);groove(m['f2'],b,st*4/3,SUD,.27,3);loop('lyre',[[(62,1),(64,1),(66,1),(69,1.5),(66,.5),(64,1)],[(71,1),(69,1),(66,1),(64,1),(62,2)]],a+.8,b,.56,.42,1)
a,b=m['f3']-.4,m['f4']-.6;prog(['Bm','G','D','A'],a,b,.36,att=1.1);n('solo',66,a+.5,2.6,.42);n('solo',71,a+3,2.6,.45);n('solo',69,a+5.6,3,.45);n('solo',74,a+8.4,3.4,.48)
a,b=m['f4']-.6,m['g1']-1.6;prog(['G','D','A','Bm','G','A'],a,b,.44,att=.6);groove(a,b,st,MAQ,.27,3);loop('oud',[[(62,.5),(64,.5),(66,.5),(67,.5),(69,1),(67,.5),(66,.5),(64,1),(62,1)],[(69,.5),(71,.5),(69,.5),(67,.5),(66,1),(64,1),(62,-2)]],a+.4,b,.56,.5,1)
i=0;t=a+3
while t<b:n('cspic',[50,57,62,57,55,59,62,59][i%8],t,.3,.3);t+=st;i+=1
swell(m['g1']-1.4,.3)
# ---- G climax
a,b=m['g1']-1.4,m['g2'];prog(['G','A'],a,b,.6,att=.3);perc(BD,a,.7);groove(a,m['END'],.19,MAQ,.25,1,3);groove(a,m['END'],.19*4/3,{'dal':'9.....7.4...','clap':'...4.....4..'},.3,1,3)
[n('hn',x,a,b-a,.45) for x in(55,59)]
a,b=m['g2'],m['END'];prog(['D','Bm','G','A'],a,b,.62,att=.3)
for i,(x,d) in enumerate([(66,2),(69,2),(71,2),(69,1),(66,1),(67,2),(71,2),(69,2),(73,2)]):
    q=(b-a)/16;s=sum(z[1] for z in [(66,2),(69,2),(71,2),(69,1),(66,1),(67,2),(71,2),(69,2),(73,2)][:i])*q;n('vln',x+12,a+s,d*q,.62);n('hn',x-12,a+s,d*q,.5);n('vln',x,a+s,d*q,.5)
swell(b,.4);roll=None
t=m['END'];perc(BD,t,.9);dr('dal',t,.6);perc(os.path.basename(sorted(glob.glob(R+'Percussion/cymbal-crash1*'))[-1]),t,.18,0,6) if glob.glob(R+'Percussion/cymbal-crash1*') else 0
pad(CH['D'],t,5.5,.7,.1);[n('hn',x,t,4,.55,.1,1.6) for x in(50,57,62,66)];n('tuba',38,t,4,.5,.1,1.6);n('vln',74,t,5,.55);n('vln',78,t,5,.5)
prog(['G','D','D'],t+5.5,END-.5,.26,att=1.2);phrase('lyre',[(62,1),(66,1),(69,1.5),(66,.5),(64,2)],t+5.4,.62,.45);phrase('oud',[(69,1),(67,.5),(66,.5),(64,1),(62,-3)],t+9.3,.62,.48)
# ---- mix
L=int(2.6*SR);tt=np.arange(L)/SR;ir=sosfilt(butter(2,[170,4200],'band',fs=SR,output='sos'),np.random.default_rng(3).normal(size=(L,2)),axis=0)*np.exp(-tt*2.5)[:,None];ir[:int(.015*SR)]=0;ir/=np.sqrt((ir**2).sum(0))
mix=np.zeros((N,2));wet=np.zeros((N,2));lev=dict(str=1,sol=1.05,brs=.8,plk=1.0,prc=1.0);snd=dict(str=.3,sol=.5,brs=.35,plk=.26,prc=.16)
for k,b in bus.items():
    print(k,'peak',round(float(np.abs(b).max()),2),'rms',round(float(np.sqrt((b**2).mean())),4));mix+=b*lev[k];wet+=b*lev[k]*snd[k]
mix+=np.stack([fftconvolve(wet[:,c],ir[:,c])[:N] for c in(0,1)],1);mix=sosfilt(butter(2,30,'high',fs=SR,output='sos'),mix,axis=0)
mix=np.tanh(mix/np.percentile(np.abs(mix),99.9)*.8);e=np.ones(N);i=int((END-3)*SR);e[i:int(END*SR)]=np.linspace(1,0,int(END*SR)-i);e[int(END*SR):]=0
sf.write('music.wav',(mix*e[:,None])[:int(END*SR)],SR,subtype='PCM_24')
print([round(20*np.log10(np.sqrt((mix[int(i*SR):int((i+10)*SR)]**2).mean())+1e-9),1) for i in range(0,int(END)-10,10)])
