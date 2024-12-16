@Echo Off

set SCRIPT_DIR=\\ukrobot\testing\neetika.bhatia\Perforce\testing\MarkitWire_QTP\SupportApps\PythonUtilities

@REM Run Method #3: Clear Temp 
rem=======================================================================================================================================================================================
rem when using the range of vms example: lon14mstst001-lon14mstst025
rem c:\python27\python.exe %SCRIPT_DIR%\PythonUtilities.py ClearTemp -t "C$\Documents and Settings\Robot\Local Settings\Temp" -fm "LON14MSTST019" -lm "LON14MSTST022"

rem when clearing temp on a single machine
rem c:\python27\python.exe %SCRIPT_DIR%\PythonUtilities.py ClearTemp -t "C$\Documents and Settings\robot\Local Settings\Temp"

rem when using config file to read the list of vm (default config filepath is \\ukrobot\QTPEnv\MarkitWire_QTP\SupportApps\PythonUtilities\PyUtilities_Configuration.cfg)
rem c:\python27\python.exe %SCRIPT_DIR%\PythonUtilities.py ClearTemp -t "C$\Documents and Settings\Robot\Local Settings\Temp"
rem c:\python27\python.exe %SCRIPT_DIR%\PythonUtilities.py ClearTemp -t "C$\WINDOWS\Temp"
rem c:\python27\python.exe %SCRIPT_DIR%\PythonUtilities.py ClearTemp -t "C$\Logs"

rem when using customized config file to read the list of vm
rem c:\python27\python.exe %SCRIPT_DIR%\PythonUtilities.py ClearTemp -t "C$\Documents and Settings\Robot\Local Settings\Temp" -c "N:\Perforce\testing\MarkitWire_QTP\SupportApps\PythonUtilities\PyUtilities_Configuration.cfg"
rem c:\python27\python.exe %SCRIPT_DIR%\PythonUtilities.py ClearTemp -t "C$\WINDOWS\Temp" -c "N:\Perforce\testing\MarkitWire_QTP\SupportApps\PythonUtilities\PyUtilities_Configuration.cfg"
rem c:\python27\python.exe %SCRIPT_DIR%\PythonUtilities.py ClearTemp -t "C$\Logs" -c "N:\Perforce\testing\MarkitWire_QTP\SupportApps\PythonUtilities\PyUtilities_Configuration.cfg"
rem=======================================================================================================================================================================================

rem clear client files
rem c:\python27\python.exe %SCRIPT_DIR%\PythonUtilities.py ClearMWClient -c "N:\Perforce\testing\MarkitWire_QTP\SupportApps\PythonUtilities\PyUtilities_Configuration.cfg"
rem c:\python27\python.exe %SCRIPT_DIR%\PythonUtilities.py ClearMWClient -fm "LON14MSTST074"

@REM Run Method #4: Restart Machines 
rem=======================================================================================================================================================================================
rem execute below command if you want to restart a range of VMs
rem c:\python27\python.exe %SCRIPT_DIR%\PythonUtilities.py RestartMachines -fm "LON14MSTST026" -lm "LON14MSTST029"

rem execute below command if you want to restart a single VM
rem c:\python27\python.exe %SCRIPT_DIR%\PythonUtilities.py RestartMachines -fm "LON14MSTST074"

rem when using customized config file to read the list of VM (default config filepath is \\ukrobot\QTPEnv\MarkitWire_QTP\SupportApps\PythonUtilities\PyUtilities_Configuration.cfg)
 c:\python27\python.exe %SCRIPT_DIR%\PythonUtilities.py RestartMachines -login "Yes" -c "N:\Perforce\testing\MarkitWire_QTP\SupportApps\PythonUtilities\PyUtilities_Configuration.cfg"
rem=======================================================================================================================================================================================

@Echo On

pause


