echo Update VM's with login.bat file

echo are you sure you want to replace login.bat on all VM's
pause

dir B:\ > nul
net use B: /delete

set prefix=LNP6QAMSAT2G00
for /l %%f in (1, 1, 9) do call :dowin7 %%f

set prefix=LNP6QAMSAT2G0
for /l %%f in (10, 1, 65) do call :dowin7 %%f

set prefix=LNP6QAMSAT4G00
for /l %%f in (1, 1, 9) do call :dowin7 %%f

set prefix=LNP6QAMSAT4G0
for /l %%f in (10, 1, 45) do call :dowin7 %%f

goto :end


:dowin7
net use B: \\%prefix%%1\c$ Machine1 /user:%prefix%%1\robot
echo Copying file to %prefix%%1
xcopy W7logon.bat "B:\Users\robot\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Startup\W7logon.bat" /Y /R
dir B:\ > nul
net use B: /delete
goto :EOF

:end
pause



