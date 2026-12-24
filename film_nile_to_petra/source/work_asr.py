import sys,json,soundfile as sf,os;sys.path.insert(0,os.path.abspath('tts'));import os
T=json.load(open('timeline.json'));x,sr=sf.read('mix_full.wav')
os.chdir('tts');from st import *;from lines import L
r=asr();tx=dict(L);k=int(sys.argv[1])
for n,t,d in T['vo'][k::4]:
    y=x[int((t-.2)*sr):int((t+d+.3)*sr)].mean(1).astype('f4');h=rec(r,y,sr);q=sim(tx[n],h);print(n,round(q,2),h if q<.93 else '')
