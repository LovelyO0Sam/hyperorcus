"""Feed requests from the built Windows EXE into R45 and decode the actual Thumb replies."""
from pathlib import Path
import os, subprocess, sys, json, base64
here=Path(__file__).resolve().parent
rx=here.parent/'research/W225-LAB/rx'
sys.path.insert(0,str(rx))
from test45 import device,generate,FIVE,FIX,ZERO,r

def ps(body,**env):
    header=r"""
$ErrorActionPreference='Stop'
$asm=[Reflection.Assembly]::LoadFile((Resolve-Path .\OrcusH20Config.exe).Path)
$type=$asm.GetType('OrcusH20Config.RadioPair')
"""
    if '--w283' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W283.exe')
    elif '--w282' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W282.exe')
    elif '--w281' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W281.exe')
    elif '--w280' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W280.exe')
    elif '--w279' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W279.exe')
    elif '--w278' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W278.exe')
    elif '--w277' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W277.exe')
    elif '--w276' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W276.exe')
    elif '--w274' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W274.exe')
    elif '--w273' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W273.exe')
    elif '--w272' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W272.exe')
    elif '--w271' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W271.exe')
    elif '--w270' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W270.exe')
    elif '--w269' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W269.exe')
    elif '--w266' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W266.exe')
    elif '--w264' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W264.exe')
    elif '--w263' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W263.exe')
    elif '--w258' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W258.exe')
    elif '--w257' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W257.exe')
    elif '--w256' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W256.exe')
    elif '--w248' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W248.exe')
    elif '--w247' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W247.exe')
    elif '--w246' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W246.exe')
    elif '--w245' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W245.exe')
    elif '--w244' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W244.exe')
    elif '--w243' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W243.exe')
    elif '--w242' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W242.exe')
    elif '--w241' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W241.exe')
    elif '--w240' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W240-1.24.exe')
    elif '--w239fix' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W239-1.23.exe')
    elif '--w239' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W239.exe')
    elif '--w238' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W238.exe')
    elif '--w237' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W237.exe')
    elif '--w233' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W233.exe')
    elif '--w232' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W232.exe')
    elif '--w231' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W231.exe')
    elif '--w230' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W230.exe')
    elif '--w229' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W229.exe')
    elif '--w228' in sys.argv:
        header=header.replace('OrcusH20Config.exe','OrcusH20Config-W228.exe')
    return subprocess.check_output(['powershell','-NoProfile','-Command',header+body],
        cwd=here,env=dict(os.environ,**env),text=True).splitlines()

packets=ps(r"""
$i=0
foreach ($data in @('','40,40,40,40,40','25,54,75,7,39','0,0,0,0,0')) {
    $argsList=[object[]]::new(2)
    if ($data) { $argsList[0]=[byte[]]($data.Split(',')) }
    $argsList[1]=[int](1234567+$i++)
    [Convert]::ToBase64String($type.GetMethod('Request').Invoke($null,$argsList))
}
""")
assert len(packets)==4
vectors=[]
with device() as m:
    for encoded,slots in zip(packets,(None,FIX,FIVE,ZERO),strict=True):
        q=base64.b64decode(encoded)
        assert len(q)==65 and q[0:4]==bytes(4)
        active=generate(m)
        m.uc.mem_write(r.PACK,b'\xa0'+q[2:])
        m.run(r.HOST)
        reply=bytes(m.uc.mem_read(r.PACK,64))
        assert reply[0]==160 and reply[24]==0
        for status in (2,160,161):
            a=bytes([0,status])+reply[1:]
            vectors.append([encoded,base64.b64encode(a).decode(),
                            (slots or ZERO).hex(),active.hex()])
        if slots and slots!=ZERO:assert generate(m)==slots

