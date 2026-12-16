#!/usr/bin/env python3
"""encode_final_v2.py <silent_video.mp4> <mix.wav> <out.mp4> - design v2 final encode (config/v2_config.json "encode"): H.264 high, CRF 20 capped at 5 Mb/s, AAC 192k stereo."""
import json, subprocess, sys
E=json.load(open("config/v2_config.json"))["encode"]
v,a,o=sys.argv[1:4]
cmd=["ffmpeg","-v","error","-y","-i",v,"-i",a,"-map","0:v","-map","1:a","-c:v","libx264","-preset",E["preset"],"-crf",str(E["crf"]),"-maxrate",E["maxrate"],"-bufsize",E["bufsize"],"-pix_fmt",E["pix_fmt"],"-profile:v",E["profile"],"-movflags","+faststart","-c:a",E["audio_codec"],"-b:a",E["audio_bitrate"],"-ac","2","-shortest",o]
print(" ".join(cmd)); subprocess.run(cmd,check=True)
