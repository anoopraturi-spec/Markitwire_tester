' ExecutePyapiTestUsingVBS [VBScript]
' Created by Application Lifecycle Management
' 18/09/2012 11:03:30
' ====================================================
Public oTDC
Public gsALMHost
Public gsALMUserName
Public gsALMPassword
Public gsALMDomain
Public gsALMProject
Public gsRunEnvironment
Public gsServerMajorVersion
Public gsServerBuild
Public gsAPIClientVersion
Public gsTMSServer
Public gsTMSServerPort
Public gsDatabase
Public gsOutputFile
Public gsNow
Public gsDebugLog

Function RunALMSQLQuery(sSQL)
'# ------------------------------------------------------------------------
'#  This routine executes SQL against ALM DB and returns result
'# ------------------------------------------------------------------------
    On Error Resume Next
    Dim oTDCCommand

    Set oTDCCommand = oTDC.Command
    oTDCCommand.CommandText = sSQL
    Set RunALMSQLQuery = oTDCCommand.Execute
End Function

Function ReplaceSubStr(strng, oldCh, newCh)
'# ------------------------------------------------------------------------
'#  This routine returns strng with all instances of oldCh replaced with newCh
'# ------------------------------------------------------------------------
    Dim cpy, i
    cpy = strng
    i = 1
    do while 1
        i = InStr(i, cpy, oldCh)
        if i = 0 then
            ReplaceSubStr = cpy
            exit function
        end if
        cpy = Left(cpy, i-1) & newCh & Mid(cpy, i + len(oldCh))
        i = i + len(newCh) - len(oldCh) + 1
    loop
End Function        'ReplaceSubStr

Function ConvertEnvironmentName()
'# ------------------------------------------------------------------------
'#  This routine replaces the characters & and space for _
'# ------------------------------------------------------------------------
    On Error Resume Next
    Dim localEnv

    localEnv = gsRunEnvironment
    localEnv = ReplaceSubStr(localEnv, " ", "_")
    localEnv = ReplaceSubStr(localEnv, "&", "_")
    ConvertEnvironmentName = localEnv
End Function

Function JoinPath(sPath, sFile)
	If Right(sPath,1) = "\" Then
		sPath = Left(sPath, Len(sPath)-1)
	End If
	
	If Left(sFile,1) = "\" Then
		sFile = Mid(sFile,2)
	End If

	JoinPath = sPath & "\" & sFile
End Function

Function ExpandPath(sPath, sFile)
	' If the file already contains the path then don't expand it out
	If InStr(sFile, sPath) > 0 Then
		ExpandPath = sFile
	Else
		ExpandPath = JoinPath(sPath, sFile)
	End If
End Function

Function FullFilePath(sFile, sQTPArea)
	Select Case sQTPArea
	Case "Release"
		FullFilePath = ExpandPath("M:\MarkitWire_QTP", sFile)
	Case "LocalN"
		FullFilePath = ExpandPath("N:\Perforce\testing\MarkitWire_QTP", sFile)
	Case "LocalC"
		FullFilePath = ExpandPath("C:\Perforce\testing\MarkitWire_QTP", sFile)
	Case Else
		FullFilePath = sFile
	End Select
End Function

