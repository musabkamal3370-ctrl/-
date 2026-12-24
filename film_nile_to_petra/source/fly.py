"""3-D flight over real Sentinel-2 imagery draped on Copernicus DEM. voxel-space style ray march, vectorised per depth step"""
import numpy as np,cv2,sys,subprocess
def load(n):
    c=cv2.imread(f'sat/{n}.png');d=np.load(f'sat/{n}.npy').astype('f4')
    c=np.where(c.max(2,keepdims=True)==0,np.array([110,150,185],'u1'),c).astype('f4')
    # tame over-exposed desert, cinematic grade
    x=c/255;m=np.clip((np.minimum(x[...,2],x[...,1])-.62)/.3,0,1)[...,None];lu=x.mean(2,keepdims=True);x=x*(1-m*.75)+lu*np.array([.76,.98,1.20],'f4')*m*.75;x=np.clip(x,0,1.05)**1.5*.88;l=x.mean(2,keepdims=True);x=l+(x-l)*.92
    d=cv2.GaussianBlur(d,(0,0),1.2)
    gy,gx=np.gradient(cv2.GaussianBlur(d,(0,0),1.5),10);sh=1-np.clip((-gx*.7+gy*.5)*.8,-.18,.42);x=np.clip(x*sh[...,None],0,1)
    return x.astype('f4'),d
