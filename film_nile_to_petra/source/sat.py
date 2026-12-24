import sys,mgrs,rasterio,numpy as np,cv2,os,json,re
from rasterio.windows import from_bounds,Window
from rasterio.warp import transform,reproject,Resampling
import s2lib
os.environ.update(AWS_NO_SIGN_REQUEST='YES',GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MULTIRANGE='YES')
P=dict(meroe=(33.728,16.94,24),petra=(35.44,30.325,24),khartoum=(32.51,15.61,30),barkal=(31.835,18.54,24),wadirum=(35.42,29.57,30),deadsea=(35.60,31.28,44),aqaba=(35.02,29.50,30),suakin=(37.33,19.10,20),gezira=(33.12,14.28,22),amman=(35.93,31.95,24),kerma=(30.42,19.60,20),ummqais=(35.68,32.655,20))
n=sys.argv[1];lo,la,km=P[n]
t=mgrs.MGRS().toMGRS(la,lo,MGRSPrecision=0);t=t if isinstance(t,str) else t.decode();print(n,t)
A=None;sc='';s=int(km*100)
for c in (['sentinel-s2-l2a-cogs/36/R/YU/'+v+'_0_L2A/' for v in ('2022/11/S2B_36RYU_20221106','2023/10/S2B_36RYU_20231022','2022/12/S2A_36RYU_20221211')] if n=='petra' else s2lib.best(t)):
    try:
        with rasterio.open('/vsicurl/'+s2lib.B+c+'TCI.tif') as d:
            (x,),(y,)=transform('EPSG:4326',d.crs,[lo],[la]);h=km*500
            a=d.read(window=from_bounds(x-h,y-h,x+h,y+h,d.transform),boundless=True,out_shape=(3,s,s),fill_value=0);crs=d.crs
    except Exception as e: print(c,str(e)[:60]);continue
    if A is None: A=a.copy();sc=c
    else:
        m=A.max(0)==0;m=cv2.dilate(m.astype('u1'),np.ones((5,5)))>0;o=(~m)&(a.max(0)>0)
        if o.sum()>5000:
            for k in range(3): a[k]=np.where(a[k]>0,np.clip(a[k]*(A[k][o].mean()/max(1,a[k][o].mean())),1,255),0)
        if (m&(a.max(0)>0)).sum()>100: A=np.where(m,a,A);sc+=' '+c
    z=(A.max(0)==0).mean();print('nodata',round(z,3))
    if z<.003: break
a=A
from rasterio.transform import from_origin
T=from_origin(x-h,y+h,10,10);dem=np.zeros((s,s),'f4')
import math
for la0 in range(math.floor(la-.3),math.floor(la+.3)+1):
    for lo0 in range(math.floor(lo-.3),math.floor(lo+.3)+1):
        k=f'Copernicus_DSM_COG_10_N{la0:02d}_00_E{lo0:03d}_00_DEM'
        try:
            with rasterio.open(f'/vsicurl/https://copernicus-dem-30m.s3.amazonaws.com/{k}/{k}.tif') as d:
                q=np.full((s,s),np.nan,'f4');reproject(rasterio.band(d,1),q,dst_transform=T,dst_crs=crs,resampling=Resampling.cubic,dst_nodata=np.nan);dem=np.where(np.isfinite(q),q,dem)
        except Exception as e: print(k,str(e)[:80])
cv2.imwrite(f'sat/{n}.png',a.transpose(1,2,0)[:,:,::-1]);np.save(f'sat/{n}.npy',dem);open(f'sat/{n}.txt','w').write(sc);print('ok',dem.min(),dem.max())
