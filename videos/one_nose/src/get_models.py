import json,sys,urllib.request,os,time,concurrent.futures as cf
def go(a):
    n,u=a.split('=')
    if os.path.exists(n+'.glb'): return n,'have'
    try:
        m=json.load(urllib.request.urlopen('https://api.sketchfab.com/v3/models/'+u,timeout=40))
        d=json.load(urllib.request.urlopen(f'https://api.sketchfab.com/v3/models/{u}/download',timeout=40))
        urllib.request.urlretrieve(d['glb']['url'],n+'.glb')
        json.dump(dict(name=m['name'],author=m['user']['displayName'],license=m['license']['label'],url=m['viewerUrl']),open(n+'.json','w'))
        return n,os.path.getsize(n+'.glb')//1000000,m['license']['label']
    except Exception as e: return n,repr(e)[:100]
with cf.ThreadPoolExecutor(6) as p:
    for r in p.map(go,sys.argv[1:]): print(*r)
