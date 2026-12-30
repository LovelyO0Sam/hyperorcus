$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Windows.Forms
[Windows.Forms.Application]::EnableVisualStyles()
$asm=[Reflection.Assembly]::LoadFile((Resolve-Path .\OrcusH20Config-W240-1.24.exe).Path)
$form=[Activator]::CreateInstance($asm.GetType('OrcusH20Config.DriverForm'),[object[]]::new(1))
function F($n){$form.GetType().GetField($n,'Instance,NonPublic').GetValue($form)}
try{
  $form.ShowInTaskbar=$false; $form.StartPosition='Manual'; $form.Location=[Drawing.Point]::new(-3000,-3000); $form.Show()
  for($i=0;$i -lt 60;$i++){[Windows.Forms.Application]::DoEvents();Start-Sleep -Milliseconds 50}
  Write-Host "link=$((F 'lblStatus').Text)"
  Write-Host "sensorLockChecked=$((F 'chkSensorLock').Checked) enabled=$((F 'chkSensorLock').Enabled) canWrite=$(F 'canWrite') applyEnabled=$((F 'btnApply').Enabled)"
  # Mark dirty without changing any value, then run the normal APPLY handler.
  $form.GetType().GetMethod('MarkDirty',[Reflection.BindingFlags]'Instance,NonPublic').Invoke($form,@())
  Write-Host "afterMarkDirty applyEnabled=$((F 'btnApply').Enabled)"
  (F 'btnApply').PerformClick()
  for($i=0;$i -lt 40;$i++){[Windows.Forms.Application]::DoEvents();Start-Sleep -Milliseconds 50}
  Write-Host "applyResult=$((F 'lblStatus').Text)"
  Write-Host "dirty=$(F 'dirty')"
}finally{$form.Close();$form.Dispose()}