Function ExecutePyAPITest(CurrentTestSet, CurrentTSTest, CurrentRun)
'# ------------------------------------------------------------------------
'#  This routine executes the specific pyapi test and sets the results in ALM
'# ------------------------------------------------------------------------
    On Error Resume Next

    Dim oTDCRecordSet, oWshShell, oShell
    Dim sTSCycleID, sSQL, sXMLFile, sXPath, sResult, sFullCmd, sPCName, sTimestamp, sOutputLog, sGetCliVerLog, sGetCliVerResult, sTestProcess, sQTPArea
    Dim iResult

    sXMLFile = "M:\MarkitWire_QTP\EnvSetup\bin\Release\config.xml"

    '# Locate the specific TestSet required
    LogMessage "INFO  : Executing TestSet Name=" & CurrentTestSet.Name
    LogMessage "INFO  : ------------------------------------------------"

    '# This enables database to update immediately when the field value changes
    CurrentTestSet.AutoPost = True
    sTSCycleID = CurrentTestSet.Field("CY_ASSIGN_RCYC").ID
    LogMessage "INFO  : Got TestSet Cycle=" & sTSCycleID
    sSQL = "Select RL.REL_USER_01,RL.REL_USER_02,RL.REL_USER_03 From Releases RL Where RL.REL_ID = (Select RCY.RCYC_PARENT_ID from RELEASE_CYCLES RCY where RCY.RCYC_ID = " & sTSCycleID & ")"
    Set oTDCRecordSet = RunALMSQLQuery(sSQL)
    If oTDCRecordSet.RecordCount > 0 Then
        LogMessage "INFO  : Getting Run Environment Values from Cycle=" & sTSCycleID
        '# Get Run Environment Value (E.g. T&H Rig 1) Then get other Env details based on it
        gsRunEnvironment = oTDCRecordSet.FieldValue("REL_USER_02")
        LogMessage "INFO  : Run Environment=" & gsRunEnvironment
        sXPath = "//config/platforms/platform[description = " & chr(34) & gsRunEnvironment & chr(34) & "] /tmsServer"
        gsTMSServer = ReadFromXML(sXMLFile, sXPath)
        LogMessage "INFO  : TMS Server Address=" & gsTMSServer
        sXPath = "//config/platforms/platform[description = " & chr(34) & gsRunEnvironment & chr(34) & "] /tmsServerPort"
        gsTMSServerPort = ReadFromXML(sXMLFile, sXPath)
        LogMessage "INFO  : TMS Server Port=" & gsTMSServerport
        sXPath = "//config/platforms/platform[description = " & chr(34) & gsRunEnvironment & chr(34) & "] /database"
        gsDatabase = ReadFromXML(sXMLFile, sXPath)
        LogMessage "INFO  : Database Name=" & gsDatabase

        gsServerBuild = oTDCRecordSet.FieldValue("REL_USER_03")
        LogMessage "INFO  : Server Build=" & gsServerBuild
        gsServerMajorVersion = oTDCRecordSet.FieldValue("REL_USER_01")
        LogMessage "INFO  : Server Major Version=" & gsServerMajorVersion
    Else
        '# Error
        LogMessage "ERROR : SQL Query to get Release Info returned 0 Records."
    End If

    sSQL = "Select RCY.RCYC_USER_02 from RELEASE_CYCLES RCY where RCY.RCYC_ID = " & sTSCycleID
    Set oTDCRecordSet = RunALMSQLQuery(sSQL)
    If oTDCRecordSet.RecordCount > 0 Then
        gsAPIClientVersion = oTDCRecordSet.FieldValue("RCYC_USER_02")
        LogMessage "INFO  : API Client Version=" & gsAPIClientVersion
    Else
        '# Error
        LogMessage "ERROR : SQL Query to get Release Cycle Info returned 0 Records."
    End If

    LogMessage "INFO  : "
    LogMessage "INFO  : ------------------------------------------------"
    LogMessage "INFO  : TestInstance Name=" & CurrentTSTest.Name
    LogMessage "INFO  : TestInstance Status (Pre-Execution)=" & CurrentTSTest.Field("TC_STATUS")
    LogMessage "INFO  : TestInstance MWTestName=" & CurrentTSTest.Field("TC_USER_01")
    LogMessage "INFO  : TestInstance MWTestProcess=" & CurrentTSTest.Field("TC_USER_03")
    LogMessage "INFO  : TestInstance MWPythonPattern=" & CurrentTSTest.Field("TC_USER_19")
	LogMessage "INFO  : TestInstance MWQTPArea=" & CurrentTSTest.Field("TC_USER_11")
	
	sTestProcess = CurrentTSTest.Field("TC_USER_03")
	
	sQTPArea = CurrentTSTest.Field("TC_USER_11")
	
	sTestProcess = FullFilePath(sTestProcess, sQTPArea)
	
	LogMessage "INFO  : TestProcess full path =" & sTestProcess
	
    '# Get info ready for creating output logs - python scripts redirect stdout to tehse files
    Set oShell = CreateObject( "WScript.Shell" )
    sPCName = oShell.ExpandEnvironmentStrings("%ComputerName%")
    Set oShell = Nothing
    sTimestamp = Replace(Replace(Replace(gsNow,"/","-"),":",".")," ", "_")

    LogMessage "INFO  : Configuring Client Files for version=" & gsAPIClientVersion
    sGetCliVerLog = "\\lon7netappdv01-cifs2\robots\Logs\" & sPCName & "\PythonLogs\" & sTimestamp & "_GetClientVersion_DebugLog.txt"
    Set oWshShell = CreateObject ("Wscript.shell")
    sFullCmd = "C:\Python27\Python.exe M:\MarkitWire_QTP\SupportApps\GetClientFiles\GetClientVersion.py --sw_version=" & gsAPIClientVersion & " --bits=32 --loc=C:\Clients --type API --redo=False --logFile=" & sGetCliVerLog
    LogMessage "INFO  : Execution cmd=" & sFullCmd
    iResult = oWshShell.Run(sFullCmd, 1, True)
    If Err.Number <> 0 Then
        LogMessage "ERROR : [" & Err.Number & "] : " & Err.Description
        sGetCliVerResult = "Failed"
    Else
        sGetCliVerResult = "Passed"
    End If

    'sFullCmd = "C:\Python27\python.exe M:\MarkitWire_QTP\SupportApps\ExecutePyAPITest\ALM_run_pyapi_tests.py --sw_version=" & gsAPIClientVersion & " -b 32 -j 1 --hosts=" & gsTMSServer & ":" & gsTMSServerPort & " --tmp=C:\MSTestConfig\TestTemp --db=" & gsDatabase & " --testFile=" & CurrentTSTest.Field("TC_USER_03")
    'sFullCnd without temp dir cos it shouldnt need it
    gsDebugLog = "\\lon7netappdv01-cifs2\robots\Logs\" & sPCName & "\PythonLogs\" & sTimestamp & "_ALMRunPyAPITest_DebugLog.txt"
    sFullCmd = "C:\Python27\python.exe M:\MarkitWire_QTP\SupportApps\ExecutePyAPITest\ALM_run_pyapi_tests.py --sw_version=" & gsAPIClientVersion & " -b 32 --hosts=" & gsTMSServer & ":" & gsTMSServerPort & " --db=" & gsDatabase & " --testFile=" & sTestProcess & " --logFile=" & gsDebugLog & " --env=" & ConvertEnvironmentName() & " --pattern=" & CurrentTSTest.Field("TC_USER_19")
    LogMessage "INFO  : Execution cmd=" & sFullCmd
    iResult = oWshShell.Run(sFullCmd, 1, True)

    CurrentRun.Field("RN_USER_10") = gsDebugLog
    If Err.Number <> 0 Then
        LogMessage "ERROR : [" & Err.Number & "] : " & Err.Description
        '# Test Failed
        CurrentRun.Status = "Failed"
        CurrentTSTest.Status = "Failed"
    Else
        LogMessage "INFO  : Script finished with exitcode:" & iResult
        If iResult = 0 Then
           '# Test Passed
           CurrentRun.Status = "Passed"
           CurrentTSTest.Status = "Passed"
        Else
           '# Test Failed
           CurrentRun.Status = "Failed"
           CurrentTSTest.Status = "Failed"
        End If
    End If
    Set oWshShell = Nothing
    TDHelper.AddStepToRun "PyAPI Test Execution", "Execution of: " & sTestProcess, 0, iResult, CurrentTSTest.Status
    TDHelper.AddStepToRun "GetClientversion Debug Log", sGetCliVerLog, 0, 0, sGetCliVerResult
    TDHelper.AddStepToRun "PyAPI Execution Command", sFullCmd, 0, 0, CurrentTSTest.Status
    TDHelper.AddStepToRun "PyAPI Test Debug Log", gsDebugLog, 0, 0, CurrentTSTest.Status
    LogMessage "INFO  : TestInstance Status (Post-Execution)=" & CurrentTSTest.Field("TC_STATUS")

    On Error Goto 0
