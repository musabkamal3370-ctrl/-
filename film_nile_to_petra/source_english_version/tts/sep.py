import sherpa_onnx as S,soundfile as sf,numpy as np,sys
a,b=int(sys.argv[1]),int(sys.argv[2]);N='/tmp/claude-0/s/998758834729/scratchpad/n2/tts/uvr.onnx'
from scipy.signal import resample_poly
x,sr=sf.read('work/song.wav',start=a*48000,stop=b*48000,dtype='float32');x=resample_poly(x,147,160,axis=0).astype('f4')
c=S.OfflineSourceSeparationConfig(model=S.OfflineSourceSeparationModelConfig(uvr=S.OfflineSourceSeparationUvrModelConfig(model=N),num_threads=1))
o=S.OfflineSourceSeparation(c).process(sample_rate=44100,samples=np.ascontiguousarray(x.T))
for n,s in zip(('voc','ins'),o.stems): sf.write(f'work/{n}_{a}.wav',np.array(s.data).T,o.sample_rate,subtype='FLOAT')
print('ok',a,b,flush=True)
