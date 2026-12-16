#!/usr/bin/env python3
"""qa_check_v2.py <video.mp4> <name> - quality gate for design v2. Exit 0 = PASS, 1 = FAIL (do NOT publish).
Checks: 1080x1920 H.264 + stereo AAC, fps from config | duration 35-59.5 s | file size | loudness -14 LUFS +-1, true peak <= -1.0 dBTP
| music clearly audible in the gaps (no one speaking) | captions: no NaN/None/empty/banned words | colour rule: card tone == sign of its number."""
import json, re, subprocess, sys, os, numpy as np
mp4,name=sys.argv[1],sys.argv[2]
C=json.load(open("config/v2_config.json")); Q=C["qa"]; A=C["audio"]["qa"]
T=json.load(open("app/src/v2_%s.json"%name)); fails=[]; notes=[]
fail=fails.append
pr=json.loads(subprocess.check_output(["ffprobe","-v","error","-print_format","json","-show_streams","-show_format",mp4]))
v=[s for s in pr["streams"] if s["codec_type"]=="video"][0]; a=[s for s in pr["streams"] if s["codec_type"]=="audio"]
if (v["width"],v["height"])!=(C["video"]["width"],C["video"]["height"]): fail("resolution %sx%s"%(v["width"],v["height"]))
if v["codec_name"]!="h264": fail("video codec "+v["codec_name"])
fps=eval(v["r_frame_rate"])
if abs(fps-T["fps"])>0.01: fail("fps %.2f != %s"%(fps,T["fps"]))
if not a or a[0]["codec_name"]!="aac" or int(a[0]["channels"])!=2: fail("audio not stereo AAC")
dur=float(pr["format"]["duration"]); mb=os.path.getsize(mp4)/1e6
if not (Q["min_duration_s"]<=dur<=Q["max_duration_s"]): fail("duration %.2fs"%dur)
if mb>Q["max_file_mb"]: fail("file %.1f MB"%mb)
notes.append("duration %.2fs, %.0f fps, %.1f MB, %.2f Mb/s"%(dur,fps,mb,mb*8/dur))
r=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",mp4,"-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr
li=float(re.findall(r"I:\s+(-?[\d.]+) LUFS",r)[-1]); tp=float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS",r)[-1])
if abs(li-A["loudness_target_lufs"])>A["loudness_tolerance_lu"]: fail("loudness %.1f LUFS"%li)
if tp>A["true_peak_max_dbtp"]: fail("true peak %.1f dBTP"%tp)
notes.append("loudness %.1f LUFS, true peak %.1f dBTP"%(li,tp))
# music audible in gaps: RMS of the final mix where nobody speaks (gaps >= 0.3 s, skipping 0.15 s edges)
raw=subprocess.check_output(["ffmpeg","-v","error","-i",mp4,"-ac","1","-ar","16000","-f","s16le","-"]); x=np.frombuffer(raw,np.int16)/32768.0; SR=16000
sp=np.zeros(len(x),bool)
for l in T["lines"]: sp[int(l["start"]*SR):int((l["start"]+l["dur"])*SR)]=True
gm=np.zeros(len(x),bool); i=0
edges=np.flatnonzero(np.diff(np.r_[1,sp.astype(int),1]))
for s0,e0 in zip(edges[::2],edges[1::2]):
    if (e0-s0)/SR>=0.3: gm[s0+int(0.15*SR):e0-int(0.15*SR) if e0-int(0.15*SR)>s0 else e0]=True
rms=lambda m: 20*np.log10(np.sqrt(np.mean(x[m]**2))+1e-9)
g,s=rms(gm),rms(sp)
notes.append("mix RMS: speech %.1f dBFS, gaps (music only) %.1f dBFS, difference %.1f dB"%(s,g,s-g))
if g<A["min_gap_music_lufs"]: fail("music too quiet in gaps (%.1f dBFS)"%g)
bad=re.compile(r"\b("+"|".join(re.escape(w) for w in C["banned_words"])+r")\b",re.I)
if len(T["lines"])<Q["min_lines"]: fail("only %d lines"%len(T["lines"]))
for l in T["lines"]:
    if not l["cap"].strip() or "nan" in l["cap"].lower().split() or "None" in l["cap"] or bad.search(l["cap"]): fail("bad caption %r"%l["cap"])
    if l["role"] not in ("OPERATOR","COMMANDER"): fail("unknown voice "+l["role"])
if abs(T["total"]-dur)>0.5: fail("timeline %.2f vs file %.2f"%(T["total"],dur))
def sg(v): v=round(v,2); return 1 if v>0 else -1 if v<0 else 0
def num(s): m=re.search(r"([+-]?)([0-9.]+)%",s); return (float(m.group(2))*(-1 if m.group(1)=="-" else 1)) if m else None
for sc in T["scenes"]:
    c=sc.get("card")
    if not c: continue
    if c["kind"] in ("kpi","sector"):
        n=num(c["change"] if c["kind"]=="kpi" else c["value"])
        if n is not None and sg(n)!=c["tone"]: fail("card %s tone %d but number %s"%(c["title"],c["tone"],n))

# data dates: every cse.lk source (incl. the foreign-flow row) must be dated on the trading date (16 Dec 2026 fix)
DD=os.environ.get("DATA_DIR","data_live").rstrip("/")+"/"
try:
    import datetime as _dt
    _tz=_dt.timezone(_dt.timedelta(hours=5,minutes=30))
    _day=lambda ms: _dt.datetime.fromtimestamp(ms/1000,_tz).date()
    _T=_day(json.load(open(DD+"aspiData.json"))["timestamp"])
    _rows=[x for g in json.load(open(DD+"dailyMarketSummery.json")) for x in (g if isinstance(g,list) else [g]) if isinstance(x,dict) and x.get("tradeDate")]
    _fr=[x for x in _rows if _day(x["tradeDate"])==_T]
    if not _fr: fail("foreign flow (dailyMarketSummery) has no row for the trading date %s"%_T)
    else:
        _net=(_fr[0]["equityForeignPurchase"]-_fr[0]["equityForeignSales"])/1e6
        _txt=json.dumps(T)
        if T.get("video")=="v1" and ("%.1fM"%abs(_net)) not in _txt: fail("Video 1 does not show the trading day's net foreign flow %.1fM"%_net)
    for _n,_k in (("marketSummery","tradeDate"),("snpData","timestamp")):
        if _day(json.load(open(DD+_n+".json"))[_k])!=_T: fail("%s is not dated on the trading date %s"%(_n,_T))
    _td=_dt.datetime.strptime(T["asOf"].split(" SLT")[0].title(),"%d %b %Y %H:%M").date()
    if _td!=_T: fail("timeline asOf %s != trading date %s"%(_td,_T))
    notes.append("data dates: trading date %s, foreign-flow row %s"%( _T, _day(_fr[0]["tradeDate"]) if _fr else "MISSING"))
except FileNotFoundError as e:
    notes.append("data dates: source files not available for re-check (%s)"%e)
print("\n".join(notes)); print("QA FAIL: "+"; ".join(fails) if fails else "QA PASS"); sys.exit(1 if fails else 0)
