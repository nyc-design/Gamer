# Boots the Gamer guest image (runtime/image) on the Gamer-built TryOmarchy runtime with direct
# kernel boot, and waits until root can log in over SSH on 127.0.0.1:2224.
# $ImageDir holds vmlinuz, initramfs.img and rootfs.qcow2 as written by runtime/image/build-disk.sh.
# The disk is opened through a throwaway overlay, so every boot starts from the published image.
# Stop the guest with:  ssh -p 2224 -i vmkey root@127.0.0.1 poweroff
param([string]$ImageDir = "$PSScriptRoot\img1", [string]$Runtime = 'r31g5', [string]$Tag = 'image',
  [string]$BindIp = '', [string]$Memory = '6G', [int]$Cpus = 8,
  # -ShowWindow keeps QEMU's window on screen for debugging.
  [switch]$ShowWindow,
  # -KeepOverlay boots the previous run's disk changes again, to keep test builds made in the guest.
  [switch]$KeepOverlay)
$root = $PSScriptRoot
# QEMU starts in the runtime's bin folder, so a relative $ImageDir would not be found from there.
$ImageDir = (Resolve-Path $ImageDir).Path
$bin = "$root\$Runtime\rt\bin"
$env:PATH = "$bin;$env:SystemRoot\System32;$env:SystemRoot;$env:SystemRoot\System32\OpenSSH"
if (-not $BindIp) {
  $BindIp = (Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.InterfaceAlias -like 'Ethernet*' -and $_.IPAddress -notlike '169.*' } | Select-Object -First 1).IPAddress
}
if (-not $BindIp) { 'No wired IPv4 address found; pass -BindIp'; exit 1 }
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
if (-not $ShowWindow) {
  Add-Type -Namespace Gamer -Name Window -MemberDefinition '[DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr window, int command);'
  for ($i = 0; $i -lt 100 -and -not $q.HasExited; $i++) {
    $q.Refresh()
    if ($q.MainWindowHandle -ne [IntPtr]::Zero) { [Gamer.Window]::ShowWindow($q.MainWindowHandle, 0) | Out-Null; break }
    Start-Sleep -Milliseconds 100
  }
}
"QEMU started (pid $($q.Id)); waiting for the guest"
$ssh = @('-p','2224','-i',"$root\vmkey",'-o','StrictHostKeyChecking=no','-o','UserKnownHostsFile=NUL','-o','ConnectTimeout=5','-o','BatchMode=yes','-o','LogLevel=ERROR','root@127.0.0.1')
for ($i = 0; $i -lt 40 -and -not $q.HasExited; $i++) {
  Start-Sleep 5
  if ((& ssh @ssh 'echo up' 2>$null) -eq 'up') { "guest is up after about $(5 * ($i + 1)) s"; exit 0 }
}
"Guest did not come up; see $root\serial-$Tag.log and $root\qemu-$Tag.err"; exit 1
