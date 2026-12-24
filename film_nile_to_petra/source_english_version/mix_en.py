import json,subprocess,os,glob,numpy as np,soundfile as sf
from scipy.signal import stft,fftconvolve,resample_poly,sosfilt,butter
from scipy.ndimage import maximum_filter1d
SR=48000;T=json.load(open('timeline.json'));M=T['marks'];END=T['total'];N=int(round(END*SR));x,_=sf.read('work/song.wav');t=np.arange(N)/SR
# vocal stem over the used parts of the song, 2 s overlaps crossfaded
V=np.zeros_like(x);W=np.zeros(len(x))
for f in glob.glob('work/voc_*.wav'):
    a=int(f[9:-4]);
    if (a-30)%14 and (a-592)%14: continue
    v=resample_poly(sf.read(f)[0],160,147,axis=0);i=a*SR;v=v[:len(x)-i];w=np.minimum(1,np.minimum(np.arange(len(v))+1,len(v)-np.arange(len(v)))/(2*SR));V[i:i+len(v)]+=v*w[:,None];W[i:i+len(v)]+=w
V/=np.maximum(W,1e-3)[:,None]
c=slice(100*SR,110*SR);r=[(float((x[c]-g*V[c]).std()),g) for g in(.8,.9,1.,1.1)];print('stem fit',r,'orig',x[c].std(),'voc',V[c].std())
I=x-V
def ons(a,d):
    y=x[int(a*SR):int((a+d)*SR)].mean(1);f,_,S=stft(y,SR,nperseg=1024,noverlap=1024-240);S=np.log1p(200*np.abs(S[f<9000]));o=np.maximum(0,np.diff(S,axis=1)).sum(0);return o-o.mean()
H=41.65-M['TITLE'];cut=M['INTER'];a=ons(H+cut-16,32);R=[]
for d in np.arange(-1.6,.8,.01):
    O=655.6-END+d;b=ons(O+cut-16,32);n=min(len(a),len(b));R.append((float((a[:n]*b[:n]).sum()/np.sqrt((a[:n]**2).sum()*(b[:n]**2).sum())),O))
q,O=max(R);print('splice',round(q,2),'song',round(H+cut,2),'->',round(O+cut,2))
def lay(z):
    g=lambda o:np.pad(z[int(o*SR):int(o*SR)+N],((0,max(0,N-len(z)+int(o*SR))),(0,0)))
    w=np.clip((t-cut+.06)/.12,0,1)[:,None];return g(H)*np.cos(w*np.pi/2)+g(O)*np.sin(w*np.pi/2)
os.makedirs('work/vo',exist_ok=True);vo=np.zeros(N)
for n,b,d in T['vo']:
    o=f'work/vo/{n}.wav';subprocess.run(['ffmpeg','-v','error','-y','-i',f'tts/vo/{n}.wav','-ar','48000','-ac','1','-af','highpass=f=65,equalizer=f=130:t=q:w=1:g=2,equalizer=f=350:t=q:w=1.2:g=-1.5,equalizer=f=3200:t=q:w=1:g=2,acompressor=threshold=0.1:ratio=2.5:attack=8:release=150:makeup=1.6',o],check=True)
    y,_=sf.read(o);y=y/np.sqrt((y[np.abs(y)>.01]**2).mean())*.14;i=int(b*SR);vo[i:i+len(y)]+=y[:N-i]
rng=np.random.default_rng(5);L=int(1.*SR);ir=rng.normal(size=(L,2))*np.exp(-np.arange(L)/SR*6.5)[:,None];ir=sosfilt(butter(2,[300,4500],'band',fs=SR,output='sos'),ir,axis=0);ir[:int(.02*SR)]=0;ir/=np.sqrt((ir**2).sum(0))
VO=vo[:,None]+.08*np.stack([fftconvolve(vo,ir[:,k])[:N] for k in(0,1)],1)
def act(pre,post,sm):
    A=np.zeros(N)
    for n,b,d in T['vo']:A[int(max(0,b-pre)*SR):int((b+d+post)*SR)]=1
    k=np.hanning(int(sm*SR));return np.clip(fftconvolve(A,k/k.sum(),'same'),0,1)
am=act(.3,.4,.8);av=act(.5,.5,.9)
# singing leaves completely under the narrator; no short bursts of it between paragraphs
gap=np.zeros(N)
for k,(a_,b_) in enumerate(((0,M['a1']),(M['PAIR1'],M['b1']),(M['PAIR2'],M['c1']),(M['PAIR3'],M['d1']),(M['INTER'],M['e1']),(M['FINAL'],END+3))): gap[int(max(0,a_+(.2 if a_ else -1))*SR):int(min(END,b_-.6)*SR)]=1
k=np.hanning(int(.9*SR));gap=np.clip(fftconvolve(gap,k/k.sum(),'same'),0,1)*(1-av)
if True: gap[-SR:]=gap[-SR-1]
mi=lay(I);mv=lay(V);g=10**((-16-11*am)/20)/np.sqrt((lay(x)[int(20*SR):int(100*SR)]**2).mean())*1.0
mu=(mi+mv*gap[:,None])*g[:,None]
y=VO+mu;y*=np.clip(t/.12,0,1)[:,None]*np.clip((END-t)/1.2,0,1)[:,None]
sf.write('work/t.wav',y,SR,subtype='FLOAT');s=subprocess.run('ffmpeg -hide_banner -i work/t.wav -af loudnorm=I=-15:TP=-1.5:print_format=json -f null -',shell=True,capture_output=True,text=True).stderr;s=json.loads(s[s.rindex('{'):])
y*=10**((-15-float(s['input_i']))/20);pk=np.abs(y).max(1);r=np.minimum(1,.8/np.maximum(maximum_filter1d(pk,480),1e-9));h=np.hanning(481);r=fftconvolve(np.pad(r,480,mode='edge'),h/h.sum(),'same')[480:-480];y=np.clip(y*r[:,None],-.82,.82)
sf.write('mix_en.wav',y,SR,subtype='PCM_24');print('in',s['input_i'],'GR',round(20*np.log10(r.min()),1))
l=lambda z,a,b:round(float(20*np.log10(np.sqrt((z[int(a*SR):int(b*SR)]**2).mean())+1e-9)),1)
print('voice/music/vocal under',[(n,l(VO,b,b+d),l(mu,b,b+d),l(mv*gap[:,None]*g[:,None],b,b+d)) for n,b,d in T['vo']])
print('gaps',[(n,l(y,M[n],M[n]+4)) for n in('OPEN','TITLE','PAIR1','PAIR2','PAIR3','INTER','FINAL','CREDITS')])
