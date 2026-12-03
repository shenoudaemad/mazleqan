import json, math, html, gzip, os
import gradio as gr, folium, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
D='data/'
def load(p):
    return json.load(gzip.open(p+'.gz','rt')) if os.path.exists(p+'.gz') else json.load(open(p))
X=load(D+'crossings_scored.json'); S=json.load(open(D+'summary.json')); C=load(D+'crashes.json')
X.sort(key=lambda z:-z['raw'])
for i,x in enumerate(X): x['rank']=i+1
byid={x['id']:x for x in X}
def col(p): return '#b3121b' if p>=90 else '#e8590c' if p>=75 else '#f0a020' if p>=50 else '#8a94a6'
def popup(x):
    return (f"<b>#{x['rank']} · {html.escape(x['name'] or 'unnamed crossing')}</b><br>"
            f"{html.escape(x['gov'])} · {x['road_class']} road · {x['tracks']} track(s)<br>"
            f"sight {int(x['sight_m'])} m · skew {x['skew_deg']}° · {x['station_km']} km to station<br>"
            f"hazard percentile {x['pct']}")
def make_map(gov='All', toppct=False):
    m=folium.Map(location=[27.2,30.6],zoom_start=6,tiles='OpenStreetMap',control_scale=True,height=560)
    pts=[x for x in X if (gov=='All' or x['gov']==gov) and (not toppct or x['pct']>=90)]
    pts.sort(key=lambda z:z['raw'])
    for x in pts:
        folium.CircleMarker([x['lat'],x['lon']],radius=2.6,color=col(x['pct']),weight=0,
            fill=True,fill_opacity=0.85,popup=folium.Popup(popup(x),max_width=260)).add_to(m)
    return m._repr_html_()
def prof(i):
    x=byid[i]
    req={v:x[f'req_{v}'] for v in (60,80,100,120)}
    fig,ax=plt.subplots(figsize=(6.6,2.5),dpi=110)
    labels=['sight north','sight south']+[f'needed @{v}' for v in req]
    vals=[x['sight_a_m'],x['sight_b_m']]+[req[v] for v in req]
    colors=['#1f6feb','#1f6feb']+['#b3121b']*4
    ax.barh(labels,vals,color=colors); ax.set_xlabel('metres'); ax.invert_yaxis()
    ax.set_title('Visibility along the track vs the sight a road user needs',fontsize=9)
    ax.tick_params(labelsize=8)
    for s in ('top','right'): ax.spines[s].set_visible(False)
    fig.tight_layout()
    t=f"""<div style="font-size:14px;line-height:1.55">
<b>Crossing #{x['rank']} of 4,447</b> — {html.escape(x['name'] or 'unnamed')}, {html.escape(x['gov'])}<br>
Road: <b>{x['road_class']}</b> · tracks: <b>{x['tracks']}</b> · crossing angle: <b>{x['skew_deg']}°</b> · vehicle on track: <b>{x['occ_s']} s</b><br>
Nearest station: <b>{(str(x['station_km'])+' km') if (x['station_km'] or 0)<100 else 'not within 1 km'}</b> ({html.escape(x['station'] or '—')}) · settlement density (mapped buildings within 350 m): <b>{x['b350']}</b><br>
Hazard percentile: <b>{x['pct']}</b> · rank stability under weight uncertainty: <b>{int(x['stable']*100)}%</b><br>
Line: usage <b>{x['usage'] or 'untagged'}</b> · gauge <b>{x['gauge'] or 'untagged'}</b> · electrified <b>{x['electrified'] or 'untagged'}</b>
</div>"""
    return t,fig
top=pd.DataFrame([{'rank':x['rank'],'governorate':x['gov'],'road':x['road_class'],'tracks':x['tracks'],
  'sight_m':int(x['sight_m']),'skew_deg':x['skew_deg'],'occ_s':x['occ_s'],'station_km':(x['station_km'] if (x['station_km'] or 0)<100 else None),
  'pct':x['pct'],'stable':x['stable'],'name':x['name']} for x in X[:100]])
govdf=pd.DataFrame([{'governorate':r['gov'],'crossings':r['crossings'],'line_km':r['km'],'crossings_per_km':r['per_km'],
  'blind_at_100':r['blind100'],'within_300m_of_station':r['near_station']} for r in S['govs']])
crdf=pd.DataFrame([{'date':e['date'],'killed':e['killed'],'injured':e['injured'],'type':e['type'],
  'location':e['location'],'nearest_crossing_km':e.get('near_km'),'its_hazard_pct':e.get('near_pct')} for e in C])
