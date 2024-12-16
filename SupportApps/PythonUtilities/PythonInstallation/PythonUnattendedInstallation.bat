@echo off
echo.
echo +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
echo This is the automated installation Batch for Python Packages
echo +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
echo.


::Installing Python
::#########################################################################################################################################################
echo This Will Proceed with The Silent installation of Python 2.7.1 please do not turn off your computer
echo Copying python-2.7.1.msi in local drive...
xcopy /R X:\_Applications\PyCOM\python-2.7.1.msi C:\ /y
ECHO copied python-2.7.1.msi successfully
echo.
echo ++++++++++++++++++++++++++++++++
echo Step 1. Installing Python 2.7.1 
echo ++++++++++++++++++++++++++++++++
echo.
echo Please wait Python 2.7 is being installed .......
C:\Windows\System32\msiExec.exe -i C:\python-2.7.1.msi /QN /LWAMOE C:\SilentInstall.log
del C:\python-2.7.1.msi 
echo deleted the python-2.7.1.msi file successfully from local drive
if errorlevel 0 echo Python Installation completed successfully.
if errorlevel 1 echo Python Installation failed.
::#########################################################################################################################################################

::#########################################################################################################################################################

echo ++++++++++++++++++++++++++++++++++++
echo Step 2. Installing cx_Oracle package
echo ++++++++++++++++++++++++++++++++++++
::#########################################################################################################################################################
call M:\MarkitWire_QTP\SupportApps\PythonUtilities\PythonInstallation\SilentInstallSupportUtilities\InstallCX_Oracle.bat 
::#########################################################################################################################################################

echo ++++++++++++++++++++++++++++++++++++++++++++++++++
echo Step 3. Installing other Packages (LXML,WMI,PyWIN)
echo ++++++++++++++++++++++++++++++++++++++++++++++++++
::#########################################################################################################################################################
start /wait /b call M:\MarkitWire_QTP\SupportApps\PythonUtilities\PythonInstallation\SilentInstallSupportUtilities\InstallLibraries.bat
::#########################################################################################################################################################


echo +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
echo Step 4. Copying ply-3.4,pycparser and executing setup.py
echo +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
::#########################################################################################################################################################
start /wait /b Call M:\MarkitWire_QTP\SupportApps\PythonUtilities\PythonInstallation\SilentInstallSupportUtilities\CopyExecuteLibraries.bat
::#########################################################################################################################################################


echo +++++++++++++++++++++++++++++++++++++++++
echo Step 5. Setting the environment variables
echo +++++++++++++++++++++++++++++++++++++++++
::#########################################################################################################################################################
Call M:\MarkitWire_QTP\SupportApps\PythonUtilities\PythonInstallation\SilentInstallSupportUtilities\SetEnvVar.bat
::#########################################################################################################################################################


echo ++++++++++++++++++++++++++++++++++++
echo Step 6. Enabling trace collector
echo ++++++++++++++++++++++++++++++++++++
::#########################################################################################################################################################
start /wait /b call M:\MarkitWire_QTP\SupportApps\PythonUtilities\PythonInstallation\SilentInstallSupportUtilities\EnableTracecollector.bat
::#########################################################################################################################################################

::Close the batch file automatically
::cls
::@exit
pause
