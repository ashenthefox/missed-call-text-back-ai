@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  python "%~dp0install_master_25dec.py" "%~dp0MASTER_25DEC_COMPLETE.zip" "%~dp0EXTRACTED_MASTER_25DEC"
) else (
  py -3 "%~dp0install_master_25dec.py" "%~dp0MASTER_25DEC_COMPLETE.zip" "%~dp0EXTRACTED_MASTER_25DEC"
)
set RC=%ERRORLEVEL%
echo Installer exit %RC%
exit /b %RC%
