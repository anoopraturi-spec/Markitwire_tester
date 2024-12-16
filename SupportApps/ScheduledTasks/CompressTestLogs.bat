@Echo Off

@REM Create a variable for script location. keeps things tidy
set SCRIPT_DIR=M:\MarkitWire_QTP\SupportApps\PythonUtilities

@REM Run Method #1: CompressTestLogs
title=CompressTestLogs
rem===============================================================================================================
c:\python27\python.exe %SCRIPT_DIR%\PythonUtilities.py CompressLogs -l "\\lon7netappdv01-cifs2\robots\Logs" -d 2
rem===============================================================================================================

