param([ValidateSet('wired','wireless')][string]$Mode='wired',[switch]$Measure)
# No settings, pairing, USB reset, firmware operation or serial numbers in logs.
$ErrorActionPreference='Stop'
$work=Join-Path $PSScriptRoot 'measurements'
$code=if($Mode -eq 'wired'){'0042'}else{'0036'}
function Get-OrcusArrival {
    $matchesNow=@(Get-PnpDevice -Class USB -PresentOnly | Where-Object {
        $_.InstanceId.StartsWith("USB\VID_37B0&PID_$code\",[StringComparison]::OrdinalIgnoreCase)
    })
    if($matchesNow.Count -ne 1 -or $matchesNow[0].Status -ne 'OK'){throw "未找到唯一且正常的 $Mode 设备，停止采集。"}
    (Get-PnpDeviceProperty -InstanceId $matchesNow[0].InstanceId -KeyName DEVPKEY_Device_LastArrivalDate).Data.ToUniversalTime()
}
$first=Get-OrcusArrival
$ports=@((& "$PSScriptRoot\Read-OrcusUsb.ps1" | ConvertFrom-Json) | Where-Object pid -eq $code)
if($ports.Count -ne 1 -or $ports[0].speed_code -ne 2){throw '未确认高速 USB 连接。'}
$mousePipe=@($ports[0].interrupt_in | Where-Object { $_.address -eq '0x81' -and $_.max_packet -eq 8 -and $_.bInterval -eq 1 })
if($mousePipe.Count -ne 1){throw '未确认 125 µs 鼠标端点。'}
& "$work\PhaseRateCheck.exe" $Mode
if($LASTEXITCODE -ne 0){throw '当前配置或接收器链路不符合 8K 对照要求。'}
$elapsed=([DateTime]::UtcNow-$first).TotalSeconds
if($elapsed -lt 5){Start-Sleep -Seconds ([Math]::Ceiling(5-$elapsed))}
if((Get-OrcusArrival) -ne $first){throw '准备期间发生 USB 重连。'}
Write-Output "37B0:$code / High Speed / EP81 / 125 us / stable since $($first.ToString('o'))"
if(-not $Measure){return}
$started=[DateTime]::UtcNow
$messages=@(& "$work\PhaseHostTrace.exe" --foreground $Mode 8000 10)
$exitCode=$LASTEXITCODE
$messages | Write-Output
$results=@(Get-ChildItem -LiteralPath $work -Directory | Where-Object {
    $_.Name -match "^trace-[0-9]{8}T[0-9]{9}Z-$Mode-8000$" -and $_.CreationTimeUtc -ge $started
})
if($results.Count -ne 1){throw '未生成唯一的结果，可能已取消。'}
$folder=$results[0].FullName
$last=$null
try{$last=Get-OrcusArrival}catch{Write-Warning '结束时目标已离线。'}
$events=@((& "$PSScriptRoot\Read-OrcusRemoval.ps1" -Minutes 5 | ConvertFrom-Json) | Where-Object {
    $_.pid -eq $code -and ([DateTimeOffset]$_.utc).UtcDateTime -ge $started
})
$ok=($first -eq $last -and $events.Count -eq 0 -and $exitCode -eq 0)
[ordered]@{continuous=$ok;mode=$Mode;started=$started;arrival_before=$first;arrival_after=$last;removals=$events} |
    ConvertTo-Json -Depth 5 | Set-Content (Join-Path $folder 'connection.json') -Encoding utf8
if(-not $ok){throw '连接变化、失去焦点或数据不足。保留原始记录，不纳入对照。'}
python -B "$PSScriptRoot\phase_host_batches.py" $folder
if($LASTEXITCODE -ne 0){throw '主机记录不完整。'}