lcs=[e for e in C if e['type']=='level_crossing' and e.get('near_km') is not None]
hit=sum(1 for e in lcs if e['near_pct']>=90)
HDR=f"""<div style="font-family:system-ui;padding:2px 0 10px">
<div style="font-size:30px;font-weight:700;letter-spacing:-.5px">Mazleqan <span style="color:#b3121b">مزلقان</span></div>
<div style="color:#4a5568;font-size:14px;max-width:980px">Egypt's railway crossing blindspot. {S['crossings']:,} level crossings and
{S['network_km']:,.0f} km of main line rebuilt from open map data, because Egypt publishes no crossing inventory.
Every crossing is profiled for sight, geometry, exposure and access redundancy.</div>
<div style="display:flex;gap:26px;margin-top:12px;flex-wrap:wrap">
{''.join(f'<div><div style="font-size:22px;font-weight:700">{v}</div><div style="color:#6b7280;font-size:12px">{k}</div></div>' for k,v in [
 ('4,447','crossings mapped'),('0.85 /km','crossing density'),('891','within 300 m of a station'),
 ('65%','have another crossing within 150 m'),('182','too little sight at 100 km/h'),('71%','of line is single track')])}
</div></div>"""
with gr.Blocks(title='Mazleqan',theme=gr.themes.Soft()) as demo:
    gr.HTML(HDR)
    with gr.Tabs():
            with gr.Tab('National map'):
                with gr.Row():
                    g1=gr.Dropdown(['All']+sorted({x['gov'] for x in X}),value='All',label='Governorate',scale=3)
                    t1=gr.Checkbox(label='Only the worst 10%',scale=1)
                mp=gr.HTML(make_map())
                g1.change(lambda a,b: make_map(a,b), [g1,t1], mp); t1.change(lambda a,b: make_map(a,b), [g1,t1], mp)
                gr.Markdown('Red = worst 10% of crossings on the hazard index; orange = next 15%; amber = middle; grey = lower half.')
            with gr.Tab('Crossing profile'):
                d=gr.Dropdown([(f"#{x['rank']} · {x['gov']} · {x['road_class']} · pct {x['pct']}", x['id']) for x in X[:400]],
                              value=X[0]['id'],label='Crossing (top 400 shown)')
                _t0,_f0=prof(X[0]['id'])
                txt=gr.HTML(_t0); plot=gr.Plot(_f0)
                d.change(prof,d,[txt,plot])
            with gr.Tab('Triage & closure plan'):
                gr.Markdown(f"### The 100 crossings to look at first\nRanked by structural hazard: road exposure × train presence × sight deficit × time-on-track. "
                            f"Rank stability: {int(S['top200_stable']*100)}% of the top 200 survive 300 random draws of the index weights.")
                gr.Dataframe(top,wrap=True,max_height=420)
                gr.Markdown("### Where the crossings are\nCrossing density is the one exposure number Egypt does not publish. "
                            f"National average {S['per_km']} crossings per line-km; the Delta runs 1.5-1.9.")
                gr.Dataframe(govdf,wrap=True,max_height=320)
                gr.Markdown(f"""### Closure plan
{S['nn_150']:,} crossings ({round(100*S['nn_150']/S['crossings'])}%) have another crossing within 150 m, and {S['nn_300']:,} within 300 m.
Consolidating every cluster to a single crossing would remove roughly **{round(100*S['nn_150']/S['crossings'])}% of the national inventory**
without putting any settlement more than 150 m further from a crossing than it already is.""")
            with gr.Tab('Crash record'):
                gr.Markdown(f"""### 95 years of Egyptian railway crashes, and what the model says about them
{len(C)} significant events from the public record (1931-2026). {len([e for e in C if e.get('near_km') is not None])} could be placed on the map;
the rest name only a town. Of the {len(lcs)} level-crossing crashes, **{hit} sit in the model's worst 10%** — against {len(lcs)/10:.1f} expected by chance.
That is a weak signal, and it is the honest headline of this tab: Egypt's crossing deaths are not explained by geometry and road exposure.
They happen where protection is missing, and Egypt does not publish which crossings have gates, who operates them, or how many trains pass.""")
                gr.Dataframe(crdf,wrap=True,max_height=460)
            with gr.Tab('Method & data gaps'):
                gr.Markdown(f"""### What this is built on
- **Network and crossings:** OpenStreetMap Egypt extract (3 Dec 2026). Our reconstructed main line is **{S['network_km']:,.0f} km**;
  ENR's own figure submitted to UNECE (2014) is 5,153 route-km (80 km four-track + 1,466 km double + 3,667 km single). A 1% match is the reason this inventory can be trusted as a national baseline.
- **Crossings:** 4,447 mapped, of which 4,221 road and 226 pedestrian. ENR's chairman said in 2016 there were 1,332 legal and 1,992 unofficial crossings (elwatannews, 30 Jul 2016).
- **Sight distance:** computed per crossing by walking the track both ways from the crossing and stopping where the curve's sagitta exceeds 2.5 m.
  This is a *geometric upper bound*: buildings, walls, crops, parked trucks and embankments only make real sight worse. Median mapped sight is {int(S['sight_median'])} m; the 10th percentile is {int(S['sight_p10'])} m.
- **Hazard index:** exposure (road class × settlement density) × train presence (line class, station within 300 m) × (1 + sight deficit) × (1 + time-on-track from tracks × crossing angle).
  Weights were fixed before the crash record was examined; 300 random draws give the stability column.
- **Crash record:** compiled from Wikipedia's list of rail accidents in Egypt and the cited press reporting. Locations are matched to mapped crossings, so distances are approximate.

### What Egypt does not publish, and what it costs
| Missing | Consequence |
|---|---|
| Crossing inventory with gate type and operator | Nobody outside ENR can say which of 4,000+ crossings has a working barrier. This app can only rank structure. |
| Signal and block layout | Zero signal nodes are mapped anywhere in Egypt. The 8 Nov 2026 Al-Ayyat rear-end collision (7 dead) happened on a network that is 71% single track, and open data cannot show where automatic protection exists. |
| Train counts per section | Hazard is ranked relatively, not as expected crashes per year. |
| Crash coordinates | The record is compiled from press reports; 16 of 29 events name only a town. |

### The finding that matters
Egypt's crossing problem is not mainly a geometry problem. The model that the available data supports does not put the country's fatal crossings at the top of its list.
What the data can say with confidence is structural: {S['near_station_300m']:,} crossings sit within 300 m of a station,
{S['nn_150']:,} are redundant within 150 m, {S['multi_track']:,} cross more than one track, and {S['skew_lt60']:,} meet the railway at an angle shallower than 60°.
Those are the places where a national programme could act without waiting for data Egypt has never collected.""")
demo.launch(server_name='127.0.0.1',server_port=7860,quiet=True)
