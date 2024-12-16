@echo off
::setting the environment variables
::###############################################################################################
echo.
echo ++++++++++++++++++++++++++++++++++++++++++
echo Step 5. setting the environment variables
echo ++++++++++++++++++++++++++++++++++++++++++
echo.
echo setting environment variable for SW_UNIT_TEST_SRCROOT ...
reg add HKCU\Environment /v SW_UNIT_TEST_SRCROOT /d "C:\PyCOM" /f
ECHO user environment variable for SW_UNIT_TEST_SRCROOT has been set successfully

echo setting environment variable for PYTHONPATH ...
reg add HKCU\Environment /v PYTHONPATH /d "C:\Python27;C:\PYCOM\bin;C:\PYCOM\py_srcroot;C:\PYCOM\qtp" /f
ECHO user environment variable for PYTHONPATH has been set successfully

echo setting environment variable for PATH...
reg add HKCU\Environment /v PATH /d "C:\Python27;C:\PYCOM\bin;C:\PYCOM\lib;C:\PYCOM\py_srcroot" /f
ECHO user environment variable for PATH has been set successfully

echo setting environment variable for SW_TRACE_FILE 
reg add HKCU\Environment /v SW_TRACE_FILE /d "C:\Logs" /f
ECHO user environment variable for SW_TRACE_FILE has been set successfully
::###############################################################################################