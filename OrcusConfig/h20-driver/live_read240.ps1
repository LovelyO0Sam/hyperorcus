$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Windows.Forms
[Windows.Forms.Application]::EnableVisualStyles()
$asm=[Reflection.Assembly]::LoadFile((Resolve-Path .\OrcusH20Config-W240-1.24.exe).Path)
$form=[Activator]::CreateInstance($asm.GetType('OrcusH20Config.DriverForm'),[object[]]::new(1))
function Get-FormItem($name){$form.GetType().GetField($name,'Instance,NonPublic').GetValue($form)}
try{
$form.SelectTab(4)
foreach($k in 'lblStatus','rState','rHeader','rNote','rStats'){(Get-FormItem $k).Text}
(Get-FormItem 'rMeasure').Enabled
(Get-FormItem 'rPhase').Enabled
(Get-FormItem 'canWrite')
$form.ShowInTaskbar=$false
$form.StartPosition='Manual'
$form.Location=[Drawing.Point]::new(-3000,-3000)
$form.Show()
[Windows.Forms.Application]::DoEvents()
(Get-FormItem 'rMeasure').PerformClick()
for($i=0;$i -lt 55;$i++){[Windows.Forms.Application]::DoEvents();Start-Sleep -Milliseconds 50}
(Get-FormItem 'rStats').Text
$form.DumpScreenshot((Join-Path $PWD 'live_r1_w240.png'))
}finally{$form.Close();$form.Dispose()}


