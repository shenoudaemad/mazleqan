import osmium, json, collections, math
PBF='/tmp/egypt.osm.pbf'
KEEP_WAY=('rail','light_rail','subway','tram','narrow_gauge','monorail','disused','abandoned','construction','proposed')
class H(osmium.SimpleHandler):
    def __init__(self):
        super().__init__()
        self.nodes=[]
        self.ways=[]
    def node(self,n):
        t=n.tags
        r=t.get('railway') or t.get('public_transport')
        if r in ('station','halt','level_crossing','signal','buffer_stop','crossing','derail','tram_stop','stop','platform','yard','junction','switch','milestone'):
            self.nodes.append({'id':n.id,'lat':round(n.location.lat,6),'lon':round(n.location.lon,6),
                'railway':t.get('railway',''),'name':t.get('name',''),'name_ar':t.get('name:ar',''),
                'barrier':t.get('crossing:barrier','') or t.get('barrier',''),
                'crossing':t.get('crossing',''),'supervised':t.get('crossing:supervised',''),
                'signal':t.get('railway:signal:main','') or t.get('signal',''),
                'station':t.get('station',''),'usage':t.get('usage','')})
    def way(self,w):
        t=w.tags
        if t.get('railway') not in KEEP_WAY: return
        try:
            coords=[(round(p.lat,6),round(p.lon,6)) for p in w.nodes]
        except Exception:
            return
        if len(coords)<2: return
        self.ways.append({'id':w.id,'railway':t.get('railway'),'service':t.get('service',''),
            'usage':t.get('usage',''),'gauge':t.get('gauge',''),'electrified':t.get('electrified',''),
            'tracks':t.get('tracks',''),'maxspeed':t.get('maxspeed',''),'name':t.get('name',''),
            'bridge':t.get('bridge',''),'tunnel':t.get('tunnel',''),'layer':t.get('layer',''),
            'passenger':t.get('passenger',''),'operator':t.get('operator',''),'coords':coords})
h=H(); h.apply_file(PBF, locations=True)
json.dump({'nodes':h.nodes,'ways':h.ways}, open('/tmp/rail/data/rail_raw.json','w'))
print('nodes',len(h.nodes),'ways',len(h.ways))
c=collections.Counter(n['railway'] for n in h.nodes); print(c.most_common())
cw=collections.Counter((w['railway'],w['service'],w['usage']) for w in h.ways); print(cw.most_common(15))
