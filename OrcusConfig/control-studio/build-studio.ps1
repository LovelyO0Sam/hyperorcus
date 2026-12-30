param([switch]$Tests)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
Push-Location -LiteralPath $root
try {
    $csc=Join-Path $env:windir 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
    $release='release\ORCUS-CTRL-STUDIO'
    $testDir='control-studio\test-output'
    [IO.Directory]::CreateDirectory((Join-Path $root $release)) | Out-Null
    $common=@('/nologo','/optimize+','/platform:x64','/r:System.Drawing.dll','/r:System.Windows.Forms.dll','/win32icon:..\ViperConfig4\app.ico')
    $source=@('..\ViperConfig4\UiTheme.cs','..\ViperConfig4\UiControls.cs','Orcus.cs','Advanced.cs','Timings.cs','WiredProtocol.cs','control-studio\StudioMain.cs','control-studio\StudioShell.cs','control-studio\StudioTiming.cs','Tuning.cs','WiredPage.cs','FinePage.cs')
    & $csc @common '/target:winexe' "/out:$release\OrcusCtrlStudio.exe" @source
    if ($LASTEXITCODE) { throw 'Studio build failed' }
    if ($Tests){
        [IO.Directory]::CreateDirectory((Join-Path $root $testDir)) | Out-Null
        & $csc @common '/define:EMULATE' '/target:exe' '/main:GuiCheck' "/out:$testDir\DraftCheck.exe" @source 'GuiRegression.cs'
        if($LASTEXITCODE){throw 'Draft check build failed'}
        & $csc @common '/define:EMULATE' '/target:exe' '/main:OrcusConfig.StudioCheck' "/out:$testDir\StudioCheck.exe" @source 'control-studio\StudioCheck.cs'
        if($LASTEXITCODE){throw 'Studio check build failed'}
        & $csc @common '/define:EMULATE' '/target:exe' '/main:OrcusConfig.MainForm' "/out:$testDir\StudioPreview.exe" @source
        if($LASTEXITCODE){throw 'Offline preview build failed'}
        & "$testDir\DraftCheck.exe"
        if($LASTEXITCODE){throw 'Draft check failed'}
        & "$testDir\StudioCheck.exe"
        if($LASTEXITCODE){throw 'Studio check failed'}
        Push-Location -LiteralPath $testDir
        try { & '.\StudioPreview.exe' --preview-offline; if($LASTEXITCODE){throw 'Preview failed'} }
        finally{Pop-Location}
    }
    Get-FileHash -Algorithm SHA256 "$release\OrcusCtrlStudio.exe"
}finally{Pop-Location}