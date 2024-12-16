@Echo Off
pushd %~dp0
set SCRIPT_DIR=M:\MarkitWire_QTP\SupportApps\PythonUtilities
title= clear temp Smoke Machines
rem c:\python27\python.exe %SCRIPT_DIR%\PythonUtilities.py ClearTemp -c PyUtilities_Configuration.cfg
rem when using text file to read the list of vm 
c:\python27\python.exe %SCRIPT_DIR%\PythonUtilities.py ClearTemp -t "C$\Documents and Settings\Robot\Local Settings\Temp" -gettemp yes -f smokemachine.txt > ClearTemp_SmokeVMs.log
c:\python27\python.exe %SCRIPT_DIR%\PythonUtilities.py ClearTemp -t "C$\Users\Robot\Local Settings\Temp" -gettemp yes -f smokemachine.txt >> ClearTemp_SmokeVMs.log

popd
pause
