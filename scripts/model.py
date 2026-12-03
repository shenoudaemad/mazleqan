import json, math, collections, statistics, random
raw=json.load(open('data/rail_raw.json')); X=json.load(open('data/crossings.json'))
main={w['id']:w for w in raw['ways'] if w['railway']=='rail' and w['service']==''}
adm=json.load(open('data/adm1.geojson'))
polys=[]
for f in adm['features']:
    g=f['geometry']; name=f['properties']['shapeName'].replace(' Governorate','').replace(' Governate','')
    rings=[g['coordinates'][0]] if g['type']=='Polygon' else [c[0] for c in g['coordinates']]
    for ring in rings:
        lons=[p[0] for p in ring]; lats=[p[1] for p in ring]
        polys.append((name,ring,min(lats),max(lats),min(lons),max(lons)))
def pip(la,lo):
    for name,ring,la0,la1,lo0,lo1 in polys:
        if not(la0<=la<=la1 and lo0<=lo<=lo1): continue
        inside=False; j=len(ring)-1
        for i in range(len(ring)):
            xi,yi=ring[i]; xj,yj=ring[j]
            if ((yi>la)!=(yj>la)) and (lo < (xj-xi)*(la-yi)/(yj-yi+1e-18)+xi): inside=not inside
            j=i
        if inside: return name
    return 'Unknown'
def km(a,b):
    return 2*6371.0088*math.asin(min(1,math.sqrt(math.sin(math.radians(b[0]-a[0])/2)**2+math.cos(math.radians(a[0]))*math.cos(math.radians(b[0]))*math.sin(math.radians(b[1]-a[1])/2)**2)))
def bearing(a,b):
    return math.degrees(math.atan2((b[1]-a[1])*math.cos(math.radians(a[0])), b[0]-a[0]))%360
# ---- per-governorate line km ----
gov_km=collections.Counter(); total_km=0
for w in main.values():
    c=w['coords']
    for i in range(len(c)-1):
        d=km(c[i],c[i+1]); total_km+=d
        g=pip((c[i][0]+c[i+1][0])/2,(c[i][1]+c[i+1][1])/2); gov_km[g]+=d
print('network km',round(total_km),'govs',len(gov_km))
# ---- tracks at crossing & skew ----
# index main vertices
CELL=0.003; G=collections.defaultdict(list)
for wid,w in main.items():
    for la,lo in w['coords']: G[(int(la/CELL),int(lo/CELL))].append((wid,la,lo))
roads=json.load(open('data/context_raw.json'))['roads']
def track_bearing(la,lo,wid):
    w=main[wid]; c=w['coords']; best=(9e9,None)
    for i in range(len(c)-1):
        a,b=c[i],c[i+1]
        x=(lo-a[1])*111.32*math.cos(math.radians(la)); y=(la-a[0])*111.32
        x2=(b[1]-a[1])*111.32*math.cos(math.radians(la)); y2=(b[0]-a[0])*111.32
        L2=x2*x2+y2*y2; t=0 if L2==0 else max(0,min(1,(x*x2+y*y2)/L2))
        d=math.hypot(x-t*x2,y-t*y2)
        if d<best[0]: best=(d,bearing(a,b))
    return best[1]
def road_bearing(la,lo):
    best=(9e9,None)
    ci,cj=int(la/CELL),int(lo/CELL)
    for i in range(ci-1,ci+2):
        for j in range(cj-1,cj+2):
            for wid,pla,plo in []: pass
    # search roads near
    for r in roads:
        c=r['coords']
        for i in range(len(c)-1):
            a,b=c[i],c[i+1]
            if abs(a[0]-la)>0.01 or abs(a[1]-lo)>0.01: continue
            x=(lo-a[1])*111.32*math.cos(math.radians(la)); y=(la-a[0])*111.32
            x2=(b[1]-a[1])*111.32*math.cos(math.radians(la)); y2=(b[0]-a[0])*111.32
            L2=x2*x2+y2*y2; t=0 if L2==0 else max(0,min(1,(x*x2+y*y2)/L2))
            d=math.hypot(x-t*x2,y-t*y2)
            if d<best[0]: best=(d,bearing(a,b))
    return best[1]
def n_tracks(la,lo):
    ci,cj=int(la/CELL),int(lo/CELL); ws=set()
    for i in range(ci-2,ci+3):
        for j in range(cj-2,cj+3):
            for wid,pla,plo in G.get((i,j),()):
                dd=math.hypot((pla-la)*111.32,(plo-lo)*111.32*math.cos(math.radians(la)))
                if dd<0.015: ws.add(wid)
    return max(1,len(ws))
