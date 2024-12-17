TITLE Testing Executing Permissions Setup
@echo off

:Execute python script

c:\python27\python.exe C:\perforce\Testing\MarkitWire_QTP\TestPermissions\Script\qtp_permissions.py -f C:\perforce\testing\MarkitWire_QTP\TestPermissions\Reporting\CreateReportingLEs\CreateReportingLEs.txt -d TST02MSV > C:\MSTestConfig\CreateLEs.log

goto :EOF

