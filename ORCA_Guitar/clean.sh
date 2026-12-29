#!/bin/sh
set -eu
for v in whole macro; do
 magick "$v.png" -alpha off -endian LSB -depth 32 -set colorspace RGB "$v.pfm"
 oidnDenoise -d cpu --threads 4 --ldr "$v.pfm" --srgb -o "$v.out.pfm"
 magick "$v.out.pfm" -set colorspace sRGB -depth 8 -strip "$v-view.png"
done
