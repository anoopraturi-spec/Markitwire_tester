@Echo Off
rem ======================================================================
rem  This script is used to get the amount of available disk space on the C drive
rem ======================================================================
rem Usage:
rem param1 - PCName
rem param2 - Username
rem param3 - Password

set TASK_PC=%1
set MAP_LETTER=L

rem Define user to map drive as
if [%2]==[] (
    set USERNAME=robot
) else (
    set USERNAME=%2
)
@echo Connecting using user %USERNAME%

rem Define password of user above
if [%3]==[] (
    set PASSWORD=Machine1
) else (
    set PASSWORD=%3
)

rem Set up the remote path - assuming it is sharable
set MAP_DIR=\\%TASK_PC%\c$

rem Unmount any existing L mapping
net use %MAP_LETTER%: /delete 2>nul

rem Mount the remote path to Q drive
net use %MAP_LETTER%: %MAP_DIR% %PASSWORD% /USER:%TASK_PC%\%USERNAME%

for /f "tokens=3 delims= " %%a in ('"dir %MAP_LETTER%:\|find "bytes free""') do set free=%%a
set free=%free:,=%&         rem eliminate commas in number
set free=%free:.=%&         rem eliminate dots in number
set free=%free:~0,-6%&    rem divide by 1000 by cutting off the last 3 digits
@echo Available disk space on %TASK_PC% is %free% MB

rem Unmount the Q mapping
net use L: /delete >nul

exit %free%