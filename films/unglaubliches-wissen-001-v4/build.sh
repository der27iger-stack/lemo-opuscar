#!/bin/bash
set -euo pipefail
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
LIB=$(CDPATH= cd -- "$HERE/../.." && pwd)
cd "$LIB"
mkdir -p "$HERE/assets" "$HERE/out"
fetch(){ curl --fail --location --connect-timeout 15 --max-time 120 --retry 1 --retry-delay 3 --retry-max-time 130 --user-agent 'WissenReelProduction/1.0 (educational video)' "$1" -o "$2"; }
fetch 'https://upload.wikimedia.org/wikipedia/commons/5/57/Solarsystemscope_texture_4k_venus_atmosphere.jpg' "$HERE/assets/cloud.jpg" || fetch 'https://www.solarsystemscope.com/textures/download/4k_venus_atmosphere.jpg' "$HERE/assets/cloud.jpg"
fetch 'https://upload.wikimedia.org/wikipedia/commons/1/1c/Solarsystemscope_texture_8k_venus_surface.jpg' "$HERE/assets/surface.jpg" || fetch 'https://www.solarsystemscope.com/textures/download/8k_venus_surface.jpg' "$HERE/assets/surface.jpg"
blender --background --factory-startup --threads 4 --python-exit-code 1 --python "$HERE/terrain.py" -- "$HERE/assets"
test -s "$HERE/assets/terrain.png"
python3 "$HERE/audio.py"
node core/render/video.mjs "$HERE" --size 1080x1920 --fps 30 --workers 2 --out "$HERE/out/video.mp4"
cd "$HERE/out"
ffmpeg -v error -y -i video.mp4 -i mix.wav -map 0:v:0 -map 1:a:0 -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 -c:a aac -b:a 256k -t 30 -movflags +faststart venus-v4.mp4
python3 "$LIB/core/render/srt.py" "$HERE/timeline.json" subtitles_de.srt
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate:format=duration -of json venus-v4.mp4 > technical-check.json
ffmpeg -v error -y -ss 2 -i venus-v4.mp4 -frames:v 1 poster.jpg
ffmpeg -v error -y -i venus-v4.mp4 -vf 'fps=1/5,scale=360:640,tile=3x2' -frames:v 1 contact-sheet.jpg
ffmpeg -hide_banner -i venus-v4.mp4 -vf blackdetect=d=0.1:pix_th=0.10 -af ebur128 -f null - 2> quality-check.log
python3 - <<'PY'
import json
p=json.load(open('technical-check.json'));v=next(s for s in p['streams'] if s['codec_name']=='h264')
assert (v['width'],v['height'],v['r_frame_rate'])==(1080,1920,'30/1')
assert abs(float(p['format']['duration'])-30)<.2
assert any(s['codec_name']=='aac' for s in p['streams'])
assert 'black_start:' not in open('quality-check.log').read(), 'Black frames detected'
PY
