
# Fetch the CSE public data used by the daily videos. Usage: python fetch_data.py [outdir]
import json, os, sys, time, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
OUT=sys.argv[1] if len(sys.argv)>1 else "/workspace/cse-ops-room/data"
os.makedirs(OUT,exist_ok=True)
H={"Content-Type":"application/x-www-form-urlencoded","User-Agent":"Mozilla/5.0","Referer":"https://www.cse.lk/","Origin":"https://www.cse.lk"}
def post(ep,data=None,tries=3):
    for k in range(tries):
        try:
            req=urllib.request.Request("https://www.cse.lk/api/"+ep,data=urllib.parse.urlencode(data or {}).encode(),headers=H,method="POST")
            with urllib.request.urlopen(req,timeout=30) as r: return json.loads(r.read().decode())
        except Exception as e:
            err=e; time.sleep(2)
    raise err
EPS={"aspiData":None,"snpData":None,"marketSummery":None,"marketStatus":None,"tradeSummary":None,"dailyMarketSummery":None,"allSectors":None,"approvedAnnouncement":None,"topGainers":None,
     "chartData":{"symbol":"ASPI","chartId":"1","period":"1"}}
for ep,d in EPS.items():
    json.dump(post(ep,d),open(os.path.join(OUT,ep+".json"),"w"))
    print("ok",ep)
# stock -> sector mapping from companyProfile (reqComSumInfo[0].sector); cached, only new symbols fetched
MAP=os.path.join(os.path.dirname(OUT.rstrip("/")) or ".","sector_map.json")
mp=json.load(open(MAP)) if os.path.exists(MAP) else {}
syms=[x["symbol"] for x in json.load(open(os.path.join(OUT,"tradeSummary.json")))["reqTradeSummery"]]
need=[s for s in syms if s not in mp]
def one(s):
    try:
        d=post("companyProfile",{"symbol":s}); i=(d.get("reqComSumInfo") or [{}])[0]; return s,i.get("sector")
    except Exception: return s,None
with ThreadPoolExecutor(4) as ex:
    for s,sec in ex.map(one,need):
        if sec: mp[s]=sec
json.dump(mp,open(MAP,"w"),indent=0)
print("sector map:",len(mp),"symbols; fetched",len(need),"; missing",len([s for s in syms if s not in mp]))
