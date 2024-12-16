TITLE Executing Permissions Setup
@echo off

rem %1 = permfilepath
rem %2 = databasename
rem %3 = outputlogfilepath

if %1x==x goto :usage

:Execute python script

c:\python27\python.exe \\ukrobot\qtpenv\MarkitWire_QTP\TestPermissions\Script\qtp_permissions.py -f %1 -d %2 > %3

goto :EOF

:usage
echo.
echo.
echo Usage: ExecutePermissions.bat FullPathToPermissionsFile DatabaseName
echo.
echo E.g.: ExecutePermissions.bat C:\MSTestConfig\QTP_Permissions.txt TST01MSV
echo.