# Driver 1.19 wireless page-8 write/readback test, reversible (N=40 -> 64 -> 40).
# Uses the compiled OrcusDevice; never calls full APPLY, DPI, debounce, pairing
# or receiver frequency commands. Run with Windows PowerShell:
#   powershell -NoProfile -File .\wireless_r1_test.ps1
param(
    [string]$Exe = (Join-Path $PSScriptRoot 'OrcusH20Config-W237.exe'),
    [string]$Out = (Join-Path $PSScriptRoot '..\research\W237-LAB\evidence\driver-wireless-write.json'),
    [int]$NewRun = 64,
    [int]$WaitMotionSeconds = 20,
    [int]$SampleSeconds = 2
)
$ErrorActionPreference = 'Stop'
$script:dev = $null
$script:initial = $null
$script:restored = $false
$script:restoreAttempted = $false
$script:failed = $false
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
        lockState = $c.LockState; words = (@($c.Words) -join ',') }
}

function Delta([int[]]$a, [int[]]$b, [int]$k) {
    return [uint32]((([int64]$b[$k]) - ([int64]$a[$k])) -band 0xFFFFFFFF)
}

function Write-R1Verified([byte[]]$payload, [int]$wantPhase, [int]$wantPeriod,
                          [int]$wantGain, [int]$wantRun, [string]$label) {
    for ($attempt = 1; $attempt -le 3; $attempt++) {
        try {
            $script:dev.WriteR1($payload)
            $c = $script:dev.ReadSensorCfg()
            Add-Log ($label + '-read') (Cfg $c)
            if ($c.Mode -eq 0 -and $c.Phase -eq $wantPhase -and $c.Period -eq $wantPeriod -and
                $c.Gain -eq $wantGain -and $c.Run -eq $wantRun) { return $c }
            throw 'readback mismatch after write'
        } catch {
            $msg = $_.Exception.Message
            $c = $script:dev.ReadSensorCfg()
            Add-Log ($label + '-verify') ([ordered]@{ attempt = $attempt; error = $msg; cfg = (Cfg $c) })
            if ($c.Mode -eq 0 -and $c.Phase -eq $wantPhase -and $c.Period -eq $wantPeriod -and
                $c.Gain -eq $wantGain -and $c.Run -eq $wantRun) { return $c }
            if ($c.Mode -eq 0 -and ($c.Status -eq 0x13 -or $c.Status -eq 0x17) -and $attempt -lt 3) {
                Start-Sleep -Milliseconds (300 + 150 * $attempt)
                continue
            }
            throw
        }
    }
}

function Restore-Initial {
    $script:restoreAttempted = $true
    try {
        $cur = $script:dev.ReadSensorCfg()
        Add-Log 'restore-current' (Cfg $cur)
        if ($cur.Mode -eq 3) {
            $script:dev.SensorStop()
            Start-Sleep -Milliseconds 300
            $cur = $script:dev.ReadSensorCfg()
            Add-Log 'restore-stopped' (Cfg $cur)
        }
        $ini = $script:initial
        if ($cur.Mode -eq 0 -and ($cur.Phase -ne $ini.Phase -or $cur.Period -ne $ini.Period -or
            $cur.Gain -ne $ini.Gain -or $cur.Run -ne $ini.Run)) {
            $t = $script:cfgType
            $p = $t::PackR1($ini.Schema, $ini.Phase, $ini.Period, $ini.Gain, $ini.Run)
            $cur = Write-R1Verified $p $ini.Phase $ini.Period $ini.Gain $ini.Run 'restore-set'
        }
        if ($ini.Mode -eq 3 -and $cur.Mode -eq 0) {
            $script:dev.SensorArm()
            Start-Sleep -Milliseconds 250
            $cur = $script:dev.ReadSensorCfg()
            Add-Log 'restore-armed' (Cfg $cur)
        }
        $script:restored = ($cur.Phase -eq $ini.Phase -and $cur.Period -eq $ini.Period -and
            $cur.Gain -eq $ini.Gain -and $cur.Run -eq $ini.Run -and $cur.Mode -eq $ini.Mode)
        Add-Log 'restore-result' ([ordered]@{ restored = $script:restored; cfg = (Cfg $cur) })
    } catch {
        Add-Log 'restore-error' ([ordered]@{ error = $_.Exception.Message })
    }
}

