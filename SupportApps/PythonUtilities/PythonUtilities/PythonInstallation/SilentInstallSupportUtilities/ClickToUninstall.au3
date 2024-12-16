#Region ;**** Directives created by AutoIt3Wrapper_GUI ****
#AutoIt3Wrapper_Res_requestedExecutionLevel=asInvoker
#EndRegion ;**** Directives created by AutoIt3Wrapper_GUI ****
AutoItSetOption("WinTitleMatchMode", 1)

Opt("WinWaitDelay", 100)
Opt("WinTitleMatchMode",4)
Opt("WinDetectHiddentext",1)

Func _WinWaitActivate($title,$text,$timeout=0)
	WinWait($title,$text,$timeout)
	If Not WinActive($title,$text) Then WinActivate($title,$text)
	WinWaitActive($title,$text,$timeout)
EndFunc

Opt("WinWaitDelay", 100)
_WinWaitActivate("Please confirm","Are you sure you wan")
Send("{ENTER}")
Opt("WinWaitDelay", 100)
_WinWaitActivate("Uninstall Finished!","")
Send("{ENTER}")

Exit