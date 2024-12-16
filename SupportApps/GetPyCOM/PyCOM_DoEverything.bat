@Echo Off
Echo INFO    : ======================================
Echo INFO    : Summary - %date% - %time%
Echo INFO    : PyCOM Directory Configuration
Echo INFO    : ======================================
Echo INFO    :
Echo INFO    : Client Version     : %1
Echo INFO    :
set result=Pass
mkdir C:\MSTestConfig\
Call X:\Builds\PyCOM\PyCOM_GetVersionX.bat %1 >> C:\MSTestConfig\PyCOM_cfg.log
x:
Call X:\Builds\PyCOM\PyCOM_CopyToLocal.bat %1 >> C:\MSTestConfig\PyCOM_cfg.log
x:
Call X:\Builds\PyCOM\PyCOM_CreateJunction.bat %1 >> C:\MSTestConfig\PyCOM_cfg.log

Echo INFO    :
Echo INFO    : ======================================
Echo INFO    : Overall Result : %result%
Echo INFO    : ======================================
