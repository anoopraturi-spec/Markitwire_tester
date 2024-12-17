@Echo Off
Echo INFO    : ======================================
Echo INFO    : FileName = setup_CreditMatching.bat
Echo INFO    : Executing...
Echo INFO    : Using Client Version %1
Echo INFO    : Using Environment %2
Echo INFO    : Using Trade Dir %3
Echo INFO    : Using Trade Ext %4
Echo INFO    : ======================================
Echo INFO    : Check parameters
if %1x==x goto :usage
if %2x==x goto :usage
if %3x==x goto :usage
if %4x==x goto :usage
Echo INFO    : ======================================
Echo INFO    : Map drive
Net use M: \\ln17pdgtsapp01\QTPEnv
Echo INFO    : ======================================
Echo INFO    : Copying client files to local dir
x:
Call X:\Builds\PyCOM\PyCOM_CopyToLocal.bat %1
Echo INFO    : Creating junction from client files to C:\PyCOM
x:
Call X:\Builds\PyCOM\PyCOM_CreateJunction.bat %1

Echo INFO    : Copying pyapi.ini file to client dir
xcopy C:\Builds\PyCOM\%1\py_srcroot\pyapi.ini C:\Builds\PyCOM\%1\bin\ /Y /Q

Echo INFO    : ======================================
Echo INFO    : Copying Credit matching files

xcopy M:\MarkitWire_QTP\TestScripts\pyapi\test\api\credit_matching\runpy_CreditMatching.bat C:\PyCOM\bin\ /Y /Q /E
xcopy M:\MarkitWire_QTP\TestScripts\pyapi\test\api\credit_matching\SubmitMatching.py C:\PyCOM\py_srcroot\pyapi\test\api\credit_matching\ /Y /Q /E

cd /d c:\PyCOM\bin

Echo INFO    : ======================================
Echo INFO    : Credit_Matching script setup has completed.
Echo INFO    : ======================================
Echo INFO    : runpy_CreditMatching.bat file will now be executed...
Echo INFO    : Executing runpy_CreditMatching.bat
Call C:\PyCOM\bin\runpy_CreditMatching.bat %2 %3 %4
Echo INFO    : ======================================

Net use M: /delete
goto :EOF

:usage
echo "Usage: setup_CreditMatching.bat ClientVersion Environment TradeDir TradeExt"
echo "E.g.: setup_CreditMatching.bat SW_9_2A_116540 testvip03.ldn.sw.com C:\SWDML\Credit\ .xml.swdml.xml"
Pause