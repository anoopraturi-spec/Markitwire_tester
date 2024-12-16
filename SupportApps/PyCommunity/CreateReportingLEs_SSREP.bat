TITLE Creating Reporting LEs
@echo off

:Execute python script
c:\python27\python.exe C:\perforce\Testing\MarkitWire_QTP\TestPermissions\Script\qtp_permissions.py -f C:\Perforce\testing\MarkitWire_QTP\SupportApps\PyCommunity\CreateReportingLEs-SSREP1.txt -d TST04MSV > C:\MSTestConfig\CreateReportingLEs-SSREP1.log

goto :EOF