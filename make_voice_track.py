#!/usr/bin/env python3
"""make_voice_track.py <name> - places every processed voice clip (tts_d/<name>/fNN.wav) on the timeline
(audio_d/<name>.tl.json) and writes audio_d/<name>.voice.wav (mono, 48 kHz, peak-normalised to audio.voice_peak)."""
import json, numpy as np, wave, subprocess, sys
NAME=sys.argv[1]; CFG=json.load(open("config/locked_config.json")); SR=CFG["audio"]["sample_rate"]
T=json.load(open("audio_d/"+NAME+".tl.json")); N=int(T["total"]*SR)+SR
v=np.zeros(N)
for L in T["lines"]:
    raw=subprocess.check_output(["ffmpeg","-v","error","-i","tts_d/%s/f%02d.wav"%(NAME,L["i"]),"-f","s16le","-ac","1","-ar",str(SR),"-"])
    x=np.frombuffer(raw,np.int16)/32768; a=int(L["start"]*SR); v[a:a+len(x)]+=x[:N-a]
v=v/np.max(np.abs(v))*CFG["audio"]["voice_peak"]
with wave.open("audio_d/"+NAME+".voice.wav","wb") as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((v*32767).astype(np.int16).tobytes())
print("voice track ok",NAME)
