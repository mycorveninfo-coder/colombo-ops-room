
import json, subprocess, sys, os, time, datetime as dt
from concurrent.futures import ThreadPoolExecutor
ROOT="/workspace/cse-ops-room"; os.chdir(ROOT)
VOICE={"OPERATOR":("en-US-AriaNeural","+10%","-4Hz"),"COMMANDER":("en-US-ChristopherNeural","+2%","-14Hz"),"ANALYST":("en-GB-RyanNeural","+8%","-6Hz")}
FX="silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,highpass=f=170,lowpass=f=7000,equalizer=f=2400:t=q:w=1.2:g=4,equalizer=f=300:t=q:w=1:g=-2,acompressor=threshold=-20dB:ratio=4:attack=5:release=80:makeup=3,aecho=0.8:0.5:38|71:0.18|0.10,aresample=48000"
W="zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
def pct_say(x):
    s="%.2f"%abs(x); a,b=s.split("."); return W[int(a)]+" point "+" ".join(W[int(c)] for c in b)
def f2(x): return "%.2f"%x
# ---------- data ----------
D="data/"
asp=json.load(open(D+"aspiData.json")); snp=json.load(open(D+"snpData.json")); ms=json.load(open(D+"marketSummery.json"))
dm=json.load(open(D+"dailyMarketSummery.json"))[0][0]; ch=[x["v"] for x in json.load(open(D+"chartData.json"))]
sec=[x for x in json.load(open(D+"allSectors.json")) if x["name"] not in("S&P SL20","ALL SHARE PRICE INDEX")]
tz=dt.timezone(dt.timedelta(hours=5,minutes=30))
asOf=dt.datetime.fromtimestamp(asp["timestamp"]/1000,tz).strftime("%d %b %Y %H:%M SLT")
fBuy=dm["equityForeignPurchase"]/1e6; fSell=dm["equityForeignSales"]/1e6; net=fBuy-fSell
def auto_mode():  # data-driven switch: green only when index up AND foreign net flow not negative
    if asp["change"]>0 and net>=0: return "green"
    return "red"
