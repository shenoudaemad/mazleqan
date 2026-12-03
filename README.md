# Mazleqan · مزلقان

**Egypt's railway crossing blindspot.** Egypt publishes no inventory of its level crossings. This rebuilds one from open map data — 4,447 crossings and 5,209 km of main line — profiles every crossing for sight, geometry, exposure and redundancy, and then tests the result against 95 years of the country's real rail crashes.

![National map](docs/img/mazleqan_01_national_map.png)

## Why the numbers can be trusted

The network was rebuilt from the OpenStreetMap Egypt extract (3 Dec 2026) and it lands within 1% of ENR's own published figure:

| | This build (OSM) | ENR (UNECE submission, 2014) |
|---|---|---|
| Main line route-km | 5,209 | 5,153 (80 four-track + 1,466 double + 3,667 single) |
| Single-track share | — | 71% |
| Stations and halts | 683 | — |
| Level crossings | 4,447 | 1,332 legal + 1,992 unofficial (ENR chairman, Jul 2016) |

A 1% length match on a network this size is what makes the crossing inventory usable as a national baseline. The crossing count is in the same order as ENR's own 2016 statement, and the fact that the majority of crossings were described as unofficial is the central fact this project starts from.

## What the data says

- **0.85 crossings per line-km** nationally. The Delta runs far hotter: Monufia 1.86, Alexandria 1.60, Dakahlia 1.48. CAPMAS reported 170 train accidents in 2025 (down from 220 in 2024) with the Central and Middle Delta worst — the geometry reproduces that pattern independently.
- **891 crossings (20%) sit within 300 m of a station**, where trains brake, accelerate and passengers walk across the track.
- **2,875 crossings (65%) have another crossing within 150 m.** Egypt's crossing problem is not only about protection; a large share of the inventory is redundant and could be consolidated without cutting anyone off.
- **1,185 crossings span more than one track; 990 meet the railway at less than 60°**, so a vehicle is on the rails far longer than a perpendicular crossing.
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

## Run it

```bash
pip install -r requirements.txt
python app.py          # then open http://127.0.0.1:7860
```

Windows: `run_app.bat`. Linux/macOS: `./run_app.sh`.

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

MIT licensed. Built as an independent open-data reconstruction, not an official ENR product.
