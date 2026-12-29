#!/usr/bin/env python3
"""linnj.kr 검색용 정적 페이지 생성기.

index.html 안의 현장 데이터(P, ORDER, BLOG_DEF)와 data/faq.json 을 읽어서
  - works/<현장>/index.html  (시공 사례마다 고유 주소의 미리 그려진 페이지)
  - works/index.html         (시공 사례 목록)
  - faq/index.html           (자주 묻는 질문, FAQPage 구조화 데이터)
  - sitemap.xml              (내용이 바뀐 날만 lastmod 갱신: scripts/lastmod.json)
  - llms.txt 의 '시공 사례'·'자주 묻는 질문' 부분
을 다시 만든다. 현장·FAQ가 바뀌면 이 스크립트를 다시 돌리고 커밋한다.

    python3 scripts/build-seo.py
필요: node, Pillow(사진 크기 읽기)
"""
import datetime, hashlib, html, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://linnj.kr'
BIZ = SITE + '/#business'
TODAY = datetime.date.today().isoformat()
PHONE = '010-9306-1205'

try:
    from PIL import Image
except ImportError:
    Image = None

# 현장별 블로그 글을 찾을 때 쓰는 단어
BLOG_KEY = {'zenith': '제니스', 'gangseon': '강선', 'cheongwon': '청원', 'wicity': '위시티',
            'unjeong': '초롱꽃', 'munchon': '문촌'}


def read(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f:
        return f.read()


def write(p, s):
    full = os.path.join(ROOT, p)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, 'w', encoding='utf-8') as f:
        f.write(s)


