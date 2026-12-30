$ErrorActionPreference='Stop'
./build.ps1
foreach($script in 'verify84','rfstats84','dual','usb34','full84'){
 python -u "$script.py" *> "$script.log"
 if($LASTEXITCODE){Get-Content "$script.log" -Tail 10;throw $script}
}
Push-Location ../..
try {python -m unittest discover *> research/W84-R34-DUAL-LAB/unittest.log; if($LASTEXITCODE){throw 'unit'}} finally {Pop-Location}
./extra.ps1