MODE_AUTO=auto_mode()
base=dict(asOf=asOf,aspi=dict(v=asp["value"],ch=asp["change"],pct=round(asp["percentage"],2),lo=asp["lowValue"],hi=asp["highValue"]),chart=ch)
def L(role,say,cap,gap=0.25): return dict(role=role,say=say,cap=cap,gap=gap)
OP,CM,AN="OPERATOR","COMMANDER","ANALYST"
def shot(id,type,target,lines,payload=None): return dict(id=id,type=type,target=target,lines=lines,payload=payload or {})
SL=lambda s: s["name"].replace("&"," and ").replace("  "," ")
sec_s=sorted(sec,key=lambda x:-x["percentage"])
def nm(s): return s["name"].replace("Real Estate Management&Develop","Real Estate")
up=[s for s in sec if round(s["percentage"],2)>0]; dn=[s for s in sec if round(s["percentage"],2)<0]; fl=len(sec)-len(up)-len(dn)
tiles=[dict(name=nm(s),pct=round(s["percentage"],2)) for s in sec_s]
busy=max(sec,key=lambda x:x["sectorTradeToday"] or 0)
def video1():
    return "video1_briefing_draft","red",[
 shot("hook","hook",4,[L(OP,"Foreign capital is leaving. Net outflow: four hundred two point five million.","Foreign capital is leaving. Net outflow: LKR 402.5M.",0.5)],dict(big="-LKR 402.5M",label="NET FOREIGN OUTFLOW",flow="out")),
 shot("flow","flow",6,[L(OP,"Foreigners sold four hundred eighty one million.","Foreigners sold LKR 481M.",0.5),L(OP,"They bought seventy eight million.","They bought LKR 78M.",0.5)],dict(rows=[dict(label="SOLD",val=fSell,col="down",li=0),dict(label="BOUGHT",val=fBuy,col="up",li=1)],net=net)),
 shot("map","map",3.5,[L(CM,"Where is it going?","Where is it going?",0.3),L(OP,"Out of Colombo.","Out of Colombo.",0.5)],dict(flow="out",label="CAPITAL FLOW // OUT OF COLOMBO")),
 shot("aspi","kpi",6,[L(OP,"A S P I: twenty thousand, nine hundred ninety one.","ASPI: 20,991.77",0.5),L(OP,"Up zero point zero five percent.","Up 0.05%.",0.5)],dict(tag="INTEL // ALL SHARE INDEX",title="ASPI",value="{:,.2f}".format(asp["value"]) ,change="+0.05%  (+10.98 pts)",dir=1,chart=True)),
 shot("sl20","kpi",5,[L(OP,"S and P S L twenty: six thousand, sixty six.","S&P SL20: 6,066.81",0.5),L(OP,"Down zero point zero one percent.","Down 0.01%. Flat.",0.5)],dict(tag="INTEL // BLUE CHIPS",title="S&P SL20",value="6,066.81",change="-0.01%  (-0.70 pts)  FLAT",dir=0,chart=False)),
 shot("turn","stat",3.5,[L(OP,"Turnover: one point six one billion rupees.","Turnover: LKR 1.61B.",0.5)],dict(tag="MARKET ACTIVITY",title="TURNOVER",to=ms["tradeVolume"]/1e9,pre="LKR ",suf="B",sub="12,993 TRADES  //  91.7M SHARES")),
 shot("mov","movers",9,[L(OP,"John Keells: one hundred five point eight million traded.","John Keells: LKR 105.8M traded.",0.5),L(OP,"Sampath Bank: eighty nine million.","Sampath Bank: LKR 89.0M.",0.5),L(OP,"Myland: up twenty four point eight six.","Myland: up 24.86%.",0.5),L(OP,"C T Land: down six point six five.","CT Land: down 6.65%.",0.5)],dict(rows=[
   dict(sym="JKH",name="JOHN KEELLS HOLDINGS",main="LKR 105.8M TRADED",dir=0,li=0),dict(sym="SAMP",name="SAMPATH BANK",main="LKR 89.0M TRADED",dir=0,li=1),
   dict(sym="MDL",name="MYLAND DEVELOPMENTS",main="+24.86%",dir=1,li=2),dict(sym="CTLD",name="C T LAND DEVELOPMENT",main="-6.65%",dir=-1,li=3)])),
 shot("cmd","cmd",3,[L(CM,"Monitoring all sectors.","Monitoring all sectors.",0.4)],dict(text="MONITORING ALL SECTORS")),
 shot("end","end",5.5,[L(OP,"Sector sweep next.","Sector sweep next.",0.2)],dict(l1="CSE // OPS ROOM",l2="DAILY BRIEFING",l3="15 DEC 2026",l4="SECTOR SWEEP NEXT",l5="FOLLOW FOR TOMORROW")),
 ]
def video2():
    t3=sec_s[:3]; b3=sec_s[::-1][:3]
    S=[shot("open","cmd",4,[L(CM,"Sector sweep.","Sector sweep.",0.3),L(OP,"Scanning all twenty sectors.","Scanning all twenty sectors.",0.4)],dict(text="SECTOR SWEEP",small="SCANNING 20 SECTORS"))]
    S.append(shot("grid","grid",5,[L(OP,"%s sectors up. %s down. One flat."%(W[len(up)].capitalize(),W[len(dn)].capitalize()),"%d up. %d down. %d flat."%(len(up),len(dn),fl),0.6)],dict(tiles=tiles,up=len(up),dn=len(dn),fl=fl)))
    for i,s in enumerate(t3):
        S.append(shot("g%d"%i,"rank",3.5,[L(OP,"%s, up %s."%(["Top gainer: ","Second: ","Third: "][i]+nm(s).replace("&"," and "),pct_say(s["percentage"])),"%s: +%.2f%%"%(nm(s),s["percentage"]),0.6)],dict(tag="TOP GAINER #%d"%(i+1),name=nm(s),value="+%.2f%%"%s["percentage"],dir=1,pct=s["percentage"])))
    for i,s in enumerate(b3):
        S.append(shot("l%d"%i,"rank",3.5,[L(OP,"%s, down %s."%(["Top loser: ","Second: ","Third: "][i]+nm(s).replace("&"," and "),pct_say(s["percentage"])),"%s: -%.2f%%"%(nm(s),abs(s["percentage"])),0.6)],dict(tag="TOP LOSER #%d"%(i+1),name=nm(s),value="-%.2f%%"%abs(s["percentage"]),dir=-1,pct=s["percentage"])))
    S.append(shot("busy","rank",4,[L(AN,"Busiest sector: %s. %s trades."%(nm(busy).replace("&"," and "),"{:,}".format(int(busy["sectorTradeToday"]))),"Busiest: %s, %s trades."%(nm(busy),"{:,}".format(int(busy["sectorTradeToday"]))),0.6)],dict(tag="MOST TRADES TODAY",name=nm(busy),value="{:,} TRADES".format(int(busy["sectorTradeToday"])),dir=0,pct=0)))
    S.append(shot("wrap","cmd",5,[L(CM,"Insurance led. Telecom lagged.","Insurance led. Telecom lagged.",0.5),L(CM,"Monitoring all sectors.","Monitoring all sectors.",0.4)],dict(text="SWEEP COMPLETE",small="14 UP  //  5 DOWN  //  1 FLAT")))
    S.append(shot("end","end",6,[L(OP,"Full briefing in video one.","Full briefing in Video 1.",0.2)],dict(l1="CSE // OPS ROOM",l2="SECTOR SWEEP",l3="15 DEC 2026",l4="FULL BRIEFING IN VIDEO 1",l5="FOLLOW FOR TOMORROW")))
    return "video2_sectors_draft","red",S
