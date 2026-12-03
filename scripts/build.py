import json, math, collections, csv, sys
R=6371.0088
def dist_km(la1,lo1,la2,lo2):
    p1,p2=math.radians(la1),math.radians(la2)
    dp=p2-p1; dl=math.radians(lo2-lo1)
    a=math.sin(dp/2)**2+math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2*R*math.asin(min(1,math.sqrt(a)))
def proj_xy(la,lo,la0,lo0):
    return ((lo-lo0)*111.32*math.cos(math.radians(la0)), (la-la0)*111.32)
raw=json.load(open('data/rail_raw.json')); ctx=json.load(open('data/context_raw.json'))
adm=json.load(open('data/adm1.geojson'))
WAYS=raw['ways']; NODES=raw['nodes']
main=[w for w in WAYS if w['railway']=='rail' and w['service']=='']
print('main ways',len(main))
# ---------- segment index ----------
G=collections.defaultdict(list); CS=0.01
def gk(la,lo): return (int(la/CS),int(lo/CS))
segs=[]  # (way_idx, i, la1,lo1,la2,lo2)
for wi,w in enumerate(main):
    c=w['coords']
    for i in range(len(c)-1):
        si=len(segs); segs.append((wi,i,c[i][0],c[i][1],c[i+1][0],c[i+1][1]))
        G[gk(c[i][0],c[i][1])].append(si); G[gk(c[i+1][0],c[i+1][1])].append(si)
print('segments',len(segs))
def nearest_seg(la,lo,rad_cells=2):
    best=(9e9,None)
    ci,cj=gk(la,lo)
    for i in range(ci-rad_cells,ci+rad_cells+1):
        for j in range(cj-rad_cells,cj+rad_cells+1):
            for si in G.get((i,j),()):
                wi,k,a1,b1,a2,b2=segs[si]
                x,y=proj_xy(la,lo,a1,b1); x1,y1=0,0; x2,y2=proj_xy(a2,b2,a1,b1)
                dx,dy=x2-x1,y2-y1; L2=dx*dx+dy*dy
                t=0 if L2==0 else max(0,min(1,((x-x1)*dx+(y-y1)*dy)/L2))
                px,py=x1+t*dx,y1+t*dy
                d=math.hypot(x-px,y-py)
                if d<best[0]: best=(d,(wi,k,t,px,py))
    return best
# ---------- adjacency for continuation ----------
def pkey(p): return (round(p[0],5),round(p[1],5))
adj=collections.defaultdict(list)
for wi,w in enumerate(main):
    c=w['coords']; adj[pkey(c[0])].append((wi,0)); adj[pkey(c[-1])].append((wi,1))
def bearing(a,b):
    return math.atan2((b[1]-a[1])*math.cos(math.radians(a[0])), b[0]-a[0])
def walk(wi, start_idx, direction, max_m=1500.0):
    """return list of (dist_m, la, lo) along track from start point, following ways"""
    pts=[]
    cur_w, cur_i = wi, start_idx
    d=0.0
    guard=0
    c=main[cur_w]['coords']
    # first segment forward
    i=start_idx
    while d<max_m and guard<4000:
        guard+=1
        c=main[cur_w]['coords']
        nxt=i+direction
        if nxt<0 or nxt>=len(c):
            # hop to next way
            endp = c[-1] if direction>0 else c[0]
            b = bearing(c[-1-direction] if direction>0 else c[1], endp)
            cand=[(w2,e) for (w2,e) in adj[pkey(endp)] if not (w2==cur_w and e==(1 if direction>0 else 0))]
            best=None;bestd=-2
            for w2,e in cand:
                c2=main[w2]['coords']
                p_in = c2[0] if e==0 else c2[-1]
                p_out= c2[1] if e==0 else c2[-2]
                if dist_km(p_in[0],p_in[1],endp[0],endp[1])>0.02: continue
                bb=bearing(p_in,p_out)
                dp=math.cos(bb-b)
                if dp>bestd: bestd=dp; best=(w2,e)
            if best is None or bestd<0.5: break
            cur_w=best[0]; cur_i=0 if best[1]==0 else len(main[cur_w]['coords'])-1
            i=cur_i; continue
        a=c[i]; b=c[nxt]
        d+=dist_km(a[0],a[1],b[0],b[1])*1000
        pts.append((d,b[0],b[1]))
        i=nxt
    return pts
