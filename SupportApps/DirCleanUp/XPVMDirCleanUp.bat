@Echo Off
rem Usage:
rem param1 - PCName
rem param2 - Dir to parse
rem param3 - Delete older than 15days Flag (True). False = Delete everything
rem param4 - Username
rem param5 - Password

set TASK_DIRS=%2

rem Define age of files to delete
if [%3]==[] (
    set DAYS=15
) else (
    set DAYS=%3
)
@echo Filtering files older than %DAYS% old

set TASK_DIRS=%TASK_DIRS:"=%
for %%a in (%TASK_DIRS%) do (
    @echo c:\python27\python.exe C:\Perforce\testing\MarkitWire_QTP\SupportApps\DirCleanUp\XPVMDirCleanUp.py --delDir=%MAP_LETTER%:%%a
)
