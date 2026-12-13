# v0.9 (2026-12-13 16:20；George：到達頁第一次來的人不知道 The Hidden YES 是什麼 → 作者卡加書封與一句說明、導言改「書裡…」；
#   第四個時刻的主詞跟前三個不一致 → 「想再給一次折扣」改「忍不住想再給一次折扣」（待 George 定）)
# v0.8 (2026-12-13；Kit 帳號開好、免費方案；三張表單編號接上：01 官網 10326073、02 LinkedIn 10326078、03 Meta 10326079（Meta 到達頁一月再加）；欄位名 email_address)
# v0.7 (2026-12-09 16:30；Matt 回信同意使用，要求拿掉客戶公司名稱：到達頁作者卡改成只寫產業；封面縮圖換成 v0.8)
# subscribe_page.py v0.5 (2026-12-09 01:19；George：兩份 PDF 不放官網、不給直接下載，一定要訂閱才寄；
#   Hidden YES 到達頁把作者與 MINDWORX 放最上面，寫出為什麼值得收；自家版也要寫出內容；不寫頁數)
# v0.4 (2026-12-09；George 核：訂閱頁提贈品、廣告到達頁 /subscribe/hidden-yes/、成功頁放下載、大標斷行、
#   「寫給誰」加數位轉型／AI 導入、流程與 SOP、教育訓練；隱私說明用途拿掉「課程、活動訊息」改成「電子報裡有時會提到」)
# v0.3 (2026-12-05；George 12/04 晚定：平台用 Kit、訂閱文案極簡、隱私說明用短版（照個資法第 8 條六項）、訂閱框下保留「隱私說明」連結)
# v0.2 (2026-12-04；George 12/03 定：Email 電子報當主要訂閱入口、單向溝通；12/04 00:00 定：不寫死雙週，寫「不定期」)
# 產生 /subscribe/（訂閱頁，送自家版）、/subscribe/hidden-yes/（LinkedIn 廣告到達頁，送 Hidden YES 版，noindex）、
# 兩個入口各自的 thanks 頁、/privacy/（隱私說明），
# 並在每篇文章、文章索引、每一題常見卡點的頁尾加一個訂閱區塊；頁尾連結加「訂閱電子報」「隱私說明」。
# 用法：python3 tools/subscribe_page.py <站台根目錄>   可重跑。
# 順序：pain_pages → nav_patch → articles → calc_page → … → ai_page → subscribe_page → wayfinding → en_patch。
# 規矩：
#   - 只收 Email 一格（少一格就多一個人填完）。不問姓名、公司、職稱。
#   - 文案不承諾成效、不寫「免費」當賣點、不自稱顧問／講師、不稱讀者「中小企業」。
#   - 按鈕用深藍，不用橘（橘留給各頁原本的主要按鈕；George 1118 橘色減量）。
#   - 寄信平台還沒定（George 12/04 跟唐學長談完才定）。FORM_ACTION 空著時表單不會送出、頁面標「預覽」，不可上線。
#   - 一個入口一張 Kit 表單（FORMS）：own＝01 官網｜自家版；hy_li＝02 LinkedIn 廣告｜Hidden YES。Meta 那一張一月再加。
#   - 平台定了之後要改三處：FORMS、FORM_FIELD、PLATFORM_NAME（隱私說明會印出來）；雙重確認信有開的話 DOUBLE_OPTIN=True。
#   - 每個入口帶不同的 src（article／q／page／quiz／li／boost…），訂閱後才分得出人從哪裡來。src 不含個人資料。
#   - /en/ 不動（電子報只有中文）。
import sys, re, html, pathlib
ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.').resolve()
SITE = 'https://propelaigrowth.com'
def rd(p): return (ROOT / p).read_text(encoding='utf-8')
def wr(p, s):
    f = ROOT / p; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(s, encoding='utf-8')
def esc(s): return html.escape(s, quote=True)

# ── 平台設定（定了再填）──
FORMS = {'own': 'https://app.kit.com/forms/10326073/subscriptions',      # 01 官網｜自家版
         'hy_li': 'https://app.kit.com/forms/10326078/subscriptions'}   # 02 LinkedIn 廣告｜Hidden YES（03 Meta＝10326079，到達頁一月再加）
