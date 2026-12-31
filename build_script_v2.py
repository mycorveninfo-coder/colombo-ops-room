#!/usr/bin/env python3
"""build_script_v2.py - design v2 (redesign-v2): turns the day's CSE data into the script, voices, scenes and timeline.

Usage:  python build_script_v2.py v1|v2 [datadir] [mode: auto|red|green]
Reads : config/v2_config.json (wording, voices, timing, style), config/locked_config.json (data_rules only: sector aliases),
        <datadir>/*.json, sector_map.json
Writes: app/src/v2_<name>.json (props for the Remotion composition OPSV2), audio_d/v2_<name>.tl.json, tts_d/v2_<name>/fNN.wav
Two voices only: OPERATOR (female) and COMMANDER (male). True numbers only; the build stops on banned words or missing data.
"""
import json, subprocess, sys, os, time, re, datetime as dt
from concurrent.futures import ThreadPoolExecutor
ROOT=os.path.dirname(os.path.abspath(__file__)); os.chdir(ROOT)
V2=json.load(open("config/v2_config.json")); OLD=json.load(open("config/locked_config.json"))
args=[a for a in sys.argv[1:] if not a.startswith("--")]
which=args[0]; DD=(args[1] if len(args)>1 else "data_live").rstrip("/")+"/"; MODE_ARG=args[2] if len(args)>2 else "auto"
EDGE=os.environ.get("EDGE_TTS_BIN","./venv/bin/edge-tts")
TM=V2["timing"]; DR=OLD["data_rules"]; DR2=V2["data_rules"]; VO=V2["voices"]; SC=V2["script"][which];
ONES="zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS="_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
def iw(n):
    n=int(n)
    if n<20: return ONES[n]
    if n<100: return TENS[n//10]+("" if n%10==0 else " "+ONES[n%10])
    if n<1000: return ONES[n//100]+" hundred"+("" if n%100==0 else " "+iw(n%100))
    return iw(n//1000)+" thousand"+("" if n%1000==0 else ", "+iw(n%1000))
def dw(x,dec):
    s=("%."+str(dec)+"f")%abs(x); a,b=(s.split(".")+[""])[:2]
    return iw(int(a))+((" point "+" ".join(ONES[int(c)] for c in b)) if dec>0 and b else "")
def r2(x): return round(x+0.0,2)
def sgn(x): return 1 if r2(x)>0 else (-1 if r2(x)<0 else 0)
def num(x,d): return ("%."+str(d)+"f")%x
cap1=lambda s: s[:1].upper()+s[1:]
# ---------- data ----------
J=lambda n: json.load(open(DD+n+".json"))
asp=J("aspiData"); snp=J("snpData"); ms=J("marketSummery"); dms=J("dailyMarketSummery")
_tz=dt.timezone(dt.timedelta(hours=5,minutes=30))
# foreign flow row = the row dated on the trading date (aspiData date), never simply the first row (16 Dec 2026 fix)
_rows=[x for g in dms for x in (g if isinstance(g,list) else [g]) if isinstance(x,dict) and x.get("tradeDate")]
_T=dt.datetime.fromtimestamp(asp["timestamp"]/1000,_tz).date()
_m=[x for x in _rows if dt.datetime.fromtimestamp(x["tradeDate"]/1000,_tz).date()==_T]
if not _m: raise SystemExit("FOREIGN_DATA_NOT_READY: dailyMarketSummery has no row for the trading date %s - refusing to use another day's foreign figures"%_T)
dm=_m[0]; dms=[[dm]]+[[x] for x in sorted([x for x in _rows if dt.datetime.fromtimestamp(x["tradeDate"]/1000,_tz).date()<_T],key=lambda x:-x["tradeDate"])[:1]]; ch=[x["v"] for x in J("chartData")]
secs=[x for x in J("allSectors") if x["name"] not in DR["excluded_index_names"]]
ts=J("tradeSummary")["reqTradeSummery"]; tl_lead=J("turnoverLeaders"); smap=json.load(open("sector_map.json"))
tz=dt.timezone(dt.timedelta(hours=5,minutes=30))
T0=dt.datetime.fromtimestamp(asp["timestamp"]/1000,tz); asOf=T0.strftime("%d %b %Y %H:%M SLT").upper()
dlong=T0.strftime("%d %B %Y").upper().lstrip("0"); dshort=T0.strftime("%d %b %Y").upper()
MU=1e6
fBuy=dm["equityForeignPurchase"]/MU; fSell=dm["equityForeignSales"]/MU; net=fBuy-fSell
prev_net=None
if len(dms)>1 and dms[1]:
    p=dms[1][0]; prev_net=(p["equityForeignPurchase"]-p["equityForeignSales"])/MU
mkt=ms["tradeVolume"]
for k,v in dict(fBuy=fBuy,fSell=fSell,mkt=mkt,aspi=asp.get("percentage"),snp=snp.get("percentage")).items():
    if v is None or v!=v: raise SystemExit("MISSING DATA: "+k)
M=V2["mode"]; mode=os.environ.get(M["forced_env_var"]) or (MODE_ARG if MODE_ARG!="auto" else ("green" if (asp["change"]>M["aspi_change_gt"] and net>=M["net_foreign_gte_million"]) else M["default"]))
def tk(s): a,b=s.split(".")[:2]; return a+(".X" if b.startswith("X") else "")
def short(n): return re.sub(r"\s+"," ",n.replace(" PLC","").strip()).title().replace("&","and")
traded=[x for x in ts if (x.get("tradevolume") or 0)>0]
adv=sum(sgn(x["percentageChange"] or 0)>0 for x in traded); dec=sum(sgn(x["percentageChange"] or 0)<0 for x in traded); unch=len(traded)-adv-dec
topn=tl_lead[:DR2["top_turnover_n"]]; s5=100*sum(x["turnover"] for x in topn)/mkt
def nz(s): return re.sub(r"[^a-z]","",re.sub(r"\(.*?\)","",s.lower()))
ALIAS=DR["sector_alias"]
def secnorm(s): k=nz(s); return ALIAS.get(k,k)
bysec={}
for x in traded:
    s=smap.get(x["symbol"])
    if s: bysec.setdefault(secnorm(s),[]).append(x)
def movers(secname,n=DR2["movers_per_box"]):
    L=bysec.get(nz(secname),[])
    g=sorted([x for x in L if sgn(x["percentageChange"])>0],key=lambda x:-x["percentageChange"])[:n]
    d=sorted([x for x in L if sgn(x["percentageChange"])<0],key=lambda x:x["percentageChange"])[:n]
    f=lambda x:dict(t=tk(x["symbol"]),p=r2(x["percentageChange"]))
    return dict(g=[f(x) for x in g],d=[f(x) for x in d],n=len(L))
def disp(n): return DR["sector_display_alias"].get(n,n)
def spoken(n): return DR["sector_spoken_alias"].get(n,n).replace("&"," and ").replace("  "," ")
def capname(n): return DR["sector_spoken_alias"].get(n,n).replace("&"," & ").replace("  "," ").upper()
DAYN=T0.toordinal()
def sector_of(symbol):
    s=smap.get(symbol)
    if not s: return None
    k=secnorm(s)
    for y in secs:
        if nz(y["name"])==k or secnorm(y["name"])==k: return y["name"]
    return None
OP,CM="OPERATOR","COMMANDER"
def L(role,say,cap,gap="switch",beat=False,scene=None,scene2=None,split=None,optional=0):
    return dict(role=role,say=say,cap=cap,gap=gap,beat=beat,scene=scene or {},scene2=scene2,split=split,optional=optional)
def pct_phrase(x):
    s=sgn(x)
    return ("up "+dw(x,2)+" percent") if s>0 else ("down "+dw(x,2)+" percent") if s<0 else "unchanged"
def pct_cap(x):
    s=sgn(x)
    return ("UP %.2f%%"%abs(x)) if s>0 else ("DOWN %.2f%%"%abs(x)) if s<0 else "UNCHANGED"
def pcts(x): return ("+" if sgn(x)>0 else ("-" if sgn(x)<0 else ""))+"%.2f%%"%abs(x)
foot=dict(src="CSE DAILY // OPS ROOM",when=dshort+" "+T0.strftime("%H:%M")+" SLT")
def video1():
    out=net<0
    again=(prev_net is not None and ((prev_net<0)==out))
    v=dict(again=" again" if again else "",AGAIN=" AGAIN" if again else "",net_words=dw(abs(net),1),net_num=num(abs(net),1),
           sell_words=dw(fSell,1),sell_num=num(fSell,1),buy_words=dw(fBuy,1),buy_num=num(fBuy,1))
    only=(fBuy<fSell) if out else (fSell<fBuy)
    v.update(only="only " if only else "",ONLY="ONLY " if only else "")
    k="out" if out else "in"; tone=-1 if out else 1
    a=asp["percentage"]; sp=snp["percentage"]
    v.update(aspi_phrase=pct_phrase(a),aspi_cap=pct_cap(a),sl_phrase=pct_phrase(sp),sl_cap=pct_cap(sp))
    differ=sgn(a)!=sgn(sp)
    v.update(conj="but" if differ else "and",CONJ="BUT" if differ else "AND")
    v.update(aspi_dir={1:"higher",-1:"lower",0:"unchanged"}[sgn(a)],ASPI_DIR={1:"HIGHER",-1:"LOWER",0:"UNCHANGED"}[sgn(a)])
    t1=topn[0]; sh1=100*t1["turnover"]/mkt; lead=" ".join(short(t1["name"]).split()[:2])
    v.update(turn_words=dw(mkt/1e9,2),turn_num=num(mkt/1e9,2),top5_words=iw(round(s5)),Top5_words=cap1(iw(round(s5))),top5_num=str(round(s5)),lead_name=lead,LEAD_NAME=lead.upper(),lead_words=iw(round(sh1)),lead_num=str(round(sh1)))
    v.update(adv=adv,dec=dec,unch=unch,adv_words=cap1(iw(adv)),dec_words=iw(dec),Dec_words=cap1(iw(dec)),unch_words=iw(unch))
    SH={1:"up",-1:"down",0:"unchanged"}
    v.update(flow_short="Foreign money out" if out else "Foreign money in",FLOW_SHORT="FOREIGN MONEY OUT" if out else "FOREIGN MONEY IN",aspi_short=SH[sgn(a)],ASPI_SHORT=SH[sgn(a)].upper(),sl_short=SH[sgn(sp)],SL_SHORT=SH[sgn(sp)].upper())
    v.update(flow_noun="Foreign outflow" if out else "Foreign inflow",FLOW_NOUN="FOREIGN OUTFLOW" if out else "FOREIGN INFLOW")
    F=lambda s: s.format(**v)
    lead_sec=sector_of(t1["symbol"])
    idx_tone=sgn(a)
    flow_rows=[dict(label="SOLD",v=fSell,text="LKR %sM"%num(fSell,1),tone=-1),dict(label="BOUGHT",v=fBuy,text="LKR %sM"%num(fBuy,1),tone=1)]
    if not out: flow_rows=flow_rows[::-1]
    lines=[
      L(OP,F(SC["hook_"+k]),F(SC["hook_"+k+"_cap"]),scene=dict(hero="intro")),
      L(CM,F(SC["echo_"+k]),F(SC["echo_"+k]).upper(),scene=dict(hero="map",arcs=k)),
      L(OP,F(SC["net_"+k]),F(SC["net_cap_"+k]),gap="number",scene=dict(hero="map",arcs=k,card=dict(kind="big",tone=tone,tag="CONFIRMED // FOREIGN FLOW",title="Net foreign "+("outflow" if out else "inflow"),value=("-" if out else "+")+"LKR "+v["net_num"]+"M",sub="Foreign trading · Colombo Stock Exchange",page="1/5"))),
      L(OP,F(SC["split_"+k]),F(SC["split_cap_"+k]),gap="number",beat=True,scene=dict(hero="map",card=dict(kind="bars",tone=tone,tag="FOREIGN FLOW // EQUITY",title="Capital "+("outflow" if out else "inflow"),rows=flow_rows,sub="Net "+("-" if out else "+")+"LKR "+v["net_num"]+"M",page="1/5"))),
      L(CM,SC["idx_order"],SC["idx_order"].upper(),scene=dict(hero="map")),
      L(OP,F(SC["idx_say"]),F(SC["idx_cap"]),gap="number",beat=True,split=", "+v["conj"],
        scene=dict(hero="map",dim=0.55,card=dict(kind="kpi",tone=sgn(a),tag="INDEX // ALL SHARE PRICE INDEX",title="ASPI",value="{:,.2f}".format(asp["value"]),change=pcts(a)+"  ("+("+" if asp["change"]>=0 else "-")+"%.2f pts)"%abs(asp["change"]),chart=ch,page="2/5")),
        scene2=dict(hero="map",card=dict(kind="kpi",tone=sgn(sp),tag="INDEX // S&P SL20 BLUE CHIPS",title="S&P SL20",value="{:,.2f}".format(snp["value"]),change=pcts(sp)+"  ("+("+" if snp["change"]>=0 else "-")+"%.2f pts)"%abs(snp["change"]),page="2/5"))),
      L(CM,SC["money_order"],SC["money_order"].upper(),scene=dict(hero="map")),
      L(OP,F(SC["turn_say"]),F(SC["turn_cap"]),gap="number",split=", and",
        scene=dict(hero="map",card=dict(kind="big",tone=0,tag="MARKET // TURNOVER",title="Total market turnover",value="LKR "+v["turn_num"]+"B",sub="Colombo Stock Exchange · "+dshort,page="3/5")),
        scene2=dict(hero="map",dim=0.45,card=dict(kind="list",tone=0,tag="MONEY // TOP 5 BY TURNOVER",title=v["top5_num"]+"% of turnover in five stocks",rows=[dict(t=tk(x["symbol"]),name=short(x["name"]),share=round(100*x["turnover"]/mkt,1),p=r2(x["pct"])) for x in topn],hi=-1,page="3/5"))),
      L(OP,F(SC["lead_say"]),F(SC["lead_cap"]),gap="number",beat=True,optional=1,scene=dict(hero="map",card=dict(kind="big",tone=sgn(t1["pct"]),tag="TOP TURNOVER // "+tk(t1["symbol"]),title=short(t1["name"]),value="%.1f%% of turnover"%sh1,sub="Share price "+pcts(t1["pct"])+" today",page="3/5"))),
      L(CM,SC["breadth_order"],SC["breadth_order"].upper(),scene=dict(hero="map")),
      L(OP,F(SC["breadth_say"]),F(SC["breadth_cap"]),gap="number",beat=True,scene=dict(hero="map",dim=0.5,card=dict(kind="breadth",tone=sgn(adv-dec),tag="MARKET // BREADTH",title="Advancers vs decliners",adv=adv,dec=dec,unch=unch,page="4/5"))),
      L(CM,F(SC["close_order"]),F(SC["close_cap"]),scene=dict(hero="map",dim=0.6,card=dict(kind="summary",tone=-1 if mode=="red" else 1,tag="COMMAND // SUMMARY",title="Today at the CSE",rows=[dict(t=("Foreign outflow" if out else "Foreign inflow"),v=("-" if out else "+")+"LKR "+v["net_num"]+"M",tone=tone),dict(t="ASPI",v=pcts(a),tone=sgn(a)),dict(t="Top 5 share of turnover",v=v["top5_num"]+"%",tone=0)],page="5/5"))),
      L(OP,SC["signoff"],SC["signoff"].upper(),scene=dict(hero="globe_out")),
    ]
    return "video1_briefing",lines,dict(next=SC["end_next"])
def video2():
    ss=sorted(secs,key=lambda x:-x["percentage"]); N=DR2["sector_rank_count"]
    up=[s for s in secs if sgn(s["percentage"])>0]; dn=[s for s in secs if sgn(s["percentage"])<0]; fl=len(secs)-len(up)-len(dn)
    n=len(secs)
    tiles=[dict(name=disp(s["name"]),pct=r2(s["percentage"])) for s in ss]
    def ph(cnt,word,verb_one,verb_many):
        if cnt==0: return "No sector "+verb_one
        return cap1(iw(cnt))+(" sector " if cnt==1 else " sectors ")+(verb_one if cnt==1 else verb_many) if word else iw(cnt)+" "+(verb_one if cnt==1 else verb_many)
    up_phrase=("No sector recorded gains" if not up else cap1(iw(len(up)))+(" sector recorded gains" if len(up)==1 else " sectors recorded gains"))
    UP_CAP=("NO SECTOR RECORDED GAINS" if not up else "%d SECTOR%s RECORDED GAINS"%(len(up),"" if len(up)==1 else "S"))
    dn_phrase=(cap1(iw(len(dn)))+" declined") if dn else "None declined"
    DN_CAP=("%d DECLINED"%len(dn)) if dn else "NONE DECLINED"
    fl_phrase=(", and "+iw(fl)+(" was" if fl==1 else " were")+" unchanged") if fl else ""
    FL_CAP=(", %d UNCHANGED"%fl) if fl else ""
    v=dict(n=n,n_words=cap1(iw(n)),n_low=iw(n),up_phrase=up_phrase,UP_CAP=UP_CAP,dn_phrase=dn_phrase,DN_CAP=DN_CAP,fl_phrase=fl_phrase,FL_CAP=FL_CAP,dn=len(dn),dn_words=iw(len(dn)))
    F=lambda s,**k: s.format(**{**v,**k})
    lines=[L(OP,F(SC["open_say"]),F(SC["open_cap"]),scene=dict(hero="intro")),
           L(CM,SC["picture_order"],SC["picture_order"].upper(),scene=dict(hero="map",scan=True)),
           L(OP,F(SC["count_say"]),F(SC["count_cap"]),gap="number",beat=True,scene=dict(hero="grid",tiles=tiles,up=len(up),dn=len(dn),fl=fl))]
    g3=[s for s in ss if sgn(s["percentage"])>0][:N]; d3=[s for s in ss[::-1] if sgn(s["percentage"])<0][:N]
    THEN=["","Then","And"]
    lines.append(L(CM,SC["gain_order"],SC["gain_order"].upper(),scene=dict(hero="map")))
    if not g3: lines.append(L(OP,SC["gain_none"],SC["gain_none"].upper(),gap="number",scene=dict(hero="grid",tiles=tiles,up=len(up),dn=len(dn),fl=fl)))
    for i,s in enumerate(g3):
        w=dict(sector=spoken(s["name"]),SECTOR=capname(s["name"]),pct_words=dw(s["percentage"],2),pct_num=num(abs(s["percentage"]),2),then=THEN[i] if i<len(THEN) else "And",THEN=(THEN[i] if i<len(THEN) else "And").upper())
        say=F(SC["gain_first"] if i==0 else SC["gain_next"],**w); cp=F(SC["gain_first_cap"] if i==0 else SC["gain_next_cap"],**w)
        lines.append(L(OP,say,cp,gap="number",beat=(i==len(g3)-1),optional=(2 if i==2 else 0),scene=dict(hero="map",card=dict(kind="sector",tone=1,tag="RECORDED GAINS // #%d"%(i+1),title=disp(s["name"]),value=pcts(s["percentage"]),mv=movers(s["name"]),page="%d/%d"%(i+1,len(g3))))))
    lines.append(L(CM,SC["loss_order"],SC["loss_order"].upper(),scene=dict(hero="map")))
    if not d3: lines.append(L(OP,SC["loss_none"],SC["loss_none"].upper(),gap="number",scene=dict(hero="grid",tiles=tiles,up=len(up),dn=len(dn),fl=fl)))
    for i,s in enumerate(d3):
        w=dict(sector=spoken(s["name"]),SECTOR=capname(s["name"]),pct_words=dw(s["percentage"],2),pct_num=num(abs(s["percentage"]),2),then=THEN[i] if i<len(THEN) else "And",THEN=(THEN[i] if i<len(THEN) else "And").upper())
        say=F(SC["loss_first"] if i==0 else SC["loss_next"],**w); cp=F(SC["loss_first_cap"] if i==0 else SC["loss_next_cap"],**w)
        lines.append(L(OP,say,cp,gap="number",beat=(i==len(d3)-1),optional=(1 if i==2 else 0),scene=dict(hero="map",card=dict(kind="sector",tone=-1,tag="SELLING PRESSURE // #%d"%(i+1),title=disp(s["name"]),value=pcts(s["percentage"]),mv=movers(s["name"]),page="%d/%d"%(i+1,len(d3))))))
    top_part=(spoken(g3[0]["name"])+" strongest") if g3 else "No sector in the green"
    TOP_CAP=(capname(g3[0]["name"])+" STRONGEST") if g3 else "NO SECTOR IN THE GREEN"
    bottom_part=(spoken(d3[0]["name"])+" weakest") if d3 else "no sector down"
    BOTTOM_CAP=(capname(d3[0]["name"])+" WEAKEST") if d3 else "NO SECTOR DOWN"
    rows=[]
    if g3: rows.append(dict(t="Strongest: "+disp(g3[0]["name"]),v=pcts(g3[0]["percentage"]),tone=1))
    if d3: rows.append(dict(t="Most pressure: "+disp(d3[0]["name"]),v=pcts(d3[0]["percentage"]),tone=-1))
    rows.append(dict(t="Sectors up / down / flat",v="%d / %d / %d"%(len(up),len(dn),fl),tone=0))
    lines.append(L(CM,F(SC["close_order"],top_part=top_part,bottom_part=bottom_part),F(SC["close_cap"],TOP_CAP=TOP_CAP,BOTTOM_CAP=BOTTOM_CAP),scene=dict(hero="map",dim=0.6,card=dict(kind="summary",tone=-1 if mode=="red" else 1,tag="COMMAND // SECTOR SUMMARY",title="Sector board · "+dshort,rows=rows,page="5/5"))))
    lines.append(L(OP,SC["signoff"],SC["signoff"].upper(),scene=dict(hero="globe_out")))
    return "video2_sector_report",lines,dict(next=SC["end_next"])
name,lines,endinfo={"v1":video1,"v2":video2}[which]()
name="v2_"+name
bad=re.compile(r"\b("+"|".join(re.escape(w) for w in V2["banned_words"])+r")\b",re.I)
for l in lines:
    for k in ("say","cap"):
        if bad.search(l[k]) or "nan" in l[k].lower().split() or "None" in l[k] or "{" in l[k]: raise SystemExit("BANNED/INVALID WORDING in %s: %r"%(k,l[k]))
os.makedirs("audio_d",exist_ok=True); os.makedirs("tts_d/"+name,exist_ok=True)
json.dump([l["say"] for l in lines],open("audio_d/%s.say.json"%name,"w"),indent=1)
def mk(a):
    i,l=a; V=VO[l["role"]]; raw="tts_d/%s/r%02d.mp3"%(name,i); out="tts_d/%s/f%02d.wav"%(name,i)
    ok=False
    for k in range(VO["tts_retries"]):
        if subprocess.run([EDGE,"--voice",V["voice"],"--rate="+V["rate"],"--pitch="+V["pitch"],"--volume="+V["volume"],"--text",l["say"],"--write-media",raw],capture_output=True).returncode==0: ok=True; break
        time.sleep(VO["tts_retry_sleep_s"])
    if not ok: raise SystemExit("TTS FAILED for line %d (%r)"%(i,l["say"]))
    subprocess.run(["ffmpeg","-v","error","-y","-i",raw,"-af",V["fx"],"-ac","1",out],check=True)
    return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",out]).decode())
with ThreadPoolExecutor(VO["tts_parallel"]) as ex: durs=list(ex.map(mk,enumerate(lines)))
# ---------- timeline ----------
def layout(lines,durs,beat_s,gaps):
    t=TM["first_line_s"]; out_lines=[]; scenes=[]
    for i,l in enumerate(lines):
        if i==1: t=max(t,TM["fly_end_s"]-0.05)
        st=t; d=durs[i]
        out_lines.append(dict(i=i,role=l["role"],cap=l["cap"],start=round(st,3),dur=round(d,3)))
        gap=gaps[l["gap"]]
        if i+1<len(lines) and lines[i+1]["role"]==l["role"] and l["gap"]=="switch": gap=gaps["same"]
        if l["beat"]: gap=max(gap,beat_s)
        t=st+d+gap
        sc=dict(l["scene"]); sc["line"]=i
        sc_start=0.0 if i==0 else max(0.0,st-TM["scene_lead_s"])
        scenes.append(dict(start=round(sc_start,3),**sc))
        if l.get("scene2") and l.get("split") and l["split"] in l["say"]:
            fr=l["say"].index(l["split"])/max(1,len(l["say"]))
            s2=dict(l["scene2"]); s2["line"]=i; scenes.append(dict(start=round(st+d*fr,3),**s2))
    end_start=out_lines[-1]["start"]+out_lines[-1]["dur"]+TM["tail_s"]
    total=round(end_start+TM["end_card_s"],3)
    scenes.append(dict(start=round(end_start,3),hero="end",line=-1))
    for k in range(len(scenes)): scenes[k]["end"]=round(scenes[k+1]["start"] if k+1<len(scenes) else total,3)
    return out_lines,scenes,total
LIMIT=V2["video"]["max_duration_s"]-1.0
G=dict(same=TM["gap_same"],switch=TM["gap_switch"],number=TM["gap_number"])
plans=[(TM["beat_s"],G),(0.8,G),(0.6,G),(0.5,dict(same=0.25,switch=0.25,number=0.3))]
keep=list(range(len(lines)))
while True:
    L2=[lines[i] for i in keep]; D2=[durs[i] for i in keep]
    for beat_s,gaps in plans:
        out_lines,scenes,total=layout(L2,D2,beat_s,gaps)
        if total<=LIMIT: break
    if total<=LIMIT: break
    opt=sorted([i for i in keep if lines[i].get("optional")],key=lambda i:lines[i]["optional"])
    if not opt:
        # Last resort only: keep all approved content when the final video can still pass QA.
        fallback=min(V2["video"]["max_duration_s"],V2["qa"]["max_duration_s"])-0.3
        if total<=fallback:
            print("  (within final QA duration with encoding margin: %.2fs)"%total)
            break
        raise SystemExit("TOO LONG even after tightening: %.2fs"%total)
    j=keep.index(opt[0])
    if lines[opt[0]]["beat"] and j>0: lines[keep[j-1]]["beat"]=True
    keep.remove(opt[0]); print("  (dropped optional line to fit 60 s:",lines[opt[0]]["say"],")")
# re-index the voice clips that are used
for j,l in enumerate(out_lines): l["clip"]=keep[j]; l["i"]=j
title=[dlong,"OPERATIONS ROOM",SC["title3"]]
out=dict(name=name,video=which,mode=mode,fps=V2["video"]["fps"],total=total,lines=out_lines,scenes=scenes,title=title,asOf=asOf,dshort=dshort,foot=foot,end=endinfo,
         fly=dict(start=TM["fly_start_s"],end=TM["fly_end_s"]),style=V2["style"])
json.dump(out,open("app/src/%s.json"%name,"w"),indent=1); json.dump(out,open("audio_d/%s.tl.json"%name,"w"))
print(name,mode,"total",total,"| lines",len(out_lines),"| beat %.1f"%beat_s)
for l in out_lines: print("  %5.2f +%4.2f %-9s %s"%(l["start"],l["dur"],l["role"],lines[l["clip"]]["say"]))
