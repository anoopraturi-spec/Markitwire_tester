echo Update VM's with DirCleanUp script

echo are you sure you want to copy DirCleanUp.py to all VM's
pause

dir B:\ > nul
net use B: /delete

set prefix=lon14mstst00
for /l %%f in (1, 1, 9) do call :doone %%f

set prefix=lon14mstst0
for /l %%f in (10, 1, 30) do call :doone %%f

set prefix=mswin7tst00
for /l %%f in (1, 1, 9) do call :dowin7 %%f

set prefix=mswin7tst0
for /l %%f in (10, 1, 80) do call :dowin7 %%f

goto :end
 
:doone
net use B: \\%prefix%%1\c$ Machine1 /user:%prefix%%1\robot
echo Copying DirCleanUp.py to %prefix%%1
xcopy DirCleanUp.py B:\MSTestConfig\ /Y /R
dir B:\ > nul
net use B: /delete
goto :EOF

:dowin7
net use B: \\%prefix%%1\c$ Machine1 /user:%prefix%%1\robot
echo Copying DirCleanUp.py to %prefix%%1
xcopy DirCleanUp.py B:\MSTestConfig\ /Y /R
echo Copying DirCleanUp.xml to %prefix%%1
xcopy DirCleanUp.xml B:\MSTestConfig\ /Y /R
dir B:\ > nul
net use B: /delete
goto :EOF

:end
pause



