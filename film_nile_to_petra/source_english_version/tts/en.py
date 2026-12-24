import sherpa_onnx as S,soundfile as sf,numpy as np,sys,re,difflib
from lines import EN
K='../../n2/tts/kokoro-multi-lang-v1_0/';W='../../n2/tts/sherpa-onnx-whisper-small/small-'
t=S.OfflineTts(S.OfflineTtsConfig(model=S.OfflineTtsModelConfig(kokoro=S.OfflineTtsKokoroModelConfig(model=K+'model.onnx',voices=K+'voices.bin',tokens=K+'tokens.txt',data_dir=K+'espeak-ng-data',lexicon='lex.txt'),num_threads=1),max_num_sentences=1))
r=S.OfflineRecognizer.from_whisper(encoder=W+'encoder.int8.onnx',decoder=W+'decoder.int8.onnx',tokens=W+'tokens.txt',language='en',num_threads=1)
R=[('4,500','four thousand five hundred'),('“',''),('”',''),('’',"'")]
nm=lambda s:' '.join(re.sub("[^a-z0-9 ]",' ',s.lower()).split())
for n in sys.argv[2:]:
    s=' '.join(EN[n]);p=s
    for a,b in R:p=p.replace(a,b)
    a=t.generate(p,sid=int(sys.argv[1]),speed=.88);x=np.array(a.samples,'f4');sr=a.sample_rate
    i=np.where(np.abs(x)>.01)[0];x=x[max(0,i[0]-int(.03*sr)):i[-1]+int(.12*sr)]
    sf.write(f'vo/{n}.wav',x,sr);q=r.create_stream();q.accept_waveform(sr,x);r.decode_stream(q);h=q.result.text
    print(n,round(len(x)/sr,2),round(difflib.SequenceMatcher(None,nm(s),nm(h)).ratio(),2),h,flush=True)
