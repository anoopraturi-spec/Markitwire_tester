@Echo Off
rem Usage:
rem param1 - PCName
rem param2 - Dir to parse
rem param3 - Delete older than 15days Flag (True). False = Delete everything
rem param4 - Username
rem param5 - Password

set TASK_DIRS=%1

@echo BATCH: Deleting files from dir %TASK_PC%