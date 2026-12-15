#!/usr/bin/env python3
"""qa_check.py <video.mp4> <name> - automatic quality gate for a finished daily video. Exit 0 = PASS, 1 = FAIL (do NOT publish).
Checks: 1080x1920 H.264+AAC | duration within config.qa | file size | loudness (-15 LUFS +-1.5, true peak <= -1 dBTP)
| timeline has no NaN/None/empty text and no banned words | colour rule (direction == sign of the number)
| colour probe: the card on screen really is red for declines, green for gains, gray for exactly flat."""
import json, re, subprocess, sys, os, math
mp4,name=sys.argv[1],sys.argv[2]
C=json.load(open("config/locked_config.json")); Q=C["qa"]; A=C["audio"]["qa"]
T=json.load(open("app/src/%s.json"%name)); fails=[]; notes=[]
def fail(m): fails.append(m)
pr=json.loads(subprocess.check_output(["ffprobe","-v","error","-print_format","json","-show_streams","-show_format",mp4]))
v=[s for s in pr["streams"] if s["codec_type"]=="video"][0]; a=[s for s in pr["streams"] if s["codec_type"]=="audio"]
if (v["width"],v["height"])!=(C["video"]["width"],C["video"]["height"]): fail("resolution %sx%s"%(v["width"],v["height"]))
if v["codec_name"]!="h264": fail("video codec "+v["codec_name"])
if not a or a[0]["codec_name"]!="aac": fail("audio codec missing/not aac")
dur=float(pr["format"]["duration"]); mb=os.path.getsize(mp4)/1e6
if not (Q["min_duration_s"]<=dur<=Q["max_duration_s"]): fail("duration %.2fs outside %s-%s"%(dur,Q["min_duration_s"],Q["max_duration_s"]))
if mb>Q["max_file_mb"]: fail("file %.1f MB > %s MB"%(mb,Q["max_file_mb"]))
notes.append("duration %.2fs, %.1f MB"%(dur,mb))
r=subprocess.run(["ffmpeg","-hide_banner","-i",mp4,"-af","loudnorm=I=%s:TP=%s:LRA=%s:print_format=json"%(C["audio"]["mix"]["loudnorm_I"],C["audio"]["mix"]["loudnorm_TP"],C["audio"]["mix"]["loudnorm_LRA"]),"-f","null","-"],capture_output=True,text=True).stderr
j=json.loads(r[r.rfind("{"):r.rfind("}")+1]); li=float(j["input_i"]); tp=float(j["input_tp"])
if abs(li-A["loudness_target_lufs"])>A["loudness_tolerance_lu"]: fail("loudness %.1f LUFS"%li)
if tp>A["true_peak_max_dbtp"]: fail("true peak %.1f dBTP"%tp)
notes.append("loudness %.1f LUFS, peak %.1f dBTP"%(li,tp))
bad=re.compile(r"\b("+"|".join(re.escape(w) for w in C["banned_words"])+r")\b",re.I)
if len(T["lines"])<Q["min_lines"]: fail("only %d spoken lines"%len(T["lines"]))
for l in T["lines"]:
    if not l["cap"].strip() or "nan" in l["cap"].lower().split() or "None" in l["cap"] or bad.search(l["cap"]): fail("bad caption %r"%l["cap"])
    if l["dur"]<=0.2: fail("voice clip too short: line %d"%l["i"])
if abs(T["total"]-dur)>0.5: fail("timeline total %.2f vs file %.2f"%(T["total"],dur))
def sgn(x): x=round(x,2); return 1 if x>0 else -1 if x<0 else 0
probes=[]
for s in T["shots"]:
    p=s["payload"]
    if s["type"] in("kpi","rank"):
        val=float(re.sub(r"[^0-9.\-]","",p["value"].replace("+","")) or 0) if s["type"]=="rank" else None
        if s["type"]=="rank" and sgn(p["pct"])!=p["dir"]: fail("rank %s direction %s != sign"%(s["id"],p["dir"]))
        if s["type"]=="kpi":
            m=re.match(r"([+-]?)([0-9.]+)%",p["change"]);
            if m and sgn(float(m.group(2))*(-1 if m.group(1)=="-" else 1))!=p["dir"]: fail("kpi %s direction mismatch (%s vs %s)"%(s["id"],p["change"],p["dir"]))
        probes.append((s["id"],s["start"]+min(2.0,s["dur"]-0.5),p["dir"]))
    if s["type"]=="hook": probes.append((s["id"],s["start"]+1.2,p["dir"]))
    if s["type"]=="flow": probes.append((s["id"],s["start"]+s["dur"]-0.4,-1 if p["net"]<0 else 1))
if Q["colour_probe"]["enabled"]:
    for sid,t,d in probes:
        raw=subprocess.check_output(["ffmpeg","-v","error","-ss","%.2f"%t,"-i",mp4,"-frames:v","1","-vf","crop=900:40:90:1000,scale=1:1","-f","rawvideo","-pix_fmt","rgb24","-"])
        R,G,B=raw[0],raw[1],raw[2]
        ok=(R-G>35) if d<0 else (G-R>15) if d>0 else (abs(R-G)<22 and abs(G-B)<35)
        notes.append("colour %-7s dir %+d rgb(%3d,%3d,%3d) %s"%(sid,d,R,G,B,"ok" if ok else "BAD"))
        if not ok: fail("card colour for shot %s (dir %d) is rgb(%d,%d,%d)"%(sid,d,R,G,B))
print("\n".join(notes)); print("QA FAIL: "+"; ".join(fails) if fails else "QA PASS"); sys.exit(1 if fails else 0)
