# Configurator 1.62 auto-recovery: reflection tests against the real
# compiled engine. Build first on Windows:  python build_driver.py --v162
$ErrorActionPreference = 'Stop'
$asm = [Reflection.Assembly]::LoadFile((Resolve-Path .\OrcusH20Config-1.62.exe).Path)
$engineType = $asm.GetType('OrcusH20Config.AutoRecoveryEngine')
$eventType = $asm.GetType('OrcusH20Config.AutoEvent')
$outcomeType = $asm.GetType('OrcusH20Config.RestoreOutcome')
function Ev($name) { [Enum]::Parse($eventType, $name) }
function Oc($name) { [Enum]::Parse($outcomeType, $name) }
function New-Engine { [Activator]::CreateInstance($engineType) }
function Fire($e, $now) {
    $t = $now
    while ($e.OnTick($t).ToString() -ne 'StartRestore') {
        $t += 100
        if ($t -gt $now + 10000000) { throw 'restore never fired' }
    }
    return $t
}

# duplicate wake coalesces
$e = New-Engine
foreach ($i in 0..4) { $null = $e.OnEvent((Ev 'Wake'), [long]($i * 100), $true) }
if ($e.Incidents -ne 1 -or $e.Coalesced -ne 4) { throw 'wake coalesce' }
$t = Fire $e 400
$e.OnOutcome((Oc 'Success'), [long]$t)
if ($e.RestoreOk -ne 1 -or $e.IncidentActive) { throw 'wake success' }

# device absent: bounded attempts then give up
$e = New-Engine
$null = $e.OnEvent((Ev 'Wake'), [long]0, $true)
$now = 0
foreach ($i in 1..5) {
    $now = Fire $e $now
    $e.OnOutcome((Oc 'NotFound'), [long]$now)
}
if ($e.IncidentActive -or $e.GiveUps -ne 1) { throw 'notfound giveup' }

# refused is terminal
$e = New-Engine
$null = $e.OnEvent((Ev 'Arrived'), [long]0, $true)
$t = Fire $e 0
$e.OnOutcome((Oc 'Refused'), [long]$t)
if ($e.Refusals -ne 1 -or $e.IncidentActive) { throw 'refused terminal' }

# drift notify-only default, throttled
$e = New-Engine
if ($e.OnEvent((Ev 'DriftDetected'), [long]0, $true).ToString() -ne 'NotifyDrift') { throw 'drift notify' }
if ($e.OnEvent((Ev 'DriftDetected'), [long]1000, $true).ToString() -ne 'None') { throw 'drift throttle' }
if ($e.Incidents -ne 0) { throw 'drift must not restore by default' }

# desired snapshot round-trip + fault-schema flag
$desiredType = $asm.GetType('OrcusH20Config.DesiredConfig')
$d = [Activator]::CreateInstance($desiredType)
$d.Schema = 0x25b; $d.Profile = 1; $d.PollingHz = 8000; $d.LockOn = $true
$d.Gate = $true; $d.Adaptive = $true; $d.Phase = 20; $d.Period = 91
$d.Gain = 2; $d.Run = 24
$back = $desiredType::Parse($d.Serialize())
if ($null -eq $back -or $back.Schema -ne 0x25b -or $back.Period -ne 91 -or -not $back.Adaptive) {
    throw 'desired round-trip'
}
$d.Schema = 0x25a
if (-not $d.FaultAdaptive) { throw 'W279 adaptive must be flagged fault' }
if ($null -ne $desiredType::Parse('version=1')) { throw 'incomplete snapshot must be rejected' }

Write-Host 'autorecovery162 reflection tests PASS'
