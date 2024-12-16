@Echo Off

rem========================================================================================================================================================================================
Rem :: Best way to use this batch file is to copy the desired section for example "Restart Machines", create another batch file and execute that. Treat this batch file just for reference
Rem :: configuration file to read the machine names can be used either from release area or from N drive,default is release area
Rem :: To see the supported operations in Python Utilities-> c:\python27\python.exe M:\MarkitWire_QTP\SupportApps\PythonUtilities\PythonUtilities.py -h
Rem :: To see individual operations and arguments usage-> c:\python27\python.exe M:\MarkitWire_QTP\SupportApps\PythonUtilities\PythonUtilities.py CompressLogs -h
rem===========================================================================================================================================================================================


@REM Create a variable for script location. keeps things tidy
set rem set SCRIPT_DIR=M:\MarkitWire_QTP\SupportApps\PythonUtilities

@REM Run Method #1: Compress Old Logs
rem===============================================================================================================
rem c:\python27\python.exe %SCRIPT_DIR%\PythonUtilities.py CompressLogs -l "C:\Lalit\PyLogsArchive\Logs" -d 3
rem===============================================================================================================


@REM Run Method #2: Delete Old Logs
rem===============================================================================================================
rem c:\python27\python.exe %SCRIPT_DIR%\PythonUtilities.py DeleteLogs -l "\\filerc-wyn\Robots\Logs" -d 30 -dcl 7
rem===============================================================================================================


@REM Run Method #3: Clear Temp 
rem=======================================================================================================================================================================================
rem when using the range of vms example: lon14mstst001-lon14mstst025
rem c:\python27\python.exe %SCRIPT_DIR%\PythonUtilities.py ClearTemp -t "C$\Documents and Settings\Robot\Local Settings\Temp" -fm "LON14MSTST041" -lm "LON14MSTST045"

rem when clearing temp on a single machine
rem c:\python27\python.exe %SCRIPT_DIR%\PythonUtilities.py ClearTemp -t "C$\Documents and Settings\robot\Local Settings\Temp" -fm "LON14MSTST001"

rem when using config file to read the list of vm (default config filepath is M:\MarkitWire_QTP\SupportApps\PythonUtilities\PyUtilities_Configuration.cfg)
rem c:\python27\python.exe %SCRIPT_DIR%\PythonUtilities.py ClearTemp -t "C$\Documents and Settings\Robot\Local Settings\Temp"
rem c:\python27\python.exe %SCRIPT_DIR%\PythonUtilities.py ClearTemp -t "C$\WINDOWS\Temp"
rem c:\python27\python.exe %SCRIPT_DIR%\PythonUtilities.py ClearTemp -t "C$\Logs"

rem when using customized config file to read the list of vm
rem c:\python27\python.exe %SCRIPT_DIR%\PythonUtilities.py ClearTemp -t "C$\Documents and Settings\robot\Local Settings\Temp" -c "N:\Perforce\testing\MarkitWire_QTP\SupportApps\PythonUtilities\PyUtilities_Configuration.cfg"
rem=======================================================================================================================================================================================


@REM Run Method #4: Restart Machines 
rem=======================================================================================================================================================================================
rem execute below command if you want to restart a range of VMs
rem c:\python27\python.exe %SCRIPT_DIR%\PythonUtilities.py RestartMachines -fm "LON14MSTST001" -lm "LON14MSTST010"

rem execute below command if you want to restart a single VM
rem c:\python27\python.exe %SCRIPT_DIR%\PythonUtilities.py RestartMachines -fm "LON14MSTST001"

rem execute below command if you want to use the config file to read the list of VMs
rem c:\python27\python.exe %SCRIPT_DIR%\PythonUtilities.py RestartMachines

rem when using customized config file to read the list of VM (default config filepath is M:\MarkitWire_QTP\SupportApps\PythonUtilities\PyUtilities_Configuration.cfg)
rem c:\python27\python.exe %SCRIPT_DIR%\PythonUtilities.py RestartMachines -c "N:\Perforce\testing\MarkitWire_QTP\SupportApps\PythonUtilities\PyUtilities_Configuration.cfg"
rem=======================================================================================================================================================================================

@Echo On

pause