FORM_FIELD = 'email_address'      # Kit 表單的 Email 欄位名稱
PLATFORM_NAME = 'Kit'     # 資料存放地等帳號開好再確認，先寫「境外」
DOUBLE_OPTIN = False
PREVIEW = not all(FORMS.values())

# ── 兩份贈品（George 12/09 手機看過，核可：Hidden YES v0.7、自家版 v0.5）──
GIFTS = {
    # 不放 file：PDF 只附在 Kit 的訂閱信裡，官網上沒有下載網址（George 12/09）。不寫頁數（George 12/09）。
    'own': dict(title='客戶為什麼不往下談？', sub='B2B 業務常卡住的四個時刻', cover='/assets/gifts/four-moments-cover.jpg',
                pitch='提案送出去沒下文、客戶說「我再想想」、報價只被比價格、忍不住想再給一次折扣。B2B 業務最常卡住的四個時刻，每一個先改一處；附一張對照卡和「這週只改一處」工作單。不到十分鐘讀完。'),
    'hy': dict(title='客戶有興趣，為什麼最後沒有買？', sub='《The Hidden YES》重點整理', cover='/assets/gifts/hidden-yes-cover.jpg',
               pitch='作者提供內容，Propel AI 編譯成繁體中文，每一段加一則台灣 B2B 的用法。十分鐘左右讀完。'),
}

# ── 文案（George 核過才上線；名稱待他定）──
NAME = '「卡在哪一步」電子報'
H1 = '一封信講一件事：推不動的事，為什麼卡住'
H1_HTML = '<span class="nb">一封信講一件事：</span><span class="nb">推不動的事，為什麼卡住</span>'   # 手機上只在冒號後斷行
LEAD = '報價後沒下文、SOP 沒人照做、AI 工具買了沒人用。每一封挑一件，用研究講清楚它卡在哪一步，再給一個可以先試的小改法。'
THREE = [('一件事', '工作上常見的「推不動」，一封只講一件。'),
         ('一個原因', '一則研究或公開案例，用白話講，附出處。'),
         ('一個小改法', '不加預算，先改環境裡的一個小地方。')]
PROMISE = '不定期寄出，隨時可退訂。'
BLOCK_TITLE = '一封信講一件事：推不動的事，為什麼卡住'
BLOCK_GIFT = '訂閱就寄給你〈客戶為什麼不往下談？〉：提案沒下文、「我再想想」、只比價格、忍不住想再給折扣，四個時刻各先改一處。'
WHO_LEAD = '手上有一件事，講了好幾次還是推不動的人：'
WHO = ['帶業務、行銷團隊的人', '推動數位轉型、AI 導入的人', '訂流程、管 SOP 的人', '負責教育訓練、人資的人', '帶團隊的主管']
SAMPLES = [('/articles/let-me-think-about-it/', '報價完，客戶那句「我再想想」，等於再見嗎？'),
           ('/articles/how-many-options-on-a-quote/', '報價單上，該放幾個方案？'),
           ('/articles/sop-nobody-opens/', 'SOP 寫滿一整本，現場沒人翻')]

