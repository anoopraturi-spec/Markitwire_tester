TITLE Uploading Client Logs
@echo off

if %1x==x goto :usage

c:\python27\python.exe M:\MarkitWire_QTP\Logs\Scripts\UploadLogs.py > %1

goto :EOF

:usage
echo.
echo.
echo Usage: UploadLogs.bat
echo.
echo E.g.: UploadLogs.bat
echo.