import json
rows=json.load(open('mrows.json'));extra=json.load(open('mextra.json'));sites=json.load(open('sites.json'))
slim=[[r['gw'],r['casa'],r['zone'],r['model'],r['po'],r['dur'],r['dark'],r['cls'],r['ev'],r['scuts']] for r in rows]
mod={r['gw']:r['model'] for r in rows}
houses=[[gw,g['casa'],g['zone'],mod.get(gw,'')] for gw,g in sites.items() if gw.isdigit()]
ex=[[e['gw'],e['po'],e['dur']] for e in extra]
h=open('template2.html').read().replace('__DATA__',json.dumps(slim,separators=(',',':'))).replace('__EXTRA__',json.dumps(ex,separators=(',',':'))).replace('__HOUSES__',json.dumps(houses,ensure_ascii=False))
open('/home/user/O-M-Sunny/reportes/interrupciones-sunny-2026-06-01_2026-11-30.html','w').write(h);print(len(h))
