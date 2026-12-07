import mt,json,os
from datetime import datetime,timezone
from concurrent.futures import ThreadPoolExecutor
sites=json.load(open('sites.json'))
K='invrun,invstate,voltGridA,voltGridB,voltGridC,voltEpsA,voltageA,BattSOC,BattPower,LoadPower_LV,LoadPower_DY,powerAEg,event,activityState'
months=[(2026,m) for m in range(6,13)]
def bounds(y,m):
    a=datetime(y,m,1,5,tzinfo=timezone.utc); b=datetime(y+(m==12),(m%12)+1,1,5,tzinfo=timezone.utc)
    if m==12: b=datetime(2026,12,8,5,tzinfo=timezone.utc)
    return int(a.timestamp()*1000),int(b.timestamp()*1000)
jobs=[(g['gw'],i['name'],i['id']) for g in sites.values() if g['gw'].isdigit() for i in g['inv']]
os.makedirs('inv',exist_ok=True)
def fetch(j):
    gw,name,id=j; out={}
    for y,m in months:
        a,b=bounds(y,m)
        d=mt.get('/api/plugins/telemetry/DEVICE/%s/values/timeseries'%id,{'keys':K,'startTs':a,'endTs':b,'limit':50000,'agg':'NONE'})
        for k,v in d.items(): out.setdefault(k,[]).extend(v)
    json.dump(out,open('inv/%s.json'%name,'w'))
    return name,sum(len(v) for v in out.values())
with ThreadPoolExecutor(6) as ex:
    for r in ex.map(fetch,jobs): print(r)
