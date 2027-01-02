param([switch]$Packets,[switch]$TimingPackets)
$ErrorActionPreference='Stop'
$asm=[Reflection.Assembly]::LoadFile((Resolve-Path .\OrcusH20Config-1.188.exe).Path)
$form=[Activator]::CreateInstance($asm.GetType('OrcusH20Config.DriverForm'),[object[]]@('demo'))
function Get-PrivateField($name){$form.GetType().GetField($name,[Reflection.BindingFlags]'Instance,NonPublic')}
function Get-FieldValue($name){(Get-PrivateField $name).GetValue($form)}
try {
    $deviceType=$asm.GetType('OrcusH20Config.OrcusDevice')
    foreach ($v in 0,1,2,255) {
        $decoded=-1
        try { $decoded=$deviceType::DecodeFlag([byte[]]@(1,$v)) } catch [IO.InvalidDataException] {}
        if (($v -lt 2 -and $decoded -ne $v) -or ($v -gt 1 -and $decoded -ne -1)) {throw 'bad flag'}
    }
    $ui=$form.GetType()
    if ($ui::DeadlineSkips(-65536,131072) -ne 3) { throw '16-bit deadline wrap' }
    $raw=$asm.GetType('OrcusH20Config.PulseStudy+MotionRate')
    $removed=$raw.GetMethod('Removed',[Reflection.BindingFlags]'NonPublic,Static')
    foreach ($row in @(@(1,7,0),@(2,7,1),@(2,8,0))) {
        if ($removed.Invoke($null,@([IntPtr]$row[0],[IntPtr]$row[1],[IntPtr]7)) -ne [bool]$row[2]) {throw 'raw input arrival/removal'}
    }
    $a=[int[]]@(3,-16,-16,-16,0,0,0,0,0,0,0,-1)
    $b=[int[]]@(3,15984,15984,15984,1,0,0,0,0,0,0,131076)
    $t=$ui::DeliverySummary($a,$b,2,$true)
    if ($t -notmatch '8000' -or $t -notmatch ' 5 ' -or $t -notmatch ' 3 ') { throw 'delivery wrap' }
    $b[2]+=2
    $b[3]+=10
    $null=$ui::DeliverySummary($a,$b,2,$true)
    $b[2]++
    try { $null=$ui::DeliverySummary($a,$b,2,$true);throw 'impossible decode depth' } catch [IO.IOException] {}
    $b[2]-=3
    $b[3]-=10
    $b[0]=0
    try { $null=$ui::DeliverySummary($a,$b,2,$false);throw 'undetected reset' } catch [IO.IOException] {}
    $filter=$raw.GetMethod('RelativeMotion',[Reflection.BindingFlags]'NonPublic,Static')
    $mem=[Runtime.InteropServices.Marshal]::AllocHGlobal(64)
    try {
        [Runtime.InteropServices.Marshal]::Copy((New-Object byte[] 64),0,$mem,64)
        [Runtime.InteropServices.Marshal]::WriteIntPtr($mem,8,[IntPtr]7)
        foreach ($case in @(@(7,48,0,0,0,0),@(7,48,0,1,0,1),@(7,48,0,0,-1,1),@(8,48,0,0,1,0),@(7,47,0,1,1,0),@(7,48,1,1,1,0))) {
            [Runtime.InteropServices.Marshal]::WriteInt16($mem,24,[int16]$case[2])
            [Runtime.InteropServices.Marshal]::WriteInt32($mem,36,[int]$case[3])
            [Runtime.InteropServices.Marshal]::WriteInt32($mem,40,[int]$case[4])
            $result=$filter.Invoke($null,@($mem,[uint32]$case[1],[IntPtr]$case[0]))
            if ($result -ne [bool]$case[5]) {throw 'wrong host movement classification'}
        }
    } finally {[Runtime.InteropServices.Marshal]::FreeHGlobal($mem)}
    foreach ($target in 0,20,124) {
        foreach ($errorUs in -62..62) {
            if ($ui::EndError((125+$target+$errorUs)%125,$target) -ne $errorUs) {throw 'phase wrap'}
        }
    }
    $form.SelectTab(4)
    $cfg=$asm.GetType('OrcusH20Config.SensorCfg')
    (Get-PrivateField 'canWrite').SetValue($form,$true)
    (Get-PrivateField 'preview').SetValue($form,$false)
    (Get-PrivateField 'loading').SetValue($form,$true)
    foreach($schema in 560,561,562,563,564,565,566,567,568,569,570,571,572,573,574,575,576,577,578,579,580,581,582,583,584,585,586,587,588,589,590,591,592,593,594,595,596,597,598,599,600,601,602,603,604,605,606,607,608,609,610,611,612,613,614,615,616){
        foreach($rf in $false,$true) {
            $c=$cfg::ParseR1($schema,[int[]]@(0x015a1400,3,0,0,0,0,0,0,0,0,0,0))
            (Get-FieldValue 'st').Cfg=$c
            (Get-FieldValue 'dev').Receiver=$rf
            (Get-FieldValue 'chkSensorLock').Checked=$true
            $null=$form.GetType().GetMethod('SetCfgControlsEnabled',[Reflection.BindingFlags]'Instance,NonPublic').Invoke($form,@($true))
            $null=$form.GetType().GetMethod('LoadR1',[Reflection.BindingFlags]'Instance,NonPublic').Invoke($form,@($c))
            if ((Get-FieldValue 'rGate').Enabled -ne ($schema -ge 568)) {throw 'gate availability'}
            if ((Get-FieldValue 'rAdaptive').Enabled -ne ($schema -ge 569 -and !($schema -ge 595 -and $schema -le 613))) {throw 'adaptive gate'}
            if ((Get-FieldValue 'rRestoreAxis').Enabled -ne ($schema -ge 577)) {throw 'axis recovery gate'}
            if ((Get-FieldValue 'rPreset').Enabled -ne ($schema -ge 577)) {throw 'preset gate'}
            if ((Get-FieldValue 'rProbe').Enabled -ne ($schema -ge 577)) {throw 'probe gate'}
            if ($schema -eq 576) {
                (Get-FieldValue 'rAdaptive').Checked=$true
                if ($c.R1Name -ne 'W252' -or !(Get-FieldValue 'rRunTitle').Text.Contains('(拍)')) {throw 'old frame marker mode'}
                (Get-FieldValue 'rGate').Checked=$false
            }
            if ($schema -ge 577) {
                (Get-FieldValue 'rAdaptive').Checked=$true
                if ($c.R1Name -ne ("W"+($schema-(if ($schema -ge 600) {323} else {324}))) -or !(Get-FieldValue 'rNote').Text.Contains('帧标记')) {throw 'edge mode'}
                (Get-FieldValue 'rGain').Value=2
                if (!(Get-FieldValue 'rRunTitle').Text.Contains('净偏差门槛 (分)')) {throw 'edge threshold'}
                (Get-FieldValue 'rGain').Value=1
                if (!(Get-FieldValue 'rGate').Checked) {throw 'gate dependency'}
                (Get-FieldValue 'rGate').Checked=$true
                $device=$asm.GetType('OrcusH20Config.OrcusDevice')
                $payload=$form.GetType().GetMethod('R1Payload',[Reflection.BindingFlags]'Instance,NonPublic')
                $load=$form.GetType().GetMethod('LoadR1',[Reflection.BindingFlags]'Instance,NonPublic')
                foreach($level in 0..4) {
                    (Get-FieldValue 'rGain').Value=$level
                    foreach($ix in 0..30) {
                        (Get-FieldValue 'rRun').SelectedIndex=$ix
                        $bytes=$payload.Invoke($form,@())
                        $want=if ($ix -eq 4) {0} else {8*($ix+1)}
                        if ($TimingPackets -and $schema -eq 616) {
                            [Convert]::ToBase64String($device::DiagRequest(2*[int]$rf,8,$true,$bytes,1,$rf))
                        }
                        if ($bytes[2] -ne ($want+$level)) { throw 'gain/threshold encoding' }
                    }
                }
                (Get-FieldValue 'rGain').Value=1
                (Get-FieldValue 'rRun').SelectedIndex=4
                foreach($ds in 0..2){foreach($smooth in 0..1){foreach($dead in 0..2){foreach($high in 0..4){
                    (Get-FieldValue 'cboDownshift').SelectedIndex=$ds
                    (Get-FieldValue 'cboSmoothFix').SelectedIndex=$smooth
                    (Get-FieldValue 'cboDead').SelectedIndex=$dead
                    (Get-FieldValue 'cboHigh').SelectedIndex=$high
                    $p=$payload.Invoke($form,@())
                    $word=4*$ds+32*$smooth+64*$dead+256*$high
                    $wantPeriod=if ($schema -ge 595 -and $schema -le 613) {90} else {218}
                    if ($p[0] -ne 148 -or $p[1] -ne $wantPeriod -or $p.Length -ne 5 -or $p[3]+256*$p[4] -ne $word) {throw 'packing'}
                    $back=$cfg::ParseR1($schema,[int[]]@(0x01da9400,3,0,0,0,0,0,0,0,0,0,$word))
                    $load.Invoke($form,@($back))
                    if (($payload.Invoke($form,@()) -join ',') -ne ($p -join ',')) {throw 'UI readback'}
                    if ($Packets -and $schema -eq 616) {
                        foreach($mode in 0,1,2) {
                            (Get-FieldValue 'rGate').Checked=($mode -gt 0)
                            (Get-FieldValue 'rAdaptive').Checked=($mode -eq 2)
                            $data=$payload.Invoke($form,@())
                            [Convert]::ToBase64String($device::DiagRequest(2*[int]$rf,8,$true,$data,1,$rf))
                        }
                    }
                }}}}
                $load.Invoke($form,@($c))
                if ($payload.Invoke($form,@())[0] -ne 20) {throw 'gate cleared'}
                (Get-FieldValue 'rRun').SelectedIndex=30
                (Get-FieldValue 'rGain').Value=0
                if ((Get-FieldValue 'rRun').Enabled -or $payload.Invoke($form,@())[2] -ne 248) {throw 'fixed gain threshold'}
                (Get-FieldValue 'rGain').Value=4
                if (!(Get-FieldValue 'rRun').Enabled -or $payload.Invoke($form,@())[2] -ne 252) {throw 'restore threshold'}
                $load.Invoke($form,@($c))
                foreach($phase in 0,124){
                    (Get-FieldValue 'rPhase').Value=$phase
                    (Get-FieldValue 'rGate').Checked=$true
                    $p=$payload.Invoke($form,@())
                    if($p[0] -ne (128+$phase)) {throw 'gate phase'}
                    $back=$cfg::ParseR1($schema,[int[]]@((0x015a0000+256*$p[0]),3,0,0,0,0,0,0,0,0,0,0))
                    if(!$back.Gate -or $back.Phase -ne $phase -or $back.SameR1($c)) {throw 'gate readback'}
                }
                $load.Invoke($form,@($c))
            }
            $canEdit=(!$rf -or $schema -ge 562)
            if ((Get-FieldValue 'rPhase').Enabled -ne $canEdit -or (Get-FieldValue 'rRun').Enabled -ne ($canEdit -and $schema -gt 560 -and $schema -ne 566)) {throw 'edit gate'}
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
    $rate=[byte[]]@(1,$device::HzToCode(8000))
    if (!$device::ReadyForR1(1,[byte[]]@(1),$rate)) {throw '8k profile'}
    if ($device::ReadyForR1(1,[byte[]]@(2),$rate) -or
        $device::ReadyForR1(1,[byte[]]@(1),[byte[]]@(1,$device::HzToCode(4000))) -or
        $device::ReadyForR1(1,[byte[]]@(1),[byte[]]@(1))) {throw 'unsafe arm'}
    $ref=$cfg::R1ReferenceFromPage8([int[]]@(0x015a1400,3,524,129,2,3,4,5,90,(0x17 -shl 24),99,0x03A4))
    if ($ref[1] -ne 524 -or $ref[3] -ne 524 -or $ref[5] -ne (0x17 -shl 24) -or $ref[8] -ne 129) {throw 'W250 page8 reference mapping'}
    # W250: reply word 4 carries the live gate stall depth (HW+116).
    $cw=$cfg::ParseR1(574,[int[]]@(0x015a1400,3,0,0,0x102,0,0,0,0,0,0,0))
    if ($cw.WatchStreak -ne 0x102 -or $cw.R1Name -ne 'W250') {throw 'W250 watchdog parse'}
    $c12=$cfg::ParseR1(574,[int[]]@(0x015a1400,3,0,0,0,0,0,0,0,0,0,0))
    if ($c12.WatchStreak -ne 0) {throw 'W250 zero streak parse'}
    (Get-PrivateField 'loading').SetValue($form,$false)
    (Get-FieldValue 'rEnable').Checked=$false
    if((Get-FieldValue 'chkSensorLock').Checked -or !(Get-FieldValue 'btnApply').Enabled){throw 'disable'}
    (Get-FieldValue 'cboDownshift').SelectedIndex=2
    (Get-FieldValue 'cboHigh').SelectedIndex=3
    $form.GetType().GetMethod('FillR1Preset',[Reflection.BindingFlags]'Instance,NonPublic').Invoke($form,@([int]1))
    if (($payload.Invoke($form,@()) -join ',') -ne '148,219,26,8,3' -or (Get-FieldValue 'rEnable').Checked) {throw 'preset changed unrelated options'}
    (Get-FieldValue 'rEnable').Checked=$true
    (Get-FieldValue 'cboPolling').SelectedIndex=1
    if((Get-FieldValue 'rEnable').Enabled -or (Get-FieldValue 'rEnable').Checked -or (Get-FieldValue 'rPreset').Enabled){throw '4k'}
    if((Get-FieldValue 'dev').IsOpen){throw 'unexpected HID'}
    # W281: gate skip buckets; Period lead knob inherited from
    # W280; W276-W279 adaptive note carries the do-not-flash warning.
    $c280=$cfg::ParseR1(604,[int[]]@(0x015a1400,3,0,0,0,0,0,0,0,0,0,0))
    if ($c280.R1Name -ne 'W281') {throw 'W281 name'}
    (Get-FieldValue 'st').Cfg=$c280
    $load.Invoke($form,@($c280))
    (Get-FieldValue 'rGate').Checked=$true
    (Get-FieldValue 'rAdaptive').Checked=$false
    (Get-FieldValue 'rPeriod').Value=85
    if ($payload.Invoke($form,@())[1] -ne 85) {throw 'W281 gate lead payload'}
    if (!(Get-FieldValue 'rNote').Text.Contains('分桶')) {throw 'W281 gate bucket note'}
    $c279=$cfg::ParseR1(602,[int[]]@(0x01da9400,3,0,0,0,0,0,0,0,0,0,0))
    (Get-FieldValue 'st').Cfg=$c279
    $load.Invoke($form,@($c279))
    (Get-FieldValue 'rAdaptive').Checked=$true
    if (!(Get-FieldValue 'rNote').Text.Contains('不要刷')) {throw 'W279 adaptive warning'}
    # W282: idle-stream probe default off, bit4 payload/readback,
    # old schema rejects bit4; buckets/lead inherited.
    $c282=$cfg::ParseR1(605,[int[]]@(0x015a1400,3,0,0,0,0,0,0,0,0,0,0))
    if ($c282.R1Name -ne 'W282') {throw 'W282 name'}
    (Get-FieldValue 'st').Cfg=$c282
    $load.Invoke($form,@($c282))
    if (!(Get-FieldValue 'rIdle').Visible -or (Get-FieldValue 'rIdle').Checked) {throw 'W282 idle default off'}
    (Get-FieldValue 'rIdle').Checked=$true
    if ((($payload.Invoke($form,@())[3] -band 16) -eq 0)) {throw 'W282 idle payload bit4'}
    if (!(Get-FieldValue 'rNote').Text.Contains('空闲流探针')) {throw 'W282 idle note'}
    $c282b=$cfg::ParseR1(605,[int[]]@(0x015a1400,3,0,0,0,0,0,0,0,0,0,16))
    (Get-FieldValue 'st').Cfg=$c282b
    $load.Invoke($form,@($c282b))
    if (!(Get-FieldValue 'rIdle').Checked) {throw 'W282 idle readback'}
    $threw=$false
    try { $null=$cfg::PackR1Ex(604,20,91,1,0,16,0) } catch { $threw=$true }
    if (!$threw) {throw 'W281 must reject bit4'}
    $null=$cfg::PackR1Ex(605,20,91,1,0,16,0)
    # W285: idle probe shift is broken; checkbox disabled and
    # readback bit4 not honoured, warning note shown.
    $c285=$cfg::ParseR1(608,[int[]]@(0x015a1400,3,0,0,0,0,0,0,0,0,0,16))
    if ($c285.R1Name -ne 'W285') {throw 'W285 name'}
    (Get-FieldValue 'st').Cfg=$c285
    $load.Invoke($form,@($c285))
    if ((Get-FieldValue 'rIdle').Enabled -or (Get-FieldValue 'rIdle').Checked) {throw 'W285 idle must stay disabled'}
    if ((($payload.Invoke($form,@())[3] -band 16) -ne 0)) {throw 'W285 payload must clear bit4'}
    if (!(Get-FieldValue 'rNote').Text.Contains('不要开启')) {throw 'W285 idle warning note'}
    # W286: shift revert generation; idle probe available again.
    $c286=$cfg::ParseR1(609,[int[]]@(0x015a1400,3,0,0,0,0,0,0,0,0,0,0))
    if ($c286.R1Name -ne 'W286') {throw 'W286 name'}
    (Get-FieldValue 'st').Cfg=$c286
    $load.Invoke($form,@($c286))
    if (!(Get-FieldValue 'rIdle').Visible -or (Get-FieldValue 'rIdle').Checked) {throw 'W286 idle default off'}
    if (!(Get-FieldValue 'rNote').Text.Contains('分发页号提取错误')) {throw 'W286 dispatcher warning in continuous'}
    $c287=$cfg::ParseR1(610,[int[]]@(0x015a1400,3,0,0,0,0,0,0,0,0,0,0))
    if ($c287.R1Name -ne 'W287') {throw 'W287 name'}
    (Get-FieldValue 'st').Cfg=$c287
    $load.Invoke($form,@($c287))
    if (!(Get-FieldValue 'rNote').Text.Contains('分发页号提取错误')) {throw 'W287 dispatcher warning note'}
    $c288=$cfg::ParseR1(611,[int[]]@(0x015a1400,3,0,0,0,0,0,0,0,0,0,0))
    if ($c288.R1Name -ne 'W288') {throw 'W288 name'}
    (Get-FieldValue 'st').Cfg=$c288
    $load.Invoke($form,@($c288))
    if (!(Get-FieldValue 'rNote').Text.Contains('cbz')) {throw 'W288 adaptive fault warning in continuous'}
    $c289=$cfg::ParseR1(612,[int[]]@(0x015a1400,3,0,0,0,0,0,0,0,0,0,0))
    if ($c289.R1Name -ne 'W289') {throw 'W289 name'}
    (Get-FieldValue 'st').Cfg=$c289
    $load.Invoke($form,@($c289))
    if (!(Get-FieldValue 'rNote').Text.Contains('cbz 截断')) {throw 'W289 guard cbz warning note'}
    $c290=$cfg::ParseR1(613,[int[]]@(0x015a1400,3,0,0,0,0,0,0,0,0,0,0))
    if ($c290.R1Name -ne 'W290') {throw 'W290 name'}
    (Get-FieldValue 'st').Cfg=$c290
    $load.Invoke($form,@($c290))
    if (!(Get-FieldValue 'rNote').Text.Contains('edge pop')) {throw 'W290 edge pop warning note'}
    $c291=$cfg::ParseR1(614,[int[]]@(0x015a1400,3,0,0,0,0,0,0,0,0,0,0))
    if ($c291.R1Name -ne 'W291') {throw 'W291 name'}
    (Get-FieldValue 'st').Cfg=$c291
    $load.Invoke($form,@($c291))
    (Get-FieldValue 'rAdaptive').Checked=$true
    if (!(Get-FieldValue 'rNote').Text.Contains('pop 返回修复')) {throw 'W291 note'}
    $c292=$cfg::ParseR1(616,[int[]]@(0x015a1400,3,0,0,0,0,0,0,0,0,0,0))
    if ($c292.R1Name -ne 'W293') {throw 'W293 name'}
    (Get-FieldValue 'st').Cfg=$c292
    $load.Invoke($form,@($c292))
    (Get-FieldValue 'rAdaptive').Checked=$true
    if (!(Get-FieldValue 'rNote').Text.Contains('BUSY')) {throw 'W293 note'}
    if ($c292.SameR1($null) -ne $false) {throw 'SameR1 null guard'}
    # CFG179: legacy readback sanitize (downgrade bit4,
    # invalid bits, highDpi range) never throws on parse.
    $cSan=$cfg::ParseR1(604,[int[]]@(0x015a1400,3,0,0,0,0,0,0,0,0,0,0x09FF))
    if ($cSan.LegacyFlags -ne 0x20 -or $cSan.LegacyHighDpi -ne 0) {throw 'legacy sanitize W281'}
    $cSan2=$cfg::ParseR1(615,[int[]]@(0x015a1400,3,0,0,0,0,0,0,0,0,0,0x0410))
    if ($cSan2.LegacyFlags -ne 0x10 -or $cSan2.LegacyHighDpi -ne 4) {throw 'legacy valid untouched'}
    $dc=$asm.GetType('OrcusH20Config.DesiredConfig')
    $d=[Activator]::CreateInstance($dc,$true)
    $d.Schema=615
    if (!$d.FaultOccupied) {throw 'W292 FaultOccupied'}
    $d.Schema=616
    if ($d.FaultOccupied) {throw 'W293 FaultOccupied'}
    foreach ($sch in 597,598,599) { $d.Schema=$sch; if (!$d.FaultMerge) {throw 'W273-276 FaultMerge'} }
    $d.Schema=600
    if ($d.FaultMerge) {throw 'W277 FaultMerge'}
    if (!$Packets -and !$TimingPackets) { 'PASS R1 UI cases (schema 560-616 wired/wireless incl. W250 watchdog word), toggle, apply and polling guard and R1 parameter roundtrips' }
} finally {$form.Dispose()}