CSS = '''
/* sub:css */
.subbox{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:12px;padding:14px 16px;margin:0 0 22px}
.subbox b{display:block;color:var(--navy-text,var(--navy));font-size:16px;line-height:1.45;margin:0 0 10px}
.subbox p{margin:4px 0 10px;color:var(--mute);font-size:14.5px}
.subform{display:grid;grid-template-columns:1fr auto;gap:8px}
.subform input[type=email]{width:100%;min-width:0;border:1px solid var(--line);border-radius:10px;padding:11px 12px;font:inherit;font-size:16px;background:#fff;color:#1C2B36}
.subform input[type=email]:focus{outline:2px solid var(--navy);border-color:var(--navy)}
.subform button{font:inherit;font-weight:700;font-size:16px;border:0;border-radius:10px;padding:11px 22px;background:var(--navy);color:#fff;cursor:pointer}
.subform button:focus{outline:3px solid var(--orange);outline-offset:2px}
.subform .hp{position:absolute;left:-9999px}
.subnote{font-size:12.5px;color:var(--mute);margin:8px 0 0}
.subnote a{color:inherit}
.sub3{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:16px 0 18px}
.sub3 div{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 14px}
.sub3 i{font-style:normal;display:block;font-size:12px;font-weight:700;letter-spacing:.08em;color:var(--mute)}
.sub3 b{display:block;font-size:16px;color:var(--navy-text,var(--navy));margin:2px 0 4px}
.sub3 span{font-size:14px;color:var(--fg)}
.nb{display:inline-block}
.pg-landing .wf-nav{display:none}   /* 廣告到達頁不放四步選單：訂閱框往上、少一個分心的地方（George 12/09） */
.subgift{display:grid;grid-template-columns:78px 1fr;gap:14px;align-items:center;margin:0 0 12px}
.subgift img{width:78px;height:auto;display:block;border:1px solid var(--line);border-radius:6px;box-shadow:0 2px 8px rgba(0,48,84,.14)}
.subgift i{font-style:normal;display:block;font-size:12px;font-weight:700;letter-spacing:.08em;color:var(--mute)}
.subgift b{display:block;font-size:17px;line-height:1.4;color:var(--navy-text,var(--navy));margin:2px 0}
.subgift span{font-size:14px;line-height:1.6;color:var(--fg);display:block}
.subgift{align-items:start}
.subauthor{display:grid;grid-template-columns:76px 1fr;gap:14px;align-items:center;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 14px;margin:0 0 14px}
.subauthor img{width:76px;height:76px;border-radius:50%;object-fit:cover;display:block}
.subauthor b{display:block;font-size:17px;color:var(--navy-text,var(--navy))}
.subauthor b small{font-size:13.5px;font-weight:700;color:var(--mute);margin-left:6px;white-space:nowrap}
.subauthor span{display:block;font-size:14.5px;line-height:1.6;color:var(--fg)}
.subcard{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 14px;margin:0 0 14px}
.subcard .subauthor{border:0;padding:0;margin:0;background:none}
.subbook{display:grid;grid-template-columns:76px 1fr;gap:14px;align-items:center;border-top:1px solid var(--line);margin-top:12px;padding-top:12px}
.subbook img{width:58px;height:auto;display:block;margin:0 auto}
.subbook b{display:block;font-size:17px;color:var(--navy-text,var(--navy))}
.subbook span{display:block;font-size:14.5px;line-height:1.6;color:var(--fg)}
.subproof{list-style:none;padding:0;margin:0 0 6px}
.subproof li{display:grid;grid-template-columns:128px 1fr;gap:10px;align-items:center;padding:8px 0;border-top:1px solid var(--line);margin:0}
.subproof li:last-child{border-bottom:1px solid var(--line)}
.subproof b{font-size:18px;line-height:1.3;color:var(--navy-text,var(--navy));white-space:nowrap}
.subproof span{font-size:14.5px;line-height:1.55}
.subwho{display:flex;flex-wrap:wrap;gap:8px;list-style:none;padding:0;margin:8px 0 18px}
.subwho li{border:1px solid var(--line);border-radius:999px;padding:6px 12px;font-size:14.5px;background:var(--card);margin:0}
.subprev{background:var(--peach);border-radius:10px;padding:8px 12px;font-size:13px;margin:0 0 14px}
.pg-privacy main h2{font-size:17px;margin:22px 0 6px}
.pg-privacy main li{margin:0 0 4px}
@media (max-width:560px){.subform{grid-template-columns:1fr}.sub3{grid-template-columns:1fr}}
/* /sub:css */
'''

def form(src, key='own'):
    fa = FORMS.get(key, '')
    act = esc(fa) if fa else '#'
    dis = '' if fa else ' onsubmit="return false"'
    return (f'<form class="subform" action="{act}" method="post"{dis}>'
            f'<input type="email" name="{FORM_FIELD}" required autocomplete="email" inputmode="email" placeholder="你的 Email" aria-label="你的 Email">'
            f'<input type="hidden" name="src" value="{src}"><input class="hp" type="text" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">'
            f'<button type="submit">訂閱</button></form>')

def block(src):
    return ('<!-- sub:block --><div class="subbox">'
            f'<b>{esc(BLOCK_TITLE)}</b><p>{esc(BLOCK_GIFT)}</p>{form(src)}'
            f'<p class="subnote">{esc(PROMISE)}｜<a href="/privacy/">隱私說明</a></p>'
            '</div><!-- /sub:block -->')

