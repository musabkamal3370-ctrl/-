import sys,json,subprocess,cv2,numpy as np
cv2.setNumThreads(1)
from ov import *
T=json.load(open('timeline.json'));SH=T['shots'];M=T['marks'];FPS=25;XF=.6;NF=int(round(T['total']*FPS))
mode=sys.argv[1]
f0,f1=int(sys.argv[2]),min(int(sys.argv[3]),NF);out=sys.argv[4]
ss=lambda x:min(1,max(0,x))**2*(3-2*min(1,max(0,x)))
def env(t,a,b,i=.7,o=.6): return ss((t-a)/i)*ss((b-t)/o)
OV=[] # (layer,a,b,in,out)
def add(items,a,b,i=.7,o=.6,**k):
    if b*FPS<f0-2 or a*FPS>f1+2: return
    OV.append((layer(items,**k),a,b,i,o))
# captions merged
g=[]
for s in SH:
    if s['blk'] in('testi','quote') or not s['cap'] or not s['id'][0].isdigit(): 
        g.append(None);continue
    if g and g[-1] and g[-1][0]==s['cap']: g[-1][2]=s['t']+s['d']
    else: g.append([s['cap'],s['t'],s['t']+s['d']])
for c in g:
    if c and c[2]*FPS>f0-2 and c[1]*FPS<f1+2: OV.append((caption(*c[0]),c[1]+.35,c[2]+.25,.4,.4))
c=960;K=lambda s,w=None:font(KUFI,s,w)
t=M['card15'];add([('15 أبريل 2023',font(AM,150),WH,c,520,'mm')],t+.5,t+3.75,.35,.5,shadow=14)
t=M['testi'];add([('شهادة · مواطنة من الخرطوم، أبريل 2023',K(24,500),GOLD,c,872,'mm'),('«نعيش الآن بلا كهرباء، بلا ماء، بلا خبز، بلا أي شيء»',K(42,600),WH,c,930,'mm')],t+.4,t+4.9,.4,.3)
add([('شهادة · مواطنة من الخرطوم، أبريل 2023',K(24,500),GOLD,c,872,'mm'),('«لا نملك شيئاً... نحتاج إلى من يساعدنا»',K(42,600),WH,c,930,'mm')],t+5.0,t+8.9,.3,.4)
t=M['quote'];add([('«على الناس ألا ييأسوا...',font(AM,66),WH,1840,420,'rm'),('سنعود يوماً، ونُعيد بناء السودان،',font(AM,66),WH,1840,520,'rm'),('إن شاء الله»',font(AM,66),WH,1840,620,'rm'),('فارس مصطفى، من أهالي أم درمان · مترجم عن VOA',K(24,500),GOLD,1840,720,'rm')],t+.25,t+5.2,.4,.4,shadow=16)
ma=[s for s in SH if s['id']=='MAPA'][0];mb=[s for s in SH if s['id']=='MAPB'][0]
def mtext(s,d,l1,l2):
    add([(d,font(AM,92),GOLD,110,700,'lm'),(l1,K(38,600),WH,110,805,'lm'),(l2,K(38,600),WH,110,865,'lm')],s['t']+.5,s['t']+s['d']+.35,.6,.4,shadow=12)
