@Echo Off
@REM Copying GenerateSWDMLFromCSV files to C:\PyCOM Dir structure

@REM 1. bin
xcopy M:\MarkitWire_QTP\SupportApps\GenerateSWDMLFromCSV\bin\run_genSWDMLFromCSV.bat C:\PyCOM\bin\ /Y

@REM 2. pyapi test
xcopy M:\MarkitWire_QTP\SupportApps\GenerateSWDMLFromCSV\pyapi\genSWDMLFromCSV.py C:\PyCOM\py_srcroot\pyapi\ /Y
