#!/usr/bin/env python3
"""check_data.py [datadir] - decides whether a video should be made today.
Exit codes: 0 OK | 3 NO_TRADING_DAY (data not from today: weekend / public holiday / CSE closed) | 4 MARKET_STILL_OPEN | 5 INVALID_DATA
Env: ALLOW_STALE=1 skips the 'data is from today' test (used for dry runs on old data)."""
import json, os, sys, math, datetime as dt
D=(sys.argv[1] if len(sys.argv)>1 else "data_live").rstrip("/")+"/"
tz=dt.timezone(dt.timedelta(hours=5,minutes=30)); today=dt.datetime.now(tz).date()
J=lambda n: json.load(open(D+n+".json"))
def fail(code,msg): print(("NO_TRADING_DAY" if code==3 else "MARKET_STILL_OPEN" if code==4 else "INVALID_DATA")+": "+msg); sys.exit(code)
try:
    asp=J("aspiData"); snp=J("snpData"); ms=J("marketSummery"); st=J("marketStatus"); ts=J("tradeSummary")["reqTradeSummery"]; secs=J("allSectors"); dm=J("dailyMarketSummery")[0][0]; ld=J("turnoverLeaders")
except Exception as e: fail(5,"missing/unreadable file: %r"%e)
d=dt.datetime.fromtimestamp(asp["timestamp"]/1000,tz).date()
if d!=today and os.environ.get("ALLOW_STALE")!="1": fail(3,"latest market data is dated %s but today is %s - no trading today (weekend/holiday) - NO VIDEO."%(d,today))
if "closed" not in str(st.get("status","")).lower() and os.environ.get("ALLOW_STALE")!="1": fail(4,"marketStatus=%r - run after the close (14:30 SLT; suggested 15:30)."%st.get("status"))
nums=[asp["value"],asp["change"],asp["percentage"],snp["value"],snp["change"],snp["percentage"],ms["tradeVolume"],ms["trades"],ms["shareVolume"],dm["equityForeignPurchase"],dm["equityForeignSales"]]
if any((x is None) or (isinstance(x,float) and (math.isnan(x) or math.isinf(x))) for x in nums): fail(5,"NaN/None in headline numbers")
traded=[x for x in ts if (x.get("tradevolume") or 0)>0]
if len(traded)<100: fail(5,"only %d traded stocks in tradeSummary (expected ~280)"%len(traded))
if ms["tradeVolume"]<=0: fail(5,"turnover is zero")
if len([s for s in secs if s["name"] not in ("S&P SL20","ALL SHARE PRICE INDEX")])!=20: fail(5,"expected 20 sector indices, got a different number")
if len(ld)<5: fail(5,"turnoverLeaders has fewer than 5 rows")
mp=json.load(open("sector_map.json")); miss=[x["symbol"] for x in traded if x["symbol"] not in mp]
if len(miss)>0.05*len(traded): fail(5,"sector map misses %d of %d traded stocks"%(len(miss),len(traded)))
print("DATA OK: market date %s | ASPI %.2f (%+.2f) | %d stocks traded | %d without sector"%(d,asp["value"],asp["change"],len(traded),len(miss)))