def frame(url, cls, title, desc, body, noindex=False):
    tpl = rd('about/index.html')
    tpl = re.sub(r'<!-- aeo:ld -->.*?<!-- /aeo:ld -->\n?', '', tpl, flags=re.S)
    tpl = re.sub(r'<!-- wf:top -->.*?<!-- /wf:top -->\n?', '', tpl, flags=re.S)
    tpl = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">', '', tpl)
    head, rest = tpl[:tpl.index('<main>') + 6], tpl[tpl.index('</main>'):]
    h = re.sub(r'<title>.*?</title>', f'<title>{esc(title)}｜Propel AI 啟進智能決策</title>', head)
    h = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + esc(desc), h)
    h = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + esc(title) + '｜Propel AI', h)
    h = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + esc(desc), h)
    h = h.replace(f'{SITE}/about/', SITE + url).replace('class="pg-about"', f'class="{cls}"')
    if noindex and 'name="robots"' not in h:
        h = h.replace('<link rel="canonical"', '<meta name="robots" content="noindex">\n<link rel="canonical"', 1)
    wr(url.strip('/') + '/index.html', h + '\n' + body + '\n' + rest)

PREV = '<p class="subprev">預覽：寄信平台還沒接上，這個表單現在不會送出。</p>' if PREVIEW else ''

def gift(key, title=True):
    g = GIFTS[key]
    head = f'<i>訂閱就寄給你</i><b>{esc(g["title"])}</b>' if title else f'<i>{esc(g["sub"])}</i>'
    return (f'<div class="subgift"><img src="{g["cover"]}" alt="" width="78" height="110" loading="lazy">'
            f'<div>{head}<span>{esc(g["pitch"])}</span></div></div>')

def thanks(url, key):
    g = GIFTS[key]
    body = f'''    <span class="pill">電子報</span>
    <h1>訂閱好了</h1>
    <p><b>〈{esc(g["title"])}〉已經寄到你的信箱。</b>沒看到的話，找一下垃圾信匣或「促銷內容」分頁。</p>
    <p>為了不被歸到垃圾信，可以把 <b>george.chen@propelaigrowth.com</b> 加進你的聯絡人。電子報不定期寄出，隨時可退訂。</p>
    <h2>接著可以看</h2>
    <div class="art-next"><a href="/quiz/">兩分鐘小測驗：你那件事卡在哪一格？ →</a><a href="/q/">常見卡點：推不動的事，卡在哪 →</a><a href="/articles/">最近的文章 →</a></div>
    <div class="nav"><a href="/" class="prev">← 回首頁</a><a href="/articles/">文章 →</a></div>'''
    frame(url, 'pg-subscribe', '訂閱好了', '已訂閱 Propel AI 電子報。', body, noindex=True)

# ── /subscribe/ ──
body = f'''    <span class="pill">電子報</span>
    <h1>{H1_HTML}</h1>
    <p class="lead">{esc(LEAD)}</p>
    {PREV}<div class="subbox">{gift('own')}{form('page')}<p class="subnote">{esc(PROMISE)}｜<a href="/privacy/">隱私說明</a></p></div>
    <h2>每一封有三樣</h2>
    <div class="sub3">{''.join(f'<div><i>0{i+1}</i><b>{esc(a)}</b><span>{esc(b)}</span></div>' for i, (a, b) in enumerate(THREE))}</div>
    <h2>寫給誰</h2>
    <p>{esc(WHO_LEAD)}</p>
    <ul class="subwho">{''.join(f'<li>{esc(w)}</li>' for w in WHO)}</ul>
    <h2>先看幾篇再決定</h2>
    <div class="art-next">{''.join(f'<a href="{u}">{esc(t)} →</a>' for u, t in SAMPLES)}<a href="/articles/">全部文章 →</a></div>
    <p class="note">不想留信箱也可以：<a href="/quiz/">先做兩分鐘小測驗</a>，看你那件事卡在哪一格。</p>
    <div class="nav"><a href="/articles/" class="prev">← 文章</a><a href="/">回首頁 ⌂</a></div>'''
