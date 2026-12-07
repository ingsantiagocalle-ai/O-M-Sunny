import mt,json
from datetime import datetime,timezone
from concurrent.futures import ThreadPoolExecutor
S=int(datetime(2026,6,1,5,tzinfo=timezone.utc).timestamp()*1000); E=int(datetime(2026,12,8,5,tzinfo=timezone.utc).timestamp()*1000)
sites=json.load(open('sites.json'))
def red(g):
    m=g['red'][0]
    d=mt.get('/api/plugins/telemetry/DEVICE/%s/values/timeseries'%m['id'],{'keys':'event','startTs':S,'endTs':E,'limit':100000,'agg':'NONE'})
    c=mt.get('/api/plugins/telemetry/DEVICE/%s/values/timeseries'%m['id'],{'keys':'voltageA','startTs':S,'endTs':E,'agg':'COUNT','interval':86400000,'limit':1000})
    return g['gw'],{'events':sorted(d.get('event',[]),key=lambda x:x['ts']),'vcount':sorted(c.get('voltageA',[]),key=lambda x:x['ts'])}
with ThreadPoolExecutor(6) as ex: res=dict(ex.map(red,sites.values()))
json.dump(res,open('red_events.json','w'))
for gw,r in res.items():
    days=[x for x in r['vcount'] if int(x['value'])>0]
    po=sum(1 for e in r['events'] if e['value']=='po')
    f=datetime.fromtimestamp(days[0]['ts']/1000).date() if days else None; l=datetime.fromtimestamp(days[-1]['ts']/1000).date() if days else None
    print(gw,sites[gw]['zone'][:14],sites[gw]['casa'],'days',len(days),f,l,'po',po)
