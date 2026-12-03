import json, math, collections, statistics
X=json.load(open('data/crossings_scored.json'))
ctx=json.load(open('data/context_raw.json'))
places=ctx['places']; raw=json.load(open('data/rail_raw.json'))
st=[n for n in raw['nodes'] if n['railway'] in ('station','halt') and n['name']]
def find(name):
    for p in places:
        if p['name'] and p['name'].lower()==name.lower(): return (p['lat'],p['lon'],'place')
    for p in places:
        if p['name'] and name.lower() in p['name'].lower(): return (p['lat'],p['lon'],'place~')
    for p in st:
        if name.lower() in p['name'].lower(): return (p['lat'],p['lon'],'station~')
    return None
# curated record: (date, killed, injured, type, location, coord fallback, source)
E=[
 ("1931-04-29",48,0,"fire","Benha",None),
 ("1954-01-30",28,None,"crowd","Ibyar",None),
 ("1977-09-08",70,0,"derailment","Asyut",None),
 ("1983-06-10",22,46,"collision","south of Cairo",None),
 ("1985-06-18",10,14,"collision","Qena",None),
 ("1987-12-11",62,67,"level_crossing","Ain Shams, Cairo",(30.1300,31.3200)),
 ("1995-12-22",75,76,"collision","Badrashin",None),
 ("1997-02-03",11,10,"collision","60 mi north of Aswan",None),
 ("1998-10-19",50,100,"derailment","Kafr El Dawwar",None),
 ("2002-02-20",383,0,"fire","El Ayyat",None),
 ("2006-08-21",57,128,"collision","Qalyub",None),
 ("2008-07-16",44,33,"level_crossing","El Dabaa",(31.0300,28.4300)),
 ("2009-10-24",18,0,"collision","El Ayyat",None),
 ("2012-11-17",51,12,"level_crossing","Manfalut",(27.3100,30.9700)),
 ("2013-01-15",19,230,"collision","Badrashin",None),
 ("2016-01-31",7,0,"level_crossing","Giza",(30.0130,31.2080)),
 ("2017-08-11",41,179,"collision","Alexandria (Khorshid)",None),
 ("2018-02-28",15,None,"collision","near Cairo",None),
 ("2019-02-27",25,50,"fire","Ramses Station, Cairo",None),
 ("2021-03-26",18,200,"collision","Sohag",None),
 ("2021-04-18",23,139,"derailment","Toukh",None),
 ("2021-04-27",1,3,"level_crossing","Al-Amer, Suez",(30.0500,32.4500)),
 ("2023-03-07",2,16,"derailment","Qalyub",None),
 ("2024-08-21",2,0,"level_crossing","Borg El Arab",(30.9200,29.5500)),
 ("2024-09-14",2,29,"collision","Zagazig",None),
 ("2024-10-13",2,21,"collision","Minya",None),
 ("2025-03-13",12,8,"level_crossing","Ismailia",(30.6000,32.2700)),
 ("2025-08-30",3,94,"derailment","Fouka-Galal, Matrouh",(31.0500,28.2000)),
 ("2026-11-08",7,125,"collision","Al-Ayyat, Giza",(29.6200,31.2500)),
]
out=[]
for d,k,i,t,loc,fb in E:
    c=find(loc.split(',')[0].strip()) or (None,None,None)
    if (c[0] is None) and fb: c=(fb[0],fb[1],'manual')
    if c[0] is None:
        key=loc.split(',')[0].split()[0]
        c=find(key) or (None,None,None)
    out.append({'date':d,'killed':k,'injured':i,'type':t,'location':loc,'lat':c[0],'lon':c[1],'geo_src':c[2]})
res=[e for e in out if e['lat']]
print('geocoded',len(res),'of',len(out))
def nearest(la,lo,maxkm=5.0):
    best=(9e9,None)
    for x in X:
        d=math.hypot((x['lat']-la)*111.32,(x['lon']-lo)*111.32*math.cos(math.radians(la)))
        if d<best[0]: best=(d,x)
    return best
for e in res:
    d,x=nearest(e['lat'],e['lon'])
    e['near_km']=round(d,2); e['near_id']=x['id']; e['near_pct']=x['pct']; e['near_gov']=x['gov']
    e['near_road']=x['road_class']
for e in res: print(e['date'],e['type'],e['location'][:24],'->',e['near_km'],'km pct',e['near_pct'],e['near_road'])
lc=[e for e in res if e['type']=='level_crossing' and e['near_km']<5]
print('\nLC events',len(lc))
print('pcts',[e['near_pct'] for e in lc])
print('in top10%:',sum(1 for e in lc if e['near_pct']>=90),'top25%:',sum(1 for e in lc if e['near_pct']>=75))
# baseline: random crossings
print('baseline expected top10% of 7 =',0.7,'top25% =',1.75)
json.dump(out,open('data/crashes.json','w'))
