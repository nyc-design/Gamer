# Synthetic VA-API HEVC encode inside the guest: raw NV12 frames from RAM, uploaded and encoded, output discarded.
pacman -Q ffmpeg >/dev/null 2>&1 || pacman -Sy --noconfirm --needed ffmpeg >/tmp/pacman-ffmpeg.log 2>&1 || { tail -5 /tmp/pacman-ffmpeg.log; exit 1; }
W=${W:-2400}; H=${H:-1504}
[ -f /dev/shm/src.nv12 ] || ffmpeg -nostdin -v error -f lavfi -i testsrc2=size=${W}x${H}:rate=60 -frames 60 -pix_fmt nv12 -f rawvideo /dev/shm/src.nv12
for depth in 1 2 4; do
  printf 'vaapi depth %s: ' $depth
  ffmpeg -nostdin -v error -stats -benchmark -stream_loop 9 -f rawvideo -pix_fmt nv12 -s ${W}x${H} -r 165 -i /dev/shm/src.nv12 \
    -vaapi_device /dev/dri/renderD128 -vf hwupload -c:v hevc_vaapi -b:v 20M -bf 0 -g 600 -async_depth $depth -f null - 2>&1 \
    | tr '\r' '\n' | grep -E 'frame=|rtime|rror' | tail -2 | tr '\n' ' '; echo
done
printf 'upload only (no encode): '
ffmpeg -nostdin -v error -stats -benchmark -stream_loop 9 -f rawvideo -pix_fmt nv12 -s ${W}x${H} -r 165 -i /dev/shm/src.nv12 \
  -vaapi_device /dev/dri/renderD128 -vf hwupload,hwdownload,format=nv12 -f null - 2>&1 | tr '\r' '\n' | grep -E 'frame=|rtime|rror' | tail -2 | tr '\n' ' '; echo
