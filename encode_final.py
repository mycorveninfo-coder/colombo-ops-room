#!/usr/bin/env python3
"""encode_final.py <silent_video.mp4> <mix.wav> <out.mp4> - muxes picture + audio and encodes the final H.264/AAC file (config.encode)."""
import json, subprocess, sys
E=json.load(open("config/locked_config.json"))["encode"]
v,a,o=sys.argv[1:4]
cmd=["ffmpeg","-v","error","-y","-i",v,"-i",a,"-map","0:v","-map","1:a","-c:v","libx264","-preset",E["preset"],"-crf",str(E["crf"]),"-maxrate",E["maxrate"],"-bufsize",E["bufsize"],"-pix_fmt",E["pix_fmt"],"-profile:v",E["profile"],"-movflags","+faststart","-c:a",E["audio_codec"],"-b:a",E["audio_bitrate"],"-shortest",o]
print(" ".join(cmd)); subprocess.run(cmd,check=True)
