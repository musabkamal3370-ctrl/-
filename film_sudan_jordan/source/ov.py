from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np
F='fonts/';W,H=1920,1080
KUFI="NotoKufiArabic%5Bwght%5D.ttf";AM='Amiri-Bold.ttf';AMR='Amiri-Regular.ttf'
_c={}
def font(n,s,w=None):
    k=(n,s,w)
    if k not in _c:
        f=ImageFont.truetype(F+n,s,layout_engine=ImageFont.Layout.RAQM)
        if w:f.set_variation_by_axes([w])
        _c[k]=f
    return _c[k]
GOLD=(228,190,120,255);WH=(250,247,240,255);SAND=(232,221,200,255);ROSE=(232,160,130,255);BLU=(150,200,235,255)
K=lambda s,w=500:font(KUFI,s,w)
def layer(items,shadow=6,size=(W,H),rects=(),k=.8):
    w,h=size;im=Image.new('RGBA',size,(0,0,0,0));sh=Image.new('L',size,0);d=ImageDraw.Draw(im);s=ImageDraw.Draw(sh)
    for x0,y0,x1,y1,c in rects: d.rectangle((x0,y0,x1,y1),fill=c);s.rectangle((x0,y0,x1,y1),fill=160)
    for t,f,c,x,y,a in items:
        if not t: continue
        lat=not any('\u0600'<=q<='\u06ff' for q in t);kw=dict(font=f,anchor=a,direction='ltr' if lat else 'rtl')
        if not lat:kw['language']='ar'
        s.text((x+1,y+2),t,fill=255,**kw);d.text((x,y),t,fill=c,**kw)
    if shadow: sh=sh.filter(ImageFilter.GaussianBlur(shadow)).point(lambda v:min(255,int(v*1.9)))
    a=np.array(im).astype('f4')/255;b=np.array(sh).astype('f4')/255*k
    al=a[...,3];out=al+b*(1-al);rgb=a[...,:3]*al[...,None]
    ys=np.where(out.max(1)>.004)[0];xs=np.where(out.max(0)>.004)[0];y0,y1,x0,x1=ys[0],ys[-1]+1,xs[0],xs[-1]+1
    return rgb[y0:y1,x0:x1,::-1].copy()*255,out[y0:y1,x0:x1,None].copy(),(y0,y1,x0,x1)
def blend(fr,L,o):
    if o<=0:return
    rgb,a,(y0,y1,x0,x1)=L;r=fr[y0:y1,x0:x1];r*=(1-a*o);r+=rgb*o
