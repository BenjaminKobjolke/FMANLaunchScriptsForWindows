@echo off
REM Runs the unit tests of the fman-free helpers (one line per test).
cd /d "%~dp0.."
python -m unittest discover -s tests -v
set TESTRESULT=%ERRORLEVEL%
exit /b %TESTRESULT%