def load_data():
    src = read('index.html')
    start = src.index('var P={')
    end = src.index('var PENDING=')
    block = src[start:end]
    extra = '\n'.join(re.findall(r'^P\.[a-z]+\.(?:yt|row)=.*$', src, re.M))
    blog = re.search(r'^var BLOG_DEF=.*$', src, re.M).group(0)
    js = block + '\n' + extra + '\n' + blog + '\nprocess.stdout.write(JSON.stringify({P:P,ORDER:ORDER,BLOG:BLOG_DEF}));'
    out = subprocess.run(['node', '-e', js], capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def esc(s):
    return html.escape(str(s), quote=True)


def py_num(p):
    return re.sub(r'\D', '', p['py'])


def slug(p):
    return f"{p['id']}-{py_num(p)}"


def size(k):
    if not Image:
        return None
    try:
        with Image.open(os.path.join(ROOT, 'img', k + '.jpg')) as im:
            return im.size
    except Exception:
        return None


def img_tag(k, alt, eager=False):
    wh = size(k)
    dim = f' width="{wh[0]}" height="{wh[1]}"' if wh else ''
    load = '' if eager else ' loading="lazy" decoding="async"'
    return f'<img src="/img/{k}.jpg" alt="{esc(alt)}"{dim}{load}>'


CSS = """
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:#FFFFFF;color:#1C1A18;font-family:'Noto Sans KR',sans-serif;font-weight:400;line-height:1.8;word-break:keep-all}
a{color:inherit}img{max-width:100%;height:auto;display:block}
.wrap{max-width:1200px;margin:0 auto;padding:0 24px}
header{border-bottom:1px solid #E6E2DC}
header .wrap{display:flex;align-items:center;justify-content:space-between;gap:16px;min-height:72px;flex-wrap:wrap}
.logo{font-family:'Noto Serif KR',serif;font-size:20px;text-decoration:none;letter-spacing:.02em}
nav{display:flex;gap:20px;font-size:14px}nav a{text-decoration:none;padding:12px 0}nav a:hover{text-decoration:underline}
.crumb{font-size:13px;color:#7A7A7A;margin:28px 0 0}.crumb a{text-decoration:none}
h1,h2{font-family:'Noto Serif KR',serif;font-weight:300;line-height:1.35}
h1{font-size:clamp(30px,4.4vw,52px);margin:16px 0 8px}
h2{font-size:clamp(22px,2.6vw,30px);margin:72px 0 20px}
.sub{color:#7A7A7A;margin:0}
.lead{font-size:clamp(16px,1.6vw,19px);max-width:760px;margin:28px 0 0}
.hero{margin:36px 0 0}
table.facts{border-collapse:collapse;width:100%;max-width:760px;font-size:15px}
.facts th,.facts td{text-align:left;padding:14px 0;border-bottom:1px solid #E6E2DC;vertical-align:top}
.facts th{width:140px;font-weight:400;color:#7A7A7A}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px}
.grid img{width:100%;aspect-ratio:3/2;object-fit:cover;background:#F2EFEA}
.btn{display:inline-flex;align-items:center;min-height:52px;padding:0 32px;background:#1C1A18;color:#FFFFFF;text-decoration:none;font-size:15px;margin:8px 12px 8px 0}
.btn.line{background:transparent;color:#1C1A18;border:1px solid #1C1A18}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:28px}
.card{text-decoration:none;display:block}.card img{width:100%;aspect-ratio:3/2;object-fit:cover;background:#F2EFEA}
.card strong{display:block;font-family:'Noto Serif KR',serif;font-weight:400;font-size:19px;margin-top:12px}
.card span{display:block;color:#7A7A7A;font-size:14px}
ul.links{padding-left:20px}ul.links li{margin:6px 0}
details{border-bottom:1px solid #E6E2DC;max-width:860px}
summary{cursor:pointer;min-height:56px;padding:16px 0;font-size:17px;list-style:none;display:flex;justify-content:space-between;gap:16px;align-items:center}
summary::-webkit-details-marker{display:none}summary::after{content:'+';font-size:22px;color:#7A7A7A}
details[open] summary::after{content:'−'}
details p{margin:0 0 20px;color:#3A3733}
summary:focus-visible,a:focus-visible{outline:2px solid #1C1A18;outline-offset:3px}
footer{margin-top:96px;border-top:1px solid #E6E2DC;padding:32px 0 48px;font-size:13px;color:#7A7A7A}
footer p{margin:2px 0}
@media (max-width:600px){.wrap{padding:0 20px}.facts th{width:96px}.btn{width:100%;justify-content:center;margin-right:0}}
"""


def page(title, desc, path, body, ld, image='/img/og-logo.jpg'):
    url = SITE + path
    img = image if image.startswith('http') else SITE + image
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="린앤제이 인테리어">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{img}">
<meta property="og:locale" content="ko_KR">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/svg+xml" href="/img/favicon.svg">
<link rel="icon" type="image/png" sizes="32x32" href="/img/favicon-32.png">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@300;400;500&family=Noto+Serif+KR:wght@300;400&display=swap" rel="stylesheet">
<style>{CSS}</style>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<header><div class="wrap"><a class="logo" href="/">Linn &amp; J 인테리어</a>
<nav aria-label="주요 메뉴"><a href="/works/">시공 사례</a><a href="/faq/">자주 묻는 질문</a><a href="/#bw-contact">상담 신청</a></nav></div></header>
<main class="wrap">
{body}
</main>
<footer><div class="wrap">
<p>린하우징&amp;제이 (린앤제이 인테리어 스튜디오, Linn &amp; J) · 대표 이승헌, 안주영</p>
<p>경기도 고양시 일산서구 일산로635번길 28, 1층 우측 (대화동) · <a href="tel:{PHONE}">{PHONE}</a> · 사업자등록번호 666-61-00325</p>
</div></footer>
</body>
</html>
"""


def crumbs_ld(items):
    return {'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': SITE + u} for i, (n, u) in enumerate(items)]}


def blog_url(b):
    return 'https://blog.naver.com/jcat107/' + b['id']


def work_page(p, data):
    n = py_num(p)
    name = f"{p['name']} {n}평"
    kind = p['type'].split(' · ')[0]          # 아파트 / 복층 아파트 / 구축 아파트
    scope = p['type'].split(' · ')[-1]       # 전체 리모델링
    path = f"/works/{slug(p)}/"
    photos = []
    for k in [p['hero']] + p.get('gallery', []):
        if k not in photos:
            photos.append(k)
    before = p.get('before') or []
    blogs = [b for b in data['BLOG'] if BLOG_KEY.get(p['id'], '@@') in b['t']]
    yt = p.get('yt')

    title = f"{name} 인테리어 · {p['loc']} {kind} {scope} 사례 | 린앤제이 인테리어"
    desc = (f"{p['loc']} {name} {kind} {scope} 사례입니다. {p['line']} 린앤제이 인테리어 스튜디오(린하우징앤제이)가 "
            f"설계부터 시공까지 직접 진행했고 완공 후 1년 A/S를 책임집니다. 현장 사진 {len(photos)}장{'과 영상' if yt else ''}으로 확인하세요.")

    rows = [('위치', p['loc']), ('평형', f"{n}평"), ('주거 형태', kind), ('공사 범위', scope),
            ('시공', '린앤제이 인테리어 스튜디오 (린하우징&제이)'), ('A/S', '완공 후 1년')]
    facts = ''.join(f'<tr><th scope="row">{esc(a)}</th><td>{esc(b)}</td></tr>' for a, b in rows)
    if yt:
        facts += (f'<tr><th scope="row">영상</th><td><a href="https://www.youtube.com/watch?v={esc(yt)}" '
                  f'target="_blank" rel="noopener">유튜브에서 {esc(name)} 영상 보기 ↗</a></td></tr>')

    gal = ''.join(img_tag(k, f"{name} 인테리어 시공 후 사진 {i + 1}") for i, k in enumerate(photos[1:]))
    others = [data['P'][k] for k in data['ORDER'] if k != p['id']]
    other_html = ''.join(
        f'<a class="card" href="/works/{slug(o)}/">{img_tag(o["cover"], o["name"] + " " + py_num(o) + "평 인테리어")}'
        f'<strong>{esc(o["name"])} {py_num(o)}평</strong><span>{esc(o["loc"])} · {esc(o["type"])}</span></a>' for o in others)

    body = f"""<p class="crumb"><a href="/">홈</a> › <a href="/works/">시공 사례</a> › {esc(name)}</p>
<h1>{esc(name)} 인테리어</h1>
<p class="sub">{esc(p['loc'])} · {esc(p['type'])}</p>
<p class="lead">{esc(p['loc'])} {esc(name)}은 린앤제이 인테리어 스튜디오가 {esc(kind)} {esc(scope)}로 진행한 현장입니다. {esc(p['line'])}</p>
<div class="hero">{img_tag(p['hero'], name + ' 인테리어 대표 사진', eager=True)}</div>
<h2>현장 정보</h2>
<table class="facts">{facts}</table>
<h2>시공 사진</h2>
<div class="grid">{gal}</div>
"""
    if before:
        body += ('<h2>공사 전 (Before)</h2><div class="grid">' +
                 ''.join(img_tag(k, f"{name} 공사 전 사진 {i + 1}") for i, k in enumerate(before)) + '</div>\n')
    if blogs:
        body += '<h2>이 현장 이야기 (블로그)</h2><ul class="links">' + ''.join(
            f'<li><a href="{blog_url(b)}" target="_blank" rel="noopener">{esc(b["t"])}</a> ({esc(b["d"])})</li>' for b in blogs) + '</ul>\n'
    body += f"""<h2>상담 신청</h2>
<p>같은 단지·비슷한 평면이라면 이 현장의 설계를 바탕으로 이야기를 시작할 수 있습니다. 상담에서는 단지명·평형·생활 방식을 듣고 같은 평면의 사례를 함께 봅니다.</p>
<p><a class="btn" href="/#bw-contact">홈페이지로 상담 신청</a><a class="btn line" href="tel:{PHONE}">전화 {PHONE}</a></p>
<p><a href="/#bw-{esc(p['id'])}">조명 켜고 끄기·전후 비교가 있는 전체 화면으로 보기 →</a></p>
<h2>다른 시공 사례</h2>
<div class="cards">{other_html}</div>
<p style="margin-top:40px"><a href="/faq/">린앤제이 인테리어 자주 묻는 질문 보기 →</a></p>
"""
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'WebPage', '@id': SITE + path + '#webpage', 'url': SITE + path, 'name': title,
         'description': desc, 'inLanguage': 'ko-KR', 'isPartOf': {'@id': SITE + '/#website'},
         'about': {'@id': BIZ}, 'primaryImageOfPage': SITE + f"/img/{p['hero']}.jpg",
         'dateModified': TODAY},
        crumbs_ld([('홈', '/'), ('시공 사례', '/works/'), (name, path)])]}
    return path, page(title, desc, path, body, ld, image=f"/img/{p['hero']}.jpg")


def works_index(data):
    path = '/works/'
    ps = [data['P'][k] for k in data['ORDER']]
    title = '시공 사례 · 일산·파주 아파트 리모델링 인테리어 | 린앤제이 인테리어 스튜디오'
    desc = ('린앤제이 인테리어 스튜디오(린하우징앤제이)의 시공 사례 모음입니다. 고양 일산·식사동·파주 운정의 아파트 전체 리모델링 '
            f'{len(ps)}곳을 평형, 위치, 현장 사진으로 볼 수 있습니다. 완공 후 1년 A/S, 상담 신청은 홈페이지와 전화로 받습니다.')
    cards = ''.join(
        f'<a class="card" href="/works/{slug(p)}/">{img_tag(p["cover"], p["name"] + " " + py_num(p) + "평 인테리어", eager=i < 3)}'
        f'<strong>{esc(p["name"])} {py_num(p)}평</strong><span>{esc(p["loc"])} · {esc(p["type"])}</span>'
        f'<span>{esc(p["line"])}</span></a>' for i, p in enumerate(ps))
    body = f"""<p class="crumb"><a href="/">홈</a> › 시공 사례</p>
<h1>시공 사례</h1>
<p class="lead">린앤제이 인테리어 스튜디오가 고양 일산·식사동, 파주 운정에서 진행한 아파트 전체 리모델링 {len(ps)}곳입니다. 현장을 누르면 평형·위치와 시공 사진을 볼 수 있습니다.</p>
<h2>현장 {len(ps)}곳</h2>
<div class="cards">{cards}</div>
<h2>질문별 안내</h2>
<ul class="links"><li><a href="/guide/ilsan-apartment-remodeling/">일산 아파트 리모델링, 어떤 사례가 있나요?</a></li><li><a href="/guide/island-kitchen-apartment/">아파트에 대면형 주방·아일랜드를 만들 수 있나요?</a></li><li><a href="/guide/remodeling-by-size/">평형별 리모델링 사례</a></li></ul>
<h2>상담 신청</h2>
<p><a class="btn" href="/#bw-contact">홈페이지로 상담 신청</a><a class="btn line" href="tel:{PHONE}">전화 {PHONE}</a></p>
"""
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'CollectionPage', '@id': SITE + path + '#webpage', 'url': SITE + path, 'name': title,
         'description': desc, 'inLanguage': 'ko-KR', 'isPartOf': {'@id': SITE + '/#website'}, 'about': {'@id': BIZ},
         'mainEntity': {'@type': 'ItemList', 'itemListElement': [
             {'@type': 'ListItem', 'position': i + 1, 'url': SITE + f'/works/{slug(p)}/',
              'name': f"{p['name']} {py_num(p)}평"} for i, p in enumerate(ps)]}},
        crumbs_ld([('홈', '/'), ('시공 사례', path)])]}
    return path, page(title, desc, path, body, ld)


def link_text(s):
    """FAQ 답에 들어 있는 주소·전화번호를 누를 수 있는 링크로."""
    s = esc(s)
    s = re.sub(r'(https://linnj\.kr/[^\s)]*)', r'<a href="\1">\1</a>', s)
    return s.replace(PHONE, f'<a href="tel:{PHONE}">{PHONE}</a>')


def faq_page(faq):
    path = '/faq/'
    title = '자주 묻는 질문 · 시공 지역, 상담 방법, A/S 기간, 진행 순서 | 린앤제이 인테리어 스튜디오'
    desc = ('린앤제이 인테리어 스튜디오(린하우징앤제이)에 자주 묻는 질문입니다. 시공 가능 지역(일산 사무실 기준 차량 약 1시간 30분 이내 수도권), '
            '상담 신청 방법과 전화번호, 완공 후 1년 A/S, 상담부터 시공까지 진행 순서, 고양시 일산서구 대화동 사무실 위치를 안내합니다.')
    items = ''.join(f'<details><summary>{esc(f["q"])}</summary><p>{link_text(f["a"])}</p></details>' for f in faq)
    body = f"""<p class="crumb"><a href="/">홈</a> › 자주 묻는 질문</p>
<h1>자주 묻는 질문</h1>
<p class="lead">린앤제이 인테리어 스튜디오에 상담 전에 많이 물어보시는 내용입니다. 질문을 누르면 답이 열립니다.</p>
<h2>질문 {len(faq)}개</h2>
{items}
<h2>더 궁금하신 점</h2>
<p><a class="btn" href="/#bw-contact">홈페이지로 상담 신청</a><a class="btn line" href="tel:{PHONE}">전화 {PHONE}</a></p>
<p><a href="/works/">시공 사례 보기 →</a></p>
"""
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'FAQPage', '@id': SITE + path + '#webpage', 'url': SITE + path, 'name': title,
         'inLanguage': 'ko-KR', 'isPartOf': {'@id': SITE + '/#website'}, 'about': {'@id': BIZ},
         'mainEntity': [{'@type': 'Question', 'name': f['q'],
                         'acceptedAnswer': {'@type': 'Answer', 'text': f['a']}} for f in faq]},
        crumbs_ld([('홈', '/'), ('자주 묻는 질문', path)])]}
    return path, page(title, desc, path, body, ld)


def fingerprint(text):
    body = re.sub(r'<script\b.*?</script>', '', text, flags=re.S)
    body = re.sub(r'"dateModified": "[^"]*"', '', body)
    return hashlib.sha1(body.encode('utf-8')).hexdigest()


def build_sitemap(pages):
    lm_path = os.path.join(ROOT, 'scripts', 'lastmod.json')
    try:
        with open(lm_path, encoding='utf-8') as f:
            lm = json.load(f)
    except FileNotFoundError:
        lm = {}
    entries = [('/', read('index.html')), ('/llms.txt', read('llms.txt'))] + pages
    urls = []
    for path, text in entries:
        fp = fingerprint(text)
        old = lm.get(path)
        if not old or old['sha1'] != fp:
            lm[path] = {'sha1': fp, 'date': TODAY}
        pri = '1.0' if path == '/' else ('0.8' if path.startswith(('/works/', '/guide/')) else '0.6')
        urls.append(f"  <url><loc>{SITE}{path}</loc><lastmod>{lm[path]['date']}</lastmod><priority>{pri}</priority></url>")
    with open(lm_path, 'w', encoding='utf-8') as f:
        json.dump(lm, f, ensure_ascii=False, indent=1)
        f.write('\n')
    write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n'
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join(urls) + '\n</urlset>\n')


def update_llms(data, faq):
    s = read('llms.txt')
    works = ['## 시공 사례', f'- 시공 사례 목록: {SITE}/works/']
    for k in data['ORDER']:
        p = data['P'][k]
        line = f"- [{p['name']} {py_num(p)}평]({SITE}/works/{slug(p)}/) ({p['loc']}, {p['type']}): {p['line']}"
        if p.get('yt'):
            line += f" 영상: https://www.youtube.com/watch?v={p['yt']}"
        works.append(line)
    faq_md = [f'## 자주 묻는 질문', f'- 전체 보기: {SITE}/faq/'] + [f"\n### {f['q']}\n{f['a']}" for f in faq]
    guide_md = ['## 질문별 안내', f'- [일산 아파트 리모델링, 어떤 사례가 있나요?]({SITE}/guide/ilsan-apartment-remodeling/)', f'- [아파트에 대면형 주방·아일랜드를 만들 수 있나요?]({SITE}/guide/island-kitchen-apartment/)', f'- [평형별 리모델링 사례]({SITE}/guide/remodeling-by-size/)']
    s = re.sub(r'## 시공 사례\n.*?(?=\n## )', '\n'.join(works) + '\n', s, flags=re.S)
    if '## 질문별 안내' in s:
        s = re.sub(r'## 질문별 안내\n.*?(?=\n## |\Z)', '\n'.join(guide_md) + '\n', s, flags=re.S)
    else:
        s = s.replace('## 자주 묻는 질문', '\n'.join(guide_md) + '\n\n## 자주 묻는 질문', 1)
    if '## 자주 묻는 질문' in s:
        s = re.sub(r'## 자주 묻는 질문\n.*?(?=\n## |\Z)', '\n'.join(faq_md) + '\n', s, flags=re.S)
    else:
        s = s.replace('\n## 상담', '\n' + '\n'.join(faq_md) + '\n\n## 상담', 1)
    write('llms.txt', s)


def guide_pages(data):
    """질문 하나 = 페이지 하나. 사이트 안의 현장 데이터(P)에 있는 사실만으로 답한다."""
    ps = {k: data['P'][k] for k in data['ORDER']}

    def card(p, eager=False):
        return (f'<a class="card" href="/works/{slug(p)}/">{img_tag(p["cover"], p["name"] + " " + py_num(p) + "평 인테리어", eager=eager)}'
                f'<strong>{esc(p["name"])} {py_num(p)}평</strong><span>{esc(p["loc"])} · {esc(p["type"])}</span>'
                f'<span>{esc(p["line"])}</span></a>')

    def table(rows):
        head = '<tr><th>현장</th><th>평형</th><th>위치</th><th>형태</th></tr>'
        body = ''.join(f'<tr><td><a href="/works/{slug(p)}/">{esc(p["name"])}</a></td><td>{py_num(p)}평</td>'
                       f'<td>{esc(p["loc"])}</td><td>{esc(p["type"])}</td></tr>' for p in rows)
        return f'<table class="facts">{head}{body}</table>'

    asof = f'기준일 {TODAY} · 린앤제이 인테리어 스튜디오 시공 사례 {len(ps)}곳 기준'
    tail = (f'<h2>상담 신청</h2><p>단지명·평형·생활 방식을 알려 주시면 같은 평면의 사례를 함께 봅니다.</p>'
            f'<p><a class="btn" href="/#bw-contact">홈페이지로 상담 신청</a><a class="btn line" href="tel:{PHONE}">전화 {PHONE}</a></p>'
            f'<p><a href="/works/">시공 사례 전체 보기 →</a> · <a href="/faq/">자주 묻는 질문 →</a></p>')
    out = []

    def make(path, q, title, desc, answer, rows, extra=''):
        body = (f'<p class="crumb"><a href="/">홈</a> › 질문별 안내 › {esc(q)}</p><h1>{esc(q)}</h1>'
                f'<p class="lead">{esc(answer)}</p>'
                f'<h2>사례 {len(rows)}곳</h2>{table(rows)}'
                f'<div class="cards">{"".join(card(p, i < 3) for i, p in enumerate(rows))}</div>'
                f'{extra}<p class="sub">{esc(asof)}</p>{tail}')
        ld = {'@context': 'https://schema.org', '@graph': [
            {'@type': 'WebPage', '@id': SITE + path + '#webpage', 'url': SITE + path, 'name': title,
             'description': desc, 'inLanguage': 'ko-KR', 'isPartOf': {'@id': SITE + '/#website'},
             'about': {'@id': BIZ}, 'dateModified': TODAY},
            crumbs_ld([('홈', '/'), ('시공 사례', '/works/'), (q, path)])]}
        out.append((path, page(title, desc, path, body, ld)))

    goyang = [ps[k] for k in data['ORDER'] if ps[k]['loc'].startswith('고양')]
    sizes = ', '.join(f"{py_num(p)}평" for p in sorted(goyang, key=lambda x: int(py_num(x))))
    make('/guide/ilsan-apartment-remodeling/', '일산 아파트 리모델링, 어떤 사례가 있나요?',
         '일산 아파트 리모델링 사례 · 고양 일산·식사동 전체 리모델링 | 린앤제이 인테리어',
         f'고양 일산·식사동 아파트 전체 리모델링 사례 {len(goyang)}곳({sizes})을 평형·위치·형태별로 정리했습니다. 린앤제이 인테리어 스튜디오가 설계부터 시공까지 직접 진행했고 완공 후 1년 A/S를 책임집니다.',
         f'린앤제이 인테리어 스튜디오는 고양 일산·식사동에서 {sizes} 아파트 전체 리모델링 {len(goyang)}곳을 진행했습니다. 구축 아파트와 복층 아파트도 포함됩니다.',
         goyang)

    island = [ps[k] for k in ('gangseon', 'unjeong') if k in ps]
    make('/guide/island-kitchen-apartment/', '아파트에 대면형 주방·아일랜드를 만들 수 있나요?',
         '아파트 대면형 주방·아일랜드 리모델링 사례 | 린앤제이 인테리어',
         '아파트 리모델링에서 대면형 주방과 아일랜드를 만든 사례입니다. 강선마을 2단지 58평(대면형 주방)과 운정 초롱꽃마을 40평(보조 주방과 대면형 아일랜드) 현장을 확인하세요.',
         '네, 현장 여건에 따라 가능했던 사례가 있습니다. 강선마을 2단지 58평은 대면형 주방을, 운정 초롱꽃마을 40평은 내력벽이 많은 구조에서 보조 주방과 대면형 아일랜드를 만들었습니다. 가능 여부는 구조와 배관에 따라 달라 현장 확인이 필요합니다.',
         island)

    bysize = sorted(ps.values(), key=lambda x: int(py_num(x)))
    make('/guide/remodeling-by-size/', '30평대부터 80평대까지, 평형별 리모델링 사례를 볼 수 있나요?',
         '평형별 아파트 리모델링 사례 · 31평부터 85평까지 | 린앤제이 인테리어',
         f'린앤제이 인테리어 스튜디오의 아파트 전체 리모델링 사례를 31평부터 85평까지 평형 순으로 정리했습니다. {len(bysize)}곳의 위치·형태와 시공 사진을 볼 수 있습니다.',
         f'네. 31평 구축 아파트부터 85평 복층 아파트까지 {len(bysize)}곳의 전체 리모델링 사례를 평형 순으로 정리했습니다. 비슷한 평형의 사례를 눌러 시공 사진을 확인하세요.',
         bysize)
    return out


def inject_faq(faq):
    """메인 페이지(index.html)의 FAQ 구조화 데이터와 화면에 보이는 FAQ 자료를 data/faq.json 에서 다시 만든다."""
    s = read('index.html')
    ld = {'@context': 'https://schema.org', '@type': 'FAQPage', '@id': SITE + '/#faq', 'url': SITE + '/',
          'inLanguage': 'ko-KR', 'isPartOf': {'@id': SITE + '/#website'}, 'about': {'@id': BIZ},
          'mainEntity': [{'@type': 'Question', 'name': f['q'],
                          'acceptedAnswer': {'@type': 'Answer', 'text': f['a']}} for f in faq]}
    block = '<!--FAQ-LD--><script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script><!--/FAQ-LD-->'
    s = re.sub(r'<!--FAQ-LD-->.*?<!--/FAQ-LD-->', lambda m: block, s, flags=re.S)
    arr = json.dumps([[f['q'], f['a']] for f in faq], ensure_ascii=False).replace('</', '<\\/')
    s = re.sub(r'var FAQ_DEF=.*?;/\*FAQ-DEF\*/', lambda m: 'var FAQ_DEF=' + arr + ';/*FAQ-DEF*/', s, flags=re.S)
    write('index.html', s)


def build_rss(pages):
    """rss.xml — 네이버 서치어드바이저 RSS 제출용. 시공 사례·질문별 안내·FAQ 페이지를 담는다."""
    import html as _h
    from email.utils import format_datetime
    from datetime import datetime, timezone, timedelta
    with open(os.path.join(ROOT, 'scripts', 'lastmod.json'), encoding='utf-8') as f:
        lm = json.load(f)
    kst = timezone(timedelta(hours=9))
    def pub(path):
        d = (lm.get(path) or {}).get('date', TODAY)
        return format_datetime(datetime.strptime(d, '%Y-%m-%d').replace(hour=9, tzinfo=kst))
    def pick(rx, text):
        m = re.search(rx, text, flags=re.S)
        return _h.unescape(m.group(1)).strip() if m else ''
    items = []
    for path, text in sorted(pages, key=lambda x: (lm.get(x[0]) or {}).get('date', ''), reverse=True):
        title = pick(r'<title>(.*?)</title>', text)
        desc = pick(r'<meta name="description" content="([^"]*)"', text)
        img = pick(r'<meta property="og:image" content="([^"]*)"', text)
        if not title:
            continue
        enc = f'\n      <enclosure url="{esc(img)}" type="image/jpeg" length="0"/>' if img else ''
        body = ''
        m = re.search(r'<main\b[^>]*>(.*?)</main>', text, flags=re.S)
        if m:
            seg = re.sub(r'<(script|style|nav|form|button|svg)\b.*?</\1>', '', m.group(1), flags=re.S)
            imgs = []
            for im in re.finditer(r'<img\b[^>]*>', seg):
                src = re.search(r'src="([^"]+)"', im.group(0))
                alt = re.search(r'alt="([^"]*)"', im.group(0))
                if src and len(imgs) < 4:
                    u = src.group(1)
                    u = u if u.startswith('http') else SITE + '/' + u.lstrip('/')
                    imgs.append(f'<p><img src="{u}" alt="{alt.group(1) if alt else ""}"></p>')
            seg = re.sub(r'<img\b[^>]*>', '', seg)
            keep = re.sub(r'<(?!/?(h[1-4]|p|ul|ol|li|table|tr|th|td|strong|b|a)\b)[^>]*>', '', seg)
            keep = re.sub(r'\s+(class|style|id|data-[\w-]+|loading|decoding|width|height|sizes|srcset)="[^"]*"', '', keep)
            keep = re.sub(r'href="/', f'href="{SITE}/', keep)
            keep = re.sub(r'\n\s*\n+', '\n', keep).strip()
            if len(keep) > 6000:
                keep = keep[:6000].rsplit('<', 1)[0]
            body = ''.join(imgs[:1]) + keep + ''.join(imgs[1:])
        cont = f'\n      <content:encoded><![CDATA[{body.replace("]]>", "]]&gt;")}]]></content:encoded>' if body else ''
        items.append(f"""    <item>
      <title>{esc(title)}</title>
      <link>{SITE}{path}</link>
      <guid isPermaLink="true">{SITE}{path}</guid>
      <description>{esc(desc)}</description>
      <pubDate>{pub(path)}</pubDate>{enc}{cont}
    </item>""")
    write('rss.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:content="http://purl.org/rss/1.0/modules/content/">\n  <channel>\n'
          '    <title>린앤제이 인테리어 스튜디오 (Linn &amp; J)</title>\n'
          f'    <link>{SITE}/</link>\n'
          f'    <atom:link href="{SITE}/rss.xml" rel="self" type="application/rss+xml"/>\n'
          '    <description>일산·파주 아파트 리모델링 인테리어 — 린앤제이(린하우징앤제이) 시공 사례와 안내</description>\n'
          '    <language>ko</language>\n'
          f'    <lastBuildDate>{pub("/")}</lastBuildDate>\n'
          + '\n'.join(items) + '\n  </channel>\n</rss>\n')


def main():
    data = load_data()
    faq = json.loads(read('data/faq.json'))
    pages = []
    for k in data['ORDER']:
        path, text = work_page(data['P'][k], data)
        write(path.strip('/') + '/index.html', text)
        pages.append((path, text))
    for fn in (lambda: works_index(data), lambda: faq_page(faq)):
        path, text = fn()
        write(path.strip('/') + '/index.html', text)
        pages.append((path, text))
    for path, text in guide_pages(data):
        write(path.strip('/') + '/index.html', text)
        pages.append((path, text))
    inject_faq(faq)
    update_llms(data, faq)
    build_sitemap(pages)
    build_rss(pages)
    print('pages:', ', '.join(p for p, _ in pages))


if __name__ == '__main__':
    main()
