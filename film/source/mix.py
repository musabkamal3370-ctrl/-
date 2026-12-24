import json,numpy as np,soundfile as sf,subprocess
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
SR=48000;T=json.load(open('timeline.json'));M=T['marks'];N=int(T['total']*SR);SH=T['shots']
rng=np.random.default_rng(5)
# voice: EQ + compression via ffmpeg, light room
vo=np.zeros(N)
for n,t,d in T['vo']:
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'v_{n}.wav','-af','highpass=f=65,equalizer=f=140:t=q:w=1:g=2,equalizer=f=350:t=q:w=1.2:g=-1.5,equalizer=f=3200:t=q:w=1:g=2,equalizer=f=9000:t=q:w=1:g=1,acompressor=threshold=0.1:ratio=2.5:attack=8:release=150:makeup=1.6',f'p_{n}.wav'],check=True)
    x,_=sf.read(f'p_{n}.wav');r=np.sqrt((x[np.abs(x)>.01]**2).mean());x=x/r*.125;i=int(t*SR);x=x[:N-i];vo[i:i+len(x)]+=x
L=int(1.1*SR);ir=rng.normal(size=(L,2))*np.exp(-np.arange(L)/SR*6)[:,None];ir=sosfilt(butter(2,[300,4500],'band',fs=SR,output='sos'),ir,axis=0);ir[:int(.02*SR)]=0;ir/=np.sqrt((ir**2).sum(0))
VO=np.repeat(vo[:,None],2,1)+.10*np.stack([fftconvolve(vo,ir[:,c])[:N] for c in(0,1)],1)
def smooth(a,b=.35):
    k=int(b*SR);w=np.hanning(k);return fftconvolve(a,w/w.sum(),'same')
act=np.zeros(N)
for n,t,d in T['vo']: act[int(max(0,t-.25)*SR):int((t+d+.35)*SR)]=1
te=M['testi'];act[int((te-.1)*SR):int((te+9)*SR)]=1.25
act=smooth(act,.8)
mu,s=sf.read('../mus/music.wav');mu=resample_poly(mu,160,147,axis=0)[:N];mu=np.pad(mu,((0,N-len(mu)),(0,0)))
au=np.interp(np.arange(N)/SR,[0,M['card15'],M['card15']+.1,M['b1'],M['c1'],M['d1'],M['e1'],M['flag'],T['total']],[3,3,1,3.5,3,1.8,.6,0,1.5])
mu*=(.95*10**((au-8*act)/20))[:,None]
# natural sound: testimony real voice
def src(i,a,d):
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(d),'-i',f'../dl/{i}.mp4','-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout;return np.frombuffer(r,'f4').astype(float)
fx=np.zeros((N,2));tv=np.zeros((N,2))
x=src('7061587',157.55,8.95);x=sosfilt(butter(2,[110,9000],'band',fs=SR,output='sos'),x);x=x/np.sqrt((x[np.abs(x)>.02]**2).mean())*.115
e=np.ones(len(x));k=int(.15*SR);e[:k]=np.linspace(0,1,k);e[-int(.35*SR):]=np.linspace(1,0,int(.35*SR));i=int((te+.05)*SR);tv[i:i+len(x)]+=(x*e)[:,None]
# restrained synthetic ambience (wind / river / distant rumble)
def noise(lo,hi):
    return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),rng.normal(size=(N,2)),axis=0)
def lfo(p,a,b): return a+(b-a)*(.5+.5*np.sin(2*np.pi*np.arange(N)/SR/p+rng.uniform(0,6)))
def seg(a,b,f=1.5):
    t=np.arange(N)/SR;return np.clip((t-a)/f,0,1)*np.clip((b-t)/f,0,1)
wind=noise(140,650);wind/=wind.std();water=noise(500,3200);water/=water.std();rum=noise(28,85);rum/=rum.std()
fx+=wind*(lfo(5.3,.35,1)*lfo(8.7,.5,1)*(.006*seg(M['card15']+1,M['testi'])+.0055*seg(M['b5'],M['c1'])+.003*seg(M['quote'],M['d1'],.6)))[:,None]
fx+=water*(lfo(2.9,.6,1)*lfo(4.1,.6,1)*(.0035*seg(-2,M['a2'])+.0045*seg(M['title']+1,M['credits']+.5)))[:,None]
for t,g in((M['b1']+.9,.03),(M['b1']+5.2,.022),(M['b2']+.6,.026)):   # distant rumbles
    fx+=rum*(g*np.where(np.arange(N)/SR>t,np.exp(-(np.arange(N)/SR-t)/1.3)*np.clip((np.arange(N)/SR-t)/.12,0,1),0))[:,None]
def out(x,f,I=-15):
    sf.write('t.wav',x,SR,subtype='FLOAT')
    j=subprocess.run('ffmpeg -hide_banner -i t.wav -af loudnorm=I=-15:TP=-1.5:LRA=14:print_format=json -f null -',shell=True,capture_output=True,text=True).stderr
    j=json.loads(j[j.rindex('{'):]);g=I-float(j['input_i']);y=x*10**(g/20)
    # soft limiter -1.5 dBTP
    pk=np.abs(y).max(1);c=.80;from scipy.ndimage import maximum_filter1d
    r=np.minimum(1,c/np.maximum(maximum_filter1d(pk,480),1e-9));r=fftconvolve(np.pad(r,480,mode='edge'),np.hanning(481)/np.hanning(481).sum(),'same')[480:-480];y=y*r[:,None]
    y=np.clip(y,-.82,.82);sf.write(f,y,SR,subtype='PCM_24');print(f,'in',j['input_i'],'LRA',j['input_lra'],'gain',round(g,1),'minGR',round(20*np.log10(r.min()),1));return g
g=out(VO+mu+fx+tv,'mix_full.wav')
mu2=mu*10**(+8.5*act*.35/20)[:,None] if False else mu
out(mu+fx+tv,'mix_novo.wav',-19)
lv=lambda x,a,b:round(20*np.log10(np.sqrt((x[int(a*SR):int(b*SR)]**2).mean())+1e-9),1)
for n,t,d in T['vo'][::3]: print(n,'vo',lv(VO,t,t+d),'mus',lv(mu,t,t+d),'fx',lv(fx,t,t+d))
print('testi',lv(tv,te,te+9),lv(mu,te,te+9))
