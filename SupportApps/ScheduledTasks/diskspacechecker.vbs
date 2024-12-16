Set wshShell = CreateObject("Wscript.Shell")
Set objFileToWrite = CreateObject("Scripting.FileSystemObject").OpenTextFile(WScript.Arguments(2),8, True)
Dim iOneGB
iOneGB=2.0
Dim iAvailableSpace 
iAvailableSpace=WScript.Arguments(0)/(1024*1024*1024)

If iAvailableSpace <= iOneGB Then
	objFileToWrite.WriteLine("Free Space on "+WScript.Arguments(1)+" is : " + Cstr(iAvailableSpace) +" GB")
	objFileToWrite.Close
	Set objFileToWrite = Nothing
	WScript.Quit(1)
End If
