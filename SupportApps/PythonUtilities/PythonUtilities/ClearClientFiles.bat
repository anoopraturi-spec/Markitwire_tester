@Echo Off

set SCRIPT_DIR=M:\MarkitWire_QTP\SupportApps\PythonUtilities


rem Clear client files while reading config file for machine names
rem c:\python27\python.exe %SCRIPT_DIR%\PythonUtilities.py ClearMWClient -i "SW_10_0_179232" -f 32 -c "N:\Perforce\testing\MarkitWire_QTP\SupportApps\PythonUtilities\PyUtilities_Configuration.cfg"

rem clear client files while passing the machine name
rem c:\python27\python.exe %SCRIPT_DIR%\PythonUtilities.py ClearMWClient -fm lon14mstst023

rem clear client files while passing the machine range
rem c:\python27\python.exe %SCRIPT_DIR%\PythonUtilities.py ClearMWClient -fm lon14mstst032 -lm lon14mstst024



@Echo On

pause


