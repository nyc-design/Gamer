#!/bin/bash
# An NV12 upload skips the conversion that turned the tablet's entire picture green.
set -euo pipefail
export LIBVA_DRIVERS_PATH=${LIBVA_DRIVERS_PATH:-$HOME/gate-csc/candidate/lib/dri}
export LIBVA_DRIVER_NAME=virtio_gpu
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
source_filter=smptehdbars=size=1280x720:rate=60
for codec in h264 hevc; do
  ffmpeg -nostdin -v error -vaapi_device /dev/dri/renderD128 -f lavfi -i "$source_filter" \
    -vf 'scale=in_color_matrix=bt709:out_range=full,format=bgra,hwupload,scale_vaapi=format=nv12:out_color_matrix=bt709:out_range=limited' \
    -frames:v 60 -c:v "${codec}_vaapi" -b:v 12M -g 60 -f "$codec" "$work/bars.$codec"
  ffmpeg -nostdin -v error -r 60 -i "$work/bars.$codec" -f lavfi -i "$source_filter" \
    -lavfi "psnr=shortest=1:stats_file=$work/$codec.stats" -f null -
  # Check every decoded frame, not just packet arrival or the first keyframe.
  awk -v codec="$codec" 'BEGIN { minimum=100 }
    { for (field=1; field<=NF; field++) if ($field ~ /^psnr_avg:/) {
        split($field, pair, ":"); frames++
        if (pair[2] != "inf" && pair[2]+0 < minimum) minimum=pair[2]+0
    }}
    END { print codec, frames, "frames, minimum PSNR", minimum, "dB"; exit (frames != 60 || minimum < 35) }' "$work/$codec.stats"
done
