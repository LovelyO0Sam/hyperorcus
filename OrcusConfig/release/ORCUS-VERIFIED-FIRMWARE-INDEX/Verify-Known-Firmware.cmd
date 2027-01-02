@echo off
setlocal
python -I -B "%~dp0verify_known_firmware.py"
set "rc=%ERRORLEVEL%"
if not "%rc%"=="0" echo Verification failed. Do not treat the indexed files as verified.
if /I not "%~1"=="--no-pause" pause
exit /b %rc%
