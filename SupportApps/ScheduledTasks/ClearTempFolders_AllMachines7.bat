@Echo Off

@REM Create a variable for script location. keeps things tidy
set SCRIPT_DIR=M:\MarkitWire_QTP\SupportApps\PythonUtilities
title = Delete temp files older than 12 hours (C:\ALMLogs\TDExtendedAPI)
@REM Clear Temp 
rem=======================================================================================================================================================================================
rem when using config file to read the list of vm 
c:\python27\python.exe %SCRIPT_DIR%\PythonUtilities.py ClearTemp -t "C$\ALMLogs\TDExtendedAPI" -c "M:\MarkitWire_QTP\SupportApps\PythonUtilities\PyUtilities_Configuration.cfg"

rem=======================================================================================================================================================================================


@Echo On




