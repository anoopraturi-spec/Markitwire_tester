@echo off
::Enabling trace collector
::###############################################################################################
echo Please wait while trace collector logs are enabled ..
RD /S /Q C:\Builds\PyCOM
RD /S /Q C:\PyCOM
Call \\ukrobot\QTPEnv\MarkitWire_QTP\SupportApps\PythonUtilities\PythonInstallation\SilentInstallSupportUtilities\PyCOM_DoEverything.bat SW_9_0_140650
start /wait /b C:\Python27\Lib\site-packages\pythonwin\Pythonwin.exe /run c:\pycom\qtp\pyapi_com.py --debug
::###############################################################################################