def sight(la,lo,pts,tol=2.5):
    """max visible distance from viewpoint (la,lo) along track pts; occlusion by track sagitta"""
    x0,y0=proj_xy(la,lo,la,lo)
    best=0.0
    acc=[]
    for d,pla,plo in pts:
        acc.append(proj_xy(pla,plo,la,lo))
        # chord viewpoint->current ; check intermediate points
        px,py=acc[-1]
        L=math.hypot(px,py)
        if L<0.5:
            best=d; continue
        ux,uy=px/L,py/L
        ok=True
        for (qx,qy) in acc[:-1]:
            lat=abs(-uy*(qx-x0)+ux*(qy-y0))
            if lat>tol: ok=False; break
        if not ok: break
        best=d
    return best
def curvature_r(la,lo,pts):
    # radius from points at ~40m and ~80m along track (both dirs available separately); use given pts
    import statistics
    if len(pts)<6: return None
    p1=pts[0]; p2=None; p3=None
    for d,a,b in pts:
        if p2 is None and d>=40: p2=(a,b)
        if p3 is None and d>=80: p3=(a,b)
    if not p2 or not p3: return None
    (a1,b1),(a2,b2),(a3,b3)=((la,lo),p2,p3)
    A=dist_km(a1,b1,a2,b2); B=dist_km(a2,b2,a3,b3); C=dist_km(a1,b1,a3,b3)
    if A*B*C==0: return None
    s=(A+B+C)/2; area=max(1e-12, s*(s-A)*(s-B)*(s-C))**0.5
    return (A*B*C)/(4*area)*1000 if area>0 else None
# ---------- roads ----------
roads=ctx['roads']
RG=collections.defaultdict(list)
for ri,r in enumerate(roads):
    for la,lo in r['coords']:
        RG[gk(la,lo)].append(ri)
def road_at(la,lo,rad=0.012):
    best=(9e9,None)
    ci,cj=gk(la,lo)
    for i in range(ci-1,ci+2):
        for j in range(cj-1,cj+2):
            for ri in set(RG.get((i,j),())):
                r=roads[ri]
                for k in range(len(r['coords'])-1):
                    a1,b1=r['coords'][k]; a2,b2=r['coords'][k+1]
                    x,y=proj_xy(la,lo,a1,b1); x2,y2=proj_xy(a2,b2,a1,b1)
                    dx,dy=x2-x2*0, y2
                    dx,dy=x2,y2
                    L2=dx*dx+dy*dy
                    t=0 if L2==0 else max(0,min(1,(x*dx+y*dy)/L2))
                    d=math.hypot(x-t*dx,y-t*dy)
                    if d<best[0]: best=(d,ri)
    return best
# ---------- governorates ----------
polys=[]
for f in adm['features']:
    g=f['geometry']; name=f['properties']['shapeName'].replace(' Governorate','').replace(' Governate','')
    rings=[]
    if g['type']=='Polygon': rings=[g['coordinates'][0]]
    else: rings=[c[0] for c in g['coordinates']]
    for ring in rings:
        lons=[p[0] for p in ring]; lats=[p[1] for p in ring]
        polys.append((name,ring,min(lats),max(lats),min(lons),max(lons)))
