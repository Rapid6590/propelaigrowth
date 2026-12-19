# notes.py v0.3 (2026-12-20；v0.3 加 related：可指定站內連結。v0.2 頁面上的日期只顯示年月) — 研究筆記 /notes/<slug>/ ＋ 索引 /notes/
# 用法：python3 tools/notes.py <站台根目錄>   （資料在 tools/data/notes.json；可重跑）。跑完再跑 subscribe_page.py（訂閱框）與 wayfinding_patch.py（選單）。
# 規矩（George 1213–1214）：
#   - 一篇講一項研究，600–900 字；署名陳朝智 George。比文章深一點，給想看依據的人；不放 LinkedIn、不下廣告。
#   - 段落順序固定：這篇研究在問什麼 → 怎麼做的 → 發現了什麼 → 這對主管的意思是什麼 → 這篇研究能說到哪裡（兩句）→ 出處。
#     「能說到哪裡」點到為止（George 1214 選 A）：讓專業的人知道我們看得出細微處，不讓一般讀者覺得講了半天沒用。
#   - 數字只寫回原始頁核對過的；核不到的寫「頁面沒有說明」。不寫「研究證明」。用「改法／做法」，不用「介入／解方」。
#   - draft:true 的不產頁也不列。
import sys, re, json, html, pathlib

ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.').resolve()
SITE = 'https://propelaigrowth.com'
ORG_ID = SITE + '/#org'
HERE = pathlib.Path(__file__).parent
DATA = json.loads((HERE / 'data' / 'notes.json').read_text(encoding='utf-8'))
PAIN = {a['slug']: a for a in json.loads((HERE / 'data' / 'pain_pages.json').read_text(encoding='utf-8'))}
LIVE = sorted([a for a in DATA if not a.get('draft')], key=lambda a: a['no'])
LI = 'https://www.linkedin.com/in/propelai'

def rd(p): return (ROOT / p).read_text(encoding='utf-8')
def wr(p, s):
    f = ROOT / p; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(s, encoding='utf-8')
def esc(s): return html.escape(s, quote=True)
def ld(obj): return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False, separators=(',', ':')) + '</script>'
def zhdate(d): y, m, dd = d.split('-'); return f'{y} 年 {int(m)} 月'  # v0.2（George 1214）：頁面上只寫年月，不寫日
def ps(items): return ''.join(f'<p>{esc(t)}</p>' for t in items)

tpl = rd('about/index.html')
tpl = re.sub(r'<!-- aeo:ld -->.*?<!-- /aeo:ld -->\n?', '', tpl, flags=re.S)
tpl = re.sub(r'<!-- wf:top -->.*?<!-- /wf:top -->\n?', '', tpl, flags=re.S)
tpl = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">', '', tpl)
HEAD, REST = tpl[:tpl.index('<main>') + 6], tpl[tpl.index('</main>'):]

def shell(url, title, desc, body, extra_ld):
    h = HEAD
    h = re.sub(r'<title>.*?</title>', f'<title>{esc(title)}｜Propel AI 啓進智能決策</title>', h)
    h = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + esc(desc), h)
    h = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + esc(title) + '｜Propel AI', h)
    h = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + esc(desc), h)
    h = h.replace(f'{SITE}/about/', SITE + url).replace('class="pg-about"', 'class="pg-notes"').replace(' aria-current="page"', '')
    h = h.replace('</head>', extra_ld + '\n</head>', 1)
    return h + '\n' + body + REST

CSS = '''
/* note:css */
.pg-notes h1{text-wrap:balance}
.note-meta{font-size:13px;color:var(--mute);margin:0 0 18px}
.note-kind{display:inline-block;font-size:12.5px;color:var(--navy);background:var(--tint);border-radius:999px;padding:2px 10px;margin:0 0 14px}
.note-body h2{font-size:19px;margin:26px 0 8px;color:var(--navy)}
.note-body p{font-size:17px;line-height:1.9;margin:0 0 14px}
.note-body ol{margin:0 0 14px;padding-left:1.4em}.note-body ol li{font-size:17px;line-height:1.85;margin:0 0 8px}
.note-limit{border-left:4px solid var(--line);padding:2px 0 2px 14px;margin:0 0 18px}
.note-limit h2{font-size:15px;margin:0 0 4px;color:var(--mute)}.note-limit p{font-size:15px;line-height:1.8;color:var(--mute);margin:0}
.note-src{font-size:13px;color:var(--mute);border-top:1px solid var(--line);padding-top:12px;margin:8px 0 22px}
.note-src b{display:block;margin-bottom:4px}.note-src p{font-size:13px;line-height:1.7;margin:0 0 6px;word-break:break-word}
.note-list{display:grid;gap:12px;margin:8px 0 24px}
.note-item{display:grid;grid-template-columns:44px 1fr;gap:14px;align-items:start;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px;text-decoration:none;color:inherit}
.note-item i{font-style:normal;font-weight:800;font-size:22px;color:var(--navy);line-height:1.2}
.note-item b{display:block;color:var(--navy);font-size:16.5px;line-height:1.45}.note-item span{display:block;font-size:14px;color:var(--mute);margin-top:4px;line-height:1.6}
.note-item small{display:block;font-size:12px;color:var(--mute);margin-top:6px}
.note-item:hover{border-color:var(--navy)}
/* /note:css */
'''
css = re.sub(r'\n/\* note:css \*/.*?/\* /note:css \*/\n', '', rd('assets/site.css'), flags=re.S)
wr('assets/site.css', css.rstrip('\n') + '\n' + CSS)

