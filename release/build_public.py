#!/usr/bin/env python3
"""Бүрэн HTML номоос нийтэд нээлттэй хувилбар гаргана.

Хичээл бүрийн гэрийн даалгаврын заавар, хариу, бодолтыг тухайн хичээлийн
unlock огноо (release/lessons.json, tools/schedule.py-аар үүсгэнэ) хүртэл нууна.

usage: python3 release/build_public.py SRC_DIR OUT_DIR [YYYY-MM-DD]
"""
import sys, os, re, json, shutil, datetime
import lxml.html as H

src, out = sys.argv[1], sys.argv[2]
here = os.path.dirname(os.path.abspath(__file__))
cfg = json.load(open(os.path.join(here, 'release.json'), encoding='utf-8'))
lessons = json.load(open(os.path.join(here, 'lessons.json'), encoding='utf-8'))['lessons']
tz = datetime.timezone(datetime.timedelta(hours=cfg.get('utc_offset_hours', 8)))
today = (datetime.date.fromisoformat(sys.argv[3]) if len(sys.argv) > 3
         else datetime.datetime.now(tz).date())
print(f'{today}: building public site')

if os.path.exists(out):
    shutil.rmtree(out)
shutil.copytree(src, out)

NOTE = ('<p class="hw-hidden-note" style="border:1px solid #c90;padding:.5em;background:#fff8e6">'
        '<em>Энэ гэрийн даалгаврын заавар, хариу, бодолт {d}-нд нээгдэнэ. '
        'Түүнээс өмнө өөрөө бодоод багшдаа шалгуулаарай.</em></p>')
CLS = lambda c: f'contains(concat(" ",normalize-space(@class)," ")," {c} ")'
hidden_ids = {}
for L in lessons:
    if datetime.date.fromisoformat(L['unlock']) <= today:
        continue
    f = os.path.join(out, L['id'] + '.html')
    if not os.path.exists(f):
        continue
    d = H.document_fromstring(open(f, encoding='utf-8').read())
    secs = d.xpath(f'//section[{CLS("exercises")}]')
    if not secs:
        continue
    k = 0
    for sec in secs:
        for sol in sec.xpath(f'.//*[{CLS("solutions")}]'):
            sol.drop_tree(); k += 1
        for art in sec.xpath('.//article[@id]'):
            hidden_ids[art.get('id')] = re.sub(r'\\\(.*?\\\)|\s+', ' ', art.text_content()).strip()
        h = sec.xpath(f'./*[{CLS("heading")}]')
        note = H.fragment_fromstring(NOTE.format(d=L['unlock']))
        (h[0].addnext(note) if h else sec.insert(0, note))
    html = H.tostring(d, encoding='unicode', doctype='<!DOCTYPE html>')
    if 'charset' not in html[:3000]:
        html = re.sub(r'(<head\b[^>]*>)', r'\1\n<meta charset="UTF-8">', html, count=1)
    open(f, 'w', encoding='utf-8').write(html)
    print(f'  {L["id"]}: {k} заавар/бодолт нуув (нээгдэх: {L["unlock"]})')

# Runestone-гүй build (debug.rs.dev): байхгүй prefix-* файлуудын холбоосыг хасна
for fn in os.listdir(out):
    if fn.endswith('.html'):
        fp = os.path.join(out, fn)
        t = open(fp, encoding='utf-8').read()
        t2 = re.sub(r'<script src="_static/prefix-[^"]*"></script>\n?|<link[^>]*href="_static/prefix-[^"]*"[^>]*>\n?', '', t)
        if t2 != t:
            open(fp, 'w', encoding='utf-8').write(t2)

# Лого: logos/ доторх зургуудыг хуудас бүрийн толгойд нэмнэ
logo_dir = os.path.join(os.path.dirname(here), 'logos')
logos = sorted(f for f in os.listdir(logo_dir) if f.lower().endswith(('.png', '.svg', '.jpg', '.jpeg', '.webp'))) if os.path.isdir(logo_dir) else []
if logos:
    os.makedirs(os.path.join(out, '_static', 'logos'), exist_ok=True)
    for f in logos:
        shutil.copy(os.path.join(logo_dir, f), os.path.join(out, '_static', 'logos', f))
    imgs = ''.join(f'<img src="_static/logos/{f}" alt="{os.path.splitext(f)[0]}" style="height:48px;width:auto">' for f in logos)
    block = ('<div class="program-logos" style="display:flex;gap:14px;align-items:center;'
             f'margin-left:auto;padding:4px 8px">{imgs}</div>')
    for fn in os.listdir(out):
        if fn.endswith('.html'):
            fp = os.path.join(out, fn)
            t = open(fp, encoding='utf-8').read()
            if 'program-logos' in t:
                continue
            t2 = re.sub(r'(<div class="ptx-banner">)', r'\1' + block, t, count=1)
            if t2 != t:
                t2 = t2.replace('<div class="ptx-banner">', '<div class="ptx-banner" style="display:flex;flex-direction:row-reverse;align-items:center">', 1)
                open(fp, 'w', encoding='utf-8').write(t2)
    print(f'  лого: {", ".join(logos)}')

# Хайлтын индекс: нуусан бодлогын зөвхөн өгүүлбэрийг үлдээнэ
idx = os.path.join(out, 'lunr-pretext-search-index.js')
if os.path.exists(idx) and hidden_ids:
    s = open(idx, encoding='utf-8').read()
    def fix(m):
        e = json.loads(m.group(0))
        if e.get('id') in hidden_ids:
            e['body'] = hidden_ids[e['id']]
        return json.dumps(e, ensure_ascii=False, indent=2)
    s = re.sub(r'\{\s*"id": "L\d\d-hw[^"]*".*?\n\}', fix, s, flags=re.S)
    open(idx, 'w', encoding='utf-8').write(s)
