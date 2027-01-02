    $files = Get-ChildItem release -File | Where-Object { $_.Name -like '*-ZERO-beta2.exe' -or $_.Name -in @('OrcusZero.exe','installers.json','刷写说明.md','SuperLamzu-LICENSE.txt','SuperLamzu-NOTICE.md') }
    Compress-Archive -LiteralPath $files.FullName -DestinationPath release\OrcusZero-beta2.zip -Force
