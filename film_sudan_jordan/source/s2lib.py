import requests,re,json,sys
from concurrent.futures import ThreadPoolExecutor as T
B='https://sentinel-cogs.s3.us-west-2.amazonaws.com/'
def ls(p):
    r=requests.get(B,params={'list-type':'2','prefix':p,'delimiter':'/','max-keys':'1000'},timeout=30).text
    return re.findall('<Prefix>([^<]+/)</Prefix>',r)
def best(tile):
    z,b,q=re.match(r'(\d+)(\w)(\w\w)',tile).groups();S=[]
    for y,m in ((2023,1),(2023,2),(2022,11),(2022,12),(2023,11),(2022,1),(2022,2),(2023,10)): S+=ls(f'sentinel-s2-l2a-cogs/{int(z)}/{b}/{q}/{y}/{m}/')
    def meta(x):
        n=x.rstrip('/').split('/')[-1]
        try:
            p=requests.get(B+x+n+'.json',timeout=30).json()['properties'];return round(p.get('eo:cloud_cover',99)),p.get('s2:nodata_pixel_percentage',50),x
        except Exception: return 100,0,x
    with T(12) as e: return [r[2] for r in sorted(e.map(meta,S))[:7]]
