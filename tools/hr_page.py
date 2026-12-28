# hr_page.py v0.1 (2026-12-14) — /for-hr/「給人資與培訓窗口」（HR／L&D／派課管顧看的入口頁）
# 用法：python3 tools/hr_page.py <站台根目錄>   可重跑。順序：hr_page.py → wayfinding_patch.py（補選單與麵包屑）→ hr_page.py <根目錄> --strip-only（wayfinding 會重產 /courses/，橫幅要重貼）。
# 規矩（George 1213–1214，見專案文件「定案_給HR與LD的訊息_v0.3」）：
#   - 能力名稱「行為設計力」；一句話「先不急著說服，讓你想要的行為更容易發生。」；給 HR 的一句「讓主管多一種推動改變的方法。」
#   - 對應的管理職能寫「領導力」；「影響力」不當歸類名；主管推動的事用「改變」，「變革」只講公司層級的專案。
#   - 不寫「不靠說服」「不只會說服」這類話；不暗示別的課不夠；用「改法」不用「介入／解方」。
#   - 成效寫成怎麼確認，不寫成承諾。不寫「看有沒有用」。
#   - 這一頁不進四步主選單（給老闆與主管看的主線維持痛點切入）；入口在「選一個開始」頁的一條橫幅。
import sys, re, html, pathlib
ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.').resolve()
SITE = 'https://propelaigrowth.com'
URL = '/for-hr/'
MAIL = 'george.chen@propelaigrowth.com'
def rd(p): return (ROOT / p).read_text(encoding='utf-8')
def wr(p, s):
    f = ROOT / p; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(s, encoding='utf-8')
def esc(s): return html.escape(s, quote=True)

TITLE = '讓主管多一種推動改變的方法'
PILL = '給人資與教育訓練窗口'
DESC = '給人資、教育訓練與人才發展（HR／L&D）窗口：行為設計力對應主管管理職能裡的領導力，讓主管多一種推動改變的方法。半天課、全天課與全天工作坊怎麼排進年度訓練計畫，課後怎麼確認成效。'
ONE = '先不急著說服，讓你想要的行為更容易發生。'

FACTS = [
    ('能力名稱', '行為設計力'),
    ('對應的管理職能', '領導力（主管管理職能）、影響力；也對得上：跨部門協作、問題分析與解決'),
    ('用在哪些情境', '業務推進、跨部門協作、制度落實、AI 導入；公司在推變革、數位轉型的時候也用得上'),
    ('跟已有的領導力課程', '互補。原本的做法有它的價值；三種情況值得換一個角度：同樣的方法大家都在用，很難拉開差距；太花主管的時間；資源不能再加。'),
    ('方法基礎', '行為經濟學 × 行為設計 × AI'),
]
ACTS = [
    ('把「推不動」說成一個看得見的動作', '誰、在什麼時候、少做了哪一步。'),
    ('找出卡在哪', '他想不想、做起來順不順手、該做的那一刻有沒有被提醒。'),
    ('改一處', '一個步驟、一個選項或一句提醒，先改最小的那一個。'),
    ('小範圍試行，用數據確認成效', '事前講好看哪個數字、跟誰比。'),
]
# (形式, 網址, 時數, 適合誰, 帶走什麼)
FORMS = [
    ('59 分鐘試駕', '/trial/', '59 分鐘', '想先確認這個方法合不合用的主管與教育訓練窗口', '拿一個決定實際上一次。NT$ 8,900'),
    ('半天課', '/half-day/', '3.5 小時，六個決定', '老闆、主管，加上實際做那個決定的人', '每個決定親手做一次，帶走一段 AI 提示詞與一本講義'),
    ('全天課', '/half-day/', '6 小時，十二個決定', '同上；兩個部門痛點不同時，可各選一個痛點、各練六個決定', '同上，十二個決定'),
    ('全天工作坊', '/workshop/', '6 小時', '能拍板的人，加上要動手的 3–5 位；每場上限 16 人', '帶一個自己的痛點來，當場拍板一個小試驗'),
]
CHECK = [
    ('課堂上', '每個決定，主管都做一次判斷。工作坊每組填一張小試驗卡：試什麼、找誰試、試多久、看哪個數字、誰負責、哪一天回來看。'),
    ('回去之後', '小試驗有沒有照卡上寫的開始做、開始記。'),
    ('目標行為', '事前講好的那個數字，跟改之前比。觀察多久，看那個行為多常發生；常發生的行為，一到兩週先看一次。'),
]

