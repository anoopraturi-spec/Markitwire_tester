@REM Sample batch to run pyapi based tests. Edit as needed.

@REM SRCROOT should point to the corresponding perfoce source directory (this
@REM is for the sample trades etc).
set SW_UNIT_TEST_SRCROOT=C:\PyCOM
set SW_UNIT_TEST_BLDROOT=C:\PyCOM

@REM Tell python where to import pyapi from
set PYTHONPATH=C:\Python27;C:\PyCOM\bin;C:\PyCOM\py_srcroot;C:\PyCOM\qtp

@REM Put the library containing pyapi in the library path
set PATH=C:\Python27;C:\PyCOM\bin;C:\PyCOM\Lib:C:\PyCOM\py_srcroot;%PATH%

@REM The server to connect to (The dev ONB server, here).
set SW_UNIT_TEST_HOST=testvip02.ldn.sw.com:9009
set TNH=1

@REM Run the script given on the command line
@REM c:\python27\python.exe %*
c:\python27\python.exe ../py_srcroot/pyapi/storeReaddressedSWDML.py -s SWROBOT09bankAdapi1 -r SWROBOT09bankBdapi1 -d X:\Perforce\dev\sample_trades\valid\swdml\4.2\SingleCurrencyInterestRateSwap -o X:\Perforce\dev\sample_trades\valid\swdml\4.2\SingleCurrencyInterestRateSwap\Readdressed\SWROBOT09