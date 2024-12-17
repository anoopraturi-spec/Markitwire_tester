@REM move to the root of driver
cd \
@REM Sample batch to run pyapi based tests. Edit as needed.

@REM SRCROOT should point to the corresponding perfoce source directory (this
@REM is for the sample trades etc).
set SW_UNIT_TEST_SRCROOT=C:\PyCOM
set SW_UNIT_TEST_BLDROOT=C:\PyCOM

@REM Tell python where to import pyapi from
set PYTHONPATH=C:\Python27;C:\PyCOM\bin;C:\PyCOM\py_srcroot;C:\PyCOM\qtp;%1;%3

@REM Put the library containing pyapi in the library path
@REM set PATH=C:\Python27;C:\PyCOM\bin;C:\PyCOM\Lib:C:\PyCOM\py_srcroot;%PATH%

@REM The server to connect to (The dev ONB server, here).
set SW_UNIT_TEST_HOST=testvip0%2.ldn.sw.com:9009
set TNH=%2

@REM Run the script given on the command line
@REM c:\python27\python.exe %*
echo %PATH%
echo %PYTHONPATH%
echo %TNH%
echo %SW_UNIT_TEST_HOST%
c:\python27\python.exe C:\PyCOM\py_srcroot\pyapi\workflowSeeding.py