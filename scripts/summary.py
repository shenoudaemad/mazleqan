import json, math, collections, statistics
X=json.load(open('data/crossings_scored.json')); net=json.load(open('data/network.json'))
# nearest-neighbour crossing distance
CELL=0.01; G=collections.defaultdict(list)
for x in X: G[(int(x['lat']/CELL),int(x['lon']/CELL))].append(x)
def nn(x):
    best=9e9; ci,cj=int(x['lat']/CELL),int(x['lon']/CELL)
    for i in range(ci-2,ci+3):
        for j in range(cj-2,cj+3):
            for y in G.get((i,j),()):
                if y is x: continue
                d=math.hypot((y['lat']-x['lat'])*111.32,(y['lon']-x['lon'])*111.32*math.cos(math.radians(x['lat'])))
                if d<best: best=d
    return best
for x in X: x['nn_km']=round(nn(x),3)
json.dump(X,open('data/crossings_scored.json','w'))
N=len(X)
g=collections.defaultdict(lambda:{'n':0,'km':0.0,'blind100':0,'station':0,'single':0})
for x in X:
    a=g[x['gov']]; a['n']+=1; a['blind100']+=x['blind_100']; a['station']+= x['station_km']<0.3
for k,v in net['gov_km'].items():
    if k in g: g[k]['km']=v
rows=[]
for k,v in g.items():
    dens=v['n']/v['km'] if v['km'] else None
    rows.append({'gov':k,'crossings':v['n'],'km':round(v['km'],1),'per_km':round(dens,2) if dens else None,
                 'blind100':v['blind100'],'near_station':v['station']})
rows.sort(key=lambda r:-r['crossings'])
S={
 'crossings':N,'crossings_level':sum(1 for x in X if x['type']=='level'),
 'crossings_ped':sum(1 for x in X if x['type']=='pedestrian'),
 'network_km':net['total_km'],'stations':683,
 'near_station_300m':sum(1 for x in X if x['station_km']<0.3),
 'nn_150':sum(1 for x in X if x['nn_km']<0.15),'nn_300':sum(1 for x in X if x['nn_km']<0.30),
 'blind_60':sum(1 for x in X if x['blind_60']),'blind_100':sum(1 for x in X if x['blind_100']),'blind_120':sum(1 for x in X if x['blind_120']),
 'multi_track':sum(1 for x in X if x['tracks']>=2),'on_main':sum(1 for x in X if x['usage']=='main'),
 'skew_lt60':sum(1 for x in X if x['skew_deg']<60),'dense_settle':sum(1 for x in X if x['b350']>=20),
 'per_km':round(N/net['total_km'],2),
 'top200_stable':round(statistics.mean(sorted(X,key=lambda z:-z['raw'])[:200][i]['stable'] for i in range(200)),2),
}
S['govs']=rows
S['sight_median']=statistics.median([x['sight_m'] for x in X])
S['sight_p10']=sorted(x['sight_m'] for x in X)[N//10]
json.dump(S,open('data/summary.json','w'),ensure_ascii=False,indent=1)
print(json.dumps({k:v for k,v in S.items() if k!='govs'},indent=1))
print(rows[:6])
