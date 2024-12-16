@Echo Off

@REM Create a variable for script location. keeps things tidy
set SCRIPT_DIR=M:\MarkitWire_QTP\SupportApps\PythonUtilities

@REM Run Method #2: Delete Old Test Logs.. -i is for ignore folder
Title=Delete Old Test Logs excluding ScreenShots
rem==============================================================================================================================
c:\python27\python.exe %SCRIPT_DIR%\PythonUtilities.py DeleteLogs -l "\\lon7netappdv01-cifs2\robots\Logs" -d 20 -dcl 20 -i "QTPScreenshots"
rem==============================================================================================================================

@Echo On


