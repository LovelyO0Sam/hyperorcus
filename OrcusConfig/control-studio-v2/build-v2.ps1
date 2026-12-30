param([switch]$Tests)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
Push-Location -LiteralPath $root
try{
    $csc=Join-Path $env:windir 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
    $release='release\ORCUS-CTRL-STUDIO-V2'
    $test='control-studio-v2\test-output'
    [IO.Directory]::CreateDirectory((Join-Path $root $release))|Out-Null
    [IO.Directory]::CreateDirectory((Join-Path $root $test))|Out-Null
    $common=@('/nologo','/optimize+','/platform:x64','/r:System.Drawing.dll','/r:System.Windows.Forms.dll','/win32icon:..\ViperConfig4\app.ico')
    $source=@('..\ViperConfig4\UiTheme.cs','..\ViperConfig4\UiControls.cs','Orcus.cs','Advanced.cs','Timings.cs','WiredProtocol.cs','control-studio-v2\StudioMain.cs','control-studio-v2\StudioShell.cs','control-studio-v2\StudioTiming.cs','control-studio-v2\NativeProtocol.cs','control-studio-v2\NativePage.cs','Tuning.cs','WiredPage.cs','FinePage.cs')
    if($Tests){
        & $csc @common '/define:EMULATE' '/target:exe' '/main:GuiCheck' "/out:$test\DraftCheck.exe" @source 'GuiRegression.cs'
        if($LASTEXITCODE){throw 'Draft check build failed'}
        & $csc @common '/define:EMULATE' '/target:exe' '/main:OrcusConfig.StudioCheck' "/out:$test\StudioCheck.exe" @source 'control-studio-v2\StudioCheck.cs'
        if($LASTEXITCODE){throw 'Studio check build failed'}
        & $csc @common '/define:EMULATE' '/target:exe' '/main:OrcusConfig.NativeCheck' "/out:$test\NativeCheck.exe" @source 'control-studio-v2\NativeCheck.cs'
        if($LASTEXITCODE){throw 'Native check build failed'}
        & "$test\DraftCheck.exe";if($LASTEXITCODE){throw 'Draft test failed'}
        & "$test\StudioCheck.exe";if($LASTEXITCODE){throw 'Studio test failed'}
        & "$test\NativeCheck.exe";if($LASTEXITCODE){throw 'Native test failed'}
    }
    & $csc @common '/target:winexe' "/out:$release\OrcusCtrlStudioV2.exe" @source
    if($LASTEXITCODE){throw 'GUI build failed'}
    $preview=Join-Path $release 'preview'
    [IO.Directory]::CreateDirectory((Join-Path $root $preview))|Out-Null
    $p=Start-Process -FilePath (Resolve-Path "$release\OrcusCtrlStudioV2.exe").Path -WorkingDirectory (Resolve-Path $preview).Path -ArgumentList '--preview-offline' -WindowStyle Hidden -Wait -PassThru
    if($p.ExitCode -ne 0){throw 'Offline entry point preview failed'}
    if((Get-ChildItem $preview -Filter 'studio-page-*.png' -File).Count -ne 14){throw 'Expected 14 offline pages'}
    Get-FileHash "$release\OrcusCtrlStudioV2.exe"|select -Expand Hash
}finally{Pop-Location}
