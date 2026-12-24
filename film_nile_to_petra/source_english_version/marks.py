import soundfile as sf,json
d=lambda n:sf.info(f'tts/vo/{n}.wav').duration
SEQ=[('OPEN',.0,10.6),('TITLE',.0,7.4),('a1',.2),('a2',1.6),
('PAIR1',1.6,4.8),('b1',.0),('b2',1.7),('b3',1.9),
('PAIR2',1.9,4.8),('c1',.0),('c2',1.7),('c3',1.8),
('PAIR3',1.8,4.8),('d1',.0),('d2',1.7),('d3',1.8),
('INTER',1.3,5.4),('e1',.0),('e2',2.4),('f1',2.6),('FINAL',.5,5.0),('LAST',.0,4.6),('CREDITS',.0,11.0)]
t=0;M={};V=[]
for e in SEQ:
    t+=e[1];M[e[0]]=round(t,2)
    if len(e)==3:t+=e[2]
    else:V.append((e[0],round(t,2),round(d(e[0]),2)));t+=d(e[0])
json.dump(dict(total=round(t,2),marks=M,vo=V),open('marks.json','w'));print(t,M)