End Function

Public Function ALMConnect(ALMHostName, ALMDomain, ALMProject, ALMUsername, ALMPassword)
    '# ------------------------------------------------------------------------
    '#  This routine makes the connection to the gobal TDConnection object
    '#  (declared at the project level as Global tdc as TDConnection)
    '#  and connects the user to the specified project.
    '# ------------------------------------------------------------------------
    On Error Resume Next

    LogMessage "INFO  : ------------------------------------------------"
    LogMessage "INFO  : Connecting to ALM..."
    '# Create the connection.
    Set oTDC = CreateObject("TDApiOle80.TDConnection")
    If Err.Number <> 0 Then
        LogMessage "ERROR : (" & Err.Number & ") Unable to create instance of TDConnection - " & Err.Description
        Exit Function
    Else
        LogMessage "INFO  : Created instance of TDConnection."
    End If

    With oTDC
        .InitConnectionEx ALMHostName
        If Err.Number <> 0 Then
            LogMessage "ERROR : InitConnectionEx - " & Err.Description
            Exit Function
        Else
            LogMessage "INFO  : Connected to Host - " & ALMHostName
        End If

        '# Log on to server.
        .Login ALMUsername, ALMPassword
        If Err.Number <> 0 Then
            LogMessage "ERROR: Login - " & Err.Description
            Exit Function
        ElseIf Not .LoggedIn Then
            LogMessage "ERROR  : Login - Unable to login to ALM. Please verify your login credentials"
            Exit Function
        Else
            LogMessage "INFO  : Logged in as - " & ALMUsername & "/" & ALMPassword
        End If

        '# Connect to the project and user.
        .Connect ALMDomain, ALMProject
        If Err.Number <> 0 Then
            LogMessage "ERROR : Connect - " & Err.Description
            Exit Function
        ElseIf Not .ProjectConnected Then
            LogMessage "ERROR : Connect - Unable to connect to '" & ALMDomain & "/" & ALMProject & "'."
            Exit Function
        Else
            LogMessage "INFO  : Connected to Project - " & ALMDomain & "/" & ALMProject
        End If
    End With
    ALMConnect = True
