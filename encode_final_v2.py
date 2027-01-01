#!/usr/bin/env python3
"""encode_final_v2.py <silent_video.mp4> <mix.wav> <out.mp4> - design v2 final encode (config/v2_config.json "encode"): step2: video stream copied from the Remotion render (PNG frames, CRF 18 set in run_daily.sh, BT.709) - no second compression; AAC 192k stereo, AAC coder 'fast' so the encoded true peak stays under the -1 dBTP QA limit (the default coder pushed the 31 Dec Video 1 to -0.5 dBTP)."""
import json, subprocess, sys
E=json.load(open("config/v2_config.json"))["encode"]
v,a,o=sys.argv[1:4]
cmd=["ffmpeg","-v","error","-y","-i",v,"-i",a,"-map","0:v","-map","1:a","-c:v","copy","-movflags","+faststart","-c:a",E["audio_codec"],"-b:a",E["audio_bitrate"],"-aac_coder","fast","-ac","2","-shortest",o]
print(" ".join(cmd)); subprocess.run(cmd,check=True)
