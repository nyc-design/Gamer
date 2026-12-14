# Lists the ioctl, poll and futex calls of a running process that took 5 ms or longer, counted by
# call. Shows which kernel call a blocked thread is waiting in. Usage: slow-syscalls.sh <process-name> [seconds]
name=$1; seconds=${2:-3}
pacman -Q strace >/dev/null 2>&1 || pacman -S --noconfirm strace >/dev/null 2>&1
timeout "$seconds" strace -f -T -y -e trace=ioctl,poll,ppoll,futex -p "$(pidof "$name")" -o /tmp/slow-syscalls.txt 2>/dev/null
# strace splits a call that blocks into an "unfinished" and a "resumed" line; join them per thread.
awk '
  / <unfinished \.\.\.>$/ { sub(/ <unfinished \.\.\.>$/, ""); tid=$1; sub(/^[0-9]+ +/, ""); pending[tid]=$0; next }
  / resumed>/ { tid=$1; sub(/^[0-9]+ +<\.\.\. [a-z_0-9]+ resumed>/, ""); print tid " " pending[tid] $0; next }
  { print }' /tmp/slow-syscalls.txt | grep -E '<0\.0(0[5-9]|[1-9])[0-9]*>$' > /tmp/slow-syscalls-over-5ms.txt
echo "calls of 5 ms or longer, by thread and call (count, mean ms):"
sed -E 's/^([0-9]+) +([a-z_0-9]+)\(([^,)]*)(, ([A-Za-z_0-9|x() ]*))?.*<([0-9.]+)>$/\1 \2 \3 \5|\6/' /tmp/slow-syscalls-over-5ms.txt \
  | awk -F'|' '{ n[$1]++; t[$1]+=$2 } END { for (k in n) printf "%5d  %6.1f ms  %s\n", n[k], 1000*t[k]/n[k], k }' | sort -rn | head -14