frame('/subscribe/', 'pg-subscribe', '訂閱電子報：一件推不動的事，為什麼卡住',
      '不定期寄出。每一封挑一件工作上推不動的事，用研究講清楚它卡在哪一步，再給一個可以先試的小改法。只收 Email，隨時可退訂。', body)

# ── thanks：兩個入口各一頁（Kit 表單的「訂閱後導到」分別填這兩個網址）──
thanks('/subscribe/thanks/', 'own')
thanks('/subscribe/hidden-yes/thanks/', 'hy')

# ── /subscribe/hidden-yes/：LinkedIn 廣告到達頁（陌生入口，送 Hidden YES 版；noindex，不進 sitemap）──
g = GIFTS['hy']
PROOF = [('3 倍', '電信公司徵才，沒多加任何福利，應徵人數變三倍'),
         ('+167%', '消除客戶的「不確定」之後，旅遊險的銷售'),
         ('5.94% → 14%', '銀行改寫電話腳本後的轉換率')]
body = f'''    <span class="pill">繁體中文重點整理</span>
    <h1><span class="nb">客戶有興趣，</span><span class="nb">為什麼最後沒有買？</span></h1>
    <div class="subcard"><div class="subauthor"><img src="/assets/gifts/matt-sucha.jpg" alt="Matt Sucha" width="76" height="76"><div><b>Matt Sucha<small>MINDWORX 創辦人</small></b><span>歐洲知名的消費者心理學顧問公司，服務過歐洲的保險、<span class="nb">銀行與電信業者。</span></span></div></div>
    <div class="subbook"><img src="/assets/gifts/hidden-yes-book.jpg" alt="《The Hidden YES》書封" width="58" height="96"><div><b>《The Hidden YES》</b><span>他寫的書，談消費者心理學怎麼<span class="nb">用在銷售上。</span></span></div></div></div>
    <p class="lead">書裡把問題反過來問：客戶多半不缺說「好」的理由，他們需要的，是少幾個說「不」的理由。</p>
    <ul class="subproof">{''.join(f'<li><b>{esc(n)}</b><span>{esc(t)}</span></li>' for n, t in PROOF)}</ul>
    <p class="note">以上是作者提到的案例，不是 Propel AI 的客戶實績。</p>
    {PREV}<div class="subbox"><b>這份重點整理，寄到你的信箱</b>{gift('hy', title=False)}{form('li', 'hy_li')}<p class="subnote">會同時訂閱 Propel AI 電子報：{esc(PROMISE)}｜<a href="/privacy/">隱私說明</a></p></div>
    <h2>裡面有什麼</h2>
    <div class="sub3"><div><i>01</i><b>四個擋住客戶的障礙</b><span>不確定、覺得費力、心理抗拒、還沒準備好。客戶不會說出口。</span></div><div><i>02</i><b>四個加強動機的做法</b><span>障礙拿掉之後才用：損失、價值、基準數字、預設。</span></div><div><i>03</i><b>SURF 四步與五分鐘檢查表</b><span>下一次跟進客戶前，帶回去用。</span></div></div>
    <div class="nav"><a href="/articles/" class="prev">← 文章</a><a href="/">回首頁 ⌂</a></div>'''
frame('/subscribe/hidden-yes/', 'pg-subscribe pg-landing', '客戶有興趣，為什麼最後沒有買？《The Hidden YES》重點整理',
      'MINDWORX 創辦人 Matt Sucha 的《The Hidden YES》繁體中文重點整理。留下 Email 寄到你的信箱，同時訂閱 Propel AI 電子報。', body, noindex=True)

