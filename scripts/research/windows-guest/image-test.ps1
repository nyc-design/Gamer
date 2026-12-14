# Portability test for a Windows host: boots the guest image several times, streams in each boot,
# and writes one report to run.out. Nothing in it is set per machine; pass no parameters.
# Over SSH, start it through a scheduled task in the signed-in desktop session, because QEMU needs
# that session's GPU: schtasks /create /tn GamerTest /it /sc once /st 00:00 /tr <a .cmd that runs this>
param([string]$Runtime = 'r31g13', [string]$ImageDir = 'img15',
  # Independent boots, streams per boot, and seconds per stream.
  [int]$Boots = 1, [int]$Runs = 3, [int]$Seconds = 40,
  # Guest memory; empty lets image-boot.ps1 derive it from the host's available memory.
  [string]$Memory = '')
Set-Location $PSScriptRoot
$out = "$PSScriptRoot\run.out"
function Log($text) { $text | Out-File -Append -Encoding utf8 $out }
"start $(Get-Date)" | Out-File -Encoding utf8 $out
# Keeps the system and display awake for the life of this script. On a Modern Standby device an
# idle display suspends every desktop program, QEMU included. A product launcher must do the same.
Add-Type -Namespace Gamer -Name Power -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint flags);'
[Gamer.Power]::SetThreadExecutionState([uint32]2147483651) | Out-Null
$s = @('-p','2224','-i','vmkey','-o','StrictHostKeyChecking=no','-o','UserKnownHostsFile=NUL','-o','BatchMode=yes','-o','LogLevel=ERROR','root@127.0.0.1')
function Guest($script) { [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($script)) | & ssh @s 'base64 -di | bash' 2>&1 | Out-String }

# The same host facts are recorded on every machine, so results can be compared.
$os = Get-CimInstance Win32_OperatingSystem
Log ("host: {0}, {1}, {2:N1} GB visible" -f (Get-CimInstance Win32_Processor).Name.Trim(), $os.Caption, ($os.TotalVisibleMemorySize / 1MB))
Get-CimInstance Win32_VideoController | ForEach-Object { Log "gpu: $($_.Name), driver $($_.DriverVersion)" }
Log (Get-Process | Where-Object { $_.Name -match 'apollo|sunshine|chrome|msedge|LegionSpace|steam' } | ForEach-Object { "running: $($_.Name)" } | Sort-Object -Unique)

# Samples host memory every 5 s for the whole test; the report gives the lowest available value.
$sampler = Start-Job { while ($true) { $c = (Get-Counter '\Memory\Available MBytes','\Memory\Pages Input/sec' -SampleInterval 5).CounterSamples; "$([int]$c[0].CookedValue) $([int]$c[1].CookedValue)" } }

$prep = 'ls /dev/dri 2>&1 | tr "\n" " "; echo; D=/home/gamer/.config/systemd/user/punktfunk-host.service.d; mkdir -p $D; printf "[Service]\nEnvironment=PUNKTFUNK_PERF=1\n" > $D/perf.conf; chown -R gamer: /home/gamer/.config/systemd; systemctl --user -M gamer@ daemon-reload; systemctl --user -M gamer@ restart punktfunk-host; sleep 3; systemctl --user -M gamer@ is-active punktfunk-host; pacman -Q mesa; free -m | sed -n 2p'
$query = 'journalctl _UID=1000 --since -SINCEs --no-pager -o cat > /tmp/q.$$; echo "new_fps: $(grep -oE "new_fps=.?[0-9]+" /tmp/q.$$ | grep -oE "[0-9]+" | tr "\n" " ")"; echo "encode stalls: $(grep -c "encode stall detected" /tmp/q.$$)"'.Replace('SINCE', "$($Seconds + 15)")
for ($boot = 1; $boot -le $Boots; $boot++) {
  Log "=== boot $boot, available $([int](Get-Counter '\Memory\Available MBytes').CounterSamples[0].CookedValue) MB"
  Log (.\image-boot.ps1 -ImageDir "$PSScriptRoot\$ImageDir" -Runtime $Runtime -Memory $Memory -Tag lg 2>&1 | Out-String)
  if ($LASTEXITCODE -ne 0) { Log 'boot failed; stopping'; break }
  Log (Guest $prep)
  Start-Sleep 15
  for ($run = 1; $run -le $Runs; $run++) {
    Log "--- run $run"
    Log (.\image-stream.ps1 -Tag "lg$run" -Seconds $Seconds 2>&1 | ForEach-Object { "$_" } | Out-String)
    Log (Guest $query)
    Remove-Item "pfprobe\lg$run.hevc" -ErrorAction SilentlyContinue
    Start-Sleep 5
  }
  Log '--- host encoder'
  Log (Get-Content vkr-lg.log -ErrorAction SilentlyContinue | Select-String 'encoder takes|low-latency|300 frames|not back|no room|failed' | Select-Object -Last 4 | ForEach-Object { $_.Line } | Out-String)
  & ssh @s poweroff 2>$null
  for ($i = 0; $i -lt 60 -and (Get-Process qemu-system-x86_64 -ErrorAction SilentlyContinue); $i++) { Start-Sleep 1 }
  # Windows returns the guest's memory a few seconds after QEMU exits.
  Start-Sleep 10
}
$samples = @(Receive-Job $sampler); Stop-Job $sampler; Remove-Job $sampler
if ($samples) {
  Log ("host memory: lowest available {0} MB, highest pages read from disk {1}/s" -f (($samples | ForEach-Object { [int]($_ -split ' ')[0] } | Measure-Object -Minimum).Minimum), (($samples | ForEach-Object { [int]($_ -split ' ')[1] } | Measure-Object -Maximum).Maximum))
}
Log "done $(Get-Date)"
