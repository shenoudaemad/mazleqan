import osmium, json, math, collections
PBF='/tmp/egypt.osm.pbf'
raw=json.load(open('data/rail_raw.json'))
lc=[n for n in raw['nodes'] if n['railway']=='level_crossing']
CELL=0.003
grid=collections.defaultdict(list)
def key(la,lo): return (int(la/CELL),int(lo/CELL))
for i,n in enumerate(lc): grid[key(n['lat'],n['lon'])].append(i)
def near_idx(la,lo,rad_km):
    ci,cj=key(la,lo); k=int(rad_km/ (CELL*111.32))+1
    out=[]
    for i in range(ci-k,ci+k+1):
        for j in range(cj-k,cj+k+1):
            for idx in grid.get((i,j),()):
                p=lc[idx]
                dd=math.hypot((p['lat']-la)*111.32,(p['lon']-lo)*111.32*math.cos(math.radians(la)))
                if dd<=rad_km: out.append((idx,dd))
    return out
ROADS={'motorway','trunk','primary','secondary','tertiary','unclassified','residential','living_street','service','track','path','footway','cycleway','pedestrian','road','construction','motorway_link','trunk_link','primary_link','secondary_link','tertiary_link'}
class H(osmium.SimpleHandler):
    def __init__(self):
        super().__init__(); self.roads=[]; self.places=[]; self.bcount=collections.Counter(); self.barea=collections.Counter()
    def node(self,n):
        t=n.tags
        if t.get('place') in ('city','town','village','suburb','neighbourhood','hamlet','quarter'):
            self.places.append({'id':n.id,'lat':round(n.location.lat,6),'lon':round(n.location.lon,6),'place':t.get('place'),'name':t.get('name',''),'pop':t.get('population','')})
    def way(self,w):
        t=w.tags
        h=t.get('highway')
        isb='building' in t and t.get('building')!='no'
        if h not in ROADS and not isb: return
        try: coords=[(round(p.lat,6),round(p.lon,6)) for p in w.nodes]
        except Exception: return
        if len(coords)<2: return
        if isb:
            la=sum(c[0] for c in coords)/len(coords); lo=sum(c[1] for c in coords)/len(coords)
            for idx,dd in near_idx(la,lo,0.35):
                self.bcount[idx]+=1
            return
        # road: keep if near a crossing
        hits=set()
        for la,lo in coords:
            for idx,dd in near_idx(la,lo,0.03): hits.add(idx)
        if not hits: return
        self.roads.append({'id':w.id,'highway':h,'name':t.get('name',''),'surface':t.get('surface',''),
                           'tunnel':t.get('tunnel',''),'bridge':t.get('bridge',''),'coords':coords,
                           'near':sorted(hits)})
h=H(); h.apply_file(PBF, locations=True)
json.dump({'roads':h.roads,'places':h.places,'bcount':{str(k):v for k,v in h.bcount.items()}}, open('data/context_raw.json','w'))
print('roads',len(h.roads),'places',len(h.places),'crossings with building count',len(h.bcount))
print('crossings with a road within 30m:', len({i for r in h.roads for i in r['near']}))