ROADW={'motorway':1.00,'trunk':1.00,'primary':0.95,'secondary':0.75,'tertiary':0.60,'residential':0.50,
 'unclassified':0.40,'living_street':0.40,'service':0.30,'track':0.22,'path':0.15,'footway':0.12,
 'pedestrian':0.12,'cycleway':0.12,'none':0.20,'construction':0.20,'motorway_link':0.9,'trunk_link':0.9,
 'primary_link':0.85,'secondary_link':0.7,'tertiary_link':0.55}
CSPEED={'motorway':30,'trunk':30,'primary':25,'secondary':22,'tertiary':18,'residential':15,'unclassified':12,
 'living_street':12,'service':12,'track':10,'path':5,'footway':5,'pedestrian':5,'cycleway':8,'none':10,
 'construction':10,'motorway_link':25,'trunk_link':25,'primary_link':22,'secondary_link':20,'tertiary_link':18}
TRAIN={'main':1.0,'branch':0.6,'industrial':0.4,'freight':0.7,'':0.8}
SPEEDS=[60,80,100,120]
for x in X:
    x['tracks']=n_tracks(x['lat'],x['lon'])
    tb=track_bearing(x['lat'],x['lon'],x['host_way']) or 0.0
    rb=road_bearing(x['lat'],x['lon'])
    x['skew_deg']=round(min(abs(tb-(rb or 0))%180, 180-abs(tb-(rb or 0))%180),1)
    x['skew_pen']=round(max(1.0, 1/max(0.35,math.sin(math.radians(max(12,x['skew_deg']))))),2)
    cs=CSPEED.get(x['road_class'],10)
    length=x['tracks']*1.7+(12 if x['road_class'] in ('trunk','primary','secondary') else 4.0)
    x['occ_s']=round(length/(cs/3.6)+1.0,1)
    x['road_w']=ROADW.get(x['road_class'],0.2)
    x['train_w']=TRAIN.get(x['usage'],0.8)
    dens=min(1.0, math.log1p(x['b350'])/math.log(1+120))
    x['dens']=round(dens,3)
    x['exposure']=round(x['road_w']*(0.55+0.75*dens),3)
    # sight requirement
    for v in SPEEDS:
        x[f'req_{v}']=round(v/3.6*4.0)   # 4 s: 1.5 reaction + clearance
        x[f'blind_{v}']=bool(x['sight_m']<x[f'req_{v}'])
    x['blind_frac']=round(sum(1 for v in SPEEDS if x[f'blind_{v}'])/4,2)
print('tracks dist',collections.Counter(x['tracks'] for x in X).most_common(6))
print('skew median',statistics.median([x['skew_deg'] for x in X]))
for v in SPEEDS: print('blind at',v,'=',sum(1 for x in X if x[f'blind_{v}']), 'req m',X[0][f'req_{v}'])
# ---- hazard index ----
def score(x,w):
    train=x['train_w']*(1.3 if x['station_km']<0.3 else 1.0)
    sight=x['blind_frac'] if w['sight'] else 0.0
    return x['exposure']*train*(1+w['sight']*sight)*(1+w['occ']*(x['occ_s']/8.0))*(1+w['skew']*(x['skew_pen']-1))
base={'sight':0.5,'occ':0.6,'skew':0.4}
for x in X: x['raw']=score(x,base)
srt=sorted(X,key=lambda z:-z['raw'])
n=len(srt)
for i,x in enumerate(srt): x['pct']=round(100*(1-i/n),2)
# Monte Carlo rank stability
random.seed(7); TOP=200; counts=collections.Counter()
for it in range(300):
    w={'sight':random.uniform(0,1.2),'occ':random.uniform(0,1.2),'skew':random.uniform(0,0.8)}
    for x in X: x['raw']=score(x,w)
    for x in sorted(X,key=lambda z:-z['raw'])[:TOP]: counts[x['id']]+=1
for x in X:
    x['raw']=score(x,base); x['stable']=round(counts[x['id']]/300,2)
json.dump(X,open('data/crossings_scored.json','w'))
json.dump({'total_km':round(total_km,1),'gov_km':{k:round(v,1) for k,v in gov_km.items()}},open('data/network.json','w'))
top=sorted(X,key=lambda z:-z['raw'])[:10]
print('\nTOP10')
for x in top: print(round(x['raw'],2),x['gov'],x['road_class'],'sight',x['sight_m'],'tracks',x['tracks'],'occ',x['occ_s'],'stable',x['stable'],x['name'][:30])
