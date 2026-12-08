#!/usr/bin/env python3
"""把「送樣了，然後就沒下文」（代號 DT）從選題器 /picker/ 拿掉。

用法：python3 tools/picker_drop_sample_patch.py <根目錄>   可重跑，拿掉過就不動。

為什麼有這支：2026-12-08 George 取消送樣模組（製造業設計製造那一塊他不熟）。
選題器的來源檔（picker_standalone.html）不在 repo，所以跟 picker_order_patch.py 一樣，
直接改 /picker/index.html 裡的資料區 const D=。來源檔若重新包進來，要再跑一次這支。

拿掉的地方：
- TITLES.DT（模組本身）
- bundleItems、GROUPS 裡的 DT
- Q3「還沒成交 → 你是哪一種？」的第三個選項「製造業送樣驗證」
- Q2「還沒成交」說明裡的「、送樣沒下文」
- 業務開展組合換場景說明裡的「製造業送樣驗證的版本規劃中。」
"""
import json, pathlib, re, sys

KEY = 'DT'

def main(root):
    p = pathlib.Path(root) / 'picker' / 'index.html'
    s = p.read_text(encoding='utf-8')
    m = re.search(r'const\s+D\s*=\s*', s)
    if not m:
        sys.exit('picker_drop_sample_patch: 找不到資料區 const D=')
    D, end = json.JSONDecoder().raw_decode(s[m.end():])
    changed = []

    # 推薦方案若有用到 DT 的題目，不能直接拿掉，先停下來給人看
    for name, pl in D.get('PLANS', {}).items():
        for o in pl.get('options', []):
            if any(i == KEY for i, _ in o.get('items', [])):
                sys.exit(f'picker_drop_sample_patch: 推薦方案「{name}」有用到 {KEY} 的題目，請先人工處理')
    if KEY in D.get('THEME_PLANS', {}):
        del D['THEME_PLANS'][KEY]; changed.append('THEME_PLANS')
    for k, v in list(D.get('DIRECT', {}).items()):
        if v == KEY:
            sys.exit(f'picker_drop_sample_patch: DIRECT {k} 直接指到 {KEY}，請先人工處理')

    if KEY in D['TITLES']:
        del D['TITLES'][KEY]; changed.append('TITLES')
    for name, ids in D.get('bundleItems', {}).items():
        if KEY in ids:
            D['bundleItems'][name] = [i for i in ids if i != KEY]; changed.append('bundleItems')
    for g in D.get('GROUPS', []):
        if KEY in g[1]:
            g[1] = [i for i in g[1] if i != KEY]; changed.append('GROUPS')
    for key, q3 in D.get('Q3', {}).items():
        opts = q3.get('opts', [])
        keep = [o for o in opts if o.get('to') != KEY]
        if len(keep) != len(opts):
            if len(keep) < 2:
                sys.exit(f'picker_drop_sample_patch: Q3 {key} 拿掉後剩不到兩個選項，請先人工處理')
            q3['opts'] = keep; changed.append('Q3')
    for grp in D.get('Q2', {}).values():
        for it in grp:
            if '、送樣沒下文' in it.get('d', ''):
                it['d'] = it['d'].replace('、送樣沒下文', ''); changed.append('Q2')
    for pl in D.get('PLANS', {}).values():
        if '製造業送樣驗證的版本規劃中。' in pl.get('swap', ''):
            pl['swap'] = pl['swap'].replace('製造業送樣驗證的版本規劃中。', ''); changed.append('PLANS.swap')

    left = json.dumps(D, ensure_ascii=False)
    if '送樣' in left or f'"{KEY}"' in left:
        sys.exit('picker_drop_sample_patch: 還有地方提到送樣或 DT，請人工看一下')
    if changed:
        s = s[:m.end()] + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + s[m.end() + end:]
        p.write_text(s, encoding='utf-8')
    print('picker_drop_sample_patch:', ('拿掉了 ' + '、'.join(dict.fromkeys(changed))) if changed else '已經沒有送樣，沒有變動')

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.')