CSS = '''
/* hr:css */
.hr-one{border-left:4px solid var(--orange);background:var(--card);border-radius:0 12px 12px 0;padding:14px 18px;margin:0 0 22px;font-size:19px;font-weight:800;color:var(--navy-text,var(--navy));line-height:1.5}
.hr-facts{display:grid;gap:0;margin:0 0 20px;padding:0;list-style:none;border:1px solid var(--line);border-radius:12px;overflow:hidden;background:var(--card)}
.hr-facts li{display:grid;grid-template-columns:9em 1fr;gap:12px;padding:11px 14px;border-top:1px solid var(--line)}
.hr-facts li:first-child{border-top:0}
.hr-facts b{color:var(--navy-text,var(--navy))}
.hr-tbl{width:100%;border-collapse:collapse;margin:0 0 8px;font-size:14.5px;background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden}
.hr-tbl th{background:var(--navy);color:var(--navy-fg,#fff);text-align:left;padding:9px 12px;font-size:13px}
.hr-tbl td{padding:10px 12px;border-top:1px solid var(--line);vertical-align:top;line-height:1.6}
.hr-tbl td:first-child{font-weight:700;white-space:nowrap}.hr-tbl td:nth-child(2){white-space:nowrap}
.pg-hr .cards{grid-template-columns:repeat(2,1fr)}.pg-hr h1{text-wrap:balance}.hr-tbl td a{color:var(--navy-text,var(--navy))}
.hr-strip{display:flex;flex-wrap:wrap;gap:4px 12px;align-items:baseline;margin:12px 0 0;padding:13px 18px;border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:10px;background:var(--card);text-decoration:none;color:var(--navy-text,var(--navy))}
.hr-strip:hover{border-color:var(--orange);border-left-color:var(--orange)}
.hr-strip small{font-size:12.5px;font-weight:700;color:var(--mute)}
.hr-strip b{font-size:16.5px}.hr-strip span{margin-left:auto;color:var(--orange);font-weight:700;font-size:13px}
@media (max-width:640px){.hr-facts li{grid-template-columns:1fr;gap:2px}.hr-tbl thead{display:none}.hr-tbl td{display:block;border-top:0;padding:2px 12px}.hr-tbl tr{display:block;border-top:1px solid var(--line);padding:8px 0}.hr-tbl td:first-child,.hr-tbl td:nth-child(2){white-space:normal}.pg-hr .cards{grid-template-columns:1fr}}
/* /hr:css */
'''

facts = ''.join(f'<li><b>{esc(k)}</b><span>{esc(v)}</span></li>' for k, v in FACTS)
acts = ''.join(f'<div class="card"><div class="n">{i}</div><h3>{esc(t)}</h3><p>{esc(d)}</p></div>' for i, (t, d) in enumerate(ACTS, 1))
rows = ''.join(f'<tr><td><a href="{u}">{esc(n)}</a></td><td>{esc(h)}</td><td>{esc(w)}</td><td>{esc(g)}</td></tr>' for n, u, h, w, g in FORMS)
check = ''.join(f'<li><b>{esc(k)}</b><span>{esc(v)}</span></li>' for k, v in CHECK)

