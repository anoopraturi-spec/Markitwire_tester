dim shell
set shell=createobject("wscript.shell")
Dim eTo 
Dim eAttach 
eTo = WScript.Arguments(0)
eAttach = WScript.Arguments(1)
shell.run  "M:\MarkitWire_QTP\SupportApps\blat307\full\blat_DiscCheckerMail.bat " & Chr(34) & eTo & Chr(34) &" " &  eAttach & " "
set shell=nothing
