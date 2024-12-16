@echo off
setlocal ENABLEDELAYEDEXPANSION
set logFile=C:\temp\GetFreeDiskSpace.txt
set logFile1=C:\temp\GetFreeDiskSpace_temp.txt
del %logFile%
del %logFile1%
set homedir=C

set prefix=lon14mstst00
for /l %%f in (1, 1, 9) do call :doone %%f
set prefix=lon14mstst05
for /l %%f in (0, 1, 5) do call :doone %%f
set prefix=lon14mstst0
for /l %%f in (83, 1, 83) do call :doone %%f
del %logFile1%
for %%R in (%logFile%) do if not %%~zR lss 1 cscript M:\MarkitWire_QTP\SupportApps\ScheduledTasks\emaildiskcheckfile.vbs "MSERV-MarkitWireAutomatedTesting@markit.com" "%logFile%"

goto :end 

:doone
set machine=%prefix%%1
for /f "delims=" %%i in ("psexec \\%prefix%%1.markit.partners cmd /%homedir% dir %homedir%:\| findstr /%homedir%:"bytes free"") do (
set output=%%i
)

%output%>%logFile1%
set /p freespace=<%logFile1%
set freespace=%freespace:*Dir(s)=%
set freespace=%freespace:bytes free=%
set freespace=%freespace: =%
set freespace=%freespace:,=%
cscript M:\MarkitWire_QTP\SupportApps\ScheduledTasks\diskspacechecker.vbs %freespace% "%machine%" "%logFile%"

goto :EOF

:end
