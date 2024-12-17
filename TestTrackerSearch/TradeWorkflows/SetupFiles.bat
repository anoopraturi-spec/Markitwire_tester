@Echo Off
@REM Copying Workflow files to C:\PyCOM Dir structure

@REM 1. bin
xcopy %1\bin\workflowSeeding.bat C:\PyCOM\bin\ /Y

@REM 2. pyapi test
xcopy %1\pyapi\workflowSeeding.py C:\PyCOM\py_srcroot\pyapi\ /Y

@REM 3. deal.py Changes
xcopy %1\pyapi\dealChanges.py C:\PyCOM\py_srcroot\pyapi\ /Y

@REM 4. pyapi test
xcopy %1\bin\pyapi.ini C:\PyCOM\bin\ /Y

@REM 5. sample trades
cd C:\PyCOM\sample_trades\workflows\trades\
xcopy %1\trades\*.* C:\PyCOM\sample_trades\workflows\trades\ /Y