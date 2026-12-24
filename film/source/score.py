import sys,json;sys.path.insert(0,'.')
from samp import *
T=json.load(open('../cut/timeline.json'));M=T['marks'];END=T['total']
N=int((END+4)*SR);bus={k:np.zeros((N,2),'f4') for k in('str','sol','brs','hrp','prc')}
rng=np.random.default_rng(7)
def put(b,x,t,g=1,pan=0):
    i=int(t*SR);
    if i<0 or i>=N: return
    x=x[:N-i];l=np.cos((pan+1)*np.pi/4)*1.414;r=np.sin((pan+1)*np.pi/4)*1.414
    bus[b][i:i+len(x)]+=x*np.array([l,r],'f4')*g
G=dict(vln=.62,vla=.6,vc=.75,trem=.6,cb=.8,vspic=.34,cspic=.5,solo=.8,harp=.75,hn=.8,tp=.5,tb=.55,tuba=.6,pno=.8,ob=.6,fl=.65,cl=.6)
PAN=dict(vln=-.45,vla=.15,vc=.4,trem=.35,cb=.5,vspic=-.4,cspic=.35,solo=-.15,harp=-.55,hn=-.3,tp=.2,tb=.35,tuba=.4,pno=.1,ob=.05,fl=-.05,cl=.1)
BUS=dict(vln='str',vla='str',vc='str',trem='str',cb='str',vspic='str',cspic='str',solo='sol',ob='sol',fl='sol',cl='sol',pno='hrp',harp='hrp',hn='brs',tp='brs',tb='brs',tuba='brs')
def n(k,m,t,d,v=.6,att=None,rel=None):
    t+=rng.normal(0,.008);sus=k not in('harp','pno','vspic','cspic')
    att=att if att is not None else (.22 if BUS[k]=='str' else .08);rel=rel if rel is not None else(.7 if sus else .4)
    if k=='harp':d=max(d,3.2)
    if k=='pno':d=max(d,4)
    put(BUS[k],note(k,m,d,v,att,rel,rr=int(rng.integers(8))),t,G[k],PAN[k])
P=dict(D2=38,Fs2=42,A2=45)
def nm(s): 
    pc=PC[s[0]]+(s[1]=='#');return pc+12*(int(s[-1])+1)
def ch(s): return [nm(x) for x in s.split()]
# chord: bass, tenor/alto strings, violins
C={'D':('D2','A3 D4 F#4','A4 D5'),'D/F#':('F#2','A3 D4','A4 D5'),'Bm':('B1','F#3 B3 D4','F#4 B4'),'G':('G1','G3 B3 D4','G4 B4'),'Em':('E2','G3 B3 E4','G4 B4'),
'A':('A1','A3 C#4 E4','A4 E5'),'Asus':('A1','A3 D4 E4','A4 E5'),'A/C#':('C#2','A3 E4','A4 C#5'),'F#m':('F#1','F#3 A3 C#4','F#4 A4'),'Gm6':('G1','G3 A#3 E4','G4 D5'),'C':('C2','G3 C4 E4','G4 C5')}
def pad(c,t,d,v=.45,hi=True,low=True,att=.35):
    b,m,h=C[c];v0=v
    if low: n('cb',nm(b),t,d,v,att);n('vc',nm(b)+12,t,d,v,att)
    ms=ch(m);n('vc',ms[0],t,d,v*.9,att)
    for x in ms: n('vla',x,t,d,v*.75,att)
    if hi:
        for x in ch(h): n('vln',x,t,d,v*.6,att)
TH=[[('D4',2),('E4',1),('F#4',1)],[('A4',3),('F#4',1)],[('B4',2),('A4',1),('F#4',1)],[('E4',4)],[('F#4',2),('A4',1),('B4',1)],[('D5',3),('B4',1)],[('A4',2),('F#4',1),('E4',1)],[('D4',4)]]
MN=[[('B3',2),('D4',1),('E4',1)],[('F#4',3),('E4',1)],[('D4',2),('E4',1),('D4',1)],[('B3',4)],[('F#4',2),('A4',1),('F#4',1)],[('E4',3),('D4',1)],[('E4',1),('D4',1),('B3',2)],[('B3',4)]]
def mel(k,bars,t,bl,v=.6,tr=0,att=.12):
    for b in bars:
        x=t
        for p,q in b:
            d=q*bl/4;n(k,nm(p)+tr,x,d*1.02,v*(1.05 if q>1 else .95),att,.45);x+=d
        t+=bl
def arp(c,t,bl,v=.5,k='harp',up=0,div=8):
    b,m,h=C[c];s=[nm(b)+12]+ch(m)+ch(h);seq=(s+s[-2:0:-1])
    for i in range(div): n(k,seq[i%len(seq)]+up,t+i*bl/div,.5,v*(1.1 if i==0 else .75+.1*np.sin(i)))
