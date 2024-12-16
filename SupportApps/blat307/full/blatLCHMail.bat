set efrom=MarkitSERVAutomation@markit.com
set eto=%~1%
set eattach=%2%
set esubject="Auto generated LCH mail with Exported Production deals attached"
set ebody="Hi,Please find the attached Exported deals of production user. This is an automated email, Please contact lalit.singh@markit.com for further information.Have a great day, Automation team MarkitSERV"

M:\MarkitWire_QTP\SupportApps\blat307\full\blat.exe -attach %eattach% -server uksmtp.markit.partners -f %efrom% -t %eto% -subject %esubject% -body %ebody%

::pause
