python gap.py
if($LASTEXITCODE){throw 'gap'}
python test_optical.py > optical.log
if($LASTEXITCODE){throw 'optical'}
foreach($lab in 'FLASH-MOTION-LAB','DEEPSEEK-FRAME-LAB'){
 Push-Location "../$lab"
 try {python -B -m unittest discover *> "$PSScriptRoot/$lab.log";if($LASTEXITCODE){throw $lab}} finally {Pop-Location}
}
