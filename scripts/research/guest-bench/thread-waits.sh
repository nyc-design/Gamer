# Shows where the threads of one process wait: for each thread, how long its waits on GPU fence
# files (poll on sync_file), its blocking virtio-gpu ioctls and its futex waits took over a few
# seconds, plus the busiest threads by CPU. Usage: thread-waits.sh <process-name> [seconds]
name=$1; seconds=${2:-4}
pid=$(pidof "$name" | awk '{print $1}')
[ -z "$pid" ] && { echo "no process named $name"; exit 1; }
pacman -Q strace >/dev/null 2>&1 || pacman -S --noconfirm strace >/dev/null 2>&1
echo "== $name (pid $pid), $seconds s"
top -H -b -n 2 -d "$seconds" -p "$pid" 2>/dev/null | awk '/^top -/{block++} block==2 && $1 ~ /^[0-9]+$/ && $9+0 >= 3 { printf "  cpu %5s%%  thread %s %s\n", $9, $1, $12 }' &
timeout "$seconds" strace -f -T -y -e trace=poll,ppoll,futex,ioctl -p "$pid" -o /tmp/thread-waits.txt 2>/dev/null
wait
# strace splits a call that blocks into an "unfinished" and a "resumed" line; join them per thread.
awk '
  / <unfinished \.\.\.>$/ { sub(/ <unfinished \.\.\.>$/, ""); tid=$1; sub(/^[0-9]+ +/, ""); pending[tid]=$0; next }
  / resumed>/ { tid=$1; sub(/^[0-9]+ +<\.\.\. [a-z_0-9]+ resumed>/, ""); print tid " " pending[tid] $0; next }
  { print }' /tmp/thread-waits.txt > /tmp/thread-waits-joined.txt
awk -v secs="$seconds" '
  { if (!match($0, /<[0-9.]+>$/)) next
    ms = substr($0, RSTART+1, RLENGTH-2) * 1000; tid = $1; kind = ""
    if ($0 ~ /sync_file/) kind = "fence-poll"
    else if ($2 ~ /^futex/ && $0 ~ /FUTEX_WAIT/) kind = "futex-wait"
    else if ($2 ~ /^ioctl/ && ms >= 0.5) { kind = "ioctl"; if (match($0, /(DRM_IOCTL_[A-Z0-9_]+|SYNC_IOC_[A-Z_]+)/)) kind = "ioctl " substr($0, RSTART, RLENGTH) }
    else next
    k = tid " " kind; n[k]++; s[k] += ms; if (ms > m[k]) m[k] = ms
    b = ms<1 ? 1 : ms<3 ? 2 : ms<6 ? 3 : ms<10 ? 4 : 5; h[k, b]++ }
  END { for (k in n) if (s[k] > secs * 50)
          printf "  %-52s %5.0f/s mean %6.2f ms max %6.1f  %4.1f%% of time | <1:%d 1-3:%d 3-6:%d 6-10:%d >10:%d\n",
                 k, n[k]/secs, s[k]/n[k], m[k], s[k]/(secs*10), h[k,1], h[k,2], h[k,3], h[k,4], h[k,5] }' /tmp/thread-waits-joined.txt | sort -k1,1n
