import json
J=json.load(open('marks.json'));M=J['marks'];S=[]
def seg(a,b,*sh):
    a=M[a] if isinstance(a,str) else a;b=M[b] if isinstance(b,str) else b
    W=sum(x[0] for x in sh);t=a
    for w,k,args,cap in sh:
        d=(b-a)*w/W;S.append(dict(t=round(t*25)/25,k=k,a=args,cap=cap));t+=d
V=lambda i,t,to,**k:dict(src='v',id=i,at=round(t+.08,2),to=to-.08,**k)
F=lambda n,t=0,**k:dict(src='f',id=n,at=t,**k)
P=lambda n,**k:dict(src='p',id=n,**k)
U=lambda n,**k:dict(src='u',id=n,**k)

mer=('أهرامات مروي','نحو القرن الثالث ق.م – الرابع م','Pyramids of Meroe')
sm=('مروي على ضفة النيل','مشهد من بيانات الأقمار الصناعية','Meroe beside the Nile, satellite view')
seg('OPEN','TITLE',(2.7,'full',F('nile'),None),(2.7,'full',F('petra'),None),(2.5,'full',V('7038517',127.04,130.28),None),(2.7,'full',P(97),None))
seg('TITLE',M['a1']-.2,(1,'title',{},None))
seg(M['a1']-.2,'a2',(3.3,'full',P(323),('الدير · البتراء','نحو القرن الأول م','The Monastery, Petra')),(3.6,'full',P(190,y=.6),('قوس هادريان · جرش','129 – 130 م',"Hadrian's Arch, Jerash")))
seg('a2','PAIR1',(3.1,'full',F('barkal'),('جبل البركل ونبتة','مشهد من بيانات الأقمار الصناعية','Jebel Barkal, satellite view')),(2.3,'full',V('7038517',133.48,136.0),None),(4.0,'split',dict(s=P(41),j=P(140),d=290),(('أهرامات نوري','','Pyramids of Nuri'),('الأضرحة الملكية','','Royal Tombs, Petra'))))
seg('PAIR1','b1',(1,'split',dict(s=V('7038517',5.0,10.76),j=P(82,y=.35),b=1),(('مروي','مدينة ملوك كوش','MEROE'),('البتراء','عاصمة الأنباط','PETRA'))))
seg('b1','b2',(3.6,'full',F('meroe'),sm),(2.4,'full',V('7038517',12.92,15.28),mer),(2.7,'full',V('7038517',63.96,66.76,y=.35),('من تراث مروي المنقوش','الخط المروي: منذ القرن الثاني ق.م','Carved heritage of Meroe')),(2.7,'full',V('7850636',77.08,80.2),None))
seg('b2','b3',(3.9,'plate',P(68),('واجهة الخزنة','القرن الأول م','The Treasury, Petra')),(3.6,'plate',P(142),('ضريح القصر','نُحت في وجه الجبل','Palace Tomb, Petra')),(3.9,'plate',P(136),('جبال البتراء','مدينة بين الصخور','The mountains of Petra')))
seg('b3','PAIR2',(5.4,'map',dict(m='both'),None),(3.7,'split',dict(s=P(534),j=P(405)),(('إبل في رمال السودان','','Camels, Sudan'),('وادي رم','','Wadi Rum, Jordan'))))
seg('PAIR2','c1',(1,'split',dict(s=P(12),j=P(400),b=1),(('جبل البركل','قلب مملكة نبتة','JEBEL BARKAL'),('جرش','جراسا الرومانية','JERASH'))))
seg('c1','c2',(3.6,'plate',P(27),('كباش آمون','معبد آمون عند سفح البركل','Rams of Amun, Jebel Barkal')),(3.7,'plate',P(23),('معبد آمون','عند سفح جبل البركل','Temple of Amun')),(4.1,'plate',P(3,y=.25),('الملك تهارقا','حكم 690 – 664 ق.م','King Taharqa, Sudan National Museum')),(3.8,'full',P(15),('جبل البركل','تراث عالمي منذ 2003','Jebel Barkal, UNESCO World Heritage')))
seg('c2','c3',(3.5,'full',P(159),('شارع الأعمدة · جرش','القرنان الأول والثاني م','Colonnaded street, Jerash')),(2.9,'full',P(542),('الساحة البيضوية','جرش','Oval Plaza, Jerash')),(2.8,'full',P(402),('المسرح الشمالي','القرن الثاني م','North Theatre, Jerash')),(2.8,'full',P(184),('معبد أرتميس','القرن الثاني م','Temple of Artemis, Jerash')))
seg('c3','PAIR3',(1,'split',dict(s=P(26),j=P(400,z=1)),(('أعمدة معبد آمون','','Temple of Amun columns'),('أعمدة الكاردو','','The Cardo, Jerash'))))
seg('PAIR3','d1',(1,'split',dict(s=P('deff'),j=P('uq',cx=.35),b=1),(('كرمة','من أقدم مدن إفريقيا','KERMA'),('أم قيس','جدارا القديمة','UMM QAIS'))))
seg('d1','d2',(5.2,'full',P('deff',y=.3),('الدفوفة الغربية · كرمة','نحو 2500 – 1500 ق.م','Western Deffufa, Kerma')),(4.4,'plate',P('vase'),('إناء من كرمة','متحف السودان القومي','Kerma pottery')),(4.9,'plate',P(416),('كرمة','موقع كرمة الأثري ومتحفه','Kerma site and museum')))
seg('d2','d3',(4.4,'full',F('ummqais'),('هضبة أم قيس','مشهد من بيانات الأقمار الصناعية','Umm Qais plateau, satellite view')),(4.9,'plate',P('uq'),('أعمدة جدارا','البازلت الأسود في أم قيس','Basalt columns of Gadara')),(4.6,'plate',P('qanat'),('نفق مياه جدارا','القناة الرومانية','Gadara aqueduct tunnel')))
seg('d3','INTER',(1,'split',dict(s=P('deff',z=1,cx=.42,y=.2),j=P('uq',z=1,cx=.46,y=.1)),(('الطين','','Mud brick'),('البازلت','','Basalt'))))
seg('INTER','e1',(1,'split',dict(s=V('7850636',44.92,47.0),j=U('dabke')),(('طبول سودانية تاريخية','','Historic Sudanese drums'),('الدبكة الأردنية','','Jordanian dabke'))))
seg('e1','e2',(3.6,'split',dict(s=F('suakin',cx=.97),j=F('aqaba',cx=.12)),(('سواكن','البحر الأحمر','Suakin'),('العقبة','البحر الأحمر','Aqaba'))),(3.1,'split',dict(s=V('7044497',57.2,60.2),j=P(354)),(('أكواب الشاي','','Tea, Sudan'),('بيت الشعر','','Bedouin goat-hair tent'))),(3.1,'split',dict(s=V('7025227',145.56,148.44),j=P(545,y=.75)),(('مجلس سوداني','','A gathering, Sudan'),('سمر بدوي','','Bedouin music, Jordan'))),(3.2,'split',dict(s=P(540),j=P(353)),(('مسافرون سودانيون','','Travellers, Sudan'),('رجال من بدو وادي رم','','Bedouin men, Wadi Rum'))))
seg('e2','f1',(5,'split',dict(s=V('7027393',145.04,149.0),j=P(256)),(('الخرطوم','تصوير ما قبل الحرب، 2023','Khartoum, before the war'),('عمّان','البوليفارد','Amman'))),(4.4,'split',dict(s=V('6998077',92.1,96.3,sat=.8,cx=1.),j=U('weave')),(('الثوب السوداني','','Sudanese toub'),('غزل الصوف','','Wool spinning, Jordan'))),(4.6,'split',dict(s=P(39),j=P(218)),(('نقش في المصوّرات الصفراء','','Relief, Musawwarat es-Sufra'),('خريطة مادبا','القرن السادس م','Madaba mosaic map'))))
seg('f1','FINAL',(1,'joint',dict(p=1),None))
seg('FINAL','LAST',(1,'flags',{},None))
seg('LAST','CREDITS',(1,'joint',dict(p=2),None))
seg('CREDITS',J['total'],(1,'credits',{},None))
for i,s in enumerate(S):
    s['e']=S[i+1]['t'] if i+1<len(S) else J['total']
    need=s['e']-s['t']+(.95 if i+1<len(S) and S[i+1]['k'] in('ch','title','joint','flags') else .62)
    for a in ([s['a']] if 'src' in s['a'] else [s['a'].get(k) for k in 'sj']):
        if isinstance(a,dict) and a['src'] in 'vf':
            av=a['to']-a['at'] if a['src']=='v' else {'nile':9,'meroe':9,'petra':9,'deadsea':8}.get(a['id'],7)-.12
            if need>av:a['rate']=round(av/need,3);print(a['id'],a['at'],a['rate'])
for i,s in enumerate(S): s['e']=S[i+1]['t'] if i+1<len(S) else J['total'];s['i']=i
json.dump(dict(shots=S,marks=M,vo=J['vo'],total=J['total']),open('timeline.json','w'),ensure_ascii=False,indent=0)
if __name__=='__main__': print(len(S),max((s['e']-s['t'],s['i'],s['k']) for s in S))
