@Echo Off

@REM Create a variable for script location. keeps things tidy
set SCRIPT_DIR=C:\Perforce\testing\MarkitWire_QTP\SupportApps\pyValidateXML

@Echo On

@REM Run Method #1: Specify individual file details in batch file
c:\python27\python.exe %SCRIPT_DIR%\pyValidateXML.py -f X:\QTPEnv\MarkitWire_QTP\TradeData\SWDML\SingleCurrencyInterestRateSwap\4_2\42_IRS_DKK.xml.swdml.xml -x C:\Perforce\dev\api\files -o C:\MSTestConfig\Validation_Output.txt -t swdml -l C:\MSTestConfig\pyValidateXML.log
c:\python27\python.exe %SCRIPT_DIR%\pyValidateXML.py -f X:\QTPEnv\MarkitWire_QTP\TradeData\SWDML\SingleCurrencyInterestRateSwap\4_2\FAIL_42_IRS_DKK.xml.swdml.xml -x C:\Perforce\dev\api\files -o C:\MSTestConfig\Validation_Output.txt -t swdml -l C:\MSTestConfig\pyValidateXML.log
c:\python27\python.exe %SCRIPT_DIR%\pyValidateXML.py -f X:\QTPEnv\MarkitWire_QTP\TradeData\SWDML\SingleCurrencyInterestRateSwap\4_2\XSD_42_IRS_DKK.xml.swdml.xml -x C:\Perforce\dev\api\files -o C:\MSTestConfig\Validation_Output.txt -t swdml -l C:\MSTestConfig\pyValidateXML.log

@REM Run Method #2: Specify directory details in batch file
c:\python27\python.exe %SCRIPT_DIR%\pyValidateXML.py -f X:\QTPEnv\MarkitWire_QTP\TradeData\SWDML\SingleCurrencyInterestRateSwap\4_2 -x C:\Perforce\dev\api\files -o C:\MSTestConfig\Validation_Output.txt -t swdml -l C:\MSTestConfig\pyValidateXML.log


