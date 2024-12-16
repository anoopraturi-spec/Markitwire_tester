TITLE Executing GetEmail
@echo off

rem %1 = username
rem %2 = password
rem %3 = deleteemails
rem %4 = logfile
rem %5 = xmlfile

if %1x==x goto :usage

:Execute python script

c:\python27\python.exe M:\MarkitWire_QTP\SupportApps\GetEmail\GetEmail.py %1 %2 %3 > %4 %5

goto :EOF

:usage
echo.
echo.
echo Usage: ExecuteGetEmail.bat username password  deleteemails logfile xmlfile
echo.
echo E.g.: ExecuteGetEmail.bat test002eua1 test002eua1 False Email.log Email.xml
echo.