#!/bin/sh
# Run from ORCA_Dual/demo; pass the directory containing 0000.jpg .. 0959.jpg
set -eu
frames=$1
node score.js > "$frames/sound.f32"
ffmpeg -loglevel error -y -framerate 24 -i "$frames/%04d.jpg" \
  -f f32le -ar 44100 -ac 1 -i "$frames/sound.f32" -f ffmetadata -i chapters.txt \
  -map 0:v -map 1:a -map_chapters 2 -map_metadata 2 -c:v libx264 -threads 4 -crf 16 -preset fast \
  -vf 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p' \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -g 48 -force_key_frames 0,5,11,18,23,29 \
  -c:a aac -b:a 160k -movflags +faststart Joy-Hand.mp4
ffmpeg -v error -i Joy-Hand.mp4 -filter_complex "[0:v]select='between(t,1,2.5)+between(t,11.5,14.5)+between(t,33.3,35.9)',setpts=N/24/TB,fps=12,scale=680:-2:flags=lanczos,split[p][b];[p]palettegen=stats_mode=full:max_colors=220[pal];[b][pal]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle" -loop 0 -y teaser.gif
