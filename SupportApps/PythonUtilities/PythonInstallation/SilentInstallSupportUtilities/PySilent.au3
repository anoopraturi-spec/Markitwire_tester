
; ----------------------------------------------------------------------------
; Set up our defaults/Variables
; ----------------------------------------------------------------------------

AutoItSetOption("WinTitleMatchMode", 1)
;$dir="X:\_Applications\PyCOM"			;Installation directory
$SF1="X:\_Applications\PyCOM\lxml-2.3.win32-py2.7.exe"			;Setup file for lxml
$SF2="X:\_Applications\PyCOM\pywin32-216.win32-py2.7.exe"
$SF3="X:\_Applications\PyCOM\WMI-1.4.6.win32.exe"


Func _WinWaitActivate($title,$text,$timeout=0)
	WinWait($title,$text,$timeout)
	If Not WinActive($title,$text) Then WinActivate($title,$text)
	WinWaitActive($title,$text,$timeout)
EndFunc

; ----------------------------------------------------------------------------
; Script Start
; ----------------------------------------------------------------------------

Opt("WinWaitDelay", 100)
Opt("WinTitleMatchMode",4)
Opt("WinDetectHiddentext",1)
;Opt('MouseCoordMode',0)

;Installing LXML
Run($SF1)


_WinWaitActivate("Setup","This Wizard will install lxml")
Send("!n")
;MouseClick("left",449,357,1)
_WinWaitActivate("Setup","Python 2.7 is requir")
Send("!n")
;MouseClick("left",449,357,1)
_WinWaitActivate("Setup","Click Next to begin ")
Send("!n")
;MouseClick("left",449,357,1)
_WinWaitActivate("Setup","Click the Finish but")
Send("{ENTER}")
;MouseClick("left",449,357,1)


;Installing PyWIN
Opt("WinWaitDelay", 100)
Run($SF2)
_WinWaitActivate("Setup","This Wizard will install pywin32")
Send("!n")
;MouseClick("left",449,357,1)
_WinWaitActivate("Setup","Python 2.7 is requir")
Send("!n")
;MouseClick("left",449,357,1)
_WinWaitActivate("Setup","Click Next to begin ")
Send("!n")
;MouseClick("left",449,357,1)
_WinWaitActivate("Setup","Postinstall script finished")
Send("{ENTER}")
;MouseClick("left",449,357,1)


;Installing WMI
Opt("WinWaitDelay", 100)
Run($SF3)

_WinWaitActivate("Setup","This Wizard will ins")
Send("!n")
_WinWaitActivate("Setup","Select python instal")
Send("!n")
_WinWaitActivate("Setup","Click Next to begin ")
Send("!n")
_WinWaitActivate("Setup","Click the Finish but")
Send("{ENTER}")


;####################################################################











