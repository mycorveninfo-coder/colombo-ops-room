#!/usr/bin/env python3
"""mix_master.py <name> - voice + music (ducked under the voice by sidechain compression) + SFX -> audio_d/<name>.mix.wav at -15 LUFS.
All numbers come from config audio.mix. Prints the exact ffmpeg filter graph it used."""
import json, subprocess, sys
NAME=sys.argv[1]; C=json.load(open("config/locked_config.json"))["audio"]; M=C["mix"]
fg=("[0]asplit=2[v][vsc];[1][vsc]sidechaincompress=threshold=%s:ratio=%s:attack=%s:release=%s[m];[m]volume=%s[mm];[2]volume=%s[ss];"
    "[v][mm][ss]amix=inputs=3:normalize=0,%s,loudnorm=I=%s:TP=%s:LRA=%s[out]")%(M["sidechain_threshold"],M["sidechain_ratio"],M["sidechain_attack_ms"],M["sidechain_release_ms"],M["music_volume"],M["sfx_volume"],M["stereo"],M["loudnorm_I"],M["loudnorm_TP"],M["loudnorm_LRA"])
cmd=["ffmpeg","-v","error","-y","-i","audio_d/%s.voice.wav"%NAME,"-i","audio_d/%s.music.wav"%NAME,"-i","audio_d/%s.sfx.wav"%NAME,"-filter_complex",fg,"-map","[out]","-ar",str(C["sample_rate"]),"audio_d/%s.mix.wav"%NAME]
print(" ".join(cmd)); subprocess.run(cmd,check=True)
