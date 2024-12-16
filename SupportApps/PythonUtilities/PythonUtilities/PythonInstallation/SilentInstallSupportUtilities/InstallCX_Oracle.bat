@echo off
::installing cx_Oracle package
::###############################################################################################
echo This Will Proceed with The Silent installation of cx_Oracle-5.1-10g.win32-py2 please do not turn off your computer...
xcopy /R X:\_Applications\PyCOM\cx_Oracle-5.1-10g.win32-py2.7.msi C:\ /y
C:\Windows\System32\msiExec.exe -i C:\cx_Oracle-5.1-10g.win32-py2.7.msi /QN /LWAMOE C:\SilentInstall.log
del C:\cx_Oracle-5.1-10g.win32-py2.7.msi
ECHO CX_Oracle WAS successfully installed in this machine
if errorlevel 0 echo cx_Oracle-5.1-10g.win32-py2 Installation completed successfully.
if errorlevel 1 echo cx_Oracle-5.1-10g.win32-py2 Installation failed.
::###############################################################################################

