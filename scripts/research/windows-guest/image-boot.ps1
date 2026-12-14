# Boots the Gamer guest image (runtime/image) on the Gamer-built TryOmarchy runtime with direct
# kernel boot, and waits until root can log in over SSH on 127.0.0.1:2224.
# $ImageDir holds vmlinuz, initramfs.img and rootfs.qcow2 as written by runtime/image/build-disk.sh.
# The disk is opened through a throwaway overlay, so every boot starts from the published image.
# Stop the guest with:  ssh -p 2224 -i vmkey root@127.0.0.1 poweroff
param([string]$ImageDir = "$PSScriptRoot\img1", [string]$Runtime = 'r31g5', [string]$Tag = 'image',
  # Empty or 0 means: derive the value from this host (see host-settings.ps1).
  [string]$BindIp = '', [string]$Memory = '', [int]$Cpus = 0,
  # -ShowWindow keeps QEMU's window on screen for debugging.
  [switch]$ShowWindow,
  # -KeepOverlay boots the previous run's disk changes again, to keep test builds made in the guest.
  [switch]$KeepOverlay)
$root = $PSScriptRoot
# QEMU starts in the runtime's bin folder, so a relative $ImageDir would not be found from there.
$ImageDir = (Resolve-Path $ImageDir).Path
$bin = "$root\$Runtime\rt\bin"
$env:PATH = "$bin;$env:SystemRoot\System32;$env:SystemRoot;$env:SystemRoot\System32\OpenSSH"
. "$root\host-settings.ps1"
$problems = @(Test-GamerHost)
if ($problems) { $problems; exit 1 }
if (-not $BindIp) { $BindIp = Get-GamerHostAddress }
if (-not $BindIp) { 'No network adapter with a default route found; pass -BindIp'; exit 1 }
if (-not $Memory) {
  $guestMb = Get-GamerGuestMemoryMb
  if (-not $guestMb) { 'Too little free memory for the guest (it needs about 5.5 GB available); close other programs'; exit 1 }
  $Memory = "${guestMb}M"
}
# One virtual CPU per physical core, at most 8: the guest gains nothing beyond that today.
if (-not $Cpus) { $Cpus = [Math]::Min(8, [int](Get-CimInstance Win32_Processor | Measure-Object NumberOfCores -Sum).Sum) }
"guest memory $Memory, $Cpus CPUs, stream address $BindIp"
# Same host settings as gamer-launch.ps1: advertise encode, and avoid the Venus BAR-memory freeze.
$env:WINQ_VAAPI = '1'; $env:GAMER_VKR_HIDE_UNIMPORTABLE = '1'; $env:VIRGL_LOG_LEVEL = 'info'
$env:VIRGL_LOG_FILE = "$root\virgl-$Tag.log"; $env:GAMER_VKR_LOG_FILE = "$root\vkr-$Tag.log"
Remove-Item "$root\virgl-$Tag.log", "$root\vkr-$Tag.log" -ErrorAction SilentlyContinue
if (-not ($KeepOverlay -and (Test-Path "$ImageDir\overlay.qcow2"))) {
  Remove-Item "$ImageDir\overlay.qcow2" -ErrorAction SilentlyContinue
  & "$bin\qemu-img.exe" create -q -f qcow2 -b "$ImageDir\rootfs.qcow2" -F qcow2 "$ImageDir\overlay.qcow2" | Out-Null
}
# systemd installs this credential as root's authorized key. The kernel command line carries it
# on every host; the Mac's direct kernel boot has no firmware for an SMBIOS string.
$key = [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes((Get-Content "$root\vmkey.pub" -Raw).Trim() + "`n"))
$qemuArgs = @('-machine','q35,accel=whpx','-cpu','host','-m',$Memory,'-smp',"$Cpus",
  '-kernel',"$ImageDir\vmlinuz",'-initrd',"$ImageDir\initramfs.img",
  '-append',('"root=/dev/vda rw net.ifnames=0 console=tty0 console=ttyS0 loglevel=6 systemd.set_credential_binary=ssh.authorized_keys.root:' + $key + '"'),
  '-drive',"file=$ImageDir\overlay.qcow2,format=qcow2,if=virtio",
  '-device','virtio-vga-gl,blob=on,hostmem=4G,venus=on','-display','sdl,gl=on',
  '-usb','-device','usb-tablet','-device','virtio-net-pci,netdev=net0',
  '-netdev',"user,id=net0,hostfwd=tcp:127.0.0.1:2224-:22,hostfwd=udp:${BindIp}:9777-:9777",'-no-reboot',
  '-serial',"file:$root\serial-$Tag.log",'-D',"$root\qemu-$Tag.log")
# QEMU's own errors and the renderer's log lines after start-up go to standard error.
$q = Start-Process -FilePath "$bin\qemu-system-x86_64.exe" -ArgumentList $qemuArgs -WorkingDirectory $bin -PassThru `
  -RedirectStandardError "$root\qemu-$Tag.err" -RedirectStandardOutput "$root\qemu-$Tag.out"
# This runtime's QEMU has no working windowless display (egl-headless exits at start), so the
# SDL window that provides the GL context is hidden as soon as it appears.
Add-Type -Namespace Gamer -Name Window -MemberDefinition '[DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr window, int command);'
# Hides QEMU's window once it exists. Returns $true when there is nothing left to hide.
function Hide-QemuWindow {
  if ($ShowWindow -or $script:windowHidden) { return $true }
  $q.Refresh()
  if ($q.MainWindowHandle -eq [IntPtr]::Zero) { return $false }
  [Gamer.Window]::ShowWindow($q.MainWindowHandle, 0) | Out-Null
  $script:windowHidden = $true
  $true
}
# A loaded host can take much longer than usual to create the window, so the wait has no short limit.
for ($i = 0; $i -lt 1200 -and -not $q.HasExited -and -not (Hide-QemuWindow); $i++) { Start-Sleep -Milliseconds 100 }
"QEMU started (pid $($q.Id)); waiting for the guest"
$ssh = @('-p','2224','-i',"$root\vmkey",'-o','StrictHostKeyChecking=no','-o','UserKnownHostsFile=NUL','-o','ConnectTimeout=5','-o','BatchMode=yes','-o','LogLevel=ERROR','root@127.0.0.1')
for ($i = 0; $i -lt 40 -and -not $q.HasExited; $i++) {
  Start-Sleep 5; Hide-QemuWindow | Out-Null
  if ((& ssh @ssh 'echo up' 2>$null) -eq 'up') { "guest is up after about $(5 * ($i + 1)) s"; exit 0 }
}
"Guest did not come up; see $root\serial-$Tag.log and $root\qemu-$Tag.err"; exit 1
