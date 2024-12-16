@echo off
echo c:\Login.bat
echo history - updated on 24/03/2014 for name change of filerd-hbx to filerc-hbx
echo history - updated on 10/04/2014 to insert a scheduled task for dir clean up
echo .

echo Mapping Network Drives
net use z: /delete > NUL
net use z: \\ln17pdgtsapp01\Testing Welcome5 /USER:Markit\MSERV-MWTestUser
net use x: /delete > NUL
net use x: \\ln17pdgtsapp01\Testing Welcome5 /USER:Markit\MSERV-MWTestUser
net use w: \\filerc-wyn\robots Welcome5 /USER:Markit\MSERV-MWTestUser
net use y: \\filerc-hbx\BUILDS$ Welcome5 /USER:Markit\MSERV-MWTestUser

echo Adding DirCleanUp scheduled task
schtasks.exe /create /tn DirCleanUp /tr "C:\Python27\python.exe C:\MSTestConfig\DirCleanUp.py" /sc weekly /d SUN /st 01:00:00 /u %COMPUTERNAME%\robot /p Machine1 /s \\%COMPUTERNAME%

echo .
echo Setting Time from filerc-wyn 
net time \\filerc-wyn /set /yes
echo .
echo Turning on client logging
mkdir C:\logs
setx SW_TRACE_FILE C:\logs
setx SW_TRACE_FLUSH 1
echo .
echo All Done...   (this window will self destruct in 10 minutes)
x:\TestUtils\sleep 600