import json,numpy as np,cv2,glob,os
TW,TH=2496,1404
B='map/'
merc=lambda la:np.degrees(np.log(np.tan(np.pi/4+np.radians(la)/2)))
imerc=lambda y:np.degrees(2*np.arctan(np.exp(np.radians(y)))-np.pi/2)
class Map:
    def __init__(s,n,lo0,lo1,latc,hr=False):
        s.n=n;s.k=TW/(lo1-lo0);s.lo0=lo0;s.yc=merc(latc);s.hr=hr;f=B+f'base_{n}.png'
        s.base=cv2.imread(f) if os.path.exists(f) else s.make(f)
    def px(s,lo,la): return np.array([(np.asarray(lo)-s.lo0)*s.k,TH/2-(merc(np.asarray(la))-s.yc)*s.k],'f8')
    def make(s,f):
        import rasterio
        from rasterio.windows import Window
        X,Y=np.meshgrid(np.arange(TW)/s.k+s.lo0,imerc(s.yc-(np.arange(TH)-TH/2)/s.k))
        if not s.hr:
            d=rasterio.open(glob.glob(B+'ne/*.tif')[0]);r=d.width/360
            x0=int((X.min()+180)*r)-4;y0=int((90-Y.max())*r)-4;w=int((X.max()-X.min())*r)+9;h=int((Y.max()-Y.min())*r)+9
            a=d.read([3,2,1],window=Window(x0,y0,w,h)).transpose(1,2,0)
            im=cv2.remap(a.copy(),((X+180)*r-x0-.5).astype('f4'),((90-Y)*r-y0-.5).astype('f4'),cv2.INTER_CUBIC).astype('f4')
        else:
            N=1200;D=np.zeros((5*N,7*N),'f4')
            for la in range(29,34):
                for lo in range(33,40):
                    p=B+f'dem/Copernicus_DSM_COG_30_N{la}_00_E0{lo}_00_DEM.tif'
                    if os.path.exists(p):
                        a=rasterio.open(p).read(1);D[(33-la)*N:(34-la)*N,(lo-33)*N:(lo-32)*N]=cv2.resize(a,(N,N))
            Z=cv2.remap(cv2.GaussianBlur(D,(0,0),1.2),((X-33)*N-.5).astype('f4'),((34-Y)*N-.5).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
            gy,gx=np.gradient(Z);m=111320*np.cos(np.radians(31))/s.k;nx,ny=-gx/m*3,-gy/m*3;l=np.sqrt(nx*nx+ny*ny+1)
            sh=np.clip((nx*-.55+ny*-.55+.63)/l,0,1)
            t=np.clip((Z+400)/1700,0,1)[...,None]
            c=np.array([112,165,190.])*(1-t)+np.array([150,190,222.])*t
            im=(c*(.35+1.0*sh[...,None])).astype('f4')
        # water mask from vectors
        W=np.zeros((TH*2,TW*2),'u1')
        def P(ring): 
            q=np.array(ring)[:,:2];return np.round(s.px(q[:,0],np.clip(q[:,1],-60,80)).T*2).astype(np.int32)
        land=np.zeros_like(W)
        for ft in json.load(open(B+'ne_10m_admin_0_countries.geojson'))['features']:
            g=ft['geometry']
            for p in (g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]): cv2.fillPoly(land,[P(p[0])],255)
        W=255-land
        for ft in json.load(open(B+'ne_10m_lakes.geojson'))['features']:
            g=ft['geometry']
            nm=(ft['properties'].get('name') or '')+(ft['properties'].get('name_en') or '')
            if any(k in nm for k in('Nasser','Nubia','Merowe','Tharthar','Assad','Jebel Aulia','Razazah')): continue   # modern reservoirs
            for p in (g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]): cv2.fillPoly(W,[P(p[0])],255)
        w=cv2.resize(W,(TW,TH),interpolation=cv2.INTER_AREA).astype('f4')[...,None]/255
        g=im.mean(2,keepdims=True)
        L=(im*.55+g*.45*np.array([.72,.95,1.12]))*np.array([.52,.63,.72])
        dist=cv2.distanceTransform((w[...,0]>.5).astype('u1'),cv2.DIST_L2,5);k=np.exp(-dist/28)[...,None]
        wa=np.array([58,40,22.])*(1-k)+np.array([112,84,48.])*k
        o=L*(1-w)+wa*w
        R=np.zeros((TH*2,TW*2),'u1')
        for ft in json.load(open(B+'ne_10m_rivers_lake_centerlines.geojson'))['features']:
            nm=' '.join(str(ft['properties'].get(k) or '') for k in('name','name_en'));g=ft['geometry']
            nile=any(k in nm for k in('Nile','Nil ','Abay','Atbara','Bahr el Jebel','Rosetta','Damietta','Nil'))
            if not(nile or 'Jordan' in nm or 'Euphrates' in nm or 'Yarmuk' in nm): continue
            if g is None: continue
            for l in (g['coordinates'] if g['type']=='MultiLineString' else [g['coordinates']]): cv2.polylines(R,[P(l)],False,255,(11 if nile else 6),cv2.LINE_AA)
        r=cv2.resize(R,(TW,TH),interpolation=cv2.INTER_AREA).astype('f4')[...,None]/255
        r=r*(1-w)
        o=o*(1-r)+np.array([196,150,84.])*r
        o=np.clip(o,0,255).astype('u1');cv2.imwrite(f,o);return o
MAPS={}
def get(n):
    if n not in MAPS: MAPS[n]=Map(n,*dict(nile=(20,50,20.5),jordan=(33.02,39.3,31.05,True),south=(33.5,38.1,31.0,True),trade=(16,58,23.5))[n])
    return MAPS[n]
if __name__=='__main__':
    import sys
    m=get(sys.argv[1]);cv2.imwrite(f'work/m_{sys.argv[1]}.jpg',cv2.resize(m.base,(960,540),interpolation=3))
