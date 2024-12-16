set DATABASE=%1
set prefix=SWROBOT0
for /l %%f in (1, 1, 9) do call :doone %%f
set prefix=SWROBOT
for /l %%f in (10, 1, 20) do call :doone %%f
set prefix=MSWIN7TST00
for /l %%f in (1, 1, 9) do call :doone %%f
set prefix=MSWIN7TST0
for /l %%f in (10, 1, 90) do call :doone %%f
set prefix=MSWIN7TST00
for /l %%f in (1, 1, 9) do call :doone %%f
set prefix=MSWIN7TST0
for /l %%f in (10, 1, 10) do call :doone %%f
goto :end
 
:doone
call SetCommunity %prefix%%1
goto :EOF

:end


