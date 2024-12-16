@Echo Off
@REM Copying Workflow files to C:\PyCOM Dir structure

@REM 1. bin
xcopy x:\_Users\Stephen\PythonTools\Workflows\bin\workflowSeeding.bat C:\PyCOM\bin\ /Y

@REM 2. pyapi test
xcopy x:\_Users\Stephen\PythonTools\Workflows\pyapi\workflowSeeding.py C:\PyCOM\py_srcroot\pyapi\test\ /Y

@REM 3. sample trades
cd C:\PyCOM\sample_trades\workflows\trades\
xcopy x:\_Users\Stephen\PythonTools\Workflows\trades\*.* C:\PyCOM\sample_trades\workflows\trades\ /Y