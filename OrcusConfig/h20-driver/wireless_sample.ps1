# Read-only driver 1.19 wireless sample with motion trigger.
#   powershell -NoProfile -File .\wireless_sample.ps1
param(
    [string]$Exe = (Join-Path $PSScriptRoot 'OrcusH20Config-W237.exe'),
    [string]$Out = (Join-Path $PSScriptRoot '..\research\W237-LAB\evidence\driver-wireless-sample-motion.json'),
    [int]$WaitMotionSeconds = 20,
    [int]$SampleSeconds = 2
)
$ErrorActionPreference = 'Stop'
$script:log = New-Object System.Collections.ArrayList

function Add-Log([string]$step, $data) {
    $o = [ordered]@{ step = $step; time = (Get-Date).ToString('o'); data = $data }
    [void]$script:log.Add($o)
    Write-Host ($step + ' ' + ($data | ConvertTo-Json -Depth 6 -Compress))
}
function Cfg($c) {
    return [ordered]@{ supported = $c.Supported; schema = ('0x{0:X4}' -f $c.Schema);
        mode = $c.Mode; status = ('0x{0:X2}' -f $c.Status); phase = $c.Phase;
        period = $c.Period; gain = $c.Gain; run = $c.Run; r1 = $c.R1;
        lockState = $c.LockState }
}
function Delta([int[]]$a, [int[]]$b, [int]$k) {
    return [uint32]((([int64]$b[$k]) - ([int64]$a[$k])) -band 0xFFFFFFFF)
}

$dev = $null
$failed = $false
try {
    $asm = [Reflection.Assembly]::LoadFile((Resolve-Path $Exe).Path)
    $devType = $asm.GetType('OrcusH20Config.OrcusDevice')
    $dev = [Activator]::CreateInstance($devType, $true)
    if (-not $dev.Open()) { throw 'Open failed' }
    Add-Log 'open' ([ordered]@{ receiver = $dev.Receiver; path = $dev.Path })
    if (-not $dev.Receiver) { throw 'expected Receiver=true for the wireless sample' }
    $a = $dev.ReadSensorCfg()
    Add-Log 'initial' (Cfg $a)
    if (-not $a.R1 -or $a.Schema -ne 0x0232 -or $a.Mode -ne 3) { throw 'need W237 mode 3' }
    $p = $dev.R1Reference()
    $deadline = (Get-Date).AddSeconds($WaitMotionSeconds)
    $motion = $false
    while ((Get-Date) -lt $deadline) {
        Start-Sleep -Milliseconds 300
        $z = $dev.ReadSensorCfg()
        $q = $dev.R1Reference()
        $reads = Delta $a.Words $z.Words 2
        $hit = Delta $a.Words $z.Words 6
        $miss = Delta $a.Words $z.Words 5
        if ($z.Mode -eq 3 -and $reads -gt 0 -and ($hit + $miss) -ge $reads * 0.5) { $motion = $true; break }
        $a = $z; $p = $q
    }
    Add-Log 'motion' ([ordered]@{ motion = $motion; waitSeconds = $WaitMotionSeconds })
    if (-not $motion) { throw 'no sustained motion within wait' }
    $a = $dev.ReadSensorCfg()
    $p = $dev.R1Reference()
    Start-Sleep -Seconds $SampleSeconds
    $z = $dev.ReadSensorCfg()
    $q = $dev.R1Reference()
    $reads = Delta $a.Words $z.Words 2
    $hit = Delta $a.Words $z.Words 6
    $miss = Delta $a.Words $z.Words 5
    $frames = Delta $p $q 1
    $refs = Delta $p $q 8
    $hitPct = $null
    if (($hit + $miss) -gt 0) { $hitPct = [math]::Round(100.0 * $hit / ($hit + $miss), 3) }
    Add-Log 'sample' ([ordered]@{
        mode = $z.Mode; reads = $reads; hit = $hit; miss = $miss; hitPct = $hitPct;
        frames = $frames; refs = $refs; source = (($q[5] -shr 8) -band 255);
        endUs = (($q[5] -shr 24) -band 255); u = ($z.Words[8] -band 255);
        errors = (Delta $a.Words $z.Words 3); phase = $z.Phase; period = $z.Period;
        gain = $z.Gain; run = $z.Run })
} catch {
    $failed = $true
    Add-Log 'error' ([ordered]@{ message = $_.Exception.Message; stack = $_.ScriptStackTrace })
} finally {
    if ($dev) { try { $dev.Dispose() } catch { } }
    $dir = Split-Path -Parent $Out
    if ($dir -and -not (Test-Path $dir)) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }
    ($script:log | ConvertTo-Json -Depth 8) | Set-Content -Path $Out -Encoding UTF8
    Write-Host "saved $Out"
}
if ($failed) { exit 1 }
