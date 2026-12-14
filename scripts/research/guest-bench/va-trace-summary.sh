# Summarises a libva trace (LIBVA_TRACE=<prefix>) of one thread: for each VA call, the mean time
# from its entry to the entry of the next call, which is how long the call itself took plus the
# caller's work before its next VA call. Usage: va-trace-summary.sh <trace-file> [skip_seconds]
file=$1; skip=${2:-3}
grep -oE '^\[[0-9.]+\]\[ctx[^]]*\]==========va_Trace[A-Za-z]+' "$file" | sed -E 's/^\[([0-9.]+)\].*va_Trace/\1 /' | awk -v skip="$skip" '
  NR==1 { first=$1 }
  NR>1 && pt-first>=skip { d=($1-pt)*1000; sum[pn]+=d; cnt[pn]++; if (d>10) slow[pn]++ }
  { pt=$1; pn=$2 }
  END { secs=pt-first-skip
        for (k in sum) printf "%-16s %7.1f calls/s  mean %6.2f ms  share of time %5.1f%%  over 10 ms: %d\n", k, cnt[k]/secs, sum[k]/cnt[k], sum[k]/(secs*10), slow[k] }' | sort -t% -k1 | sort -k9 -n -r
# With DUMP=<n>, also prints n consecutive calls from the middle of the trace with the time each took.
if [ -n "${DUMP:-}" ]; then
  grep -oE '^\[[0-9.]+\]\[ctx[^]]*\]==========va_Trace[A-Za-z]+' "$file" | sed -E 's/^\[([0-9.]+)\]\[ctx *([^]]*)\].*va_Trace/\1 \2 /' | awk -v n="$DUMP" '
    { t[NR]=$1; c[NR]=$2; name[NR]=$3 }
    END { start=int(NR/2); for (i=start; i<start+n && i<NR; i++) printf "%8.2f ms  ctx %-10s %s\n", (t[i+1]-t[i])*1000, c[i], name[i] }'
fi
