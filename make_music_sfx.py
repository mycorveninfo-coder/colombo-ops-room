#!/usr/bin/env python3
"""make_music_sfx.py <name> - original synthwave/tension music bed + SFX, generated in code (no samples, no copyright).
Reads audio_d/<name>.tl.json (timeline from build_script.py) and config/locked_config.json (audio.music / audio.sfx).
Writes audio_d/<name>.music.wav and audio_d/<name>.sfx.wav (mono, 48 kHz). Deterministic: same timeline -> same files.
"""
import json, numpy as np
from scipy.signal import lfilter, butter, sosfilt
import wave, sys
NAME=sys.argv[1]
CFG=json.load(open("config/locked_config.json")); MU=CFG["audio"]["music"]; SF=CFG["audio"]["sfx"]
SR=CFG["audio"]["sample_rate"]
T=json.load(open("audio_d/"+NAME+".tl.json")); total=T["total"]; N=int(total*SR)+SR
rng=np.random.default_rng(MU["seed"])
t=np.arange(N)/SR
def saw(f, ph=0):  # f can be array
    p=np.cumsum(np.broadcast_to(f,(N,))/SR)+ph
    return 2*(p%1)-1
def lp(x,fc,order=2): return sosfilt(butter(order,fc,'low',fs=SR,output='sos'),x)
def hp(x,fc,order=2): return sosfilt(butter(order,fc,'high',fs=SR,output='sos'),x)
def bp(x,lo,hi): return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x)
BPM=MU["bpm_green"] if T["mode"]=="green" else MU["bpm_red"]; beat=60/BPM; bar=4*beat
# chord roots (Hz, octave 2): red = Am-F-Dm-E (minor, tense); green = C-G-Am-F (major, bright)
GREEN=T["mode"]=="green"
prog=[tuple(c) for c in (MU["chords_green"] if GREEN else MU["chords_red"])]
root=np.zeros(N); 
pad=np.zeros(N)
for k in range(int(total/(2*bar))+2):
    r,iv=prog[k%4]; a=int(k*2*bar*SR); b=min(N,int((k+1)*2*bar*SR))
    if a>=N: break
    root[a:b]=r
pad_f=[root*2**(s/12) for s in (0,7,12,15)]
for i,f in enumerate(pad_f):
    for det in (-0.12,0.12):
        pad+=saw(f*2**(det/12), rng.random())
pad=lp(pad, 900)*MU["pad_gain"]
lfo=0.6+0.4*np.sin(2*np.pi*t/ (bar*2))
pad*=lfo
# driving 8th/16th bass pulse
step=beat/4; idx=(t/step).astype(int); ph=(t%step)/step
env=np.exp(-ph*5)
bass=saw(root/2)*0.6+saw(root/2*1.005)*0.4
bass=lp(bass,380)*env*MU["bass_gain"]
# kick (heartbeat) on beats 1 and 3, sub boom
kick=np.zeros(N)
kd=int(0.35*SR); kt=np.arange(kd)/SR
kw=np.sin(2*np.pi*np.cumsum(45+70*np.exp(-kt*30))/SR)*np.exp(-kt*9)
for k in range(int(total/beat)):
    if k%2==0:
        a=int(k*beat*SR); kick[a:a+kd]+=kw[:max(0,min(kd,N-a))]
kick*=MU["kick_gain"]
# ticking hats on 8ths (clock-like)
hat=np.zeros(N); hd=int(0.04*SR); hn=hp(rng.standard_normal(hd),7000)*np.exp(-np.arange(hd)/SR*120)
for k in range(int(total/(beat/2))):
    a=int(k*beat/2*SR); g=MU["hat_gain_on"] if k%2 else MU["hat_gain_off"]
    hat[a:a+hd]+=hn[:max(0,min(hd,N-a))]*g
# intro: music enters after hook with filter opening
music=pad+bass+kick+hat
open_env=np.clip((t-0.0)/3.0,0,1)
music*= 0.35+0.65*open_env
# SFX
sfx=np.zeros(N)
def add(sig,at,g=1.0):
    a=int(at*SR); n=min(len(sig),N-a)
    if n>0: sfx[a:a+n]+=sig[:n]*g
def boom(d=2.2):
    n=int(d*SR); tt=np.arange(n)/SR
    s=np.sin(2*np.pi*np.cumsum(38+60*np.exp(-tt*8))/SR)*np.exp(-tt*2.2)
    s+=lp(rng.standard_normal(n),300)*np.exp(-tt*4)*0.6
    return s
def blip(f=1800,d=0.07):
    n=int(d*SR); tt=np.arange(n)/SR; return np.sin(2*np.pi*f*tt)*np.exp(-tt*50)
def riser(d=1.2):
    n=int(d*SR); tt=np.arange(n)/SR
    s=bp(rng.standard_normal(n),800,6000)*(tt/d)**2
    return s*0.5
def glitch(d=0.25):
    n=int(d*SR); s=rng.standard_normal(n); s=np.sign(s)*(np.abs(s)>1.2)
    return hp(s,2000)*0.3*np.exp(-np.arange(n)/SR*10)
def alarm(d=1.0):
    n=int(d*SR); tt=np.arange(n)/SR; f=np.where((tt*4)%1<0.5,880,660)
    return np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*0.08*np.exp(-tt*1.5)
add(boom(),0.0,0.9); add(glitch(),0.05,1)
prev=None; cues=[]
for L in T["lines"]:
    add(blip(2200 if L["role"]=="COMMANDER" else 1700),L["start"]-0.08,0.22)
    add(blip(1300,0.05),L["start"]+L["dur"]+0.01,0.12)
    if L["scene"]!=prev and prev is not None:
        add(riser(0.9),L["start"]-0.9,1.0); add(boom(1.6),L["start"]-0.02,0.55); add(glitch(),L["start"]-0.03,0.8); cues.append(L["start"])
    prev=L["scene"]
    # typing ticks while the caption types (first ~60% of line)
    nch=len(L["cap"]); tdur=min(L["dur"]*0.6, nch*0.035)
    for c in range(0,nch,2):
        add(blip(4000+rng.integers(0,1500),0.012), L["start"]+c/nch*tdur, 0.05)
for L in T["lines"]:   # alarm siren at the very start of the hook, red mode only (locked behaviour)
    if (not GREEN or not SF["alarm_red_only"]) and L["scene"]==SF["alarm_scene"] and L["i"]==SF["alarm_line_index"]: add(alarm(1.0),L["start"]-0.3,0.8)
fade=np.clip((total-t)/MU["fade_out_s"],0,1)
music*=fade; 
def w(path,x):
    x=np.clip(x,-1,1); y=(x*32767).astype(np.int16)
    with wave.open(path,'wb') as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes(y.tobytes())
w("audio_d/"+NAME+".music.wav",music*MU["master_gain"]); w("audio_d/"+NAME+".sfx.wav",sfx*SF["master_gain"])
print("ok",total,len(cues))