ps(r"""
foreach($v in (ConvertFrom-Json $env:VECTORS)) {
    $arg=[object[]]::new(2)
    $arg[0]=[Convert]::FromBase64String($v[0])
    $arg[1]=[Convert]::FromBase64String($v[1])
    $decode=$type.GetMethod('Decode')
    $result=$decode.Invoke($null,$arg)
    if (!$result) { throw 'missing response' }
    if ([BitConverter]::ToString($result.Saved).Replace('-','') -ne $v[2]) { throw 'saved mismatch' }
    if ([BitConverter]::ToString($result.Active).Replace('-','') -ne $v[3]) { throw 'active mismatch' }
    if (($result.Anchors -join ',') -ne '2,30') { throw 'search pair mismatch' }
    foreach($i in 3,4,6,7,9,12,27,28) {
        $arg[1][$i]=$arg[1][$i] -bxor 1
        if ($decode.Invoke($null,$arg)) {throw 'stale or malformed reply accepted'}
        $arg[1][$i]=$arg[1][$i] -bxor 1
    }
}
""",VECTORS=json.dumps(vectors))
print('PASS built EXE -> R45 -> EXE, query/fixed/five/reset, 12 replies and 96 malformed frames')

# These paths must never open a real HID device.
ps(r"""
$device=[Activator]::CreateInstance($asm.GetType('OrcusH20Config.OrcusDevice'))
$blocked=$false
try { $null=$device.ReadSensorCfg() }
catch { $blocked=$_.Exception.GetBaseException().GetType().Name -eq 'DeviceError' }
if (!$blocked) { throw 'unavailable HID treated as stock firmware' }
$form=[Activator]::CreateInstance($asm.GetType('OrcusH20Config.DriverForm'),[object[]]@('demo'))
try {
    foreach($name in 'btnReload','btnFactory','btnApply') {
        if ($form.GetType().GetField($name,'Instance,NonPublic').GetValue($form).Enabled) {
            throw "demo allowed $name"
        }
    }
    function Get-DemoField($name) { $form.GetType().GetField($name,'Instance,NonPublic').GetValue($form) }
    if ((Get-DemoField 'chkSham').Text -notmatch 'C 组') { throw 'demo did not expose the W230 C control' }
    $form.SelectTab(1)
    (Get-DemoField 'cboPolling').SelectedIndex=1
    if ((Get-DemoField 'chkSensorLock').Enabled) { throw 'lock allowed at 4k' }
    $motion=(Get-DemoField 'chkMotion').Checked
    $button=Get-DemoField 'btnTiming'
    $null=$button.GetType().GetMethod('OnClick',[Reflection.BindingFlags]'Instance,NonPublic').Invoke($button,@([EventArgs]::Empty))
    if ((Get-DemoField 'cboPolling').SelectedIndex -ne 0 -or !(Get-DemoField 'chkSensorLock').Checked -or
        !(Get-DemoField 'chkForceFps').Checked -or (Get-DemoField 'cboFps').SelectedIndex -ne 0 -or
        (Get-DemoField 'chkMotion').Checked -ne $motion -or (Get-DemoField 'btnApply').Enabled) { throw 'preset failed' }
    $form.SelectTab(3)
    $form.SelectTab(0)
    if ($form.GetType().GetField('dev','Instance,NonPublic').GetValue($form).IsOpen) { throw 'demo opened HID' }
} finally { $form.Dispose() }
""")
print('PASS unavailable HID, offline demo, 4K guard and W227 timing preset')

if any(x in sys.argv for x in ('--w228','--w229','--w230','--w231','--w232','--w233','--w237','--w238','--w239','--w239fix','--w240','--w241','--w242','--w243','--w244','--w245','--w246','--w247','--w248')):
    # Relayed page-8 SET must declare 16 bytes; wired/GET keep 8. The W228
    # legacy EXE predates this framing and has no DiagRequest method.
    ps(r"""
    $method=$asm.GetType('OrcusH20Config.OrcusDevice').GetMethod('DiagRequest')
    $payload=[byte[]]@(0x26,0x28)
    $wire=$method.Invoke($null,@(0,8,$true,$payload,0x12345678,$false))
    $radio=$method.Invoke($null,@(2,8,$true,$payload,0x12345678,$true))
    $get=$method.Invoke($null,@(2,8,$false,$null,0x12345678,$false))
    if ($wire.Length -ne 65 -or $wire[4] -ne 8 -or $wire[15] -ne 0x26 -or $wire[16] -ne 0x28 -or $wire[3] -ne 0) { throw 'wired diag frame' }
    if ($radio.Length -ne 65 -or $radio[4] -ne 16 -or $radio[3] -ne 2 -or $radio[15] -ne 0x26 -or $radio[16] -ne 0x28) { throw 'wireless diag frame' }
    if ($get[4] -ne 8 -or $get[3] -ne 2 -or $get[5] -ne 1 -or $get[6] -ne 0x96) { throw 'wireless GET frame' }
    """)
    print('PASS compiled W229/W230 diagnostic framing: wired/GET length 8, relayed SET length 16')


