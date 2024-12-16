@Echo Off
Echo INFO    : ======================================
Echo INFO    : FileName = run_genSWDMLFromCSV.bat
Echo INFO    : Executing...
Echo INFO    : Using Environment %1
Echo INFO    : Using CSV File %2
Echo INFO    : Using XML Out Path %3
Echo INFO    : ======================================
Echo INFO    : Checking file parameters
if %1x==x goto :usage
if %2x==x goto :usage
if %3x==x goto :usage

Echo INFO    : ======================================
Echo INFO    : Setting Environment Variables
Echo INFO    : ======================================
Echo INFO    : Executing Script
set SW_UNIT_TEST_SRCROOT=C:\PyCOM
set SW_UNIT_TEST_BLDROOT=C:\PyCOM
@REM Tell python where to import pyapi from
set PYTHONPATH=C:\Python27;C:\PyCOM\bin;C:\PyCOM\py_srcroot;C:\PyCOM\qtp
@REM Put the library containing pyapi in the library path
set PATH=C:\Python27;C:\PyCOM\bin;C:\PyCOM\Lib:C:\PyCOM\py_srcroot;%PATH%

@REM The server to connect to (E.g. testvip01.ldn.sw.com:9009)
set SW_UNIT_TEST_HOST=%1

@REM Run the script given on the command line
c:\python27\python.exe C:\PyCOM\py_srcroot\pyapi\genSWDMLFromCSV.py --csvFile=%2 --xmlOutPath=%3

goto :EOF

:usage
echo "Usage: run_genSWDMLFromCSV.bat Environment csvFile xmlOutPath"
echo "E.g.: run_genSWDMLFromCSV.bat testvip03.ldn.sw.com:9009 c:\PyCOM\sample_trades\csv\Backload\dataRows.csv C:\PyCOM\"
Pause