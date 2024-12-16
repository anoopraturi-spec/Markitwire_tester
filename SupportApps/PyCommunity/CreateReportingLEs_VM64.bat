TITLE Creating Reporting LEs
@echo off

:Execute python script
REM c:\python27\python.exe C:\perforce\Testing\MarkitWire_QTP\TestPermissions\Script\qtp_permissions.py -f D:\Perforce\testing\MarkitWire_QTP\SupportApps\PyCommunity\CreateReportingLEs-TST064.txt -d TST01MSV > C:\MSTestConfig\CreateReportingLEs-VM64.log

c:\python27\python.exe C:\perforce\Testing\MarkitWire_QTP\TestPermissions\Script\qtp_permissions.py -f D:\Perforce\testing\MarkitWire_QTP\SupportApps\PyCommunity\CreateReportingLEs-TST064.txt -d TST02MSV > C:\MSTestConfig\CreateReportingLEs-VM64.log

c:\python27\python.exe C:\perforce\Testing\MarkitWire_QTP\TestPermissions\Script\qtp_permissions.py -f D:\Perforce\testing\MarkitWire_QTP\SupportApps\PyCommunity\CreateReportingLEs-TST064.txt -d TST03MSV > C:\MSTestConfig\CreateReportingLEs-VM64.log

c:\python27\python.exe C:\perforce\Testing\MarkitWire_QTP\TestPermissions\Script\qtp_permissions.py -f D:\Perforce\testing\MarkitWire_QTP\SupportApps\PyCommunity\CreateReportingLEs-TST064.txt -d GLD00MSV > C:\MSTestConfig\CreateReportingLEs-VM64.log


goto :EOF