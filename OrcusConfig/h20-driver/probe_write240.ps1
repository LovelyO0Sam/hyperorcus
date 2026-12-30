$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Windows.Forms
[Windows.Forms.Application]::EnableVisualStyles()
$asm=[Reflection.Assembly]::LoadFile((Resolve-Path .\OrcusH20Config-W240-1.24.exe).Path)
$form=[Activator]::CreateInstance($asm.GetType('OrcusH20Config.DriverForm'),[object[]]::new(1))
function F($n){$form.GetType().GetField($n,'Instance,NonPublic').GetValue($form)}
function Pump([int]$n=40){for($i=0;$i -lt $n;$i++){[Windows.Forms.Application]::DoEvents();Start-Sleep -Milliseconds 50}}
function State($tag){
  try { $dev=F 'dev'; $cfg=$dev.ReadSensorCfg(); $lw=$dev.R1LegacyWord(); Write-Host "$tag mode=$($cfg.Mode) phase=$($cfg.Phase) U=$($cfg.Period) gain=$($cfg.Gain) run=$($cfg.Run) legacy=0x$($lw.ToString('X4'))" } catch { Write-Host "$tag readError=$($_.Exception.Message)" }
}
try{
  $form.ShowInTaskbar=$false; $form.StartPosition='Manual'; $form.Location=[Drawing.Point]::new(-3000,-3000); $form.Show(); Pump 60
  Write-Host "initialLink=$((F 'lblStatus').Text)"
  State 'before'
  $high=F 'cboHigh'; $old=$high.SelectedIndex
  Write-Host "uiHigh=$old"
  $high.SelectedIndex=2
  Write-Host "dirty=$((F 'dirty')) applyEnabled=$((F 'btnApply').Enabled)"
  (F 'btnApply').PerformClick(); Pump 60
  Write-Host "applyTo2=$((F 'lblStatus').Text)"
  State 'after2'
  $high=F 'cboHigh'; $high.SelectedIndex=$old
  (F 'btnApply').PerformClick(); Pump 60
  Write-Host "restoreApply=$((F 'lblStatus').Text)"
  State 'afterRestore'
}finally{$form.Close();$form.Dispose()}
