# Settings that image-boot.ps1 and image-stream.ps1 derive from the host, so that no value is tuned
# to one test machine. Dot-source this file.

# Returns the IPv4 address of the adapter that carries the default route, whatever its name is.
function Get-GamerHostAddress {
  $route = Get-NetRoute -DestinationPrefix '0.0.0.0/0' -ErrorAction SilentlyContinue |
    Sort-Object { $_.RouteMetric + $_.InterfaceMetric } | Select-Object -First 1
  if (-not $route) { return $null }
  (Get-NetIPAddress -AddressFamily IPv4 -InterfaceIndex $route.InterfaceIndex | Select-Object -First 1).IPAddress
}

# Returns the reasons this host cannot run the guest; an empty result means it can.
function Test-GamerHost {
  $system = Get-CimInstance Win32_ComputerSystem
  if (-not $system.HypervisorPresent) {
    $feature = (Get-WindowsOptionalFeature -Online -FeatureName HypervisorPlatform -ErrorAction SilentlyContinue).State
    if ($feature -and $feature -ne 'Enabled') {
      'The Windows feature "Windows Hypervisor Platform" is off. Enable it and restart: Enable-WindowsOptionalFeature -Online -FeatureName HypervisorPlatform -All'
    } else {
      'The Windows hypervisor is not running. Turn on CPU virtualization (AMD SVM or Intel VT-x) in the BIOS, and check that the "Windows Hypervisor Platform" feature is enabled.'
    }
  }
  if ([Environment]::UserInteractive -eq $false -or (Get-Process -Id $PID).SessionId -eq 0) {
    'This is not a desktop session, so QEMU cannot reach the GPU. Start from the signed-in desktop, or through a scheduled task created with /it.'
  }
}

# Returns the guest memory in MB that fits this host now. Windows commits all guest memory at
# start, so the guest takes what is available minus a reserve: about 0.5 GB that QEMU uses beyond
# the guest's memory (measured on the Legion Go) and 1 GB left to Windows.
# Returns 0 when less than $minimumMb would be left for the guest.
function Get-GamerGuestMemoryMb([int]$maximumMb = 6144, [int]$minimumMb = 3072, [int]$reserveMb = 1536) {
  $availableMb = [int](Get-Counter '\Memory\Available MBytes').CounterSamples[0].CookedValue
  $guestMb = [Math]::Min($maximumMb, [Math]::Floor(($availableMb - $reserveMb) / 512) * 512)
  if ($guestMb -lt $minimumMb) { return 0 }
  [int]$guestMb
}
