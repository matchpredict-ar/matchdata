import json,sys,urllib.request,datetime
K=open('.apikey').read().strip()
def api(path):
    r=urllib.request.Request('https://v3.football.api-sports.io/'+path,headers={'x-apisports-key':K})
    return json.load(urllib.request.urlopen(r))
d=json.load(open('data.json'))
date=sys.argv[1]
fx={str(f['fixture']['id']):f for f in api(f'fixtures?date={date}&timezone=UTC')['response']}
out=[]
for m in d['matches']:
    f=fx.get(m['id'])
    if not f: continue
    st=f['fixture']['status']['short']
    if st in('FT','AET','PEN'):
        h,a=f['goals']['home'],f['goals']['away']
        m['status']='FT'; m['score']=[h,a]
        p=m['p']; pred=max(range(3),key=lambda i:p[i]); real=0 if h>a else (1 if h==a else 2)
        m['correct']=(pred==real); out.append((m['id'],h,a,m['correct'],m['article']))
    else: print('not finished',m['id'],st)
d['updated']=datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')
json.dump(d,open('data.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(out,open('res_%s.json'%date,'w'))
for o in out: print(o)
