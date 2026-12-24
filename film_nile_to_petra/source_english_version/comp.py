import sys,json,subprocess,cv2,numpy as np
from bisect import bisect_right
cv2.setNumThreads(1)
from ov import *
import maps
T=json.load(open('timeline.json'));SH=T['shots'];M=T['marks'];FPS=25;NF=int(round(T['total']*FPS));VO={a:(b,d) for a,b,d in T['vo']}
LST={x[0]:x for x in json.load(open('list.json'))}
mode,f0,f1,out=sys.argv[1],int(sys.argv[2]),min(int(sys.argv[3]),NF),sys.argv[4]
def ss(x): x=min(1,max(0,x));return x*x*(3-2*x)
def eo(x): x=min(1,max(0,x));return 1-(1-x)**3
def env(t,a,b,i=.7,o=.6): return ss((t-a)/i)*ss((b-t)/o)
XF=.56
LT=lambda s,w=500:font('SourceSans3.ttf',s,w)
CG=lambda s,w=600:font('CormorantGaramond.ttf',s,w)
ENG=(214,222,232,255)
# ---------- sources
def grade(f,sat=1.):
    f=f.astype('f4')
    if sat!=1: g=f.mean(2,keepdims=True);f=g+(f-g)*sat
    return f
class Vid:
    def __init__(s,a):
        s.a=a;s.voa=a['src']=='v';p=f"dl/{a['id']}.mp4" if s.voa else f"vid/fly_{a['id']}.mp4"
        s.c=cv2.VideoCapture(p);s.c.set(cv2.CAP_PROP_POS_MSEC,a['at']*1000);s.n=0;s.f=None
        s.x=int(8*a.get('x',0));s.y=int(180*a.get('y',.5));s.sat=a.get('sat',{'7038517':.8,'7850636':.85,'7025227':.6}.get(str(a['id']),1.))
    def get(s,i):
        r=s.a.get('rate')
        if r:
            q=i*r;j=int(q);a=getattr(s,'c0',None)
            if a is None or a[0]!=j: x=s.raw(j).copy();y=s.raw(j+1).copy();s.c0=a=(j,x,y)
            return cv2.addWeighted(a[1],1-(q-j),a[2],q-j,0)
        return s.raw(i)
    def raw(s,i):
        if i==s.n-2 and getattr(s,'pv',None) is not None: f=s.pv;return f[s.y:s.y+900,s.x:s.x+1600] if s.voa else f
        while s.n<=i:
            s.pv=s.f
            ok,f=s.c.read();s.n+=1
            if ok:s.f=f
            elif s.f is not None and mode!='still': print('END',s.a,s.n);s.n=10**9
        f=s.f
        return f[s.y:s.y+900,s.x:s.x+1600] if s.voa else f
class Img:
    def __init__(s,a,w=0):
        p=LST[a['id']][1] if a['src']=='p' else f"usr/{a['id']}.png"
        f=cv2.imread(p);z=2 if f.shape[1]<1100 else 1.6
        f=cv2.resize(f,None,fx=z,fy=z,interpolation=cv2.INTER_LANCZOS4)
        b=cv2.GaussianBlur(f,(0,0),2.2);s.f=np.clip(f.astype('f4')*1.55-b.astype('f4')*.55,0,255).astype('u1');s.a=a;s.sat=1
    def get(s,i):return s.f
SRC={}
def src(key,a):
    if key not in SRC: SRC[key]=Vid(a) if a['src'] in 'vf' else Img(a)
    return SRC[key]
def cover(f,w,h,z,cx=.5,cy=.5):
    """affine that shows f covering w*h, zoom z"""
    H0,W0=f.shape[:2];s=max(w/W0,h/H0)*z;px=W0*s-w;py=H0*s-h
    return np.float32([[s,0,-px*cx],[0,s,-py*cy]])
