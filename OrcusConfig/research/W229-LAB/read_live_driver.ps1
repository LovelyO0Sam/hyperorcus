$ErrorActionPreference = 'Stop'
$asm = [Reflection.Assembly]::LoadFile((Resolve-Path '..\..\h20-driver\OrcusH20Config-W229.exe').Path)
$t = $asm.GetType('OrcusH20Config.OrcusDevice')
$d = [Activator]::CreateInstance($t)
try {
    if (-not $d.Open()) { throw 'open failed' }
    $s = $d.ReadStatus()
    $c = $d.ReadSensorCfg()
    [pscustomobject]@{
        Receiver = $d.Receiver
        Schema = ('0x{0:X4}' -f $c.Schema)
        Supported = $c.Supported
        Flags = $c.Flags
        FpsId = $c.FpsId
        HighDpi = $c.HighDpi
        Deadzone = $c.Deadzone
        Mode = $c.Mode
        PollingHz = $s.PollingHz
        Profile = $s.Profile
        PulseControl = $c.PulseControl
    } | Format-List | Out-String | Write-Output
} finally {
    $d.Dispose()
}
