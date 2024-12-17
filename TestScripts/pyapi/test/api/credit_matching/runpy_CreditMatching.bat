@Echo Off
Echo INFO    : ======================================
Echo INFO    : FileName = runpy_CreditMatching.bat
Echo INFO    : Executing...
Echo INFO    : Using Environment %1
Echo INFO    : Using Trade Dir %2
Echo INFO    : Using Trade Ext %3
Echo INFO    : ======================================
Echo INFO    : Checking file parameters
if %1x==x goto :usage
if %2x==x goto :usage
if %3x==x goto :usage

Echo INFO    : ======================================
Echo INFO    : Setting Environment Variables
set SW_UNIT_TEST_SRCROOT=C:\PyCOM
set SW_UNIT_TEST_BLDROOT=C:\PyCOM
@REM Tell python where to import pyapi from
set PYTHONPATH=C:\Python27;C:\PyCOM\bin;C:\PyCOM\py_srcroot;C:\PyCOM\qtp
@REM Put the library containing pyapi in the library path
set PATH=C:\Python27;C:\PyCOM\bin;C:\PyCOM\Lib:C:\PyCOM\py_srcroot;%PATH%

@REM The server to connect to (E.g. testvip01.ldn.sw.com:9009)
set SW_UNIT_TEST_HOST=%1

@REM Run the script given on the command line
c:\python27\python.exe C:\PyCOM\py_srcroot\pyapi\test\api\credit_matching\SubmitMatching.py --tradeDir=%2 --tradeExt=%3

@REM c:\python27\python.exe C:\PyCOM\py_srcroot\pyapi\test\api\credit_matching\SubmitMatching.py --tradeDir=%2 --tradeExt=.xml.swdml.xml --logFile=C:\PyCOM\SubmitMatching.py.log
@REM c:\python27\python.exe C:\PyCOM\py_srcroot\pyapi\test\api\credit_matching\SubmitMatching.py --tradeDir=C:\Perforce\testing\MarkitWire_QTP\TradeData\SWDML\CDSIndex\4_9\ANT --tradeExt=.xml.swdml.xml

goto :EOF

:usage
echo "Usage: runpy_CreditMatching.bat Environment TradeDir TradeExt"
echo "E.g.: runpy_CreditMatching.bat testvip03.ldn.sw.com:9009 c:\SWDML\Credit\ .xml.swdml.xml"
Pause