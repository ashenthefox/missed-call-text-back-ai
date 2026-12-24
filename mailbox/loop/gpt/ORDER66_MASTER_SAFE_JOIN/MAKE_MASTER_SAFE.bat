@echo off
setlocal
cd /d "%~dp0"
rem Place this wrapper and safe Python script beside the verified pieces.json and parts.
rem Review RUN.py before passing --run-check; nothing is downloaded automatically.
if "%~1"=="" (
    echo Usage: MAKE_MASTER_SAFE.bat new_output_directory [existing_local_films_directory]
    exit /b 2
)
if "%~2"=="" (
    py -3 "%~dp0make_the_master_safe.py" --source "%~dp0." --output "%~1" --run-check
) else (
    py -3 "%~dp0make_the_master_safe.py" --source "%~dp0." --output "%~1" --films-dir "%~2" --run-check
)
set "RC=%ERRORLEVEL%"
if not "%RC%"=="0" echo NOT DONE: Python joiner returned exit code %RC%
exit /b %RC%
