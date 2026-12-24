from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np,json
F='/tmp/claude-0/s/042543428120/scratchpad/fonts/'
def font(n,s,w=None):
    f=ImageFont.truetype(F+n,s,layout_engine=ImageFont.Layout.RAQM)
    if w: f.set_variation_by_axes([w])
    return f
KUFI="NotoKufiArabic%5Bwght%5D.ttf";AM='Amiri-Bold.ttf';AMR='Amiri-Regular.ttf';ARQ='ArefRuqaa-Bold.ttf'
W,H=1920,1080
def layer(items,shadow=6,dim=None):
    """items: (text,font,color,x,y,anchor)"""
    im=Image.new('RGBA',(W,H),(0,0,0,0));sh=Image.new('L',(W,H),0);d=ImageDraw.Draw(im);s=ImageDraw.Draw(sh)
    for t,f,c,x,y,a in items:
        lat=not any('\u0600'<=q<='\u06ff' for q in t);k=dict(font=f,anchor=a,direction='ltr' if lat else 'rtl')
        if not lat:k['language']='ar'
        s.text((x+1,y+2),t,fill=255,**k);d.text((x,y),t,fill=c,**k)
    sh=sh.filter(ImageFilter.GaussianBlur(shadow)).point(lambda v:min(255,int(v*1.7)))
    a=np.array(im).astype('f4')/255;b=np.array(sh).astype('f4')/255*.75
    al=a[...,3];out=al+b*(1-al);rgb=a[...,:3]*al[...,None]   # premultiplied, shadow black
    if dim is not None: out=1-(1-out)*(1-dim)
    ys=np.where(out.max(1)>0)[0];xs=np.where(out.max(0)>0)[0];y0,y1,x0,x1=ys[0],ys[-1]+1,xs[0],xs[-1]+1
    return rgb[y0:y1,x0:x1,::-1].copy()*255,out[y0:y1,x0:x1,None].copy(),(y0,y1,x0,x1)
def blend(fr,L,o):
    if o<=0: return
    rgb,a,(y0,y1,x0,x1)=L;r=fr[y0:y1,x0:x1];r*=(1-a*o);r+=rgb*o
GOLD=(222,184,116,255);WH=(250,247,240,255)
def caption(p,d):
    im=layer([(p,font(KUFI,30,600),WH,1838,952,'rm'),(d+' · VOA',font(KUFI,22,400),(230,224,210,255),1838,996,'rm')],5)
    rgb,a,b=im;full=np.zeros((H,W,3),'f4');al=np.zeros((H,W,1),'f4');full[b[0]:b[1],b[2]:b[3]]=rgb;al[b[0]:b[1],b[2]:b[3]]=a
    full[930:1014,1854:1858]=np.array(GOLD[:3])[::-1];al[930:1014,1854:1858]=1
    y0,y1,x0,x1=min(b[0],930),max(b[1],1014),b[2],1858
    return full[y0:y1,x0:x1].copy(),al[y0:y1,x0:x1].copy(),(y0,y1,x0,x1)
# ---- map
LON0,LON1,LATC=14.5,45.5,15.2
SC=W/(LON1-LON0)
def pt(lo,la): return ((lo-LON0)*SC+70,H/2-(la-LATC)*SC*1.03)
def mapbg():
    S=2;im=Image.new('RGB',(W*S,H*S),(16,24,34));d=ImageDraw.Draw(im)
    B='/tmp/claude-0/s/042543428120/scratchpad/map/'
    J=json.load(open(B+'ne_50m_admin_0_countries.geojson'))
    def polys(g): return g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
    for f in J['features']:
        n=f['properties']['ADMIN']
        for p in polys(f['geometry']):
            q=[tuple(v*S for v in pt(*c[:2])) for c in p[0]]
            if n!='Sudan': d.polygon(q,fill=(30,40,52),outline=(52,64,78))
    for f in J['features']:
        if f['properties']['ADMIN']=='Sudan':
            for p in polys(f['geometry']):
                q=[tuple(v*S for v in pt(*c[:2])) for c in p[0]];d.polygon(q,fill=(74,66,50));d.line(q+[q[0]],fill=(222,184,116),width=5)
    R=json.load(open(B+'ne_50m_rivers_lake_centerlines.geojson'))
    for f in R['features']:
        n=(f['properties'].get('name') or '')+(f['properties'].get('name_en') or '')
        if any(k in n for k in('Nile','Nil','Abay','Atbara','Bahr')):
            g=f['geometry']
            for l in (g['coordinates'] if g['type']=='MultiLineString' else [g['coordinates']]):
                d.line([tuple(v*S for v in pt(*c[:2])) for c in l],fill=(92,150,190),width=7,joint='curve')
    return np.array(im.resize((W,H),Image.LANCZOS)).astype('f4')[:,:,::-1].copy()
KRT=pt(32.55,15.55);PSD=pt(37.22,19.6)
