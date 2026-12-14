# Lists the ioctl, poll and futex calls of a running process that took 5 ms or longer, counted by
# call. Shows which kernel call a blocked thread is waiting in. Usage: slow-syscalls.sh <process-name> [seconds]
name=$1; seconds=${2:-3}
pacman -Q strace >/dev/null 2>&1 || pacman -S --noconfirm strace >/dev/null 2>&1
timeout "$seconds" strace -f -T -e trace=ioctl,poll,ppoll,futex -p "$(pidof "$name")" -o /tmp/slow-syscalls.txt 2>/dev/null
grep -E '<0\.0(0[5-9]|[1-9])[0-9]*>$' /tmp/slow-syscalls.txt > /tmp/slow-syscalls-over-5ms.txt
echo "calls of 5 ms or longer, by thread and call:"
sed -E 's/^([0-9]+) +([a-z]+)\(([0-9]+)[^,]*, ([^,)]*).*<([0-9.]+)>$/\1 \2 fd=\3 \4/' /tmp/slow-syscalls-over-5ms.txt | sort | uniq -c | sort -rn | head -12
echo "examples:"; grep ioctl /tmp/slow-syscalls-over-5ms.txt | head -4 | cut -c1-220
