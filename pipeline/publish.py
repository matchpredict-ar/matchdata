import json,sys,base64,urllib.request
T=open('.ghtoken').read().strip(); R='matchpredict-ar/matchdata'
def req(m,p,b=None):
    r=urllib.request.Request('https://api.github.com/repos/%s/%s'%(R,p),data=json.dumps(b).encode() if b else None,method=m,headers={'Authorization':'token '+T,'Accept':'application/vnd.github+json'})
    return json.load(urllib.request.urlopen(r))
def put(path,local):
    sha=None
    try: sha=req('GET','contents/'+path)['sha']
    except Exception: pass
    b={'message':'update '+path,'content':base64.b64encode(open(local,'rb').read()).decode()}
    if sha: b['sha']=sha
    req('PUT','contents/'+path,b)
if __name__=='__main__':
    for f in sys.argv[1:]: put(f,f)
    print('published')
