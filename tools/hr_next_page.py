# hr_next_page.py v0.1 (2026-12-14) — /for-hr/next/「看完一頁說明之後」：給掃了紙本 QR 的人資與教育訓練窗口
# 用法：python3 tools/hr_next_page.py <站台根目錄>   可重跑。順序：hr_page.py → hr_next_page.py → wayfinding_patch.py → hr_page.py <根目錄> --strip-only → toplinks_patch.py
# 為什麼有這一頁（George 1214 14:30）：紙本 QR 原本連 /for-hr/，上半段跟紙本幾乎一樣，掃的人會覺得多做一個動作卻看到同樣的東西。
# 規矩：
#   - 這一頁只放紙本上沒有的：一段可以轉給主管的話、常被問到的七題、研究依據、怎麼開始。紙本講過的（能力名稱、四件事、形式與時數）不重複。
#   - 不進選單、不進 sitemap、noindex，站內任何一頁都不連到它。唯一的入口是紙本 QR。
#   - 六題的答案都出自課前說明頁（/half-day/prep/、/workshop/prep/），不新增服務或承諾。課後陪跑不含在課程裡。
#   - 價格照「半公開」：只寫試駕價，其他指到課前說明。
#   - 信箱要寫出來並附複製鈕（有些公司的信箱設定不支援 mailto）。不放預約工具。
#   - 手機版收掉頁首的四步選單（掃 QR 的人多半用手機，第一個畫面要直接看到標題與那段話）；頁尾多一個「看看官網其他地方」連到網站地圖。桌機版不變。
#   - 影片、示範報告做好後加在「依據」後面；沒做好之前不放空格。
import sys, re, html, pathlib
ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.').resolve()
SITE = 'https://propelaigrowth.com'
URL = '/for-hr/next/'
MAIL = 'george.chen@propelaigrowth.com'
def rd(p): return (ROOT / p).read_text(encoding='utf-8')
def wr(p, s):
    f = ROOT / p; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(s, encoding='utf-8')
def esc(s): return html.escape(s, quote=True)

PILL = '給人資與教育訓練窗口'
TITLE = '看完那一頁，接下來用得上的'
DESC = '給看過一頁說明的人資與教育訓練窗口：一段可以轉給主管的話、常被問到的七題、研究依據，以及怎麼開始。'

TRIAL_ASK = """想跟您提一個小的嘗試。最近看到一門課，處理的是這種情況：報價送出去了，客戶就沒有下文；AI 工具導入了，大家還是照原來的方式做事。

他們有一場 59 分鐘的試駕，到公司來，拿一個決定實際上一次，讓我們先確認方法合不合用。費用是每場新台幣 8,900 元（未稅），整場計價。

我想先找幾位主管一起上這一場，上完再決定要不要排進訓練計畫。您同意的話，我來確認時間與題目。"""

FORWARD = '''想跟您分享一門課。它處理的是這種情況：報價送出去了，客戶就沒有下文；AI 工具導入了，大家還是照原來的方式做事。

這門課教主管在說服、職權、獎勵之外，多一種方法：先找出行為卡在哪，改環境裡的一處，小範圍試行，用數據確認成效。對應的是主管管理職能裡的領導力。

形式有 59 分鐘試駕、半天課、全天課和全天工作坊，都到公司上。試駕是拿一個決定實際上一次，先確認方法合不合用。

說明在這裡：https://propelaigrowth.com/for-hr/'''

