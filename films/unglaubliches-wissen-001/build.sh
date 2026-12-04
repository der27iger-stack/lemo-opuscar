#!/bin/sh
set -eu
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
LIB=$(CDPATH= cd -- "$HERE/../.." && pwd)
cd "$LIB"
mkdir -p "$HERE/out"
node core/render/video.mjs "$HERE" --size 1080x1920 --fps 30 --workers 2 --out "$HERE/out/video.mp4"
python3 "$HERE/audio.py"
# Preview mastering compatible with Ubuntu's ffmpeg; no external voice or music service.
ffmpeg -v error -y -i "$HERE/out/video.mp4" -i "$HERE/out/mix.wav" -map 0:v:0 -map 1:a:0 -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 -c:a aac -b:a 192k -t 30 -movflags +faststart "$HERE/out/venus.mp4"
python3 core/render/srt.py "$HERE/timeline.json" "$HERE/out/subtitles_de.srt"
ffmpeg -v error -y -ss 3 -i "$HERE/out/venus.mp4" -frames:v 1 "$HERE/out/poster.jpg"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate:format=duration -of json "$HERE/out/venus.mp4" > "$HERE/out/technical-check.json"
