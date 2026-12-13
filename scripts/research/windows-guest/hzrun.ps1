# Gamer Windows test path: one probe stream with uncapped moving content, to find the pipeline's frame-rate limit.
# Needs a running guest (gamer-launch.ps1) serving Punktfunk, and pfprobe\fp.txt from a paired probe.
# vkcube is started beside the session's Dolphin, so the screen changes on every refresh of the requested mode.
param([string]$Tag = 'hz165', [string]$Mode = '2400x1504x165', [int]$Seconds = 40, [string]$HostAddress = '192.168.7.248')
$root = 'C:\Users\neil\gamer-shader-test\winq'; Set-Location $root
$fp = (Get-Content pfprobe\fp.txt).Trim()
# Guest scripts go over ssh as base64 so PowerShell does not alter their quoting.
function Invoke-Guest([string]$script) {
  [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($script)) |
    ssh -o StrictHostKeyChecking=no -i vmkey -p 2223 arch@127.0.0.1 'base64 -di | bash'
}
$startCube = @'
export XDG_RUNTIME_DIR=/run/user/$(id -u); export WAYLAND_DISPLAY=$(ls $XDG_RUNTIME_DIR | grep -m1 "^wayland-[0-9]*$")
setsid vkcube --wsi wayland > ~/gateE/vkcube.log 2>&1 < /dev/null & sleep 2; pgrep -a vkcube
'@
$hostStats = @'
grep -a src_fps ~/gateE/host.log | tail -4 | sed "s/\x1b\[[0-9;]*m//g" | grep -o "src_fps=[0-9]*\|chain_us_p50=[0-9]*\|chain_us_p90=[0-9]*\|budget_us=[0-9]*" | paste -sd" "
tail -3 ~/gateE/serve.log
'@
$probe = Start-Process pfprobe\punktfunk-probe.exe -PassThru -WindowStyle Hidden -RedirectStandardError "pfprobe\$Tag-probe.log" `
  -ArgumentList @('--connect', "${HostAddress}:9777", '--pin', $fp, '--mode', $Mode, '--codec', 'hevc', '--seconds', "$Seconds", '--out', "pfprobe\$Tag.hevc")
Start-Sleep 8
Invoke-Guest $startCube
Start-Sleep 10
# QEMU's total CPU and per-engine GPU use over the next ~10 s.
$qemu = Get-Process qemu-system-x86_64 | Select-Object -First 1
$cpuStart = $qemu.TotalProcessorTime.TotalMilliseconds
$gpu = Get-Counter "\GPU Engine(pid_$($qemu.Id)*)\Utilization Percentage" -SampleInterval 2 -MaxSamples 5
$cpuEnd = (Get-Process -Id $qemu.Id).TotalProcessorTime.TotalMilliseconds
'qemu cpu over ~10s: {0:N0}% of one core' -f (($cpuEnd - $cpuStart) / 100)
$gpu.CounterSamples | Group-Object { ($_.Path -split 'engtype_')[1] } |
  ForEach-Object { '{0}: {1:N1}%' -f $_.Name, (($_.Group | Measure-Object CookedValue -Sum).Sum / 5) }
$probe.WaitForExit()
Invoke-Guest $hostStats
Get-Content "pfprobe\$Tag-probe.log" | Select-Object -Last 6 | ForEach-Object { $_.Substring(0, [Math]::Min(400, $_.Length)) }