mtext(ma,'مارس 2025','الجيش السوداني يعلن','استعادة العاصمة الخرطوم')
mtext(mb,'11 يناير 2026','الحكومة الاتحادية تعلن عودتها','من بورتسودان إلى الخرطوم')
t=M['title'];add([('السودان... عزيمة لا تنكسر',font(AM,132),WH,c,540,'mm')],t+.05,t+4.3,.5,.6,shadow=18)
t=M['f1'];v={a:(b,d) for a,b,d in T['vo']}['f1'];q=v[1]
add([('من الألم إلى الأمل...',font(AM,84),WH,c,420,'mm')],v[0],t+10.0,.7,.9,shadow=16)
add([('ومن الدمار إلى البناء...',font(AM,84),WH,c,540,'mm')],v[0]+q*.30,t+10.0,.7,.9,shadow=16)
add([('سيبقى السودان وطناً لا ينحني',font(AM,96),GOLD,c,680,'mm')],v[0]+q*.60,t+10.0,.7,.9,shadow=16)
t=M['credits'];Y=[250,310,380,440,510,580,640,740,800]
add([('مشاهد الفيلم: صوت أمريكا VOA – مواد في الملكية العامة',K(34,600),WH,c,250,'mm'),
('إعداد وتصوير: Henry Wilkins · Sidahmed Ibraheem · Esha Sarai · Naba Mohiedeen · وزملاؤهم',K(26,400),WH,c,315,'mm'),
('لم تُستخدم أي مشاهد مولّدة بالذكاء الاصطناعي',K(34,600),GOLD,c,415,'mm'),
('الأماكن والتواريخ المكتوبة على المشاهد هي أماكن التقارير الأصلية وتواريخ نشرها',K(26,400),WH,c,480,'mm'),
('الموسيقى: تأليف أصلي بعيّنات أوركسترا VSCO 2 CE (CC0)',K(28,500),WH,c,590,'mm'),
('التعليق: صوت عربي مُولَّد حاسوبياً',K(28,500),WH,c,645,'mm'),
('الخرائط: Natural Earth',K(28,500),WH,c,700,'mm'),
('السودان، 2026',font(AM,46),GOLD,c,820,'mm')],t+.15,t+5.95,.5,.8,shadow=3)
BG=mapbg() if any(s['id'].startswith('MAP') and (s['t']+s['d']+1)*FPS>f0 and s['t']*FPS<f1 for s in SH) else None
lab=layer([('الخرطوم',K(34,700),WH,KRT[0]-26,KRT[1]-26,'rm')],5);lab2=layer([('بورتسودان',K(30,600),WH,PSD[0]+24,PSD[1]-22,'lm')],5)
def mapf(s,u):
    z=1+.05*ss(u/ (s['d']+XF));cx,cy=KRT;m=np.float32([[z,0,cx*(1-z)],[0,z,cy*(1-z)]]);fr=BG.copy()
    if s['id']=='MAPB':
        p=ss((u-.6)/2.4);a,b=np.array(PSD),np.array(KRT);mid=(a+b)/2+np.array([-60,-70])
        pts=np.array([(1-x)**2*a+2*x*(1-x)*mid+x*x*b for x in np.linspace(0,p,60)])
        cv2.polylines(fr,[np.round(pts*16).astype(np.int32)],False,(116,184,222),5,cv2.LINE_AA,4);cv2.circle(fr,tuple(int(v) for v in PSD),9,(240,247,250),-1,cv2.LINE_AA)
        blend(fr,lab2,ss(u/.6));on=ss((u-2.8)/.5)
    else: on=ss((u-.4)/.6)
    if on>0:
        ph=(u*.6)%1;o=fr.copy();cv2.circle(o,tuple(int(v) for v in KRT),int(14+60*ph),(116,184,222),4,cv2.LINE_AA);fr+=(o-fr)*(1-ph)*on
        cv2.circle(fr,tuple(int(v) for v in KRT),12,(116,184,222),-1,cv2.LINE_AA)
    blend(fr,lab,1);return cv2.warpAffine(fr,m,(W,H))
caps={};last={};GR=(np.linspace(0,.72,380)[:,None,None]).astype('f4')
def frame(k,n):
    s=SH[k];st=int(round(s['t']*FPS));i=max(0,n-st)
    if s['id'] in('CARD15','BLACK','CREDITS'): return np.zeros((H,W,3),'f4')
    if s['id'].startswith('MAP'): return mapf(s,i/FPS)
    if k not in caps:
        v=cv2.VideoCapture(f'clips/{k:02d}.mp4');caps[k]=[v,0,None]
        for _ in range(i): v.grab();caps[k][1]+=1
    v=caps[k]
    while v[1]<=i:
        ok,f=v[0].read();v[1]+=1
        if ok: v[2]=f
        else: last[k]=v[1]-1
    return v[2].astype('f4')
st=[int(round(s['t']*FPS)) for s in SH]+[NF]
def xf(k): 
    a,b=SH[k-1]['blk'],SH[k]['blk']
    return .9 if SH[k]['id'] in('CARD15','BLACK','CREDITS') else .6
from bisect import bisect_right
def render(n):
    t=n/FPS;k=bisect_right(st,n)-1;k=min(k,len(SH)-1);fr=frame(k,n)
    if k>0:
        x=.6 if SH[k-1]['id'][0].isdigit() else .6;p=(n-st[k]+1)/(x*FPS)
        if SH[k]['id']=='CARD15': p*=1.15
        if p<1: fr+=(frame(k-1,n)-fr)*(1-ss(p))
    if SH[k]['blk']=='quote':fr*=1-.35*env(t,M['quote'],M['d1'],.6,.5)
    if SH[k]['blk'] in('title','f1'): fr*=1-.28*ss((t-M['title'])/.6)
    if SH[k]['blk']=='testi': fr[700:]*=1-GR*env(t,M['testi'],M['b5'],.5,.4)
    if t<1.6: fr*=ss(t/1.6)
    for L,a,b,i,o in OV:
        if a<=t<=b: blend(fr,L,env(t,a,b,i,o))
    for q in [q for q in caps if q<k-1]: caps.pop(q)[0].release()
    return np.clip(fr+.5,0,255).astype('u1')
if mode=='still':
    for a in sys.argv[5:]:
        n=int(float(a)*FPS);cv2.imwrite(f'{out}_{a}.jpg',cv2.resize(render(n),(960,540),interpolation=cv2.INTER_AREA));caps.clear()
else:
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','25','-i','-','-c:v','libx264','-preset','medium','-crf','19','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-g','50',out],stdin=subprocess.PIPE)
    for n in range(f0,f1): p.stdin.write(render(n).tobytes())
    p.stdin.close();p.wait();print('done',f0,f1,last)
