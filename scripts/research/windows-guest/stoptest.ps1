# Checks gamer-launch.ps1 -Stop while a client is streaming: the guest should end the session, power off,
# and the launcher and QEMU should exit without manual cleanup.
$root = $PSScriptRoot; Set-Location $root; $Tag = 'stop1'
$ip = (Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.InterfaceAlias -like 'Ethernet*' -and $_.IPAddress -notlike '169.*' } | Select-Object -First 1).IPAddress
$launcher = Start-Process powershell.exe -PassThru -WindowStyle Hidden -RedirectStandardOutput "$root\launch-$Tag.out" -ArgumentList @('-NoProfile','-File',"$root\gamer-launch.ps1",'-Tag',$Tag,'-Seconds','900')
$pin = ''
for ($i = 0; $i -lt 60 -and -not $pin; $i++) { Start-Sleep 5; $pin = [regex]::Match((Get-Content -Raw "$root\launch-$Tag.out" -ErrorAction SilentlyContinue), 'with PIN\s+(\d+)').Groups[1].Value }
"pin=$([bool]$pin)"; if (-not $pin) { exit 1 }
$probe = "$root\pfprobe\punktfunk-probe.exe"
$fp = [regex]::Match(($pin | & $probe --connect "${ip}:9777" --pair - 2>&1 | Out-String), '--pin ([0-9a-f]{64})').Groups[1].Value
"paired=$([bool]$fp)"
$env:NO_COLOR = '1'
$p = Start-Process $probe -PassThru -WindowStyle Hidden -RedirectStandardError "$root\pfprobe\$Tag-probe.log" -ArgumentList @('--connect',"${ip}:9777",'--pin',$fp,'--mode','1280x720x60','--codec','h264','--seconds','120')
Start-Sleep 25
$t0 = Get-Date
& powershell -NoProfile -File "$root\gamer-launch.ps1" -Stop
$launcher.WaitForExit(120000) | Out-Null
"launcher-exited=$($launcher.HasExited) after $([int]((Get-Date)-$t0).TotalSeconds)s"
$p.WaitForExit(30000) | Out-Null
"probe-exited=$($p.HasExited)"; if (-not $p.HasExited) { Stop-Process -Id $p.Id -Force }
"qemu-running=$([bool](Get-Process qemu-system-x86_64 -ErrorAction SilentlyContinue))"
Get-Content "$root\pfprobe\$Tag-probe.log" | Select-Object -Last 4 | ForEach-Object { $_.Substring(0, [Math]::Min(220, $_.Length)) }
Get-Content "$root\serve-$Tag.log" | Select-String 'session|stopping|apps ignored|serve-done|not found' | ForEach-Object { $_.Line }