def render(c,d,cam,yaw,pitch,W=1280,H=720,fov=52,ex=1.6,sky=((.80,.86,.93),(.62,.55,.48)),far=22000):
    # inverse warp by forward ray marching for every pixel (coarse to fine)
    x0,y0,z0=cam;f=W/2/np.tan(np.radians(fov/2));S=c.shape[0]
    u,v=np.meshgrid((np.arange(W)-W/2+.5)/f,-(np.arange(H)-H/2+.5)/f);u=u.astype('f4');v=v.astype('f4')
    cp,sp,cy,sy=np.cos(pitch),np.sin(pitch),np.cos(yaw),np.sin(yaw)
    fw=cp-v*sp;up=sp+v*cp;dx=sy*fw+cy*u;dy=cy*fw-sy*u;L=np.sqrt(dx*dx+dy*dy)+1e-6
    ddx,ddy,sl=dx/L,dy/L,up/L
    half=S*5.;base=float(np.median(d))
    def hgt(t):
        mx=((x0+ddx*t+half)/10).astype('f4');my=((half-(y0+ddy*t))/10).astype('f4')
        return cv2.remap(D,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    D=(d-base)*ex;hi=float(D.max())
    t=np.where(sl<0,np.maximum((hi-z0)/np.minimum(sl,-1e-5),50),1e9).astype('f4') if z0>hi else np.full((H,W),50,'f4')
    t=np.minimum(t,far*1.2);prev=t.copy();done=np.zeros((H,W),bool)
    for _ in range(110):
        g=z0+sl*t-hgt(t);hit=(g<=0)&~done;done|=hit
        st=np.maximum(t*.007,np.abs(g)*.35);act=~done&(t<far)
        if not act.any():break
        prev=np.where(act,t,prev);t=np.where(act,t+st,t)
    a,b=prev,t
    for _ in range(7):
        m=(a+b)/2;g=z0+sl*m-hgt(m);a=np.where(g>0,m,a);b=np.where(g>0,b,m)
    t=np.where(done,b,far)
    X=(x0+ddx*t+half)/10;Y=(half-(y0+ddy*t))/10
    lod=t*np.sqrt(1+sl*sl)/f/10
    out=np.zeros((H,W,3),'f4')
    for i,p in enumerate(PYR(c)):
        s=2.**i;w=np.clip(1-np.abs(np.log2(np.maximum(lod,1 if i==0 else 1e-6))-i),0,1)
        if i==5:w=np.where(np.log2(np.maximum(lod,1))>5,1,w)
        if w.max()>0: out+=cv2.remap(p,((X+.5)/s-.5).astype('f4'),((Y+.5)/s-.5).astype('f4'),cv2.INTER_LINEAR if i else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)*w[...,None]
    hz=np.array([.70,.80,.90],'f4');top=np.array([.66,.56,.46],'f4')
    q=np.clip(up/np.sqrt(fw*fw+u*u)*3.2,0,1)[...,None];S_=hz*(1-q)+top*q
    fog=np.clip((t/far),0,1)**2.2;fog=np.where(done,fog,1)[...,None]
    edge=np.clip(np.minimum(np.minimum(X,S-X),np.minimum(Y,S-Y))/140,0,1)[...,None]
    fog=1-(1-fog)*edge
    return np.clip(out*(1-fog)+S_*fog,0,1)
_p={}
def PYR(c):
    if id(c) not in _p:
        L=[c]
        for _ in range(5): L.append(cv2.resize(L[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
        _p[id(c)]=L
    return _p[id(c)]
# name: scene, dur, cam start(x,y,z), end, look start, look end  (metres, relative to centre)
SC=dict(
 nile=('khartoum',9,(-2500,-13500,4200),(-600,-7200,2900),(-300,-1500,0),(200,2500,0)),
 meroe=('meroe',9,(-7500,-9500,3300),(-2600,-5200,2100),(500,0,0),(2600,1500,0)),
 petra=('petra',9,(-9500,-5200,3300),(-5000,-2500,2300),(500,200,300),(1500,900,300)),
 barkal=('barkal',7,(-9000,-9500,3300),(-5200,-5500,2300),(500,500,0),(1500,1500,0)),
 deadsea=('deadsea',8,(2500,-3500,5600),(-1500,1500,4700),(-13000,9500,-500),(-14000,13000,-500)),
 aqaba=('aqaba',7,(-4500,-11500,3900),(-3200,-6500,2700),(-500,2500,0),(300,6500,0)),
 suakin=('suakin',7,(7500,-6500,3200),(5200,-3800,2100),(200,200,0),(-200,400,0)),
 gezira=('gezira',7,(-6000,-8000,2900),(-2500,-5200,2200),(0,0,0),(1500,3000,0)),
 ummqais=('ummqais',7,(-7800,3800,2900),(-5000,3000,2300),(0,0,300),(1500,-300,300)),
 wadirum=('wadirum',7,(4500,-9500,3000),(4800,-4500,2300),(5200,0,200),(5400,4500,200)))
def frame(n,p,C={},**k):
    s,_,a,b,l0,l1=SC[n]
    if s not in C:C[s]=load(s)
    c,d=C[s];e=p+0*(p*p*(3-2*p)-p)
    A=np.array(a)*(1-e)+np.array(b)*e;L=np.array(l0)*(1-e)+np.array(l1)*e;v=L-A
    return render(c,d,A,np.arctan2(v[0],v[1]),np.arctan2(v[2],np.hypot(v[0],v[1])),**k)
if __name__=='__main__':
    if sys.argv[1]=='still':
        import time;o=[]
        for n in SC:
            t=time.time()
            for p in (.05,.95): o.append((frame(n,p,W=640,H=360)*255).astype('u1'))
            cv2.putText(o[-2],n,(8,28),0,.9,(0,255,255),2);print(n,time.time()-t)
        while len(o)%4:o.append(o[0]*0)
        cv2.imwrite('work/fly.jpg',np.vstack([np.hstack(o[i:i+4]) for i in range(0,len(o),4)]))
    else:
        cv2.setNumThreads(1);n=sys.argv[1];N=int(SC[n][1]*25)
        p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1440x810 -r 25 -i - -c:v libx264 -preset fast -crf 14 -threads 1 -vf scale=1920:1080:flags=lanczos,unsharp=5:5:.5 -pix_fmt yuv420p vid/fly_{n}.mp4',shell=True,stdin=subprocess.PIPE)
        for i in range(N):p.stdin.write((frame(n,i/(N-1),W=1440,H=810)*255+.5).astype('u1').tobytes())
        p.stdin.close();p.wait();print('done',n)