FAQ = [
    ('跟我們已經上過的領導力課程有什麼不同？', '原本的做法有它的價值，這門課是換一個角度看同一件事。三種情況值得試這個角度：<br>・同樣的方法大家都在用，要拉開差距只能做得比別人更好，這比較辛苦。<br>・做起來太花主管的時間和心力。<br>・現在沒有預算或人手再推一次。<br>這時候不妨從環境下手，花費通常比較低。原來的做法照常進行，兩邊不衝突。'),
    ('一場可以多少人？', '半天課、全天課以講師照顧得到每一桌為準，超過 30 人請先跟我們談。全天工作坊每場上限 16 人，因為五站都是桌邊討論。'),
    ('不同部門可以一起上嗎？', '可以。題目有對客人的，也有對員工的，半天課可以跨痛點挑。兩個部門的痛點差很多時，全天課可以選兩個痛點，各練六個決定。'),
    ('學員要先懂行為經濟學或 AI 嗎？', '都不需要。提示詞是一段文字，貼進任何 AI 就能用，手機也行。不用帶電腦。'),
    ('題目誰來挑？', '你們說痛點，一兩句話就好。我們挑題目、排順序，回一張題目清單，每一項附一句為什麼挑它。你們確認之後，我們才照清單準備教材。'),
    ('課後有沒有輔導？', '課後的諮詢與陪跑不包含在課程裡，需要的話另外談。學員帶走講義和每個決定的 AI 提示詞，回座位就能用；工作坊帶走五站的表單和填好的小試驗卡；下一個題目可以自己再走一次。'),
    ('費用怎麼算？', '整場計價，不是每人。59 分鐘試駕 NT$ 8,900／場（未稅）。半天課、全天課與全天工作坊的費用、折抵與滿意保證，寫在各課程的課前說明：<a href="/half-day/prep/">半天課・全天課</a>、<a href="/workshop/prep/">全天工作坊</a>。'),
]
# (編號, 網址, 標題, 一句話)
NOTES = [
    ('02', '/notes/ai-adoption-stuck-at-58/', '訓練辦了、公告發了，AI 工具的採用率還是停在 58%', '一家兩萬人的公司請顧問來診斷，找到的卡點是信任，不是不會用。'),
    ('03', '/notes/six-drivers-not-just-training/', '同仁沒照做的時候，訓練和溝通只是六個方向裡的兩個', '英國行為洞察團隊把組織裡影響行為的因素分成六類。'),
    ('01', '/notes/ai-as-opportunity-less-own-effort/', '把 AI 當成機會的人，自己想得比較少', '四個實驗發現：越把 AI 看成機會，越想把判斷交給它。'),
]

CSS = '''
/* hrn:css */
.hrn-fwd{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--orange);border-radius:0 12px 12px 0;padding:16px 18px 14px;margin:0 0 8px}
.hrn-fwd p{white-space:pre-line;margin:0 0 12px;font-size:15.5px;line-height:1.75}
.hrn-copy{font:inherit;font-size:13px;font-weight:700;padding:5px 14px;border-radius:999px;border:1px solid var(--line);background:var(--card);color:var(--navy-text,var(--navy));cursor:pointer}
.hrn-copy:hover{border-color:var(--orange)}
.pg-hrn details{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:0 14px;margin-top:8px}
.pg-hrn summary{cursor:pointer;font-weight:700;color:var(--navy-text,var(--navy));padding:11px 0;list-style:none;display:flex;gap:10px;align-items:baseline}
.pg-hrn summary::-webkit-details-marker{display:none}
.pg-hrn summary::before{content:"＋";color:var(--orange);font-weight:900;flex:none}
.pg-hrn details[open] summary::before{content:"－"}
.pg-hrn details p{padding-bottom:12px;font-size:15px;margin:0}
.pg-hrn h1{text-wrap:balance}.pg-hrn h2{margin-top:34px}
.hrn-start{display:grid;grid-template-columns:repeat(2,1fr);gap:12px;margin:0 0 14px}
.hrn-start div{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px}
.hrn-start b{display:block;color:var(--navy-text,var(--navy));font-size:16.5px;margin-bottom:4px}
.hrn-start p{margin:0;font-size:14.5px;line-height:1.65}.hrn-start a{color:var(--navy-text,var(--navy))}
.hrn-mail{display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 16px;margin:0 0 8px}
.hrn-mail b{color:var(--navy-text,var(--navy));font-size:16px}
.pg-hrn .home-notes small{display:block;color:var(--mute);font-size:13.5px;margin-top:2px}
.hrn-more{display:block;margin:10px 0 0;padding:12px 16px;border:1px solid var(--line);border-radius:10px;background:var(--card);text-decoration:none;color:var(--navy-text,var(--navy));font-weight:700}
.hrn-more:hover{border-color:var(--orange)}.hrn-more span{float:right;color:var(--orange);font-size:13px}
@media (max-width:640px){.hrn-start{grid-template-columns:1fr}.pg-hrn .wf-nav{display:none}}
.hrn-site{display:none}@media (max-width:640px){.hrn-site{display:block}}
/* /hrn:css */
'''
JS = '''<script>(function(){[].forEach.call(document.querySelectorAll('.hrn-copy'),function(b){var lbl=b.textContent;b.addEventListener('click',function(){var el=document.getElementById(b.getAttribute('data-from'));var t=el.textContent;var ok=function(){b.textContent='已複製';setTimeout(function(){b.textContent=lbl},2000)};var sel=function(){var r=document.createRange();r.selectNodeContents(el);var s=window.getSelection();s.removeAllRanges();s.addRange(r);try{document.execCommand('copy');ok()}catch(e){}};if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(t).then(ok,sel)}else{sel()}})})})();</script>'''

