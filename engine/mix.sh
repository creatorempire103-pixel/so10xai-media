#!/usr/bin/env bash
# Final mix + mux:  mix.sh video_silent.mp4 vo.wav music.wav sfx.wav out.mp4
# Levels match the reference: VO ~ -13.5 LUFS, music+SFX bed ~9 dB under it,
# music ducked under the voice, master -12 LUFS integrated, true peak -1 dBTP.
set -euo pipefail
V="$1"; VO="$2"; MU="$3"; SFX="$4"; OUT="$5"
ffmpeg -v error -y -i "$V" -i "$VO" -i "$MU" -i "$SFX" -filter_complex "
[1:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,asplit=2[vo][key];
[2:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=-15dB[mu0];
[mu0][key]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=250[mu];
[3:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=-3dB[fx];
[vo][mu][fx]amix=inputs=3:normalize=0,loudnorm=I=-12:TP=-1:LRA=7,aresample=48000[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest "$OUT"
echo "mixed -> $OUT"
ffmpeg -hide_banner -i "$OUT" -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1