def ost(c,t,bl,v=.4,hi=False,div=16):
    b,m,h=C[c];s=[nm(b)+12,ch(m)[0],ch(m)[1],ch(m)[0]]
    for i in range(div):
        a=v*(1.15 if i%4==0 else .7)
        n('cspic',s[i%4],t+i*bl/div,.3,a)
        if hi: n('vspic',(ch(h)+ch(m)[-1:])[[0,2,1,2][i%4]%3],t+i*bl/div,.25,a*.8)
import glob
def perc(name,t,g=1,pan=0,maxl=None,semi=0):
    x,sr=sf.read(R+'Percussion/'+name,dtype='float32',always_2d=True)
    if x.shape[1]==1:x=np.repeat(x,2,1)
    q=2**(semi/12)*sr/SR;tt=np.arange(int(len(x)/q)-2)*q;i=tt.astype(int);f=(tt-i)[:,None];x=(x[i]*(1-f)+x[i+1]*f).astype('f4')
    a=np.abs(x).max(1);on=np.argmax(a>a.max()*.03);x=x[max(0,on-100):]/a.max()
    if maxl:
        x=x[:int(maxl*SR)].copy();k=min(len(x),int(.4*SR));x[-k:]*=np.linspace(1,0,k)[:,None]
    put('prc',x,t,g,pan);return len(x)/SR
TM={38:('Timpani1',41.46),45:('Timpani1',41.46),47:('Timpani2',53.54),50:('Timpani2',53.54),43:('Timpani1',41.46),42:('Timpani1',41.46),57:('Timpani3',56.29)}
def timp(m,t,g=.35,hard=True):
    d,p=TM[m];perc(f'Timpani/{d}_Hit_v{3 if hard else 1}_rr1_Sum.wav',t,g,.1,3.5,m-p)
def roll(m,t0,t1,g=.35):
    d,p=TM[m];x0=bus['prc'].copy();tmp=np.zeros_like(x0);bus['prc'][:]=0
    t=t0
    while t<t1: perc(f'Timpani/Rolls/{d}_Roll_v3_rr1_Sum.wav',t,g,.1,min(3.,t1-t+.3),m-p);t+=2.4
    i,j=int(t0*SR),int((t1+.3)*SR);e=np.zeros(N,'f4');e[i:j]=np.linspace(.03,1,j-i)**1.8;bus['prc'][:]=x0+bus['prc']*e[:,None]
def swell(t1,g=.25,kind='Median'):
    x,sr=sf.read(R+f'Percussion/susCymb1-cresc-{kind}_v1.wav',always_2d=True);a=np.abs(x).max(1);w=np.convolve(a,np.ones(2000)/2000,'same');pk=w.argmax()/sr;on=np.argmax(a>a.max()*.03)/sr
    perc(f'susCymb1-cresc-{kind}_v1.wav',t1-(pk-on),g)
BD='BDrumNewhit_v6_rr2_Sum.wav';BDs='BDrumNewhit_v3_rr1_Sum.wav'
def rit(a,b,k): return a,(b-a)/k
# ---------- A : before
t,bl=rit(0,M['card15'],7)
for i,c in enumerate(['D','Bm','G','D/F#','G','A','D']):
    pad(c,t+i*bl,bl,.3 if i else .22,hi=i>1,low=i>0,att=.8 if i==0 else .4);arp(c,t+i*bl,bl,.42)
mel('fl',TH[:3],t+bl*.98,bl,.5);mel('solo',TH[4:6],t+4*bl,bl,.45);n('solo',nm('D5'),t+6*bl,bl*.7,.35)
A_END=M['card15']
# ---------- 15 April : rupture
z=M['card15']+.25
perc(BD,z,.8);perc('gongHit_mf.wav',z,.35,0,9);n('cb',nm('B1'),z,7,.7,.05);n('tuba',nm('B1'),z,5,.6,.1);n('tb',nm('F#2'),z,4.5,.5,.1)
n('trem',nm('B2'),z+.4,7,.5,1.2);n('trem',nm('C3'),z+1.5,4.5,.35,1.2)
# ---------- B : wound
t,bl=M['b1'],(M['testi']-M['b1'])/9
for i,c in enumerate(['Bm','Bm','C','Bm','Em','G','Em','F#m','Bm']):
    b,m,h=C[c];x=t+i*bl;v=.42 if i<4 else .38
    n('cb',nm(b),x,bl,v,.4);n('trem',nm(b)+12,x,bl,v,.4);n('trem',ch(m)[0]-12 if ch(m)[0]>50 else ch(m)[0],x,bl,v*.7,.5)
    if i%2==0: perc(BDs,x,.35)
    n('pno',nm('B4') if i%2==0 else nm('F#4'),x+bl*.5,3,.35)
    if i>=2:
        for q in ch(m)[:2]: n('vla',q,x,bl,.32,.6)
