# -*- coding: utf-8 -*-
import html, os, pathlib, re, statistics
from data_countries import C
from exp_a import E as _EA
from exp_b import E as _EB
from exp_c import E as _EC
from exp_d import E as _ED
from deep.context_data import CTX
import deep_render as dr
EXP={}
for _d in (_EA,_EB,_EC,_ED): EXP.update(_d)
CLUSTER={1:"مزیت‌معین صندوق‌دار (MRF/BRS)",2:"مزیت‌معین ماهانه + اتصال به بیمهٔ عمومی",3:"مزیت‌معین با صندوق ذخیرهٔ در حال انباشت",4:"بیمهٔ اجتماعی چندلایه + پل زودهنگام",5:"مزیت‌معین CARE بدون صندوق",6:"مزیت‌معین بودجه‌ای (PAYG)",7:"مزیت‌معین بودجه‌ای در حساب ویژه (CAS)",8:"مزیت‌معین بودجه‌ای با ضریب کاهنده",9:"گذار به نظام مشارکتی کامل",10:"مزیت‌معین با تمامیت و هم‌پایه‌سازی",11:"مزیت‌معین صندوق‌دار (PSP)",12:"مزیت‌معین بودجه‌ای + تعاونی انباشتی",13:"مزیت‌معین خزانه‌ای (ISSFAM)",14:"گذار DB به DC (ADF Super)",15:"مزیت‌معین → رژیم عمومی",16:"مستمری پایه + صندوق مکمل OYAK",17:"PAYG با انباشت نزد ASABRI",18:"میانگین حقوق → طرح همبستگی SPR",19:"مزیت‌معین کسوری (عضو/دولت)",20:"مشارکت‌معین در PUBLICA + بیمهٔ نظامی",21:"مزیت‌معین بودجه‌ای دو رژیمی",22:"مزیت‌معین نیمه‌سرمایه (صندوق)",23:"مزیت‌معین بودجه‌ای در اصلاح سن",24:"مزیت‌معین مؤسسه‌ای + بودجه ملی",25:"مزیت‌معین بودجه‌ای + مستمری پل",26:"هیبرید نسلی DB/DC (PA16)",27:"مزیت‌معین میانگین خدمت + انباشت سریع",28:"حساب انفرادی SAVER/Premium",29:"مزیت‌معین حکومتی (مدل شارجه)",30:"مستمری عمومی + سن ویژه",31:"کارمند رسمی → حساب APG",32:"مزیت‌معین بودجه‌ای + GPF",33:"مزیت‌معین خاص (CREMIL)",34:"هیبرید LTAT انباشتی + مستمری DB",35:"بیمهٔ اجتماعی دفاعی",36:"مزیت‌معین بودجه‌ای با تبدیل ۵۰٪",37:"مزیت‌معین غیرمشارکتی شاخص‌دار",38:"رسمی بودجه‌ای + قراردادی DC",39:"مزیت‌معین صندوق‌دار (GEPF/PIC)",40:"مزیت‌معین با میانگین‌گیری رو به گسترش"}
_repl_sorted=sorted(C, key=lambda c:-float(c['repl25']))
REPL_RANK={c['rank']:i+1 for i,c in enumerate(_repl_sorted)}
_vals=sorted(float(c['repl25']) for c in C)
MEDIAN_REPL=(_vals[19]+_vals[20])/2
ROOT=pathlib.Path(__file__).resolve().parent

