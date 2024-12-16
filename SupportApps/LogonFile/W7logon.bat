@echo off
echo c:\Login.bat
echo history - updated on 24/03/2014 for name change of filerd-hbx to filerc-hbx
echo history - updated on 10/04/2014 to insert a scheduled task for dir clean up
echo .

echo Mapping Network Drives
net use m: /delete > NUL
net use m: \\markit.partners\DFS\UK\Shared\ukrobot\ReleaseArea Welcome5 /USER:Markit\MSERV-MWTestUser /persistent:no
net use z: /delete > NUL
net use z: \\markit.partners\DFS\UK\Shared\ukrobot\Testing Welcome5 /USER:Markit\MSERV-MWTestUser /persistent:no
net use x: /delete > NUL
net use x: \\markit.partners\DFS\UK\Shared\ukrobot\Testing Welcome5 /USER:Markit\MSERV-MWTestUser /persistent:no
net use w: /delete > NUL
net use w: \\lon7netappdv01-cifs2\robots Welcome5 /USER:Markit\MSERV-MWTestUser /persistent:no
net use y: /delete > NUL
net use y: \\lon7netappdv01-cifs1\builds$\candidates Welcome5 /USER:Markit\MSERV-MWTestUser /persistent:no

echo Adding DirCleanUp scheduled task
schtasks.exe /Create /S "localhost" /RU "%computername%\robot" /RP Machine1 /TN DirCleanUp /XML C:\MSTestConfig\DirCleanUp.xml

echo .
echo Setting Time from filerc-wyn 
net time \\lon7netappdv01-cifs2\robots /set /yes
echo .
echo Turning on client logging
mkdir C:\logs
setx SW_TRACE_FILE C:\logs
setx SW_TRACE_FLUSH 1
echo .
echo All Done...   (this window will self destruct in 10 minutes)
x:\TestUtils\sleep 600