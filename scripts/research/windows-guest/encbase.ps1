# Gamer: native encoder baseline. Runs encode_latency_probe.exe (fork release gamer-probe-13, in winq\d3)
# for AMF and Media Foundation and samples the probe's GPU engine use. Results are in
# docs/research/gpu-substrate-checkpoint.md, "Native encoder baseline on the desktop".
param([string]$Size = '2400 1504', [int]$Fps = 165, [int]$Frames = 1200)
$root = 'C:\Users\neil\gamer-shader-test\winq\d3'; Set-Location $root
$width, $height = $Size -split ' '
function Run([string]$name, [string]$backend, [hashtable]$settings) {
  foreach ($key in 'GAMER_CODEC', 'GAMER_PACE', 'GAMER_DEPTH', 'GAMER_MF_LOW_LATENCY') { Remove-Item "env:$key" -ErrorAction SilentlyContinue }
  foreach ($key in $settings.Keys) { Set-Item "env:$key" $settings[$key] }
  $probe = Start-Process .\encode_latency_probe.exe -ArgumentList @($backend, $width, $height, $Fps, $Frames) -PassThru -NoNewWindow -RedirectStandardOutput "$name.txt"
  Start-Sleep -Milliseconds 1500
  $gpu = $null
  if (-not $probe.HasExited) { $gpu = Get-Counter "\GPU Engine(pid_$($probe.Id)*)\Utilization Percentage" -SampleInterval 1 -MaxSamples 3 -ErrorAction SilentlyContinue }
  $probe.WaitForExit()
  "=== $name"
  Get-Content "$name.txt" | Select-String 'FAIL|amf runtime|ready|frames=|ms:'
  if ($gpu) {
    $gpu.CounterSamples | Group-Object { ($_.Path -split 'engtype_')[1] } | Where-Object { $_.Name -match '3d|video codec|copy' } |
      ForEach-Object { '  gpu {0}: {1:N1}%' -f $_.Name, (($_.Group | Measure-Object CookedValue -Sum).Sum / 3) }
  }
}
Run 'amf-free' amf @{}
Run 'amf-paced' amf @{GAMER_PACE = '1'}
Run 'amf-free-d2' amf @{GAMER_DEPTH = '2'}
Run 'amf-paced-d2' amf @{GAMER_PACE = '1'; GAMER_DEPTH = '2'}
Run 'mf-free' mf @{}
Run 'mf-paced' mf @{GAMER_PACE = '1'}
Run 'mf-free-d3-nolowlat' mf @{GAMER_DEPTH = '3'; GAMER_MF_LOW_LATENCY = '0'}
Run 'amf-h264-paced' amf @{GAMER_PACE = '1'; GAMER_CODEC = 'h264'}
