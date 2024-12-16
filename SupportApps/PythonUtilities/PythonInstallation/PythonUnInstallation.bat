REM--This batch file will uninstall Python 2.7.1 and its package in unattended mode
@ Echo off
cls


::wmic product get name
::product where name="" call uninstall /nointeractive
::wmic:root\cli>product where name="" uninstall /uninteractive


::WMI Uninstallation
Echo this is uninstalling WMI-py2.7.....
M:\MarkitWire_QTP\SupportApps\PythonUtilities\PythonInstallation\SilentInstallSupportUtilities\UninstallW.exe /f WMI-py2.7
@ping 127.0.0.1 -n 1 -w %1000 > nul
@ping 127.0.0.1 -n 1 -w %1000 > nul
start /wait /b M:\MarkitWire_QTP\SupportApps\PythonUtilities\PythonInstallation\SilentInstallSupportUtilities\ClickToUninstall.exe
@ping 127.0.0.1 -n 1 -w %1000 > nul
@ping 127.0.0.1 -n 1 -w %1000 > nul

::LXML uninstallation
Echo this is uninstalling lxml-py2.7.....
M:\MarkitWire_QTP\SupportApps\PythonUtilities\PythonInstallation\SilentInstallSupportUtilities\UninstallW.exe /f lxml-py2.7
@ping 127.0.0.1 -n 1 -w %1000 > nul
@ping 127.0.0.1 -n 1 -w %1000 > nul
start /wait /b M:\MarkitWire_QTP\SupportApps\PythonUtilities\PythonInstallation\SilentInstallSupportUtilities\ClickToUninstall.exe
@ping 127.0.0.1 -n 1 -w %1000 > nul
@ping 127.0.0.1 -n 1 -w %1000 > nul

::PYWIN32 uninstallation
Echo this is uninstalling pywin32-py2.7.....
M:\MarkitWire_QTP\SupportApps\PythonUtilities\PythonInstallation\SilentInstallSupportUtilities\UninstallW.exe /f pywin32-py2.7
@ping 127.0.0.1 -n 1 -w %1000 > nul
@ping 127.0.0.1 -n 1 -w %1000 > nul
start /wait /b M:\MarkitWire_QTP\SupportApps\PythonUtilities\PythonInstallation\SilentInstallSupportUtilities\ClickToUninstall.exe
@ping 127.0.0.1 -n 1 -w %1000 > nul
@ping 127.0.0.1 -n 1 -w %1000 > nul
start /wait /b M:\MarkitWire_QTP\SupportApps\PythonUtilities\PythonInstallation\SilentInstallSupportUtilities\ClickToUninstall.exe

::cx_Oracle-5.1-10g.win32-py2.7 uninstallation
echo This Will Proceed with uninstallation of X:\_Applications\PyCOM\cx_Oracle-5.1-10g.win32-py2.7.msi please do not turn off your computer
c:\Windows\System32\msiexec.exe /uninstall  X:\_Applications\PyCOM\cx_Oracle-5.1-10g.win32-py2.7.msi /QN /LWAMOE C:\SilentUnInstall.log
echo cx_Oracle WAS successfully uninstalled from this machine

::Python 2.7.1 uninstallation
echo This Will Proceed with uninstallation of Python 2.7.1 please do not turn off your computer
c:\Windows\System32\msiexec.exe /uninstall  X:\_Applications\PyCOM\python-2.7.1.msi /QN /LWAMOE C:\SilentUnInstall.log
echo Python WAS successfully uninstalled from this machine


::deleting environment variables for Python

reg delete HKCU\Environment\ /v SW_UNIT_TEST_SRCROOT /f 
echo ------Python environment Variable "SW_UNIT_TEST_SRCROOT"  deleted successfully------
reg delete HKCU\Environment\ /v PYTHONPATH /f 
echo ------Python environment Variable "PYTHONPATH"  deleted successfully------
reg delete HKCU\Environment\ /v PATH /f 
echo ------Python environment Variable "PATH"  deleted successfully------
reg delete HKCU\Environment\ /v SW_TRACE_FILE /f 
echo ------Python environment Variable" SW_TRACE_FILE"  deleted successfully------

RD /Q /S C:\Python27 

PAUSE
