param([ValidateRange(1,1440)][int]$Minutes=30)
$ErrorActionPreference='Stop'
$start=(Get-Date).AddMinutes(-$Minutes)
$filter=@{LogName='Microsoft-Windows-Kernel-PnP/Device Management';Id=1010;StartTime=$start}
try {
    $items=@(Get-WinEvent -FilterHashtable $filter)
} catch {
    if($_.FullyQualifiedErrorId -notlike 'NoMatchingEventsFound*'){throw}
    $items=@()
}
$result=@(foreach($entry in $items){
    $parent=([xml]$entry.ToXml()).Event.EventData.Data | Where-Object Name -eq 'DeviceInstanceId'
    if($parent.'#text' -match '^USB\\VID_37B0&PID_(0042|0036)\\'){
        [ordered]@{utc=$entry.TimeCreated.ToUniversalTime().ToString('o');pid=$Matches[1];event_id=1010}
    }
})
ConvertTo-Json -InputObject $result -Depth 3
