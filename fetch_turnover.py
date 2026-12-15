
# Adds per-stock total turnover (incl. crossings) for the likely top names via companyInfoSummery.tdyTurnover
import json, sys, os, urllib.request, urllib.parse, time
from concurrent.futures import ThreadPoolExecutor
D=sys.argv[1] if len(sys.argv)>1 else "/workspace/cse-ops-room/data_live"
H={"Content-Type":"application/x-www-form-urlencoded","User-Agent":"Mozilla/5.0","Referer":"https://www.cse.lk/"}
def post(ep,data):
    for k in range(3):
        try:
            req=urllib.request.Request("https://www.cse.lk/api/"+ep,data=urllib.parse.urlencode(data).encode(),headers=H,method="POST")
            with urllib.request.urlopen(req,timeout=30) as r: return json.loads(r.read().decode())
        except Exception as e: err=e; time.sleep(2)
    raise err
ts=json.load(open(os.path.join(D,"tradeSummary.json")))["reqTradeSummery"]
def est(x): return (x["turnover"] or 0)+max(0,(x.get("crossingVolume") or 0)-(x.get("sharevolume") or 0))*(x["price"] or 0)
cand=sorted(ts,key=lambda x:-est(x))[:30]
def one(x):
    i=post("companyInfoSummery",{"symbol":x["symbol"]}).get("reqSymbolInfo") or {}
    return dict(symbol=x["symbol"],name=x["name"],turnover=i.get("tdyTurnover"),pct=x["percentageChange"],price=x["price"])
with ThreadPoolExecutor(4) as ex: rows=list(ex.map(one,cand))
rows=[r for r in rows if r["turnover"]]
rows.sort(key=lambda r:-r["turnover"])
json.dump(rows,open(os.path.join(D,"turnoverLeaders.json"),"w"),indent=0)
for r in rows[:8]: print(r["symbol"],r["turnover"],round(r["pct"],2))
