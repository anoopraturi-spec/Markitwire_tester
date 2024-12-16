@echo off
echo c:\Login.bat
echo history - updated on 24/03/2014 for name change of filerd-hbx to filerc-hbx
echo .

echo Mapping Network Drives
net use z: /delete > null:
net use z: \\ln17pdgtsapp01\Testing Welcome5 /USER:Markit\MSERV-MWTestUser
net use x: /delete > null:
net use x: \\ln17pdgtsapp01\Testing Welcome5 /USER:Markit\MSERV-MWTestUser
net use w: \\filerc-wyn\robots Welcome5 /USER:Markit\MSERV-MWTestUser
net use y: \\filerc-hbx\BUILDS$ Welcome5 /USER:Markit\MSERV-MWTestUser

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