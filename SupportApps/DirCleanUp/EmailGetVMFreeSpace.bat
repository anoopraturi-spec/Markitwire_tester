
set resultFile=%1
set resultFile=%resultFile:"=%&
set eFrom=noreply@markit.com
set eTo=stephen.swannell@markitserv.com
set eSubject="Auto Generated Email: Automation VM - Available Disk Space Results"
set eAttach=%resultFile%
set eBody="Scan attached file for low disk space"

SETLOCAL EnableDelayedExpansion


M:\MarkitWire_QTP\SupportApps\blat307\full\blat.exe -server uksmtp.markit.partners -f %eFrom% -t %eTo% -subject %eSubject% -body %eBody% -attach %eAttach%
