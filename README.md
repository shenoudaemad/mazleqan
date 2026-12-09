# Mazleqan · مزلقان

<div dir="rtl">

**مصر مش بتنشر أي حصر لمزلقانات السكة الحديد، فالمشروع ده بيبني الحصر من بيانات خرائط مفتوحة، وبيحلل كل مزلقان لوحده: الرؤية، والهندسة، وعدد الناس اللي بيعدّوا عليه، وهل في مزلقان تاني قريب منه.**

![شاشة البرنامج شغالة](docs/img/00_app_running.png)

`4,447 مزلقان` · `5,209 كم خط رئيسي` · `891 مزلقان على بعد 300 متر من محطة` · `182 مزلقان الرؤية عليهم أقل من اللي محتاجه سواق بسرعة 100 كم/س`

## جرّبه في 30 ثانية

```bash
git clone https://github.com/shenoudaemad/mazleqan
cd mazleqan
./run_app.sh
```

على ويندوز: `run_app.bat`. وبعد ما يفتح، روح على <http://127.0.0.1:7860>. البرنامج بيشتغل أوفلاين على البيانات المحفوظة جوه الريبو، من غير أي مفتاح ولا حساب. لو مش عايز تسطّب حاجة، فيه نسخة مضغوطة على [صفحة الإصدارات](../../releases).

## المشكلة

مصر عندها آلاف المزلقانات، وجزء كبير منها غير قانوني ومحدش عارف عدده الحقيقي. آخر رقم رسمي معلن كان 1,332 مزلقان قانوني و1,992 غير قانوني (تصريح رئيس هيئة السكك الحديدية، يوليو 2016). يعني اللي بيخطط للسلامة على السكة بيشتغل على خريطة مش موجودة.

المشروع ده بيعمل الخريطة اللي مش موجودة، وبيقول بصراحة إيه اللي البيانات المفتوحة تقدر تجيبه وإيه اللي لأ.

## ليه الأرقام موثوقة

الشبكة اتبنت من ملف مصر على OpenStreetMap (3 ديسمبر 2026)، وطلعت على بعد 1% من رقم هيئة السكك الحديدية المنشور:

| | البناء ده (من OSM) | الهيئة (تقرير UNECE، 2014) |
|---|---|---|
| طول الخط الرئيسي | 5,209 كم | 5,153 كم (80 كم رباعي + 1,466 كم مزدوج + 3,667 كم فردي) |
| نسبة الخط الفردي | — | 71% |
| المحطات والهوالات | 683 | — |
| المزلقانات | 4,447 | 1,332 قانوني + 1,992 غير قانوني (يوليو 2016) |

مطابقة الطول بنسبة 1% على شبكة بالحجم ده هي اللي بتخلي الحصر صالح كأساس وطني. وعدد المزلقانات في نفس الرتبة اللي الهيئة نفسها قالته، وإن الأغلبية غير قانونية هي الفكرة اللي المشروع كله قايم عليها.

## اللي البيانات بتقوله

- **0.85 مزلقان لكل كيلومتر** على مستوى الجمهورية. الدلتا أسخن بكتير: دمياط 2.32، المنوفية 1.86، القاهرة 1.66، الإسكندرية 1.60. والجهاز المركزي للتعبئة العامة والإحصاء سجّل 170 حادثة قطار في 2025 (نازل من 220 في 2024) وكان أسوأها في وسط وغرب الدلتا، والهندسة بتطلع نفس النمط لوحدها.
- **891 مزلقان (20%) على بعد 300 متر من محطة**، يعني في المكان اللي القطر فيه بيفرمِل وبيعدّي فيه ناس.
- **2,875 مزلقان (65%) فيه مزلقان تاني على بعد 150 متر.** مشكلة المزلقانات في مصر مش بس في الحماية: جزء كبير من الحصر مكرر وممكن يتقلّل من غير ما يتقطع طريق على حد.
- **1,185 مزلقان بيقطعوا أكتر من خط، و990 بيتقاطعوا مع السكة بزاوية أقل من 60 درجة**، يعني العربية بتقعد على القضبان وقت أطول بكتير من التقاطع العمودي.
- **182 مزلقان الرؤية عليهم أقل من اللي محتاجه سواق على 100 كم/س**، والرقم ده متسامح أصلاً لأن موديل الرؤية بيتجاهل المباني والحيطات والزرع والجسور.

