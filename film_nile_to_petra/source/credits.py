import json,csv,re,urllib.parse
T=json.load(open('timeline.json'));L={x[0]:x for x in json.load(open('list.json'))};A=json.load(open('../attr.json'));A.update(json.load(open('attr2.json')))
EX=json.load(open('ex.json'))
H={}
for r in csv.DictReader(open('oi/hits.csv',encoding='utf8')) if open('oi/hits.csv').readline().startswith('ImageID') else []: H[r['ImageID']]=r
if not H:
    for r in csv.reader(open('oi/hits.csv',encoding='utf8')): H[r[0]]=r
U=[]
def add(s,t):
    if isinstance(s,dict) and s.get('src')=='p': U.append((s['id'],t))
for s in T['shots']:
    a=s['a']
    if 'src' in a: add(a,s['t'])
    for k in 'sj':
        v=a.get(k)
        if isinstance(v,dict): add(v,s['t'])
        elif isinstance(v,int): U.append((v,s['t']))
for n in (451,): U.append((n,T['marks']['f1']))
O={}
for n,t in U:
    if n in O: O[n]['t'].append(t);continue
    if n in EX: O[n]=dict(t=[t],**EX[n]);continue
    p=L[n][1].split('/')[-1][:-4]
    if p.startswith('oi_'):
        r=H.get(p[3:]);r=r if isinstance(r,list) else list(r.values())
        lic=r[4];m=re.search(r'licenses/([\w-]+)/([\d.]+)',lic)
        O[n]=dict(t=[t],author=r[6],lic='CC '+m[1].upper()+' '+m[2] if m else lic,url=r[3],title=r[7],set='Open Images / Flickr')
    else:
        r=A[p];lic=re.sub(r'\(.*','',r[2]).strip();O[n]=dict(t=[t],author=re.sub(r'\s+',' ',r[1]).strip(),lic=lic,url=urllib.parse.unquote(r[0]),title=r[3],set='Wikimedia Commons / Google Landmarks v2')
json.dump(O,open('used.json','w'),ensure_ascii=False,indent=1)
for n,o in O.items(): print(n,'|',o['author'][:45],'|',o['lic'],'|',o['title'][:60])