def pip(la,lo):
    for name,ring,la0,la1,lo0,lo1 in polys:
        if not(la0<=la<=la1 and lo0<=lo<=lo1): continue
        inside=False; j=len(ring)-1
        for i in range(len(ring)):
            xi,yi=ring[i]; xj,yj=ring[j]
            if ((yi>la)!=(yj>la)) and (lo < (xj-xi)*(la-yi)/(yj-yi+1e-18)+xi):
                inside=not inside
            j=i
        if inside: return name
    return 'Unknown'
# ---------- stations / places ----------
st=[n for n in NODES if n['railway'] in ('station','halt')]
STG=collections.defaultdict(list)
for n in st: STG[gk(n['lat'],n['lon'])].append(n)
def nearest_station(la,lo):
    best=(9e9,None)
    ci,cj=gk(la,lo)
    for i in range(ci-2,ci+3):
        for j in range(cj-2,cj+3):
            for n in STG.get((i,j),()):
                d=dist_km(la,lo,n['lat'],n['lon'])
                if d<best[0]: best=(d,n)
    return best
places=ctx['places']
PG=collections.defaultdict(list)
for p in places: PG[gk(p['lat'],p['lon'])].append(p)
def nearest_place(la,lo):
    best=(9e9,None)
    ci,cj=gk(la,lo)
    for i in range(ci-2,ci+3):
        for j in range(cj-2,cj+3):
            for p in PG.get((i,j),()):
                d=dist_km(la,lo,p['lat'],p['lon'])
                if d<best[0]: best=(d,p)
    return best
# ---------- crossings ----------
lc=[n for n in NODES if n['railway'] in ('level_crossing','crossing')]
lc.sort(key=lambda n:n['id'])
print('crossings',len(lc))
rows=[]
skipped=0
for n in lc:
    la,lo=n['lat'],n['lon']
    res=nearest_seg(la,lo)
    if res[1] is None: res=nearest_seg(la,lo,rad_cells=6)
    if res[1] is None:
        skipped+=1; continue
    dseg,(wi,k,t,px,py)=res
    c=main[wi]['coords']
    # walk both directions from vertex k
    ptsA=walk(wi,k,+1); ptsB=walk(wi,k,-1)
    sA=sight(la,lo,ptsA); sB=sight(la,lo,ptsB)
    rA=curvature_r(la,lo,ptsA); rB=curvature_r(la,lo,ptsB)
    rd,ri=road_at(la,lo)
    road=roads[ri] if ri is not None else None
    sd,sn=nearest_station(la,lo)
    pd,pn=nearest_place(la,lo)
    rows.append({'id':n['id'],'lat':la,'lon':lo,'type':'pedestrian' if n['railway']=='crossing' else 'level',
      'name':n['name'] or (road['name'] if road else ''),'gov':pip(la,lo),
      'host_way':main[wi]['id'],'usage':main[wi]['usage'],'gauge':main[wi]['gauge'],'electrified':main[wi]['electrified'],
      'offset_m':round(dseg*1000,1),'sight_a_m':round(sA,0),'sight_b_m':round(sB,0),
      'sight_m':round(min(sA,sB),0),'curv_a_m':round(rA) if rA else None,'curv_b_m':round(rB) if rB else None,
      'road_class':road['highway'] if road else 'none','road_name':road['name'] if road else '',
      'road_dist_m':round(rd*1000,1) if rd<9e8 else None,'road_bridge':road['bridge'] if road else '',
      'station_km':round(sd,2),'station':sn['name'] if sn else '','place':pn['name'] if pn else '',
      'place_type':pn['place'] if pn else '','place_pop':pn['pop'] if pn else '','place_km':round(pd,2),
      'b350':ctx['bcount'].get(str(lc.index(n)),0)})
json.dump(rows,open('data/crossings.json','w'))
print('built',len(rows),'skipped',skipped)
import statistics
print('sight median',statistics.median([r['sight_m'] for r in rows]))
print('road classes',collections.Counter(r['road_class'] for r in rows).most_common(12))
print('govs',len({r['gov'] for r in rows}))
