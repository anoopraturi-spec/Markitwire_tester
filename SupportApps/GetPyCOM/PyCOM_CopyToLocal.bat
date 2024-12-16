@Echo Off
Echo INFO    : --------------------------------------
Echo INFO    : Step 2: Copying files to Required Dir
Echo INFO    : --------------------------------------
Echo INFO    : Copying all PyCOM files
Echo INFO    : Source      : X:\Builds\PyCOM\%1
Echo INFO    : Destination : C:\Builds\PyCOM\%1

rem If Exist C:\Builds\PyCOM\%1 goto donotrecreate
rem NW comment - altered batch file so it each time it copies only newer files it finds,
rem NW comment - so files get updated if updated and we dont end up with bad files left on vm's

C:
cd \
md Builds
cd C:\Builds
md PyCOM
cd C:\Builds\PyCOM
md %1
cd C:\Builds\PyCOM\%1
xcopy X:\Builds\PyCOM\%1 /e /y /q /d
x:

Echo INFO	: Result      : Pass
Echo INFO	:
goto end

:donotrecreate
Echo INFO	: Result      : Pass
Echo INFO	: Detail      : The dir C:\Builds\PyCOM\%1 exists - will not overwrite
Echo INFO	: --------------------------------------
goto end

:finalreport
Echo INFO    : --------------------------------------
Echo INFO    : Step 2 Overall Result :   Pass
Echo INFO    : --------------------------------------

:end
REM pause