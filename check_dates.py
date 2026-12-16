#!/usr/bin/env python3
"""check_dates.py [datadir] [--wait] - makes sure every cse.lk source used by the videos is dated on the trading date.

The trading date is the date (SLT) of aspiData.timestamp.
Checked: marketSummery.tradeDate, snpData.timestamp, dailyMarketSummery (foreign flow: the row for the trading date),
         allSectors[].transactionTime, topGainers[].tradeDate, tradeSummary lastTradedTime (latest trade).

Why: the foreign-flow table (dailyMarketSummery) is published by CSE AFTER the other data. On 16 Dec 2026 the 15:47 SLT
GitHub run still got the 15 Dec row as "today", so Video 1 showed the previous day's foreign figures.

--wait : if ONLY the foreign-flow row is missing for the trading date, refetch dailyMarketSummery every
         FOREIGN_RETRY_S seconds (default 180) until it appears or FOREIGN_WAIT_MAX_S seconds (default 4500 = 75 min)
         have passed. Never falls back to an older day.
Exit codes: 0 all dates match | 5 FOREIGN_DATA_NOT_READY (foreign row for the trading date still missing after the wait)
            | 5 DATE_MISMATCH (another source is dated differently)
Env: ALLOW_STALE=1 (tests on old data): dates are compared with the aspiData date, not with today's date - same rule.
"""
import json, os, sys, time, datetime as dt, urllib.request, urllib.parse
D=(sys.argv[1] if len(sys.argv)>1 else "data_live").rstrip("/")+"/"
WAIT="--wait" in sys.argv
tz=dt.timezone(dt.timedelta(hours=5,minutes=30))
RETRY=int(os.environ.get("FOREIGN_RETRY_S","180")); MAXW=int(os.environ.get("FOREIGN_WAIT_MAX_S","4500"))
def day(ms): return dt.datetime.fromtimestamp(ms/1000,tz).date()
def log(m): print("[check_dates %s] %s"%(dt.datetime.now(tz).strftime("%H:%M:%S"),m),flush=True)
def refetch_foreign():
    H={"Content-Type":"application/x-www-form-urlencoded","User-Agent":"Mozilla/5.0","Referer":"https://www.cse.lk/","Origin":"https://www.cse.lk"}
    req=urllib.request.Request("https://www.cse.lk/api/dailyMarketSummery",data=b"",headers=H,method="POST")
    with urllib.request.urlopen(req,timeout=30) as r: d=json.loads(r.read().decode())
    json.dump(d,open(D+"dailyMarketSummery.json","w")); return d
def rows(dms):
    out=[]
    for g in dms if isinstance(dms,list) else []:
        for x in (g if isinstance(g,list) else [g]):
            if isinstance(x,dict) and x.get("tradeDate"): out.append(x)
    return out
def foreign_row(T):
    try: R=rows(json.load(open(D+"dailyMarketSummery.json")))
    except Exception: return None,[]
    m=[x for x in R if day(x["tradeDate"])==T]
    return (m[0] if m else None),[str(day(x["tradeDate"])) for x in R]
T=day(json.load(open(D+"aspiData.json"))["timestamp"])
# 1) foreign flow: wait for the trading date's row
t0=time.time(); tries=0
while True:
    fr,have=foreign_row(T)
    if fr: break
    if not WAIT or time.time()-t0+RETRY>MAXW:
        log("FOREIGN_DATA_NOT_READY: dailyMarketSummery has no row for the trading date %s (rows: %s) after %d s / %d retries. NO VIDEO - stale foreign figures are never used."%(T,", ".join(have),int(time.time()-t0),tries)); sys.exit(5)
    tries+=1; log("foreign flow for %s not published yet (rows: %s) - retry %d in %d s"%(T,", ".join(have),tries,RETRY))
    time.sleep(RETRY)
    try: refetch_foreign()
    except Exception as e: log("refetch failed: %r"%e)
if tries: log("foreign flow for %s arrived after %d s / %d retries"%(T,int(time.time()-t0),tries))
json.dump(dict(trading_date=str(T),foreign_trade_date=str(day(fr["tradeDate"])),foreign_retries=tries,waited_s=int(time.time()-t0)),open(D+"dates_checked.json","w"))
# 2) all other dated sources must be on the trading date
bad=[]
def chk(name,d):
    if d!=T: bad.append("%s dated %s"%(name,d))
try: chk("marketSummery.tradeDate",day(json.load(open(D+"marketSummery.json"))["tradeDate"]))
except Exception as e: bad.append("marketSummery unreadable %r"%e)
try: chk("snpData.timestamp",day(json.load(open(D+"snpData.json"))["timestamp"]))
except Exception as e: bad.append("snpData unreadable %r"%e)
try:
    ss=[x["transactionTime"] for x in json.load(open(D+"allSectors.json")) if x.get("transactionTime")]
    if ss: chk("allSectors.transactionTime",day(max(ss)))
except Exception as e: bad.append("allSectors unreadable %r"%e)
try:
    tg=[x["tradeDate"] for x in json.load(open(D+"topGainers.json")) if isinstance(x,dict) and x.get("tradeDate")]
    if tg: chk("topGainers.tradeDate",day(max(tg)))
except Exception as e: pass
try:
    lt=[x["lastTradedTime"] for x in json.load(open(D+"tradeSummary.json"))["reqTradeSummery"] if x.get("lastTradedTime")]
    if lt: chk("tradeSummary.lastTradedTime",day(max(lt)))
except Exception as e: bad.append("tradeSummary unreadable %r"%e)
prev=[x for x in rows(json.load(open(D+"dailyMarketSummery.json"))) if day(x["tradeDate"])<T]
if bad:
    log("DATE_MISMATCH: trading date %s but "%T+"; ".join(bad)+". NO VIDEO."); sys.exit(5)
log("DATES OK: trading date %s | foreign flow row %s (bought %.1fM, sold %.1fM) | previous row %s | all sources match"%(T,day(fr["tradeDate"]),fr["equityForeignPurchase"]/1e6,fr["equityForeignSales"]/1e6,day(prev[0]["tradeDate"]) if prev else "-"))
