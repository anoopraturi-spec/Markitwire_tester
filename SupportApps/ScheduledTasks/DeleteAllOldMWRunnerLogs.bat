@Echo Off

@REM Create a variable for script location. keeps things tidy
set SCRIPT_DIR=M:\MarkitWire_QTP\SupportApps\PythonUtilities

@REM Run Method #2: Delete All MW Runner Logs
title=Delete All Old MW Runner Logs 
rem==============================================================================================================================
c:\python27\python.exe %SCRIPT_DIR%\PythonUtilities.py DeleteLogs -l "\\markit.partners\DFS\UK\Shared\ukrobot\Testing\Unification\PythonLogs" -d 12 -dcl 12
rem==============================================================================================================================

@Echo On




