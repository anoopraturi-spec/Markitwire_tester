@Echo Off
Echo This file gets the API files from: \\filerc-hbx
Echo INFO    : --------------------------------------
Echo INFO    : Step 1: Getting all files for version
Echo INFO    : --------------------------------------
Echo INFO    : Getting pyapi files
Echo INFO    :



REM ###########################################################
REM			PYAPI Files Section
REM ###########################################################

Set filename=%1_pyapi_win_32.zip
Set filesrcpath=\\filerc-hbx\Builds$\%1\%filename%

Echo INFO    : Source      : %filesrcpath%
Echo INFO    : Destination : X:\Builds\PyCOM\%1
Echo INFO    :

If Exist X:\Builds\PyCOM\%1 goto donotrecreate
If Not Exist %filesrcpath% goto filenotexist

X:
cd X:\Builds\PyCOM
md %1
cd X:\Builds\PyCOM\%1
xcopy %filesrcpath% .

unzip -o %filename% -x sample_trades/*

del %filename%
Echo INFO	: Result      : Pass
Echo INFO    :

REM ###########################################################
REM			SWAPI Files Section
REM ###########################################################

Echo INFO    : --------------------------------------
Echo INFO    : Getting swapi files

Set filename=%1_api_win_32.zip
Set filesrcpath=\\filerc-hbx\Builds$\%1\%filename%

Echo INFO    : Source      : $filesrcpath%
Echo INFO    : Destination : X:\Builds\PyCOM\%1
Echo INFO    :

If Not Exist %filesrcpath% goto filenotexist

X:
cd X:\Builds\PyCOM
md %1
cd X:\Builds\PyCOM\%1
If Exist %filename% goto alreadyinprogress
xcopy %filesrcpath% .

unzip -o %filename%

del %filename%
Echo INFO    : Result      : Pass
Echo INFO    :

REM ###########################################################
REM			PyCOM Files Section
REM ###########################################################

Echo INFO    : --------------------------------------
Echo INFO    : Getting COM Python files

Set filename=PyCOM_src.zip
Set filesrcpath=X:\Builds\PyCOM\%filename%

Echo INFO    : Source      : X:\Builds\PyCOM\PyCOM_src.zip
Echo INFO    : Destination : X:\Builds\PyCOM\%1

If Not Exist %filesrcpath% goto filenotexist

X:
cd X:\Builds\PyCOM
md %1
cd X:\Builds\PyCOM\%1
If Exist %filename% goto alreadyinprogress
xcopy %filesrcpath% .

unzip -o %filename%

del %filename%
Echo INFO    : Result      : Pass
Echo INFO    :

REM ###########################################################
REM			pyapi.ini File Section
REM ###########################################################

Echo INFO    : --------------------------------------
Echo INFO    : Copying pyapi.ini file

xcopy X:\Builds\PyCOM\pyapi.ini X:\Builds\PyCOM\%1\py_srcroot\

Echo INFO    : Result      : Pass
Echo INFO    :

REM ###########################################################
REM			sw_api.h File Section
REM ###########################################################

Echo INFO    : --------------------------------------
Echo INFO    : Parsing sw_api.h file
X:
cd X:\Builds\PyCOM
cd %1
cd sw_api_inc
c:\python27\pycparser-2.04\utils\cpp.exe sw_api.h X:\Builds\PyCOM\%1\qtp\sw_api.h
Echo INFO    : Result      : Pass
Echo INFO    :

Echo INFO    : --------------------------------------
Echo INFO    : copy run_debug.bat file
X:
cd X:\Builds\PyCOM
cd %1
cd qtp
copy X:\Builds\PyCOM\run_debug.bat X:\Builds\PyCOM\%1\qtp\run_debug.bat
Echo INFO    : Result      : Pass
Echo INFO    :

X:
cd X:\Builds\PyCOM
goto finalreport

:donotrecreate
Echo INFO    : Result      : Pass 
Echo INFO    : Detail      : The dir X:\Builds\PyCOM\%1 exists - will not overwrite
Echo INFO    : --------------------------------------
If Exist X:\Builds\PyCOM\%1\%1_pyapi_win_32.zip goto alreadyinprogress
If Exist X:\Builds\PyCOM\%1\%1_api_win_32.zip goto alreadyinprogress
goto end

:alreadyinprogress
Echo INFO    : Result      : Warning
Echo INFO    : Detail      : The file X:\Builds\PyCOM\%1\*.zip exists already so someone is currently un-zipping it, please wait
Echo INFO    : --------------------------------------
set result=Warning - The file X:\Builds\PyCOM\%1\*.zip exists already so someone is currently un-zipping it, please wait
goto end


:filenotexist
Echo INFO    : Result      : Failure 
Echo INFO    : Detail      : The file %filesrcpath% does not exist, unable to get required files
Echo INFO    : --------------------------------------
set result=Failure - The file %filesrcpath% does not exist, unable to get required files
goto end

:finalreport
Echo INFO    :
Echo INFO    : --------------------------------------
Echo INFO    : Step 1 Overall Result :   Pass
Echo INFO    : --------------------------------------
Echo INFO    :
echo %Date% %time% %username% %Computername% - got build - X:\Builds\PyCOM\%1\ >> PyCOM_GetVersionX.log
goto end

:end
REM pause