faq = ''.join(f'<details><summary>{esc(q)}</summary><p>{a}</p></details>' for q, a in FAQ)
notes = ''.join(f'<a href="{u}"><i>{n}</i><span><b>{esc(t)}</b><small>{esc(d)}</small></span></a>' for n, u, t, d in NOTES)

body = f'''    <span class="pill">{esc(PILL)}</span>
    <h1>{esc(TITLE)}</h1>
    <p class="lead">你手上那一頁講了這門課是什麼。這一頁放的是紙上沒有的：一段可以轉給主管的話、常被問到的七題、研究依據，還有怎麼開始。</p>
    <h2>一段可以直接轉給主管的話</h2>
    <div class="hrn-fwd"><p id="hrn-fwd-t">{esc(FORWARD)}</p><button type="button" class="hrn-copy" data-from="hrn-fwd-t">複製這段話</button></div>
    <p class="note">可以照自己的口氣改。貼進信件或通訊軟體都可以。</p>
    <h2>常被問到的七題</h2>
    {faq}
    <h2>依據：三篇研究筆記</h2>
    <p class="note">一篇講一項研究：它在問什麼、怎麼做、發現了什麼、能說到哪裡。</p>
    <div class="home-notes">{notes}</div>
    <a class="hrn-more" href="/notes/">全部研究筆記<span>看全部 →</span></a>
    <h2>怎麼開始</h2>
    <div class="hrn-start">
      <div><b>先談 20 到 30 分鐘</b><p>帶一件推不動的事來，我們一起把它說成一句行為：誰、在什麼時候、少做了哪一步。寫信跟我們約時間。</p></div>
      <div><b>先上一場 59 分鐘試駕</b><p>拿一個決定實際上一次，先確認方法合不合用。NT$ 8,900／場（未稅）。<a href="/trial/">看試駕怎麼進行</a></p></div>
    </div>
    <p class="note" style="margin-top:14px"><b>想先請主管同意上一場試駕？</b>這一段可以直接轉給他。</p>
    <div class="hrn-fwd"><p id="hrn-trial-t">{esc(TRIAL_ASK)}</p><button type="button" class="hrn-copy" data-from="hrn-trial-t">複製這段話</button></div>
    <div class="hrn-mail"><span>寫信到</span><b id="hrn-mail-t">{MAIL}</b><button type="button" class="hrn-copy" data-from="hrn-mail-t">複製信箱</button><a class="hrn-copy" href="mailto:{MAIL}" style="text-decoration:none">開信件程式</a></div>
    <p class="note">需要正式的講師簡歷或課程提案（內訓審核、核銷或標案附件用），來信索取。</p>
    <a class="hrn-more" href="/for-hr/">這門課的完整說明<span>給人資與教育訓練窗口 →</span></a>
    <a class="hrn-more hrn-site" href="/map/">看看官網其他地方<span>網站地圖 →</span></a>
{JS}'''

tpl = rd('about/index.html')
tpl = re.sub(r'<!-- aeo:ld -->.*?<!-- /aeo:ld -->\n?', '', tpl, flags=re.S)
tpl = re.sub(r'<!-- wf:top -->.*?<!-- /wf:top -->\n?', '', tpl, flags=re.S)
tpl = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">', '', tpl)
head, rest = tpl[:tpl.index('<main>') + 6], tpl[tpl.index('</main>'):]
h = re.sub(r'<title>.*?</title>', f'<title>{esc(TITLE)}｜{esc(PILL)}｜Propel AI 啓進智能決策</title>', head)
h = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + esc(DESC), h)
h = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + esc(TITLE) + '｜Propel AI', h)
h = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + esc(DESC), h)
h = h.replace(f'{SITE}/about/', SITE + URL).replace('class="pg-about"', 'class="pg-hrn"').replace(' aria-current="page"', '')
if 'name="robots"' not in h: h = h.replace('</title>', '</title>\n<meta name="robots" content="noindex">', 1)
wr('for-hr/next/index.html', h + '\n' + body + '\n' + rest)

# /for-hr/ 不放入口（George 1214 15:10：從官網首頁或搜尋進來的人不能看到這一頁，否則「你手上那一頁」會很奇怪）。
# 這一頁唯一的入口是紙本 QR。下面只負責把先前加過的連結清掉。
p = 'for-hr/index.html'
s = re.sub(r' *<!-- hrn:link -->.*?<!-- /hrn:link -->\n?', '', rd(p), flags=re.S)
wr(p, s)

css = re.sub(r'\n/\* hrn:css \*/.*?/\* /hrn:css \*/\n', '', rd('assets/site.css'), flags=re.S)
wr('assets/site.css', css.rstrip('\n') + '\n' + CSS)
print('hr_next_page v0.1: /for-hr/next/ 已產生；站內不放入口')
