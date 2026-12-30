[CmdletBinding()]
param(
 [ValidateSet('Status','Cycle','ProbeWireless','Recover')][string]$Action='Status',
 [ValidateSet('Mouse','Receiver')][string]$Target='Mouse',
 [ValidateRange(2,20)][int]$HoldSeconds=8
)
$ErrorActionPreference='Stop'
$root=Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$pnputil=Join-Path $env:windir 'System32\pnputil.exe'
$pidMap=@{Mouse='0042';Receiver='0036'}
function Find-Exact([string]$which,[bool]$all=$false){
 $pidHex=$pidMap[$which]
 $pattern='^USB\\VID_37B0&PID_'+$pidHex+'\\[A-Za-z0-9&_.-]+$'
 $list=if($all){Get-PnpDevice -Class USB -ErrorAction Stop}else{Get-PnpDevice -Class USB -PresentOnly -ErrorAction Stop}
 @($list | Where-Object {$_.InstanceId -match $pattern})
}
function Problem([string]$id){
 [int](Get-PnpDeviceProperty -InstanceId $id -KeyName 'DEVPKEY_Device_ProblemCode' -ErrorAction Stop).Data
}
function Check-Admin{
 $p=[Security.Principal.WindowsPrincipal]::new([Security.Principal.WindowsIdentity]::GetCurrent())
 if(!$p.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)){throw 'Administrator required. Run this script in an elevated PowerShell. No changes made.'}
}
function Execute-Pnp([string]$verb,[string]$id){
 if($id -notmatch '^USB\\VID_37B0&PID_(0042|0036)\\[A-Za-z0-9&_.-]+$'){throw 'Not an exact ORCUS/Crystal composite device'}
 if($verb -notin @('/disable-device','/enable-device')){throw 'Unsupported operation'}
 & $pnputil $verb $id | Out-Host
 if($LASTEXITCODE -ne 0){throw "PnPUtil $verb failed: exit $LASTEXITCODE"}
}
function Wait-Problem([string]$id,[int]$code){
 $deadline=(Get-Date).AddSeconds(8)
 do{try{if((Problem $id) -eq $code){return $true}}catch{};Start-Sleep -Milliseconds 200}while((Get-Date) -lt $deadline)
 return $false
}
if($Action -eq 'Status'){
 foreach($which in @('Mouse','Receiver')){foreach($d in @(Find-Exact $which $true)){
  $location=(Get-PnpDeviceProperty -InstanceId $d.InstanceId -KeyName 'DEVPKEY_Device_LocationInfo' -ErrorAction SilentlyContinue).Data
  $problem=(Get-PnpDeviceProperty -InstanceId $d.InstanceId -KeyName 'DEVPKEY_Device_ProblemCode' -ErrorAction SilentlyContinue).Data
  [pscustomobject]@{Target=$which;InstanceId=$d.InstanceId;Location=$location;Status=$d.Status;Problem=$problem}
 }};return
}
Check-Admin
if(Get-Process FirmwareUpdate -ErrorAction SilentlyContinue){throw 'Close the firmware updater first. Never switch during firmware update.'}
if(Get-PnpDevice -PresentOnly | Where-Object {$_.InstanceId -match 'VID_37B0&PID_(0043|0037)'}){throw 'Bootloader detected; do not touch USB state.'}
if($Action -eq 'Recover'){
 $d=@(Find-Exact $Target $true | Where-Object {try{(Problem $_.InstanceId) -eq 22}catch{$false}})
 if($d.Count -ne 1){throw 'Exactly one disabled matching composite device required.'}
 Execute-Pnp '/enable-device' $d[0].InstanceId
 if(!(Wait-Problem $d[0].InstanceId 0)){throw 'Enable not confirmed; connect the matching USB cable physically.'}
 return
}
$d=@(Find-Exact $Target);if($d.Count -ne 1){throw 'Exactly one currently connected composite target required.'}
$id=$d[0].InstanceId;if((Problem $id) -ne 0){throw 'Device not in normal application state.'}
if(!(Get-PnpDevice -PresentOnly -Class Keyboard|Where-Object {$_.Status -eq 'OK' -and $_.InstanceId -notmatch 'VID_37B0'})){throw 'Independent keyboard required.'}
$other=if($Target -eq 'Mouse'){'Receiver'}else{'Mouse'}
$otherDevices=@(Find-Exact $other);if($otherDevices.Count -ne 1 -or (Problem $otherDevices[0].InstanceId) -ne 0){throw 'Keep the other ORCUS/Crystal device connected for input and recovery.'}
$reader=Join-Path $root 'release\W78-R29-PANEL\ReadR29W78.exe'
function Run-Reader([string]$action){
 $psi=[Diagnostics.ProcessStartInfo]::new();$psi.FileName=$reader;$psi.Arguments=$action;$psi.UseShellExecute=$false;$psi.CreateNoWindow=$true;$psi.RedirectStandardOutput=$true;$psi.RedirectStandardError=$true
 $proc=[Diagnostics.Process]::new();$proc.StartInfo=$psi;[void]$proc.Start()
 try{
  if(!$proc.WaitForExit(5000)){return [pscustomobject]@{Completed=$false;Code=-1;Stdout='';Stderr='Reader timeout'}}
  [pscustomobject]@{Completed=$true;Code=$proc.ExitCode;Stdout=$proc.StandardOutput.ReadToEnd();Stderr=$proc.StandardError.ReadToEnd()}
 }finally{$proc.Dispose()}
}
if($Action -eq 'ProbeWireless'){
 if($Target -ne 'Mouse'){throw 'ProbeWireless requires Mouse target.'}
 if(!(Test-Path -LiteralPath $reader -PathType Leaf)){throw 'Verified W78/R29 reader missing.'}
 $manifest=Get-Content -LiteralPath (Join-Path $root 'release\W78-R29-DIAGNOSTIC\manifest.json') -Raw|ConvertFrom-Json
 if((Get-FileHash -LiteralPath $reader).Hash.ToLowerInvariant() -ne $manifest.files.'ReadR29W78.exe'){throw 'Reader hash failed.'}
  $rr=Run-Reader 'read'
 if(!$rr.Completed -or $rr.Code -ne 0 -or ($rr.Stderr -notmatch 'ACTIVE=False')){throw "R29 not confirmed idle: code=$($rr.Code); $($rr.Stderr)"}
}
# Secondary one-shot restore guard, independent of the main script and exact device ID only.
$guardWait=$HoldSeconds+15
$guardCode="Start-Sleep -Seconds $guardWait; try { `$v=(Get-PnpDeviceProperty -InstanceId '$id' -KeyName 'DEVPKEY_Device_ProblemCode' -ErrorAction Stop).Data; if([int]`$v -eq 22){ & '$pnputil' /enable-device '$id' | Out-Null } } catch {}"
$encoded=[Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($guardCode))
$watchdog=Start-Process -FilePath (Join-Path $env:windir 'System32\WindowsPowerShell\v1.0\powershell.exe') -ArgumentList '-NoProfile','-NonInteractive','-EncodedCommand',$encoded -WindowStyle Hidden -PassThru
if($watchdog.HasExited){throw 'Restore guard did not start.'}
$wasAttempted=$false
try{
 $wasAttempted=$true;Execute-Pnp '/disable-device' $id
 if(!(Wait-Problem $id 22)){throw 'Disable not confirmed.'}
 Write-Output "LOGICAL_DISABLED=$Target"
 if($Action -eq 'ProbeWireless'){
  $rr=Run-Reader 'mouse-read'
  if($rr.Completed -and $rr.Code -eq 0){Write-Output $rr.Stdout;Write-Output 'WIRELESS_RELAY=PASS (not proof of physical VBUS off)'}else{Write-Output $rr.Stderr;Write-Output 'WIRELESS_RELAY=UNCONFIRMED'}
 }
 Start-Sleep -Seconds $HoldSeconds
}finally{
 if($wasAttempted){
  try{if((Problem $id) -eq 22){Execute-Pnp '/enable-device' $id}}catch{Write-Warning "Immediate recovery failed: $_. A one-shot recovery guard remains active."}
  if(Wait-Problem $id 0){Write-Output "LOGICAL_RECONNECTED=$Target"}else{Write-Warning 'Reconnect not verified. Recovery guard remains active. Use the independent keyboard and Recover if necessary.'}
 }
}