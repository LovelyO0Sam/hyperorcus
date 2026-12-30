$device=Get-PnpDevice -PresentOnly | Where-Object InstanceId -match '^USB\\VID_37B0.*&PID_0036\\'
if($device){
 $props=Get-PnpDeviceProperty -InstanceId $device.InstanceId -KeyName DEVPKEY_Device_LocationPaths,DEVPKEY_Device_LastArrivalDate
 [pscustomobject]@{port=$props[0].Data[0];arrival=$props[1].Data.ToString("o");checked=(Get-Date).ToString("o");status=$device.Status} | ConvertTo-Json
}
