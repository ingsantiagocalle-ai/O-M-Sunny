import os, json, time, requests
BASE=os.environ['METRUM_API_URL'].rstrip('/')
_tok=None
def tok():
    global _tok
    if _tok: return _tok
    r=requests.post(BASE+'/api/auth/login',json={'username':os.environ['METRUM_USERNAME'],'password':os.environ['METRUM_PASSWORD']},timeout=60)
    r.raise_for_status(); _tok=r.json()['token']; return _tok
def H(): return {'Authorization':'Bearer '+tok()}
def get(path,params=None):
    for i in range(5):
        r=requests.get(BASE+path,headers=H(),params=params,timeout=120)
        if r.status_code in (429,500,502,503,504): time.sleep(2*(i+1)); continue
        r.raise_for_status(); return r.json()
    r.raise_for_status()
def post(path,body):
    for i in range(5):
        r=requests.post(BASE+path,headers=H(),json=body,timeout=120)
        if r.status_code in (429,500,502,503,504): time.sleep(2*(i+1)); continue
        r.raise_for_status(); return r.json()
    r.raise_for_status()
def find_all(attrs, ts=None, filt=None):
    out=[];page=0
    while True:
        body={'entityFilter':filt or {'type':'entityType','entityType':'DEVICE'},
              'entityFields':[{'type':'ENTITY_FIELD','key':'name'},{'type':'ENTITY_FIELD','key':'type'},{'type':'ENTITY_FIELD','key':'label'}],
              'latestValues':[{'type':'ATTRIBUTE','key':k} for k in attrs]+[{'type':'TIME_SERIES','key':k} for k in (ts or [])],
              'pageLink':{'page':page,'pageSize':500}}
        d=post('/api/entitiesQuery/find',body); out+=d['data']
        if not d.get('hasNext'): break
        page+=1
    return out
