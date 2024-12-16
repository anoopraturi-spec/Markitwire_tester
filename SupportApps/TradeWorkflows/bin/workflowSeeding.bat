@REM Sample batch to run pyapi based tests. Edit as needed.

@REM SRCROOT should point to the corresponding perfoce source directory (this
@REM is for the sample trades etc).
set SW_UNIT_TEST_SRCROOT=C:\PyCOM
set SW_UNIT_TEST_BLDROOT=C:\PyCOM

@REM Tell python where to import pyapi from
set PYTHONPATH=C:\Python27;C:\PyCOM\bin;C:\PyCOM\py_srcroot;C:\PyCOM\qtp

@REM Put the library containing pyapi in the library path
@REM set PATH=C:\Python27;C:\PyCOM\bin;C:\PyCOM\Lib:C:\PyCOM\py_srcroot;%PATH%

@REM The server to connect to (The dev ONB server, here).
set SW_UNIT_TEST_HOST=testvip02.ldn.sw.com:9009
set TNH=1

@REM Run the script given on the command line
@REM c:\python27\python.exe %*
@REM Comment below line out and enabled one of the individual test lines below for running a specific test
c:\python27\python.exe ../py_srcroot/pyapi/test/workflowSeeding.py
@REM c:\python27\python.exe ../py_srcroot/pyapi/test/workflowSeeding.py TestTrackerTradeSeeding.testNew
@REM c:\python27\python.exe ../py_srcroot/pyapi/test/workflowSeeding.py TestTrackerTradeSeeding.testAllocated
@REM c:\python27\python.exe ../py_srcroot/pyapi/test/workflowSeeding.py TestTrackerTradeSeeding.testNovation
@REM c:\python27\python.exe ../py_srcroot/pyapi/test/workflowSeeding.py TestTrackerTradeSeeding.testOutsideNovation
@REM c:\python27\python.exe ../py_srcroot/pyapi/test/workflowSeeding.py TestTrackerTradeSeeding.testAmended
@REM c:\python27\python.exe ../py_srcroot/pyapi/test/workflowSeeding.py TestTrackerTradeSeeding.testPositionChange
@REM c:\python27\python.exe ../py_srcroot/pyapi/test/workflowSeeding.py TestTrackerTradeSeeding.testCancel
@REM c:\python27\python.exe ../py_srcroot/pyapi/test/workflowSeeding.py TestTrackerTradeSeeding.testExit
@REM c:\python27\python.exe ../py_srcroot/pyapi/test/workflowSeeding.py TestTrackerTradeSeeding.testExercise
@REM c:\python27\python.exe ../py_srcroot/pyapi/test/workflowSeeding.py TestTrackerTradeSeeding.testPrimeBrokered
@REM c:\python27\python.exe ../py_srcroot/pyapi/test/workflowSeeding.py TestTrackerTradeSeeding.testMatch
@REM REM For testOutsideNovationMatch ensure py_srcroot/pyapi/deal.py is updated with changes detailed in 'MarkitWire_QTP\SupportApps\TradeWorkflows\pyapi\deal.py changes.txt'
@REM c:\python27\python.exe ../py_srcroot/pyapi/test/workflowSeeding.py TestTrackerTradeSeeding.testOutsideNovationMatch
@REM c:\python27\python.exe ../py_srcroot/pyapi/test/workflowSeeding.py TestTrackerTradeSeeding.testAmendedMatch
@REM c:\python27\python.exe ../py_srcroot/pyapi/test/workflowSeeding.py TestTrackerTradeSeeding.testCancelledMatch
