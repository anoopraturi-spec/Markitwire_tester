TITLE Running Keyword Framework UnitTests with Coverage enabled

set MODULE=%1

set COVERAGE_OUTPUT_DIR=N:\Perforce\testing\MarkitWire_QTP\Auto_Python\KeywordTest\tests\Coverage

IF EXIST %COVERAGE_OUTPUT_DIR% (
    rmdir %COVERAGE_OUTPUT_DIR% /s /q
)

set PYTHONPATH=%PYTHONPATH%;N:\Perforce\testing\MarkitWire_QTP\Auto_Python\KeywordTest

if "%MODULE%" == "" (
	C:\Python27\Scripts\coverage.exe run --branch N:\Perforce\testing\MarkitWire_QTP\Auto_Python\KeywordTest\tests\test.py
)else (
	C:\Python27\Scripts\coverage.exe run --branch N:\Perforce\testing\MarkitWire_QTP\Auto_Python\KeywordTest\tests\test.py --module=%MODULE%
)

C:\Python27\Scripts\coverage.exe html -d %COVERAGE_OUTPUT_DIR%

Start %COVERAGE_OUTPUT_DIR%\index.html

Call N:\Perforce\testing\MarkitWire_QTP\Auto_Python\KeywordTest\complexity.bat