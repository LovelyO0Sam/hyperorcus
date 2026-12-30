$ErrorActionPreference='Stop'
./build.ps1
foreach($script in 'verify85','rfstats85','dual','directions','usb35','full85'){
 python -u "$script.py" *> "$script.log"
 if($LASTEXITCODE){Get-Content "$script.log" -Tail 10;throw $script}
}
Push-Location ../..
try {python -m unittest discover *> research/W85-R35-BIDI-LAB/unittest.log; if($LASTEXITCODE){throw 'unit'}} finally {Pop-Location}
./extra.ps1
