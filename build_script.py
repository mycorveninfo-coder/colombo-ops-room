#!/usr/bin/env python3
"""build_script.py - turns the day's CSE data into the LOCKED script, voices and timeline for one video.

Usage:  python build_script.py v1|v2 [datadir] [mode: auto|red|green] [--print-say]
Reads : config/locked_config.json (all wording templates, voices, pauses, shot targets, rules)
        <datadir>/*.json (see docs/DATA_SOURCES.md), sector_map.json, <datadir>/turnoverLeaders.json
Writes: app/src/<name>.json (props for the Remotion video)  audio_d/<name>.tl.json (timeline for audio)
        audio_d/<name>.say.json (exact spoken text)  tts_d/<name>/{r,f}NN.{mp3,wav} (voice clips)
Nothing in this file decides how the video LOOKS or what words are used: that is config/locked_config.json.
"""
import json, subprocess, sys, os, time, re, datetime as dt
from concurrent.futures import ThreadPoolExecutor
ROOT=os.path.dirname(os.path.abspath(__file__)); os.chdir(ROOT)
CFG=json.load(open("config/locked_config.json"))
args=[a for a in sys.argv[1:] if not a.startswith("--")]; PRINT_SAY="--print-say" in sys.argv
which=args[0]; DD=(args[1] if len(args)>1 else "data_live").rstrip("/")+"/"; MODE_ARG=args[2] if len(args)>2 else "auto"
EDGE=os.environ.get("EDGE_TTS_BIN","./venv/bin/edge-tts")
TM=CFG["timing"]; DR=CFG["data_rules"]; VO=CFG["voices"]; SC=CFG["script"][which]
ONES="zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS="_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
def iw(n):  # integer to words
    n=int(n)
    if n<20: return ONES[n]
    if n<100: return TENS[n//10]+("" if n%10==0 else " "+ONES[n%10])
    if n<1000: return ONES[n//100]+" hundred"+("" if n%100==0 else " "+iw(n%100))
    return iw(n//1000)+" thousand"+("" if n%1000==0 else ", "+iw(n%1000))
def dw(x,dec):  # number to words with decimals read digit by digit ("zero point zero five")
    s=("%."+str(dec)+"f")%abs(x); a,b=(s.split(".")+[""])[:2]
    return iw(int(a))+((" point "+" ".join(ONES[int(c)] for c in b)) if dec>0 and b else "")
def r2(x): return round(x+0.0,CFG["colour_rule"]["decimals"])
def sgn(x): return 1 if r2(x)>0 else (-1 if r2(x)<0 else 0)   # THE colour rule: 0 only if it rounds to 0.00
def num(x,d): return ("%."+str(d)+"f")%x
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
T0=dt.datetime.fromtimestamp(asp["timestamp"]/1000,tz); asOf=T0.strftime("%d %b %Y %H:%M SLT").upper(); dstr=T0.strftime("%d %b %Y").upper(); dnum=T0.strftime("%d/%m/%Y")
MU=DR["units"]["million_divisor"]
fBuy=dm["equityForeignPurchase"]/MU; fSell=dm["equityForeignSales"]/MU; net=fBuy-fSell
mkt=ms["tradeVolume"]
M=CFG["mode"]; mode=os.environ.get(M["forced_env_var"]) or (MODE_ARG if MODE_ARG!="auto" else ("green" if (asp["change"]>M["aspi_change_gt"] and net>=M["net_foreign_gte_million"]) else M["default"]))
def tk(s): a,b=s.split(".")[:2]; return a+(".X" if b.startswith("X") else "")
def short(n): return re.sub(r"\s+"," ",n.replace(" PLC","").strip()).title().replace("&","and")
traded=[x for x in ts if (x.get("tradevolume") or 0)>0]
adv=sum(sgn(x["percentageChange"] or 0)>0 for x in traded); dec=sum(sgn(x["percentageChange"] or 0)<0 for x in traded); unch=len(traded)-adv-dec
topn=tl_lead[:DR["top_turnover_n"]]; s5=100*sum(x["turnover"] for x in topn)/mkt
def nz(s): return re.sub(r"[^a-z]","",re.sub(r"\(.*?\)","",s.lower()))
ALIAS=DR["sector_alias"]
def secnorm(s): k=nz(s); return ALIAS.get(k,k)
bysec={}
for x in traded:
    s=smap.get(x["symbol"])
    if s: bysec.setdefault(secnorm(s),[]).append(x)
known={nz(y["name"]) for y in secs}
unmapped=[x["symbol"] for x in traded if x["symbol"] not in smap or secnorm(smap[x["symbol"]]) not in known]
def movers(secname,n=DR["movers_per_box"]):
    L=bysec.get(nz(secname),[])
    g=sorted([x for x in L if sgn(x["percentageChange"])>0],key=lambda x:-x["percentageChange"])[:n]
    d=sorted([x for x in L if sgn(x["percentageChange"])<0],key=lambda x:x["percentageChange"])[:n]
    f=lambda x:dict(t=tk(x["symbol"]),p=r2(x["percentageChange"]))
    return dict(g=[f(x) for x in g],d=[f(x) for x in d],n=len(L))
def disp(n): return DR["sector_display_alias"].get(n,n)
def spoken(n): return DR["sector_spoken_alias"].get(n,n).replace("&"," and ").replace("  "," ")
base=dict(asOf=asOf,dstr=dstr,dnum=dnum,aspi=dict(v=asp["value"],ch=asp["change"],pct=r2(asp["percentage"]),lo=asp["lowValue"],hi=asp["highValue"]),chart=ch)
G=dict(short=TM["gap_short_s"],ack=TM["gap_ack_s"],number=TM["gap_number_s"],sector=TM["gap_sector_s"])
def L(role,say,cap,gap):
    if role=="COMMANDER" and VO.get("commander_periods_to_commas",False): say=re.sub(r"\.\s+(?=\S)",", ",say)   # OFF in the approved videos (see docs/CHANGELOG.md)
    return dict(role=role,say=say,cap=cap,gap=G[gap])
OP,CM="OPERATOR","COMMANDER"
TG=TM["shot_targets_s"][which]
def shot(id,type,lines,payload=None,target=None): return dict(id=id,type=type,target=target if target is not None else TG[id if id in TG else "rank"],lines=lines,payload=payload or {})
def pcts(x): return ("+" if r2(x)>0 else ("-" if r2(x)<0 else ""))+"%.2f%%"%abs(x)
def end_card(name):
    c=dict(SC["end_card"]); c["l3"]=dstr; return c
def video1():
    out=net<0; m=abs(net)
    v=dict(flow_verb=SC["flow_verb_out"] if out else SC["flow_verb_in"],flow_noun=SC["flow_noun_out"] if out else SC["flow_noun_in"],net_words=dw(m,DR["units"]["net_decimals"]),net_num=num(m,DR["units"]["net_decimals"]))
    hook=shot("hook","hook",[L(CM,SC["hook_order"],SC["hook_order"],"short"),L(OP,SC["hook_ack"].format(**v),SC["hook_ack"].format(**v),"ack"),L(OP,SC["hook_net_say"].format(**v),SC["hook_net_cap"].format(**v),"number")],
        dict(big=("-" if out else "+")+"LKR "+v["net_num"]+"M",label="NET FOREIGN "+("OUTFLOW" if out else "INFLOW"),flow="out" if out else "in",dir=-1 if out else 1))
    v.update(sell_words=dw(fSell,1),sell_num=num(fSell,1),buy_words=dw(fBuy,1),buy_num=num(fBuy,1))
    flow=shot("flow","flow",[L(OP,SC["flow_sold_say"].format(**v),SC["flow_sold_cap"].format(**v),"number"),L(OP,SC["flow_bought_say"].format(**v),SC["flow_bought_cap"].format(**v),"number")],
        dict(rows=[dict(label="SOLD",val=fSell,dir=-1,li=0),dict(label="BOUGHT",val=fBuy,dir=1,li=1)],net=net,title="CAPITAL "+("OUTFLOW" if out else "INFLOW")))
    a=asp["percentage"]; sp=snp["percentage"]
    wd=lambda x: SC["word_up"] if sgn(x)>0 else (SC["word_down"] if sgn(x)<0 else SC["word_flat"])
    v.update(aspi_wd=wd(a),aspi_words=dw(a,2),aspi_num=num(abs(a),2),sl_wd=wd(sp),sl_words=dw(sp,2),sl_num=num(abs(sp),2))
    sgp=lambda x: ("+" if x>=0 else "-")
    aspi=shot("aspi","kpi",[L(CM,SC["aspi_order"],SC["aspi_order"],"short"),L(OP,SC["aspi_say"].format(**v),SC["aspi_cap"].format(**v),"number")],
        dict(tag="INTEL // ALL SHARE PRICE INDEX",title="ASPI",value="{:,.2f}".format(asp["value"]),change=pcts(a)+"   ("+sgp(asp["change"])+"%.2f PTS)"%abs(asp["change"]),dir=sgn(a),chart=True))
    sl=shot("sl20","kpi",[L(OP,SC["sl20_say"].format(**v),SC["sl20_cap"].format(**v),"number")],
        dict(tag="INTEL // S&P SL20 BLUE CHIPS",title="S&P SL20",value="{:,.2f}".format(snp["value"]),change=pcts(sp)+"   ("+sgp(snp["change"])+"%.2f PTS)"%abs(snp["change"]),dir=sgn(sp),chart=False))
    t1=topn[0]; sh1=100*t1["turnover"]/mkt; lead=" ".join(short(t1["name"]).split()[:2])
    v.update(turn_words=dw(mkt/DR["units"]["billion_divisor"],2),turn_num=num(mkt/DR["units"]["billion_divisor"],2),top5_words=iw(round(s5)).capitalize(),top5_num=str(round(s5)),lead_name=lead,lead_words=iw(round(sh1)),lead_num=str(round(sh1)))
    money=shot("money","money",[L(CM,SC["money_order"],SC["money_order"],"short"),L(OP,SC["money_turnover_say"].format(**v),SC["money_turnover_cap"].format(**v),"number"),
        L(OP,SC["money_top5_say"].format(**v),SC["money_top5_cap"].format(**v),"number"),L(OP,SC["money_lead_say"].format(**v),SC["money_lead_cap"].format(**v),"number")],
        dict(total=mkt,s5=s5,rows=[dict(t=tk(x["symbol"]),name=short(x["name"]).upper(),to=x["turnover"],share=100*x["turnover"]/mkt,p=r2(x["pct"])) for x in topn]))
    v.update(adv=adv,dec=dec,unch=unch,adv_words=iw(adv).capitalize(),dec_words=iw(dec).capitalize(),unch_words=iw(unch).capitalize())
    br=shot("breadth","breadth",[L(CM,SC["breadth_order"],SC["breadth_order"],"short"),L(OP,SC["breadth_adv_say"].format(**v),SC["breadth_adv_cap"].format(**v),"number"),
        L(OP,SC["breadth_dec_say"].format(**v),SC["breadth_dec_cap"].format(**v),"number"),L(OP,SC["breadth_unch_say"].format(**v),SC["breadth_unch_cap"].format(**v),"number")],dict(adv=adv,dec=dec,unch=unch))
    close=shot("close","cmd",[L(CM,SC["close_order"],SC["close_order"],"short"),L(OP,SC["close_ack"],SC["close_ack"],"short")],dict(SC["close_card"]))
    end=shot("end","end",[],end_card("v1"))
    return "video1_briefing",[hook,flow,aspi,sl,money,br,close,end]
def video2():
    ss=sorted(secs,key=lambda x:-x["percentage"]); N=DR["sector_rank_count"]
    up=[s for s in secs if sgn(s["percentage"])>0]; dn=[s for s in secs if sgn(s["percentage"])<0]; fl=len(secs)-len(up)-len(dn)
    tiles=[dict(name=disp(s["name"]),pct=r2(s["percentage"])) for s in ss]
    v=dict(n=len(secs),n_words=iw(len(secs)).capitalize(),up=len(up),dn=len(dn),fl=fl,up_words=iw(len(up)).capitalize(),dn_words=iw(len(dn)).capitalize(),fl_words=iw(fl).capitalize())
    S=[shot("open","cmd",[L(CM,SC["open_order"],SC["open_order"],"short"),L(OP,SC["open_ack_say"].format(**v),SC["open_ack_cap"].format(**v),"number")],dict(text=SC["open_card"]["text"],small=SC["open_card"]["small"].format(**v)))]
    S.append(shot("grid","grid",[L(OP,SC["grid_up_say"].format(**v),SC["grid_up_cap"].format(**v),"number"),L(OP,SC["grid_dn_say"].format(**v),SC["grid_dn_cap"].format(**v),"number"),L(OP,SC["grid_fl_say"].format(**v),SC["grid_fl_cap"].format(**v),"number")],dict(tiles=tiles,up=len(up),dn=len(dn),fl=fl)))
    g3=[s for s in ss if sgn(s["percentage"])>0][:N]; d3=[s for s in ss[::-1] if sgn(s["percentage"])<0][:N]
    for i,s in enumerate(g3):
        w=dict(sector_spoken=spoken(s["name"]),sector_display=disp(s["name"]),pct_words=dw(s["percentage"],2),pct_num=num(s["percentage"],2))
        ln=[L(OP,SC["gain_say"].format(**w),SC["gain_cap"].format(**w),"sector")]
        if i==0: ln.insert(0,L(CM,SC["gain_order"],SC["gain_order"],"short"))
        S.append(shot("g%d"%i,"rank",ln,dict(tag=SC["gain_tag"].format(rank=i+1),name=disp(s["name"]),value=pcts(s["percentage"]),dir=1,pct=r2(s["percentage"]),mv=movers(s["name"])),target=TG["rank"]))
    for i,s in enumerate(d3):
        w=dict(sector_spoken=spoken(s["name"]),sector_display=disp(s["name"]),pct_words=dw(s["percentage"],2),pct_num=num(abs(s["percentage"]),2))
        ln=[L(OP,SC["loss_say"].format(**w),SC["loss_cap"].format(**w),"sector")]
        if i==0: ln.insert(0,L(CM,SC["loss_order"],SC["loss_order"],"short"))
        S.append(shot("l%d"%i,"rank",ln,dict(tag=SC["loss_tag"].format(rank=i+1),name=disp(s["name"]),value=pcts(s["percentage"]),dir=-1,pct=r2(s["percentage"]),mv=movers(s["name"])),target=TG["rank"]))
    wl=[]
    if g3: w=dict(sector_spoken=spoken(g3[0]["name"]),sector_display=disp(g3[0]["name"])); wl.append(L(OP,SC["wrap_top_say"].format(**w),SC["wrap_top_cap"].format(**w),"short"))
    if d3: w=dict(sector_spoken=spoken(d3[0]["name"]),sector_display=disp(d3[0]["name"])); wl.append(L(OP,SC["wrap_bottom_say"].format(**w),SC["wrap_bottom_cap"].format(**w),"short"))
    wl.append(L(CM,SC["wrap_signoff"],SC["wrap_signoff"],"short"))
    S.append(shot("wrap","cmd",wl,dict(text=SC["wrap_card"]["text"],small=SC["wrap_card"]["small"].format(**v))))
    S.append(shot("end","end",[],end_card("v2")))
    return "video2_sector_report",S
name,shots={"v1":video1,"v2":video2}[which]()
flat=[l for s in shots for l in s["lines"]]
# ---- guard rails: banned words, empty/NaN ----
bad=re.compile(r"\b("+"|".join(re.escape(w) for w in CFG["banned_words"])+r")\b",re.I)
for l in flat:
    for k in ("say","cap"):
        if bad.search(l[k]) or "nan" in l[k].lower().split() or "None" in l[k]: raise SystemExit("BANNED/INVALID WORDING in %s: %r"%(k,l[k]))
os.makedirs("audio_d",exist_ok=True)
json.dump([dict(role=l["role"],say=l["say"],cap=l["cap"],gap=l["gap"]) for l in flat],open("audio_d/%s.say.json"%name,"w"),indent=1)
if PRINT_SAY:
    for l in flat: print(l["role"][0],"|",l["say"],"|",l["cap"],"|",l["gap"])
    sys.exit(0)
os.makedirs("tts_d/"+name,exist_ok=True)
def mk(a):
    i,l=a; V=VO[l["role"]]; raw="tts_d/%s/r%02d.mp3"%(name,i); out="tts_d/%s/f%02d.wav"%(name,i)
    ok=False
    for k in range(VO["tts_retries"]):
        if subprocess.run([EDGE,"--voice",V["voice"],"--rate="+V["rate"],"--pitch="+V["pitch"],"--volume="+V["volume"],"--text",l["say"],"--write-media",raw],capture_output=True).returncode==0: ok=True; break
        time.sleep(VO["tts_retry_sleep_s"])
    if not ok: raise SystemExit("TTS FAILED for line %d (%r) - see docs/TROUBLESHOOTING.md (edge-tts endpoint risk)"%(i,l["say"]))
    subprocess.run(["ffmpeg","-v","error","-y","-i",raw,"-af",V["fx"],"-ac","1",out],check=True)
    return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",out]).decode())
with ThreadPoolExecutor(VO["tts_parallel"]) as ex: durs=list(ex.map(mk,enumerate(flat)))
t=TM["start_offset_s"]; idx=0; lines=[]; sh=[]
for s in shots:
    s0=t; li=[]; tt=t+TM["line_lead_s"]
    for l in s["lines"]:
        d=durs[idx]; lines.append(dict(i=idx,role=l["role"],scene=s["id"],cap=l["cap"],start=round(tt,3),dur=round(d,3))); li.append(idx); tt+=d+l["gap"]; idx+=1
    dur=max(s["target"],tt-s0)
    sh.append(dict(id=s["id"],type=s["type"],start=round(s0,3),dur=round(dur,3),lines=li,payload=s["payload"])); t=s0+dur
total=round(t,3)
out=dict(name=name,mode=mode,total=total,lines=lines,shots=sh,data=base,asOf=asOf)
json.dump(out,open("app/src/%s.json"%name,"w"),indent=1); json.dump(out,open("audio_d/%s.tl.json"%name,"w"))
print(name,mode,"total",total,"| adv/dec/unch",adv,dec,unch,"| top5 share %.1f"%s5,"| unmapped traded stocks:",len(unmapped))
for s in sh: print("  %5.1f-%5.1f %-8s| %s"%(s["start"],s["start"]+s["dur"],s["id"]," / ".join(lines[i]["role"][0]+": "+lines[i]["cap"] for i in s["lines"])))
if which=="v2":
    for s in sh:
        if s["type"]=="rank": print("   ",s["payload"]["name"],s["payload"]["mv"])
if unmapped: json.dump(unmapped,open("audio_d/%s.unmapped.json"%name,"w"))