for i, a in enumerate(LIVE):
    url = f"/notes/{a['slug']}/"
    no = f"{a['no']:02d}"
    found = '<ol>' + ''.join(f'<li>{esc(t)}</li>' for t in a['found']) + '</ol>'
    srcs = ''.join(f'<p>{esc(t)}' + (f' <a href="{u}" target="_blank" rel="noopener">{esc(u)}</a>' if u else '') + '</p>' for t, u in a['sources'])
    links = [(f"/q/{q}/", '常見卡點：' + PAIN[q]['pain']) for q in a.get('related_q', []) if q in PAIN]
    links += [(u, t) for u, t in a.get('related', [])]   # v0.3（1220）：可另外指定站內連結，例如大決定頁
    links.append(('/notes/', '全部研究筆記'))
    nxt = '<div class="art-next"><b>接著看</b>' + ''.join(f'<a href="{u}">{esc(t)} →</a>' for u, t in links) + '</div>'
    prev = LIVE[i - 1] if i > 0 else None
    nxtn = LIVE[i + 1] if i + 1 < len(LIVE) else None
    nav = '<div class="nav">' + (f'<a href="/notes/{prev["slug"]}/" class="prev">← 上一篇</a>' if prev else '<a href="/notes/" class="prev">← 全部研究筆記</a>') + \
          (f'<a href="/notes/{nxtn["slug"]}/">下一篇 →</a>' if nxtn else '<a href="/notes/">全部研究筆記 →</a>') + '</div>'
    body = f'''<!-- wf:top --><nav class="wf-crumb" aria-label="你在哪裡"><a href="/">首頁</a><span>›</span><a href="/notes/">研究筆記</a><span>›</span><b>{esc(a['title'])}</b></nav><!-- /wf:top -->
    <span class="pill">研究筆記 {no}</span>
    <h1>{esc(a['title'])}</h1>
    <p class="lead">{esc(a['deck'])}</p>
    <p class="note-meta">陳朝智 George・行為設計師｜{zhdate(a['date'])}</p>
    <span class="note-kind">這篇的依據：{esc(a['kind'])}</span>
    <div class="note-body">
    <h2>這篇研究在問什麼</h2>{ps(a['ask'])}
    <h2>怎麼做的</h2>{ps(a['how'])}
    <h2>發現了什麼</h2>{found}
    <h2>這對主管的意思是什麼</h2>{ps(a['manager'])}
    </div>
    <div class="note-limit"><h2>這篇研究能說到哪裡</h2><p>{esc(a['limits'])}</p></div>
    <div class="note-src"><b>出處</b>{srcs}</div>
    {nxt}
    {nav}
'''
    obj = {'@context': 'https://schema.org', '@type': 'Article', '@id': SITE + url + '#note', 'headline': a['title'],
           'description': a['deck'], 'datePublished': a['date'], 'inLanguage': 'zh-Hant', 'url': SITE + url,
           'author': {'@type': 'Person', 'name': 'George Chen 陳朝智', 'jobTitle': '行為設計師', 'url': LI},
           'publisher': {'@id': ORG_ID}, 'mainEntityOfPage': SITE + url,
           'citation': [t for t, _ in a['sources']]}
    wr(url.lstrip('/') + 'index.html', shell(url, a['title'], a['deck'], body, ld(obj)))

items = ''.join(f'<a class="note-item" href="/notes/{a["slug"]}/"><i>{a["no"]:02d}</i><div><b>{esc(a["title"])}</b><span>{esc(a["deck"])}</span><small>{esc(a["kind"])}</small></div></a>' for a in LIVE)
idx_body = f'''<!-- wf:top --><nav class="wf-crumb" aria-label="你在哪裡"><a href="/">首頁</a><span>›</span><b>研究筆記</b></nav><!-- /wf:top -->
    <span class="pill">研究筆記</span>
    <h1>一篇講一項研究</h1>
    <p class="lead">它在問什麼、怎麼做、發現了什麼、對主管的意思是什麼、能說到哪裡。比文章深一點，給想看依據的人。每一篇都寫明依據是期刊論文、預印本，還是機構或顧問公司的報告。</p>
    <div class="note-list">{items}</div>
    <div class="nav"><a href="/articles/" class="prev">← 文章</a><a href="/how/">怎麼看問題 →</a></div>
'''
idx_ld = ld({'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': '研究筆記｜Propel AI', 'url': SITE + '/notes/',
             'hasPart': [{'@type': 'Article', 'headline': a['title'], 'url': f"{SITE}/notes/{a['slug']}/", 'datePublished': a['date']} for a in LIVE]})
wr('notes/index.html', shell('/notes/', '研究筆記', '一篇講一項研究：它在問什麼、怎麼做、發現了什麼、對主管的意思是什麼、能說到哪裡。行為經濟學與 AI 的研究整理。', idx_body, idx_ld))

sm = rd('sitemap.xml')
sm = re.sub(r'  <url><loc>https://propelaigrowth\.com/notes/[^<]*</loc>(<lastmod>[^<]*</lastmod>)?</url>\n', '', sm)
add = f'  <url><loc>{SITE}/notes/</loc></url>\n' + ''.join(f'  <url><loc>{SITE}/notes/{a["slug"]}/</loc><lastmod>{a["date"]}</lastmod></url>\n' for a in LIVE)
sm = sm.replace('</urlset>', add + '</urlset>')
wr('sitemap.xml', sm)
print(f'notes: {len(LIVE)} 篇（{len(DATA) - len(LIVE)} 篇 draft）')
