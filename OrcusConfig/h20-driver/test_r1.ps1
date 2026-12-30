$ErrorActionPreference='Stop'
$asm=[Reflection.Assembly]::LoadFile((Resolve-Path .\OrcusH20Config-W240-1.24.exe).Path)
$form=[Activator]::CreateInstance($asm.GetType('OrcusH20Config.DriverForm'),[object[]]@('demo'))
function Get-PrivateField($name){$form.GetType().GetField($name,[Reflection.BindingFlags]'Instance,NonPublic')}
function Get-FieldValue($name){(Get-PrivateField $name).GetValue($form)}
try {
    $form.SelectTab(4)
    $cfg=$asm.GetType('OrcusH20Config.SensorCfg')
    (Get-PrivateField 'canWrite').SetValue($form,$true)
    (Get-PrivateField 'preview').SetValue($form,$false)
    (Get-PrivateField 'loading').SetValue($form,$true)
    foreach($schema in 560,561,562,563,564,565){
        foreach($rf in $false,$true) {
            $c=$cfg::ParseR1($schema,[int[]]@(0x015a1400,3,0,0,0,0,0,0,0,0,0,0))
            (Get-FieldValue 'st').Cfg=$c
            (Get-FieldValue 'dev').Receiver=$rf
            (Get-FieldValue 'chkSensorLock').Checked=$true
            $null=$form.GetType().GetMethod('SetCfgControlsEnabled',[Reflection.BindingFlags]'Instance,NonPublic').Invoke($form,@($true))
            $null=$form.GetType().GetMethod('LoadR1',[Reflection.BindingFlags]'Instance,NonPublic').Invoke($form,@($c))
            $canEdit=(!$rf -or $schema -ge 562)
            if ((Get-FieldValue 'rPhase').Enabled -ne $canEdit -or (Get-FieldValue 'rRun').Enabled -ne ($canEdit -and $schema -gt 560)) {throw 'edit gate'}
            foreach($n in 'chkForceFps','chkSham','btnTiming','btnStudy'){
                if ((Get-FieldValue $n).Enabled){throw "legacy enabled $n"}
            }
            $legacy=($schema -ge 564)
            foreach($n in 'cboDownshift','cboSmoothFix','cboDead','cboHigh'){
                if ((Get-FieldValue $n).Enabled -ne $legacy){throw "legacy gate $n"}
            }
            if (!(Get-FieldValue 'rEnable').Checked -or !(Get-FieldValue 'rMeasure').Enabled){throw 'controls'}
            if (!$form.GetType().GetMethod('MatchesR1',[Reflection.BindingFlags]'Instance,NonPublic').Invoke($form,@($c))){throw 'readback'}
        }
    }
    $ref=$cfg::R1ReferenceFromPage8([int[]]@(0x015a1400,3,524,129,2,3,4,5,90,(0x17 -shl 24),99,0x03A4))
    if ($ref[1] -ne 524 -or $ref[3] -ne 524 -or $ref[5] -ne (0x17 -shl 24) -or $ref[8] -ne 129) {throw 'W240 page8 reference mapping'}
    (Get-PrivateField 'loading').SetValue($form,$false)
    (Get-FieldValue 'rEnable').Checked=$false
    if((Get-FieldValue 'chkSensorLock').Checked -or !(Get-FieldValue 'btnApply').Enabled){throw 'disable'}
    (Get-FieldValue 'rEnable').Checked=$true
    (Get-FieldValue 'cboPolling').SelectedIndex=1
    if((Get-FieldValue 'rEnable').Enabled -or (Get-FieldValue 'rEnable').Checked){throw '4k'}
    if((Get-FieldValue 'dev').IsOpen){throw 'unexpected HID'}
    'PASS twelve R1 UI cases (schema 560-565 wired/wireless), toggle, apply and polling guard'
} finally {$form.Dispose()}
