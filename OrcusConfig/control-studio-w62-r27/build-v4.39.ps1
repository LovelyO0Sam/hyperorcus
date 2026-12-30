
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
Push-Location -LiteralPath $root
try{
 $csc=Join-Path $env:windir 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
 $out='release\ORCUS-CTRL-STUDIO-W62-V4.39'
 $scratch='control-studio-w62-r27\test-output'
 if(Test-Path -LiteralPath $out){throw 'Release directory exists'}
 New-Item -ItemType Directory -Force -Path $scratch|Out-Null
 $source=@('control-studio-w62-r27\Panel29.cs','research\W62-MOTION-SNAPSHOT-LAB\Control.cs','control-studio-v3\OrcusTransport.cs','research\W62-MOTION-SNAPSHOT-LAB\NativeProtocol.cs','Advanced.cs','Timings.cs','WiredProtocol.cs')
 $common=@('/nologo','/optimize+','/platform:x64','/r:System.Drawing.dll','/r:System.Windows.Forms.dll','/win32icon:..\ViperConfig4\app.ico')
 $mock=Get-Content -LiteralPath 'control-studio-v3\NativeCheck.cs' -Raw -Encoding UTF8
 $mock=$mock.Substring(0,$mock.IndexOf('internal static class NativeCheck{'))+[Environment]::NewLine+'}'
 Set-Content -LiteralPath "$scratch\NativeMockDevice.cs" -Value $mock -Encoding UTF8
 & $csc @common '/define:EMULATE' '/target:exe' '/main:OrcusConfig.PanelCheck' "/out:$scratch\PanelCheck.exe" @source "$scratch\NativeMockDevice.cs" 'control-studio-w62-r27\PanelCheck.cs'
 if($LASTEXITCODE){throw 'Mock compile failed'}
 & "$scratch\PanelCheck.exe" | Tee-Object -FilePath "$scratch\test-results.txt"
 if($LASTEXITCODE){throw 'Mock tests failed'}
 & $csc @common '/target:winexe' '/main:OrcusConfig.Panel29' "/out:$scratch\OrcusCtrlStudioW62.exe" @source
 if($LASTEXITCODE){throw 'GUI compile failed'}
 $preview=Join-Path $scratch 'preview'
 New-Item -ItemType Directory -Force -Path $preview|Out-Null
 $p=Start-Process -FilePath (Resolve-Path "$scratch\OrcusCtrlStudioW62.exe").Path -WorkingDirectory (Resolve-Path $preview).Path -ArgumentList '--preview-offline' -WindowStyle Hidden -Wait -PassThru
 if($p.ExitCode -ne 0){throw 'Offline preview failed'}
 if((Get-ChildItem -LiteralPath $preview -Filter 'studio-page-*.png' -File).Count -ne 3){throw 'Expected 3 offline screens'}
 New-Item -ItemType Directory -Path $out|Out-Null
 Copy-Item -LiteralPath "$scratch\OrcusCtrlStudioW62.exe" -Destination $out
 Copy-Item -LiteralPath "$scratch\test-results.txt" -Destination $out
 Copy-Item -LiteralPath $preview -Destination $out -Recurse
 Get-FileHash -LiteralPath "$out\OrcusCtrlStudioW62.exe" |Select-Object -ExpandProperty Hash
}finally{Pop-Location}