## النتيجة الصادقة

الموديل اتبنى، وأوزانه اتثبّتت، وبعدين اتقرن بسجل الحوادث. من حوادث المزلقانات الستة اللي عرفنا نحدد مكانها على الخريطة، **واحد بس طلع في أسوأ 10%** (المتوقع بالصدفة 0.6).

ده ارتباط ضعيف، وده بالظبط هو الاستنتاج: وفيات المزلقانات في مصر مش بتتفسر بالهندسة ولا بحجم التعرّض. بتحصل في المكان اللي الحماية فيه ناقصة: بوابة مش مقفولة في منفلوط 2012 (51 طفل)، ومزلقان غير قانوني في الإسماعيلية 2025. ومصر مش بتنشر أنهي مزلقان فيه بوابة، ولا مين اللي بيشغّلها، ولا كام قطار بيعدّي. أي موديل يدّعي إنه يتوقع وفيات المزلقانات من بيانات مفتوحة بيبقى بيخترع أرقامه.

اللي البيانات بتدعمه هو برنامج إنشائي، والبرنامج ده هو اللي البرنامج بيعرضه: المزلقانات اللي رؤيتها أسوأ، وتعرّضها أعلى، ووقت العربية على القضبان أطول، واللي عندها جيران مكررين أكتر، مرتبة، مع بيان مدى ثبات الترتيب لو الأوزان اتغيرت.

## بيانات مصر مش بتنشرها

| الناقص | تكلفته |
|---|---|
| حصر المزلقانات (نوع البوابة، المشغّل) | محدش برّه الهيئة يعرف أنهي مزلقان من الـ 4,000+ فيه بوابة شغالة. |
| تخطيط الإشارات والبلوكات | صفر عقدة إشارة مرسومة في مصر كلها. تصادم العياط الخلفي في 8 نوفمبر 2026 (7 وفيات و125 مصاب) حصل على شبكة 71% منها فردي، والبيانات المفتوحة مش بتوريك فين الحماية الأوتوماتيكية. |
| عدد القطارات في كل قطاع | الخطر مرتب نسبياً، مش بعدد حوادث متوقعة في السنة. |
| إحداثيات الحوادث | 13 حادثة من 29 عرفنا نحطها على الخريطة، والباقي بيذكر اسم بلد بس. |

## التابات

1. **الخريطة الوطنية** — كل مزلقان ملوّن بحسب رتبته في الخطر، وفلترة بالمحافظة.
2. **ملف المزلقان** — الرؤية على طول السكة في الاتجاهين مقابل اللي محتاجه سواق على 60/80/100/120 كم/س، مع الهندسة والتعرّض.
3. **الترياج وخطة التقليل** — أول 100 مزلقان يستاهلوا نظرة، وتعرّض كل محافظة، وحساب الدمج.
4. **سجل الحوادث** — 29 حادثة من 1931 لـ 2026، والموديل بيقول إيه عن كل واحدة.
5. **الطريقة والفجوات** — كل افتراض، وإيه اللي مصر محتاجة تنشره عشان نتوصّل لنتيجة أحسن.

## إعادة بناء البيانات

```bash
python scripts/extract.py      # عقد وخطوط السكة من egypt-latest.osm.pbf
python scripts/extract2.py     # الطرق والمباني والأماكن القريبة من المزلقانات
python scripts/build.py        # مسافة الرؤية، الزاوية، عدد الخطوط، المحافظة
python scripts/model.py        # مؤشر الخطر + مونت كارلو لثبات الترتيب
python scripts/crashes.py      # سجل الحوادث ومطابقته بالمزلقانات
python scripts/summary.py      # الإجماليات الوطنية والمحافظات
```

