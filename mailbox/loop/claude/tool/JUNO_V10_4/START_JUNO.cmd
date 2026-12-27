@echo off
setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0" || exit /b 1
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"
set "PYTHONHOME="
set "PYTHONPATH="
set "PYTHONOPTIMIZE="
set "PY="
set "RT=%~dp0..\03_WORK\JUNO_NATIVE_RUNTIME_V10_4\_runtime"
call :runtime
set "RT=%~dp0..\03_WORK\JUNO_NATIVE_RUNTIME_V10_3_1\_runtime"
call :runtime
set "RT=%~dp0..\03_WORK\JUNO_NATIVE_RUNTIME_V10_3\_runtime"
call :runtime
set "RT=%~dp0..\03_WORK\JUNO_NATIVE_RUNTIME_V10_2\_runtime"
call :runtime
set "RT=%~dp0..\03_WORK\JUNO_NATIVE_RUNTIME_26DEC\_runtime"
call :runtime
for /d %%D in ("%APPDATA%\uv\python\cpython-3.13*" "%LOCALAPPDATA%\Programs\Python\Python31*") do (
  set "CANDIDATE=%%~fD\python.exe"
  call :probe
)
if not defined PY for /f "delims=" %%D in ('where.exe python.exe 2^>nul') do (
  set "CANDIDATE=%%D"
  call :probe
)
if not defined PY (
  echo No usable 64-bit Python 3.11+ found. Restore the Juno portable runtime first.
  if "%~1"=="" pause
  exit /b 1
)
"%PY%" -I "%~dp0build_local.py"
if errorlevel 1 exit /b 1
"%PY%" -I -u "%~dp0JUNO_V10_4.py" %*
set "RC=%ERRORLEVEL%"
if not "%RC%"=="0" echo Juno stopped or reported a blocked check. See the lines above.
if "%~1"=="" pause
exit /b %RC%
:runtime
if defined PY exit /b 0
set "CANDIDATE=%RT%\uv_launcher\Scripts\python.exe"
call :probe
for /d %%D in ("%RT%\python\cpython-3.13*" "%RT%\python\cpython-3.12*") do (
  set "CANDIDATE=%%~fD\python.exe"
  call :probe
)
exit /b 0
:probe
if defined PY exit /b 0
if not exist "%CANDIDATE%" exit /b 0
if /i "%CANDIDATE%"=="%LOCALAPPDATA%\Microsoft\WindowsApps\python.exe" exit /b 0
"%CANDIDATE%" -I -c "import sys,struct;sys.exit(sys.version_info[:2] < (3,11) or struct.calcsize('P') != 8)" >nul 2>&1
if not errorlevel 1 set "PY=%CANDIDATE%"
exit /b 0
