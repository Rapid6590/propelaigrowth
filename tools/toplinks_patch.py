# toplinks_patch.py v0.1 (2026-12-14) — 頁首右上角兩個連結（研究筆記、給人資）＋首頁兩個入口
# 用法：python3 tools/toplinks_patch.py <站台根目錄>   可重跑。排在最後跑（notes.py、hr_page.py、wayfinding_patch.py 之後）。
# George 1214 01:33：研究筆記是展現實力很重要的一塊，人資也要一進來就找得到；兩個都要拉到第一層。
# 做法：不加進四步那一排（那是給有痛點的人走的路），在頁首 EN 旁邊另放兩個連結；首頁加「研究筆記三篇」與「給人資」橫幅。
#       首頁主標與四步的文案不動。英文頁不放。
import sys, re, json, html, pathlib
ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.').resolve()
HERE = pathlib.Path(__file__).parent
def esc(s): return html.escape(s, quote=True)
LINKS = [('/notes/', '研究筆記'), ('/for-hr/', '給人資・教育訓練')]
HOME_NOTES = [4, 2, 1]   # 首頁列哪三篇（之後改成最新三篇）
NOTES = {a['no']: a for a in json.loads((HERE / 'data' / 'notes.json').read_text(encoding='utf-8')) if not a.get('draft')}

CSS = '''
/* top:css */
.toplinks{margin-left:auto;display:flex;gap:6px;align-items:center}
.toplinks a{font-size:14px;font-weight:700;color:var(--navy-text,var(--navy));text-decoration:none;padding:6px 10px;border-radius:999px}
.toplinks a:hover{background:var(--sky)}
.toplinks a[aria-current]{background:var(--navy);color:var(--navy-fg,#fff)}
.toplinks a:focus-visible{outline:3px solid var(--orange);outline-offset:2px}
.home-notes{display:grid;gap:8px;margin:10px 0 0}
.home-notes a{display:grid;grid-template-columns:34px 1fr;gap:10px;align-items:baseline;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:11px 14px;text-decoration:none;color:inherit}
.home-notes a:hover{border-color:var(--navy)}
.home-notes i{font-style:normal;font-weight:800;color:var(--orange)}
.home-notes b{color:var(--navy-text,var(--navy));font-size:15.5px;line-height:1.5}
.home-notes-more{display:inline-block;margin-top:10px;font-weight:700;font-size:14px;color:var(--orange);text-decoration:none}
@media (max-width:640px){.toplinks{order:3;flex-basis:100%;margin:0;gap:8px}.toplinks a{border:1px solid var(--line);padding:5px 12px;font-size:13.5px}}
/* /top:css */
'''
n = 0
for f in ROOT.rglob('index.html'):
    rel = '/' + f.relative_to(ROOT).as_posix()[:-len('index.html')]
    if rel.startswith('/en/') or rel.startswith('/tools/') or rel.startswith('/pdf/'): continue
    s = f.read_text(encoding='utf-8')
    if '<header class="sitehead">' not in s: continue
    s2 = re.sub(r'<!-- top:links -->.*?<!-- /top:links -->', '', s, flags=re.S)
    links = ''.join(f'<a href="{u}"' + (' aria-current="page"' if rel.startswith(u) else '') + f'>{esc(t)}</a>' for u, t in LINKS)
    s2 = re.sub(r'(<a class="lang" )', '<!-- top:links --><nav class="toplinks" aria-label="其他入口">' + links + '</nav><!-- /top:links -->' + r'\1', s2, count=1)
    if rel == '/':
        s2 = re.sub(r'<!-- top:notes -->.*?<!-- /top:notes -->\n?', '', s2, flags=re.S)
        items = ''.join(f'<a href="/notes/{NOTES[k]["slug"]}/"><i>{k:02d}</i><b>{esc(NOTES[k]["title"])}</b></a>' for k in HOME_NOTES if k in NOTES)
        block = ('<!-- top:notes --><section class="sec" id="notes"><p class="eyebrow">研究筆記</p><h2>想看依據的人，從這裡開始</h2>'
                 '<p class="sub">一篇講一項研究：它在問什麼、怎麼做、發現了什麼、能說到哪裡。</p>'
                 f'<div class="home-notes">{items}</div><a class="home-notes-more" href="/notes/">全部研究筆記 →</a></section><!-- /top:notes -->\n')
        anchor = '    <section class="sec" id="method">'
        if anchor in s2: s2 = s2.replace(anchor, '    ' + block + anchor, 1)
        s2 = re.sub(r'<!-- hr:home -->.*?<!-- /hr:home -->', '', s2, flags=re.S)
        strip = '<!-- hr:home --><a class="hr-strip" href="/for-hr/"><small>給人資與教育訓練窗口</small><b>讓主管多一種推動改變的方法</b><span>看這一頁 →</span></a><!-- /hr:home -->'
        s2 = s2.replace('<!-- /bd:home -->', '<!-- /bd:home -->' + strip, 1)
    if s2 != s: f.write_text(s2, encoding='utf-8'); n += 1
css_p = ROOT / 'assets' / 'site.css'
css = re.sub(r'\n/\* top:css \*/.*?/\* /top:css \*/\n', '', css_p.read_text(encoding='utf-8'), flags=re.S)
css_p.write_text(css.rstrip('\n') + '\n' + CSS, encoding='utf-8')
print(f'toplinks v0.1: {n} 頁更新（頁首兩個連結；首頁加研究筆記三篇與給人資橫幅）')