# ── /privacy/ ──
plat = esc(PLATFORM_NAME) if PLATFORM_NAME else '（寄信平台名稱，定案後填入）'
body = f'''    <span class="pill">隱私說明</span>
    <h1>隱私說明</h1>
    <p class="lead">啟進智能決策有限公司（Propel AI）依個人資料保護法告知：</p>
    <ul>
      <li><b>收什麼：</b>訂閱電子報時你留的 Email（和你是從哪一頁訂閱的）；用聯絡表單時你填的姓名、Email 和內容。</li>
      <li><b>做什麼用：</b>寄送電子報（裡面有時會提到我們的課程與活動）；回覆你的來信。</li>
      <li><b>用多久：</b>到你退訂或要求刪除為止。</li>
      <li><b>在哪裡、誰經手：</b>由本公司使用。電子報透過寄信平台 {plat} 寄出，名單存放在該平台位於境外的伺服器；聯絡表單透過 Web3Forms 傳送。我們不賣、不交換名單。</li>
      <li><b>你的權利：</b>可以隨時來信要求查詢或閱覽、提供複本、補充或更正、停止使用、刪除。每封電子報最下面都有退訂連結。</li>
      <li><b>不提供會怎樣：</b>不留 Email 只是收不到電子報，不影響你看本站內容。</li>
    </ul>
    <p>本站沒有裝流量分析或廣告追蹤程式。</p>
    <p>聯絡信箱：<a href="mailto:george.chen@propelaigrowth.com">george.chen@propelaigrowth.com</a></p>
    <p class="note">最後更新：2026 年 12 月</p>
    <div class="nav"><a href="/subscribe/" class="prev">← 訂閱電子報</a><a href="/">回首頁 ⌂</a></div>'''
frame('/privacy/', 'pg-privacy', '隱私說明', 'Propel AI 官網只收訂閱電子報的 Email 與聯絡表單內容；說明用途、保存期間、經手對象與你的權利。', body)

# ── 頁尾區塊：文章、文章索引、常見卡點 ──
def strip(s): return re.sub(r'<!-- sub:block -->.*?<!-- /sub:block -->\n?', '', s, flags=re.S)
n = 0
for f in sorted((ROOT / 'articles').glob('*/index.html')):
    s = strip(f.read_text(encoding='utf-8'))
    if '<div class="art-next">' in s:
        s = s.replace('<div class="art-next">', block('article') + '\n    <div class="art-next">', 1); n += 1
    f.write_text(s, encoding='utf-8')
for f in sorted((ROOT / 'notes').glob('*/index.html')):  # 研究筆記（1214）
    s = strip(f.read_text(encoding='utf-8'))
    if '<div class="art-next">' in s:
        s = s.replace('<div class="art-next">', block('note') + '\n    <div class="art-next">', 1); n += 1
    f.write_text(s, encoding='utf-8')
for p, src in (('articles/index.html', 'articles'),):
    s = strip(rd(p)); i = s.rfind('<div class="nav">')
    wr(p, s[:i] + block(src) + '\n    ' + s[i:]); n += 1
for f in sorted((ROOT / 'q').glob('*/index.html')):
    s = strip(f.read_text(encoding='utf-8')); i = s.rfind('<div class="nav">')
    if i > 0: s = s[:i] + block('q') + '\n    ' + s[i:]; n += 1
    f.write_text(s, encoding='utf-8')

# ── 頁尾連結（中文頁）──
m = 0
for f in ROOT.rglob('index.html'):
    rel = f.relative_to(ROOT).as_posix()
    if rel.startswith('en/') or rel.startswith('tools/') or rel.startswith('pdf/'): continue
    s = f.read_text(encoding='utf-8')
    s2 = re.sub(r'<!-- sub:foot -->.*?<!-- /sub:foot -->', '', s, flags=re.S)
    s2 = s2.replace('<a href="/map/">網站地圖</a></div><!-- /aeo:foot -->',
                    '<a href="/map/">網站地圖</a><!-- sub:foot -->｜<a href="/subscribe/">訂閱電子報</a>｜<a href="/privacy/">隱私說明</a><!-- /sub:foot --></div><!-- /aeo:foot -->')
    if s2 != s: f.write_text(s2, encoding='utf-8'); m += 1

# ── CSS、sitemap ──
css = re.sub(r'\n/\* sub:css \*/.*?/\* /sub:css \*/\n', '', rd('assets/site.css'), flags=re.S)
wr('assets/site.css', css.rstrip('\n') + '\n' + CSS)
sm = rd('sitemap.xml')
for u in ('/subscribe/', '/privacy/'):
    if SITE + u not in sm: sm = sm.replace('</urlset>', f'  <url><loc>{SITE}{u}</loc></url>\n</urlset>')
wr('sitemap.xml', sm)
print(f'subscribe_page v0.9: /subscribe/、/subscribe/hidden-yes/、兩個 thanks、/privacy/ 已產生；訂閱區塊 {n} 頁；頁尾連結 {m} 頁；{"預覽（表單未接）" if PREVIEW else "表單已接"}')
