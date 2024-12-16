set eto=nick.walker@markit.com
set efrom=%COMPUTERNAME%
set esubject="test subject"
set ebodyfile="\\ukrobot\QTPEnv\MarkitWire_QTP\SupportApps\ALMTools\ExecuteTestSet\Nick\ExecutionReport.txt"
call \\ukrobot\QTPEnv\MarkitWire_QTP\SupportApps\SendEmail\sendemail.bat
pause