
# Builds script + timeline + TTS for the two daily videos from CSE data.
# Usage: python build_final.py v1|v2 [datadir] [mode: auto|red|green]
import json, subprocess, sys, os, time, re, datetime as dt
from concurrent.futures import ThreadPoolExecutor
ROOT="/workspace/cse-ops-room"; os.chdir(ROOT)
which=sys.argv[1]; DD=(sys.argv[2] if len(sys.argv)>2 else "data_live").rstrip("/")+"/"; MODE_ARG=sys.argv[3] if len(sys.argv)>3 else "auto"
VOICE={"OPERATOR":("en-US-AriaNeural","+10%","-4Hz","+0%"),"COMMANDER":("en-US-ChristopherNeural","+18%","-6Hz","+20%")}
FX_BASE="silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,highpass=f=170,lowpass=f=7000,equalizer=f=2400:t=q:w=1.2:g=4,equalizer=f=300:t=q:w=1:g=-2,"
FX={"OPERATOR":FX_BASE+"acompressor=threshold=-20dB:ratio=4:attack=5:release=80:makeup=3,aecho=0.8:0.5:38|71:0.18|0.10,aresample=48000",
    "COMMANDER":FX_BASE+"equalizer=f=140:t=q:w=1:g=3,acompressor=threshold=-24dB:ratio=6:attack=3:release=60:makeup=5,aecho=0.8:0.4:30|55:0.14|0.07,aresample=48000"}
