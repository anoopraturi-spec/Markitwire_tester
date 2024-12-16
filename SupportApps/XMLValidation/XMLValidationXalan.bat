TITLE Validating XML File
@echo off

rem %1 = sourceXML
rem %2 = xsd

if %1x==x goto :usage

:validate_xml
Echo Performing validation
@Echo On
M:\MarkitWire_QTP\SupportApps\XMLValidation\Xalan\xalan.exe -v -o C:\MSTestConfig\XMLValidationOutput.txt %1 %2
@Echo Off

goto :EOF

:usage
echo.
echo.
echo Usage: XMLValidationXalan sourceXmlFile stylesheetXsdFile
echo.
