import soundfile as sf,json
d=lambda n:sf.info(f'tts/vo/{n}.wav').duration
# (name, silence before line)
SEQ=[('a1',4.6),('a2',1.6),('a3',1.4),('a4',1.4),('TITLE',1.6,7.0),
('CH1',.0,4.6),('b1',.0),('b2',1.0),('b3',.9),('b4',.9),('b5',2.2),('b6',.7),('b7',.7),('b8',1.0),('b9',.9),('SPLIT1',.6,11.0),
('CH2',.0,4.4),('c1',.0),('c2',.9),('c3',1.0),('c4',1.0),('QUOTE2',.7,8.0),
('CH3',.0,4.4),('d1',.0),('d2',.9),('d3',1.4),('d4',1.2),
('CH4',1.4,4.4),('e1',.0),('e2',1.0),('e3',.9),('SUDDANCE',.5,4.0),('e4',.6),('DABKE',.5,4.0),('e5',.4),
('CH5',1.4,4.4),('f1',.0),('f2',.8),('f3',1.0),('f4',1.3),('f5',.9),
('g1',2.6),('FINAL',.6,2.0),('g2',.3),('END',4.0,0),('CREDITS',.0,13.0)]
t=0;M={};V=[]
for e in SEQ:
    t+=e[1];M[e[0]]=round(t,2)
    if len(e)==3:t+=e[2]
    else:V.append((e[0],round(t,2),round(d(e[0]),2)));t+=d(e[0])
json.dump(dict(total=round(t,2),marks=M,vo=V),open('marks.json','w'));print(t,M)
