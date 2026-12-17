# ЭЕШ математик: алгебр ба геометр — Ханбогд, 2027 оны намар

Ханбогд сумын 12-р ангийн ЭЕШ-ийн бэлтгэлийн хичээлийн ном (PreTeXt).
12 долоо хоног × 3 цаг = 36 хичээл. Хичээл бүр: онол, санаа бүр дээр 2 жишээ,
8 бодлоготой гэрийн даалгавар (4 тест, 2 дунд, 2 хүнд). Бодлогууд голдуу
[integral.mn бодлогын сангаас](https://integral.mn/problems) (дугаарыг нь бичсэн).

## Хуваарь ба заавар нээгдэх
- `release/release.json` — эхний хичээлийн өдөр (`start_date`), 7 хоног бүрийн хичээлийн
  өдрүүд эхлэх өдрөөс хэдэн хоногийн дараа орох (`lesson_day_offsets`; [0,2,5] = Лх, Ба, Да),
  заавар нээгдэх хоног (`delay_days` = 14).
- Одоогийн хуваарь: 2027-09-29 (Лхагва) – 2027-12-20 (Даваа), 36 хичээл.
- `tools/plan.json` — бүлэг, хичээлийн жагсаалт.
- `python3 tools/schedule.py` — `release/lessons.json`, `source/schedule.ptx`
  (номын хавсралт дахь хуваарь), бичигдээгүй бүлгийн ноорог үүсгэнэ.
- GitHub Actions (`.github/workflows/pages.yml`) өдөр бүр номоо дахин build хийж,
  нээгдэх огноо нь болоогүй хичээлийн заавар, хариу, бодолтыг хасаад Pages-д нийтэлнэ
  (`release/build_public.py`).

**Нэг удаагийн тохиргоо:** Settings → Pages → Source: **GitHub Actions**.

## Локал build
```
pip install -r requirements.txt
python3 tools/schedule.py
pretext build web-offline    # output/web-offline (CI үүнийг ашиглана)
pretext build web-offline    # runestone.academy руу хандахгүй хувилбар
python3 release/build_public.py output/web _public 2027-01-05   # тухайн өдрийн байдлаар
```

## Бүтэц
- `source/main.ptx`, `source/docinfo.ptx` (монгол нэршил: Бүлэг, Хичээл, Заавар, Хариу, Бодолт)
- `source/ch/chNN.ptx` — бүлэг бүр; хичээл = `<section xml:id="LNN">`,
  гэрийн даалгавар = `<exercises xml:id="LNN-hw">`.

Анхааруулга: репо public тул эх файлд (`source/`) заавар, бодолт харагдана.
Нийтлэгдсэн вэб хувилбарт л хугацаанаас нь өмнө нуугдана.
