#!/bin/sh
set -eu
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
LIB=$(CDPATH= cd -- "$HERE/../.." && pwd)
cd "$LIB"
mkdir -p "$HERE/assets" "$HERE/out"
fetch() { curl --fail --location --retry 3 "$1" -o "$2"; }
fetch 'https://science.nasa.gov/wp-content/uploads/2024/03/venus-mariner-10-pia23791-fig2.jpg' "$HERE/assets/mariner.jpg"
fetch 'https://svs.gsfc.nasa.gov/vis/a000000/a003900/a003940/AIA304A_WholeSun.mp4' "$HERE/assets/transit.mp4"
fetch 'https://svs.gsfc.nasa.gov/vis/a010000/a014700/a014709/SDO_X3pt3_10-23-2024_300to430_131-304-171.mp4' "$HERE/assets/sun.mp4"
fetch 'https://svs.gsfc.nasa.gov/vis/a020000/a020300/a020308/VenusEvoSequence03_1080p60.mp4' "$HERE/assets/landscape.mp4"
python3 "$HERE/audio.py"
for pair in '0 hero' '1 macro' '2 rotation' '4 compare' '7 end'; do
  set -- $pair
  node core/render/video.mjs "$HERE" --size 1080x1920 --fps 30 --workers 2 --q "shot=$2" --out "$HERE/out/shot$1.mp4"
done
# Original NASA imagery, audio deliberately discarded. Square sources preserve full solar disk.
ffmpeg -v error -y -stream_loop -1 -ss 1 -i "$HERE/assets/transit.mp4" -an -t 4 -vf "fps=30,scale=1080:1080,pad=1080:1920:0:360:black,setsar=1,format=yuv420p" -c:v libx264 -preset fast -crf 16 "$HERE/out/shot3.mp4"
ffmpeg -v error -y -stream_loop -1 -ss 1 -i "$HERE/assets/sun.mp4" -an -t 4 -vf "fps=30,scale=1920:1920,crop=1080:1920,setsar=1,format=yuv420p" -c:v libx264 -preset fast -crf 16 "$HERE/out/shot5.mp4"
ffmpeg -v error -y -stream_loop -1 -i "$HERE/assets/landscape.mp4" -an -t 4 -vf "fps=30,scale=-2:1920,crop=1080:1920,setsar=1,format=yuv420p" -c:v libx264 -preset fast -crf 16 "$HERE/out/shot6.mp4"
cd "$HERE/out"
# Normalize clips to a shared stream before concatenating; then burn original editorial captions.
for i in 0 1 2 3 4 5 6 7; do
  ffmpeg -v error -y -i "shot$i.mp4" -an -vf 'fps=30,setsar=1,format=yuv420p,tpad=stop_mode=clone:stop_duration=4' -t 4 -c:v libx264 -preset fast -crf 16 "edit$i.mp4"
  printf "file 'edit%s.mp4'\n" "$i"
done > list.txt
ffmpeg -v error -y -f concat -safe 0 -i list.txt -i mix.wav -map 0:v:0 -map 1:a:0 -vf 'ass=captions.ass' -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 -c:a aac -b:a 192k -t 32 -movflags +faststart venus-v3.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate:format=duration -of json venus-v3.mp4 > technical-check.json
ffmpeg -v error -y -ss 1.5 -i venus-v3.mp4 -frames:v 1 poster.jpg
ffmpeg -v error -y -i venus-v3.mp4 -vf 'fps=1/4,scale=270:480,tile=4x2' -frames:v 1 contact-sheet.jpg
ffmpeg -hide_banner -i venus-v3.mp4 -vf blackdetect=d=0.1:pix_th=0.10 -af ebur128 -f null - 2> quality-check.log