def green():
    return "green_mode_preview","green",[
 shot("hook","hook",2,[L(OP,"Green on the board.","Green on the board.",0.2)],dict(big="WINNERS",label="TODAY'S TOP GAINERS",flow="in")),
 shot("mov","movers",7,[L(OP,"Myland surged twenty four point eight six.","Myland surged 24.86%.",0.4),L(OP,"Muller and Phipps, thirteen point seven three.","Muller & Phipps: +13.73%.",0.4),L(OP,"S M B Finance: eleven point one one.","SMB Finance: +11.11%.",0.4)],dict(rows=[
   dict(sym="MDL",name="MYLAND DEVELOPMENTS",main="+24.86%",dir=1,li=0),dict(sym="MULL",name="MULLER & PHIPPS",main="+13.73%",dir=1,li=1),dict(sym="SEMB",name="SMB FINANCE",main="+11.11%",dir=1,li=2)])),
 shot("aspi","kpi",4,[L(OP,"A S P I: up zero point zero five percent.","ASPI: up 0.05%.",0.5)],dict(tag="INTEL // ALL SHARE INDEX",title="ASPI",value="20,991.77",change="+0.05%  (+10.98 pts)",dir=1,chart=True)),
 ]
which=sys.argv[1]
name,mode,shots={"v1":video1,"v2":video2,"g":green}[which]()
if which!="g": mode=sys.argv[2] if len(sys.argv)>2 else mode
if which=="v1" and mode=="auto": mode=MODE_AUTO
# ---------- TTS ----------
os.makedirs("tts_d/"+name,exist_ok=True); os.makedirs("audio_d",exist_ok=True)
flat=[]
for s in shots:
    for l in s["lines"]: flat.append(l)
def mk(a):
    i,l=a; v,r,p=VOICE[l["role"]]; raw="tts_d/%s/r%02d.mp3"%(name,i); out="tts_d/%s/f%02d.wav"%(name,i)
    for k in range(5):
        if subprocess.run(["./venv/bin/edge-tts","--voice",v,"--rate="+r,"--pitch="+p,"--text",l["say"],"--write-media",raw],capture_output=True).returncode==0: break
        time.sleep(2)
    subprocess.run(["ffmpeg","-v","error","-y","-i",raw,"-af",FX,"-ac","1",out],check=True)
    return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",out]).decode())
with ThreadPoolExecutor(4) as ex: durs=list(ex.map(mk,enumerate(flat)))
# ---------- timeline ----------
t=0.35; idx=0; lines=[]; sh=[]
for s in shots:
    s0=t; li=[]
    tt=t+0.1
    for l in s["lines"]:
        d=durs[idx]; lines.append(dict(i=idx,role=l["role"],scene=s["id"],cap=l["cap"],start=round(tt,3),dur=round(d,3))); li.append(idx); tt+=d+l["gap"]; idx+=1
    dur=max(s["target"],tt-s0)
    sh.append(dict(id=s["id"],type=s["type"],start=round(s0,3),dur=round(dur,3),lines=li,payload=s["payload"])); t=s0+dur
total=round(t+0.2,3)
tl=dict(name=name,mode=mode,total=total,lines=lines,shots=sh,data=base,asOf=asOf)
json.dump(tl,open("app/src/%s.json"%name,"w"),indent=1)
json.dump(tl,open("audio_d/%s.tl.json"%name,"w"))
print(name,mode,"total",total,"auto-mode",MODE_AUTO)
for s in sh: print(" ",s["id"],s["type"],s["start"],s["dur"])