def e(s): return html.escape(str(s), quote=True)
def gdp_fa(s): return str(s).replace(',', '\u066c').translate(str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹'))
def fa_num(x):
    return str(x).replace('0','۰').replace('1','۱').replace('2','۲').replace('3','۳').replace('4','۴').replace('5','۵').replace('6','۶').replace('7','۷').replace('8','۸').replace('9','۹')

# ---------- SVG helpers ----------
def hbar_chart(title, items, unit="٪", color="#14507a", w=920, vmax=None):
    # RTL bar chart: labels anchored at right edge inside viewBox, bars extend leftwards
    if not items: return ""
    import math
    vmax = vmax or max(v for _,v in items)
    # sqrt scale so small values remain visible (GDP chart)
    def scale(v): return math.sqrt(v/vmax) if vmax else 0
    rowh=26; top=44; right_edge=872; bar_right=638; maxbw=425
    h=top+len(items)*rowh+18
    s=[f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" role="img">']
    s.append(f'<text x="{w//2}" y="24" text-anchor="middle" font-size="17" font-weight="bold" fill="#0f2a44">{e(title)}</text>')
    for i,(lab,v) in enumerate(items):
        y=top+i*rowh; bw=maxbw*scale(v)
        x0=bar_right-bw
        s.append(f'<text x="{bar_right+14}" y="{y+16}" text-anchor="start" direction="ltr" font-size="13" fill="#222">{e(lab)}</text>')
        s.append(f'<rect x="{x0:.0f}" y="{y+2}" width="{bw:.0f}" height="15" rx="3" fill="{color}"/>')
        s.append(f'<text x="{x0-8:.0f}" y="{y+15}" text-anchor="end" direction="ltr" font-size="11.5" font-weight="bold" fill="#14507a">{v:g}{unit}</text>')
    s.append(f'<text x="{bar_right-maxbw}" y="{h-4}" font-size="10" fill="#888">(مقیاس: جذر ــ برای خوانایی مقادیر کوچک)</text>')
    s.append('</svg>')
    return ''.join(s)

def tree_svg():
    W,H=980,430
    def box(x,y,w,h,t,sub,fill="#eaf2f8",stroke="#14507a",tc="#0f2a44"):
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>'
                f'<text x="{x+w/2}" y="{y+26}" text-anchor="middle" font-size="15" font-weight="bold" fill="{tc}">{t}</text>'
                f'<text x="{x+w/2}" y="{y+48}" text-anchor="middle" font-size="11.5" fill="#444">{sub}</text>')
    def line(x1,y1,x2,y2):
        return f'<path d="M{x1} {y1} L{x2} {y1} L{x2} {y2}" fill="none" stroke="#14507a" stroke-width="1.6"/>'
    s=[f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">']
    s.append(box(370,8,240,58,"نظام‌های بازنشستگی نظامی","بر اساس مبنای تعهد و تأمین مالی","#0f2a44","#0f2a44","#fff"))
    # fix text color for header (second text already dark) - overlay white texts
    s.append('<text x="490" y="34" text-anchor="middle" font-size="15" font-weight="bold" fill="#fff">نظام‌های بازنشستگی نظامی</text>')
    s.append('<text x="490" y="56" text-anchor="middle" font-size="11.5" fill="#cfe3f5">بر اساس مبنای تعهد و تأمین مالی</text>')
    cols=[(30,"مزایای معینِ بودجه‌ای","PAYG · فرانسه، روسیه، لهستان\nبرزیل، هند، فیلیپین"),
          (255,"مزایای معین + صندوق ذخیره","آمریکا، کانادا، آلمان، تایوان\nآفریقای جنوبی (GEPF)"),
          (480,"هیبرید و گذار","بریتانیا CARE، ایتالیا، استرالیا\nهلند SPR، اسپانیا/اتریش/رومانی"),
          (705,"حساب‌های انفرادی (DC)","سنگاپور SAVER، OYAK ترکیه\nمالزی LTAT، بخش جدید سوئد")]
    for x,t,sub in cols:
        s.append(line(490,66,x+110,110))
        # multi-line box manually
        lines=sub.split("\n")
        s.append(f'<rect x="{x}" y="110" width="220" height="92" rx="10" fill="#eaf2f8" stroke="#14507a" stroke-width="1.6"/>')
        s.append(f'<text x="{x+110}" y="138" text-anchor="middle" font-size="14.5" font-weight="bold" fill="#0f2a44">{e(t)}</text>')
        for j,ln in enumerate(lines):
            s.append(f'<text x="{x+110}" y="{162+j*18}" text-anchor="middle" font-size="11.5" fill="#333">{e(ln)}</text>')
    s.append(box(120,265,330,86,"لایه‌های مکمل نظامی","مستمری پل (اسرائیل) · EDP/UGM · مزایای ازکارافتادگی\nبیمه نظامی سوئیس · جبران آسیب AFCS"))
    s.append(box(530,265,330,86,"لایه‌های عمومی/پس از خدمت","CPF سنگاپور · TSP آمریکا · AHV سوئیس\nانتقال سوابق به بیمه عمومی چین و ژاپن"))
    s.append(line(140,202,285,265)); s.append(line(840,202,695,265))
    s.append('<text x="490" y="405" text-anchor="middle" font-size="12.5" fill="#555">شکل ۱ ـ درختوارهٔ گونه‌شناسی نظام‌ها در ۴۰ اقتصاد برتر (۲۰۲۶)</text>')
    s.append('</svg>')
    return ''.join(s)

def flow_svg():
    W,H=980,300
    steps=[("۱","ثبت‌نام و احراز","سابقه، درجه، وضعیت حقوقی"),
           ("۲","وصول مشارکت","عضو / کارفرما / دولت"),
           ("۳","انباشت یا تعهد","حساب فردی یا DB"),
           ("۴","خروج و احراز استحقاق","سن، سابقه، سلامت"),
           ("۵","محاسبه و پرداخت","فرمول، یکجا/مستمری"),
           ("۶","شاخص‌سازی و بازبینی","تورم، حقوق فعال، ارزش‌گذاری")]
    s=[f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">']
    bw,bh,gap=140,92,18; x0=20; y=60
    for i,(n,t,sub) in enumerate(steps):
        x=x0+i*(bw+gap)
        # RTL flow right->left: reverse visual order
        xr=W-x-bw
        s.append(f'<rect x="{xr}" y="{y}" width="{bw}" height="{bh}" rx="12" fill="#0f2a44" stroke="#0f2a44"/>')
        s.append(f'<circle cx="{xr+bw/2}" cy="{y+20}" r="13" fill="#d9a441"/><text x="{xr+bw/2}" y="{y+25}" text-anchor="middle" font-size="13" font-weight="bold" fill="#0f2a44">{n}</text>')
        s.append(f'<text x="{xr+bw/2}" y="{y+52}" text-anchor="middle" font-size="13.5" font-weight="bold" fill="#fff">{t}</text>')
        s.append(f'<text x="{xr+bw/2}" y="{y+72}" text-anchor="middle" font-size="10.5" fill="#cfe3f5">{sub}</text>')
        if i<len(steps)-1:
            xa=xr; xb=xr-gap
            s.append(f'<path d="M{xa} {y+bh/2} L{xb+4} {y+bh/2}" stroke="#14507a" stroke-width="3"/><path d="M{xb+12} {y+bh/2-6} L{xb} {y+bh/2} L{xb+12} {y+bh/2+6}" fill="none" stroke="#14507a" stroke-width="3"/>')
    s.append(f'<path d="M{W-90} {y+bh+18} L90 {y+bh+18} L90 {y+bh+52} L{W-130} {y+bh+52}" fill="none" stroke="#d9a441" stroke-width="2" stroke-dasharray="7 5"/>')
    s.append(f'<text x="{W/2}" y="{y+bh+78}" text-anchor="middle" font-size="12" fill="#7a5a12">بازخورد: نتایج ارزش‌گذاری بیمه‌ای → اصلاح نرخ مشارکت / سن / فرمول</text>')
    s.append(f'<text x="{W/2}" y="{y+bh+108}" text-anchor="middle" font-size="13" font-weight="bold" fill="#0f2a44">شکل ۲ ـ فلوچارت چرخهٔ عمر صندوق بازنشستگی نظامی</text>')
    s.append('</svg>')
    return ''.join(s)

def line_chart():
    years=[2019,2020,2021,2022,2023,2024]; vals=[54.3,56.5,59.8,60.7,66.6,72.0]
    W,H=920,300; x0,y0,x1,y1=90,40,860,240
    def X(i): return x0+(x1-x0)*i/(len(years)-1)
    def Y(v): return y1-(v-50)/(80-50)*(y1-y0)
    pts=" ".join(f"{X(i):.0f},{Y(v):.0f}" for i,v in enumerate(vals))
    s=[f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">']
    s.append(f'<text x="{W/2}" y="22" text-anchor="middle" font-size="16" font-weight="bold" fill="#0f2a44">روند نسبت تأمین مالی صندوق بازنشستگی نظامی آمریکا (مبنای ارزش‌گذاری بیمه‌ای)</text>')
    for g in [50,60,70,80]:
        s.append(f'<line x1="{x0}" y1="{Y(g):.0f}" x2="{x1}" y2="{Y(g):.0f}" stroke="#d5deea"/><text x="{x0-8}" y="{Y(g)+4:.0f}" text-anchor="end" font-size="11" fill="#555">{g}٪</text>')
    s.append(f'<polyline points="{pts}" fill="none" stroke="#14507a" stroke-width="3"/>')
    for i,(yr,v) in enumerate(zip(years,vals)):
        s.append(f'<circle cx="{X(i):.0f}" cy="{Y(v):.0f}" r="5" fill="#d9a441" stroke="#0f2a44"/>')
        s.append(f'<text x="{X(i):.0f}" y="{Y(v)-12:.0f}" text-anchor="middle" font-size="12" font-weight="bold" fill="#14507a">{v:g}٪</text>')
        s.append(f'<text x="{X(i):.0f}" y="{y1+22}" text-anchor="middle" font-size="11.5" fill="#333">{yr}</text>')
    s.append(f'<text x="{W/2}" y="{H-8}" text-anchor="middle" font-size="11.5" fill="#666">منبع: ارزش‌گذاری‌های بیمه‌ای MRF؛ مبنای حسابداری سال ۲۰۲۵ رقم دیگری (۵۸٫۶٪) می‌دهد — به متن فصل آمریکا مراجعه شود.</text>')
    s.append('</svg>')
    return ''.join(s)

CSS = r"""
@font-face{font-family:'Vazirmatn';src:url('Vazirmatn-Regular.ttf') format('truetype');font-weight:400}
@font-face{font-family:'Vazirmatn';src:url('Vazirmatn-Medium.ttf') format('truetype');font-weight:500}
@font-face{font-family:'Vazirmatn';src:url('Vazirmatn-Bold.ttf') format('truetype');font-weight:700}
@font-face{font-family:'Vazirmatn';src:url('Vazirmatn-ExtraBold.ttf') format('truetype');font-weight:800}
*{box-sizing:border-box}
html{direction:rtl}
body{font-family:'Vazirmatn',Tahoma,sans-serif;margin:0;color:#1c2733;font-size:13.5px;line-height:1.95;background:#fff}
@page{size:A4;margin:18mm 16mm 20mm 16mm; @bottom-center{content:"صندوق‌های بازنشستگی نظامی در ۴۰ اقتصاد برتر جهان — دائرةالمعارف تطبیقی ۲۰۲۶";font-family:'Vazirmatn';font-size:9px;color:#7b8aa0} @bottom-left{content:counter(page);font-family:'Vazirmatn';font-size:10px;color:#14507a}}
h1{font-size:26px;color:#0f2a44;line-height:1.5}
h2{font-size:20px;color:#0f2a44;border-bottom:3px solid #d9a441;padding-bottom:6px;margin-top:26px}
h3{font-size:16px;color:#14507a;margin-top:20px}
h4{font-size:14px;color:#0f2a44;margin:14px 0 4px}
p{text-align:justify;margin:6px 0}
.small{font-size:11.5px;color:#526273}
.ltr{direction:ltr;text-align:left;font-family:Consolas,monospace;font-size:9.5px;word-break:break-all}
table{width:100%;border-collapse:collapse;margin:10px 0;font-size:12px}
th{background:#0f2a44;color:#fff;padding:7px 8px;text-align:right;font-weight:700}
td{border:1px solid #cfdae6;padding:6px 8px;vertical-align:top}
tr:nth-child(even) td{background:#f4f8fc}
.cover{height:297mm;background:linear-gradient(160deg,#0f2a44 0%,#14507a 55%,#1d6a8a 100%);color:#fff;padding:38mm 20mm;page-break-after:always;position:relative}
.cover .kicker{color:#d9a441;font-weight:800;font-size:16px;letter-spacing:.5px}
.cover h1{color:#fff;font-size:40px;line-height:1.6;margin:18mm 0 6mm}
.cover .sub{font-size:19px;color:#d7e7f5;line-height:2}
.cover .meta{position:absolute;bottom:24mm;right:20mm;left:20mm;border-top:1px solid rgba(255,255,255,.4);padding-top:6mm;font-size:14px;color:#d7e7f5}
.badge{display:inline-block;background:#d9a441;color:#0f2a44;font-weight:800;border-radius:20px;padding:2px 12px;font-size:12px}
.card{border:1px solid #cfdae6;border-radius:12px;padding:14px 16px;margin:12px 0;background:#fbfdff}
.kpi{display:flex;gap:10px;margin:12px 0}
.kpi div{flex:1;background:#eaf2f8;border-top:4px solid #14507a;border-radius:10px;padding:10px;text-align:center}
.kpi b{display:block;font-size:20px;color:#0f2a44}
.formula{background:#0f2a44;color:#fff;border-radius:12px;padding:16px 18px;margin:14px 0;font-size:14.5px;line-height:2}
.formula .gold{color:#d9a441;font-weight:800}
.note{border-right:5px solid #d9a441;background:#fff8ec;padding:10px 14px;margin:12px 0;border-radius:6px}
.warn{border-right:5px solid #b42318;background:#fdf0ef;padding:10px 14px;margin:12px 0;border-radius:6px}
.country-head{background:linear-gradient(90deg,#0f2a44,#14507a);color:#fff;border-radius:14px;padding:16px 20px;margin:6px 0 14px;page-break-after:avoid}
.country-head h2{color:#fff;border:0;margin:0;padding:0;font-size:23px}
.country-head .chips{margin-top:8px}
.chip{display:inline-block;background:rgba(255,255,255,.16);border:1px solid rgba(255,255,255,.45);color:#fff;border-radius:16px;padding:2px 11px;font-size:11.5px;margin-left:6px}
.snap td:first-child{width:24%;background:#eaf2f8;font-weight:700;color:#0f2a44}
.sec{page-break-inside:avoid}
.pagebreak{page-break-before:always}
figure{margin:14px 0;text-align:center;page-break-inside:avoid}
figcaption{font-size:11.5px;color:#526273;margin-top:4px}
.toc td:first-child{width:12%;font-weight:800;color:#14507a;text-align:center}
ul{margin:6px 0;padding-right:20px}
li{margin:3px 0;text-align:justify}
.src{font-size:10px;color:#526273;border-top:1px dashed #b9c9dc;margin-top:14px;padding-top:8px}
.tag{display:inline-block;font-size:10.5px;background:#e8f0f7;color:#14507a;border-radius:10px;padding:1px 8px;margin:1px}
svg{max-width:100%;height:auto}
.avoid{page-break-inside:avoid}
h4{break-after:avoid;page-break-after:avoid}
h3{break-after:avoid;page-break-after:avoid;border-right:4px solid #d9a441;padding-right:9px}
table.deep{font-size:11.5px;line-height:1.75}
table.deep td{padding:4px 7px}
table.deep th{padding:5px 7px}
thead{display:table-header-group}
tr{page-break-inside:avoid;break-inside:avoid}
table.ctx td:first-child{width:46%;background:#eaf2f8;font-weight:700;color:#0f2a44}
sup.cite{font-size:8.5px;color:#14507a;line-height:0;padding-right:1px}
ol{margin:6px 0;padding-right:22px}
ol li{margin:3px 0;text-align:justify}
ol.srclist{font-size:10px;color:#526273;line-height:1.6;direction:ltr;text-align:left;padding-left:22px;padding-right:0}
ol.srclist li{margin:2px 0;text-align:left}
ol.srclist .ltr{display:block}
.marker{font-size:1px;color:transparent}
.toc2 td{padding:3px 8px}
.toc2 td:first-child{width:9%;text-align:center;font-weight:800;color:#14507a}
.toc2 td:last-child{width:9%;text-align:center}
bdi{unicode-bidi:isolate}
"""

def fnum(x, d=1):
    t = f"{x:,.{d}f}" if d else f"{int(round(x)):,}"
    if d and t.endswith('0' * d):
        t = t[:-(d + 1)]
    return dr.fa(t.replace(',', '\u066c').replace('.', '\u066b'))

def fa_ranges(ranks):
    """[1,2,3,5] -> '۱ تا ۳ و ۵'."""
    runs=[]
    for r in sorted(ranks):
        if runs and r==runs[-1][1]+1: runs[-1][1]=r
        else: runs.append([r,r])
    return ' و '.join(dr.fa(a) if a==b else f"{dr.fa(a)} تا {dr.fa(b)}" for a,b in runs)

DEEP_RANKS=[c['rank'] for c in C if dr.load(c['rank'])]
BRIEF_RANKS=[c['rank'] for c in C if c['rank'] not in DEEP_RANKS]

def edition_note():
    items=('پارامترهای کلیدی، تاریخچه، شرایط استحقاق و مسیرهای خروج، محاسبهٔ مزایا، ازکارافتادگی و بازماندگان، '
           'شاخص‌سازی و مالیات، وضعیت مالی، حکمرانی، مناقشات و درس‌های سیاستی، همراه با فهرست شماره‌دار منابع هر فصل')
    if not BRIEF_RANKS:
        return f'در این ویرایش تفصیلی، هر ۴۰ فصل کشوری گسترش یافته است: {items}.'
    return (f'در این ویرایش، فصل‌های کشوری {fa_ranges(DEEP_RANKS)} گسترش یافته‌اند: {items}. '
            f'فصل‌های {fa_ranges(BRIEF_RANKS)} هنوز در قالب فشردهٔ ویرایش نخست‌اند و ارقام آن‌ها بازبینی نشده است.')

def context_table(rank):
    if rank not in CTX:
        return ''
    usd, gdp, gov, yr, pers, pyr, le, leyr = CTX[rank]
    rows = [("هزینهٔ نظامی سالانه", f"{fnum(usd)} میلیارد دلار ({dr.fa(yr)})"),
            ("هزینهٔ نظامی به GDP", f"{fnum(gdp, 2)}٪ ({dr.fa(yr)})"),
            ("سهم هزینهٔ نظامی از مخارج دولت عمومی", f"{fnum(gov, 2)}٪ ({dr.fa(yr)})"),
            ("پرسنل نیروهای مسلح (شامل شبه‌نظامی، برآورد IISS)", f"{fnum(pers, 0)} هزار نفر ({dr.fa(pyr)})"),
            ("امید به زندگی در بدو تولد (کل جمعیت)", f"{fnum(le)} سال ({dr.fa(leyr)})")]
    body = ''.join(f'<tr><td>{e(a)}</td><td>{e(b)}</td></tr>' for a, b in rows)
    return ('<h4>شاخص‌های زمینه‌ای کشور</h4><table class="deep ctx">' + body + '</table>'
            '<p class="small">منبع: بانک جهانی، World Development Indicators (برگرفته از SIPRI و IISS)، دریافت دسامبر ۲۰۲۶. امید به زندگی برای کل جمعیت است و امید به زندگی در سن خروج از خدمت بالاتر است.</p>')

def sources_html(c, deep):
    items = []
    seen = set()
    if deep:
        for n, title, url in deep['_sources']:
            seen.add(url.split('?')[0].rstrip('/'))
            items.append(f'<li value="{n}"><bdi>{e(title)}</bdi><span class="ltr">{e(url)}</span></li>')
    extra = [u for u in c['src'] if u.split('?')[0].rstrip('/') not in seen]
    out = '<div class="src"><b>منابع منتخب و مستندات:</b>'
    if items:
        out += '<ol class="srclist">' + ''.join(items) + '</ol>'
    if extra:
        out += ('<p class="small">منابع تکمیلی ویرایش نخست:</p>' if items else '<br/>')
        out += '<br/>'.join(f'<span class="ltr">{e(u)}</span>' for u in extra)
    return out + '</div>'

def country_html(c, idx):
    x=EXP.get(c['rank'],{})
    deep=dr.load(c['rank'])
    def d(name):
        return dr.blocks(deep.get(name, [])) if deep else ''
    def sec(title, *bodies):
        body=''.join(b for b in bodies if b)
        return f'<h3>{title}</h3>{body}' if body else ''
    def p(t):
        return f'<p>{e(t)}</p>' if t else ''
    rows=[("نام نهاد / صندوق",c['inst']),("مبنای قانونی",c['local']),("گونه نظام",c['typ']),("تأمین مالی",c['fin']),("اعضا و آمار کلیدی",c['members']),
          ("سهم از GDP جهان (۲۰۲۶)", f"{fnum(float(c['gdp'].replace(',',''))/128000*100)}٪ از GDP حدود ۱۲۸ تریلیونی جهان"),
          ("خوشهٔ مالی", CLUSTER.get(c['rank'],"—")),
          ("جایگاه نرخ جایگزینی ۲۵ساله", f"رتبهٔ {fa_num(REPL_RANK[c['rank']])} در میان ۴۰ کشور (مقدار: {fnum(float(c['repl25']))}٪؛ میانهٔ ۴۰ کشور {fnum(float(MEDIAN_REPL))}٪)")]
    snap=''.join(f'<tr><td>{e(k)}</td><td>{e(v)}</td></tr>' for k,v in rows)
    share=float(c['gdp'].replace(',',''))/128000*100
    diff=float(c['repl25'])-MEDIAN_REPL
    if diff>0: rel=f"{fnum(diff)} واحد درصد بالاتر"
    elif diff<0: rel=f"{fnum(abs(diff))} واحد درصد پایین‌تر"
    else: rel="هم‌تراز"
    comp=(f"نرخ جایگزینی تقریبی در ۲۵ سال خدمت این کشور {fnum(float(c['repl25']))}٪ است و در ترتیب نزولی ۴۰ کشور در جایگاه {fa_num(REPL_RANK[c['rank']])} قرار می‌گیرد؛ یعنی {rel} از میانهٔ {fnum(float(MEDIAN_REPL))}٪. "
          f"اقتصاد این کشور با GDP نامی {gdp_fa(c['gdp'])} میلیارد دلار، حدود {fnum(share)}٪ از تولید جهان در ۲۰۲۶ را تشکیل می‌دهد ــ اما اندازهٔ اقتصاد، سخاوت مستمری را تعیین نمی‌کند؛ معماری صندوق و سن خروج تعیین‌کننده‌اند. خوشهٔ مالی: <b>{e(CLUSTER.get(c['rank'],'—'))}</b>.")
    params=sec('در یک نگاه: پارامترهای کلیدی', d('params'))
    curve=dr.curve_svg(deep.get('curve', []), 'نرخ مستمری بر حسب سال خدمت') if deep else ''
    curve=f'<figure>{curve}</figure>' if curve else ''
    risk=(f'<div class="note"><b>ریسک و درس سیاستی:</b> {e(c["risk"])}<br/><span class="small">نرخ جایگزینی تقریبی در ۲۵ سال خدمت (در صورت تعریف‌پذیری فرمول DB): '
          f'<b>{fnum(float(c["repl25"]))}٪</b> ــ برای نظام‌های DC این عدد «معادل تقریبی» است و در جدول تطبیقی با ستاره مشخص شده است.</span></div>')
    body=[
        f'<table class="snap">{snap}</table>',
        params,
        context_table(c['rank']),
        sec('تصویر کلی نظام و جایگاه آن', p(x.get('o','')), d('forces')),
        sec('تاریخچه، مبنای قانونی و اصلاحات', d('history'), f'<p><b>خلاصهٔ اصلاحات:</b> {e(c["past"])}</p>'),
        sec('شرایط استحقاق، مسیر خدمت و خروج', p(c['cond']), p(x.get('c','')), d('eligibility')),
        sec('فرمول مزایا و محاسبه', f'<div class="formula"><span class="gold">فرمول مزایا ـ</span> {e(c["formula"])}</div>', d('calc'), curve),
        sec('مثال عددی: از حقوق مبنا تا مستمری اول', f'<div class="card">{e(x.get("w",""))}</div>' if x.get('w') else ''),
        sec('ازکارافتادگی، بازماندگان و مزایای مکمل', d('disability')),
        sec('شاخص‌سازی، مالیات و اشتغال پس از خدمت', d('indexation')),
        sec('تأمین مالی و وضعیت مالی', p(c['contrib']), p(c['money']), p(x.get('f','')), d('finance')),
        sec('نقش دولت و حکمرانی', p(c['gov']), d('governance')),
        sec('اصلاحات در جریان، مناقشات و چشم‌انداز', p(c['future']), d('debates')),
        sec('درس‌های سیاستی', d('lessons'), risk),
        f'<div class="card"><b>خوانش تطبیقی:</b> {comp}</div>',
        sources_html(c, deep),
    ]
    return f"""
<section class="country pagebreak">
<div class="country-head"><span class="marker">CHMARK{c['rank']:02d}</span><h2>فصل {fa_num(c['rank'])} ـ {e(c['fa'])} <span style="font-size:14px;color:#d9a441">({e(c['en'])})</span></h2>
<div class="chips"><span class="chip">رتبهٔ GDP ‏{fa_num(c['rank'])} از ۴۰</span><span class="chip">GDP نامی ۲۰۲۶: {gdp_fa(c['gdp'])} میلیارد دلار</span><span class="chip">{e(c['typ'].split('؛')[0][:52])}</span></div></div>
{''.join(body)}
</section>"""

def build(page_map=None):
    page_map = page_map or {}
    parts=[]
    # COVER
    parts.append(f"""<div class="cover"><div class="kicker">دائرةالمعارف تطبیقی ــ مطالعات راهبردی تأمین اجتماعی</div>
<h1>صندوق‌های بازنشستگی<br/>نیروهای نظامی در ۴۰ اقتصاد برتر جهان</h1>
<div class="sub">مطالعهٔ تطبیقی جامعِ ساختار صندوق‌ها، اقدامات مالی و گذشته، اعضا،<br/>برنامه‌های آتی و نقش دولت‌ها ــ با نمودارها، درختواره‌ها، فلوچارت‌ها و فرمول‌های بیمه‌ای</div>
<div style="margin-top:14mm"><span class="badge">ویرایش تفصیلی ــ دسامبر ۲۰۲۶</span></div>
<div class="meta">چارچوب رتبه‌بندی: تولید ناخالص داخلی نامی ۲۰۲۶ ــ چشم‌انداز اقتصاد جهانی صندوق بین‌المللی پول (اکتبر ۲۰۲۶)<br/>پوشش: ۴۰ کشور نخست جهان &nbsp;|&nbsp; مبنا: قوانین، گزارش‌های مالی و ارزش‌گذاری‌های بیمه‌ای رسمی تا دسامبر ۲۰۲۶</div></div>""")

    # title page / شناسنامه
    parts.append("""<div class="pagebreak"></div><h2>شناسنامهٔ کتاب</h2>
<table>
<tr><td style="width:26%;font-weight:bold;background:#eaf2f8">عنوان</td><td>صندوق‌های بازنشستگی نیروهای نظامی در ۴۰ اقتصاد برتر جهان: ساختار، تأمین مالی، اصلاحات و نقش دولت (مطالعه تطبیقی ـ دائرةالمعارف)</td></tr>
<tr><td style="font-weight:bold;background:#eaf2f8">نوع سند</td><td>کتاب مرجع رسمی/اداری ــ فصل‌بندی دائرةالمعارفی با نمایه کشورها، جداول تطبیقی و پیوست منابع</td></tr>
<tr><td style="font-weight:bold;background:#eaf2f8">وضعیت داده‌ها</td><td>مبتنی بر اسناد رسمی و گزارش‌های منتشرشده تا دسامبر ۲۰۲۶؛ موارد ناقص با برچسب «شکاف داده» مشخص شده‌اند. __EDITION_NOTE__</td></tr>
<tr><td style="font-weight:bold;background:#eaf2f8">هشدار تفسیری</td><td>«نرخ جایگزینی در ۲۵ سال» برای مقایسه سریع است و برای نظام‌های DC یا مختلط تقریبی/معادل‌سازی‌شده است؛ عدد حقوقی هر کشور فقط فرمول درج‌شده در فصل همان کشور است.</td></tr>
</table>
<div class="note"><b>نحوهٔ ارجاع:</b> در پانوشت هر فصل، نشانی کامل منابع منتخب آمده است. فهرست یکپارچهٔ منابع در پیوست ب آمده تا کتاب بدون دسترسی برخط نیز قابل استناد و راستی‌آزمایی باشد.</div>
<h2>فهرست مطالب</h2>""".replace('__EDITION_NOTE__',edition_note()))
    toc=[("۱","پیشگفتار و روش‌شناسی"),("۲","رتبه‌بندی ۴۰ اقتصاد برتر و جایگاه بازنشستگی نظامی"),("۳","گونه‌شناسی نظام‌ها: درختوارهٔ مدل‌ها"),("۴","مفاهیم و فرمول‌های بیمه‌ای صندوق"),("۵","فلوچارت چرخهٔ عمر صندوق و حکمرانی"),("۶","مقایسهٔ مالی و جداول تطبیقی"),("۷","نقش دولت در صندوق‌های بازنشستگی نظامی"),("۸","روندهای اصلاحی ۲۰۱۸ تا ۲۰۲۶"),("۹","درس‌ها و ملاحظات سیاستی"),("۱۰","دائرةالمعارف کشورها (فصل‌های ۱ تا ۴۰)"),("پیوست الف","واژه‌نامهٔ تخصصی"),("پیوست ب","فهرست منابع"),("پیوست ج","شکاف‌های داده و سطح اطمینان")]
    parts.append('<table class="toc">'+''.join(f'<tr><td>{e(a)}</td><td>{e(b)}</td></tr>' for a,b in toc)+'</table>')
    parts.append('<p class="small">فصل‌های کشورها به ترتیب رتبهٔ GDP ‏۲۰۲۶ تنظیم شده‌اند: آمریکا (۱) تا رومانی (۴۰). شمارهٔ فصل هر کشور با رتبهٔ آن یکسان است تا ارجاع متقابل جداول ممکن شود.</p>')

    # Ch1 methodology
    parts.append("""<div class="pagebreak"></div><h2>فصل ۱ ـ پیشگفتار و روش‌شناسی</h2>
<p>این کتاب پاسخ به یک پرسش سیاستی است: دولت‌ها چگونه «تعهد بلندمدتِ بازنشستگی نظامیان» را ــ که معمولاً با خروج زودهنگام، حقوق نهایی بالا و ریسک‌های خدمتی خاص همراه است ــ تأمین مالی، مدیریت و اصلاح می‌کنند؟ برای پاسخ، نظام بازنشستگی نظامی در هر یک از ۴۰ اقتصاد برتر جهان بر اساس GDP نامی ۲۰۲۶ (چشم‌انداز اقتصاد جهانی صندوق بین‌المللی پول) به‌صورت یک مدخل دائرةالمعارفی مستقل بررسی شده است.</p>
<h3>معیارهای پوشش هر مدخل</h3>
<ul><li><b>ساختار صندوق و مبنای قانونی:</b> نهاد پرداخت‌کننده، قانون حاکم و نوع طرح (DB/DC/هیبرید).</li>
<li><b>اعضا و آمار:</b> فعال، بازنشسته، معوق و بازمانده؛ در صورت انتشار رسمی.</li>
<li><b>شرایط استحقاق:</b> سن، سابقه، ازکارافتادگی و مسیرهای خاص (خروج زودهنگام، ذخیره، پل).</li>
<li><b>فرمول مزایا و نرخ‌های مشارکت</b> با اعداد حقوقی مصوب.</li>
<li><b>اقدامات مالی و ارقام روز:</b> دارایی، تعهد، کسری/مازاد، کسری سالانه و شکاف درآمد-مصرف.</li>
<li><b>نقش دولت:</b> کارفرما، قانون‌گذار، تضمین‌گر کسری، ناظر و سرمایه‌گذار.</li>
<li><b>اقدامات گذشته و اصلاحات</b> و <b>برنامه‌های آتی</b> اعلام‌شده تا دسامبر ۲۰۲۶.</li></ul>
<h3>روش گردآوری و راستی‌آزمایی</h3>
<p>برای هر کشور، منابع به ترتیب اولویت اسناد رسمی (قوانین، بودجه، گزارش‌های سالانه صندوق و ارزش‌گذاری بیمه‌ای) و سپس منابع معتبر ثانویه (parliamentary briefings، بانک‌های مرکزی/وزارت‌ها، رسانه‌های تخصصی) بررسی شدند. پژوهش‌های قبلی در فایل <span class="ltr">research/notes_01.md</span> نگهداری شده تا هر عدد این کتاب قاب ردیابی به منبع داشته باشد. جست‌وجوها به زبان بومی هر کشور نیز انجام شد (چینی، آلمانی، ژاپنی، کره‌ای، فرانسوی، روسی، ایتالیایی، پرتغالی، اسپانیایی، هلندی، سوئدی، نروژی، دانمارکی، ترکی، ویتنامی، تایلندی). جایی که رقم کل منتشر نشده، صراحتاً «شکاف داده» درج شده است.</p>
<div class="warn"><b>تعارض‌های آماری مهم:</b> در آمریکا، «نسبت تأمین» مبنای حسابداری (۵۸٫۶٪ در ۲۰۲۵) با مبنای ارزش‌گذاری بیمه‌ای (۷۲٪ در ۲۰۲۴) متفاوت است؛ هر دو گزارش شده‌اند. در آرژانتین، برخی ارقام نقدینگی از گزارش‌های مطبوعاتی‌اند و با قید «گزارش مطبوعاتی» آمده‌اند.</div>
<h3>محدودهٔ مفهومی</h3>
<p>«صندوق بازنشستگی نظامی» در این کتاب به معنای عامِ «نظام مزایای بازنشستگی پرسنل نظامی» است، زیرا در بسیاری از کشورها (فرانسه، روسیه، هند، برزیل) صندوق سرمایه‌گذاری‌شدهٔ جدا وجود ندارد و پرداخت از بودجه جاری انجام می‌شود. پوشش پزشکی/ازکارافتادگی فقط جایی آمده که جزئی از معماری بازنشستگی است (سوئیس، سنگاپور، هلند).</p>""")

    parts.append("""<h3>چرا بازنشستگی نظامی را نمی‌توان با مستمری عمومی یکی دانست؟</h3>
<p>تفاوت نظام نظامی با مستمری عمومیِ غیرنظامی در چهار واقعیت ساختاری خلاصه می‌شود و هر چهار واقعیت، قیمت تعهد را بالا می‌برد. <b>نخست، هرم رتبه‌ای و خروج زودهنگام:</b> سازمان نظامی هرمی است؛ به ازای هر ژنرال، صدها افسر و هزاران درجه‌دار و سرباز وجود دارد و بیشتر افراد، پیش از رسیدن به رتبه‌های ارشد، از سازمان خارج می‌شوند. میانگین سن انتقال به بی‌هویت در برزیل ۴۸٫۹ سال و میانگین سن بازنشستگی افسران اسرائیلی حدود ۴۵ سال است؛ یعنی دورهٔ پرداخت مستمری می‌تواند ۳۰ تا ۴۰ سال باشد، در حالی که در نظام عمومی پرداخت از حدود ۶۵سالگی آغاز می‌شود. هر سال پرداختِ اضافه در جوانی، از نظر ارزش فعلی، بسیار گران‌تر از همان سال در پیری است.</p>
<p><b>دوم، جبران معوق و «پرتگاه» ۲۰ساله:</b> بخش بزرگی از جبران خدمت نظامی به شکل وعدهٔ بازنشستگی پرداخت می‌شود، نه حقوق جاری. در بسیاری از کشورها استحقاق، ناگهانی و در نقطهٔ ۲۰ سال پدید می‌آید: پیش از آن تقریباً هیچ، پس از آن مستمری فوری کامل. این پرتگاه دو انگیزهٔ متضاد می‌سازد ــ ماندن پرهزینه تا آستانهٔ ۲۰ سال، و خروج فوری پس از آن ــ و علت پیدایش طراحی‌های نرم‌کننده در آمریکاست (BRS با حساب انفرادی از سال اول) و در سنگاپور (تعلق تدریجی SAVER). <b>سوم، حقوق نهایی و انگیزهٔ جهش پایانی:</b> وقتی مبنا «آخرین حقوق» است، یک ترفیع یا پست پایانی، مستمری مادام‌العمر را بالا می‌برد؛ به همین دلیل بریتانیا به میانگین طول خدمت (CARE)، کانادا به «بهترین پنج سال» و رومانی به میانگین رو به گسترش تا ۳۰۰ ماه حرکت کرده‌اند. <b>چهارم، ریسک خدمتی و شغل دوم:</b> خطر، جابه‌جایی اجباری و فرسودگی جسمانی بخشی از جبران خدمت‌اند و پس از خروج، نیاز به پل درآمدی تا سن عمومی و پوشش ازکارافتادگی پدید می‌آید. ژاپن این پل را مشروط به اشتغال مجدد کرده، آمریکا آن را به ازکارافتادگیِ مرتبط با خدمت گره زده و سوئیس آن را در بیمهٔ درمان‌محور نظامی قرار داده است.</p>
<table><tr><th>عامل ساختاری</th><th>اثر اکچوئری</th><th>پاسخ طراحی رایج در ۴۰ کشور</th></tr>
<tr><td>خروج میانگین در ۴۵ تا ۵۰سالگی</td><td>طول دورهٔ پرداخت ۳۰ تا ۴۰ سال؛ ارزش فعلی بالا</td><td>افزایش سن/سابقهٔ رتبی (ژاپن، ویتنام، بلژیک)؛ پل مشروط به اشتغال (ژاپن)</td></tr>
<tr><td>پرتگاه استحقاق در ۲۰ سال</td><td>ازدحام خروج بلافاصله پس از آستانه؛ ماندگاری پرهزینه پیش از آن</td><td>تعلق تدریجی و حساب انفرادی از سال اول (آمریکا BRS، سنگاپور SAVER، هلند SPR)</td></tr>
<tr><td>مبنای آخرین حقوق</td><td>جهش پایانی و بی‌عدالتی میان هم‌رده‌ها</td><td>میانگین طول خدمت (بریتانیا CARE، کانادا best-5، رومانی تا ۳۰۰ ماه)</td></tr>
<tr><td>ازکارافتادگی و خطر خدمت</td><td>هزینهٔ غیرقابل پیش‌بینیِ موج‌های عملیاتی</td><td>لایهٔ جدا و قاعده‌مند (آمریکا VA، بریتانیا AFCS، سوئیس بیمهٔ نظامی)</td></tr></table>
<div class="note"><b>نتیجهٔ روش‌شناختی:</b> در این کتاب هیچ کشوری فقط با «نرخ انباشت» سنجیده نمی‌شود؛ سن خروج، شکل پرتگاه استحقاق، مبنای حقوق و سازوکار پل تا سن عمومی، به همان اندازهٔ فرمول، سخاوت واقعی را تعیین می‌کنند. به همین دلیل هر فصل کشوری، علاوه بر فرمول، بخش جداگانه‌ای برای «مسیر خدمت و خروج» دارد.</div>""")

    # Ch2 ranking
    gdp_items=[(c['fa'], float(c['gdp'].replace(',',''))) for c in C[:15]]
    rows=''.join(f"<tr><td>{fa_num(c['rank'])}</td><td><b>{e(c['fa'])}</b> <span class='small'>({e(c['en'])})</span></td><td>{gdp_fa(c['gdp'])}</td><td>{e(c['inst'][:70])}…</td></tr>" for c in C)
    parts.append(f"""<div class="pagebreak"></div><h2>فصل ۲ ـ رتبه‌بندی ۴۰ اقتصاد برتر و جایگاه بازنشستگی نظامی</h2>
<p>چارچوب انتخاب کشورها، رتبه‌بندی GDP نامی ۲۰۲۶ صندوق بین‌المللی پول است. مجموع GDP جهان در این برآورد بیش از ۱۲۸ تریلیون دلار است. ایران در این رتبه‌بندی در جایگاه ۵۲ با GDP حدود ۳۱۲ میلیارد دلار قرار گرفته و خارج از دامنهٔ ۴۰ کشور است؛ با این حال فصل ۹، درس‌های سیاستی کتاب را برای سیاست‌گذار ایرانی صورت‌بندی می‌کند.</p>
<figure>{hbar_chart('پانزده اقتصاد نخست جهان ـ GDP نامی ۲۰۲۶ (میلیارد دلار)', gdp_items, unit='', color='#14507a')}<figcaption>شکل ۳ ـ تمرکز اقتصادی در صدر جدول؛ با این حال «هزینه مستمری نظامی» لزوماً با GDP متناسب نیست (برای نمونه برزیل و هند).</figcaption></figure>
<table><tr><th>رتبه</th><th>کشور</th><th>GDP نامی ۲۰۲۶ (میلیارد دلار)</th><th>نهاد اصلی بازنشستگی نظامی</th></tr>{rows}</table>
<p class="small">منبع رتبه‌ها: IMF WEO اکتبر ۲۰۲۶ از طریق CEOWORLD و Visual Capitalist (جزئیات در پیوست منابع). ارقام GDP برای چارچوب‌بندی‌اند، نه مبنای محاسبهٔ نسبت‌های پوشش هر کشور.</p>""")

    parts.append("""<h3>خوانش عمیق‌تر جدول: GDP چارچوب انتخاب است، نه معیار سخاوت</h3>
<p>سهم پنج اقتصاد نخست از تولید جهان در ۲۰۲۶ حدود ۵۳٪ است (آمریکا حدود ۲۵٫۵٪، چین ۱۶٫۸٪، آلمان ۴٫۳٪، ژاپن ۳٫۴٪ و بریتانیا ۳٫۳٪ از مجموع بیش از ۱۲۸ تریلیون دلاری). این تمرکز، دلیل انتخاب روش‌شناختی کتاب است ــ یعنی پوشش نظام‌هایی که بخش عمدهٔ بازار کار نظامی جهان را در بر می‌گیرند ــ اما نباید با «توان پرداخت مستمری» یکی گرفته شود. بار واقعی مستمری نظامی به چهار عامل بستگی دارد که هیچ‌کدام از GDP خوانده نمی‌شوند: اندازهٔ جمعیت نظامیِ مشمول، سن متوسط خروج، سخاوت فرمول و شاخص‌سازی، و وجود یا نبود پیش‌تأمین.</p>
<table><tr><th>کشور</th><th>رتبهٔ GDP</th><th>نشانهٔ بار واقعی مستمری نظامی</th></tr>
<tr><td>آمریکا</td><td>۱</td><td>دارایی ۱٫۷۹ تریلیون دلاری صندوق، اما پرداخت خزانهٔ ۱۹۰ میلیارد دلاری در ۲۰۲۶</td></tr>
<tr><td>هند</td><td>۶</td><td>مستمری دفاعی ۲۱٫۸٪ بودجهٔ وزارت دفاع؛ بیش از ۳٫۴ میلیون مستمری‌بگیر</td></tr>
<tr><td>برزیل</td><td>۱۰</td><td>کسری ۵۳ میلیارد رئالی؛ مشارکت فقط ۱۵٫۵٪ مخارج را پوشش می‌دهد</td></tr>
<tr><td>فیلیپین</td><td>۳۷</td><td>پیش‌بینی ۱٫۵ تریلیون پزو در ۲۰۴۰؛ تقریباً سه برابر بودجهٔ نوسازی دفاع</td></tr>
<tr><td>کرهٔ جنوبی</td><td>۱۲</td><td>یارانهٔ دولت در افق ۲۰۶۵ فقط ۰٫۱۵٪ GDP پیش‌بینی شده است</td></tr></table>
<p>مقایسهٔ فیلیپین (رتبهٔ ۳۷) با کرهٔ جنوبی (رتبهٔ ۱۲) درس جدول است: فیلیپین با اقتصاد کوچک‌تر، بار نسبی بسیار سنگین‌تری دارد، چون خروج اجباری در ۵۷سالگی/۳۰سال خدمت، مبنای «درجهٔ بعدی» و شاخص‌سازی خودکار با هم جمع شده‌اند؛ کره با شرط سخت ۱۹٫۵ سال و نرخ انباشت ۱٫۹٪ بر میانگین کل دوره، بار بلندمدت را مهار کرده است. از این پس در هر فصل کشوری، سهم کشور از GDP جهان در جدول مشخصات آمده تا خواننده هر دو مقیاس ــ اندازهٔ اقتصاد و سخاوت نظام ــ را هم‌زمان ببیند.</p>""")

    # Ch3 taxonomy
    parts.append(f"""<div class="pagebreak"></div><h2>فصل ۳ ـ گونه‌شناسی نظام‌ها: درختوارهٔ مدل‌ها</h2>
<p>چهار خانوادهٔ اصلی در ۴۰ کشور دیده می‌شود. تفاوت اصلی آن‌ها در <b>مبنای تعهد</b> (حقوق نهایی، میانگین طول خدمت، یا انباشت فردی) و <b>مبنای تأمین مالی</b> (بودجه جاری، صندوق ذخیره جزئی، یا حساب انفرادی واقعی) است.</p>
<figure>{tree_svg()}</figure>
<table><tr><th>خانواده</th><th>منطق مالی</th><th>نمونه‌های شاخص</th><th>ریسک غالب</th></tr>
<tr><td>DB بودجه‌ای</td><td>هر نسل فعال، مستمری نسل پیشین را از مالیات جاری می‌پردازد</td><td>فرانسه، روسیه، لهستان، برزیل، هند، اسرائیل</td><td>سالمندی، رشد کسری، پنهان‌ماندن بدهی تعهدی</td></tr>
<tr><td>DB + ذخیره/صندوق</td><td>پیش‌تأمین جزئی دارایی می‌سازد و شوک نسلی را پخش می‌کند</td><td>آمریکا، کانادا، آلمان، تایوان، آفریقای جنوبی</td><td>ریسک بازار، خطای مفروضات بیمه‌ای</td></tr>
<tr><td>هیبرید/گذار</td><td>ترکیب تعهدی برای گروه‌های قدیمی و انباشت برای جدیدها</td><td>بریتانیا، ایتالیا، استرالیا، هلند، اسپانیا، اتریش</td><td>پیچیدگی نسلی و عدالت انتقالی</td></tr>
<tr><td>حساب انفرادی DC</td><td>مزیت = مشارکت + بازده؛ ریسک با فرد است</td><td>سنگاپور، OYAK ترکیه، LTAT مالزی، سوئد (بخش ۱)</td><td>کفایت مزیت، نوسان بازار، بی‌سوادی مالی</td></tr></table>
<div class="note"><b>نکتهٔ تطبیقی:</b> حتی در نظام‌های DC، دولت معمولاً «کارفرما» می‌ماند و نرخ مشارکت او (مثلاً ۱۶٫۴٪ در استرالیا، یا مشارکت کامل CPF در سنگاپور) مهم‌ترین اهرم کفایت مزیت است.</div>""")

    parts.append("""<h3>عمق بیشتر گونه‌شناسی: هر خانواده چه زمانی موفق و چه زمانی خطرناک است؟</h3>
<p><b>مزیت‌معین بودجه‌ای (PAYG)</b> ساده‌ترین و قدیمی‌ترین مدل است: دولتِ کارفرما امروز، مستمری امروز را از مالیات امروز می‌پردازد. مزیت آن، انعطاف بودجه‌ای و سادگی اداری است؛ خطرش، نامرئی ماندن بدهی است. فرانسه این بدهی را با نرخ کارفرمای نمایشی ۱۲۶٫۰۷٪ آشکار می‌کند، اما دارایی برای نسل آینده نمی‌سازد. برزیل و فیلیپین نشان می‌دهند وقتی PAYG با خروج زودهنگام، مبنای سخاوتمندانه و شاخص‌سازی خودکار ترکیب شود، کسری سالانه ساختاری می‌شود. شرط موفقیت این خانواده فقط دو چیز است: سن خروجِ نزدیک به سن عمومی و مبنای میانگین‌گیری‌شده.</p>
<p><b>مزیت‌معینِ صندوق‌دار</b> بخشی از تعهد را امروز پیش‌تأمین می‌کند تا شوک نسلی پخش شود. آمریکا، کانادا و آفریقای جنوبی نمونه‌های بالغ آن‌اند؛ آلمان با صندوق ذخیرهٔ در حال انباشت (۲۱٫۳ میلیارد یورو در سپتامبر ۲۰۲۶) در مسیر ساختن آن است. مزیت آن، شفافیت ارزش‌گذاری و امکان سنجش کسری است؛ خطرش، اعتماد بیش از حد به مفروضات: اختلاف دو «نسبت تأمین» در آمریکا (۵۸٫۶٪ حسابداری و ۷۲٪ بیمه‌ای) دقیقاً از همین‌جا می‌آید. <b>مدل‌های گذار</b> ــ بریتانیا، ایتالیا، استرالیا، هلند، اسپانیا، اتریش و رومانی ــ حقوق نسل قدیم را حفظ و نسل جدید را به قواعد تازه منتقل می‌کنند. موفقیت آن‌ها به طراحی گذار بستگی دارد، نه به فرمول نهایی. <b>حساب‌های انفرادی</b> ــ سنگاپور، OYAK، LTAT و بخش جدید سوئد ــ شفاف‌ترین مالکیت فردی را می‌دهند، اما کفایت آن‌ها فقط به نرخ مشارکت کارفرما و بازده واقعی بستگی دارد و ریسک طول عمر با فرد می‌ماند.</p>
<table><tr><th>سازوکار گذار</th><th>منطق</th><th>نمونه</th><th>هزینهٔ گذار</th></tr>
<tr><td>حفظ حقوق مکتسبه (Grandfathering)</td><td>نسل قدیم با قواعد قبلی می‌ماند؛ نسل جدید با قواعد تازه وارد می‌شود</td><td>اسپانیا (پیش از ۲۰۱۱ در برابر پس از آن)؛ آمریکا (BRS برای واردشده‌های ۲۰۱۸ به بعد)</td><td>دهه‌ها پرداخت هم‌زمان دو نسل</td></tr>
<tr><td>محاسبهٔ متناسب (Pro-rata)</td><td>هر بخش خدمت با قواعد دورهٔ خودش ارزش‌گذاری می‌شود</td><td>ایتالیا (انعکاسی پیش از ۱۹۹۶ + مشارکتی پس از آن)؛ بلژیک (تانتی‌یِیم ۱/۵۰ تا ۲۰۲۶، ۱/۶۰ پس از آن)</td><td>پیچیدگی محاسباتی و مناقشهٔ مرزی</td></tr>
<tr><td>تبدیل سرمایه (Conversion)</td><td>تعهد DB به سرمایهٔ یکجا یا حساب فردی تبدیل می‌شود</td><td>استرالیا (MSBS)؛ هلند (invaren در ۲۰۲۷)؛ ایتالیا (ضریب‌افزایندهٔ +۵ سال)</td><td>نیاز به نرخ تبدیل منصفانه و جبران شاخص‌نشده</td></tr>
<tr><td>ذخیرهٔ همبستگی</td><td>بخشی از دارایی برای پوشش نوسان و جبران گذار کنار گذاشته می‌شود</td><td>هلند SPR (ذخیرهٔ همبستگی ۴٫۵٪ در سناریوی ۱۱۰٪)</td><td>کاهش سهم مستقیم حساب‌های فردی</td></tr></table>
<div class="note"><b>قاعدهٔ خوانش فصل‌های کشوری:</b> وقتی در فصل کشوری «گذار» می‌بینید، نخست بپرسید حقوق مکتسبه چگونه حفظ شده، دوم نرخ تبدیل یا ضریب جبران چیست، سوم هزینهٔ گذار را چه نسلی و در چه سال‌هایی می‌پردازد. پاسخ این سه پرسش، پایداری سیاسی اصلاح را تعیین می‌کند؛ خود فرمول فقط نیمهٔ داستان است.</div>""")

    # Ch4 formulas
    parts.append("""<div class="pagebreak"></div><h2>فصل ۴ ـ مفاهیم و فرمول‌های بیمه‌ای صندوق</h2>
<p>برای مقایسهٔ کشورها، هفت فرمول کلیدی لازم است. این فرمول‌ها در فصل‌های کشورها با اعداد بومی به کار رفته‌اند.</p>
<div class="formula"><span class="gold">فرمول ۱ ـ نسبت تأمین مالی (Funded Ratio):</span><br/>نسبت تأمین = دارایی‌های صندوق ÷ تعهدات بیمه‌ای (AAL)<br/><span class="small" style="color:#cfe3f5">آمریکا (مبنای بیمه‌ای ۲۰۲۴): ۱٬۶۰۴٫۷ ÷ ۲٬۲۳۰٫۹ = ۷۲٪ ؛ آفریقای جنوبی ۲۰۲۴: ۲٬۳۴۳٫۷۵۴ ÷ ۱٬۹۶۹٫۵۲۱ = ۱۱۹٪</span></div>
<div class="formula"><span class="gold">فرمول ۲ ـ بدهی مستهلک‌نشده (UAL):</span><br/>UAL = ارزش فعلی مزایای آتی − ارزش فعلی هزینهٔ عادی آتی − دارایی‌ها<br/><span class="small" style="color:#cfe3f5">آمریکا ۲۰۲۴: ۲٬۶۸۱٫۲ − ۴۵۰٫۳ − ۱٬۶۰۴٫۷ = ۶۲۶٫۲ میلیارد دلار</span></div>
<div class="formula"><span class="gold">فرمول ۳ ـ درصد هزینهٔ عادی (Normal Cost %):</span><br/>هزینهٔ عادی٪ = ارزش فعلی مزایای یک گروه تازه‌وارد ÷ ارزش فعلی حقوق پایهٔ همان گروه<br/><span class="small" style="color:#cfe3f5">آمریکا ۲۰۲۶ تمام‌وقت: مجموع ۵۷٫۸٪ (وزارت دفاع ۲۴٫۳٪ + خزانه ۳۳٫۵٪)</span></div>
<div class="formula"><span class="gold">فرمول ۴ ـ نرخ جایگزینی (Replacement Rate):</span><br/>نرخ جایگزینی = مستمری سالانهٔ اول ÷ آخرین حقوق/میانگین مبنا<br/><span class="small" style="color:#cfe3f5">مثال روسیه: ۵۰٪ + ۳٪×(سابقه−۲۰) سپس × ضریب کاهنده؛ مثال فرانسه: نرخ‌های نمایشی کارفرما این نسبت را پنهان می‌کنند.</span></div>
<div class="formula"><span class="gold">فرمول ۵ ـ نسبت وابستگی (Dependency Ratio):</span><br/>نسبت وابستگی = تعداد مستمری‌بگیران ÷ تعداد بیمه‌پردازان فعال<br/><span class="small" style="color:#cfe3f5">فرانسه (کل CAS): حدود ۰٫۹ بیمه‌پرداز به ازای هر بازنشسته ⇒ نسبت وابستگی ≈ ۱٫۱۱</span></div>
<div class="formula"><span class="gold">فرمول ۶ ـ تعادل جریان نقدی PAYG:</span><br/>شکاف سالانه = مزایای پرداختی − (مشارکت عضو + مشارکت کارفرما + بازده سرمایه‌گذاری)<br/><span class="small" style="color:#cfe3f5">برزیل ۲۰۲۵: ۶۲٫۶ − ۹٫۶ = ۵۳ میلیارد رئال کسری (دولت پوشش می‌دهد)</span></div>
<div class="formula"><span class="gold">فرمول ۷ ـ ارزش فعلی تعهد (نمونهٔ گسسته):</span><br/>PV = Σ<sub>t=1..T</sub> B<sub>t</sub> × <sub>t</sub>p<sub>x</sub> ÷ (1+r)<sup>t</sup><br/><span class="small" style="color:#cfe3f5">B مزیت سالانه، <sub>t</sub>p<sub>x</sub> احتمال بقا تا سال t، r نرخ تنزیل. تفاوت مفروضات r و رشد حقوق، منشأ اصلی اختلاف برآوردهای کسری است (تایوان و آمریکا).</span></div>
<h3>شاخص‌سازی (Indexation) به‌عنوان سیاست مستقل</h3>
<p>کشورها در شاخص‌سازی چهار الگو دارند: (۱) هم‌پایه‌سازی با حقوق فعالان (برزیلِ تاریخی، مکزیک، ایرلند، فیلیپین)؛ (۲) تورم/CPI (آمریکا COLA، بریتانیا، ژاپن)؛ (۳) گزینشی و بودجه‌ای (روسیه با ضریب کاهنده، ایتالیا با سقف، فرانسه با پیشنهادهای مکرر کم‌شاخص‌سازی)؛ (۴) مشروط به توان صندوق (هلند/ABP، استرالیا). شاخص‌سازی قوی بدون پیش‌تأمین، کسری را به نسل‌های آینده منتقل می‌کند.</p>""")

    parts.append("""<h3>سه مثال عددی کامل: جهش حقوق نهایی، میانگین‌گیری، و انباشت مشارکت‌معین</h3>
<p>فرمول‌های فصل ۴ در خلأ خوانده می‌شوند؛ سه مثال زیر نشان می‌دهند چرا «مبنای حقوق» و «بازده انباشت» به همان اندازهٔ نرخ انباشت مهم‌اند.</p>
<h4>مثال الف ـ جهش حقوق پایانی در برابر میانگین طول خدمت</h4>
<p>نظامی‌ای را در نظر بگیرید که ۱۹ سال با حقوق سالانهٔ ۸۰ واحد خدمت کرده و در سال بیستم با ترفیع، حقوقش به ۱۲۰ واحد رسیده است. با نرخ انباشت فرضی ۲٪ سالانه: در مبنای «آخرین حقوق»، مستمری = ۱۲۰ × ۲٪ × ۲۰ = ۴۸ واحد. در مبنای «میانگین طول خدمت»، مبنا = (۱۹×۸۰ + ۱۲۰) ÷ ۲۰ = ۸۲ واحد و مستمری = ۸۲ × ۲٪ × ۲۰ = ۳۲٫۸ واحد. تفاوت: ۴۶٪ بیشتر فقط به دلیل یک سال پایانی. همین اختلاف، انگیزهٔ ترفیع صوری پایانی را می‌سازد و دلیل مهاجرت بریتانیا به CARE، کانادا به «بهترین پنج سال» و رومانی به میانگین ۳۰۰ماهه است.</p>
<h4>مثال ب ـ انباشت مرکب در حساب انفرادی (DC)</h4>
<p>حقوق ثابت سالانه ۱۰۰ واحد و مشارکت مجموع (عضو + کارفرما) ۲۰ واحد در سال، به مدت ۲۵ سال: مجموع مشارکت اسمی = ۵۰۰ واحد. با بازده حقیقی سالانهٔ ۳٪، ارزش آتی = ۲۰ × [(۱٫۰۳ به توان ۲۵ منهای ۱) ÷ ۰٫۰۳] = حدود ۷۲۹ واحد؛ یعنی بازده مرکب ۲۲۹ واحد (۳۱٪ موجودی نهایی) می‌سازد. با بازده ۵٪، ارزش آتی حدود ۹۵۵ واحد می‌شود و سهم بازده به ۴۸٪ می‌رسد. درس مثال: در نظام DC، دو واحد درصد اختلاف بازده حقیقی طی ۲۵ سال، موجودی نهایی را حدود ۳۱٪ جابه‌جا می‌کند؛ به همین دلیل سنگاپور نرخ مشارکت کارفرما را بالا برد و سوئد نرخ‌های پلکانی بالایی برای درآمدهای بالاتر گذاشت.</p>
<h4>مثال ج ـ حساسیت ارزش فعلی به نرخ تنزیل و طول عمر</h4>
<table><tr><th>مفروضه</th><th>ارزش فعلی ۴۰ واحد در سال به مدت ۲۵ سال</th><th>پیام</th></tr>
<tr><td>نرخ تنزیل ۲٪</td><td>حدود ۷۸۱ واحد</td><td>تعهد سنگین‌تر دیده می‌شود</td></tr>
<tr><td>نرخ تنزیل ۴٪</td><td>حدود ۶۲۵ واحد</td><td>مبنای میانهٔ ارزش‌گذاری‌های کتاب</td></tr>
<tr><td>نرخ تنزیل ۶٪</td><td>حدود ۵۱۱ واحد</td><td>تعهد ۳۵٪ کمتر از سناریوی ۲٪</td></tr>
<tr><td>طول عمر ۲۷ سال با تنزیل ۴٪</td><td>حدود ۶۵۳ واحد</td><td>دو سال عمر بیشتر، تعهد را نزدیک ۴٫۵٪ بالا می‌برد</td></tr></table>
<p>نتایج جدول (بدون میرایی/بقا، صرفاً برای نشان دادن اهرم مفروضات) توضیح می‌دهد چرا دو گزارش رسمی آمریکا برای یک صندوق واحد، دو نسبت تأمین متفاوت می‌دهند و چرا ارزش‌گذاری مستقل با مفروضات منتشرشده ــ درس کانادا و آمریکا ــ پیش‌شرط هر مقایسهٔ منصفانه است. شاخص‌سازی نیز همین نقش را دارد: مستمریِ هم‌پایه با حقوق فعالان عملاً با نرخ تنزیل حقیقیِ پایین‌تر ارزش‌گذاری می‌شود و تعهد را بزرگ می‌کند؛ برای همین در فصل‌های کشوری، شاخص‌سازی همیشه جدا از فرمول اصلی گزارش شده است.</p>""")

    # Ch5 flowchart/governance
    parts.append(f"""<div class="pagebreak"></div><h2>فصل ۵ ـ فلوچارت چرخهٔ عمر صندوق و حکمرانی</h2>
<figure>{flow_svg()}</figure>
<h3>تصمیم‌های کلیدی در هر گام و نمونه‌های تطبیقی</h3>
<table><tr><th>گام</th><th>تصمیم طراحی</th><th>نمونه‌ها</th></tr>
<tr><td>ثبت‌نام</td><td>عضویت اجباری/ارادی و تعلق تدریجی (vesting)</td><td>سنگاپور (تعلق ۱۱ سال برای گروه B)؛ OYAK (استرداد مشروط پس از ۳/۱۰ سال)</td></tr>
<tr><td>وصول</td><td>نرخ عضو، نرخ کارفرما، یارانه دولت</td><td>فرانسه ۱۲۶٫۰۷٪ نمایشی؛ عربستان ۹٪+۱۳٪؛ مالزی ۱۰٪+۱۵٪؛ آمریکا سهم عضو صفر در DB اصلی</td></tr>
<tr><td>انباشت/تعهد</td><td>ریسک بازار با کیست؟</td><td>آمریکا/کانادا/آلمان ذخیره؛ برزیل/هند بدون ذخیره؛ سنگاپور حساب فردی</td></tr>
<tr><td>احراز</td><td>سن/سابقه/سلامت و مسیرهای خاص</td><td>بلژیک حذف سن ۵۶؛ نروژ/دانمارک حذف ترک اجباری؛ ژاپن مزایای جوانان تا ۶۵</td></tr>
<tr><td>پرداخت</td><td>مستمری، یکجا، یا ترکیب و تبدیل</td><td>تایلند تبدیل ۵۰٪×۲۳۰؛ ایتالیا تبدیل انباشته؛ آمریکا lump sum در BRS</td></tr>
<tr><td>بازبینی</td><td>ارزش‌گذاری دوره‌ای و اصلاح خودکار</td><td>آمریکا سالانه؛ کانادا سه‌ساله؛ آفریقای جنوبی سه‌ساله؛ تایوان قاعده افزایش نرخ در صورت شکاف ۱٫۵ برابری</td></tr></table>
<div class="note"><b>حکمرانی خوب</b> در نمونه‌های موفق (آمریکا، کانادا، آفریقای جنوبی) سه مشخصه دارد: ارزش‌گذاری مستقل و منظم، تفکیک «مبنای حسابداری» از «مبنای بیمه‌ای»، و قاعدهٔ از پیش اعلام‌شده برای اصلاح نرخ‌ها. در نمونه‌های پرریسک (برزیل، فیلیپین، هند) پرداخت جاری بدون قاعدهٔ اصلاح، کسری را ساختاری می‌کند.</div>""")

    parts.append("""<h3>حکمرانی در عمل: چه کسی، چه چیزی را تصمیم می‌گیرد و چه کسی پاسخ‌گو است؟</h3>
<p>فلوچارت فصل ۵ مسیر عمر صندوق را نشان می‌دهد؛ این بخش بازیگران هر گام و نمونه‌های تطبیقی قدرت و پاسخ‌گویی را کامل می‌کند. در نظام‌های بالغ، سه نقش از هم جدا می‌شود: <b>قانون‌گذار</b> که فرمول، سن و سابقه را تعیین می‌کند؛ <b>هیئت امنا/مدیر صندوق</b> که مشارکت و سرمایه‌گذاری را اداره می‌کند؛ و <b>اکچوئر مستقل</b> که تعهد و کسری را اندازه می‌گیرد. هرجا این سه نقش در یک نهاد جمع شود ــ مثلاً وزارتخانه هم قانون‌گذار باشد، هم پرداخت‌کننده و هم ناظر ــ کسری دیرتر دیده می‌شود. آمریکا این تفکیک را با «هیئت بیمه‌گران وزارت دفاع» و ارزش‌گذاری سالانهٔ منتشرشده اجرا می‌کند؛ کانادا با گزارش OSFI؛ آفریقای جنوبی با ارزش‌گذاری قانونی سه‌ساله و هیئت ۱۶نفرهٔ امنا که نمایندهٔ نیروهای دفاعی (SANDF) نیز دارد.</p>
<table><tr><th>تصمیم حکمرانی</th><th>نمونهٔ قاعده‌مند</th><th>نمونهٔ هشدار</th></tr>
<tr><td>مفروضات ارزش‌گذاری</td><td>آمریکا: تورم ۲٫۵٪، رشد حقوق ۲٫۷۵٪، تنزیل ۴٪ منتشر می‌شود؛ کانادا: ارزش‌گذاری ۲۰۲۲ با مازاد ۱۱۱٫۱٪</td><td>روسیه: ضریب کاهنده در قوانین بودجه‌ای جابه‌جا می‌شود و تعهد قانونی پنهان می‌ماند</td></tr>
<tr><td>سیاست سرمایه‌گذاری</td><td>آلمان: مدیریت بانک مرکزی با سقف ۳۰٪ سهام؛ کانادا و آفریقای جنوبی: مدیران حرفه‌ای (PSP/PIC)</td><td>آرژانتین: فروش اوراق و افت نقدینگی مؤسسه در اقتصاد تورمی</td></tr>
<tr><td>کیفیت دادهٔ اعضا</td><td>هند: سامانهٔ SPARSH برای یکپارچه‌سازی پرداخت میلیون‌ها مستمری‌بگیر</td><td>بریتانیا: ۱۷٬۰۱۸ مستمری معوق مطالبه‌نشده؛ هزینهٔ بی‌توجهی به ردیابی عضو</td></tr>
<tr><td>قاعدهٔ اصلاح خودکار</td><td>تایوان: افزایش دست‌کم ۱٪ مشارکت اگر نرخ بهینه ۱٫۵ برابر جاری شود؛ هلند: آستانه‌های ۱۰۱٫۵٪/۱۱۰٪ پوشش</td><td>فیلیپین: شاخص‌سازی خودکار بدون مشارکت؛ پیش‌بینی ۱٫۵ تریلیون پزو در ۲۰۴۰</td></tr></table>
<p><b>مدیریت دارایی-بدهی (ALM)</b> حلقهٔ گمشدهٔ بسیاری از صندوق‌های ذخیره‌دار است: دارایی باید از نظر سررسید و شاخص‌سازی با تعهد جور باشد. آمریکا این جورسازی را با اوراق ضدتورمی خزانه (TIPS) انجام می‌دهد و بازده محافظه‌کارانه می‌پذیرد؛ کانادا و آفریقای جنوبی ریسک بازار بیشتری می‌پذیرند اما ارزش‌گذاری دوره‌ای دارند. درس مشترک: هیچ سیاستی بدون ارزش‌گذاری مستقل منتشرشده دفاع‌پذیر نیست، و هیچ ارزش‌گذاری‌ای بدون ثبت کامل اعضا (فعال، معوق، بازنشسته، بازمانده) معتبر نیست.</p>""")

    # Ch6 comparative financials
    repl_sorted=sorted(C, key=lambda c:-c['repl25'])
    chart_items=[(c['fa'], float(c['repl25'])) for c in repl_sorted]
    # replacement table in rank order
    trows=''.join(f"<tr><td>{fa_num(c['rank'])}</td><td>{e(c['fa'])}</td><td>{c['repl25']:g}٪</td><td>{e(c['typ'][:64])}…</td></tr>" for c in C)
    parts.append(f"""<div class="pagebreak"></div><h2>فصل ۶ ـ مقایسهٔ مالی و جداول تطبیقی</h2>
<figure>{hbar_chart('نرخ جایگزینی تقریبی در ۲۵ سال خدمت (٪) ــ همهٔ کشورها، نزولی', chart_items, unit='٪', color='#14507a')}<figcaption>شکل ۴ ـ برای نظام‌های DB عدد از فرمول همان کشور در ۲۵ سال به دست آمده است؛ برای DC/هیبرید «معادل تقریبی» است (با علامت مشخص در جدول). بنگلادش به دلیل نرخ ۹۰٪ در ۲۵ سال در صدر قرار می‌گیرد، هرچند مبنای آن «آخرین حقوق پایه» و پس از تبدیل ۵۰٪ پرداخت ماهانه نصف می‌شود.</figcaption></figure>
<figure>{line_chart()}<figcaption>شکل ۵ ـ بهبود نسبت تأمین آمریکا عمدتاً از بازده سرمایه‌گذاری و پرداخت‌های استهلاک خزانه ناشی شده است.</figcaption></figure>
<h3>جدول تطبیقی نرخ جایگزینی و گونهٔ نظام</h3>
<table><tr><th>رتبه</th><th>کشور</th><th>نرخ ۲۵ سال (٪)</th><th>گونهٔ نظام</th></tr>{trows}</table>
<h3>خوانش مالی چهار خوشه</h3>
<ul>
<li><b>خوِشهٔ فشار بودجه‌ای:</b> برزیل (کسری ۵۳ میلیارد رئال)، هند (مستمری ۲۲٪ بودجه دفاع)، فیلیپین (پیش‌بینی ۱٫۵ تریلیون پزو تا ۲۰۴۰)، فرانسه (کسری CAS). مشخصه: خروج زودهنگام + تمامیت/هم‌پایه‌سازی + نبود پیش‌تأمین.</li>
<li><b>خوشهٔ صندوق‌دار:</b> آمریکا (دارایی ۱٫۷۹ تریلیون دلار)، کانادا (۵۷٫۳ میلیارد دلار CFPP)، آفریقای جنوبی (۲٫۶۹ تریلیون رند)، آلمان (صندوق ذخیره در حال انباشت). مشخصه: ارزش‌گذاری منظم و پرداخت کسریِ قاعده‌مند.</li>
<li><b>خوشهٔ گذار نسلی:</b> هلند (گذار ۲۰۲۷)، ایتالیا (مشارکتی کامل ۲۰۳۲)، استرالیا (بسته‌شدن DBها)، بلژیک (حذف سن ترجیحی). مشخصه: جبران گذار و ذخیرهٔ همبستگی.</li>
<li><b>خوشهٔ حساب فردی:</b> سنگاپور، OYAK، LTAT، سوئد بخش ۱. مشخصه: شفافیت حساب، انتقال ریسک به فرد، نیاز به کفایت مشارکت کارفرما.</li></ul>""")

    _q1,_med,_q3=statistics.quantiles([float(c['repl25']) for c in C],n=4)
    parts.append("""<h3>خوانش توزیع نرخ‌های جایگزینی: میانه، دو قطبی و استثناها</h3>
<p>توزیع نرخ جایگزینی ۲۵ساله در ۴۰ کشور، میانه‌ای __MED__٪ دارد؛ یک‌چهارم پایینی __Q1__٪ یا کمتر و یک‌چهارم بالایی __Q3__٪ یا بیشتر دارند. اما میانگین این توزیع، داستان را کامل نمی‌کند، چون دو قلهٔ متفاوت دیده می‌شود: قلهٔ نظام‌های حقوق‌نهاییِ سخاوتمند (بنگلادش ۹۰٪ پیش از تبدیل، کلمبیا ۸۵٪، امارات ۸۰٪) و قلهٔ نظام‌های میانگین‌گیری و DC (آلمان خام ۴۴٫۸٪، هلند ۴۷٪، سنگاپور ۴۰٪ معادل). کشور در قلهٔ بالا الزاماً «بهتر» نیست؛ در بیشتر موارد، قلهٔ بالا با کسری بودجه‌ای یا بدهی پنهان همراه است و قلهٔ پایین با سن خروج بالاتر یا حساب انفرادی جبران می‌شود.</p>
<table><tr><th>گروه نرخ ۲۵ساله</th><th>کشورها (نمونه)</th><th>سازوکار غالب</th><th>هشدار تفسیری</th></tr>
<tr><td>۸۵ تا ۹۰٪</td><td>بنگلادش، کلمبیا</td><td>حقوق نهایی/تمامیت یا شیب تند انباشت</td><td>بنگلادش پس از تبدیل ۵۰٪، ماهانه نصف می‌شود</td></tr>
<tr><td>۶۵ تا ۸۰٪</td><td>چین، عربستان، امارات، دانمارک، برزیل (۷۱٪ سهمیه‌ای)، لهستان/رومانی/ویتنام (۶۵٪)</td><td>شروع بالا یا انباشت ۲ تا ۳ درصدی</td><td>تفاوت مبنا (میانگین در برابر نهایی) از خود نرخ مهم‌تر است</td></tr>
<tr><td>۵۵ تا ۶۳٫۵٪</td><td>آمریکا، اسپانیا، ژاپن، سوئد، روسیه (با ضریب)، ایتالیا، بلژیک، اندونزی (از حقوق پایه)</td><td>ترکیب سن، سابقه و فرمول‌های مختلط</td><td>عدد جدول برای مسیرهای ترکیبی، «معادل» است نه فرمول مستقیم</td></tr>
<tr><td>۴۰ تا ۵۳٪</td><td>سنگاپور، آلمان، آفریقای جنوبی، هلند، کره، کانادا، هند، مالزی، تایلند، فرانسه، بریتانیا، اسرائیل، ایرلند، اتریش</td><td>میانگین‌گیری طول خدمت یا حساب انفرادی</td><td>کفایت پایین‌تر با سن خروج بالاتر و اشتغال دوم جبران می‌شود</td></tr></table>
<p>برای استفادهٔ سیاستی از این جدول، سه احتیاط لازم است. نخست، نرخ‌های DC و هیبرید (سنگاپور، سوئد، استرالیا، ترکیه، سوئیس) معادل‌سازی آموزشی‌اند و با بازده واقعی هر فرد تغییر می‌کنند. دوم، نرخ ناخالص است و کسر مالیات، سلامت و کسور پس از بازنشستگی (نمونه: آرژانتین با کسر مداوم ۱۱٪، رومانی با CASS و مالیات بر بخش مازاد) در آن نیست. سوم، سن شروع پرداخت را باید کنار نرخ دید: ۵۰٪ از حدود ۴۵سالگی (اسرائیل) با ۵۳٪ از ۶۰سالگی (بریتانیا CARE) را نمی‌توان فقط با مقایسهٔ درصدها سنجید؛ هزینهٔ مادام‌العمر به سن آغاز پرداخت بستگی دارد. فصل‌های کشوری این کتاب هر سه احتیاط را در بخش «مثال عددی» و «خوانش تطبیقی» اعمال کرده‌اند.</p>""".replace('__MED__',fnum(float(_med))).replace('__Q1__',fnum(float(_q1))).replace('__Q3__',fnum(float(_q3))))

    # Ch7 state role
    parts.append("""<div class="pagebreak"></div><h2>فصل ۷ ـ نقش دولت در صندوق‌های بازنشستگی نظامی</h2>
<p>دولت در این نظام‌ها پنج نقش هم‌زمان دارد که تفکیک آن‌ها برای فهم کسری‌ها ضروری است:</p>
<table><tr><th>نقش دولت</th><th>صورت‌بندی</th><th>نمونهٔ روشن</th></tr>
<tr><td>کارفرما</td><td>پرداخت سهم کارفرمایی؛ در DB بودجه‌ای همین نقش کل هزینه است</td><td>فرانسه ۱۲۶٫۰۷٪؛ استرالیا ۱۶٫۴٪؛ عربستان ۱۳٪</td></tr>
<tr><td>قانون‌گذار</td><td>تعیین سن، سابقه، فرمول و شاخص‌سازی</td><td>بلژیک ۲۰۲۶؛ روسیه (ضریب سالانه)؛ رومانی (تقویم میانگین‌گیری)</td></tr>
<tr><td>تضمین‌گر کسری</td><td>پوشش UAL یا کسری جریان نقدی از بودجه عمومی</td><td>آمریکا (استهلاک خزانه)؛ کره (یارانه سالانه)؛ برزیل (۸۵٪ مخارج)</td></tr>
<tr><td>سرمایه‌گذار/مدیر دارایی</td><td>مدیریت ذخایر از طریق بانک مرکزی، PSP، PIC یا مدیران حرفه‌ای</td><td>آلمان (بوندس‌بانک)؛ کانادا (PSP)؛ آفریقای جنوبی (PIC)</td></tr>
<tr><td>ناظر و حسابرس</td><td>ارزش‌گذاری بیمه‌ای، حسابرسی دیوان محاسبات، گزارش به پارلمان</td><td>آمریکا (هیئت بیمه‌گران)؛ کانادا (OSFI)؛ بریتانیا (حسابرسی ملی)</td></tr></table>
<div class="warn"><b>هشدار اداری:</b> هرجا نقش «تضمین‌گر کسری» بدون قاعدهٔ انتشار تعهد بیمه‌ای عمل کند، بدهی بازنشستگی نامرئی می‌شود. نمونهٔ متضادِ شفاف: آمریکا و کانادا که هم مبنای حسابداری و هم بیمه‌ای را منتشر می‌کنند؛ نمونهٔ هشدار: نظام‌هایی که رقم کل تعهد در منابع عمومی یافت نشد (در فصل‌های مربوط با برچسب شکاف داده آمده است).</div>
<h3>سه الگوی روابط دولت و صندوق</h3>
<ul><li><b>مدل خزانه‌ای:</b> دولت مستقیم و بدون صندوق می‌پردازد (فرانسه، هند، برزیل، روسیه).</li>
<li><b>مدل صندوقِ تحت حمایت دولت:</b> دارایی جدا هست ولی دولت کسری را تضمین می‌کند (آمریکا، کانادا، آفریقای جنوبی، تایوان).</li>
<li><b>مدل حساب‌های فردیِ تنظیم‌شده:</b> دولت قواعد و مشارکت کارفرمایی را تعیین می‌کند و پرداخت از حساب فرد است (سنگاپور، مالزی، ترکیه OYAK).</li></ul>""")

    parts.append("""<h3>از نقش دولت تا بدهی ضمنی: چرا کسری صندوق، کسری دولت است؟</h3>
<p>در نظام‌های بودجه‌ای، تعهد بازنشستگی نظامی «بدهی ضمنی دولت» است: قانونی و قطعی، اما تا امروز در ترازنامهٔ دولت دیده نمی‌شود. اندازهٔ این بدهی از حاصل‌ضرب سه عدد به دست می‌آید: تعداد مستمری‌بگیران و فعالانِ در آستانهٔ استحقاق، میانگین مزیت سالانه، و ارزش فعلی سال‌های پرداخت آینده. اسرائیل این بدهی را برای کل مستمری‌های بودجه‌ای دولت ۷۲۳ میلیارد شکل اعلام می‌کند؛ آمریکا آن را در ارزش‌گذاری بیمه‌ای (تعهد ۲٬۲۳۰٫۹ میلیارد دلار در مبنای بیمه‌ای ۲۰۲۴) منتشر می‌نماید؛ فرانسه آن را نه به‌صورت موجودی تعهد، بلکه به‌صورت نرخ هزینهٔ نمایشی سالانه (۱۲۶٫۰۷٪ برای نظامیان) نشان می‌دهد. هر سه گزارش، یک واقعیت را از سه زاویه بیان می‌کنند.</p>
<table><tr><th>روش گزارش</th><th>چه چیزی دیده می‌شود</th><th>چه چیزی پنهان می‌ماند</th><th>نمونه</th></tr>
<tr><td>موجودی تعهد بیمه‌ای</td><td>کل بدهی آینده و نسبت تأمین</td><td>حساسیت به مفروضات تنزیل</td><td>آمریکا، کانادا، آفریقای جنوبی (۱۱۹٪)</td></tr>
<tr><td>نرخ هزینهٔ نمایشی سالانه</td><td>قیمت فرصت تعهدِ انباشته‌شده در همان سال</td><td>موجودی کل بدهی و سررسید آن</td><td>فرانسه (۱۲۶٫۰۷٪)، بریتانیا (۷۳٫۶٪)</td></tr>
<tr><td>کسری جریان نقدی سالانه</td><td>فشار واقعی بر بودجهٔ امسال</td><td>نسل‌های آینده و موج‌های خروج</td><td>برزیل (۵۳ میلیارد رئال)، هند (۲۱٫۸٪ بودجهٔ دفاع)</td></tr></table>
<p>قاعدهٔ پیشنهادی کتاب برای هر دولت ــ و به‌ویژه برای طراحی اندازه‌گیری در ایران ــ گزارش هم‌زمان هر سه زاویه است: موجودی تعهد با مفروضات منتشرشده، نرخ هزینهٔ عادی سالانه، و کسری نقدی. کشوری که فقط کسری نقدی را گزارش کند، موج خروج ده سال آینده را نمی‌بیند؛ کشوری که فقط نرخ نمایشی را گزارش کند، موجودی بدهی را پنهان می‌کند؛ و کشوری که فقط موجودی را گزارش کند، بدون حساسیت‌سنجی نرخ تنزیل، رقم خود را قطعی جلوه می‌دهد.</p>""")

    # Ch8 reforms timeline
    parts.append("""<div class="pagebreak"></div><h2>فصل ۸ ـ روندهای اصلاحی ۲۰۱۸ تا ۲۰۲۶</h2>
<table><tr><th>سال</th><th>اصلاح</th><th>کشورها</th><th>منطق اصلاح</th></tr>
<tr><td>۲۰۱۸</td><td>اجرای اصلاح بزرگ نظامیان؛ BRS آمریکا برای تازه‌واردان</td><td>تایوان؛ آمریکا</td><td>نجات صندوق در آستانه ورشکستگی (تایوان)؛ کاهش هزینه عادی با DC مکمل (آمریکا)</td></tr>
<tr><td>۲۰۱۹</td><td>افزایش سابقه لازم ۳۰→۳۵ و مشارکت ۷٫۵→۱۰٫۵٪</td><td>برزیل</td><td>کاستن از کسری بدون لمس سن/تمامیت</td></tr>
<tr><td>۲۰۲۱</td><td>ادغام سازمان بازنشستگی عربستان در GOSI</td><td>عربستان</td><td>کارایی اداری بدون تغییر قانون نظامی</td></tr>
<tr><td>۲۰۲۲</td><td>راه‌اندازی Agnipath و Seva Nidhi</td><td>هند</td><td>کاهش سهم مستمری‌مدت‌دار با ذخیره یکجا</td></tr>
<tr><td>۲۰۲۳</td><td>اصلاح مبنای محاسبه (گسترش میانگین‌گیری)</td><td>رومانی</td><td>خنثی‌کردن اثر حقوق پایانی و کاهش نرخ مؤثر</td></tr>
<tr><td>۲۰۲۴</td><td>قانون جامع انتقال نظامیان؛ افزایش سن‌های رتبی</td><td>چین؛ ویتنام؛ ایرلند (۶۲)</td><td>یکپارچه‌سازی بیمه‌ای و امکان رسیدن به سقف مزیت</td></tr>
<tr><td>۲۰۲۵</td><td>لغو وظیفه ترک در ۶۰سالگی</td><td>نروژ؛ دانمارک (تصویب OK26)</td><td>حفظ نیروی متخصص به‌جای خروج اجباری</td></tr>
<tr><td>۲۰۲۶</td><td>حذف تدریجی سن ترجیحی ۵۶ و تانتی‌یِیم؛ صندوق اختصاصی ایتالیا؛ مزایای جوانان ژاپن؛ قانون مستمری بلژیک</td><td>بلژیک؛ ایتالیا؛ ژاپن</td><td>همگرایی با سن قانونی و جبران ضریب تبدیل</td></tr>
<tr><td>۲۰۲۷ (آتی)</td><td>گذار Wtp هلند؛ اجرای previdenza dedicata ایتالیا؛ قوانین PUBLICA سوئیس</td><td>هلند؛ ایتالیا؛ سوئیس</td><td>حساب‌های فردی با ذخیره همبستگی</td></tr></table>
<p>الگوی مشترک اصلاحات: <b>بستن تدریجی مزیت‌های نسل‌های قدیمی، افزایش سن/سابقه، گسترش مبنای میانگین‌گیری، و ساخت ذخیره یا حساب فردی برای تازه‌واردان</b> ــ با دوره‌های گذار طولانی برای پرهیز از نقض حقوق مکتسبه.</p>""")

    parts.append("""<h3>پنج اهرم اصلاحی: هر اصلاح، یکی از این پنج اهرم را حرکت می‌دهد</h3>
<p>خط زمانی فصل ۸ رویدادها را فهرست می‌کند؛ این بخش رویدادها را به اهرم‌های سیاستی برمی‌گرداند. تقریباً هیچ اصلاح موفقی بیش از دو اهرم را هم‌زمان حرکت نمی‌دهد، و اصلاحات شکست‌خورده معمولاً اهرم اشتباه را ــ مثلاً فقط نرخ مشارکت ــ حرکت داده‌اند.</p>
<table><tr><th>اهرم</th><th>حرکت سیاستی</th><th>نمونهٔ موفق</th><th>نمونهٔ ناکافی/پرریسک</th></tr>
<tr><td>۱. سن و سابقه</td><td>بالا بردن سن/سابقهٔ رتبی با تقویم نسلی</td><td>ژاپن (+۲ سال هر رتبه، ۲۰۲۸–۲۰۳۲)؛ بلژیک (حذف نسلی سن ۵۶ از ۲۰۲۷)؛ ویتنام (۱۴۰۳)</td><td>برزیل: افزایش سابقه بدون حداقل سن، کسری را ساختاری نگه داشت</td></tr>
<tr><td>۲. مبنای حقوق</td><td>گذار از آخرین حقوق به میانگین طول خدمت</td><td>بریتانیا CARE (۲۰۱۵)؛ رومانی (تا ۳۰۰ ماه، ۲۰۴۳)؛ هلند middelloon</td><td>چین/روسیه: مبنای حقوق جاری بدون میانگین‌گیری، جهش پایانی را حفظ می‌کند</td></tr>
<tr><td>۳. نرخ مشارکت/هزینه</td><td>افزایش سهم عضو/کارفرما یا نرخ نمایشی</td><td>تایوان (۱۲٪→۱۸٪ با تزریق دولت)؛ عربستان (۹٪+۱۳٪)</td><td>برزیل (۷٫۵٪→۱۰٫۵٪ کافی نبود)؛ فیلیپین بدون مشارکت</td></tr>
<tr><td>۴. ساختار و پیش‌تأمین</td><td>ساخت ذخیره، حساب فردی یا طرح هیبرید برای تازه‌واردان</td><td>آمریکا BRS (۲۰۱۸)؛ آلمان صندوق ذخیره؛ هلند SPR (۲۰۲۷)؛ سنگاپور SAVER</td><td>هند Agnipath: حذف مسیر مستمری، با بازطراحی ۲۰۲۶ برگشت‌پذیر شد</td></tr>
<tr><td>۵. شاخص‌سازی</td><td>پیوند قاعده‌مند به تورم/حقوق با سقف توان صندوق</td><td>هلند (مشروط به پوشش)؛ آمریکا COLA</td><td>فیلیپین/برزیل: هم‌پایه‌سازی خودکار؛ فرانسه: پیشنهاد انجماد ۲۰۲۶ و کم‌شاخص‌سازی ۲۰۲۷</td></tr></table>
<p><b>توالی درست اصلاح</b> در تجربه‌های موفق، معکوسِ وسوسهٔ سیاستمداران است: نخست اندازه‌گیری و انتشار تعهد، سپس اصلاح مبنا و سن با تقویم بلندمدت، آن‌گاه ساخت ذخیره برای نسل جدید، و در پایان قاعده‌مند کردن شاخص‌سازی. برعکس، شروع از انجماد مستمری یا افزایش نرخ مشارکت بدون اندازه‌گیری (مانند پیشنهاد انجماد فرانسه در ۲۰۲۶ که رد شد، یا اصلاح برزیل در ۲۰۱۹) کسری پنهان را به سال بعد منتقل می‌کند.</p>""")

    # Ch9 lessons for Iran
    parts.append("""<div class="pagebreak"></div><h2>فصل ۹ ـ درس‌ها و ملاحظات سیاستی (با تمرکز بر قابل انتقال به ایران)</h2>
<p>ایران در رتبه‌بندی GDP ‏۲۰۲۶ در جایگاه ۵۲ قرار دارد و در دامنهٔ ۴۰ کشور این کتاب نیست؛ اما تجربهٔ این ۴۰ کشور برای طراحی/اصلاح صندوق‌های بازنشستگی نیروهای مسلح ایران درس‌های مستقیمی دارد. این فصل «نسخهٔ تجویزی برای ایران» صادر نمی‌کند، بلکه گزینه‌های سیاستیِ مستند به تجربه‌های فوق را فهرست می‌کند.</p>
<h3>۱) معماری پیشنهادی بر اساس شواهد تطبیقی</h3>
<ul>
<li><b>تفکیک سه صندوق مفهومی:</b> (الف) مزیت پایهٔ DB بودجه‌ای برای تعهدات گذشته، (ب) صندوق ذخیرهٔ پیش‌تأمین برای تعهدات در حال انباشت با ارزش‌گذاری سالانه، (ج) حساب انفرادی مکمل (DC) برای تازه‌واردان ــ الگوی آمریکا/کانادا/هلند.</li>
<li><b>سن و سابقهٔ پلکانی:</b> به‌جای تغییر ناگهانی، تقویم بلندمدت افزایش سن رتبی (الگوی ژاپن ۲۰۲۸–۲۰۳۲، بلژیک از ۲۰۲۷، ویتنام ۲۰۲۴) با جبران نسلی شفاف.</li>
<li><b>مبنای میانگین‌گیری طول خدمت:</b> گذار از «آخرین حقوق» به میانگین چندساله/طول خدمت (بریتانیا CARE، هلند middelloon، رومانی) برای کنترل جهش‌های پایانی و عدالت بین‌نسلی.</li>
<li><b>شاخص‌سازی قاعده‌مند:</b> پیوند پیش‌اعلام‌شده به CPI/حقوق با سقف توان صندوق، به‌جای انجمادهای مقطعی یا وعده‌های نامحدود هم‌پایه‌سازی (برزیل).</li></ul>
<h3>۲) حکمرانی و شفافیت</h3>
<ul>
<li>انتشار سالانهٔ هم‌زمانِ مبنای حسابداری و بیمه‌ای (درس آمریکا) و صورت تطبیق کسری.</li>
<li>ارزش‌گذاری مستقل دوره‌ای با مفروضات منتشرشده (تورم، رشد حقوق، بازده، طول عمر) ــ درس کانادا/آفریقای جنوبی.</li>
<li>قاعدهٔ اصلاح خودکار نرخ مشارکت وقتی نسبت پوشش از بازهٔ هدف خارج شود (درس تایوان و هلند با آستانه‌های ۱۰۷/۱۲۵٪).</li>
<li>ثبت کامل اعضا (فعال/معوق/بازنشسته/بازمانده) برای حذف مستمری‌های معوقِ فراموش‌شده (درس بریتانیا: ۱۷٬۰۱۸ پرونده).</li></ul>
<h3>۳) هشدارها</h3>
<div class="note"><b>پنج هشدار تطبیقی:</b> (۱) تمامیت و هم‌پایه‌سازی بدون پیش‌تأمین و بدون سن، کسری را منفجر می‌کند (برزیل). (۲) مزیت «یک درجه بالاتر» و شاخص‌سازی خودکار بدون مشارکت، هزینه را غیرقابل مهار می‌کند (فیلیپین). (۳) خروج میانگین در ۴۹سالگی با مستمری مادام‌العمر، طول مدت تعهد را دو برابر می‌کند (برزیل/هند). (۴) نرخ‌های نمایشی کارفرما کسری واقعی را پنهان می‌کنند (فرانسه). (۵) اصلاح ناگهانی و بدون گذار، مناقشهٔ حقوقی/اجتماعی می‌سازد (بلژیک، تایوان).</div>""")

    parts.append("""<h3>ایران و ساتا: وضع موجود در آینهٔ چارچوب این کتاب</h3>
<p>سازمان تأمین اجتماعی نیروهای مسلح (ساتا) در سال ۱۳۸۸ از ادغام سازمان‌های بیمه و بازنشستگی ارتش، سپاه پاسداران و نیروی انتظامی، سازمان خدمات درمانی نیروهای مسلح و شرکت‌های سرمایه‌گذاری وابسته پدید آمد و به‌عنوان سازمانی با شخصیت حقوقی و استقلال مالی و اداری، وابسته به وزارت دفاع و پشتیبانی نیروهای مسلح اداره می‌شود. منابع مالی آن طبق اساسنامه شامل کسور بازنشستگی و حق‌بیمه‌ها (سهم دولت و سهم بیمه‌شده) و دیون دولت به صندوق‌های ادغام‌شده است؛ کارکنان نیروهای مسلح، بازنشستگان، وظیفه‌بگیران و خانواده‌های تحت تکفل، مشمولان آن‌اند. پژوهش‌های داخلی، ساختار ساتا را «مزیت‌معینِ پرداخت جاری» (DB-PAYG) می‌دانند و گزارش می‌کنند که نسبت پشتیبانی (شاغلان به بازنشستگان) کمتر از یک است؛ یعنی کسری مالی نظام آشکار است و عواملی مانند تورم، بازنشستگی پیش از موعد و بدهی دولت به صندوق آن را تشدید می‌کند. برآوردهای مطبوعاتی سال ۱۴۰۱ تعداد بازنشستگان را حدود ۷۰۰ هزار نفر ذکر کرده‌اند که کتاب آن را «برآورد مطبوعاتیِ نیازمند دادهٔ رسمی به‌روز» تلقی می‌کند.</p>
<table><tr><th>شاخص چارچوب کتاب</th><th>وضع ساتا بر اساس منابع در دسترس</th><th>مقایسهٔ تطبیقی</th></tr>
<tr><td>نسبت وابستگی (بازنشسته/شاغل)</td><td>بیش از یک بازنشسته به ازای هر شاغل (نسبت پشتیبانی کمتر از ۱)</td><td>فرانسه در کل CAS حدود ۱٫۱۱ بازنشسته به ازای هر بیمه‌پرداز دارد؛ برزیل کسری هر ذی‌نفع ۱۷۵ هزار رئال</td></tr>
<tr><td>نسبت تأمین مالی</td><td>به علت PAYG بودن، موجودی داراییِ متناسب با تعهد گزارش نمی‌شود</td><td>آمریکا ۷۲٪ (مبنای بیمه‌ای)؛ آفریقای جنوبی ۱۱۹٪؛ آلمان ذخیرهٔ در حال انباشت</td></tr>
<tr><td>مبنای تأمین مالی</td><td>کسور + دیون دولت، بدون صندوق ذخیرهٔ شفافِ جدا برای تعهد آتی</td><td>تایلند با الزام قانونی ذخیره (بند ۷۲) از ۲۰۲۷ پیش‌تأمین را آغاز کرده است</td></tr>
<tr><td>مسئلهٔ داده و قواعد بازماندگان</td><td>مناقشهٔ سال‌های ۱۳۹۹ تا ۱۴۰۱ بر سر کاهش مستمری دختران مجردِ بازمانده، نمونه‌ای از حساسیت قواعد بازماندگان است</td><td>هند سامانهٔ SPARSH و بریتانیا ردیابی ۱۷ هزار مستمری معوق را برای همین مسئله ساخته‌اند</td></tr></table>
<p class="small">منابع این بخش: اساسنامهٔ سازمان تأمین اجتماعی نیروهای مسلح (مصوب ۱۳۸۸ با اصلاحات)؛ مقالهٔ «شناسایی و اولویت‌بندی راهکارهای اصلاح نظام بازنشستگی نیروهای مسلح»، فصلنامهٔ اقتصاد دفاع و توسعهٔ پایدار؛ گزارش‌های مطبوعاتی دربارهٔ تعداد بازنشستگان و مناقشهٔ مستمری دختران مجرد (۱۴۰۱). نشانی‌ها در پایان این فصل آمده است.</p>
<h3>نقشهٔ راه اصلاحات ساتا بر مبنای پنج اهرم فصل ۸</h3>
<table><tr><th>فاز</th><th>اقدام</th><th>اهرم</th><th>درس تطبیقیِ پشتیبان</th></tr>
<tr><td>فاز صفر ـ اندازه‌گیری (سال اول)</td><td>ثبت ملی یکپارچهٔ اعضا (فعال/معوق/بازنشسته/بازمانده)؛ نخستین ارزش‌گذاری بیمه‌ای با مفروضات منتشرشده؛ انتشار هم‌زمان کسری نقدی، نرخ هزینهٔ عادی و موجودی تعهد</td><td>پیش‌شرط همه</td><td>آمریکا و کانادا (دو مبنا)؛ هند SPARSH؛ بریتانیا (هزینهٔ دادهٔ ناقص)</td></tr>
<tr><td>فاز یک ـ پارامتریک (۲ تا ۵ سال)</td><td>میانگین‌گیری تدریجی مبنا به‌جای آخرین حقوق؛ تقویم بلندمدت سن/سابقهٔ رتبی با جبران نسلی؛ شاخص‌سازی قاعده‌مند و سقف‌دار به‌جای انجمادهای مقطعی</td><td>اهرم‌های ۱، ۲، ۵</td><td>بریتانیا CARE؛ رومانی تا ۳۰۰ ماه؛ ژاپن/بلژیک تقویم نسلی؛ هلند شاخص‌سازی مشروط</td></tr>
<tr><td>فاز دو ـ ساختاری (۵ تا ۱۵ سال)</td><td>صندوق ذخیرهٔ پیش‌تأمین تدریجی برای تعهد در حال انباشت؛ حساب انفرادی مکمل برای تازه‌واردان؛ مولدسازی و شفاف‌سازی دارایی‌های سرمایه‌گذاری موجود</td><td>اهرم ۴</td><td>آلمان Versorgungsfonds؛ آمریکا BRS؛ هلند SPR؛ تایلند بند ۷۲</td></tr>
<tr><td>فاز سه ـ حکمرانی (مستمر)</td><td>هیئت امنای چندذی‌نفعی با اکچوئر مستقل؛ قاعدهٔ اصلاح خودکار نرخ‌ها هنگام خروج نسبت پوشش از بازهٔ هدف؛ گزارش سالانه به مجلس و دیوان محاسبات</td><td>پیش‌شرط بقا</td><td>تایوان (قاعدهٔ ۱٫۵ برابری)؛ آفریقای جنوبی (هیئت و ارزش‌گذاری قانونی)؛ کانادا OSFI</td></tr></table>
<div class="warn"><b>هشدار توالی اصلاح:</b> تجربهٔ ۴۰ کشور نشان می‌دهد شروع اصلاح با کاهش مستمری جاری یا انجماد شاخص‌سازی، بدون اندازه‌گیری و بدون تقویم نسلی، به مناقشهٔ حقوقی و بازگشت سیاسی می‌انجامد (بلژیک، تایوان، فرانسه). برعکس، شروع با شفافیت ــ انتشار تعهد، نرخ هزینه و کسری نقدی ــ هزینهٔ سیاسی اصلاحات بعدی را پایین می‌آورد.</div>
<p class="small">منابع بخش ایران: https://www.solh.ir/regulation/6/815 ‏(اساسنامهٔ ساتا)؛ https://eghtesad.sndu.ac.ir/article_3015.html ‏(پژوهش اصلاح نظام بازنشستگی نیروهای مسلح)؛ https://www.khabaronline.ir/news/1649684 ‏(گزارش ۱۴۰۱ تعداد بازنشستگان و مستمری دختران مجرد).</p>""")

    # Countries
    toc_rows=''.join(f'<tr><td>{fa_num(c["rank"])}</td><td>{e(c["fa"])} <span class="small">({e(c["en"])})</span></td><td>{fa_num(page_map.get(c["rank"], "—"))}</td></tr>' for c in C)
    scope=('و ساختاری یکسان دارد' if not BRIEF_RANKS else f'است. فصل‌های {fa_ranges(DEEP_RANKS)} ساختاری یکسان دارند')
    tail=('' if not BRIEF_RANKS else f' فصل‌های {fa_ranges(BRIEF_RANKS)} فشرده‌ترند و هنوز به این ساختار درنیامده‌اند.')
    parts.append(f'<div class="pagebreak"></div><h2>فصل ۱۰ ـ دائرةالمعارف کشورها</h2><p>هر فصل کشور با همان شمارهٔ رتبهٔ GDP تنظیم شده {scope}: مشخصات و پارامترهای کلیدی، شاخص‌های زمینه‌ای (هزینهٔ نظامی، پرسنل، امید به زندگی)، تصویر کلی و نیروهای مشمول، تاریخچه و اصلاحات، شرایط استحقاق و مسیرهای خروج، فرمول و محاسبهٔ تفصیلی با مثال عددی، ازکارافتادگی و بازماندگان، شاخص‌سازی و مالیات، تأمین مالی و وضعیت مالی، حکمرانی، مناقشات و چشم‌انداز، درس‌های سیاستی، خوانش تطبیقی و منابع. اعداد داخل کروشه، شمارهٔ منبع در فهرست پایان همان فصل‌اند.{tail}</p>'
                 '<table class="toc2"><tr><th>فصل</th><th>کشور</th><th>صفحه</th></tr>'+toc_rows+'</table>')
    for i,c in enumerate(C):
        parts.append(country_html(c,i))

    # Appendices
    glossary=[("DB / DC","مزایای معین / مشارکت معین: در DB مبلغ مزیت با فرمول تضمین می‌شود؛ در DC مبلغ تابع مشارکت و بازده است."),
    ("PAYG","پرداخت جاری: مستمری امروز از مالیات/مشارکت امروز پرداخت می‌شود."),
    ("UAL / AAL","بدهی مستهلک‌نشده / تعهد بیمه‌ای انباشته."),
    ("Normal Cost","هزینهٔ عادی سالانه برای مزیتِ انباشت همان سال."),
    ("CARE / Middelloon","انباشت بر مبنای میانگین دستمزد طول خدمت (بریتانیا/هلند)."),
    ("Vesting","تعلق قطعی تدریجی به مزیت انباشته بر اساس سنوات."),
    ("Annuity factor / ضریب تبدیل","ضریب تبدیل انباشته به مستمری سالانه بر اساس سن (ایتالیا)."),
    ("Harmonisation / هماهنگ‌سازی","گذار نظام نظامی به قواعد عمومی (اتریش، اسپانیا، بلژیک)."),
    ("Cliff vesting / پرتگاه استحقاق","پدیدارشدن ناگهانی استحقاق در نقطهٔ سابقه (معمولاً ۲۰ سال)؛ پیش از آن تقریباً هیچ و پس از آن مستمری فوری کامل."),
    ("Bridge pension / مستمری پل","پرداخت موقت میان خروج زودهنگام و سن عمومی بازنشستگی (اسرائیل تا ۶۰، ژاپن تا ۶۵، سوئد ۶۱ تا ۶۵)."),
    ("Commutation / تبدیل","تبدیل بخشی از مستمری ماهانه به سرمایهٔ یکجا با نرخ تبدیل ثابت (بنگلادش: ۵۰٪ با ضریب ۲۳۰)."),
    ("Reduction coefficient / ضریب کاهنده","سهمی از مبنای حقوق که واقعاً پرداخت می‌شود و دولت آن را در قوانین بودجه‌ای جابه‌جا می‌کند (روسیه)."),
    ("Tantième / تانتی‌یِیم","نرخ انباشت ویژهٔ نظامی در بلژیک (۱/۵۰ قدیم، ۱/۶۰ برای خدمت پس از ۲۰۲۶)."),
    ("Péréquation / هم‌پایه‌سازی","افزایش مستمری بازنشستگان هم‌گام با حقوق فعالان (برزیل، مکزیک؛ لغوشده در بلژیک)."),
    ("Integralidade / تمامیت","مبنای آخرین حقوق پست به‌جای میانگین (برزیل تاریخی)."),
    ("Invaren / تبدیل یکجای هلندی","انتقال دارایی و تعهدات طرح قدیم به حساب‌های فردی جدید در گذار Wtp هلند (۲۰۲۷)."),
    ("Solidarity reserve / ذخیرهٔ همبستگی","بخشی از دارایی در طرح‌های فردی که برای پوشش نوسان و جبران گذار مشترک نگه داشته می‌شود (هلند SPR)."),
    ("Implicit pension debt / بدهی ضمنی","ارزش فعلی تعهدات قانونی آینده که در ترازنامهٔ دولت به‌عنوان بدهی صریح ثبت نشده است."),
    ("Support ratio / نسبت پشتیبانی","تعداد شاغلان بیمه‌پرداز تقسیم بر بازنشستگان؛ کمتر از یک یعنی کسری ساختاری (ساتا)."),
    ("ALM","مدیریت دارایی-بدهی: جور کردن سررسید و شاخص‌سازی دارایی‌ها با تعهدات صندوق."),
    ("OROP / یک رتبه یک مستمری","هم‌قیمت‌سازی مستمری هم‌درجه‌های بازنشسته در زمان‌های مختلف (هند، ۲۰۱۵)."),
    ("Seva Nidhi","ذخیرهٔ یکجای پایان چهار سال خدمت در طرح Agnipath هند برای خارج‌شدگان بدون مستمری.")]
    parts.append('<div class="pagebreak"></div><h2>پیوست الف ـ واژه‌نامهٔ تخصصی</h2><table>'+''.join(f'<tr><td style="width:28%;font-weight:bold;background:#eaf2f8">{e(a)}</td><td>{e(b)}</td></tr>' for a,b in glossary)+'</table>')
    allsrc=[]
    for c in C:
        for u in c['src']: allsrc.append((c['rank'],c['fa'],u))
    parts.append('<h2>پیوست ب ـ فهرست منابع</h2><p class="small">منابع به ترتیب رتبهٔ کشور آمده‌اند. نشانی‌ها در نسخهٔ برخط قابل کلیک و در نسخهٔ چاپی قابل بازیابی‌اند.</p><table><tr><th>فصل</th><th>کشور</th><th>منبع</th></tr>'+''.join(f'<tr><td>{fa_num(r)}</td><td>{e(fa)}</td><td><span class="ltr">{e(u)}</span></td></tr>' for r,fa,u in allsrc)+'</table>')
    parts.append("""<h2>پیوست ج ـ شکاف‌های داده و سطح اطمینان</h2>
<table><tr><th>کشور/موضوع</th><th>شکاف</th><th>رویکرد کتاب</th></tr>
<tr><td>امارات (فدرال)</td><td>متن رسمی قانون فدرال نیروهای مسلح در منابع بازیابی نشد؛ قانون مدون شارجه (۲۰۲۵) در دسترس است</td><td>گزارش بر مبنای مدل شارجه + برچسب شکاف</td></tr>
<tr><td>مکزیک، کلمبیا، آرژانتین</td><td>رقم کل سالانهٔ مستمری نظامیان در استخراج منابع موجود نبود</td><td>گزارش قواعد، کسور و ارقام بودجه‌ای/مطبوعاتیِ موجود با قید منبع</td></tr>
<tr><td>چین، روسیه (کل هزینه)</td><td>دادهٔ تجمیعی مستقل محدود است</td><td>تمرکز بر فرمول، پارامترها و سازوکار بودجه‌ای</td></tr>
<tr><td>آمریکا (نسبت تأمین)</td><td>تعارض مبنای حسابداری و بیمه‌ای</td><td>گزارش هر دو مبنا با ذکر سال و منبع</td></tr>
<tr><td>نرخ جایگزینی ۲۵ساله</td><td>برای DC/هیبرید تعریف واحد ندارد</td><td>«معادل تقریبی» اعلام شده؛ ملاک حقوقی فرمول فصل است</td></tr></table>
<div class="card"><b>جمع‌بندی نهایی:</b> تجربهٔ ۴۰ اقتصاد برتر نشان می‌دهد پایدارترین نظام‌ها آن‌هایی‌اند که (۱) تعهد را شفاف اندازه می‌گیرند، (۲) دست‌کم بخشی را پیش‌تأمین می‌کنند، (۳) سن/سابقه را با تقویم بلندمدت و گذار منصفانه اصلاح می‌کنند، و (۴) نقش دولت را به‌عنوان کارفرما، تضمین‌گرِ قاعده‌مند و ناظرِ مستقل ــ به‌جای پرداخت‌کنندهٔ پنهانِ کسری ــ تعریف می‌کنند. ــ پایان کتاب ــ</div>""")

    html_doc=f"<!DOCTYPE html><html lang='fa' dir='rtl'><head><meta charset='utf-8'><title>صندوق‌های بازنشستگی نظامی در ۴۰ اقتصاد برتر جهان</title><style>{CSS}</style></head><body>{''.join(parts)}</body></html>"
    (ROOT/'book.html').write_text(html_doc, encoding='utf-8')
    print('HTML written', len(html_doc))
    pdf=ROOT/'Military_Pensions_Encyclopedia_40_Countries_FA.pdf'
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        kw={}
        if os.environ.get('CHROMIUM_PATH'):
            kw['executable_path']=os.environ['CHROMIUM_PATH']
            kw['args']=['--no-sandbox','--no-zygote','--single-process','--font-render-hinting=none']
        b=p.chromium.launch(**kw)
        pg=b.new_page(viewport={'width':1200,'height':1600})
        pg.goto('file://'+str(ROOT/'book.html'))
        pg.evaluate('document.fonts.ready')
        pg.wait_for_timeout(1500)
        pg.emulate_media(media='print')
        pg.pdf(path=str(pdf), format='A4', print_background=True, outline=True, tagged=True, margin={'top':'18mm','bottom':'20mm','left':'16mm','right':'16mm'})
        b.close()
    print('PDF done')
    return pdf

def find_chapter_pages(pdf):
    import pymupdf
    found={}
    with pymupdf.open(pdf) as doc:
        for i, page in enumerate(doc):
            for m in re.findall(r'CHMARK(\d\d)', page.get_text()):
                found.setdefault(int(m), i+1)
    return found

if __name__=='__main__':
    first=build()
    pages=find_chapter_pages(first)
    if pages:
        second=build(pages)
        assert find_chapter_pages(second)==pages, 'page numbers moved between passes'
        print('chapters', len(pages), 'first', min(pages.values()), 'last', max(pages.values()))
