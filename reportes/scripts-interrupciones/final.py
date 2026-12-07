import json,collections
from datetime import datetime,timezone,timedelta
from analyze import load,series_in,f,last_before
TZ=timezone(timedelta(hours=-5))
O=json.load(open('outages.json')); sites=json.load(open('sites.json'))
LOW=25
for o in O:
    c=o['cls']
    if c=='sin_cierre': o['fc']='excl'; continue
    s=load(o['inv'])
    vg=series_in(s,'voltGridA',o['po'],o['pr']); last=vg[-1][0] if vg else o['po']
    tail=(o['pr']-last)/60000
    sl=last_before(s,'BattSOC',last+1); socl=f(sl[1]) if sl and o['po']-sl[0]<3*3600e3 else None
    o['soc_last']=socl
    if c=='efectivo':
        o['fc']='agotado' if (tail>20 and socl is not None and socl<=LOW) else 'efectivo'
    elif c in('falla','parcial'): o['fc']='falla'
    elif c=='sin_com':
        o['fc']='agotado' if (socl is not None and socl<=LOW) else 'sin_verif'
    elif c=='sin_muestra':
        o['fc']='breve' if o['dur_s']<900 else ('agotado' if (socl is not None and socl<=LOW) else 'sin_verif')
    elif c=='inversor_sin_datos': o['fc']='inv_off'
    elif c=='no_percibido': o['fc']='no_percibido'
print(collections.Counter(o['fc'] for o in O))
O=[o for o in O if o['fc']!='excl']
def bucket(d): return '< 1 min' if d<60 else '1–5 min' if d<300 else '5–15 min' if d<900 else '15–60 min' if d<3600 else '> 1 h'
# group into grid events per zone (po within 10 min)
byz=collections.defaultdict(list)
for o in O: byz[sites[o['gw']]['zone']].append(o)
gid=0
for z,L in byz.items():
    L.sort(key=lambda x:x['po']); cur=None
    for o in L:
        if cur is None or o['po']-cur>10*60000: gid+=1
        cur=o['po'] if cur is None or o['po']-cur>10*60000 else cur
        o['event_id']=gid
rows=[]
for o in O:
    g=sites[o['gw']]
    rows.append({'gw':o['gw'],'casa':g['casa'],'zone':g['zone'],'city':g['city'],'brand':o['brand'],'inv':o['inv'],
      'po':datetime.fromtimestamp(o['po']/1000,TZ).strftime('%Y-%m-%d %H:%M:%S'),'dur_min':round(o['dur_s']/60,2),'bucket':bucket(o['dur_s']),
      'soc0':o['soc0'],'soc_last':o['soc_last'],'cls':o['fc'],'n':o['n_samples'],'ev':o['event_id']})
# models
for gw,g in sites.items():
    pass
json.dump(rows,open('rows.json','w'))
print(len(rows), 'grid events',len({(r['ev']) for r in rows}))
