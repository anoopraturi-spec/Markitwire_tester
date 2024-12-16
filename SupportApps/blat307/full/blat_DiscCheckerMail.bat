set efrom=lalit.singh@markitserv.com
set eto=%~1%
set eattach=%2%
set esubject="Auto generated e mail: Smoke VMs with less disk space"
set ebody="Hi,Please find the attached list of smoke machines having free disk space less than 1 GB, Automation team MarkitSERV"

M:\MarkitWire_QTP\SupportApps\blat307\full\blat.exe -attach %eattach% -server uksmtp.markit.partners -f %efrom% -t %eto% -subject %esubject% -body %ebody%

::pause
