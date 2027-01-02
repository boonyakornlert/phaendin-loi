# .\run.ps1 [-Show city|houses|units] [-What kacha,hemman,...]   runs the chosen targets, three at a time
param([string]$Show = "", [string[]]$What = @("kacha", "hemman", "saharin", "hedprai", "takhon", "phidip", "rachan", "jamlaeng", "yantra", "phran"), [int]$Max = 3)
$exe = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
$root = Split-Path $PSScriptRoot
$log = Join-Path $env:TEMP "tribe-build"; New-Item -ItemType Directory -Force $log | Out-Null
$run = @()
foreach ($t in $What) {
  while (@($run | Where-Object { -not $_.HasExited }).Count -ge $Max) { Start-Sleep -Milliseconds 200 }
  $run += Start-Process $exe -ArgumentList "-b --factory-startup -P `"$PSScriptRoot\build_assets.py`" -- `"$root`" $t $Show" -RedirectStandardOutput "$log\$t.log" -RedirectStandardError "$log\$t.err" -PassThru -WindowStyle Hidden
}
$run | Wait-Process
foreach ($t in $What) { Select-String -Path "$log\$t.log", "$log\$t.err" -Pattern '^DONE|Error|build_assets.py", line' | ForEach-Object { "$t : $($_.Line)" } }
