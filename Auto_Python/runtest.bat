@Echo Off
@REM Batch to setup env vars required for python test execution

if "%1" == "" goto usage

@REM Configure BasePath.
set SW_UNIT_TEST_BASEPATH=%1
echo %1
set SW_UNIT_TEST_AUTOLIBS=%SW_UNIT_TEST_BASEPATH%\Auto_Python\Auto_Libs
set SW_UNIT_TEST_CLIENT=C:\AutoPythonSWAPI

@REM Configure pyapi required env vars
@rem set SW_UNIT_TEST_SRCROOT=%SW_UNIT_TEST_AUTOLIBS%;%SW_UNIT_TEST_AUTOLIBS%\py_srcroot;%SW_UNIT_TEST_CLIENT%
set SW_UNIT_TEST_SRCROOT=%SW_UNIT_TEST_AUTOLIBS%
set SW_UNIT_TEST_BLDROOT=%SW_UNIT_TEST_SRCROOT%

@REM Configure python import path - removing PyCOM references
set PYTHONPATH=%PYTHONPATH:C:\PYCOM\py_srcroot=%
set PYTHONPATH=%PYTHONPATH:C:\PYCOM\bin=%
set PYTHONPATH=%PYTHONPATH:C:\PYCOM\qtp=%
set PYTHONPATH=%SW_UNIT_TEST_AUTOLIBS%;%SW_UNIT_TEST_AUTOLIBS%\py_srcroot;%SW_UNIT_TEST_CLIENT%\bin;%PYTHONPATH%

@REM Configure system path to include path to api client files - removing PyCOM refernces
set PATH=%PATH:C:\PYCOM\py_srcroot=%
set PATH=%PATH:C:\PYCOM\lib=%
set PATH=%PATH:C:\PYCOM\bin=%
set PATH=%SW_UNIT_TEST_CLIENT%\lib;%PATH%

@REM Configure path for pyapi ini file
set SW_UNIT_TEST_INIROOT=%SW_UNIT_TEST_BASEPATH%\Auto_Python\Auto_Utils

@REM Configure the envirionment to connect to
set SW_UNIT_TEST_HOST=%2
echo %2
set SW_UNIT_TEST_DB=%3
echo %3

@REM Run the script given on the command line 
if "%5" == "" (
    c:\python27\python.exe %4
)
if not "%5" == "" (
    c:\python27\python.exe %4 %5 %6
)
echo %ERRORLEVEL%
if (%ERRORLEVEL% == 0)(
    echo pass
)
if not (%ERRORLEVEL% == 0)(
    echo fail
)

goto:eof

usage:
echo Usage...
echo runtest.bat basepath env db testfile
echo E.g. runtest.bat C:\Testing\Perforce\MarkitWire_QTP testvip01:9009 TST01MSV C:\TestScripts\Example.py 
echo or...
echo runtest.bat basepath env db testfile -p pattern
echo E.g. runtest.bat C:\Testing\Perforce\MarkitWire_QTP testvip01:9009 TST01MSV C:\TestScripts\Example.py -p example1
goto:eof


