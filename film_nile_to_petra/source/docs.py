import json,sys,html,subprocess;sys.path.insert(0,'tts')
from lines import L,EN
import re
D='/home/user/-/film_nile_to_petra/'
T=json.load(open('timeline.json'));U=json.load(open('used.json'));tx=dict(L);CR=json.load(open('cred.json'))
f=lambda t:'%02d:%02d:%02d,%03d'%(t//3600,t%3600//60,t%60,round(t%1*1000)%1000)
m=lambda t:'%d:%02d'%(t//60,t%60)
S=json.load(open('subs.json'));open(D+'subtitles_en.srt','w').write('\n'.join(f'{i+1}\n{f(max(0,a))} --> {f(b)}\n{s}\n' for i,(a,b,s,n) in enumerate(S)))
o=[];k=1
for n,t,d in T['vo']:
    s=re.sub('[\u064b-\u0652]','',tx[n]);C=['']
    for p in re.findall(r'[^.،؟:]+[.،؟:]?',s):
        if len(C[-1])+len(p)>58 and C[-1]:C.append('')
        C[-1]+=p
    Z=sum(map(len,C));a=t
    for c in C:b=a+d*len(c)/Z;o.append(f'{k}\n{f(a)} --> {f(b)}\n{c.strip()}\n');k+=1;a=b
open(D+'narration_ar.srt','w',encoding='utf8').write('\n'.join(o))
rows=''.join(f'<tr><td class=n>{i+1}</td><td class=t>{html.escape(tx[n])}</td><td class=d>{m(t)}<br><b>{d:.0f} ثانية</b></td></tr>' for i,(n,t,d) in enumerate(T['vo']))
open('work/script.html','w',encoding='utf8').write(f'''<html dir=rtl lang=ar><meta charset=utf8><style>@font-face{{font-family:A;src:url(../fonts/Amiri-Regular.ttf)}}@font-face{{font-family:AB;src:url(../fonts/Amiri-Bold.ttf)}}
body{{font-family:A;font-size:13pt;color:#222;margin:0}}h1{{font-family:AB;font-size:25pt;margin:0}}h2{{font-family:AB;font-size:15pt;color:#8a5a14;margin:2pt 0 8pt}}li{{margin:1pt 0}}table{{border-collapse:collapse;width:100%;margin-top:10pt}}tr{{break-inside:avoid;border-top:1px solid #d9c9a8}}td{{padding:7pt 6pt;vertical-align:top}}.n{{font-family:AB;color:#8a5a14;width:24pt;font-size:16pt}}.t{{font-size:18pt;line-height:1.75}}.d{{width:62pt;text-align:left;color:#666;font-size:11pt}}</style>
<h1>نص التعليق للتسجيل بصوتك</h1><h2>من النيل إلى البتراء.. حضارتان ترويان تاريخ الإنسان</h2>
<ul><li>يكفي تسجيل واحد بالهاتف لكل الفقرات، بالترتيب، مع صمت ثلاث ثوانٍ بين كل فقرتين.</li><li>غرفة هادئة فيها أثاث وستائر، والمكيّف مطفأ، والهاتف على بُعد نحو 20 سنتيمتراً من الفم.</li><li>إذا أخطأت فأعد الفقرة من أولها وأكمل؛ سيُستخدم آخر تسجيل صحيح لها.</li><li>المدة المكتوبة إرشادية، وسيُضبط الفيلم على إيقاعك.</li></ul><table>{rows}</table></html>''')
sat='\n'.join('- '+n+': '+open(f'sat/{n}.txt').read().strip().replace('\n',' ') for n in('khartoum','petra','barkal','meroe','ummqais','suakin','aqaba'))
R='\n'.join(f"| {', '.join(m(t) for t in sorted(set(q['t'])))} | {html.unescape(q['title'])} | {html.unescape(q['author']) or '—'} | {q['lic']} | {q['url']} |" for q in U.values())
open(D+'SOURCES_AND_RIGHTS.md','w',encoding='utf8').write(f'''# من النيل إلى البتراء.. حضارتان ترويان تاريخ الإنسان — المصادر والحقوق

المدة {m(T['total'])} · 1920×1080 · 25 إطاراً/ث · تعليق عربي · ترجمة إنجليزية ظاهرة على الصورة.

## قبل العرض الرسمي
1. **التعليق**: {CR['voice']}.
2. **الموسيقى**: {CR['music']}. المقطوعة المطلوبة من يوتيوب غير مستخدمة؛ يلزم لها ملف صوتي وإذن استخدام من صاحب الحقوق.
3. **المعلومات التاريخية عن السودان** مأخوذة من كتيب «السودان: حضارة وموارد ومستقبل واعد»، ومنه جملة العشائر التي تحمل الأسماء نفسها في البلدين. لم تُراجَع هذه الجملة من مصدر مستقل.
4. الفيديو الحقيقي سوداني (صوت أمريكا VOA، ملكية عامة). مشاهد الأردن صور فوتوغرافية ومشاهد أقمار صناعية ثلاثية الأبعاد.
5. صورتا الدبكة وغزل الصوف قدّمهما صاحب الطلب؛ يلزم التأكد من حق استخدامهما.
6. مشهد العنوان والختام الجامع بين الخزنة ومروي تركيب من صورتين حقيقيتين، ومكتوب ذلك على الشاشة في الختام. العلمان مرسومان رقمياً.
7. مشهد الخرطوم مصوّر قبل حرب أبريل 2023. مسارات الخريطة تقريبية، ولا تظهر فيها حدود سياسية.
8. نسبة صورتي الدفوفة وإناء كرمة إلى مصوّريهما مأخوذة من صفحة «أصحاب الصور» في الكتيب (صفحة 10)، والربط بين كل اسم وصورته استنتاج يلزم تأكيده.
9. صور كثيرة برخصة **CC BY-SA**: تبقى أسماء المصورين في الشارة، ويُستحسن نشر الفيلم برخصة متوافقة.

## المصادر
- فيديو: Voice of America، المواد 7038517 و7850636 و7044497 و7025227 و7027393 و6998077.
- Contains modified Copernicus Sentinel data؛ Copernicus DEM GLO-30/GLO-90 (© DLR/Airbus, provided under COPERNICUS by the European Union and ESA).
{sat}
- الخرائط: Natural Earth. الخطوط: Amiri وNoto Kufi Arabic وSource Sans 3 وCormorant Garamond (SIL OFL).

## الصور
| الموضع | العنوان الأصلي | المصوّر | الرخصة | الرابط |
|---|---|---|---|---|
{R}
''')
open('work/pdf.js','w').write("const{chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://'+process.cwd()+'/work/script.html');await p.waitForTimeout(400);await p.pdf({path:process.argv[2],format:'A4',margin:{top:'16mm',bottom:'14mm',left:'16mm',right:'16mm'}});await b.close()})()")
subprocess.run(['node','work/pdf.js',D+'narration_script_for_recording.pdf'],check=True)
