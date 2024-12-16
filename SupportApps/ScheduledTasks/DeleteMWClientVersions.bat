TITLE Deleting MW Client Versions
@Echo Off

set SCRIPT_DIR=M:\MarkitWire_QTP\SupportApps\ScheduledTasks
@rem set SCRIPT_DIR=N:\Perforce\testing\MarkitWire_QTP\SupportApps\ScheduledTasks

c:\python27\python.exe %SCRIPT_DIR%\DeleteMWClientVersions.py --machineFile=%SCRIPT_DIR%\SmokeVMs.txt --keepVersionFile=%SCRIPT_DIR%\KeepVersions.txt
