TITLE Getting Available Space on C drive of all VMs
@Echo Off

@rem set SCRIPT_DIR=M:\MarkitWire_QTP\SupportApps\DirCleanUp
@rem set SCRIPT_DIR=C:\Perforce\testing\MarkitWire_QTP\SupportApps\DirCleanUp
set SCRIPT_DIR=C:\Shares\QTPEnv\MarkitWire_QTP\SupportApps\DirCleanUp

c:\python27\python.exe %SCRIPT_DIR%\GetVMFreeSpace.py --machineFile=%SCRIPT_DIR%\AllVMs.txt
