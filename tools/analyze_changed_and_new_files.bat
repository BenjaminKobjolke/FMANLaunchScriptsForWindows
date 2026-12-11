@echo off
REM Analyze only new and modified files; analyze_code.bat owns config, setup and exit code.
call "%~dp0analyze_code.bat" --only-changed
exit /b %ERRORLEVEL%
