@echo off
setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0" || exit /b 1
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"
set "PYTHONHOME="
set "PYTHONPATH="
set "PYTHONOPTIMIZE="
set "PY="
set "BASE=%~dp0..\RECOVERED_30DEC\INTEGRATED_ASHEN_ENGINE\03_WORK"
for %%V in (V10_4 V10_3_1 V10_3 V10_2 26DEC) do (
  set "RT=%BASE%\JUNO_NATIVE_RUNTIME_%%V\_runtime"
  call :runtime
)
if defined JUNO_PYTHON_EXE (
  set "CANDIDATE=%JUNO_PYTHON_EXE%"
  call :probe
)
if not defined PY for /f "delims=" %%D in ('where.exe python.exe 2^>nul') do (
  set "CANDIDATE=%%D"
  call :probe
)
if not defined PY (
  echo No verified 64-bit Python 3.11+ interpreter. Restore your existing Juno portable runtime; no downloads or installation attempted.
  exit /b 1
)
"%PY%" -I "%~dp0verify_context_v7.py" %*
set "RC=%ERRORLEVEL%"
if not "%RC%"=="0" echo HOLD: evidence context check did not pass.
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
