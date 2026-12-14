# One probe stream from a guest booted with image-boot.ps1, with uncapped moving content (vkcube),
# to measure the frame rate and encode time of the Gamer guest image. Pairs the probe first, because
# every boot of the image starts from a clean disk and so has a new Punktfunk identity.
param([string]$Tag = 'img165', [string]$Mode = '2400x1504x165', [int]$Seconds = 40, [string]$HostAddress = '',
  [string]$Content = 'vkcube --wsi wayland')
$root = $PSScriptRoot; Set-Location $root
$env:PATH += ";$env:SystemRoot\System32\OpenSSH"; $env:NO_COLOR = '1'
. "$root\host-settings.ps1"
if (-not $HostAddress) { $HostAddress = Get-GamerHostAddress }
# Guest scripts go over ssh as base64 so PowerShell does not alter their quoting.
function Invoke-Guest([string]$script) {
  [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes(($script -replace "`r", ''))) |
    ssh -p 2224 -i vmkey -o StrictHostKeyChecking=no -o UserKnownHostsFile=NUL -o BatchMode=yes -o LogLevel=ERROR root@127.0.0.1 'base64 -di | sudo -u gamer XDG_RUNTIME_DIR=/run/user/1000 bash'
}
$pin = Invoke-Guest "punktfunk-host ctl pair arm --ttl 600 2>&1 | sed -n 's/^pin *\([^ ]*\).*/\1/p'" | Select-Object -First 1
if (-not $pin) { 'could not arm pairing in the guest'; exit 1 }
$probe = "$root\pfprobe\punktfunk-probe.exe"
$pairOut = ($pin | & $probe --connect "${HostAddress}:9777" --pair - 2>&1 | Out-String)
$fingerprint = [regex]::Match($pairOut, '--pin ([0-9a-f]{64})').Groups[1].Value
if (-not $fingerprint) { 'pairing failed'; $pairOut; exit 1 }
$stream = Start-Process $probe -PassThru -WindowStyle Hidden -RedirectStandardError "pfprobe\$Tag-probe.err" -RedirectStandardOutput "pfprobe\$Tag-probe.log" `
  -ArgumentList @('--connect', "${HostAddress}:9777", '--pin', $fingerprint, '--mode', $Mode, '--codec', 'hevc', '--seconds', "$Seconds", '--out', "pfprobe\$Tag.hevc")
Start-Sleep 8
Invoke-Guest (@'
export WAYLAND_DISPLAY=$(ls $XDG_RUNTIME_DIR | grep -m1 "^wayland-[0-9]*$")
export HYPRLAND_INSTANCE_SIGNATURE=$(ls -t $XDG_RUNTIME_DIR/hypr | head -1)
hyprctl monitors | grep -E "^Monitor|@" | paste -sd" "
setsid CONTENT > /tmp/vkcube.log 2>&1 < /dev/null & sleep 2; pgrep -a vkcube
'@).Replace('CONTENT', $Content)
Start-Sleep 10
# QEMU's total CPU and per-engine GPU use over the next ~10 s.
$qemu = Get-Process qemu-system-x86_64 | Select-Object -First 1
$cpuStart = $qemu.TotalProcessorTime.TotalMilliseconds
$gpu = Get-Counter "\GPU Engine(pid_$($qemu.Id)*)\Utilization Percentage" -SampleInterval 2 -MaxSamples 5
$cpuEnd = (Get-Process -Id $qemu.Id).TotalProcessorTime.TotalMilliseconds
'qemu cpu over ~10s: {0:N0}% of one core' -f (($cpuEnd - $cpuStart) / 100)
$gpu.CounterSamples | Group-Object { ($_.Path -split 'engtype_')[1] } |
  ForEach-Object { '{0}: {1:N1}%' -f $_.Name, (($_.Group | Measure-Object CookedValue -Sum).Sum / 5) }
$stream.WaitForExit()
Invoke-Guest @'
pkill vkcube
journalctl --user -u punktfunk-host -b --no-pager -o cat | sed "s/\x1b\[[0-9;]*m//g" > /tmp/pf.log
grep -a src_fps /tmp/pf.log | tail -4 | grep -o "src_fps=[0-9]*\|chain_us_p50=[0-9]*\|chain_us_p90=[0-9]*\|budget_us=[0-9]*" | paste -sd" "
grep -aE " (WARN|ERROR) " /tmp/pf.log | grep -avE "sleep_watch|portal.Inhibit|Moonlight compat" | tail -8 | cut -c1-260
'@
# The probe writes its report to standard output on Windows.
Get-Content "pfprobe\$Tag-probe.log", "pfprobe\$Tag-probe.err" | Select-Object -Last 6 | ForEach-Object { $_.Substring(0, [Math]::Min(400, $_.Length)) }