End Function

Public Function ALMDisconnect()
'# ------------------------------------------------------------------------
'#  This routine disconnects from project and logs user out
'# ------------------------------------------------------------------------
    On Error Goto 0

    LogMessage "INFO  : ------------------------------------------------"
    LogMessage "INFO  : Disconnecting from ALM..."
    '# Is there a connection?
    If (oTDC Is Nothing) Then
        LogMessage "INFO  : No instance of TDConnection exists."
        Exit Function
    Else
        With oTDC
            '# Disconnect from the project.
            If .Connected Then
                LogMessage "INFO  : Disconnecting from Project"
                .Disconnect
            End If

            '# Log off the server.
            If .LoggedIn Then
                LogMessage "INFO  : Logging user out"
                .Logout
            End If

            '# Release the TDConnection object.
            .ReleaseConnection
            LogMessage "INFO  : Releasing connection to Server"
        End With
        Set oTDC = Nothing
    End If
End Function

Public Function LogMessage(sMessage)
'# ------------------------------------------------------------------------
'#  This routine displays message on output window
'# ------------------------------------------------------------------------
    TDOutput.Print(sMessage)
    WriteToLogFile(sMessage)
    'WScript.Echo sMessage          'For debug purposes
End Function

Public Function DefineOutputLogFile()
'# ------------------------------------------------------------------------
'#  This function creates a log file for this execution
'# ------------------------------------------------------------------------
    Dim oShell, oFSO
    Dim sPCName, sTimestamp

    Set oShell = CreateObject( "WScript.Shell" )
    sPCName = oShell.ExpandEnvironmentStrings("%ComputerName%")
    Set oShell = Nothing
    sTimestamp = Replace(Replace(Replace(gsNow,"/","-"),":",".")," ", "_")

    gsOutputFile = "\\lon7netappdv01-cifs2\robots\Logs\" & sPCName & "\PythonLogs\"
    'Check dir exists and create if it doesnt
    Set oFSO = CreateObject("Scripting.FileSystemObject")
    If Not oFSO.FolderExists(gsOutputFile) Then
       oFSO.CreateFolder(gsOutputFile)
    End If
    gsOutputFile = gsOutputFile & sTimestamp & "_ExecutePyapiTestUsingVBS_OutputLog.txt"
