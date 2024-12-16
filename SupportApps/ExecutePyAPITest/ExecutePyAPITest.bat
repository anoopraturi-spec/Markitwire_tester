@Echo Off
REM 	ExecutePyAPITest.bat
REM		====================
REM Batch file to execute pyapi test runner script
REM
REM Batch File input parameters are:
REM %1 - TestFile
REM %2 - Environment
REM %3 - Client Version
REM %4 - Database name
REM %5 - Bits (32 or 64)
REM %6 - Jobs
REM %7 - Temp Dir

REM Set default value of Bits to 32
set Bits=%5
if "%5"=="" set Bits=32

REM Set default value of Jobs to 1
set Jobs=%6
if "%6"=="" set Jobs=1

REM Set default value of Temp Dir to C:\MSTestConfig\TestTemp
set TempDir=%7
if "%7"=="" set TempDir=C:\MSTestConfig\TestTemp

Echo C:\Perforce\testing\MarkitWire_QTP\SupportApps\ExecutePyAPITest\ALM_run_pyapi_tests.py --sw_version=%3 -b %Bits% -j %Jobs% --hosts=%2 --tmp=%TempDir% --db=%4 --testFile=%1
C:\Perforce\testing\MarkitWire_QTP\SupportApps\ExecutePyAPITest\ALM_run_pyapi_tests.py --sw_version=%3 -b %Bits% -j %Jobs% --hosts=%2 --tmp=%TempDir% --db=%4 --testFile=%1
exit /B %ERRORLEVEL%
REM if errorlevel 1 goto FAILED
REM if errorlevel 0 goto PASSED
REM goto END
REM :FAILED
REM exit Failed
REM goto END
REM :PASSED
REM echo Passed
REM :END
   
REM c:\perforce\dev\py_srcroot\pyapi\tools\ALM_run_pyapi_tests.py --sw_version=SW_9_3_148214 -b 32 -j 1 --hosts testvip03.ldn.sw.com:9009 --tmp C:\MSTestConfig\TestTemp --db TST03MSV