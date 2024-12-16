@Echo Off

@REM Create a variable for script location. keeps things tidy
set SCRIPT_DIR=M:\MarkitWire_QTP\SupportApps\PythonUtilities

@REM Run Method #2: Delete All Old Test Logs
title=Delete All Old Test Logs
rem==============================================================================================================================
c:\python27\python.exe %SCRIPT_DIR%\PythonUtilities.py DeleteLogs -l "\\lnp6fas001dv01-cifs2\robots\Logs" -d 12 -dcl 12
rem==============================================================================================================================

@Echo On




