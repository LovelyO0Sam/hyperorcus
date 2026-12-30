$ErrorActionPreference='Stop'
./build.ps1
foreach($script in 'verify83','fastproof','verify33','regression33','full83'){
 python -u "$script.py" *> "$script.log"
 if($LASTEXITCODE){Get-Content "$script.log" -Tail 10;throw $script}
}
Push-Location ../..
try {python -m unittest discover *> research/W83-R33-EPOCH-LAB/unittest.log; if($LASTEXITCODE){throw 'unit'}} finally {Pop-Location}
./extra.ps1