ONES="zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS="_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
def iw(n):
    n=int(n)
    if n<20: return ONES[n]
    if n<100: return TENS[n//10]+("" if n%10==0 else " "+ONES[n%10])
    if n<1000: return ONES[n//100]+" hundred"+("" if n%100==0 else " "+iw(n%100))
    return iw(n//1000)+" thousand"+("" if n%1000==0 else ", "+iw(n%1000))
def dw(x,dec):  # decimal words
    s=("%."+str(dec)+"f")%abs(x); a,b=(s.split(".")+[""])[:2]
    return iw(int(a))+((" point "+" ".join(ONES[int(c)] for c in b)) if dec>0 and b else "")
def r2(x): return round(x+0.0,2)
def sgn(x): return 1 if r2(x)>0 else (-1 if r2(x)<0 else 0)
# ---------- data ----------
asp=json.load(open(DD+"aspiData.json")); snp=json.load(open(DD+"snpData.json")); ms=json.load(open(DD+"marketSummery.json"))
dm=json.load(open(DD+"dailyMarketSummery.json"))[0][0]; ch=[x["v"] for x in json.load(open(DD+"chartData.json"))]
secs=[x for x in json.load(open(DD+"allSectors.json")) if x["name"] not in("S&P SL20","ALL SHARE PRICE INDEX")]
ts=json.load(open(DD+"tradeSummary.json"))["reqTradeSummery"]
tl_lead=json.load(open(DD+"turnoverLeaders.json"))
smap=json.load(open("sector_map.json"))
tz=dt.timezone(dt.timedelta(hours=5,minutes=30))
T0=dt.datetime.fromtimestamp(asp["timestamp"]/1000,tz); asOf=T0.strftime("%d %b %Y %H:%M SLT").upper(); dstr=T0.strftime("%d %b %Y").upper(); dnum=T0.strftime("%d/%m/%Y")
fBuy=dm["equityForeignPurchase"]/1e6; fSell=dm["equityForeignSales"]/1e6; net=fBuy-fSell
mkt=ms["tradeVolume"]
mode=MODE_ARG if MODE_ARG!="auto" else ("green" if asp["change"]>0 and net>=0 else "red")
def tk(s): a,b=s.split(".")[:2]; return a+(".X" if b.startswith("X") else "")
def short(n): return re.sub(r"\s+"," ",n.replace(" PLC","").strip()).title().replace("&","and")
traded=[x for x in ts if (x.get("tradevolume") or 0)>0]
adv=sum(sgn(x["percentageChange"] or 0)>0 for x in traded); dec=sum(sgn(x["percentageChange"] or 0)<0 for x in traded); unch=len(traded)-adv-dec
top5=tl_lead[:5]; s5=100*sum(x["turnover"] for x in top5)/mkt
# sector normalisation for company->sector map
def nz(s): return re.sub(r"[^a-z]","",re.sub(r"\(.*?\)","",s.lower()))
ALIAS={"realestate":"realestatemanagementdevelopment","realestatedevelopment":"realestatemanagementdevelopment","diversifiedfinancial":"diversifiedfinancials","diversifiedfinancialservices":"diversifiedfinancials","consumerfinance":"diversifiedfinancials","investmentbankingbrokerage":"diversifiedfinancials","propertycasualtyinsurance":"insurance","multilineinsurance":"insurance","applicationsoftware":"softwareservices","healthcareequipmentservices":"healthcareequipmentservices","independentpowerproducersenergytraders":"utilities","powerandenergy":"utilities"}
def secnorm(s): k=nz(s); return ALIAS.get(k,k)
bysec={}
for x in traded:
    s=smap.get(x["symbol"]);
    if s: bysec.setdefault(secnorm(s),[]).append(x)
unmapped=[x["symbol"] for x in traded if x["symbol"] not in smap or secnorm(smap[x["symbol"]]) not in {nz(y["name"]) for y in secs}]
def movers(secname,n=3):
    L=bysec.get(nz(secname),[])
    g=sorted([x for x in L if sgn(x["percentageChange"])>0],key=lambda x:-x["percentageChange"])[:n]
    d=sorted([x for x in L if sgn(x["percentageChange"])<0],key=lambda x:x["percentageChange"])[:n]
    f=lambda x:dict(t=tk(x["symbol"]),p=r2(x["percentageChange"]))
    return dict(g=[f(x) for x in g],d=[f(x) for x in d],n=len(L))
def nm(s): return s.replace("Real Estate Management&Development","Real Estate Mgmt & Development")
base=dict(asOf=asOf,dstr=dstr,dnum=dnum,aspi=dict(v=asp["value"],ch=asp["change"],pct=r2(asp["percentage"]),lo=asp["lowValue"],hi=asp["highValue"]),chart=ch)
def L(role,say,cap,gap=0.25):
    if role=="COMMANDER": say=re.sub(r".s+(?=S)",", ",say)
    return dict(role=role,say=say,cap=cap,gap=gap)
OP,CM="OPERATOR","COMMANDER"
def shot(id,type,target,lines,payload=None): return dict(id=id,type=type,target=target,lines=lines,payload=payload or {})
def pcts(x): return ("+" if r2(x)>0 else ("-" if r2(x)<0 else ""))+"%.2f%%"%abs(x)
def video1():
    out=net<0; m=abs(net)
    hook=shot("hook","hook",5,[L(CM,"Operator. Foreign flow. Now.","Operator. Foreign flow. Now.",0.3),
        L(OP,"Copy, Commander. Foreign capital is "+("leaving." if out else "flowing in."),"Copy, Commander. Foreign capital is "+("leaving." if out else "flowing in."),0.25),
        L(OP,"Net "+("outflow" if out else "inflow")+": "+dw(m,1)+" million rupees.","Net "+("outflow" if out else "inflow")+": LKR %.1fM."%m,0.5)],
        dict(big=("-" if out else "+")+"LKR %.1fM"%m,label="NET FOREIGN "+("OUTFLOW" if out else "INFLOW"),flow="out" if out else "in",dir=-1 if out else 1))
    flow=shot("flow","flow",5,[L(OP,"Sold: "+dw(fSell,1)+" million.","Foreign sold: LKR %.1fM."%fSell,0.5),L(OP,"Bought: "+dw(fBuy,1)+" million.","Foreign bought: LKR %.1fM."%fBuy,0.5)],
        dict(rows=[dict(label="SOLD",val=fSell,dir=-1,li=0),dict(label="BOUGHT",val=fBuy,dir=1,li=1)],net=net,title="CAPITAL "+("OUTFLOW" if out else "INFLOW")))
    a=asp["percentage"]; sp=snp["percentage"]
    wd=lambda x:"up" if sgn(x)>0 else ("down" if sgn(x)<0 else "flat at")
    aspi=shot("aspi","kpi",5,[L(CM,"Give me the indices.","Give me the indices.",0.3),L(OP,"Yes sir. A S P I closed "+wd(a)+" "+dw(a,2)+" percent.","Yes sir. ASPI closed "+wd(a)+" "+"%.2f%%."%abs(a),0.5)],
        dict(tag="INTEL // ALL SHARE PRICE INDEX",title="ASPI",value="{:,.2f}".format(asp["value"]),change=pcts(a)+"   ("+("+" if asp["change"]>=0 else "-")+"%.2f PTS)"%abs(asp["change"]),dir=sgn(a),chart=True))
    sl=shot("sl20","kpi",4,[L(OP,"S and P S L twenty closed "+wd(sp)+" "+dw(sp,2)+" percent.","S&P SL20 closed "+wd(sp)+" "+"%.2f%%."%abs(sp),0.5)],
        dict(tag="INTEL // S&P SL20 BLUE CHIPS",title="S&P SL20",value="{:,.2f}".format(snp["value"]),change=pcts(sp)+"   ("+("+" if snp["change"]>=0 else "-")+"%.2f PTS)"%abs(snp["change"]),dir=sgn(sp),chart=False))
    t1=top5[0]; sh1=100*t1["turnover"]/mkt
    money=shot("money","money",8,[L(CM,"Operator. Where is the money going? Report.","Operator. Where is the money going? Report.",0.3),
        L(OP,"Turnover: "+dw(mkt/1e9,2)+" billion rupees.","Turnover: LKR %.2fB."%(mkt/1e9),0.5),
        L(OP,iw(round(s5)).capitalize()+" percent of it went into five stocks.","%d%% of it went into five stocks."%round(s5),0.5),
        L(OP," ".join(short(t1["name"]).split()[:2])+" alone: "+iw(round(sh1))+" percent."," ".join(short(t1["name"]).split()[:2])+" alone: %d%%."%round(sh1),0.5)],
        dict(total=mkt,s5=s5,rows=[dict(t=tk(x["symbol"]),name=short(x["name"]).upper(),to=x["turnover"],share=100*x["turnover"]/mkt,p=r2(x["pct"])) for x in top5]))
    br=shot("breadth","breadth",6,[L(CM,"Market breadth.","Market breadth.",0.3),
        L(OP,iw(adv).capitalize()+" stocks advanced.","%d stocks advanced."%adv,0.5),L(OP,iw(dec).capitalize()+" declined.","%d declined."%dec,0.5),L(OP,iw(unch).capitalize()+" unchanged.","%d unchanged."%unch,0.5)],
        dict(adv=adv,dec=dec,unch=unch))
    close=shot("close","cmd",3.5,[L(CM,"Stand by for the sector report.","Stand by for the sector report.",0.3),L(OP,"Yes, Commander.","Yes, Commander.",0.3)],dict(text="STAND BY",small="SECTOR REPORT // NEXT VIDEO"))
    end=shot("end","end",4.5,[],dict(l1="CSE // OPS ROOM",l2="DAILY BRIEFING",l3=dstr,l4="NEXT VIDEO: SECTOR REPORT",l5="FOLLOW FOR TOMORROW"))
    return "video1_briefing",[hook,flow,aspi,sl,money,br,close,end]
def video2():
    ss=sorted(secs,key=lambda x:-x["percentage"])
    up=[s for s in secs if sgn(s["percentage"])>0]; dn=[s for s in secs if sgn(s["percentage"])<0]; fl=len(secs)-len(up)-len(dn)
    tiles=[dict(name=nm(s["name"]),pct=r2(s["percentage"])) for s in ss]
    S=[shot("open","cmd",4,[L(CM,"Operator. Sector report. Now.","Operator. Sector report. Now.",0.3),L(OP,"Copy, Commander. "+iw(len(secs)).capitalize()+" sectors scanned.","Copy, Commander. %d sectors scanned."%len(secs),0.5)],dict(text="SECTOR REPORT",small="%d S&P/CSE INDUSTRY GROUPS"%len(secs)))]
    S.append(shot("grid","grid",5,[L(OP,iw(len(up)).capitalize()+" sectors recorded gains.","%d sectors recorded gains."%len(up),0.5),L(OP,iw(len(dn)).capitalize()+" declined.","%d declined."%len(dn),0.5),L(OP,iw(fl).capitalize()+" unchanged.","%d unchanged."%fl,0.5)],dict(tiles=tiles,up=len(up),dn=len(dn),fl=fl)))
    g3=[s for s in ss if sgn(s["percentage"])>0][:3]; d3=[s for s in ss[::-1] if sgn(s["percentage"])<0][:3]
    for i,s in enumerate(g3):
        ln=[L(OP,s["name"].replace("&"," and ").replace("Real Estate Management and Development","Real Estate")+": up "+dw(s["percentage"],2)+" percent.",nm(s["name"])+": up %.2f%%."%s["percentage"],0.6)]
        if i==0: ln.insert(0,L(CM,"Top performers. Report.","Top performers. Report.",0.3))
        S.append(shot("g%d"%i,"rank",3.5,ln,dict(tag="RECORDED GAINS // #%d"%(i+1),name=nm(s["name"]),value=pcts(s["percentage"]),dir=1,pct=r2(s["percentage"]),mv=movers(s["name"]))))
    for i,s in enumerate(d3):
        ln=[L(OP,s["name"].replace("&"," and ")+": down "+dw(s["percentage"],2)+" percent.",nm(s["name"])+": down %.2f%%."%abs(s["percentage"]),0.6)]
        if i==0: ln.insert(0,L(CM,"Decliners. Report.","Decliners. Report.",0.3))
        S.append(shot("l%d"%i,"rank",3.5,ln,dict(tag="DECLINED // #%d"%(i+1),name=nm(s["name"]),value=pcts(s["percentage"]),dir=-1,pct=r2(s["percentage"]),mv=movers(s["name"]))))
    top=g3[0]["name"] if g3 else None; bot=d3[0]["name"] if d3 else None
    wl=[]
    if top: wl.append(L(OP,top.replace("&"," and ")+" recorded the strongest gains.",nm(top)+" recorded the strongest gains.",0.3))
    if bot: wl.append(L(OP,bot.replace("&"," and ")+" came under the most selling pressure.",nm(bot)+" came under the most selling pressure.",0.3))
    wl.append(L(CM,"Understood. Keep monitoring. Out.","Understood. Keep monitoring. Out.",0.3))
    S.append(shot("wrap","cmd",4,wl,dict(text="REPORT COMPLETE",small="%d GAINED // %d DECLINED // %d UNCHANGED"%(len(up),len(dn),fl))))
    S.append(shot("end","end",4.5,[],dict(l1="CSE // OPS ROOM",l2="SECTOR REPORT",l3=dstr,l4="PREVIOUS VIDEO: DAILY BRIEFING",l5="FOLLOW FOR TOMORROW")))
    return "video2_sector_report",S
name,shots={"v1":video1,"v2":video2}[which]()
os.makedirs("tts_d/"+name,exist_ok=True); os.makedirs("audio_d",exist_ok=True)
flat=[l for s in shots for l in s["lines"]]
def mk(a):
    i,l=a; v,r,p,vol=VOICE[l["role"]]; raw="tts_d/%s/r%02d.mp3"%(name,i); out="tts_d/%s/f%02d.wav"%(name,i)
    for k in range(6):
        if subprocess.run(["./venv/bin/edge-tts","--voice",v,"--rate="+r,"--pitch="+p,"--volume="+vol,"--text",l["say"],"--write-media",raw],capture_output=True).returncode==0: break
        time.sleep(3)
    subprocess.run(["ffmpeg","-v","error","-y","-i",raw,"-af",FX[l["role"]],"-ac","1",out],check=True)
    return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",out]).decode())
with ThreadPoolExecutor(4) as ex: durs=list(ex.map(mk,enumerate(flat)))
t=0.3; idx=0; lines=[]; sh=[]
for s in shots:
    s0=t; li=[]; tt=t+0.1
    for l in s["lines"]:
        d=durs[idx]; lines.append(dict(i=idx,role=l["role"],scene=s["id"],cap=l["cap"],start=round(tt,3),dur=round(d,3))); li.append(idx); tt+=d+l["gap"]; idx+=1
    dur=max(s["target"],tt-s0)
    sh.append(dict(id=s["id"],type=s["type"],start=round(s0,3),dur=round(dur,3),lines=li,payload=s["payload"])); t=s0+dur
total=round(t,3)
out=dict(name=name,mode=mode,total=total,lines=lines,shots=sh,data=base,asOf=asOf)
json.dump(out,open("app/src/%s.json"%name,"w"),indent=1); json.dump(out,open("audio_d/%s.tl.json"%name,"w"))
print(name,mode,"total",total,"| adv/dec/unch",adv,dec,unch,"| top5 share %.1f"%s5,"| unmapped traded:",len(unmapped))
for s in sh: print("  %5.1f-%5.1f %-8s| %s"%(s["start"],s["start"]+s["dur"],s["id"]," / ".join(lines[i]["role"][0]+": "+lines[i]["cap"] for i in s["lines"])))
if which=="v2":
    for s in sh:
        if s["type"]=="rank": print("   ",s["payload"]["name"],s["payload"]["mv"])
