import json,numpy as np,soundfile as sf,subprocess,os
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
from scipy.ndimage import maximum_filter1d
SR=48000;T=json.load(open('timeline.json'));M=T['marks'];N=int(T['total']*SR);rng=np.random.default_rng(5);t_=np.arange(N)/SR
os.makedirs('work/vo',exist_ok=True);vo=np.zeros(N)
for n,t,d in T['vo']:
    o=f'work/vo/{n}.wav';subprocess.run(['ffmpeg','-v','error','-y','-i',f'tts/vo/{n}.wav','-ar','48000','-ac','1','-af','highpass=f=65,equalizer=f=130:t=q:w=1:g=2.5,equalizer=f=350:t=q:w=1.2:g=-1.5,equalizer=f=3200:t=q:w=1:g=2,equalizer=f=9000:t=q:w=1:g=1,acompressor=threshold=0.1:ratio=2.5:attack=8:release=150:makeup=1.6',o],check=True)
    x,_=sf.read(o);x=x/np.sqrt((x[np.abs(x)>.01]**2).mean())*.125;i=int(t*SR);x=x[:N-i];vo[i:i+len(x)]+=x
L=int(1.2*SR);ir=rng.normal(size=(L,2))*np.exp(-np.arange(L)/SR*5.5)[:,None];ir=sosfilt(butter(2,[300,4500],'band',fs=SR,output='sos'),ir,axis=0);ir[:int(.02*SR)]=0;ir/=np.sqrt((ir**2).sum(0))
VO=np.repeat(vo[:,None],2,1)+.11*np.stack([fftconvolve(vo,ir[:,c])[:N] for c in(0,1)],1)
act=np.zeros(N)
for n,t,d in T['vo']: act[int(max(0,t-.25)*SR):int((t+d+.35)*SR)]=1
k=np.hanning(int(.8*SR));act=np.clip(fftconvolve(act,k/k.sum(),'same'),0,1)
mu,s=sf.read('mus/music.wav');mu=resample_poly(mu,160,147,axis=0)[:N];mu=np.pad(mu,((0,N-len(mu)),(0,0)))
mu*=(.62*10**(-8.5*act/20))[:,None]
fade=np.clip((T['total']-t_)/3.5,0,1)[:,None]**1.3
def noise(lo,hi): x=sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),rng.normal(size=(N,2)),axis=0);return x/x.std()
def lfo(p,a,b): return a+(b-a)*(.5+.5*np.sin(2*np.pi*t_/p+rng.uniform(0,6)))
def seg(a,b,f=1.5): return np.clip((t_-a)/f,0,1)*np.clip((b-t_)/f,0,1)
fx=noise(140,650)*(lfo(5.3,.35,1)*lfo(8.7,.5,1)*(.006*seg(-2,M['a4'])+.005*seg(M['c1'],M['QUOTE2'])+.006*seg(M['d1'],M['d4'])))[:,None]
fx+=noise(400,2600)*(lfo(3.9,.3,1)*lfo(6.1,.6,1)*(.004*seg(M['a2'],M['a3'])+.006*seg(M['d4'],M['CH4'])+.004*seg(M['f2']+3,M['f2']+7)))[:,None]
def out(x,f,I):
    x=x*fade;sf.write(f+'.t.wav',x,SR,subtype='FLOAT')
    j=subprocess.run(f'ffmpeg -hide_banner -i {f}.t.wav -af loudnorm=I=-15:TP=-1.5:LRA=14:print_format=json -f null -',shell=True,capture_output=True,text=True).stderr
    j=json.loads(j[j.rindex('{'):]);g=I-float(j['input_i']);y=x*10**(g/20);pk=np.abs(y).max(1)
    r=np.minimum(1,.80/np.maximum(maximum_filter1d(pk,480),1e-9));h=np.hanning(481);r=fftconvolve(np.pad(r,480,mode='edge'),h/h.sum(),'same')[480:-480]
    y=np.clip(y*r[:,None],-.82,.82);sf.write(f,y,SR,subtype='PCM_24');os.remove(f+'.t.wav');print(f,'in',j['input_i'],'LRA',j['input_lra'],'gain',round(g,1),'minGR',round(20*np.log10(r.min()),1))
out(VO+mu+fx,'mix_full.wav',-15);out(mu+fx,'mix_novo.wav',-19)
lv=lambda x,a,b:round(20*np.log10(np.sqrt((x[int(a*SR):int(b*SR)]**2).mean())+1e-9),1)
print([(n,lv(VO,t,t+d),lv(mu,t,t+d)) for n,t,d in T['vo']]);print({k:lv(mu,M[k],M[k]+4) for k in('TITLE','CH1','SPLIT1','CH2','QUOTE2','CH3','CH4','SUDDANCE','DABKE','CH5','FINAL','CREDITS')})
