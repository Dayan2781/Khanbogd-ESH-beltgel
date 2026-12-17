#!/usr/bin/env python3
"""Хичээлийн хуваарь үүсгэнэ.

  python3 tools/schedule.py

Оролт:  tools/plan.json (бүлэг, хичээлүүд), release/release.json (эхлэх огноо г.м.)
Гаралт: release/lessons.json      — хичээл бүрийн огноо ба заавар нээгдэх огноо
        source/schedule.ptx       — номын "Хичээлийн хуваарь" хавсралт
        source/ch/chNN.ptx        — бичигдээгүй бүлгийн ноорог (файл байхгүй үед л)

Эхлэх огноог солих бол release/release.json дахь start_date-г засаад
энэ скриптийг дахин ажиллуулж, номоо дахин build хийнэ.
"""
import json, os, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
plan = json.load(open(os.path.join(ROOT, 'tools/plan.json'), encoding='utf-8'))
cfg = json.load(open(os.path.join(ROOT, 'release/release.json'), encoding='utf-8'))
start = datetime.date.fromisoformat(cfg['start_date'])
days = cfg['lesson_day_offsets']   # эхлэх өдрөөс хэдэн хоногийн дараа (7 хоног бүрт)
delay = cfg['delay_days']
per_week = len(days)
WD = ['Даваа', 'Мягмар', 'Лхагва', 'Пүрэв', 'Баасан', 'Бямба', 'Ням']


def lesson_date(k):
    return start + datetime.timedelta(days=7 * (k // per_week) + days[k % per_week])


lessons, k = [], 0
for c in plan['chapters']:
    c['lesson_ids'] = []
    for title in c['lessons']:
        lid = f'L{k + 1:02d}'
        d = lesson_date(k)
        lessons.append({'id': lid, 'chapter': c['id'], 'title': title, 'week': k // per_week + 1,
                        'date': d.isoformat(), 'unlock': (d + datetime.timedelta(days=delay)).isoformat()})
        c['lesson_ids'].append(lid)
        k += 1

json.dump({'lessons': lessons}, open(os.path.join(ROOT, 'release/lessons.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)

esc = lambda s: s.replace('&', '&amp;').replace('<', '&lt;')
rows = []
for L in lessons:
    d = datetime.date.fromisoformat(L['date'])
    rows.append(f'      <row><cell>{L["week"]}</cell><cell>{L["id"][1:]}</cell><cell>{esc(L["title"])}</cell>'
                f'<cell>{L["date"]} ({WD[d.weekday()]})</cell><cell>{L["unlock"]}</cell></row>')
weeks = lessons[-1]['week']
sched = f'''<?xml version="1.0" encoding="UTF-8"?>
<!-- tools/schedule.py-аар үүсгэсэн. Гараар бүү засаарай. -->
<appendix xml:id="schedule">
  <title>Хичээлийн хуваарь</title>
  <p>Сургалт {start.isoformat()}-нд эхэлж, {weeks} долоо хоног үргэлжилнэ. Долоо хоногт {per_week} цагийн хичээл орно.
  Хичээл бүрийн гэрийн даалгаврын <term>заавар, хариу, бодолт</term> нь тухайн хичээлээс хойш {delay} хоногийн дараа нээгдэнэ.</p>
  <table xml:id="schedule-table">
    <title>Хичээл, гэрийн даалгаврын хуваарь</title>
    <tabular halign="left" top="minor" bottom="minor" left="minor" right="minor">
      <row header="yes" bottom="minor"><cell>7 хоног</cell><cell>№</cell><cell>Хичээл</cell><cell>Огноо</cell><cell>Заавар нээгдэх</cell></row>
{chr(10).join(rows)}
    </tabular>
  </table>
</appendix>
'''
open(os.path.join(ROOT, 'source/schedule.ptx'), 'w', encoding='utf-8').write(sched)

# Бичигдээгүй бүлгийн ноорог
for c in plan['chapters']:
    f = os.path.join(ROOT, 'source/ch', c['id'] + '.ptx')
    if os.path.exists(f):
        continue
    secs = []
    for lid, title in zip(c['lesson_ids'], c['lessons']):
        L = next(x for x in lessons if x['id'] == lid)
        secs.append(f'''  <section xml:id="{lid}">
    <title>{esc(title)}</title>
    <p><em>Бэлтгэгдэж байна.</em> Хичээл орох огноо: {L["date"]}.
    Бодлогын эх сурвалж: <url href="https://integral.mn/problems/topics/{c["integral_topic"]}">integral.mn бодлогын сан</url>.</p>
  </section>''')
    open(f, 'w', encoding='utf-8').write(f'''<?xml version="1.0" encoding="UTF-8"?>
<chapter xml:id="{c["id"]}">
  <title>{esc(c["title"])}</title>
{chr(10).join(secs)}
</chapter>
''')

print(f'{len(lessons)} хичээл, {weeks} долоо хоног: {lessons[0]["date"]} .. {lessons[-1]["date"]}')
