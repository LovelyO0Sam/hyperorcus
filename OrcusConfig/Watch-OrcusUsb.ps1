param([ValidateRange(5,900)][int]$Seconds=60)
$ErrorActionPreference='Stop'
$log=Join-Path $PSScriptRoot ("measurements\usb-presence-"+(Get-Date -Format yyyyMMdd-HHmmss)+".jsonl")
$clock=[Diagnostics.Stopwatch]::StartNew()
$last=''
while($clock.Elapsed.TotalSeconds -lt $Seconds) {
    $row=[ordered]@{at=(Get-Date -Format o);elapsed_ms=$clock.ElapsedMilliseconds;mouse=$null;receiver=$null;bootloader=$false}
    try {
        $devices=Get-PnpDevice -PresentOnly -Class USB | Where-Object InstanceId -Match '^USB\\VID_37B0&PID_00(42|36|43|37)\\'
        foreach($device in $devices) {
            $pidCode=$device.InstanceId.Substring(17,4)
            if($pidCode -in '0043','0037'){$row.bootloader=$true;continue}
            $key=if($pidCode -eq '0042'){'mouse'}else{'receiver'}
            $arrival=(Get-PnpDeviceProperty -InstanceId $device.InstanceId -KeyName DEVPKEY_Device_LastArrivalDate).Data
            $row[$key]=[ordered]@{status=$device.Status;arrival=$arrival.ToString('o')}
        }
    } catch { $row['query_error']=$true }
    $signature=$row.mouse.arrival+' / '+$row.receiver.arrival
    if($signature -ne $last){ Write-Output ($row | ConvertTo-Json -Compress); $last=$signature }
    $row | ConvertTo-Json -Compress | Add-Content -LiteralPath $log -Encoding utf8
    Start-Sleep -Milliseconds 850
}
Write-Output $log
