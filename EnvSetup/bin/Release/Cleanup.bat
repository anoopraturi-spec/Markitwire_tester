echo Update multiple VMs with logon.bat file

rem set prefix=lon14mstst00

rem set prefix=mswin7tst00

dir B:\ > nul
net use B: /delete

set prefix=lon14mstst0
for /l %%f in (11, 1, 90) do call :doone %%f

goto :end
 
:doone
net use B: \\%prefix%%1\c$ robot /user:%prefix%%1\robot
echo Deleting Builds Dir
rmdir /s /q "C:\Builds"

echo Deleting TraderClient Dir
rmdir /s /q "C:\TraderClient"

dir B:\ > nul
net use B: /delete
goto :EOF

:end
pause