mel('vc',[MN[0],MN[1],MN[2],MN[3]],t+4*bl,bl,.55,-12,.2);mel('ob',[MN[6],MN[7]],t+7*bl,bl,.38)
x=M['testi'];n('cb',nm('B1'),x,9,.25,1);n('vla',nm('F#3'),x,9,.16,1.5);n('vla',nm('B3'),x+.5,8.5,.14,1.5)
t,bl=M['b5'],(M['c1']-M['b5'])/5
for i,c in enumerate(['Bm','G','Em','F#m','Bm']):
    pad(c,t+i*bl,bl,.36,hi=i>1,att=.5)
    if i%2==0:n('pno',nm('B4'),t+(i+.5)*bl,3,.32)
mel('solo',[MN[0],MN[1],MN[4],MN[6],MN[7]],t,bl,.5,12,.15)
# ---------- C : resilience
t,bl=M['c1'],(M['quote']-M['c1'])/10
CC=['G','D','A/C#','Bm','G','D','A','Bm','G','A']
for i,c in enumerate(CC):
    v=.3+.035*i;x=t+i*bl;pad(c,x,bl,v,hi=i>1)
    if i<3: arp(c,x,bl,.38)
    if i>=3: ost(c,x,bl,.26+.04*(i-3),hi=i>=6)
    if i>=4:
        root=nm(C[c][0])+12;root={49:45,43:43,50:50,45:45,47:47}.get(root,50)
        timp(root,x,.16+.03*(i-4),i>6)
        if i>=6: timp(root,x+bl*.75,.12,False);perc(BDs,x,.4)
mel('hn',TH[0:4],t+4*bl,bl,.5,-12);mel('vln',TH[4:6],t+8*bl,bl,.55)
mel('hn',TH[4:6],t+8*bl,bl,.55,-12)
roll(45,t+9*bl,M['quote'],.3)
# ---------- quote : breath
x=M['quote'];D_=M['d1']-x
perc(BDs,x,.5);pad('G',x,D_*.55,.34,att=.1);pad('Asus',x+D_*.5,D_*.5,.38)
for j,p in enumerate(['B4','D5','E5','F#5','A5']): n('pno',nm(p),x+.35+j*D_/6,2,.38)
swell(M['d1'],.3,'Long')
# ---------- D : Khartoum returns
t,bl=M['d1'],(M['e1']-M['d1'])/12
CD=['D','A/C#','Bm','G','D','A/C#','Bm','G','Em','G','D/F#','A']
timp(50,t,.4);perc(BD,t,.6)
for i,c in enumerate(CD):
    v=.42+.015*i;x=t+i*bl;pad(c,x,bl,v);ost(c,x,bl,.36+.012*i,hi=True)
    if i<4: arp(c,x,bl,.4)
    root={'D':50,'A/C#':45,'Bm':47,'G':43,'Em':47,'D/F#':42,'A':45}[c]
    timp(root,x,.24);timp(root,x+bl*.75,.13,False)
    if i>=4: perc(BDs,x,.5);n('hn',ch(C[c][1])[0],x,bl,.32);n('hn',ch(C[c][1])[-1],x,bl,.28)
    if i>=8: n('tb',ch(C[c][1])[0]-12,x,bl,.35);n('tuba',nm(C[c][0]),x,bl,.35)
mel('hn',TH[:4],t,bl,.55,-12);mel('cl',TH[:4],t,bl,.35)
mel('vln',TH[:4],t+4*bl,bl,.62);mel('vla',TH[:4],t+4*bl,bl,.5,-12);mel('vln',TH[4:8],t+8*bl,bl,.7);mel('tp',TH[4:6],t+8*bl,bl,.34)
# ---------- E : hope
t,bl=M['e1'],(M['flag']-M['e1'])/12
CE=['G','D/F#','D','Bm','G','A','D','Bm','G','A','Bm','A']
for i,c in enumerate(CE):
    x=t+i*bl;v=.34 if i<2 else .46+.02*(i-2);pad(c,x,bl,v);arp(c,x,bl,.5,div=12 if i>1 else 8)
    if i>=5: ost(c,x,bl,.3+.02*i,hi=True)
    root={'D':50,'Bm':47,'G':43,'A':45,'D/F#':42}[c]
    if i>=2: timp(root,x,.16+.02*i)
    if i>=6: perc(BDs,x,.5);n('tuba',nm(C[c][0]),x,bl,.4);n('tb',ch(C[c][1])[0]-12,x,bl,.42);n('hn',ch(C[c][1])[-1],x,bl,.36)
