import mt,json,collections
from datetime import datetime,timezone
rows=json.load(open('devices.json'))
S=int(datetime(2026,6,1,5,tzinfo=timezone.utc).timestamp()*1000); E=int(datetime(2026,12,8,5,tzinfo=timezone.utc).timestamp()*1000)
gws={}
for r in rows:
    ef=r['latest']['ENTITY_FIELD']; at={k:v['value'] for k,v in r['latest'].get('ATTRIBUTE',{}).items()}
    if ef['type']['value']=='pulsar':
        a={x['key']:x['value'] for x in mt.get('/api/plugins/telemetry/DEVICE/%s/values/attributes'%r['entityId']['id'])}
        gws[ef['name']['value']]={'gw':ef['name']['value'],'casa':a.get('spcus'),'zone':a.get('zone'),'city':a.get('city'),'serie':a.get('spgwserie'),'meters':list((a.get('meter') or {}).keys()),'red':[],'solar':[],'inv':[]}
# map by gateway attr (may be gw name or serie)
alias={}
for g in gws.values():
    alias[g['gw']]=g['gw']
    if g['serie']: alias[g['serie']]=g['gw']
orph=[]
for r in rows:
    ef=r['latest']['ENTITY_FIELD']; at={k:v['value'] for k,v in r['latest'].get('ATTRIBUTE',{}).items()}
    t=ef['type']['value']
    if t=='pulsar': continue
    g=alias.get(at.get('gateway'))
    d={'name':ef['name']['value'],'id':r['entityId']['id'],'brand':at.get('invbrand'),'model':at.get('invmodel')}
    if not g: orph.append((t,d['name'],at.get('gateway'))); continue
    key='inv' if t=='inverter' else at.get('mettype')
    gws[g][key].append(d)
print('orphans',orph)
json.dump(gws,open('sites.json','w'),indent=1)
for g in sorted(gws.values(),key=lambda x:(x['zone'] or '',x['casa'] or '')):
    print(g['gw'],g['serie'],g['zone'],g['casa'],[d['name'] for d in g['red']],[(d['name'],d['brand']) for d in g['inv']])
