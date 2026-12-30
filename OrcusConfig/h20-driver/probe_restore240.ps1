$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Windows.Forms
[Windows.Forms.Application]::EnableVisualStyles()
$asm=[Reflection.Assembly]::LoadFile((Resolve-Path .\OrcusH20Config-W240-1.24.exe).Path)
$form=[Activator]::CreateInstance($asm.GetType('OrcusH20Config.DriverForm'),[object[]]::new(1))
function F($n){$form.GetType().GetField($n,'Instance,NonPublic').GetValue($form)}
function Pump([int]$n=40){for($i=0;$i -lt $n;$i++){[Windows.Forms.Application]::DoEvents();Start-Sleep -Milliseconds 50}}
try{
  $form.ShowInTaskbar=$false; $form.StartPosition='Manual'; $form.Location=[Drawing.Point]::new(-3000,-3000); $form.Show(); Pump 60
  Write-Host "initialLink=$((F 'lblStatus').Text)"
  $dev=F 'dev'; $cfg0=$dev.ReadSensorCfg(); $lw0=$dev.R1LegacyWord(); Write-Host "before mode=$($cfg0.Mode) legacy=0x$($lw0.ToString('X4')) highIdx=$((F 'cboHigh').SelectedIndex)"
  (F 'cboHigh').SelectedIndex=1
  $sw=[Diagnostics.Stopwatch]::StartNew()
  (F 'btnApply').PerformClick(); Pump 20
  Write-Host "applyResult=$((F 'lblStatus').Text) at $($sw.ElapsedMilliseconds)ms"
  $ok=$false
  for($i=0;$i -lt 40;$i++){
    try{
      $c=$dev.ReadSensorCfg(); $l=$dev.R1LegacyWord()
      if($c.Mode -eq 3 -and $l -eq 0x0164){ Write-Host "recovered mode=$($c.Mode) legacy=0x$($l.ToString('X4')) at $($sw.ElapsedMilliseconds)ms"; $ok=$true; break }
      Write-Host "t=$($sw.ElapsedMilliseconds)ms mode=$($c.Mode) legacy=0x$($l.ToString('X4'))"
    }catch{ Write-Host "t=$($sw.ElapsedMilliseconds)ms readError=$($_.Exception.Message)" }
    Start-Sleep -Milliseconds 100
  }
  Write-Host "restored=$ok"
  if($ok){ Pump 5; Write-Host "finalLink=$((F 'lblStatus').Text)" }
}finally{$form.Close();$form.Dispose()}
