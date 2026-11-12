@echo off
setlocal
set SCRIPT_DIR=%~dp0
set ROOT_DIR=%SCRIPT_DIR%..

if exist "%ROOT_DIR%\backend\.venv\Scripts\python.exe" (
    set PY="%ROOT_DIR%\backend\.venv\Scripts\python.exe"
) else (
    set PY=python
)

%PY% "%ROOT_DIR%\backend\odyssey_cli.py" %*
exit /b %ERRORLEVEL%
