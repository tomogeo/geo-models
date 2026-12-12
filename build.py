"""組裝「地理模型教室」。

執行：python3 build.py
產生兩個檔案：
- index.html      線上版（GitHub Pages 首頁），模型從 models/<id>.html 載入
- geo-models.html 離線單檔版，所有模型與 three.js 都內嵌，可放隨身碟、教室沒網路也能用
"""
import glob
import html
import json
import re

VENDOR_TAG = '<script src="../vendor/three.r128.min.js"></script>'

reg = json.load(open('registry.json', encoding='utf-8'))
three = open('vendor/three.r128.min.js', encoding='utf-8').read()
QR_TAG = '<script src="vendor/qrcode.js"></script>'
qrjs = open('vendor/qrcode.js', encoding='utf-8').read()


def safe(o):
    return json.dumps(o, ensure_ascii=False).replace('</', '<\\/')


EXTERNAL_SCRIPT = re.compile(r'<script[^>]+src=["\']?(https?:)?//', re.I)
SECRET = re.compile(
    r'sk-(ant-|proj-)?[A-Za-z0-9_-]{20,}'          # Claude／OpenAI 金鑰
    r'|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_\w{30,}'  # GitHub 權杖
    r'|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{35}'     # AWS／Google 金鑰
    r'|xox[abprs]-[A-Za-z0-9-]{10,}|hooks\.slack\.com/services/\S+'
    r'|discord(app)?\.com/api/webhooks/\S+'
    r'|-----BEGIN [A-Z ]*PRIVATE KEY'
    r'|(api[_-]?key|secret|password|passwd|token)["\']?\s*[:=]\s*["\'][^"\'\s]{12,}["\']',
    re.I)

FONT_LINK = re.compile(r'<link rel="stylesheet" href="(\.\./)?vendor/fonts\.css">\n?')


def offline(page):
    # 離線版：把 vendor 的 three.js 直接內嵌；單檔讀不到字型檔，改用電腦內建字型
    page = FONT_LINK.sub('', page)
    return page.replace(VENDOR_TAG, '<script>' + three.replace('</script', '<\\/script') + '</script>')


# 資安檢查：模型不得連到外部網站，且每頁要有「不收錄＋內容安全政策」標記
for f in glob.glob('models/*.html') + ['template.html']:
    src = open(f, encoding='utf-8').read()
    if 'fonts.googleapis' in src or 'fonts.gstatic' in src:
        raise SystemExit(f'⚠ {f} 還在用 Google 字型，請改成 <link rel="stylesheet" href="../vendor/fonts.css">')
    if 'Content-Security-Policy' not in src or 'noindex' not in src:
        raise SystemExit(f'⚠ {f} 缺少資安標記（robots noindex 與 Content-Security-Policy），請照其他模型補上')
    if EXTERNAL_SCRIPT.search(src):
        raise SystemExit(f'⚠ {f} 從外部網站載入程式，請改用 vendor/ 裡的檔案')
    if f.startswith('models/') and '網站深淺色' not in src:
        raise SystemExit(f'⚠ {f} 缺少深淺色開頭程式（<meta charset> 後那段「網站深淺色」），請從其他模型複製過來')

# 資安檢查：網站是公開的，任何像金鑰、密碼、私鑰的字串都不能放進來
for f in glob.glob('models/*.html') + glob.glob('*.py') + glob.glob('*.md') + ['template.html', 'registry.json']:
    hit = SECRET.search(open(f, encoding='utf-8').read())
    if hit:
        raise SystemExit(f'⚠ {f} 裡有像金鑰或密碼的字串（{hit.group(0)[:8]}…），網站是公開的，請先拿掉再組裝')

# 字型檢查：有新字不在自帶字型裡就提醒
have = set(open('vendor/fonts/chars.txt', encoding='utf-8').read())
need = set()
for f in glob.glob('models/*.html') + ['template.html', 'registry.json']:
    need |= {c for c in html.unescape(open(f, encoding='utf-8').read()) if ord(c) > 0x7e}
