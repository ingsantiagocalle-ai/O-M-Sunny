import json,bisect,collections
from datetime import datetime,timezone,timedelta
TZ=timezone(timedelta(hours=-5))
S=int(datetime(2026,6,1,tzinfo=TZ).timestamp()*1000); E=int(datetime(2026,12,8,tzinfo=TZ).timestamp()*1000)
sites=json.load(open('sites.json')); red=json.load(open('red_events.json')); gwa=json.load(open('gw_act.json'))
def f(x):
    try: v=float(x); return v
    except: return None
inv={}
def load(name):
    if name in inv: return inv[name]
    d=json.load(open('inv/%s.json'%name)); s={}
    for k,v in d.items(): s[k]=sorted(((p['ts'],p['value']) for p in v))
    inv[name]=s; return s
def series_in(s,k,a,b):
    arr=s.get(k,[]); ts=[t for t,_ in arr]
    i=bisect.bisect_right(ts,a); j=bisect.bisect_left(ts,b)
    return arr[i:j]
def last_before(s,k,t):
    arr=s.get(k,[]); ts=[x for x,_ in arr]; i=bisect.bisect_left(ts,t)
    return arr[i-1] if i>0 else None
outages=[]
for gw,g in sites.items():
    if not gw.isdigit(): continue
    ev=[e for e in red[gw]['events'] if e['value'] in('po','pr')]
    days=[x for x in red[gw]['vcount'] if int(x['value'])>0]
    start=days[0]['ts'] if days else S
    # pair
    i=0
    while i<len(ev):
        if ev[i]['value']=='po':
            po=ev[i]['ts']; pr=None
            if i+1<len(ev) and ev[i+1]['value']=='pr': pr=ev[i+1]['ts']; i+=1
            if S<=po<E and po>=start: outages.append({'gw':gw,'po':po,'pr':pr})
        i+=1
for o in outages:
    g=sites[o['gw']]; po,pr=o['po'],o['pr']
    o['dur_s']=(pr-po)/1000 if pr else None
    best=None
    for d in g['inv']:
        s=load(d['name'])
        vg=series_in(s,'voltGridA',po+5000,(pr or po)+0) 
        if best is None or len(vg)>len(best[1]): best=(d,vg,s)
    d,vg,s=best
    o['inv']=d['name']; o['brand']=d['brand'] or ('DEYE' if d['name'][0].isdigit() else 'LIVOLTEK')
    eps=dict(series_in(s,'voltEpsA',po+5000,pr or po)); vout=dict(series_in(s,'voltageA',po+5000,pr or po))
    gB=dict(series_in(s,'voltGridB',po+5000,pr or po)); gC=dict(series_in(s,'voltGridC',po+5000,pr or po))
    sup=lost=fail=gridpresent=0
    for t,v in vg:
        gv=max([x for x in [f(v),f(gB.get(t)),f(gC.get(t))] if x is not None] or [0])
        ov=f(eps.get(t)); ov = ov if ov is not None else f(vout.get(t))
        if gv<20:
            lost+=1
            if ov is not None and ov>=90: sup+=1
            else: fail+=1
        else: gridpresent+=1
    o['n_samples']=len(vg); o['n_sup']=sup; o['n_fail']=fail; o['n_grid']=gridpresent
    soc=last_before(s,'BattSOC',po); o['soc0']=f(soc[1]) if soc and po-soc[0]<3600e3 else None
    socs=[f(v) for _,v in series_in(s,'BattSOC',po,pr or po) if f(v) is not None]
    o['soc_min']=min(socs) if socs else None
    act=[v for _,v in series_in(s,'activityState',po,(pr or po)+120000)]
    o['inv_offline']=any(v in('offline','noResponse') for v in act)
    ga=[e for e in gwa.get(o['gw'],[]) if po-60000<=e['ts']<=(pr or po)+120000]
    o['gw_offline']=any(e['value']=='offline' for e in ga)
    # was the inverter alive (any telemetry) in the 2 h before?
    lb=last_before(s,'voltGridA',po); o['inv_alive']=bool(lb and po-lb[0]<2*3600e3)
    if pr is None: c='sin_cierre'
    elif sup and not fail: c='efectivo'
    elif fail and not sup: c='falla'
    elif sup and fail: c='parcial'
    elif gridpresent: c='no_percibido'
    elif not o['inv_alive']: c='inversor_sin_datos'
    elif o['inv_offline'] or o['gw_offline']: c='sin_com'
    else: c='sin_muestra'
    o['cls']=c
json.dump(outages,open('outages.json','w'))
C=collections.Counter(o['cls'] for o in outages); print(len(outages),C)
def b(d):
    if d is None: return 'NA'
    return '<1m' if d<60 else '1-5m' if d<300 else '5-15m' if d<900 else '15-60m' if d<3600 else '>1h'
T=collections.defaultdict(collections.Counter)
for o in outages: T[b(o['dur_s'])][o['cls']]+=1
for k in ['<1m','1-5m','5-15m','15-60m','>1h','NA']: print(k,dict(T[k]))
