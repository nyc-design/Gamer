# Gamer Windows test path: boots the Arch guest on the Gamer-built TryOmarchy runtime (QEMU + WHPX +
# virtio-gpu/Venus, renderer g4), serves unmodified Punktfunk from it, and prints the pairing PIN.
# Connect a Punktfunk client to <BindIp>:9777 by hand (discovery does not cross QEMU's user network).
# Stop: close the client, then run  gamer-launch.ps1 -Stop  (or close the QEMU window).
param([string]$BindIp = '', [int]$Seconds = 3600, [string]$Extra = '', [string]$Tag = 'launch', [switch]$Stop,
  [string]$Runtime = 'r31g4')
$root = $PSScriptRoot
# $Runtime is the folder holding the runtime, e.g. r31g5 for the build with renderer patch 0015.
$bin = "$root\$Runtime\rt\bin"
$env:PATH = "$bin;$env:SystemRoot\System32;$env:SystemRoot;$env:SystemRoot\System32\OpenSSH"
$ssh = @('-p','2223','-i',"$root\vmkey",'-o','StrictHostKeyChecking=no','-o','UserKnownHostsFile=NUL','-o','ConnectTimeout=5','-o','BatchMode=yes','-o','LogLevel=ERROR','arch@127.0.0.1')
if ($Stop) { & ssh @ssh 'touch ~/gateE/stop'; 'stop requested'; exit 0 }
if (-not $BindIp) {
  # The wired adapter, so the stream is not also offered on Wi-Fi, VPN or virtual adapters.
  $BindIp = (Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.InterfaceAlias -like 'Ethernet*' -and $_.IPAddress -notlike '169.*' } | Select-Object -First 1).IPAddress
}
if (-not $BindIp) { 'No wired IPv4 address found; pass -BindIp'; exit 1 }
# Encode is advertised only with WINQ_VAAPI=1. GAMER_VKR_HIDE_UNIMPORTABLE avoids the Venus BAR-memory freeze.
$env:WINQ_VAAPI = '1'; $env:GAMER_VKR_HIDE_UNIMPORTABLE = '1'; $env:VIRGL_LOG_LEVEL = 'info'
$env:VIRGL_LOG_FILE = "$root\virgl-$Tag.log"; $env:GAMER_VKR_LOG_FILE = "$root\vkr-$Tag.log"
Remove-Item "$root\virgl-$Tag.log", "$root\vkr-$Tag.log" -ErrorAction SilentlyContinue
$qemuArgs = @('-machine','q35,accel=whpx','-cpu','host','-m','6G','-smp','8',
  '-drive',"file=$root\vm\disk.qcow2,format=qcow2,if=virtio",
  '-device','virtio-vga-gl,blob=on,hostmem=4G,venus=on','-display','sdl,gl=on',
  '-usb','-device','usb-tablet','-device','virtio-net-pci,netdev=net0',
  '-netdev',"user,id=net0,hostfwd=tcp:127.0.0.1:2223-:22,hostfwd=udp:${BindIp}:9777-:9777",'-no-reboot',
  '-serial',"file:$root\serial-$Tag.log",'-D',"$root\qemu-$Tag.log")
$q = Start-Process -FilePath "$bin\qemu-system-x86_64.exe" -ArgumentList $qemuArgs -WorkingDirectory $bin -PassThru
"QEMU started (pid $($q.Id)); waiting for the guest"
$up = $false
for ($i = 0; $i -lt 40 -and -not $q.HasExited; $i++) { Start-Sleep 5; if ((& ssh @ssh 'echo up' 2>$null) -eq 'up') { $up = $true; break } }
if (-not $up) { 'Guest did not come up'; exit 1 }
# A PIN left from the previous boot would otherwise be printed before guest-pfserve.sh arms a new one.
& ssh @ssh 'rm -f ~/gateE/pin' 2>$null
$script = (Get-Content -Raw "$root\guest-pfserve.sh") -replace "`r", ''
$job = Start-Job -ScriptBlock { param($s, $a, $in) $env:PATH += ";$env:SystemRoot\System32\OpenSSH"; $in | & ssh @s "cat > /tmp/serve.sh; bash /tmp/serve.sh $a" 2>&1 } -ArgumentList $ssh, "$Seconds $Extra", $script
$pin = ''
for ($i = 0; $i -lt 60 -and -not $pin; $i++) { Start-Sleep 3; $pin = (& ssh @ssh 'cat ~/gateE/pin 2>/dev/null' 2>$null | Select-Object -First 1) }
''
"Punktfunk is serving. In the Punktfunk client, add host  ${BindIp}:9777  and pair with PIN  $pin  (valid 10 minutes)."
'Dolphin with vkSlang starts on the streamed screen when the client connects.'
''
$job | Wait-Job | Out-Null
Receive-Job $job | Out-File "$root\serve-$Tag.log"; Remove-Job $job
$q.WaitForExit(30000) | Out-Null
if (-not $q.HasExited) { Stop-Process -Id $q.Id -Force }
"guest log: $root\serve-$Tag.log"
