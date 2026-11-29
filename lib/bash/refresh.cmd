@echo off
setlocal
if defined BCV_PYTHON (
  "%BCV_PYTHON%" "%~dp0..\..\core\bcv_core.py" refresh
) else (
  python "%~dp0..\..\core\bcv_core.py" refresh
)
exit /b %ERRORLEVEL%