def full(key,a,i,u,w=W,h=H,j=0):
    S=src(key,a);f=S.get(i)
    if a['src']=='f' and w==W: return f.astype('f4')
    if a['src'] in 'vf': z=1.;c=(a.get('cx',.5),.5)
    else:
        d=(j%2)*2-1;z=1.03+.07*(u if j%3 else 1-u)+(.9 if a.get('z') else 0);c=(min(1,max(0,a.get('cx',.5)+d*a.get('pan',.3)*(u-.5))),a.get('y',.5))
    g=cv2.warpAffine(f,cover(f,w,h,z,*c),(w,h),flags=cv2.INTER_AREA if 0 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return grade(g,S.sat)
yy,xx=np.mgrid[0:H,0:W].astype('f4')
VIG=(1-.30*np.clip((((xx-W/2)/(W/2))**2+((yy-H/2)/(H/2))**2)/2,0,1)**1.5)[...,None]
LOW=(1-.66*np.clip((yy-680)/330,0,1)**1.1)[...,None]
TOP=(1-.55*np.clip((420-yy)/420,0,1)**.8)[...,None]
# ---------- plates
PL={}
def plate(s,i,u):
    k=s['i'];a=s['a']
    if k not in PL:
        f=src((k,0),a).f;asp=f.shape[1]/f.shape[0]
        user=s['k']=='user';mw,mh=(1290,850) if not user else (1420,850)
        if asp>mw/mh: w=mw;h=max(int(mw/asp),int(mh*.72))
        else: h=mh;w=int(mh*asp)
        if user and s['a'].get('z'): w,h=1420,930
        bg=cv2.resize(f,(192,108),interpolation=cv2.INTER_AREA);bg=cv2.GaussianBlur(bg,(0,0),9);bg=cv2.resize(bg,(W,H),interpolation=cv2.INTER_CUBIC).astype('f4')
        g=bg.mean(2,keepdims=True);bg=(g*.45+bg*.55)*np.array([.32,.36,.41]);bg*=VIG
        cx=84+mw/2 if w>mw*.7 else 84+mw*.52;cy=H/2-42
        S=np.zeros((H,W),'f4');cv2.rectangle(S,(int(cx-w/2+14),int(cy-h/2+26)),(int(cx+w/2+14),int(cy+h/2+26)),1,-1);S=cv2.GaussianBlur(S,(0,0),26)
        bg*=1-.65*S[...,None]
        # caption column
        it=[];r=[];X=1838
        if s['cap']:
            c=s['cap'];y=560;big=66
            fnt=font(AM,big)
            while fnt.getlength(c[0],direction='rtl',language='ar')>X-(84+mw)-60: big-=2;fnt=font(AM,big)
            it.append((c[0],fnt,WH,X,y-40,'rm'))
            yb=y+22
            for q,col,sz in zip(c[1:2],(SAND,),(29,)):
                if not q: continue
                words=q.split(' ');line='';L=[]
                for wd in words:
                    tst=(line+' '+wd).strip()
                    if K(sz,500).getlength(tst,direction='rtl',language='ar')>X-(84+mw)-60 and line: L.append(line);line=wd
                    else: line=tst
                L.append(line)
                for l in L: yb+=50;it.append((l,K(sz,500),col,X,yb,'rm'))
                yb+=8
            if len(c)>2:it.append((c[2],LT(27) if LT(27).getlength(c[2])<X-(84+mw)-50 else LT(int(27*(X-(84+mw)-50)/LT(27).getlength(c[2]))),GOLD,X,yb+48,'rm'))
            r=[(X-110,y+16,X,y+19,GOLD)]
        PL[k]=(f,w,h,cx,cy,bg,layer(it,8,rects=r) if it else None)
    f,w,h,cx,cy,bg,cap=PL[k]
    j=k;z=1.04+.07*(u if j%2 else 1-u)
    A=cover(f,w,h,z,.5+.2*(u-.5)*(1 if j%2 else -1),a.get('y',.5))
    A=np.vstack([A,[0,0,1]]).astype('f8')
    ent=1-eo(i/FPS/1.1);yaw=np.radians((-5+7*u)*(1 if j%2 else -1)-38*ent);sc=1-.10*ent+.015*u
    D=2600.;q=[]
    for x,y in((-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)):
        X=x*np.cos(yaw)*sc;Z=x*np.sin(yaw)*sc;p=D/(D+Z);q.append((cx+X*p,cy+y*sc*p))
    q=np.float32(q);P=cv2.getPerspectiveTransform(np.float32([(0,0),(w,0),(w,h),(0,h)]),q)
    fr=bg.copy()
    x0,y0=np.maximum(np.floor(q.min(0)).astype(int)-4,0);x1,y1=np.minimum(np.ceil(q.max(0)).astype(int)+5,(W,H))
    Tm=np.array([[1,0,-x0],[0,1,-y0],[0,0,1.]])
    im=cv2.warpPerspective(f,Tm@P@A,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype('f4')
    m=np.zeros((y1-y0,x1-x0),'u1');pts=np.round((q-(x0,y0))*16).astype(np.int32);cv2.fillConvexPoly(m,pts,255,cv2.LINE_AA,4)
    e=np.zeros_like(m);cv2.polylines(e,[pts],True,255,3,cv2.LINE_AA,4)
    m=m[...,None].astype('f4')/255;e=e[...,None].astype('f4')/255
    R=fr[y0:y1,x0:x1];R*=1-m;R+=im*m;R*=1-e;R+=np.array([120,190,228.])*e
    if cap: blend(fr,cap,ss((i/FPS-.35)/.6))
    return fr
# ---------- split
CAPS={}
def split(s,i,u):
    a=s['a'];k=s['i'];fr=np.zeros((H,W,3),'f4')+np.array([18,20,26.]);w=W//2
    for side,key,x0 in((0,'s',w),(1,'j',0)):
        p=full((k,side),a[key],i,u,w,H,j=side+k*0+1)
        e=1-eo((i/FPS-.08*side)/1.15)
        if e>.001:
            th=np.radians(78*e);D=2200.;X=w*np.cos(th);Z=w*np.sin(th);pz=D/(D+Z);cy=H/2
            # hinge at outer edge
            dst=[(0,0),(X*pz,cy-cy*pz),(X*pz,cy+cy*pz),(0,H)] if side else [(w-X*pz,cy-cy*pz),(w,0),(w,H),(w-X*pz,cy+cy*pz)]
            m=cv2.getPerspectiveTransform(np.float32([(0,0),(w,0),(w,H),(0,H)]),np.float32(dst))
            p=cv2.warpPerspective(p,m,(w,H),flags=cv2.INTER_LINEAR)*(1-.5*e)
        fr[:,x0:x0+w]=p
    fr*=LOW;fr*=VIG;fr*=TOP
    g=int(H/2*eo((i/FPS-.7)/.8))
    if g>0: y0_=a.get('d',0);ym=(y0_+930)//2;g=int((930-y0_)/2*g/(H/2));fr[ym-g:ym+g,w-2:w+2]=np.array([120,190,228.])
    if k not in CAPS:
        it=[];r=[]
        if s['cap']:
            for (t1,t2,t3),cx in zip(s['cap'],(1440,480)):
                if a.get('b'): it+=[(t1,font(AM,120),WH,cx,690,'mm'),(t2,K(32,500),SAND,cx,806,'mm'),(t3,LT(34,600),GOLD,cx,868,'mm')]
                else:
                    y=826 if t2 else 852;it.append((t1,font(AM,56),WH,cx,y,'mm'));y+=60
                    if t2: it.append((t2,K(25,500),SAND,cx,y-4,'mm'));y+=38
                    it.append((t3,LT(28),GOLD,cx,y-2,'mm'))
        CAPS[k]=layer(it,8) if it else None
        if 'hd' not in CAPS: CAPS['hd']=layer([('السودان',K(32,700),GOLD,1440,60,'mm'),('الأردن',K(32,700),GOLD,480,60,'mm'),('SUDAN',LT(22,600),ENG,1440,102,'mm'),('JORDAN',LT(22,600),ENG,480,102,'mm')],8)
    o=ss((i/FPS-.8)/.6)
    if CAPS[k]: blend(fr,CAPS[k],o)
    if not a.get('q') : blend(fr,CAPS['hd'],o)
    if a.get('q'): fr*=1-.45*ss(i/FPS-.3)
    return fr
# ---------- chapter cards / title / joint
def still(n):
    if n=='v':
        v=cv2.VideoCapture('dl/7027393.mp4');v.set(0,146000);return v.read()[1][:900,:1600]
    return Img(dict(src='p',id=n)).f
ST={}
def ch(s,i,u):
    k=s['i'];a=s['a']
    if k not in ST:
        w=1100;b=np.zeros((H,W+120,3),'f4')
        A=still(a['s']);B=still(a['j'])
        A=cv2.warpAffine(A,cover(A,W+120-900,H,1.),(W+120-900,H));B=cv2.warpAffine(B,cover(B,1140,H,1.),(1140,H))
        m=np.clip((np.arange(W+120)-900)/240,0,1)[None,:,None];m=m*m*(3-2*m)
        L=np.zeros_like(b);L[:,:1140]=B;R=np.zeros_like(b);R[:,900:]=A;b=L*(1-m)+R*m
        b=cv2.GaussianBlur(b,(0,0),3);g=b.mean(2,keepdims=True);b=(g*.5+b*.5)*np.array([.33,.39,.46])
        n,t=a['n'],a['t']
        L1=layer([(n,K(30,500),GOLD,960,432,'mm')],8);L2=layer([(t,font(AM,118),WH,960,560,'mm')],14)
        ST[k]=(b,L1,L2)
    b,L1,L2=ST[k];x=np.float32([[1,0,-120*u],[0,1,0]]);fr=cv2.warpAffine(b,x,(W,H))*VIG
    t=i/FPS;blend(fr,L1,ss((t-.4)/.6));blend(fr,L2,ss((t-.7)/.7))
    g=int(230*eo((t-.8)/1.2))
    if g: fr[672:675,960-g:960+g]=np.array([120,190,228.])
    return fr
def joint(s,i,u):
    if 'J' not in ST:
        CW,CH_=2880,1620
        v=cv2.VideoCapture('dl/7038517.mp4');v.set(0,8600);P=v.read()[1][90:990,:1600]
        P=grade(P,.85);P=cv2.resize(P,(1960,1102),interpolation=cv2.INTER_LANCZOS4)
        K_=Img(dict(src='p',id=451)).f;K_=cv2.resize(K_,(int(K_.shape[1]*1620/K_.shape[0]*.98),int(1620*.98)),interpolation=cv2.INTER_AREA).astype('f4')
        # right: pyramids, sky extended upward, sand extended downward
        R=np.zeros((CH_,1960,3),'f4');y0=440;R[y0:y0+1102]=P
        top=cv2.GaussianBlur(P[:60],(0,0),40)[:1].mean(1,keepdims=True)
        R[:y0]=top;f=np.linspace(0,1,120)[:,None,None];R[y0:y0+120]=top*(1-f)+R[y0:y0+120]*f
        n=CH_-(y0+1102);R[y0+1102:]=P[-n:][::-1]
        C=np.zeros((CH_,CW,3),'f4');Lm=C.copy();h,w=K_.shape[:2];Lm[:h,:min(w,CW)]=K_[:,:CW];Lm[h:]=K_[-(CH_-h):][::-1][:,:1] if w<CW and 0 else 0
        if CH_>h: Lm[h:,:w]=K_[-(CH_-h):][::-1]
        Rm=C.copy();Rm[:,CW-1960:]=R
        x=np.arange(CW);m=np.clip((x-1120)/620,0,1);m=(m*m*(3-2*m))[None,:,None]
        C=Lm*(1-m)+Rm*m
        # common dusk grade
        g=C.mean(2,keepdims=True);C=(g*.30+C*.70)*np.array([.74,.88,1.0]);y=np.linspace(0,1,CH_)[:,None,None]
        C=C*(1-.28*(1-y))+np.array([90,120,190.])*.10
        haze=np.exp(-((x-1430)/430.)**2)[None,:,None]*.30;C=C*(1-haze)+np.array([120,165,215.])*haze
        ST['J']=np.clip(C,0,255).astype('u1')
        ST['JC']=layer([('مشهد تركيبي من صورتين حقيقيتين',K(20,400),SAND,60,60,'lm'),('Composite of two real photographs',LT(20,400),SAND,60,94,'lm')],6)
    C=ST['J']
    if s['k']=='title': z=.72+.03*u;cx,cy=1440,800
    elif s['a']['p']==1: e=ss(u*1.02);z=1.02-.06*np.sin(np.pi*e);cx=1960-1060*e;cy=880
    else: e=ss(min(1,u*1.3));z=.86-.19*e;cx=1250+190*e;cy=830
    A=np.float32([[z,0,W/2-cx*z],[0,z,H/2-cy*z]])
    fr=cv2.warpAffine(C,A,(W,H),flags=cv2.INTER_AREA if z<.7 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype('f4')*VIG
    if s['k']=='joint' and s['a']['p']==1: blend(fr,ST['JC'],env(i/FPS,.5,9))
    return fr
# ---------- flags
def flagtex(n):
    h,w=600,1200;S=4;f=np.zeros((h*S,w*S,3),'u1')
    c=lambda x:(int(x[4:6],16),int(x[2:4],16),int(x[:2],16))
    st,tri=(('D21034','FFFFFF','000000'),('007229',1/3)) if n=='s' else (('000000','FFFFFF','007A3D'),('CE1126',1/2))
    for k,q in enumerate(st): f[k*h*S//3:(k+1)*h*S//3]=c(q)
    cv2.fillPoly(f,[np.int32([(0,0),(int(w*S*tri[1]),h*S//2),(0,h*S)])],c(tri[0]))
    if n=='j':
        # seven-pointed star, centred in the triangle
        cx,cy,R=w*S/6,h*S/2,h*S/14*1.0;pt=[(cx+R*np.sin(2*np.pi*k*3/7+0),cy-R*np.cos(2*np.pi*k*3/7)) for k in range(7)]
        A=[(cx-R*np.cos(2*np.pi*k/7),cy-R*np.sin(2*np.pi*k/7)) for k in range(7)];r=R*np.cos(3*np.pi/7)/np.cos(2*np.pi/7)
        B=[(cx-r*np.cos(2*np.pi*(k+.5)/7),cy-r*np.sin(2*np.pi*(k+.5)/7)) for k in range(7)]
        cv2.fillPoly(f,[np.int32([p for ab in zip(A,B) for p in ab])],(255,255,255))
    return cv2.resize(f,(w,h),interpolation=cv2.INTER_AREA)
def flags(s,i,u):
    if 'F' not in ST:
        joint(dict(k='title',a={}),0,0)
        b=cv2.warpAffine(ST['J'],np.float32([[.72,0,W/2-1440*.72],[0,.72,H/2-800*.72]]),(W,H)).astype('f4')
        b=cv2.GaussianBlur(b,(0,0),14)*.42;ST['F']=(b*VIG,{q:cv2.copyMakeBorder(flagtex(q),2,2,2,2,cv2.BORDER_REPLICATE) for q in 'sj'},layer([('جمهورية السودان',font(AM,46),WH,1440,880,'mm'),('المملكة الأردنية الهاشمية',font(AM,46),WH,480,880,'mm'),('Republic of the Sudan',LT(28),GOLD,1440,942,'mm'),('Hashemite Kingdom of Jordan',LT(28),GOLD,480,942,'mm')],8))
    b,X,cap=ST['F'];fr=b.copy();t=i/FPS
    fw,fh=790,395
    for q,x0,ph in(('s',1050,0.),('j',95,1.7)):
        o=eo((t-(.1 if q=='s' else .4))/1.2);x1,y0,ww,hh=x0-20,230,fw+60,fh+170
        x=np.arange(ww,dtype='f4')[None,:]-20;y=np.arange(hh,dtype='f4')[:,None]-80
        s_=x/fw;amp=30*np.clip(s_,0,1)**.8
        phs=2*np.pi*(1.55*s_-t*.62)+ph
        dy=amp*np.sin(phs+.35*(y/fh))+.35*amp*np.sin(2.3*phs+1);sx=x/(fw*(.985+.012*np.sin(phs)))*fw
        sl=np.cos(phs+.35*(y/fh))*np.clip(s_,0,1)**.5+.5*np.cos(2.3*phs+1)*np.clip(s_,0,1)**.5
        mx=np.broadcast_to(sx/fw*1200+2,(hh,ww)).astype('f4');my=((y-dy)/fh*600+2).astype('f4')
        im=cv2.remap(X[q],mx,my,cv2.INTER_LINEAR if 0 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype('f4')
        im=cv2.GaussianBlur(im,(0,0),.7)
        lit=(.90+.17*sl)[...,None];im=np.clip(im*lit+6*(1-lit),0,255)
        d=np.minimum(np.minimum(sx,fw-sx),np.minimum(y-dy,fh-(y-dy)));a=np.clip(d+.5,0,1)[...,None]*o
        sh=cv2.GaussianBlur(np.pad(a[...,0],((0,0),(0,0))),(0,0),16)[...,None]*.45
        R=fr[y0:y0+hh,x1:x1+ww];R*=1-sh;R*=1-a;R+=im*a
        px=x0-9;cv2.line(fr,(px,y0+60),(px,1080),(92,130,150),11,cv2.LINE_AA);cv2.line(fr,(px-2,y0+60),(px-2,1080),(170,210,232),3,cv2.LINE_AA);cv2.circle(fr,(px,y0+54),12,(120,190,228),-1,cv2.LINE_AA)
    blend(fr,cap,ss((t-1)/.7));return fr
# ---------- maps
import heapq
def nile(m,a,b):
    pts={};adj={}
    for ft in json.load(open('map/ne_10m_rivers_lake_centerlines.geojson'))['features']:
        nm=' '.join(str(ft['properties'].get(k) or '') for k in('name','name_en'));g=ft['geometry']
        if g is None or not('Nile' in nm or 'Nil' in nm): continue
        for l in (g['coordinates'] if g['type']=='MultiLineString' else [g['coordinates']]):
            q=[tuple(round(v,3) for v in c[:2]) for c in l]
            for u,v in zip(q,q[1:]): adj.setdefault(u,[]).append(v);adj.setdefault(v,[]).append(u)
    N=list(adj);A=np.array(N)
    for u in [n for n in N if len(adj[n])==1]:
        d=np.hypot(*(A-u).T);
        for k in np.argsort(d)[1:6]:
            if d[k]<1.0 and N[k] not in adj[u]: adj[u].append(N[k]);adj[N[k]].append(u)
    s=N[np.argmin(np.hypot(*(A-a).T))];e=N[np.argmin(np.hypot(*(A-b).T))]
    D={s:0};Pn={};h=[(0,s)]
    while h:
        d,x=heapq.heappop(h)
        if x==e:break
        if d>D[x]:continue
        for y in adj[x]:
            n=d+np.hypot(x[0]-y[0],x[1]-y[1])*(1 if 1 else 1)
            if n<D.get(y,1e9):D[y]=n;Pn[y]=x;heapq.heappush(h,(n,y))
    r=[e]
    while r[-1]!=s:r.append(Pn[r[-1]])
    return r[::-1]
def smooth(p,n=14):
    p=np.array(p,'f8')
    if len(p)<3: return np.linspace(p[0],p[-1],n)
    q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]);o=[]
    for i in range(1,len(q)-2):
        for t in np.linspace(0,1,n,endpoint=False):
            a,b,c,d=q[i-1:i+3];o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    o.append(p[-1]);return np.array(o)
MER=(33.75,16.94);BAR=(31.83,18.53);KER=(30.41,19.60);PET=(35.44,30.33);AMN=(35.93,31.95);DIB=(35.78,31.50);BUS=(35.60,30.74);GAZ=(34.47,31.5);DAM=(36.29,33.51);SUA=(37.33,19.10);AYD=(36.49,22.33);AQB=(35.0,29.53);MEM=(31.25,29.85)
DGOLD=(120,190,228);DROSE=(120,150,240);DBLU=(235,190,130)
def mapspec(n,d):
    big=lambda t,lo,la,on,c=WH,z=44,a='mm':dict(t=t,f=font(AM,z),c=c,p=(lo,la),o=(0,0),a=a,on=on)
    pin=lambda t,p,on,o=(26,-4),a='lm',z=34,c=WH:dict(t=t,f=K(z,700),c=c,p=p,o=o,a=a,on=on,pin=1)
    sea=[dict(t='البحر الأحمر',f=font(AMR,32),c=BLU,p=(38.45,20.3),o=(0,0),a='mm',on=.2),dict(t='نهر النيل',f=font(AMR,32),c=(215,235,250,255),p=(30.7,23.4),o=(0,0),a='mm',on=.2)]
    if n=='kush1':
        sea=[dict(t='البحر الأحمر',f=font(AMR,44),c=BLU,p=(38.4,20.4),o=(0,0),a='mm',on=.2),dict(t='نهر النيل',f=font(AMR,38),c=(215,235,250,255),p=(30.9,23.4),o=(0,0),a='mm',on=.2)]
        return dict(m='nile',cam=((32,20.0,.95),(31.9,18.9,1.35)),L=sea+[pin('كرمة',KER,.8,(-26,-6),'rm',z=40),pin('نبتة · جبل البركل',BAR,2.2,(10,50),'mm'),pin('مروي',MER,3.2,z=36)],P=[],ttl=('ممالك وادي النيل في السودان',''))
    if n=='jordan1':
        return dict(m='jordan',cam=((35.9,31.3,.80),(35.9,31.45,.90)),L=[dict(t='البحر الميت',f=font(AMR,30),c=BLU,p=(35.42,31.42),o=(-44,0),a='rm',on=.3),big('عمّون',36.45,31.98,1.0,GOLD,86),big('مؤاب',36.4,31.38,1.9,GOLD,86),big('أدوم',36.25,30.55,2.8,GOLD,86)],P=[],ttl=('ممالك العصر الحديدي في الأردن','الألف الأول ق.م'))
    if n=='jordan2':
        return dict(m='south',cam=((35.9,31.35,.95),(35.95,31.05,1.15)),L=[big('مؤاب',36.75,31.12,.2,GOLD,64),big('أدوم',36.35,30.55,2.6,GOLD,64),pin('ذيبان',DIB,.7,z=38),dict(t='مسلة ميشع، نحو 840 ق.م · محفوظة في اللوفر',f=K(24,500),c=SAND,p=DIB,o=(26,48),a='lm',on=1.3),pin('بصيرا',BUS,3.6,z=38),dict(t='عاصمة أدوم',f=K(24,500),c=SAND,p=BUS,o=(26,48),a='lm',on=4.0),dict(t='البحر الميت',f=font(AMR,32),c=BLU,p=(35.42,31.42),o=(-56,0),a='rm',on=.3)],P=[],ttl=('مؤاب وأدوم',''))
    if n=='both':
        en=lambda t,p,o,on,a='lm':dict(t=t,f=LT(27,600),c=GOLD,p=p,o=o,a=a,on=on)
        N=nile(None,MER,MEM);JER=(35.89,32.28);UQ=(35.68,32.66)
        return dict(m='trade',cam=((34.6,23.6,.74),(34.6,23.6,.80)),L=[sea[0],pin('مروي',MER,.2,(24,4),z=36),en('Meroe',MER,(26,46),.2),pin('جبل البركل',BAR,.5,(24,30),z=30),en('Jebel Barkal',BAR,(26,68),.5),pin('كرمة',KER,.8,(-24,-4),'rm',32),en('Kerma',KER,(-26,34),.8,'rm'),pin('البتراء',PET,.4,(24,24),z=36,c=ROSE),en('Petra',PET,(26,66),.4),pin('جرش',JER,.7,(24,22),z=30,c=ROSE),en('Jerash',JER,(26,58),.7),pin('أم قيس',UQ,1.0,(-24,-26),'rm',30,ROSE),en('Umm Qais',UQ,(-26,8),1.0,'rm')],
          P=[(N,.8,3.8,DGOLD,1),([MER,(34.6,17.6),(35.9,18.6),SUA],1.4,2.8,DROSE,14),([(44.13,17.5),(42.3,20.0),(40.6,22.4),(39.61,24.47),(37.95,26.7),(36.5,28.4),PET],.8,3.4,DROSE,14),([PET,(35.75,31.2),AMN,(36.2,32.7),DAM],3.2,4.4,DGOLD,14)],ttl=('مدن الحوار وطرق القوافل','المسارات تقريبية'))
    if n=='sudan':
        N=nile(None,MER,MEM)
        return dict(m='trade',cam=((34,22,.95),(33.6,23.4,1.12)),L=sea+[pin('مروي',MER,.3,(24,8)),pin('نبتة',BAR,1.6,(4,42),'mm',30),pin('كرمة',KER,2.0,(-22,-4),'rm',30),pin('أسوان',(32.9,24.09),3.2,(24,0),'lm',30),pin('منف',MEM,4.6,(-22,0),'rm',30),pin('سواكن',SUA,5.6,(24,10),'lm',32),pin('عيذاب',AYD,6.6,(24,0),'lm',32),dict(t='درب الأربعين',f=font(AM,40),c=WH,p=(27.3,20.2),o=(-24,0),a='rm',on=7.2),dict(t='الذهب · العاج · الأبنوس',f=font(AM,46),c=WH,p=(29.2,16.7),o=(0,0),a='mm',on=1.2)],
          P=[(N,.6,5.0,DGOLD,1),([MER,(34.6,17.6),(35.9,18.6),SUA],4.4,5.8,DROSE,14),([(32.9,24.09),(34.2,23.2),(35.4,22.8),AYD],5.4,6.8,DROSE,14),([(25.1,14.2),(26.3,17.0),(27.8,19.4),(29.3,21.4),(29.9,23.6),(30.55,25.4),(31.18,27.18)],6.4,9.2,DGOLD,14)],ttl=('طرق السودان إلى مصر والبحر الأحمر','مسارات تقريبية من عصور مختلفة'))
    return dict(m='trade',cam=((43.5,18.6,1.15),(38.2,27.5,1.10)),L=[dict(t='البحر الأحمر',f=font(AMR,32),c=BLU,p=(38.45,20.3),o=(0,0),a='mm',on=.2),dict(t='البحر المتوسط',f=font(AMR,38),c=BLU,p=(30.6,32.6),o=(0,0),a='mm',on=.2),pin('مأرب',(45.34,15.42),.3,(-22,14),'rm',30),pin('شبوة',(47.02,15.37),.1,(24,0),'lm',30),pin('نجران',(44.13,17.5),1.0,(24,0),'lm',30),pin('يثرب',(39.61,24.47),2.2,(24,0),'lm',30),pin('دادان والحِجر',(37.95,26.7),2.8,(24,0),'lm',30),pin('البتراء',PET,3.7,(26,22),'lm',42,ROSE),pin('غزة',GAZ,5.0,(-22,-6),'rm',32),pin('دمشق',DAM,5.4,(24,0),'lm',32),pin('مصر',MEM,6.3,(-22,0),'rm',32),dict(t='اللبان والمر',f=font(AM,50),c=WH,p=(44.6,21.6),o=(0,0),a='mm',on=.8)],
        P=[([(47.02,15.37),(45.34,15.42),(44.13,17.5),(42.3,20.0),(40.6,22.4),(39.61,24.47),(37.95,26.7),(36.5,28.4),PET],.2,3.8,DROSE,14),([PET,(35.0,30.85),GAZ],4.0,5.0,DGOLD,14),([PET,(35.75,31.2),AMN,(36.2,32.7),DAM],4.2,5.6,DGOLD,14),([GAZ,(33.4,31.0),(32.4,30.7),MEM],5.0,6.4,DGOLD,14)],ttl=('طريق البخور','مسارات تقريبية، من القرن الرابع ق.م حتى القرن الثاني م'))
MS={}
def mapf(s,i,u):
    k=s['i'];d=s['e']-s['t']
    if k not in MS:
        q=mapspec(s['a']['m'],d);m=maps.get(q['m'])
        for l in q['L']:
            x,y=m.px(*l['p']);l['xy']=(x,y);l['lay']=layer([(l['t'],l['f'],l['c'],x+l['o'][0],y+l['o'][1],l['a'])],7,(maps.TW,maps.TH))
        P=[]
        for pts,a,b,c,n in q['P']:
            pp=smooth(pts,n) if n>1 else np.array(pts);xy=m.px(pp[:,0],pp[:,1]).T
            if n==1: 
                kk=np.ones(5)/5;xy=np.stack([np.convolve(np.pad(xy[:,j],2,'edge'),kk,'valid') for j in(0,1)],1)
            L=np.r_[0,np.cumsum(np.hypot(*np.diff(xy,axis=0).T))];P.append((xy,L,a,b,c))
        q['PP']=P;t1,t2=q['ttl']
        q['T']=layer([(t1,font(AM,60),WH,1838,92,'rm')]+([(t2,K(24,500),GOLD,1838,158,'rm')] if t2 else []),10)
        MS[k]=(q,m)
    q,m=MS[k];t=i/FPS;fr=m.base.astype('f4')*.80
    for xy,L,a,b,c in q['PP']:
        p=ss((t-a)/(b-a))
        if p<=0:continue
        e=L[-1]*p;n=np.searchsorted(L,e);pp=xy[:n]
        hd=np.array([np.interp(e,L,xy[:,0]),np.interp(e,L,xy[:,1])]);pp=np.vstack([pp,hd])
        I=np.round(pp*16).astype(np.int32);x0,y0=np.maximum(pp.min(0).astype(int)-24,0);x1,y1=pp.max(0).astype(int)+24
        R=fr[y0:y1,x0:x1];gl=np.zeros(R.shape[:2],'f4');J=[I-np.int32([x0*16,y0*16])]
        cv2.polylines(gl,J,False,1.,11,cv2.LINE_AA,4);gl=cv2.GaussianBlur(gl,(0,0),6)[...,None];R*=1-.55*gl
        ln=np.zeros(R.shape[:2],'u1');cv2.polylines(ln,J,False,255,5,cv2.LINE_AA,4);ln=ln[...,None].astype('f4')/255;R*=1-ln;R+=ln*np.array(c,'f4')
        # travelling lights
        for h in np.arange((t*70)%150,e,150):
            x,y=np.interp(h,L,xy[:,0]),np.interp(h,L,xy[:,1]);cv2.circle(fr,(int(x*16),int(y*16)),int(4.5*16),(235,248,255),-1,cv2.LINE_AA,4)
        if p<1: cv2.circle(fr,(int(hd[0]*16),int(hd[1]*16)),9*16,(235,248,255),-1,cv2.LINE_AA,4)
    for l in q['L']:
        o=ss((t-l['on'])/.6)
        if o<=0:continue
        if l.get('pin'):
            x,y=l['xy'];ph=((t-l['on'])*.55)%1;x0,y0=int(x)-60,int(y)-60
            R=fr[max(y0,0):y0+120,x0:x0+120];r=R.copy();c=(int((x-x0)*16),int((y-max(y0,0))*16));cv2.circle(r,c,int((9+38*ph)*16),DGOLD,2,cv2.LINE_AA,4);R+=(r-R)*(1-ph)*o
            r=R.copy();cv2.circle(r,c,11*16,(30,40,50),-1,cv2.LINE_AA,4);cv2.circle(r,c,8*16,DGOLD,-1,cv2.LINE_AA,4);R+=(r-R)*o
        blend(fr,l['lay'],o)
    (a0,b0,z0),(a1,b1,z1)=q['cam'];e=ss(u*1.3);z=z0*(z1/z0)**e;c0=m.px(a0,b0);c1=m.px(a1,b1);c=c0*(1-e)+c1*e
    c[0]=np.clip(c[0],W/2/z,maps.TW-W/2/z);c[1]=np.clip(c[1],H/2/z,maps.TH-H/2/z)
    fr=cv2.warpAffine(np.clip(fr,0,255),np.float32([[z,0,W/2-c[0]*z],[0,z,H/2-c[1]*z]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*VIG
    blend(fr,q['T'],ss((t-.3)/.7));return fr
# ---------- captions & quotes
OV=[]
def add(items,a,b,i=.7,o=.6,**k):
    if b*FPS<f0-2 or a*FPS>f1+2:return
    OV.append((layer(items,**k),a,b,i,o))
for s in SH:
    if s['k'] in('full',) and s['cap'] and s['e']*FPS>f0-20 and s['t']*FPS<f1+20:
        c=s['cap'];two=len(c)>1 and c[1]
        if s['k']=='full' and s['a']['src']=='v' and two and 'تصوير' in c[1] and 0: pass
        y=770;it=[(c[0],font(AM,56),WH,1826,y,'rm')];y+=58
        if two: it.append((c[1],K(26,500),SAND,1826,y,'rm'));y+=44
        it.append((c[2],LT(28),GOLD,1826,y,'rm'))
        OV.append((layer(it,8,rects=[(1846,738,1850,y+18,GOLD)]),s['t']+.35,s['e']+.15,.5,.4))
Q=lambda z:font(AM,z);import os;SUBS=not os.environ.get('NOSUBS')
t=M['TITLE'];e_=M['a1']-.3
def ttl(t,e,d=0):
    add([('من النيل إلى البتراء',Q(150),WH,960,420+d,'mm')],t+.4,e,.8,.6,shadow=20)
    add([('حضارتان ترويان تاريخ الإنسان',Q(80),GOLD,960,600+d,'mm')],t+1.2,e,.8,.6,shadow=16)
    add([('FROM THE NILE TO PETRA',CG(46,700),WH,960,722+d,'mm'),('Two Civilizations Telling the Story of Humankind',CG(38,600),ENG,960,776+d,'mm')],t+2.0,e,.8,.6,shadow=12)
ttl(t,e_);x=[s for s in SH if s['k']=='joint'][-1]['t'];ttl(x-.1,M['CREDITS']-.1)
b,d=VO['a2'];0 and add([('ماذا لو تحاورت الحضارتان؟',Q(76),WH,960,215,'mm')],b+d*.62,M['PAIR1']-.1,.6,.4,shadow=16)
AR=json.load(open('ar.json'))
for q in json.load(open('subs.json')): 
    if len(q)==4 and SUBS: add([(q[2],LT(37,600),(232,221,200,255),960,1038,'mm'),(AR[q[2]],font(AM,50),WH,960,978,'mm')],q[0],q[1],.18,.18,shadow=5,k=1.)
t=M['CREDITS'];U=json.load(open('used.json')) if f1>t*FPS-5 else {}
if U:
    import html,re
    A={}
    for n,o in U.items():
        if o['lic'].startswith('الحقوق'): continue
        a=re.sub(r' (from|Alternative names).*','',html.unescape(o['author'])).split(' (1974')[0].strip() or 'Wikimedia Commons';A.setdefault(a,set()).add(o['lic'].replace('-igo','').replace('-SA',' SA'))
    N=[f"{a}  ·  {' / '.join(sorted(l))}" for a,l in sorted(A.items())];C=3;R=-(-len(N)//C)
    fl=font('DV',19) if 0 else None
    from PIL import ImageFont as IF
    DV=IF.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18)
    CRE=[('الرقصة والمجلس والثوب السوداني: لقطات من فيلم «ديل أنحنا.. ودا السودان»، رئاسة مجلس الوزراء',WH),('فيديو السودان: صوت أمريكا VOA، ملكية عامة · مشاهد الخرطوم قبل حرب أبريل 2023',WH),('المشاهد الجوية: بيانات كوبرنيكوس سنتينل-2 المعدّلة وCopernicus DEM · الخرائط: Natural Earth',WH),('لا يحتوي الفيلم على مشاهد تاريخية مولّدة بالذكاء الاصطناعي',GOLD),(json.load(open('cred.json'))['voice'],SAND),(json.load(open('cred.json'))['music'],SAND),('المعلومات التاريخية: كتيب «السودان: حضارة وموارد ومستقبل واعد»',SAND)]
    add([('الصور: Wikimedia Commons وFlickr',K(28,600),GOLD,960,90,'mm')]+[(q,DV,WH,(330,960,1590)[k//R],150+(k%R)*36,'mm') for k,q in enumerate(N)]+[(q,K(25,500),cc,960,185+R*36+n_*48,'mm') for n_,(q,cc) in enumerate(CRE)],t+.3,t+10.8,.5,.8,shadow=3)
# ---------- render
KF=dict(full=lambda s,i,u:full((s['i'],0),s['a'],i,u,j=s['i']),plate=plate,user=plate,split=split,ch=ch,title=joint,joint=joint,flags=flags,map=mapf,credits=lambda s,i,u:np.zeros((H,W,3),'f4')+np.array([16,14,12.]))
st=[int(round(s['t']*FPS)) for s in SH]
JOR={97,323,190,68,142,136,159,542,402,184,'uq','qanat','petra','ummqais'}
def cornerflag(fr,q,x):
    if ('cf',q) not in ST:
        w,h=156,78;t=cv2.resize(flagtex(q),(w,h),interpolation=cv2.INTER_AREA).astype('f4');b=np.zeros((h+44,w+44),'f4');b[22:-22,22:-22]=1
        sh=cv2.GaussianBlur(np.roll(b,3,0),(0,0),7)*.6
        m=b.copy();m[20:-20,20:-20]=1;p=np.full((h+44,w+44,3),245,'f4');p[22:-22,22:-22]=t
        ST[('cf',q)]=(p,m[...,None],sh[...,None])
    p,m,sh=ST[('cf',q)];R=fr[14:14+p.shape[0],x-22:x-22+p.shape[1]];R*=1-sh*(1-m);R*=1-m;R+=p*m
def shot(k,n):
    s=SH[k];i=n-st[k];d=(s['e']-s['t']+XF)*FPS;fr=KF[s['k']](s,i,min(1,i/d))
    if s['k']=='full':
        fr=fr*VIG
        if s['cap']: fr*=1-(1-LOW)*ss(i/FPS/.7)
    if s['k'] in('full','plate','user'): cornerflag(fr,'j' if s['a']['id'] in JOR else 's',1724)
    if s['k']=='split': cornerflag(fr,'s',1724);cornerflag(fr,'j',40)
    return fr
def render(n):
    t=n/FPS;k=bisect_right(st,n)-1;fr=shot(k,n);s=SH[k]
    if k>0:
        x=.9 if s['k'] in('ch','title','joint','flags','credits') or SH[k-1]['k'] in('ch','title','joint') else XF
        p=(n-st[k]+1)/(x*FPS)
        if p<1: a=shot(k-1,n);fr=a+(fr-a)*ss(p)
    if M['TITLE']<=t<M['a1']+.4: fr=fr*(1-.42*env(t,M['TITLE']+.1,M['a1']+.3,.8,.6))
    if x0J<=t<M['CREDITS']: fr=fr*(1-.45*ss((t-x0J)/1.))
    if t<.5: fr=fr*ss((t+.04)/.5)
    for L,a,b,i,o in OV:
        if a<=t<=b: blend(fr,L,env(t,a,b,i,o))
    if t>T['total']-1: fr=fr*ss(T['total']-t)
    for q in [q for q in SRC if q[0]<k-1]: SRC.pop(q)
    for D in(PL,MS):
        for q in [q for q in D if q<k-1]: D.pop(q)
    return np.clip(fr+.5,0,255).astype('u1')
x0J=x
x0J=[s for s in SH if s['k']=='joint'][-1]['t']
if __name__=='__main__':
    if mode=='still':
        import time
        for a in sys.argv[5:]:
            q=time.time();cv2.imwrite(f'{out}_{a}.jpg',cv2.resize(render(int(float(a)*FPS)),(960,540),interpolation=cv2.INTER_AREA),[1,88])
            SRC.clear()
    else:
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','25','-i','-','-vf','scale=out_color_matrix=bt709','-c:v','libx264','-preset','veryfast','-crf','14','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-g','50',out],stdin=subprocess.PIPE)
        for n in range(f0,f1):p.stdin.write(render(n).tobytes())
        p.stdin.close();p.wait();print('done',f0,f1)