# Exercise the released analyzer, including the two predicted cadence signatures.
scan=ps(r"""
$analyze=$asm.GetType('OrcusH20Config.PulseStudy').GetMethod('Analyze')
foreach($period in 1,3,4,8) {
    $n=96*30
    $t=[long[]]::new($n)
    $v=[double[]]::new($n)
    for($i=0;$i -lt $n;$i++) {
        $t[$i]=$i*125
        $v[$i]=16
        if ($period -gt 1 -and ($i % $period) -eq 0) { $v[$i]=32 }
    }
    $a=$analyze.Invoke($null,@($t,$v,$n,1000000L))
    if ($period -eq 1 -and ($a[2] -ne 0 -or $a[3] -ne 0 -or $a[4] -ne 0)) { throw 'constant speed' }
    if ($period -eq 3 -and ($a[3] -ne 0.75 -or $a[4] -ne 0)) {throw 'three-beat'}
    if ($period -eq 4 -and ($a[4] -ne 0.8 -or $a[3] -ne 0)) {throw 'four-beat'}
    if ($a[1] -ne 30) { throw 'window count' }
    if ($period -eq 1 -and ($a[5] -ne 0 -or $a[7] -ne 0)) {throw 'flat spectrum'}
    if ($period -eq 3 -and ($a[6] -ne 32 -or [Math]::Abs($a[5]-0.5) -gt 1e-8)) {throw 'bin 32'}
    if ($period -eq 4 -and ($a[8] -ne 24 -or [Math]::Abs($a[7]-0.4) -gt 1e-8)) {throw 'bin 24'}
    $t[33]+=800
    if ($analyze.Invoke($null,@($t,$v,$n,1000000L))[1] -ne 29) {throw 'gap'}
    if ($analyze.Invoke($null,@($t,[double[]]::new($n),$n,1000000L))[1] -ne 0) {throw 'stationary'}
}
foreach ($k in 31,25) {
    for($i=0;$i -lt $n;$i++) {
        $t[$i]=$i*125
        $v[$i]=16*(1+[math]::Floor(($i+1)*$k/96)-[math]::Floor($i*$k/96))
    }
    $a=$analyze.Invoke($null,@($t,$v,$n,1000000L))
    $j=if($k -eq 31){5}else{7}
    if ($a[1] -ne 30 -or $a[$j+1] -ne $k -or $a[$j] -lt 0.35 -or $a[(($j+1)/2)] -gt 0.05) {throw 'detuned beat'}
    Write-Output "k=$k fold=$($a[(($j+1)/2)]) band=$($a[$j])"
}
""")
print('PASS W228 compiled displacement analyzer, steady, cadence, gaps and idle')

print(*scan,sep='\n')


if '--w231' in sys.argv:
    # Use the compiled driver's packet and decoder on a real emulated IRQ run.
    request=ps(r"""
    $method=$asm.GetType('OrcusH20Config.OrcusDevice').GetMethod('DiagRequest')
    [Convert]::ToBase64String($method.Invoke($null,@(0,11,$true,$null,0x12345679,$false)))
    """)[0]
    sys.path.insert(0,str(rx.parent))
    import test231 as w
    b,im=w.recipe231.build()
    with w.Arm(im,layout=w.S.LAYOUT) as m:
        w.init_hw(m)
        assert w.call(m,w.setpkt(0x7f5a))[0]==160
        assert w.call(m,base64.b64decode(request)[1:])[0]==160
        phase=w.frame(m,b,full=True)
        previous=70
        for j in range(16384):
            # Each cycle one completion at 71 us. A read consumes all ready frames.
            frames=1+int(phase>=71)-int(previous>=71)
            previous,phase=phase,w.frame(m,b,-12*frames,full=j<384)
            if m.byte(w.HW+64)==4: break
        reply=w.call(m,w.getpkt(4))
        assert reply[14:16]==b'\x2b\x02' and phase==70
    ps(r"""
    $bytes=[Convert]::FromBase64String($env:PAGE)
    $p=[int[]]::new(12)
    [Buffer]::BlockCopy($bytes,16,$p,0,48)
    $decode=$asm.GetType('OrcusH20Config.PulseStudy').GetMethod('BoundaryResult')
    $args1=[object[]]::new(1)
    $args1[0]=$p
    $v=$decode.Invoke($null,$args1)
    if ($v[0] -ne 4 -or $v[9] -ne 62 -or $v[7] -ne 70 -or $v[13] -ne 1536) {throw "telemetry mismatch $v"}
    foreach ($i in 2,8,9) {
        $saved=$p[$i]
        $p[$i]=1
        $rejected=$false
        try { $decode.Invoke($null,$args1) } catch { $rejected=$true }
        if (!$rejected) { throw 'bad telemetry accepted' }
        $p[$i]=$saved
    }
    """,PAGE=base64.b64encode(reply).decode())
    print('PASS W231 compiled EXE -> Thumb IRQ -> EXE, 71 us synthetic completion, 62 confirmed holds')

