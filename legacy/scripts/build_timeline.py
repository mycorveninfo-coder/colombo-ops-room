import json, subprocess, datetime as dt
tz=dt.timezone(dt.timedelta(hours=5,minutes=30))
L=json.load(open("script.json"))
FPS=30; t=0.45; tl=[]
for i,l in enumerate(L):
    d=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"tts/fx_{i:02d}.wav"]).decode())
    if i>0:
        prev=L[i-1]; t += 0.32 if prev["scene"]!=l["scene"] else 0.2
    tl.append(dict(i=i,role=l["role"],scene=l["scene"],cap=l["cap"],start=round(t,3),dur=round(d,3),voice=l["voice"]))
    t+=d
end=t+1.9
print("total",round(end,2))
D="data/"
asp=json.load(open(D+"aspiData.json")); snp=json.load(open(D+"snpData.json")); ms=json.load(open(D+"marketSummery.json"))
dm=json.load(open(D+"dailyMarketSummery.json"))[0][0]
ch=json.load(open(D+"chartData.json"))
sec=json.load(open(D+"allSectors.json"))
sec=[dict(name=x["name"],pct=round(x["percentage"],2)) for x in sec if x["name"] not in("S&P SL20","ALL SHARE PRICE INDEX")]
ann=json.load(open(D+"approvedAnnouncement.json"))["approvedAnnouncements"]
ann=[f'{x["company"].strip()} // {x["announcementCategory"]}' for x in ann if x.get("dateOfAnnouncement")=="15 Dec 2026"]
data=dict(asOf=dt.datetime.fromtimestamp(asp["timestamp"]/1000,tz).strftime("%d %b %Y %H:%M SLT"),
 aspi=dict(v=asp["value"],ch=asp["change"],pct=round(asp["percentage"],2),lo=asp["lowValue"],hi=asp["highValue"]),
 snp=dict(v=snp["value"],ch=snp["change"],pct=snp["percentage"]),
 turnover=ms["tradeVolume"], trades=ms["trades"], shareVol=ms["shareVolume"],
 fBuy=dm["equityForeignPurchase"], fSell=dm["equityForeignSales"],
 chart=[x["v"] for x in ch],
 gainers=[dict(sym="MDL",name="MYLAND DEVELOPMENTS",px=23.10,pct=24.86),dict(sym="MULL",name="MULLER & PHIPPS",px=5.80,pct=13.73),dict(sym="SEMB",name="SMB FINANCE",px=1.00,pct=11.11)],
 losers=[dict(sym="CTLD",name="C T LAND DEVELOPMENT",px=37.90,pct=-6.65),dict(sym="PARA",name="PARAGON CEYLON",px=501.00,pct=-6.22),dict(sym="KPHL",name="KAPRUKA HOLDINGS",px=19.60,pct=-6.22)],
 active=[dict(sym="JKH",name="JOHN KEELLS HOLDINGS",to=105758448.0),dict(sym="SAMP",name="SAMPATH BANK",to=88973967.25)],
 sectors=sorted(sec,key=lambda x:-x["pct"]), ann=ann)
json.dump(dict(fps=FPS,total=round(end,3),lines=tl,data=data),open("app/src_timeline.json","w"),indent=1)
print(data["asOf"], data["fBuy"], data["fSell"], len(data["chart"]))
for x in tl: print(x["i"],x["role"],x["start"],x["dur"])