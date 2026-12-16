#!/usr/bin/env python3
"""make_audio_v2.py <name> - design v2 audio: ORIGINAL code-generated music bed + SFX + voice, ducked mix, -14 LUFS, true peak <= -1 dBTP.

Music (our own synthesis, no samples, nothing copied): ~122 BPM, C minor, pulsing 8th-note bass on C / A-flat / B
(green days: C / A-flat / E-flat / B-flat), heartbeat kick, dark supersaw pads, tremolo strings, soft ticking hats,
quiet arpeggio, risers. True stereo. The music rises in gaps (no one speaking) and ducks smoothly under the voices.
Reads audio_d/<name>.tl.json + tts_d/<name>/fNN.wav. Writes audio_d/<name>.{voice,music,sfx,mix}.wav"""
import json, sys, subprocess, re, numpy as np, wave
from scipy import signal
NAME=sys.argv[1]; CFG=json.load(open("config/v2_config.json")); A=CFG["audio"]; MX=A["mix"]; SR=A["sample_rate"]
T=json.load(open("audio_d/%s.tl.json"%NAME)); DUR=T["total"]; N=int(DUR*SR)+1
rng=np.random.default_rng(A["music"]["seed"])
def wav_write(p,x):
    x=np.atleast_2d(x); x=x if x.shape[0]<=2 else x.T
    if x.shape[0]==1: x=np.vstack([x,x])
    y=(np.clip(x.T,-1,1)*32767).astype(np.int16)
    with wave.open(p,"wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes(y.tobytes())
def lufs(p):
    r=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",p,"-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr
    I=float(re.findall(r"I:\s+(-?[\d.]+|-inf) LUFS",r)[-1]); tp=re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS",r)
    return I,(float(tp[-1]) if tp else None)
def db(x): return 10**(x/20)
NOTE={"C":0,"Db":1,"D":2,"Eb":3,"E":4,"F":5,"Gb":6,"G":7,"Ab":8,"A":9,"Bb":10,"B":11}
def hz(name,octave): return 440*2**((NOTE[name]+12*(octave+1)-69)/12)
mode=T["mode"]; bpm=A["music"]["bpm"]; beat=60/bpm; bar=4*beat; s16=beat/4
bass=A["music"]["bass_red" if mode=="red" else "bass_green"]
CH_RED={"C":["C","Eb","G"],"Ab":["Ab","C","Eb"],"B":["G","B","D"],"Eb":["Eb","G","Bb"],"Bb":["Bb","D","F"]}
CH_GREEN={"C":["C","Eb","G"],"Ab":["Ab","C","Eb"],"Eb":["Eb","G","Bb"],"Bb":["Bb","D","F"],"B":["G","B","D"]}
CH=CH_RED if mode=="red" else CH_GREEN
t=np.arange(N)/SR
L=np.zeros(N); R=np.zeros(N)
def add(x,start,pan=0.0,gain=1.0):
    a=int(start*SR); 
    if a>=N: return
    x=x[:N-a]*gain; l=np.cos((pan+1)*np.pi/4); r=np.sin((pan+1)*np.pi/4)
    L[a:a+len(x)]+=x*l*1.414; R[a:a+len(x)]+=x*r*1.414
def saw(f,n,ph=0.0): tt=np.arange(n)/SR; return 2*((tt*f+ph)%1)-1
def lp(x,fc,o=2): b,a=signal.butter(o,min(fc,SR/2*0.95)/(SR/2)); return signal.lfilter(b,a,x)
def hp(x,fc,o=2): b,a=signal.butter(o,fc/(SR/2),"high"); return signal.lfilter(b,a,x)
def bp(x,f1,f2): b,a=signal.butter(2,[f1/(SR/2),f2/(SR/2)],"band"); return signal.lfilter(b,a,x)
nb=int(DUR/bar)+2
# 1) pulsing bass, 8th notes (root + octave layer for phone speakers)
for b in range(nb):
    root=bass[b%len(bass)]; f=hz(root,1 if NOTE[root]>=8 else 2)
    for k in range(8):
        st=b*bar+k*beat/2; n=int(beat/2*SR)
        env=np.minimum(1,np.arange(n)/(0.004*SR))*np.exp(-np.arange(n)/SR/0.16)
        x=lp(saw(f,n)+0.5*saw(f*1.005,n),380) *env
        x2=hp(lp(saw(f*2,n)+0.6*saw(f*4,n)+0.3*saw(f*3,n),3600),150)*env*0.95
        acc=1.0 if k%2==0 else 0.8
        add(x*0.26*acc,st,0); add(x2*0.42*acc,st,-0.2 if k%2 else 0.2)
# 2) heartbeat kick (lub-dub on beats 1 and 3)
def kick(n=int(0.35*SR),f0=110,f1=42):
    tt=np.arange(n)/SR; f=f1+(f0-f1)*np.exp(-tt/0.04); ph=2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*np.exp(-tt/0.16)+0.3*hp(rng.standard_normal(n),2000)*np.exp(-tt/0.004)
K=kick()
for b in range(nb):
    for bt in (0,2):
        st=b*bar+bt*beat; add(K*0.24,st); add(K*0.15,st+beat*0.3)
# 3) dark supersaw pads (stereo detune), one chord per bar
for b in range(nb):
    ch=CH[bass[b%len(bass)]]; n=int(bar*1.25*SR); tt=np.arange(n)/SR
    env=np.minimum(1,tt/0.35)*np.minimum(1,np.maximum(0,(bar*1.25-tt)/0.4))
    for j,nm in enumerate(ch):
        f=hz(nm,3 if j==0 else 4) if nm not in ("Ab","B","Bb") else hz(nm,3)
        for d,pan in ((-9,-0.8),(-3,-0.3),(3,0.3),(9,0.8)):
            x=saw(f*2**(d/1200),n,ph=rng.random()); x=lp(x,1900+500*np.sin(b*0.7),2)*env
            add(x*0.085,b*bar,pan)
# 4) tremolo strings (mid/high body), 16th tremolo on the chord 5th + root
for b in range(nb):
    ch=CH[bass[b%len(bass)]]; n=int(bar*SR); tt=np.arange(n)/SR
    trem=0.55+0.45*np.cos(2*np.pi*tt/s16)
    for j,(nm,oc,pan) in enumerate(((ch[0],5,-0.6),(ch[2],5,0.6),(ch[1],5,0.0))):
        f=hz(nm,oc); x=lp(saw(f,n,ph=rng.random())+saw(f*1.003,n,ph=rng.random()),4200)*trem*np.minimum(1,tt/0.2)*np.minimum(1,(bar-tt)/0.1)
        add(x*0.05*(0.7 if j==2 else 1),b*bar,pan)
# 5) ticking hi-hat 16ths (stereo)
H=hp(rng.standard_normal(int(0.05*SR)),7000,4)*np.exp(-np.arange(int(0.05*SR))/SR/0.012)
for i in range(int(DUR/s16)+2):
    acc=1.0 if i%4==2 else (0.55 if i%2 else 0.4)
    add(H*0.30*acc,i*s16,0.55 if i%2 else -0.55)
# 6) quiet plucked arpeggio with ping-pong delay
for b in range(nb):
    ch=CH[bass[b%len(bass)]]; seq=[ch[0],ch[1],ch[2],ch[1]]
    for i in range(16):
        if i%2==1 and i%8!=7: continue
        nm=seq[(i//2)%4]; f=hz(nm,5); n=int(0.22*SR); tt=np.arange(n)/SR
        x=lp(saw(f,n)*0.6+np.sin(2*np.pi*2*f*tt)*0.3,3600)*np.exp(-tt/0.07)
        st=b*bar+i*s16; add(x*0.11,st,-0.75); add(x*0.06,st+3*s16,0.8)
# 7) risers every 8 bars + into the end card
def riser(d):
    n=int(d*SR); tt=np.arange(n)/SR; x=rng.standard_normal(n)
    out=np.zeros(n); seg=int(0.05*SR)
    for a in range(0,n,seg):
        fc=300+6000*(a/n)**2; out[a:a+seg]=bp(x[a:a+seg+0],fc*0.7,min(fc*1.3,20000))[:len(out[a:a+seg])]
    return out*(tt/d)**2
for b in range(7,nb,8): add(riser(bar)*0.06,b*bar,0.2)
music=np.vstack([L,R]); music=np.vstack([hp(music[0],32),hp(music[1],32)])
side=(music[0]-music[1])*0.45; music=np.vstack([music[0]+side,music[1]-side])
fo=int(1.2*SR); music[:,-fo:]*=np.linspace(1,0,fo); music[:,:int(0.02*SR)]*=np.linspace(0,1,int(0.02*SR))
# ---- SFX (scene whooshes, fly-in impact, typing, card blips, red-mode alert) ----
SL=np.zeros(N); SRr=np.zeros(N)
def sadd(x,st,pan=0,g=1.0):
    a=int(st*SR)
    if a<0 or a>=N: return
    x=x[:N-a]*g; l=np.cos((pan+1)*np.pi/4); r=np.sin((pan+1)*np.pi/4); SL[a:a+len(x)]+=x*l*1.414; SRr[a:a+len(x)]+=x*r*1.414
def whoosh(d=0.45):
    n=int(d*SR); tt=np.arange(n)/SR; x=rng.standard_normal(n); out=np.zeros(n); seg=int(0.02*SR)
    for a in range(0,n,seg):
        fc=500+3500*np.sin(np.pi*a/n); out[a:a+seg]=bp(x[a:a+seg],fc*0.6,fc*1.4)[:len(out[a:a+seg])]
    return out*np.sin(np.pi*tt/d)**2
def impact():
    k=kick(int(1.2*SR),90,32)*1.2; n=len(k); tt=np.arange(n)/SR
    return k+lp(rng.standard_normal(n),600)*np.exp(-tt/0.35)*0.5
def click():
    n=int(0.012*SR); return hp(rng.standard_normal(n),3000)*np.exp(-np.arange(n)/SR/0.002)
def blip(f=1800,d=0.09):
    tt=np.arange(int(d*SR))/SR; return np.sin(2*np.pi*f*tt)*np.exp(-tt/0.025)
FS=T["fly"]
for sc in T["scenes"][1:]:
    sadd(whoosh(),sc["start"]-0.2,pan=0.0,g=0.35)
    if sc.get("card"): sadd(blip(1700),sc["start"]+0.25,0.2,0.22); sadd(blip(2300),sc["start"]+0.33,-0.2,0.15)
sadd(whoosh(1.4),FS["start"]+0.2,0,0.4); sadd(impact(),FS["end"]-0.05,0,0.55)
end=[s for s in T["scenes"] if s["hero"]=="end"][0]["start"]; sadd(impact(),end,0,0.45)
title=T["title"]; tchars=sum(len(x) for x in title); per=1.5/tchars
for i in range(tchars): sadd(click(),0.2+i*per,((i%5)-2)/4,0.25)
if mode=="red":
    tt=np.arange(int(0.18*SR))/SR
    for k in range(3):
        tone=np.sin(2*np.pi*(880 if k%2==0 else 660)*tt)*np.sin(np.pi*tt/0.18)
        sadd(tone,0.05+k*0.22,0,0.12)
sfx=np.vstack([SL,SRr])
# ---- voice ----
v=np.zeros(N); speech=np.zeros(N,bool)
for l in T["lines"]:
    raw=subprocess.check_output(["ffmpeg","-v","error","-i","tts_d/%s/f%02d.wav"%(NAME,l["clip"]),"-f","s16le","-ac","1","-ar",str(SR),"-"])
    x=np.frombuffer(raw,np.int16)/32768; a=int(l["start"]*SR); v[a:a+len(x)]+=x[:N-a]
    speech[a:min(N,a+int(l["dur"]*SR))]=True
v=v/np.max(np.abs(v))*0.9
wav_write("audio_d/%s.voice.wav"%NAME,v); wav_write("audio_d/%s.music.wav"%NAME,music/np.max(np.abs(music))*0.9); wav_write("audio_d/%s.sfx.wav"%NAME,sfx/max(1e-9,np.max(np.abs(sfx)))*0.9)
vI,_=lufs("audio_d/%s.voice.wav"%NAME); mI,_=lufs("audio_d/%s.music.wav"%NAME); sI,_=lufs("audio_d/%s.sfx.wav"%NAME)
# ---- ducking envelope (control rate 100 Hz, asymmetric smoothing in dB) ----
CR=100; nc=int(DUR*CR)+2; tgt=np.zeros(nc)
pre=MX["pre_duck_s"]
for l in T["lines"]:
    a=int((l["start"]-pre)*CR); b=int((l["start"]+l["dur"])*CR); tgt[max(0,a):b]=MX["duck_db"]
env=np.zeros(nc); cur=0.0
ka=1-np.exp(-1/(MX["duck_attack_s"]*CR/3)); kr=1-np.exp(-1/(MX["duck_release_s"]*CR/3))
for i in range(nc):
    k=ka if tgt[i]<cur else kr; cur+=k*(tgt[i]-cur); env[i]=cur
g=db(np.interp(np.arange(N)/SR,np.arange(nc)/CR,env))
mg=db(vI+MX["music_gap_db"]-mI)
mus=music/np.max(np.abs(music))*0.9*mg*g
sg=db(vI+MX["sfx_db"]-sI-6)
mix=np.vstack([v,v])*1.0+mus+sfx/max(1e-9,np.max(np.abs(sfx)))*0.9*sg
pre_p="audio_d/%s.premix.wav"%NAME
mx=np.max(np.abs(mix)); mix=mix/mx*0.5
wav_write(pre_p,mix)
I0,_=lufs(pre_p); gain=MX["target_lufs"]-I0
ceil=db(MX["true_peak_ceiling_db"])
out="audio_d/%s.mix.wav"%NAME
subprocess.run(["ffmpeg","-v","error","-y","-i",pre_p,"-af","volume=%.3fdB,aresample=192000,alimiter=limit=%.4f:attack=4:release=60:level=disabled,aresample=%d"%(gain,ceil,SR),"-c:a","pcm_s16le",out],check=True)
I1,tp=lufs(out)
# report: music level in gaps vs speech
def seg_lufs(mask_val):
    m=speech if mask_val else ~speech
    y=mus[:, m]; 
    return 10*np.log10(np.mean(y**2)+1e-12)
print("%s voice %.1f LUFS | music raw %.1f | mix %.2f LUFS, TP %.2f dBTP | music RMS speech %.1f dB vs gaps %.1f dB"%(NAME,vI,mI,I1,tp,seg_lufs(True),seg_lufs(False)))
