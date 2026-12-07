import json
def intervals(ev):
    ev=[e for e in ev if e['value'] in('po','pr')];out=[];i=0
    while i<len(ev):
        if ev[i]['value']=='po' and i+1<len(ev) and ev[i+1]['value']=='pr': out.append((ev[i]['ts'],ev[i+1]['ts']));i+=2
        else: i+=1
    return out
