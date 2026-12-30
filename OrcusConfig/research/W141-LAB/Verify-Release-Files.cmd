@echo off
setlocal
python -I -B "%~dp0verify_release_files.py"
set "rc=%ERRORLEVEL%"
if not "%rc%"=="0" echo Verification failed or Python is unavailable. Do not treat this as a verified file set.
if /I not "%~1"=="--no-pause" pause
exit /b %rc%
