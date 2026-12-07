import mt,json
from datetime import datetime,timezone
from concurrent.futures import ThreadPoolExecutor
S=int(datetime(2026,6,1,5,tzinfo=timezone.utc).timestamp()*1000); E=int(datetime(2026,12,1,5,tzinfo=timezone.utc).timestamp()*1000)
sites=json.load(open('sites.json'))
def sol(g):
    out=[]
    for m in g['solar']:
        d=mt.get('/api/plugins/telemetry/DEVICE/%s/values/timeseries'%m['id'],{'keys':'event','startTs':S,'endTs':E,'limit':100000,'agg':'NONE'})
        c=mt.get('/api/plugins/telemetry/DEVICE/%s/values/timeseries'%m['id'],{'keys':'voltageA','startTs':S,'endTs':E,'agg':'COUNT','interval':86400000,'limit':1000})
        out.append({'name':m['name'],'events':sorted(d.get('event',[]),key=lambda x:x['ts']),'vcount':sorted(c.get('voltageA',[]),key=lambda x:x['ts'])})
    return g['gw'],out
with ThreadPoolExecutor(6) as ex: res=dict(ex.map(sol,[g for g in sites.values() if g['gw'].isdigit()]))
json.dump(res,open('solar_events.json','w'))
for gw,L in sorted(res.items()):
    for s in L:
        days=sum(1 for x in s['vcount'] if int(x['value'])>0)
        print(gw,sites[gw]['casa'],s['name'],'days',days,'po',sum(e['value']=='po' for e in s['events']),'pr',sum(e['value']=='pr' for e in s['events']))
