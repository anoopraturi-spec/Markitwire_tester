TITLE Testing Executing Permissions Setup
@echo off

:Execute python script

c:\python27\python.exe N:\perforce\Testing\MarkitWire_QTP\TestPermissions\Script\qtp_permissions.py -f Test_Permissions.txt -d TST01MSV > C:\MSTestConfig\Permissions.log

goto :EOF


