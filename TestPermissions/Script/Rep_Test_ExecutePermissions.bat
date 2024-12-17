TITLE Testing Executing Permissions Setup
@echo off

:Execute python script

c:\python27\python.exe D:\perforce\Testing\MarkitWire_QTP\TestPermissions\Script\qtp_permissions.py -f Rep_Test_Permissions.txt -d TST02MSV > C:\MSTestConfig\Permissions.log

goto :EOF

