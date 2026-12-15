
import json, numpy as np, wave, subprocess
SR=48000
T=json.load(open("app/src_timeline.json")); N=int(T["total"]*SR)+SR
v=np.zeros(N)
for L in T["lines"]:
    raw=subprocess.check_output(["ffmpeg","-v","error","-i",f"tts/fx_{L['i']:02d}.wav","-f","s16le","-ac","1","-ar","48000","-"])
    x=np.frombuffer(raw,np.int16)/32768; a=int(L["start"]*SR); v[a:a+len(x)]+=x[:N-a]
v=v/np.max(np.abs(v))*0.9
with wave.open("audio/voice.wav","wb") as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((v*32767).astype(np.int16).tobytes())
print("voice ok")
