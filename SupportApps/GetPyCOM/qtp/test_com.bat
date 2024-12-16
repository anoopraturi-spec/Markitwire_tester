set bldroot=%1

set SW_UNIT_TEST_SRCROOT=%bldroot%
set PYTHONPATH=%bldroot%\bin;%bldroot%\py_srcroot;%bldroot%\qtp
set PATH=%bldroot%\bin;%bldroot%\lib;%bldroot%\py_srcroot
REM set SW_TRACE_FILE=C:\pyapicomlog.txt

start C:\Python27\Lib\site-packages\pythonwin\Pythonwin.exe /run %1\qtp\pyapi_com.py --debug