محتاج `pyosmium` وملف مصر من Geofabrik (`egypt-latest.osm.pbf`، 179 ميجا).

## المصادر

- OpenStreetMap Egypt extract، Geofabrik، 3 ديسمبر 2026 (رخصة ODbL).
- إحصاءات شبكة الهيئة: تقرير مصر لفريق UNECE العامل للسكك الحديدية، 2014.
- أعداد المزلقانات: الوطن، 30 يوليو 2016 (1,332 قانوني / 1,992 غير قانوني)؛ المصري اليوم، 21 مايو 2016.
- الجهاز المركزي للتعبئة العامة والإحصاء، النشرة السنوية لحوادث المركبات والقطارات 2025، عن طريق الأهرام أونلاين، 1 يوليو 2026.
- سجل الحوادث: ويكيبيديا، *List of rail accidents in Egypt*، والتغطية الصحفية المذكورة فيه.
- حدود المحافظات: geoBoundaries EGY ADM1.

## اللي المشروع مش بيعمله

- مش بيقول إن مزلقان معيّن هيحصل عليه حادثة، ولا بيعطي عدد وفيات متوقع.
- مش بيعرف أنهي مزلقان فيه بوابة ولا مين بيشغّلها، لأن ده مش منشور.
- موديل الرؤية بيتجاهل المباني والزرع والجسور، فالرقم متسامح.
- مش منتج رسمي ولا تابع لهيئة السكك الحديدية، ومش بديل عنها.

</div>

---

# Mazleqan (English)

**Egypt publishes no inventory of its level crossings. This rebuilds one from open map data, and profiles every crossing for sight, geometry, exposure and redundancy.**

![The app running](docs/img/00_app_running.png)

`4,447 crossings` · `5,209 km of main line` · `891 within 300 m of a station` · `182 with less sight than a driver needs at 100 km/h`

## Try it in 30 seconds

```bash
git clone https://github.com/shenoudaemad/mazleqan
cd mazleqan
./run_app.sh
```

Windows: `run_app.bat`. Then open <http://127.0.0.1:7860>. It runs offline on the data committed in the repo — no keys, no accounts. A zipped copy is on the [Releases page](../../releases).

## The problem

Egypt has thousands of level crossings, a large share of them unofficial, and nobody outside the railway knows how many or where. The last official figure was 1,332 legal and 1,992 unofficial crossings (ENR chairman, July 2016). Anyone planning rail safety in Egypt is working against a map that does not exist. This project builds that map, and states plainly what open data can and cannot tell you.

## Why the numbers can be trusted

The network was rebuilt from the OpenStreetMap Egypt extract (3 Dec 2026) and it lands within 1% of ENR's own published figure:

| | This build (OSM) | ENR (UNECE submission, 2014) |
|---|---|---|
| Main line route-km | 5,209 | 5,153 (80 four-track + 1,466 double + 3,667 single) |
| Single-track share | — | 71% |
| Stations and halts | 683 | — |
| Level crossings | 4,447 | 1,332 legal + 1,992 unofficial (ENR chairman, Jul 2016) |

A 1% length match on a network this size is what makes the crossing inventory usable as a national baseline. The crossing count is in the same order as ENR's own 2016 statement, and the fact that the majority of crossings are described as unofficial is the central fact this project starts from.

## What the data says

- **0.85 crossings per line-km** nationally. The Delta runs far hotter: Damietta 2.32, Monufia 1.86, Cairo 1.66, Alexandria 1.60. CAPMAS reported 170 train accidents in 2025 (down from 220 in 2024) with the Central and Middle Delta worst — the geometry reproduces that pattern independently.
- **891 crossings (20%) sit within 300 m of a station**, where trains brake, accelerate and passengers walk across the track.
- **2,875 crossings (65%) have another crossing within 150 m.** Egypt's crossing problem is not only about protection; a large share of the inventory is redundant and could be consolidated without cutting anyone off.
- **1,185 crossings span more than one track; 990 meet the railway at less than 60°**, so a vehicle is on the rails far longer than at a perpendicular crossing.
- **182 crossings give less sight along the track than a road user needs at 100 km/h** — and that is an optimistic count, because the sight model ignores buildings, walls, crops and embankments.

