Echo -----Creating Many Communities--------

set prefix=TST0
set DataBase=GLD07MSV
for /l %%f in (51, 1, 80) do call :doone %%f
goto :end

:doone
call pycommunity.py %DataBase% %prefix%%1
goto :EOF

:end
Echo ------Finished creating Many Communities------
