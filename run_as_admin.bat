@echo off
:: Relaunch RootCause with administrator privileges
cd /d "%~dp0"
powershell -Command "Start-Process python -ArgumentList 'run.py' -Verb RunAs -WorkingDirectory '%CD%'"
