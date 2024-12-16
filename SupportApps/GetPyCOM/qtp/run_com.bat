REM set bldroot=%cd%

REM set SW_UNIT_TEST_SRCROOT=%bldroot%
REM set PYTHONPATH=%bldroot%\bin;%bldroot%\py_srcroot;%bldroot%\qtp
REM set PATH=%bldroot%\bin;%bldroot%\lib;%bldroot%\py_srcroot
REM set SW_TRACE_FILE=C:\MSTestConfig\pyapicomlog.txt

REM start "C:\Program Files\Microsoft Office\Office11\EXCEL.EXE" qtp\FinalDemoBook.xlsm
start "C:\Program Files\Microsoft Office\Office11\EXCEL.EXE" qtp\FinalDemoBook.xls
start C:\Python27\Lib\site-packages\pythonwin\Pythonwin.exe /run qtp\pyapi_com.py --debug
REM start C:\Python27\Lib\site-packages\pythonwin\Pythonwin.exe /run qtp\test_com.py --debug