End Function

Public Function WriteToLogFile(sMessage)
    Const ForAppending = 8
    Dim oFSO, oLogFile

    Set oFSO = CreateObject("Scripting.FileSystemObject")
    Set oLogFile = oFSO.OpenTextFile(gsOutputFile, ForAppending, True)

    oLogfile.WriteLine sMessage
    oLogFile.Close
    Set oLogFile = Nothing
    Set oFSO = Nothing
End Function

Public Function ReadFromXML(sXMLFile, sXPath)
'# ------------------------------------------------------------------------
'#  This routine queries sXMLFile with sXPath and returns the resulting Node values
'# ------------------------------------------------------------------------
    On Error Resume Next

    Dim oXMLDoc, oNodes, oNode

    '# <ToDo>Check sXMLFileExists

    Set oXMLDoc = CreateObject("MSXML2.DOMDocument")
    oXMLDoc.Async = False
    oXMLDoc.Load(sXMLFile)
    Set oNodes = oXMLDoc.SelectNodes(sXPath)
    For Each oNode In oNodes
        ReadFromXML = oNode.text
    Next
    Set oXMLDoc = Nothing
End Function

' ----------------------------------------------------
' Main Test Function
' Debug - Boolean. Equals to false if running in [Test Mode] : reporting to Application Lifecycle Management
' CurrentTestSet - [OTA COM Library].TestSet.
' CurrentTSTest - [OTA COM Library].TSTest.
' CurrentRun - [OTA COM Library].Run.
' ----------------------------------------------------
Sub Test_Main(Debug, CurrentTestSet, CurrentTSTest, CurrentRun)
' *** VBScript Limitation ! ***
' "On Error Resume Next" statement suppresses run-time script errors.
' To handle run-time error in a right way, you need to put "If Err.Number <> 0 Then"
' after each line of code that can cause such a run-time error.
    On Error Resume Next

    gsNow = Now()
    DefineOutputLogFile()

    ' clear output window
    TDOutput.Clear

    gsALMHost = "http://alm:8080/qcbin"
    gsALMUserName = "stephen.swannell"
    gsALMPassword = ""
    gsALMDomain = "MARKITSERV"
    gsALMProject = "MarkitWire"

    '# Attempt to Connect/Login to ALM
    If ALMConnect(gsALMHost, gsALMDomain, gsALMProject, gsALMUserName, gsALMPassword) Then
       '# Process row of data from TESTSETINFO_RUNTEST
       Call ExecutePyAPITest(CurrentTestSet, CurrentTSTest, CurrentRun)
       Call ALMDisconnect()
    End If

    ' Little delay so user can see Output window before it disappears into the ether
    XTools.Sleep (10000)

    ' handle run-time errors
    If Err.Number <> 0 Then
        TDOutput.Print "Run-time error [" & Err.Number & "] : " & Err.Description
        TDHelper.AddStepToRun "ExecutePyapiTestUsingVBS Output Runtime Error", "[" & Err.Number & "] : " & Err.Description, 0, 0, ""
        ' update execution status in "Test" mode
        CurrentRun.Status = "Failed"
        CurrentTSTest.Status = "Failed"
    End If
    TDHelper.AddStepToRun "ExecutePyapiTestUsingVBS Output Log", gsOutputFile, 0, 0, ""
End Sub