missing = need - have
if missing:
    print(f'提醒：有 {len(missing)} 個字不在自帶字型裡（會用電腦內建字型顯示），可執行 python3 fonts.py 更新：', ''.join(sorted(missing))[:60])


# 一致性檢查：只提醒、不擋組裝（規則寫在 CLAUDE.md 規格一、規格二）
MODE_OLD = re.compile(r'''[>'"](講解步驟|挑戰模式|個人挑戰|上機)[<'"]|>挑戰：''')
SMALL_FONT = re.compile(r'font-size:\s*([0-9]|1[0-3])(\.\d+)?px')
notes = []
for m in reg['models']:
    i, src = m['id'], open(f"models/{m['id']}.html", encoding='utf-8').read()
    keys = re.sub(r'<[^>]+>', '', m['keys'])
    if re.search(r'步驟 ?1 ?\S+ ?→', keys) or len(keys) > 50:
        notes.append(f'{i}：快捷鍵欄只寫按鍵（{len(keys)} 字，上限 50），步驟寫在「上課建議」')
    if len(m['desc']) > 60:
        notes.append(f'{i}：首頁說明 {len(m["desc"])} 字，建議 60 字內')
    if len(m['source']) > 100:
        notes.append(f'{i}：資料來源 {len(m["source"])} 字，建議 100 字內（完整來源寫在模型裡）')
    if not 2 <= len(m['goals']) <= 4:
        notes.append(f'{i}：學習重點 {len(m["goals"])} 點，規格是 2～4 點')
    if not 3 <= len(m['steps']) <= 5:
        notes.append(f'{i}：上課建議 {len(m["steps"])} 步，規格是 3～5 步')
    page_title = re.search(r'<title>([^<]*)</title>', src).group(1)
    if page_title not in (m['title'], m['title'].split('：')[0]):
        notes.append(f'{i}：模型標題「{page_title}」和首頁「{m["title"]}」不一致')
    old = MODE_OLD.search(src)
    if old:
        name = old.group(0).strip('><\'"')
        notes.append(f'{i}：模式名稱「{name}」，統一用 講解／練習／挑戰／分組對戰')
    key_code = ''.join(src[k:k + 1500] for k in [x.start() for x in re.finditer(r"addEventListener\(['\"]keydown", src)])
    if 'ArrowRight' in key_code and not re.search(r'''['"][rR]['"]''', key_code):
        notes.append(f'{i}：有上一步／下一步，但按 R 不會重來')
    # 只算網頁文字；SVG 圖裡的字（有 fill:）會跟著圖縮放，不算
    small = sum(len(SMALL_FONT.findall(body)) for sel, body in re.findall(r'([^{}]*)\{([^{}]*)\}', src)
                if 'fill:' not in body and not sel.strip().startswith('svg'))
    if small >= 8:
        notes.append(f'{i}：有 {small} 處字級小於 14px，投影時可能看不清楚')
if notes:
    print(f'一致性提醒（{len(notes)} 項，不影響組裝）：')
    for n in notes:
        print('  ・' + n)


t = open('template.html', encoding='utf-8').read()

online = t.replace('__REGISTRY__', safe(reg)).replace('__PAYLOAD__', 'null')
open('index.html', 'w', encoding='utf-8').write(online)

payload = {m['id']: offline(open(f"models/{m['id']}.html", encoding='utf-8').read()) for m in reg['models']}
single = FONT_LINK.sub('', t).replace(QR_TAG, '<script>' + qrjs.replace('</script', '<\\/script') + '</script>').replace('__REGISTRY__', safe(reg)).replace('__PAYLOAD__', safe(payload))
open('geo-models.html', 'w', encoding='utf-8').write(single)

print('index.html', len(online.encode()), 'bytes')
print('geo-models.html', len(single.encode()), 'bytes')
