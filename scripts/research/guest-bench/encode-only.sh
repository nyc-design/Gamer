# Needs /dev/shm/src.nv12, which encode-upload.sh writes.
# Encode-only: one frame is uploaded once and the same GPU surface is encoded repeatedly, so no per-frame upload.
for depth in 1 2 4; do printf 'encode only, depth %s: ' $depth
ffmpeg -nostdin -v error -stats -f rawvideo -pix_fmt nv12 -s 2400x1504 -r 165 -i /dev/shm/src.nv12 -vaapi_device /dev/dri/renderD128 -vf 'trim=end_frame=1,hwupload,loop=loop=-1:size=1' -frames:v 400 -c:v hevc_vaapi -b:v 20M -bf 0 -g 600 -async_depth $depth -f null - 2>&1 | tr '\r' '\n' | grep -E 'frame=|rror' | tail -1 | cut -c1-40; done
rm -f /tmp/va.trace*
LIBVA_TRACE=/tmp/va.trace ffmpeg -nostdin -v error -f rawvideo -pix_fmt nv12 -s 2400x1504 -r 165 -i /dev/shm/src.nv12 -vaapi_device /dev/dri/renderD128 -vf 'trim=end_frame=1,hwupload,loop=loop=-1:size=1' -frames:v 120 -c:v hevc_vaapi -b:v 20M -bf 0 -g 600 -async_depth 1 -f null - 2>&1 | tail -2
f=$(ls -S /tmp/va.trace* | head -1)
grep -oE '^\[[0-9.]+\]\[ctx[^]]*\]==========va_Trace[A-Za-z]+' "$f" | sed -E 's/^\[([0-9.]+)\].*va_Trace/\1 /' | awk '
  NR>1 { d=($1-pt)*1000; sum[pn]+=d; cnt[pn]++ } { pt=$1; pn=$2 }
  END { for (k in sum) if (sum[k]>5) printf "  until the next call after %-14s mean %6.2f ms over %d calls\n", k, sum[k]/cnt[k], cnt[k] }'
