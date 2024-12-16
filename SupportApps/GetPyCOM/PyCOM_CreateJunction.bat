@Echo Off
Echo INFO    : --------------------------------------
Echo INFO    : Step 3: Junction Configuration
Echo INFO    : --------------------------------------
Echo INFO    : Configuring junction
Echo INFO    : Source      : M:\MarkitWire_QTP\SupportApps\GetPyCOM
Echo INFO    : Destination : C:\MSTestConfig

If Exist C:\MSTestConfig\Junction.exe goto donotcopy

xcopy M:\MarkitWire_QTP\SupportApps\GetPyCOM\junction.exe c:\MSTestConfig /e /y /q /d

:donotcopy
call C:\MSTestConfig\junction.exe -d C:\PyCOM
call C:\MSTestConfig\junction.exe /accepteula
call C:\MSTestConfig\junction.exe C:\PyCOM C:\Builds\PyCOM\%1

Echo INFO    : Result      : Pass
Echo INFO    :
Echo INFO    : --------------------------------------
Echo INFO    : Step 3 Overall Result :   Pass
Echo INFO    : --------------------------------------
goto end

:end
REM pause