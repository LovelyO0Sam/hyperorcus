$ErrorActionPreference='Stop'
./build.ps1
foreach($script in 'verify82','fastproof','verify32','regression32','full82'){
 python -u "$script.py" *> "$script.log"
 if($LASTEXITCODE){Get-Content "$script.log" -Tail 10;throw $script}
}
Push-Location ../..
try {python -m unittest discover *> research/W82-R32-GAP-LAB/unittest.log; if($LASTEXITCODE){throw 'unit'}} finally {Pop-Location}
./extra.ps1
