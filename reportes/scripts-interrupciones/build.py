import json,collections
rows=[r for r in json.load(open('rows2.json')) if r['po']<'2026-12-01']; sites=json.load(open('sites.json'))
slim=[[r['gw'],r['casa'],r['zone'],r['model'],r['po'],r['dur_min'],r['soc0'],r['cls'],r['ev']] for r in rows]
houses=[]
for gw,g in sites.items():
    if gw.isdigit():
        inv=[r['model'] for r in rows if r['gw']==gw]
        houses.append([gw,g['casa'],g['zone'],collections.Counter(inv).most_common(1)[0][0] if inv else ''])
html=open('template.html').read().replace('__DATA__',json.dumps(slim,separators=(',',':'))).replace('__HOUSES__',json.dumps(houses,ensure_ascii=False))
open('/home/user/O-M-Sunny/reportes/interrupciones-sunny-2026-06-01_2026-11-30.html','w').write(html)
print(len(html))
