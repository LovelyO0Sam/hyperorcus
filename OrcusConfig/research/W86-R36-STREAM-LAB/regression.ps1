$ErrorActionPreference='Stop'
./build.ps1
foreach($script in 'verify86','rfstats86','dual','directions','usb36','full86'){
 python -u "$script.py" *> "$script.log"
 if($LASTEXITCODE){Get-Content "$script.log" -Tail 10;throw $script}
}
Push-Location ../..
try {python -m unittest discover *> research/W86-R36-STREAM-LAB/unittest.log; if($LASTEXITCODE){throw 'unit'}} finally {Pop-Location}
./extra.ps1
