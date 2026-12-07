import json,collections
from datetime import datetime,timezone,timedelta
from pair import intervals
TZ=timezone(timedelta(hours=-5))
E=int(datetime(2026,12,1,tzinfo=TZ).timestamp()*1000)
sites=json.load(open('sites.json'));red=json.load(open('red_events.json'));sol=json.load(open('solar_events.json'))
devs=json.load(open('devices.json'))
model={r['latest']['ENTITY_FIELD']['name']['value']:(r['latest'].get('ATTRIBUTE',{}).get('invmodel',{}).get('value') or '').strip() for r in devs}
def mdl(g):
    names=[i for i in g['inv']]
    # prefer inverter used before
    for i in g['inv']:
        b=i['brand'] or ('DEYE' if i['name'][0].isdigit() else 'LIVOLTEK'); m=model.get(i['name'],'')
        lab='Livoltek HP3-10K' if (b=='LIVOLTEK' and '10K' in m) else 'Livoltek HP3-15K' if b=='LIVOLTEK' else 'Deye SUN-15K'
        return lab
prev={r['gw']:r['model'] for r in json.load(open('rows2.json'))}
day=lambda t:datetime.fromtimestamp(t/1000,TZ).strftime('%Y-%m-%d')
rows=[];extra=[]
TOL_B,TOL_A=60e3,120e3
for gw,g in sites.items():
    if not gw.isdigit(): continue
    rdays={day(x['ts']+5*3600e3) for x in red[gw]['vcount'] if int(x['value'])>0}
    start=min(x['ts'] for x in red[gw]['vcount'] if int(x['value'])>0)
    S=max(sol[gw],key=lambda x:len(x['events']))
    sdays={day(x['ts']+5*3600e3) for x in S['vcount'] if int(x['value'])>0}
    si=intervals(S['events']); gi=[(a,b) for a,b in intervals(red[gw]['events']) if start<=a<E]
    used=set()
    prev_hi=0
    for k,(a,b) in enumerate(gi):
        nxt=gi[k+1][0] if k+1<len(gi) else 1e18
        lo=max(a-TOL_B,prev_hi); hi=min(b+TOL_A,max(b,nxt-TOL_B)); prev_hi=hi
        ov=[(x,y) for x,y in si if x<hi and y>lo]
        for o in ov: used.add(o)
        gd=(b-a)/1000; dark=sum(max(0,min(y,hi)-max(x,lo))/1000 for x,y in ov); pre=any(x<a-300e3 for x,_ in ov)
        if day(a) not in sdays and not ov: cls='sin_dato'
        elif not ov: cls='total'
        elif pre: cls='sistema_off'
        elif dark<=60: cls='parpadeo'
        elif dark>=0.9*gd: cls='sin_respaldo'
        else: cls='parcial'
        # delay from grid loss to solar loss (for parcial / sin_respaldo)
        delay=(min(x for x,_ in ov)-a)/1000 if ov else None
        rows.append({'gw':gw,'casa':g['casa'],'zone':g['zone'],'model':prev.get(gw) or mdl(g),'po':datetime.fromtimestamp(a/1000,TZ).strftime('%Y-%m-%d %H:%M:%S'),
            'dur':round(gd/60,3),'dark':round(dark/60,3),'cls':cls,'delay':delay,'nsol':len(ov),'scuts':[round((min(y,hi)-max(x,lo))/1000) for x,y in ov]})
    for x,y in si:
        if (x,y) not in used and start<=x<E: extra.append({'gw':gw,'po':datetime.fromtimestamp(x/1000,TZ).strftime('%Y-%m-%d %H:%M:%S'),'dur':round((y-x)/60000,3)})
# group events per zone
byz=collections.defaultdict(list)
for r in rows: byz[r['zone']].append(r)
gid=0
for z,L in byz.items():
    L.sort(key=lambda r:r['po']);cur=None
    for r in L:
        t=datetime.strptime(r['po'],'%Y-%m-%d %H:%M:%S').timestamp()
        if cur is None or t-cur>600: gid+=1;cur=t
        r['ev']=gid
json.dump(rows,open('mrows.json','w'));json.dump(extra,open('mextra.json','w'))
c=collections.Counter(r['cls'] for r in rows);print(len(rows),c)
v=c['total']+c['parpadeo']+c['parcial']+c['sin_respaldo']
print('total',c['total']/v,'total+parpadeo',(c['total']+c['parpadeo'])/v)
gh=sum(r['dur'] for r in rows if r['cls']!='sin_dato')/60; dh=sum(min(r['dark'],r['dur']) for r in rows if r['cls']!='sin_dato')/60
print('grid h',gh,'dark h',dh,'coverage',1-dh/gh, 'dark full',sum(r['dark'] for r in rows)/60)
print('delay parcial', sorted(round(r['delay']/60,1) for r in rows if r['cls']=='parcial')[:40])
print('extra',len(extra),round(sum(e['dur'] for e in extra)/60,1),collections.Counter(e['gw'] for e in extra).most_common(8))
B=collections.defaultdict(collections.Counter)
for r in rows: B['<1m' if r['dur']<1 else '1-5' if r['dur']<5 else '5-15' if r['dur']<15 else '15-60' if r['dur']<60 else '>1h'][r['cls']]+=1
for k,v2 in B.items(): print(k,dict(v2))