mel('fl',[TH[4],TH[6]],t,bl,.5);mel('vln',TH,t+2*bl,bl,.66,12);mel('vln',TH,t+2*bl,bl,.6);mel('vc',[TH[0],TH[1],TH[2],TH[3]],t+2*bl,bl,.5,-12)
mel('hn',TH[4:8],t+6*bl,bl,.6,-12);mel('vln',[TH[4],TH[5]],t+10*bl,bl,.8,12);mel('hn',[TH[4],TH[5]],t+10*bl,bl,.7,-12)
roll(45,t+11*bl,M['flag'],.35);swell(M['flag'],.3)
# ---------- F : climax and calm
t=M['flag'];h=(M['title']-t)/2
perc(BD,t,.8);perc('cymbal-crash1_v3_rr1.wav' if os.path.exists(R+'Percussion/cymbal-crash1_v3_rr1.wav') else os.path.basename(sorted(glob.glob(R+'Percussion/cymbal-crash1*'))[-2]),t,.22,0,5)
for i,c in enumerate(['G','A']):
    x=t+i*h;pad(c,x,h,.8,att=.1);ost(c,x,h,.6,True,12)
    for k in('tb','hn'):
        for q in ch(C[c][1]): n(k,q-(12 if k=='tb' else 0),x,h,.6)
    n('tuba',nm(C[c][0]),x,h,.7);timp({'G':43,'A':45}[c],x,.5)
mel('tp',[TH[4],TH[5]],t,h,.6);mel('vln',[TH[4],TH[5]],t,h,.9,12);mel('vln',[TH[4],TH[5]],t,h,.8)
roll(45,t+h,M['title'],.4);swell(M['title'],.4)
t=M['title'];d=M['f1']-t
timp(50,t,.55);perc(BD,t,.9);perc(os.path.basename(sorted(glob.glob(R+'Percussion/cymbal-crash1*'))[-1]),t,.25,0,6)
pad('D',t,d+.6,.8,att=.08)
for k in('tb','hn'):
    for q in ch(C['D'][1]): n(k,q-(12 if k=='tb' else 0),t,d*.8,.6,rel=1.5)
n('tuba',nm('D2'),t,d*.8,.6,rel=1.5);n('tp',nm('D5'),t,d*.7,.5,rel=1.5);n('tp',nm('A4'),t,d*.7,.5,rel=1.5);n('vln',nm('D6'),t,d,.6);n('vln',nm('F#5'),t,d,.6)
t=M['f1'];bl=(M['credits']-t)/3
for i,c in enumerate(['G','D/F#','G']): pad(c,t+i*bl,bl,.3,hi=i<1,att=.6);arp(c,t+i*bl,bl,.42)
mel('solo',[TH[2],TH[6]],t,bl,.42);mel('solo',[[('E4',2),('F#4',2)]],t+2*bl,bl,.32,12)
x=M['credits'];pad('D',x,END-x-1.8,.3,att=.5);arp('D',x,4.2,.42);n('solo',nm('D5'),x,3.2,.32,rel=1.5);n('harp',nm('D6'),x+3,3,.35)
# ---- mix + reverb
def fade_gate(b,t0,t1):  # hard end of section A
    i,j=int(t0*SR),int(t1*SR);b[i:j]*=np.linspace(1,0,j-i)[:,None]**1.5
L=int(2.8*SR);nz=np.random.default_rng(3).normal(size=(L,2)).astype('f4');tt=np.arange(L)/SR
from scipy.signal import butter,sosfilt
lo=sosfilt(butter(2,[180,3800],'band',fs=SR,output='sos'),nz,axis=0)*np.exp(-tt*2.3)[:,None];ir=lo;ir[:int(.018*SR)]=0;ir/=np.sqrt((ir**2).sum(0))
send=dict(str=.32,sol=.42,brs=.34,hrp=.35,prc=.3);mix=np.zeros((N,2));wet=np.zeros((N,2))
for k,b in bus.items(): print(k,round(float(np.abs(b).max()),2));mix+=b*{'str':1,'sol':1,'brs':.9,'hrp':1,'prc':1}[k];wet+=b*send[k]
wet=np.stack([fftconvolve(wet[:,c],ir[:,c])[:N] for c in(0,1)],1);mix+=wet
mix=sosfilt(butter(2,28,'high',fs=SR,output='sos'),mix,axis=0)
mix/=np.abs(mix).max()*1.02
sf.write('music.wav',mix[:int(END*SR)],SR,subtype='PCM_24')
r=[round(20*np.log10(np.sqrt((mix[int(i*SR):int((i+5)*SR)]**2).mean())+1e-9),1) for i in range(0,int(END)-5,5)];print(r)
