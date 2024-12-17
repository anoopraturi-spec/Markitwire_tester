TITLE Testing Executing Permissions Setup
@echo off

:Execute python script

@REM c:\python27\python.exe N:\perforce\Testing\MarkitWire_QTP\TestPermissions\Script\qtp_permissions.py -f TCWebPermissions.txt -d TST01MSV > C:\MSTestConfig\Permissions.log
@REM c:\python27\python.exe N:\perforce\Testing\MarkitWire_QTP\TestPermissions\Script\qtp_permissions.py -f TCWebPermissions.txt -d TST02MSV > C:\MSTestConfig\Permissions.log
@REM :\python27\python.exe N:\perforce\Testing\MarkitWire_QTP\TestPermissions\Script\qtp_permissions.py -f TCWebPermissions.txt -d TST03MSV > C:\MSTestConfig\Permissions.log
@REM c:\python27\python.exe N:\perforce\Testing\MarkitWire_QTP\TestPermissions\Script\qtp_permissions.py -f TCWebPermissions.txt -d TST04MSV > C:\MSTestConfig\Permissions.log
@REM c:\python27\python.exe N:\perforce\Testing\MarkitWire_QTP\TestPermissions\Script\qtp_permissions.py -f TCWebPermissions.txt -d TST05MSV > C:\MSTestConfig\Permissions.log
@REM c:\python27\python.exe N:\perforce\Testing\MarkitWire_QTP\TestPermissions\Script\qtp_permissions.py -f TCWebPermissions.txt -d TST06MSV > C:\MSTestConfig\Permissions.log
@REM c:\python27\python.exe N:\perforce\Testing\MarkitWire_QTP\TestPermissions\Script\qtp_permissions.py -f TCWebPermissions.txt -d TST07MSV > C:\MSTestConfig\Permissions.log
@REM c:\python27\python.exe N:\perforce\Testing\MarkitWire_QTP\TestPermissions\Script\qtp_permissions.py -f TCWebPermissions.txt -d TST09MSV > C:\MSTestConfig\Permissions.log
@REM c:\python27\python.exe N:\perforce\Testing\MarkitWire_QTP\TestPermissions\Script\qtp_permissions.py -f TCWebPermissions.txt -d TST10MSV > C:\MSTestConfig\Permissions.log
@REM c:\python27\python.exe N:\perforce\Testing\MarkitWire_QTP\TestPermissions\Script\qtp_permissions.py -f TCWebPermissions.txt -d TST11MSV > C:\MSTestConfig\Permissions.log
@REM c:\python27\python.exe N:\perforce\Testing\MarkitWire_QTP\TestPermissions\Script\qtp_permissions.py -f TCWebPermissions.txt -d GLD00MSV > C:\MSTestConfig\Permissions.log
c:\python27\python.exe N:\perforce\Testing\MarkitWire_QTP\TestPermissions\Script\qtp_permissions.py -f N:\perforce\testing\MarkitWire_QTP\TestPermissions\Script\GrantLE2Users_022.txt -d TST02MSV > C:\MSTestConfig\GrantLE2Users_022.log
goto :EOF