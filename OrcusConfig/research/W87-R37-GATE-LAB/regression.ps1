$ErrorActionPreference='Stop'
./build.ps1
foreach($script in 'verify87','rfstats87','dual','directions','usb37','full87'){
 python -u "$script.py" *> "$script.log"
 if($LASTEXITCODE){Get-Content "$script.log" -Tail 10;throw $script}
}
Push-Location ../..
try {python -m unittest discover *> research/W87-R37-GATE-LAB/unittest.log; if($LASTEXITCODE){throw 'unit'}} finally {Pop-Location}
./extra.ps1

