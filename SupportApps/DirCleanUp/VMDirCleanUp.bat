@Echo Off
rem Usage:
rem param1 - Dir to parse

set TASK_DIRS=%1

set TASK_DIRS=%TASK_DIRS:"=%

for %%a in (%TASK_DIRS%) do (
    @echo Processing files in %%a
    FORFILES /p %%a /S /M *.* /D -5 /C "cmd /c if @isdir==false Del @file|@echo Deleting file: @file" 2>Nul
)