if '--w232' in sys.argv:
    request=ps(r"""
    $method=$asm.GetType('OrcusH20Config.OrcusDevice').GetMethod('DiagRequest')
    [Convert]::ToBase64String($method.Invoke($null,@(0,11,$true,$null,0x12345679,$false)))
    """)[0]
    sys.path.insert(0,str(rx.parent))
    import test232 as w
    b,im=w.recipe232.build()
    reply=w.run_probe(b,im,'linked',base64.b64decode(request)[1:])
    ps(r"""
    $bytes=[Convert]::FromBase64String($env:PAGE)
    $p=[int[]]::new(12)
    [Buffer]::BlockCopy($bytes,16,$p,0,48)
    $decode=$asm.GetType('OrcusH20Config.PulseStudy').GetMethod('TransitionResult')
    $args1=[object[]]::new(1)
    $args1[0]=$p
    $v=$decode.Invoke($null,$args1)
    if (($v -join ',') -ne '4,0,2048,0,0,24528,0,49152,24576') {throw "telemetry mismatch $v"}
    foreach ($i in 2,3,5,8,9) {
        $saved=$p[$i]
        $p[$i]=1
        $rejected=$false
        try { $decode.Invoke($null,$args1) } catch { $rejected=$true }
        if (!$rejected) { throw 'bad telemetry accepted' }
        $p[$i]=$saved
    }
    """,PAGE=base64.b64encode(reply).decode())
    print('PASS W232 EXE -> Thumb -> EXE transitions and invalid telemetry')

if '--w233' in sys.argv:
    request=ps(r"""
    $method=$asm.GetType('OrcusH20Config.OrcusDevice').GetMethod('DiagRequest')
    [Convert]::ToBase64String($method.Invoke($null,@(0,11,$true,[byte[]]@(3),0x12345679,$false)))
    """)[0]
    sys.path.insert(0,str(rx.parent))
    import test233 as w
    b,im=w.recipe233.build()
    reply=w.run_probe(b,im,'linked',base64.b64decode(request)[1:],selector=3)
    ps(r"""
    $bytes=[Convert]::FromBase64String($env:PAGE)
    $p=[int[]]::new(12)
    [Buffer]::BlockCopy($bytes,16,$p,0,48)
    $decode=$asm.GetType('OrcusH20Config.PulseStudy').GetMethod('PairedResult')
    $args1=[object[]]::new(2)
    $args1[0]=$p
    $args1[1]=2
    $rejected=$false
    try { $decode.Invoke($null,$args1) } catch { $rejected=$true }
    if (!$rejected) { throw 'wrong phase accepted' }
    $args1[1]=3
    $v=$decode.Invoke($null,$args1)
    if (($v -join ',') -ne '4,0,2048,0,0,24528,0,49152,24576') {throw "telemetry mismatch $v"}
    foreach ($i in 2,3,5,8,9) {
        $saved=$p[$i]
        $p[$i]=1
        $rejected=$false
        try { $decode.Invoke($null,$args1) } catch { $rejected=$true }
        if (!$rejected) { throw 'bad telemetry accepted' }
        $p[$i]=$saved
    }
    """,PAGE=base64.b64encode(reply).decode())
    print('PASS W233 EXE -> Thumb -> EXE transitions and invalid telemetry')
