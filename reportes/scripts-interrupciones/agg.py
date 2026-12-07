import json,collections
rows=json.load(open('rows.json')); sites=json.load(open('sites.json'))
devs=json.load(open('devices.json'))
model={r['latest']['ENTITY_FIELD']['name']['value']:(r['latest'].get('ATTRIBUTE',{}).get('invmodel',{}).get('value') or '').strip() for r in devs}
for r in rows:
    if r['cls'] in('inv_off','no_percibido'): r['cls']='nd'
    m=model.get(r['inv'],'')
    r['model']=('Livoltek HP3-10K' if '10K' in m and r['brand']=='LIVOLTEK' else 'Livoltek HP3-15K' if r['brand']=='LIVOLTEK' else 'Deye SUN-15K' if r['brand']=='DEYE' else r['brand'])
C=collections.Counter(r['cls'] for r in rows); print(C)
eff=C['efectivo']; ag=C['agotado']; sv=C['sin_verif']
print('verif',eff/(eff+ag),'cons',eff/(eff+ag+sv))
print('hours',sum(r['dur_min'] for r in rows)/60, {k:round(sum(r['dur_min'] for r in rows if r['cls']==k)/60,1) for k in C})
print(collections.Counter(r['model'] for r in rows))
ev=collections.defaultdict(list)
for r in rows: ev[r['ev']].append(r)
big=sorted(ev.values(),key=lambda L:-max(x['dur_min'] for x in L)*len(L))[:5]
for L in big: print(L[0]['po'],L[0]['zone'],len(L),max(x['dur_min'] for x in L),collections.Counter(x['cls'] for x in L))
# houses with agotado
print(collections.Counter((r['casa'],r['zone']) for r in rows if r['cls']=='agotado').most_common(15))
print(collections.Counter((r['casa'],r['zone']) for r in rows if r['cls']=='sin_verif').most_common(15))
json.dump(rows,open('rows2.json','w'))
