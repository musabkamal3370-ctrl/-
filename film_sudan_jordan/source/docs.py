import json,re,csv,html,importlib.util
D='/home/user/-/film_sudan_jordan/'
T=json.load(open('timeline.json'));U=json.load(open('used.json'))
sp=importlib.util.spec_from_file_location('l','tts/lines.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
tx={a:re.sub('[\u064b-\u0652]','',b) for a,b in m.L}
f=lambda t:'%02d:%02d:%02d,%03d'%(t//3600,t%3600//60,t%60,round(t%1*1000)%1000)
o=[];k=1
for n,t,d in T['vo']:
    s=tx[n];P=re.findall(r'[^.،]+[.،]?',s);C=[''];
    for p in P:
        if len(C[-1])+len(p)>58 and C[-1]: C.append('')
        C[-1]+=p
    L=sum(map(len,C));a=t
    for c in C: b=a+d*len(c)/L;o.append(f'{k}\n{f(a)} --> {f(b)}\n{c.strip()}\n');k+=1;a=b
open(D+'narration_ar.srt','w',encoding='utf8').write('\n'.join(o))
VT={'7038517':'Meroe pyramids / antiquities, 2023','7850636':'Sudan heritage sites & museums','7025227':'Social club, Sudan','6998077':'Sudan teachers','7044497':'Khartoum daily life','7027393':'Khartoum economy','7043058':'Ramadan in Sudan','6992802':'Port Sudan fishermen','7008304':'Farming in Khartoum'}
def d(a):
    if a is None:return ''
    if isinstance(a,int):a=dict(src='p',id=a)
    if a=='v':a=dict(src='v',id='7027393',at=146)
    if a['src']=='v':return f"VOA video {a['id']} @ {a['at']}s ({VT.get(a['id'],'')}) – public domain"
    if a['src']=='f':return f"3-D flyover '{a['id']}' – Copernicus Sentinel-2 + Copernicus DEM"
    if a['src']=='u':return f"صورة من صاحب الطلب: {a['id']}"
    q=U[str(a['id'])];return f"{html.unescape(q['title'])} – {html.unescape(q['author'])} – {q['lic']}"
with open(D+'footage_library.csv','w',encoding='utf-8-sig',newline='') as g:
    w=csv.writer(g);w.writerow(['start','end','type','caption','source_1 (Sudan)','source_2 (Jordan)'])
    for s in T['shots']:
        a=s['a'];c=s['cap'] or '';c=' | '.join(' – '.join(x) if isinstance(x,list) else x for x in c if x)
        if a.get('t'):c=a['n']+': '+a['t']
        w.writerow([round(s['t'],2),round(s['e'],2),s['k'],c]+([d(a),''] if 'src' in a else [d(a.get('s')) or ('map: Natural Earth / Copernicus DEM' if s['k']=='map' else ''),d(a.get('j'))]))
sat='\n'.join('- '+n+': '+open(f'sat/{n}.txt').read().strip().replace('\n',' ') for n in('khartoum','meroe','petra','barkal','suakin','aqaba','gezira','deadsea'))
R='\n'.join(f"| {', '.join('%d:%02d'%(t//60,t%60) for t in sorted(set(q['t'])))} | {html.unescape(q['title'])} | {html.unescape(q['author']) or '—'} | {q['lic']} | {q['url']} |" for q in U.values())
open(D+'SOURCES_AND_RIGHTS.md','w',encoding='utf8').write(f'''# السودان والأردن: حضارتان عريقتان.. وتاريخ لا ينتهي — المصادر والحقوق

المدة {int(T['total']//60)}:{int(T['total']%60):02d} · 1920×1080 · 25 إطاراً/ث.

## ما ينبغي معرفته قبل العرض الرسمي
1. **الفيديو الحقيقي في الفيلم سوداني كله** (صوت أمريكا VOA، ملكية عامة). مشاهد الأردن صور فوتوغرافية حقيقية متحركة، ومشاهد جوية ثلاثية الأبعاد من الأقمار الصناعية. لم يُستخدم تصوير بطائرة مسيّرة.
2. **الصور التي قدّمها صاحب الطلب** (الدبكة، الغزل، الجمل، البتراء/رم/البحر الميت، الوادي، عمّان) استُخدمت كما هي. يلزم التأكد من حق استخدامها. ثلاث منها مكتوب عليها «صورة تعبيرية»: الثلاثية مركّبة، وصورة عمّان عند الغروب تبدو معدّلة أو مولّدة، وصورة الوادي غير معروفة المكان.
3. **التعليق صوت مولَّد حاسوبياً** (Supertonic-3، ‏sherpa-onnx).
4. مشاهد الخرطوم مصوّرة قبل حرب أبريل 2023.
5. الخرائط توضيحية، والمسارات تقريبية، ولا تُظهر أي حدود سياسية.
6. المشهد الختامي الجامع بين مروي والبتراء **مشهد تركيبي** من صورتين حقيقيتين، ومكتوب عليه ذلك. العلمان مرسومان رقمياً.
7. لا تتوفر في الفيلم لقطات للدفوفة نفسها ولا لذيبان وبصيرا ومعبد الأسد بالنقعة؛ عُوّضت بالخرائط وبمواقع قريبة مسمّاة بأسمائها الصحيحة.

## الرخص
- كثير من الصور برخصة **CC BY-SA**: يجب إبقاء أسماء المصورين (موجودة في شارة النهاية وفي الجدول أدناه)، ويُستحسن نشر الفيلم برخصة متوافقة. للاستخدام التجاري أو الحصري استشيروا مختصاً أو استبدلوا هذه الصور.
- عناوين بعض الملفات الأصلية قد لا تطابق الوصف في الفيلم؛ الوصف المعتمد هو المكتوب على الشاشة.

## المصادر
- فيديو: Voice of America، أرقام المواد: {', '.join(VT)}.
- الأقمار الصناعية: Contains modified Copernicus Sentinel data؛ الارتفاعات: Copernicus DEM GLO-30 / GLO-90 (© DLR/Airbus, provided under COPERNICUS by the European Union and ESA).
{sat}
- الخرائط: Natural Earth (ملكية عامة).
- الموسيقى: تأليف أصلي للفيلم، عيّنات VSCO 2 Community Edition (CC0) وآلات مُركّبة حاسوبياً.
- الخطوط: Amiri وNoto Kufi Arabic (SIL OFL).

## الصور
| الموضع | العنوان الأصلي | المصوّر | الرخصة | الرابط |
|---|---|---|---|---|
{R}
''')
