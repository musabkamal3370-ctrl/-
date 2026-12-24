import sherpa_onnx,soundfile as sf,numpy as np,glob,time,re,difflib,os
D='sherpa-onnx-supertonic-3-tts-int8-2026-05-11/'
def mk(nt=4):
    return sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(supertonic=sherpa_onnx.OfflineTtsSupertonicModelConfig(duration_predictor=D+'duration_predictor.int8.onnx',text_encoder=D+'text_encoder.int8.onnx',vector_estimator=D+'vector_estimator.int8.onnx',vocoder=D+'vocoder.int8.onnx',tts_json=D+'tts.json',unicode_indexer=D+'unicode_indexer.bin',voice_style=D+'voice.bin'),num_threads=nt)))
def gen(t,text,sid=0,steps=16,speed=1.0):
    g=sherpa_onnx.GenerationConfig();g.sid=sid;g.num_steps=steps;g.speed=speed;g.extra['lang']='ar'
    a=t.generate(text,g);return np.array(a.samples,dtype=np.float32),a.sample_rate
W='sherpa-onnx-whisper-small/small-'
def asr():
    return sherpa_onnx.OfflineRecognizer.from_whisper(encoder=W+'encoder.int8.onnx',decoder=W+'decoder.int8.onnx',tokens=W+'tokens.txt',language='ar',num_threads=4)
def rec(r,x,sr):
    s=r.create_stream();s.accept_waveform(sr,x);r.decode_stream(s);return s.result.text
def norm(s):
    s=re.sub('[\u064b-\u0652\u0670ـ]','',s);s=re.sub('[إأآ]','ا',s).replace('ى','ي').replace('ة','ه');return ' '.join(re.sub('[^ء-ي ]',' ',s).split())
def sim(a,b): return difflib.SequenceMatcher(None,norm(a),norm(b)).ratio()
