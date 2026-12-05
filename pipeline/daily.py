"""python3 daily.py YYYY-MM-DD : add that day's matches (top leagues, cap 10) to data.json with Poisson estimates.
Arabic team names come from names.json (team id -> Arabic); missing ones are printed as NEEDNAME and must be added."""
import json,sys,math,datetime,urllib.request,re
K=open('.apikey').read().strip()
LG={200:'البطولة الاحترافية المغربية',186:'الرابطة المحترفة الجزائرية',307:'دوري روشن السعودي',301:'دوري أدنوك للمحترفين',305:'دوري نجوم قطر',39:'الدوري الإنجليزي',140:'الدوري الإسباني',2:'دوري أبطال أوروبا',135:'الدوري الإيطالي',78:'الدوري الألماني',61:'الدوري الفرنسي',3:'الدوري الأوروبي'}
PRI=[2,39,140,135,78,61,3,307,301,305,200]   # 186 excluded unless added by hand
def api(p):
    import time; time.sleep(7)
    r=urllib.request.Request('https://v3.football.api-sports.io/'+p,headers={'x-apisports-key':K}); return json.load(urllib.request.urlopen(r))
def pois(l,k): return math.exp(-l)*l**k/math.factorial(k)
def probs(lh,la):
    h=d=a=0;best=(0,0,0)
    for i in range(9):
        for j in range(9):
            p=pois(lh,i)*pois(la,j)
            if i>j:h+=p
            elif i==j:d+=p
            else:a+=p
            if p>best[2]:best=(i,j,p)
    s=h+d+a;H,D,A=[round(100*x/s) for x in (h,d,a)]
    D+=100-H-D-A
    return [H,D,A],best[:2]
def stat(fid):
    p=api('predictions?fixture=%s'%fid)['response'][0]['teams']
    g=lambda t,v:(float(t['league']['goals']['for']['average'][v] or 0),float(t['league']['goals']['against']['average'][v] or 0))
    return g(p['home'],'home'),g(p['away'],'away')
def markup(m):
    p=m['p'];i,j=m['ms']
    tip='تعادل' if i==j else ('فوز '+m['home']['n'] if i>j else 'فوز '+m['away']['n'])
    k=datetime.datetime.utcfromtimestamp(m['ts']).strftime('%Y-%m-%dT%H:%M:%S+00:00')
    return ('<div class="match-data" data-league="%s" data-home="%s" data-away="%s" data-home-logo="%s" data-away-logo="%s" data-kickoff="%s" data-p1="%d" data-px="%d" data-p2="%d" data-score="%d-%d" data-tip="%s" data-xg1="%.2f" data-xg2="%.2f"></div>'
        %(m['league'],m['home']['n'],m['away']['n'],m['home']['l'],m['away']['l'],k,p[0],p[1],p[2],i,j,tip,m['xg'][0],m['xg'][1]))
if __name__=='__main__':
    date=sys.argv[1]
    d=json.load(open('data.json')); names=json.load(open('names.json')); have={m['id'] for m in d['matches']}
    fx=api(f'fixtures?date={date}&timezone=UTC')['response']
    cand=[f for f in fx if f['league']['id'] in LG and f['league']['id'] in PRI+[int(x) for x in sys.argv[2:]] and str(f['fixture']['id']) not in have]
    key=lambda f:((PRI+[int(x) for x in sys.argv[2:]]).index(f['league']['id']),f['fixture']['timestamp'])
    cand.sort(key=key); out=[]
    for f in cand[:10]:
        lg,se=f['league']['id'],f['league']['season'];h,a=f['teams']['home'],f['teams']['away']
        (hf,ha),(af,aa)=stat(f['fixture']['id'])
        lh=max(.3,(hf+aa)/2);la=max(.3,(af+ha)/2);p,ms=probs(lh,la)
        nm=lambda t:names.get(str(t['id']))
        for t in (h,a):
            if not nm(t): print('NEEDNAME',t['id'],t['name'])
        m={'id':str(f['fixture']['id']),'league':LG[lg],'ts':f['fixture']['timestamp'],'home':{'n':nm(h) or h['name'],'l':h['logo']},'away':{'n':nm(a) or a['name'],'l':a['logo']},'p':p,'ms':list(ms),'xg':[round(lh,2),round(la,2)],'status':'NS','score':None,'correct':None,'article':None}
        d['matches'].append(m);out.append(m);print(m['id'],m['league'],m['home']['n'],m['away']['n'],p,ms,m['xg'])
    d['updated']=datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')
    json.dump(d,open('data.json','w'),ensure_ascii=False,separators=(',',':'))
