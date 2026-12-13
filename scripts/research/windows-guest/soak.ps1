# Gate E soak through the user launcher: cold boot, one long 720p60 stream, then reconnects with the
# saved pin, recording the guest-vs-Windows clock offset before and after.
param([string]$Tag = 'soak1', [int]$Long = 180, [int]$Short = 20, [int]$Reconnects = 2)
$root = $PSScriptRoot
Set-Location $root
$env:PATH += ";$env:SystemRoot\System32\OpenSSH"
$ssh = @('-p','2223','-i',"$root\vmkey",'-o','StrictHostKeyChecking=no','-o','UserKnownHostsFile=NUL','-o','ConnectTimeout=5','-o','BatchMode=yes','-o','LogLevel=ERROR','arch@127.0.0.1')
function Offset([string]$label) {
  $t0 = [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()
  $g = (& ssh @ssh 'date +%s%3N; cat /sys/devices/system/clocksource/clocksource0/current_clocksource' 2>$null)
  $t1 = [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()
  "offset[$label] guest-minus-windows=$([int64]$g[0] - [int64](($t0+$t1)/2)) ms rtt=$($t1-$t0) ms clocksource=$($g[1])"
}
$ip = (Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.InterfaceAlias -like 'Ethernet*' -and $_.IPAddress -notlike '169.*' } | Select-Object -First 1).IPAddress
$launcher = Start-Process powershell.exe -PassThru -WindowStyle Hidden -RedirectStandardOutput "$root\launch-$Tag.out" -ArgumentList @('-NoProfile','-File',"$root\gamer-launch.ps1",'-Tag',$Tag,'-Extra','vkcube','-Seconds','900')
$pin = ''
for ($i = 0; $i -lt 60 -and -not $pin; $i++) { Start-Sleep 5; $pin = [regex]::Match((Get-Content -Raw "$root\launch-$Tag.out" -ErrorAction SilentlyContinue), 'with PIN\s+(\d+)').Groups[1].Value }
"pin-read=$([bool]$pin) after $($i*5)s ip=$ip"
if (-not $pin) { exit 1 }
Offset 'start'
$probe = "$root\pfprobe\punktfunk-probe.exe"
$pairOut = ($pin | & $probe --connect "${ip}:9777" --pair - 2>&1 | Out-String)
$fp = [regex]::Match($pairOut, '--pin ([0-9a-f]{64})').Groups[1].Value
"paired=$([bool]$fp)"
if (-not $fp) { & ssh @ssh 'touch ~/gateE/stop'; exit 1 }
$env:NO_COLOR = '1'
$runs = @(@{n='long'; s=$Long}) + (1..$Reconnects | ForEach-Object { @{n="re$_"; s=$Short} })
$failed = $false
foreach ($r in $runs) {
  $name = "$Tag-$($r.n)"
  & $probe --connect "${ip}:9777" --pin $fp --mode 1280x720x60 --codec h264 --seconds $r.s --out "$root\pfprobe\$name.h264" *> "$root\pfprobe\$name-probe.log"
  if ($LASTEXITCODE -ne 0) { $failed = $true }
  "run $name exit=$LASTEXITCODE"
  Get-Content "$root\pfprobe\$name-probe.log" | Where-Object { $_ -match 'connected|frames|fps|silent|WARN|ERROR' } | Select-Object -Last 6
  Start-Sleep 8
}
Offset 'end'
& ssh @ssh 'touch ~/gateE/stop'
$launcher.WaitForExit(120000) | Out-Null
"launcher-exited=$($launcher.HasExited)"
# Decode after shutdown so the check does not compete with the game for CPU time.
foreach ($run in $runs) {
  $recording = "$root\pfprobe\$Tag-$($run.n).h264"
  $levels = & ffmpeg -nostdin -v error -xerror -i $recording -vf 'select=not(mod(n\,30)),signalstats,metadata=print:file=-' -f null NUL
  if ($LASTEXITCODE -ne 0 -or -not ($levels -match '^lavfi.signalstats.YMAX=[1-9]')) {
    Write-Error "Decode failed or all sampled frames had zero luma: $recording"
    $failed = $true
  }
}
'--- serve log tail'; Get-Content "$root\serve-$Tag.log" -ErrorAction SilentlyContinue | Select-Object -Last 40
'--- renderer errors'; Get-Content "$root\vkr-$Tag.log" -ErrorAction SilentlyContinue | Select-String 'error|fail' | Select-Object -First 10 | ForEach-Object { $_.Line }
if ($failed -or -not $launcher.HasExited) { exit 1 }
