import json,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
T=json.load(open('timeline.json'));XF=.6
def grade(b,i):
    s=b[0];old=i in('6104263','6105122','5073077')
    if b in('pre','a1','a2','a3'): g='eq=saturation=1.0:contrast=1.04:gamma=1.03,colorbalance=rm=.03:bm=-.03:rh=.02:bh=-.03'
    elif b[0]=='b' : g='eq=saturation=.48:contrast=1.08:brightness=-.045,colorbalance=rs=-.03:bs=.05:rm=-.04:bm=.05'
    elif b=='testi': g='eq=saturation=.62:contrast=1.05:brightness=-.02,colorbalance=rm=-.02:bm=.03'
    elif b=='c1': g='eq=saturation=.75:contrast=1.06:brightness=-.02,colorbalance=rm=-.01:bm=.02'
    elif b[0]=='c': g='eq=saturation=.78:contrast=1.05:gamma=1.03'
    elif b=='quote': g='eq=saturation=.85:contrast=1.04:brightness=-.05'
    elif b[0]=='d': g='eq=saturation=1.0:contrast=1.03:gamma=1.07,colorbalance=rm=.03:bm=-.03'
    else: g='eq=saturation=%s:contrast=1.04:gamma=1.05,colorbalance=rm=.04:bm=-.03:rh=.02:bh=-.03'%(1.22 if old else 1.06)
    if i[:2]in('78','77') and b[0]=='b' and b!='testi': g='eq=saturation=.6:contrast=1.0:gamma=1.22,colorbalance=rm=-.02:bm=.04'
    if i=='7038517' and b=='e3': g='eq=saturation=.78:contrast=1.0:gamma=1.15'
    if b=='f1': g='eq=saturation=1.15:contrast=1.05,colorbalance=rm=.04:bm=-.02:rh=.05:bh=-.04'
    return g
def go(k):
    s=T['shots'][k]
    if not s['id'][0].isdigit(): return
    cr='crop=iw*.755:ih*.755:iw*.08:0' if s['blk']=='testi' else 'crop=iw*.835:ih*.835:0:ih*.08'
    vf=f"{cr},scale=1920:1080:flags=lanczos,fps=25,{grade(s['blk'],s['id'])},vignette=PI/9,format=yuv420p"
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(s['a']),'-i',f"../dl/{s['id']}.mp4",'-t',str(s['d']+XF+.12),'-an','-vf',vf,'-c:v','libx264','-preset','ultrafast','-crf','12','-threads','2',f'clips/{k:02d}.mp4'],check=True)
with ThreadPoolExecutor(3) as e: list(e.map(go,[int(a) for a in sys.argv[1:]] or range(len(T['shots']))))