function Wait-Motion-And-Sample {
    $a = $script:dev.ReadSensorCfg()
    $p = $script:dev.R1Reference()
    $deadline = (Get-Date).AddSeconds($WaitMotionSeconds)
    $motion = $false
    while ((Get-Date) -lt $deadline) {
        Start-Sleep -Milliseconds 300
        $z = $script:dev.ReadSensorCfg()
        $q = $script:dev.R1Reference()
        $reads = Delta $a.Words $z.Words 2
        $hit = Delta $a.Words $z.Words 6
        $miss = Delta $a.Words $z.Words 5
        if ($z.Mode -eq 3 -and $reads -gt 0 -and ($hit + $miss) -ge $reads * 0.5) { $motion = $true; break }
        $a = $z; $p = $q
    }
    Add-Log 'sample-motion' ([ordered]@{ motion = $motion; waitSeconds = $WaitMotionSeconds })
    if (-not $motion) { return }
    $a = $script:dev.ReadSensorCfg()
    $p = $script:dev.R1Reference()
    Start-Sleep -Seconds $SampleSeconds
    $z = $script:dev.ReadSensorCfg()
    $q = $script:dev.R1Reference()
    $reads = Delta $a.Words $z.Words 2
    $hit = Delta $a.Words $z.Words 6
    $miss = Delta $a.Words $z.Words 5
    $frames = Delta $p $q 1
    $refs = Delta $p $q 8
    $hitPct = $null
    if (($hit + $miss) -gt 0) { $hitPct = [math]::Round(100.0 * $hit / ($hit + $miss), 3) }
    Add-Log 'sample-2s' ([ordered]@{
        mode = $z.Mode; reads = $reads; hit = $hit; miss = $miss; hitPct = $hitPct;
        frames = $frames; refs = $refs; source = (($q[5] -shr 8) -band 255);
        endUs = (($q[5] -shr 24) -band 255); u = ($z.Words[8] -band 255);
        errors = (Delta $a.Words $z.Words 3) })
}

try {
    $asm = [Reflection.Assembly]::LoadFile((Resolve-Path $Exe).Path)
    $script:cfgType = $asm.GetType('OrcusH20Config.SensorCfg')
    $devType = $asm.GetType('OrcusH20Config.OrcusDevice')
    $script:dev = [Activator]::CreateInstance($devType, $true)
    if (-not $script:dev.Open()) { throw 'Open failed' }
    Add-Log 'open' ([ordered]@{ receiver = $script:dev.Receiver; path = $script:dev.Path })
    if (-not $script:dev.Receiver) { throw 'expected Receiver=true for the wireless test' }
    $script:initial = $script:dev.ReadSensorCfg()
    Add-Log 'initial' (Cfg $script:initial)
    if (-not $script:initial.R1 -or $script:initial.Schema -ne 0x0232 -or $script:initial.Mode -ne 3) {
        throw 'need W237 schema 0x0232 in mode 3'
    }
    $ref0 = $script:dev.R1Reference()
    Add-Log 'initial-page7' ([ordered]@{ reads = $ref0[1]; accepted = $ref0[8];
        src = (($ref0[5] -shr 8) -band 255); seq = ($ref0[5] -band 255);
        phase = (($ref0[5] -shr 24) -band 255) })
    $script:dev.SensorStop()
    Start-Sleep -Milliseconds 300
    $stopped = $script:dev.ReadSensorCfg()
    Add-Log 'stopped' (Cfg $stopped)
    if ($stopped.Mode -ne 0) { throw 'stop did not reach mode 0' }
    $t = $script:cfgType
    $payload = $t::PackR1($script:initial.Schema, $script:initial.Phase, $script:initial.Period,
        $script:initial.Gain, $NewRun)
    Add-Log 'payload' ([ordered]@{ hex = [BitConverter]::ToString($payload); newRun = $NewRun })
    $after = Write-R1Verified $payload $script:initial.Phase $script:initial.Period $script:initial.Gain $NewRun 'set64'
    $script:dev.SensorArm()
    Start-Sleep -Milliseconds 250
    $armed = $script:dev.ReadSensorCfg()
    Add-Log 'armed64' (Cfg $armed)
    if ($armed.Mode -ne 3 -or $armed.Run -ne $NewRun -or $armed.Phase -ne $script:initial.Phase -or
        $armed.Period -ne $script:initial.Period -or $armed.Gain -ne $script:initial.Gain) {
        throw 'arm with N=64 verification failed'
    }
    Wait-Motion-And-Sample
    Restore-Initial
    if (-not $script:restored) { throw 'restore not verified' }
    Add-Log 'done' ([ordered]@{ restored = $script:restored })
} catch {
    $script:failed = $true
    Add-Log 'error' ([ordered]@{ message = $_.Exception.Message; stack = $_.ScriptStackTrace })
    if ($script:dev -and $script:dev.IsOpen -and $script:initial -and -not $script:restoreAttempted) { Restore-Initial }
} finally {
    if ($script:dev) { try { $script:dev.Dispose() } catch { } }
    $dir = Split-Path -Parent $Out
    if ($dir -and -not (Test-Path $dir)) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }
    ($script:log | ConvertTo-Json -Depth 8) | Set-Content -Path $Out -Encoding UTF8
    Write-Host "saved $Out"
}
if ($script:failed) { exit 1 }