body = f'''    <span class="pill">{esc(PILL)}</span>
    <h1>{esc(TITLE)}</h1>
    <p class="lead">課辦了，主管也上了，回到位子上卻沒有用出來。主管那邊也一樣：講了很多次，同仁還是「帶不動」「講不通」。這是同一件事：你想要的行為，沒有發生。</p>
    <p class="lead">說服、職權、獎勵都有它的價值。行為設計力讓主管多一種方法：找出行為卡住的地方，調整那一刻的環境，例如少一個步驟，或把提醒放到要做的那一刻。先小範圍試行，用數據確認成效，有效再擴大。</p>
    <p class="hr-one">{esc(ONE)}</p>
    <h2>這門課培養哪一種能力</h2>
    <ul class="hr-facts">{facts}</ul>
    <h2>上完之後，主管學會四件事</h2>
    <div class="cards">{acts}</div>
    <p class="note">過程中用 AI 幫忙找卡點、出改法，判斷留給主管自己。</p>
    <h2>可以怎麼排進年度訓練計畫</h2>
    <table class="hr-tbl"><thead><tr><th>形式</th><th>時數</th><th>適合誰</th><th>帶走什麼</th></tr></thead><tbody>{rows}</tbody></table>
    <p class="note">都到你公司上。半天課與全天課的題目，由我們依你們的痛點挑，回一張清單給你們確認；可以跨模組。費用、折抵與滿意保證，見各課程的課前說明。</p>
    <h2>課後怎麼確認成效</h2>
    <ul class="hr-facts">{check}</ul>
    <p class="note">我們不保證成效數字，每家公司都要用自己的數字驗證。</p>
    <h2>誰來上</h2>
    <div class="who"><img class="av" src="/assets/george.jpg" alt="George Chen" width="56" height="56"><div><h3>George Chen 陳朝智｜創辦人・行為設計師，親自授課</h3><p>芝加哥大學 Booth 商學院 MBA（With Honors，前 20% 畢業），曾受教於「行為經濟學之父」、2017 諾貝爾經濟學獎得主 Richard Thaler；歷任美商甲骨文（Oracle）亞太區人力資源產品線行銷總監、香港／台灣區行銷總監；歐洲知名的消費者心理學顧問公司 MINDWORX 的 SURF™ Method 授權講師與教練。</p></div></div>
    <p class="note">需要正式的講師簡歷與課程簡章（內訓審核、核銷或標案附件用），來信 <a href="mailto:{MAIL}">{MAIL}</a> 索取。SURF™ 是 MINDWORX 的方法；Propel AI 的課程與工作坊是我們自己設計的架構。</p>
    <div class="cta"><a class="btn primary" href="/contact/">留下一件主管推不動的事，我們回信</a><a class="btn secondary" href="/courses/">看四種開始的方式</a></div>
    <div class="nav"><a href="/courses/" class="prev">← 選一個開始</a><a href="/contact/">聊一聊 →</a></div>'''

tpl = rd('about/index.html')
tpl = re.sub(r'<!-- aeo:ld -->.*?<!-- /aeo:ld -->\n?', '', tpl, flags=re.S)
tpl = re.sub(r'<!-- wf:top -->.*?<!-- /wf:top -->\n?', '', tpl, flags=re.S)
tpl = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">', '', tpl)
head, rest = tpl[:tpl.index('<main>') + 6], tpl[tpl.index('</main>'):]
h = re.sub(r'<title>.*?</title>', f'<title>{esc(PILL)}：{esc(TITLE)}｜Propel AI 啓進智能決策</title>', head)
h = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + esc(DESC), h)
h = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + esc(TITLE) + '｜Propel AI', h)
h = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + esc(DESC), h)
h = h.replace(f'{SITE}/about/', SITE + URL).replace('class="pg-about"', 'class="pg-hr"').replace(' aria-current="page"', '')
STRIP_ONLY = '--strip-only' in sys.argv
if not STRIP_ONLY: wr('for-hr/index.html', h + '\n' + body + '\n' + rest)

# 入口：「選一個開始」頁，接在「大決定之前」那條橫幅後面
p = 'courses/index.html'
s = re.sub(r'<!-- hr:strip -->.*?<!-- /hr:strip -->', '', rd(p), flags=re.S)
strip = f'<!-- hr:strip --><a class="hr-strip" href="{URL}"><small>{esc(PILL)}</small><b>{esc(TITLE)}</b><span>看這一頁 →</span></a><!-- /hr:strip -->'
if '<!-- /bd:home -->' in s: s = s.replace('<!-- /bd:home -->', '<!-- /bd:home -->' + strip, 1)
wr(p, s)

css = re.sub(r'\n/\* hr:css \*/.*?/\* /hr:css \*/\n', '', rd('assets/site.css'), flags=re.S)
wr('assets/site.css', css.rstrip('\n') + '\n' + CSS)
sm = rd('sitemap.xml')
if SITE + URL not in sm: sm = sm.replace('</urlset>', f'  <url><loc>{SITE}{URL}</loc></url>\n</urlset>')
wr('sitemap.xml', sm)
print('hr_page v0.1: /for-hr/ 已產生；courses 頁加一條橫幅')
