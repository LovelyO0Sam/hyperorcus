$ErrorActionPreference='Stop'
Push-Location $PSScriptRoot
try {
    New-Item -ItemType Directory -Force release\beta10 | Out-Null
    & "$env:windir\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /optimize+ /platform:x64 /target:winexe /r:System.Drawing.dll /r:System.Windows.Forms.dll /win32icon:..\ViperConfig4\app.ico /out:release\beta10\OrcusConfig10.exe ..\ViperConfig4\UiTheme.cs ..\ViperConfig4\UiControls.cs Orcus.cs Advanced.cs Timings.cs WiredProtocol.cs MainForm.cs Tuning.cs WiredPage.cs FinePage.cs
    if ($LASTEXITCODE) { throw "GUI build failed" }
} finally { Pop-Location }
