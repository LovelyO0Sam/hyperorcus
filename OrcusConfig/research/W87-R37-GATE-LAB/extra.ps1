python gap.py
if($LASTEXITCODE){throw 'gap'}
python test_optical.py > optical.log
if($LASTEXITCODE){throw 'optical'}
foreach($lab in 'FLASH-MOTION-LAB','DEEPSEEK-FRAME-LAB'){
 Push-Location "../$lab"
 try {python -B -m unittest discover *> "$PSScriptRoot/$lab.log";if($LASTEXITCODE){throw $lab}} finally {Pop-Location}
}
python epochs.py
if($LASTEXITCODE){throw 'epochs'}
foreach($script in 'profiles','test_discriminator'){
 python "$script.py" *> "$script.log"
 if($LASTEXITCODE){throw $script}
}
python latch.py
if($LASTEXITCODE){throw 'latch'}
python guards.py
if($LASTEXITCODE){throw 'guards'}
foreach($script in 'cost','drift','test_raw_stream','raw_audit','test_raw_packets','reacquire','spi_cost','test_gate_tin','puresync_compare'){
 python "$script.py" *> "$script.log"
 if($LASTEXITCODE){throw $script}
}
