param([string]$Source='D:\SuperLamzu',[string]$Stock='D:\Orcus')
$ErrorActionPreference='Stop'
function Invoke-Checked($Program, [string[]]$Arguments) {
    # Native tools (e.g. unittest) write progress to stderr; with
    # ErrorActionPreference=Stop PowerShell 5.1 would abort on that stream.
    $previous = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try { & $Program @Arguments 2>&1 | ForEach-Object { "$_" } }
    finally { $ErrorActionPreference = $previous }
    if ($LASTEXITCODE -ne 0) { throw "$Program failed ($LASTEXITCODE)" }
}
Push-Location $PSScriptRoot
try {
    $fw = Join-Path $Source '.venv\Scripts\python.exe'
    Invoke-Checked $fw @('-m','unittest','test_phase_trace','test_phase_trace_coverage','test_phase_loop','test_phase_observe')
    Invoke-Checked $fw @('phase_loop.py')
    Copy-Item PHASE_RESEARCH.md,SENSORLOCK_GAP.md,PHASE_NEXT.md,phase_trace.py,test_phase_trace.py,test_phase_trace_coverage.py,phase_loop.py,test_phase_loop.py,phase_observe.py,test_phase_observe.py,phase_observe_example.csv,beta10_checks.py release\beta10
    Copy-Item README.md release\beta10\刷写说明.md
    Copy-Item CHANGELOG.md release\beta10\CHANGELOG.md
    Copy-Item FRAMESYNC_RESEARCH.md release\beta10\FRAMESYNC_RESEARCH.md
    Copy-Item SOFTWARE_SYNC_RESEARCH.md release\beta10\SOFTWARE_SYNC_RESEARCH.md
    Invoke-Checked "$env:windir\Microsoft.NET\Framework64\v4.0.30319\csc.exe" @('/nologo','/define:EMULATE','/out:bin\test.exe','Orcus.cs','Advanced.cs','Timings.cs','ProtocolTest.cs','WiredProtocol.cs')
    Invoke-Checked $fw @('verify_release.py',$Source)
    Invoke-Checked $fw @('registers.py')
    & .\build-gui.ps1
    Invoke-Checked "$env:windir\Microsoft.NET\Framework64\v4.0.30319\csc.exe" @('/nologo','/warn:4','/main:GuiCheck','/define:EMULATE','/platform:x64','/target:exe','/r:System.Drawing.dll','/r:System.Windows.Forms.dll','/out:bin\gui_regress.exe','..\ViperConfig4\UiTheme.cs','..\ViperConfig4\UiControls.cs','Orcus.cs','Advanced.cs','Timings.cs','WiredProtocol.cs','MainForm.cs','Tuning.cs','WiredPage.cs','FinePage.cs','GuiRegression.cs')
    Invoke-Checked (Resolve-Path bin\gui_regress.exe).Path @()
    $gui = Start-Process -FilePath (Resolve-Path release\beta10\OrcusConfig10.exe).Path -ArgumentList '--preview-offline' -WorkingDirectory (Resolve-Path bin).Path -WindowStyle Hidden -Wait -PassThru
    if ($gui.ExitCode -ne 0) { throw 'GUI preview failed' }
    Copy-Item "$Source\LICENSE" release\beta10\SuperLamzu-LICENSE.txt
    Copy-Item "$Source\NOTICE.md" release\beta10\SuperLamzu-NOTICE.md
    $files = Get-ChildItem release\beta10 -File | Where-Object { $_.Name -like '*-ZERO-beta10.exe' -or $_.Name -in @('OrcusConfig10.exe','PHASE_RESEARCH.md','SENSORLOCK_GAP.md','PHASE_NEXT.md','phase_trace.py','test_phase_trace.py','test_phase_trace_coverage.py','phase_loop.py','test_phase_loop.py','phase_observe.py','test_phase_observe.py','phase_observe_example.csv','beta10_checks.py','Orcus-registers.csv','Orcus-startup.csv','installers.json','刷写说明.md','CHANGELOG.md','FRAMESYNC_RESEARCH.md','SOFTWARE_SYNC_RESEARCH.md','SuperLamzu-LICENSE.txt','SuperLamzu-NOTICE.md') }
    Compress-Archive -LiteralPath $files.FullName -DestinationPath release\beta10\OrcusConfig10-beta10.zip -Force
} finally { Pop-Location }