## The honest result

The model was built, its weights fixed, and only then was the crash record attached. Of the six level-crossing crashes that could be placed on the map, **one lands in the model's worst 10%** (0.6 expected by chance).

That is a weak signal, and it is the point of the project. Egypt's crossing deaths are not explained by geometry and road exposure. They happen where protection is missing — a barrier that was not closed at Manfalut in 2012 (51 children), an unauthorised crossing in Ismailia in 2025 — and Egypt does not publish which crossings have gates, who operates them, or how many trains pass. Any model claiming to predict Egyptian crossing deaths from open data would be inventing its labels.

What the available data supports is a structural programme, and that is what the app delivers: the crossings with the worst sight, the most exposure, the longest time-on-track, and the most redundant neighbours, ranked, with rank stability under weight uncertainty.

## Data Egypt does not publish

| Missing | What it costs |
|---|---|
| Crossing inventory (gate type, operator) | No one outside ENR can say which of 4,000+ crossings has a working barrier. |
| Signal and block layout | Zero signal nodes are mapped anywhere in Egypt. The 8 Nov 2026 Al-Ayyat rear-end collision (7 dead, 125 injured) happened on a network that is 71% single track, and open data cannot show where automatic protection exists. |
| Trains per section | Hazard is ranked relatively, not as expected crashes per year. |
| Crash coordinates | 13 of 29 recorded events could be placed on the map; the rest name only a town. |

## Tabs

1. **National map** — every crossing, coloured by hazard percentile, filterable by governorate.
2. **Crossing profile** — sight along the track in both directions against the sight a road user needs at 60/80/100/120 km/h, plus geometry and exposure.
3. **Triage & closure plan** — the 100 crossings to look at first, governorate exposure, and the consolidation arithmetic.
4. **Crash record** — 29 events, 1931–2026, with what the model says about each.
5. **Method & data gaps** — every assumption, and what Egypt would need to publish to do better.

## Rebuild the data

```bash
python scripts/extract.py      # rail nodes and ways from egypt-latest.osm.pbf
python scripts/extract2.py     # roads, buildings, places near crossings
python scripts/build.py        # sight distance, skew, tracks, governorate
python scripts/model.py        # hazard index + Monte Carlo rank stability
python scripts/crashes.py      # crash record matched to crossings
python scripts/summary.py      # national and governorate aggregates
```

Requires `pyosmium` and a Geofabrik Egypt extract (`egypt-latest.osm.pbf`, 179 MB).

## Sources

- OpenStreetMap Egypt extract, Geofabrik, 3 Dec 2026 (ODbL).
- ENR network statistics: Egypt submission to UNECE Working Party on Rail Transport, 2014.
- ENR crossing counts: elwatannews, 30 Jul 2016 (1,332 legal / 1,992 unofficial); Almasry Alyoum, 21 May 2016 ("2,000 illegal crossings… black spots").
- CAPMAS Annual Bulletin of Vehicles and Trains' Accidents 2025, via Ahram Online, 1 Jul 2026.
- Crash record: Wikipedia, *List of rail accidents in Egypt*, and the press reporting it cites.
- Governorate boundaries: geoBoundaries EGY ADM1.

## What this does not do

- It does not predict that a given crossing will have a crash, and it gives no expected death toll.
- It cannot tell you which crossings have gates or who operates them, because that is not published.
- The sight model ignores buildings, crops and embankments, so it is generous.
- It is an independent open-data reconstruction, not an official ENR product and not a substitute for one.

MIT licensed.
