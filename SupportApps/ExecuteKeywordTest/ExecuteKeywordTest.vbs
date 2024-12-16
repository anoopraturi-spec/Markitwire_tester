' ==============================================================================
' ExecuteKeywordTest
' This script prepares parameters for a test then executes the test in the
' Keyword framework
'
' ------------------------------------------------------------------------------
' Design Steps:
' 1. Get all required parameters
' 2. Write these parameters to C:\MSTestConfig\MWQTPConf.ini
' 3. Launch EnvSetup
' 4. Execute Keyword Test
' ------------------------------------------------------------------------------
' ==============================================================================

Function LoadXML(sXMLFile)
        Dim oFSO, oXMLDom
        Set oFSO = CreateObject("Scripting.FileSystemObject")
        Set oXMLDom = CreateObject("Microsoft.XMLDOM")
        oXMLDom.Async = False
        oXMLDom.Load(sXMLFile)
        Set LoadXML = oXMLDom
End Function

Function NodeExists(oXMLDom, sXPath)
        Dim oNode
        Dim bResult
    bResult = True
        Set oNode = oXMLDom.SelectSingleNode(sXPath)
        If oNode Is Nothing Then
                bResult = False
        End If
        NodeExists = bResult
End Function

Function GetXMLAttributeValue(oXMLDom, oNode, sAttribute)
        Dim iLoop, iAttrLoop, iAttrLength
        Dim sValue

        iAttrLength = oNode.Attributes.Length

        For iAttrLoop = 0 To iAttrLength - 1
                If oNode.Attributes.Item(iAttrLoop).nodeName = sAttribute Then
                        GetXMLAttributeValue = oNode.Attributes.Item(iAttrLoop).text
                        Exit Function
                End If
        Next

        GetXMLAttributeValue = sValue
End Function

Class Logger
        Public sOutputDir, sOutputFile, sPythonDebugLog, sTimestamp, sPCName, sXMLResult

        Public Sub Initialise()
                Dim oShell
                Set oShell = CreateObject( "WScript.Shell" )
                sPCName = oShell.ExpandEnvironmentStrings("%ComputerName%")
                sTimestamp = Replace(Replace(Replace(Now(),"/","-"),":",".")," ", "_")
                DefineOutputLogDir()
                DefineOutputLogFile()
                DefinePythonDebugLogFile()
                DefineXMLResultFile()
        End Sub

        Public Function LogMessage(sMessage)
        '# ------------------------------------------------------------------------
        '#  This routine displays message on output window
        '# ------------------------------------------------------------------------
                TDOutput.Print(sMessage)
                WriteToLogFile(sMessage)
                'WScript.Echo sMessage          'For debug purposes
        End Function

        Public Function DefineOutputLogDir()
        '# ------------------------------------------------------------------------
        '#  This function creates a log file for this execution
        '# ------------------------------------------------------------------------
                Dim oFSO

                sOutputDir = "\\lnp6fas001dv01-cifs2\robots\Logs\" & sPCName & "\AutoPythonLogs\"
                'Check dir exists and create if it doesnt
                Set oFSO = CreateObject("Scripting.FileSystemObject")
                If Not oFSO.FolderExists(sOutputDir) Then
                   oFSO.CreateFolder(sOutputDir)
                End If
        End Function

        Public Function DefineOutputLogFile()
        '# ------------------------------------------------------------------------
        '#  This function specifies a log file for this execution
        '# ------------------------------------------------------------------------
                sOutputFile = sOutputDir & sTimestamp & "_" & ThisProcessId & "_ExecuteKeywordTest_OutputLog.txt"
        End Function

        Public Function DefinePythonDebugLogFile()
        '# ------------------------------------------------------------------------
        '#  This function specifies the log file for the get client version script
        '# ------------------------------------------------------------------------
                sPythonDebugLog = sOutputDir & sTimestamp  & "_" & ThisProcessId & "_KeywordTest_DebugLog.txt"
        End Function

        Public Function DefineXMLResultFile()
        '# ------------------------------------------------------------------------
        '#  This function specifies the log file for the get client version script
        '# ------------------------------------------------------------------------
                sXMLResult = sOutputDir & "TEST-core.test.KeywordTest-"  & sTimestamp & "_" & ThisProcessId & ".xml"
        End Function

        Private Function WriteToLogFile(sMessage)
                Const ForAppending = 8
                Dim oFSO, oLogFile

                Set oFSO = CreateObject("Scripting.FileSystemObject")
                Set oLogFile = oFSO.OpenTextFile(sOutputFile, ForAppending, True)

                oLogfile.WriteLine sMessage
                oLogFile.Close
        End Function
End Class

Class ALMFunctions
        Public oTDC, oLogger
        Public sALMHostName, sALMDomain, sALMProject, sALMUsername, sALMPassword

        Public Sub Initialise()
                sALMHostName = "http://alm:8080/qcbin"
                sALMDomain = "MARKITSERV"
                sALMProject = "MarkitWire"
                sALMUsername = "stephen.swannell"
                sALMPassword = ""
                Set oLogger = New Logger
                oLogger.Initialise()
                iThisProcessId = ThisProcessId
                WaitUntilThisProcessStartedFirst iThisProcessId
        End Sub

        Public Function Connect()
        '# ------------------------------------------------------------------------
        '#  This routine makes the connection to the gobal TDConnection object
        '#  (declared at the project level as Global tdc as TDConnection)
        '#  and connects the user to the specified project.
        '# ------------------------------------------------------------------------
                On Error Resume Next

                oLogger.LogMessage "INFO  : ------------------------------------------------"
                oLogger.LogMessage "INFO  : Connecting to ALM..."
                '# Create the connection.
                Set oTDC = CreateObject("TDApiOle80.TDConnection")
                If Err.Number <> 0 Then
                        oLogger.LogMessage "ERROR : (" & Err.Number & ") Unable to create instance of TDConnection - " & Err.Description
                        Exit Function
                Else
                        oLogger.LogMessage "INFO  : Created instance of TDConnection."
                End If

                With oTDC
                        .InitConnectionEx sALMHostName
                        If Err.Number <> 0 Then
                                oLogger.LogMessage "ERROR : InitConnectionEx - " & Err.Description
                                Exit Function
                        Else
                                oLogger.LogMessage "INFO  : Connected to Host - " & sALMHostName
                        End If

                        '# Log on to server.
                        .Login sALMUsername, sALMPassword
                        If Err.Number <> 0 Then
                                oLogger.LogMessage "ERROR: Login - " & Err.Description
                                Exit Function
                        ElseIf Not .LoggedIn Then
                                oLogger.LogMessage "ERROR  : Login - Unable to login to ALM. Please verify your login credentials"
                                Exit Function
                        Else
                                oLogger.LogMessage "INFO  : Logged in as - " & sALMUsername
                        End If

                        '# Connect to the project and user.
                        .Connect sALMDomain, sALMProject
                        If Err.Number <> 0 Then
                                oLogger.LogMessage "ERROR : Connect - " & Err.Description
                                Exit Function
                        ElseIf Not .ProjectConnected Then
                                oLogger.LogMessage "ERROR : Connect - Unable to connect to '" & sALMDomain & "/" & sALMProject & "'."
                                Exit Function
                        Else
                                oLogger.LogMessage "INFO  : Connected to Project - " & sALMDomain & "/" & sALMProject
                        End If
                End With
                ALMConnect = True
        End Function

        Public Function Disconnect()
        '# ------------------------------------------------------------------------
        '#  This routine disconnects from project and logs user out
        '# ------------------------------------------------------------------------
                On Error Goto 0

                oLogger.LogMessage "INFO  : ------------------------------------------------"
                oLogger.LogMessage "INFO  : Disconnecting from ALM..."
                '# Is there a connection?
                If (oTDC Is Nothing) Then
                        oLogger.LogMessage "INFO  : No instance of TDConnection exists."
                        Exit Function
                Else
                        With oTDC
                                '# Disconnect from the project.
                                If .Connected Then
                                                oLogger.LogMessage "INFO  : Disconnecting from Project"
                                                .Disconnect
                                End If

                                '# Log off the server.
                                If .LoggedIn Then
                                                oLogger.LogMessage "INFO  : Logging user out"
                                                .Logout
                                End If

                                '# Release the TDConnection object.
                                .ReleaseConnection
                                oLogger.LogMessage "INFO  : Releasing connection to Server"
                        End With
                End If
        End Function

        Public Function RunALMSQLQuery(sSQL)
        '# ------------------------------------------------------------------------
        '#  This routine executes SQL against ALM DB and returns result
        '# ------------------------------------------------------------------------
                On Error Resume Next
                Dim oTDCCommand

                Set oTDCCommand = oTDC.Command
                oTDCCommand.CommandText = sSQL
                Set RunALMSQLQuery = oTDCCommand.Execute
        End Function

        Function GetCycleIdForCurrentTestSet(CurrentTestSet)
                CurrentTestSet.AutoPost = True
                GetCycleIdForCurrentTestSet = CurrentTestSet.Field("CY_ASSIGN_RCYC").ID
                oLogger.LogMessage "INFO  : TestSet Cycle=" & GetCycleIdForCurrentTestSet
        End Function

        Function GetReleaseInfoForCycleId(sCycleId)
                Dim oTDCRecordSet
                Dim odReleaseInfo
                Set odReleaseInfo = CreateObject("Scripting.Dictionary")
                sSQL = "Select RL.REL_USER_01,RL.REL_USER_02,RL.REL_USER_03 From Releases RL Where RL.REL_ID = (Select RCY.RCYC_PARENT_ID from RELEASE_CYCLES RCY where RCY.RCYC_ID = " & sCycleID & ")"
                Set oTDCRecordSet = RunALMSQLQuery(sSQL)
                oLogger.LogMessage "INFO  : oTDCRecordSet.RecordCount" & oTDCRecordSet.RecordCount
                If oTDCRecordSet.RecordCount > 0 Then
                        oLogger.LogMessage "INFO  : Getting Release Information for Cycle=" & sCycleID
                        odReleaseInfo.Item("MWMajorVersion") = oTDCRecordSet.FieldValue("REL_USER_01")
                        oLogger.LogMessage "INFO  : Release MWMajorVersion:" & odReleaseInfo.Item("MWMajorVersion")
                        odReleaseInfo.Item("MWEnvironment") = oTDCRecordSet.FieldValue("REL_USER_02")
                        oLogger.LogMessage "INFO  : Release MWEnvironment:" & odReleaseInfo.Item("MWEnvironment")
                        odReleaseInfo.Item("MWCurrentBuild") = oTDCRecordSet.FieldValue("REL_USER_03")
                        oLogger.LogMessage "INFO  : Release MWCurrentBuild:" & odReleaseInfo.Item("MWCurrentBuild")
                Else
                        oLogger.LogMessage "ERROR : Failed to get Release Information for Cycle=" & sCycleID
                End If
                Set GetReleaseInfoForCycleId = odReleaseInfo
        End Function

        Function GetCycleInfoForCycleId(sCycleId)
                Dim oTDCRecordSet
                Dim odCycleInfo

                Set odCycleInfo = CreateObject("Scripting.Dictionary")
                sSQL = "Select RCY.RCYC_USER_02 from RELEASE_CYCLES RCY where RCY.RCYC_ID = " & sCycleId
                Set oTDCRecordSet = RunALMSQLQuery(sSQL)
                If oTDCRecordSet.RecordCount > 0 Then
                                oLogger.LogMessage "INFO  : Getting Cycle Information for Cycle=" & sCycleID
                                odCycleInfo.Item("MWAPIVersion") = oTDCRecordSet.FieldValue("RCYC_USER_02")
                                oLogger.LogMessage "INFO  : Cycle MWAPIVersion:" & odCycleInfo.Item("MWAPIVersion")
                Else
                                '# Error
                                oLogger.LogMessage "ERROR : Failed to get Cycle Information for cycle=" & sCycleID
                End If
                Set GetCycleInfoForCycleId = odCycleInfo
        End Function

        Function GetTestInstanceInfo(CurrentTSTest)
                Dim odTestInfo

                Set odTestInfo = CreateObject("Scripting.Dictionary")
                odTestInfo.Item("Name") = CurrentTSTest.Name
                oLogger.LogMessage "INFO  : TestInstance Name=" & odTestInfo.Item("Name")
                odTestInfo.Item("Status") = CurrentTSTest.Field("TC_STATUS")
                oLogger.LogMessage "INFO  : TestInstance Status (Pre-Execution)=" & odTestInfo.Item("Status")
                odTestInfo.Item("MWTestName") = CurrentTSTest.Field("TC_USER_01")
                oLogger.LogMessage "INFO  : TestInstance MWTestName=" & odTestInfo.Item("MWTestName")
                odTestInfo.Item("MWTestProcess") = CurrentTSTest.Field("TC_USER_03")
                oLogger.LogMessage "INFO  : TestInstance MWTestProcess=" & odTestInfo.Item("MWTestProcess")
                odTestInfo.Item("MWTestProduct") = CurrentTSTest.Field("TC_USER_04")
                oLogger.LogMessage "INFO  : TestInstance MWTestProduct=" & odTestInfo.Item("MWTestProduct")
                odTestInfo.Item("MWTestData") = CurrentTSTest.Field("TC_USER_05")
                oLogger.LogMessage "INFO  : TestInstance MWTestData=" & odTestInfo.Item("MWTestData")
                odTestInfo.Item("MWUserMap") = CurrentTSTest.Field("TC_USER_06")
                oLogger.LogMessage "INFO  : TestInstance MWUserMap=" & odTestInfo.Item("MWUserMap")
                odTestInfo.Item("MWQTPArea") = CurrentTSTest.Field("TC_USER_11")
                oLogger.LogMessage "INFO  : TestInstance MWQTPArea=" & odTestInfo.Item("MWQTPArea")
                odTestInfo.Item("MWReporting") = CurrentTSTest.Field("TC_USER_16")
                odTestInfo.Item("ClearingHouse") = CurrentTSTest.Field("TC_USER_14")
                odTestInfo.Item("InternalComment") = CurrentTSTest.Field("TC_USER_15")
                If odTestInfo.Item("MWReporting") <> "True" Then
                   odTestInfo.Item("MWReporting") = "False"
                End If
                oLogger.LogMessage "INFO  : TestInstance MWReporting=" & odTestInfo.Item("MWReporting")
                Set GetTestInstanceInfo = odTestInfo
        End Function

        Function ExecuteKeywordTest(CurrentTestSet, CurrentTSTest, CurrentRun, sPlatform, sTMSServerVersion, sTestArea, sTestSuite, sAPIClientVersion)
                On Error Resume Next

                Dim odBasePaths
                Dim sFullCmd, sResult
                Dim oShell
                Dim iResult
                Set oShell = CreateObject( "WScript.Shell" )

                oLogger.LogMessage "INFO  : Started ExecuteKeywordTest()"

                Set odBasePaths = CreateObject("Scripting.Dictionary")
                odBasePaths.Item("LocalC") = "C:\Perforce\Testing\MarkitWire_QTP"
                odBasePaths.Item("LocalN") = "N:\Perforce\Testing\MarkitWire_QTP"
                odBasePaths.Item("Development") = ""
                odBasePaths.Item("Release") = "M:\MarkitWire_QTP"

                sFullCmd = "C:\Python27\python.exe " & _
                                   odBasePaths.Item(sTestArea) & "\Auto_Python\KeywordTest\test_config.py" & _
                                   " --Platform=" & Chr(34) & sPlatform & Chr(34) & _
                                   " --TMSServerVersion=" & sTMSServerVersion & _
                                   " --TestArea=" & sTestArea & _
                                   " --TestSuite=" & Chr(34) & sTestSuite & Chr(34) & _
                                   " --APIClientVersion=" & sAPIClientVersion & _
                                   " --DebugLog=" & oLogger.sPythonDebugLog & _
                                   " --timestamp=""" & oLogger.sTimestamp & """"
                oLogger.LogMessage "INFO  : Execution cmd=" & sFullCmd
                iResult = oShell.Run(sFullCmd, 1, True)
                oLogger.LogMessage "INFO  : Script finished with exitcode:" & iResult

                CurrentRun.Field("RN_USER_10") = oLogger.sPythonDebugLog
                If Err.Number <> 0 Then
                        oLogger.LogMessage "ERROR : [" & Err.Number & "] : " & Err.Description
                        sResult = "Failed"
                Else
                        If iResult = 0 Then
                                sResult = "Passed"
                                CurrentTSTest.Field("TC_USER_22") = ""
                                CurrentTSTest.Field("TC_USER_23") = ""
                        Else
                                sResult = "Failed"
                        End If
                End If
                If sResult = "Failed" Then
                        Dim oXMLDom, oNodes, oNode
                        Set oXMLDom = LoadXML(oLogger.sXMLResult)
                        Set oNodes = oXMLDom.SelectNodes("//error")

                        For Each oNode In oNodes
                                TDHelper.AddStepToRun GetXMLAttributeValue(oXMLDom, oNode, "type"), GetXMLAttributeValue(oXMLDom, oNode, "message"), 0, 0, sResult
                                                                                oLogger.LogMessage "Err=" & Err.Number & " " & Err.Description
                                TDHelper.AddStepToRun "Traceback", oNode.Text, 0, 0, sResult
                                CurrentTSTest.Field("TC_USER_22") = GetXMLAttributeValue(oXMLDom, oNode, "type")
                                CurrentTSTest.Field("TC_USER_23") = GetXMLAttributeValue(oXMLDom, oNode, "message")
                        Next

                End If
                TDHelper.AddStepToRun "Keyword Debug log", oLogger.sPythonDebugLog, 0, 0, sResult
                CurrentRun.Status = sResult
                CurrentTSTest.Status = sResult
                oLogger.LogMessage "INFO  : TestInstance Status (Post-Execution)=" & CurrentTSTest.Field("TC_STATUS")
                On Error Goto 0
        End Function

        Function PrepareTestExecution(CurrentTestSet, CurrentTSTest, CurrentRun)
        '# ------------------------------------------------------------------------
        '#  This routine executes the specific pyapi test and sets the results in ALM
                Dim sTSCycleID, sTestSuite
                Dim odReleaseInfo, odCycleInfo, odTestInfo

                TDHelper.AddStepToRun "ExecuteKeywordTest Log", oLogger.sOutputFile, 0, 0, "Passed"

                '# Locate the specific TestSet required
                oLogger.LogMessage "INFO  : ------------------------------------------------"
                oLogger.LogMessage "INFO  : Executing TestSet Name=" & CurrentTestSet.Name

                sTSCycleID = GetCycleIdForCurrentTestSet(CurrentTestSet)

                Set odReleaseInfo = GetReleaseInfoForCycleId(sTSCycleID)
                Set odCycleInfo = GetCycleInfoForCycleId(sTSCycleID)
                Set odTestInfo = GetTestInstanceInfo(CurrentTSTest)

                sTestSuite = "[QCProcess]" & _
                                odTestInfo.Item("MWTestName") & "#" & _
                                odTestInfo.Item("MWTestProcess") & "#" & _
                                odTestInfo.Item("MWTestProduct") & "#" & _
                                odTestInfo.Item("MWTestData") & "#" & _
                                odTestInfo.Item("MWUserMap") & "#" & _
                                odTestInfo.Item("MWReporting")

                ExecuteKeywordTest CurrentTestSet, CurrentTSTest, CurrentRun, _
                                                   odReleaseInfo.Item("MWEnvironment"), _
                                                   odReleaseInfo.Item("MWMajorVersion"), _
                                                   odTestInfo.Item("MWQTPArea"), _
                                                   sTestSuite, _
                                                   odCycleInfo.Item("MWAPIVersion")
        End Function

        Function VapiXPStartTimes()
        ' Get the start times of all of the Vapi XP processes
                Dim oWMI, oChldPrcs, oCols, oResults, sKey
                Set oWMI    = GetObject("winmgmts:{impersonationLevel=impersonate}!\\.\root\cimv2")
                Set oChldPrcs = oWMI.ExecQuery("Select * From Win32_Process Where Name = 'sr_exec_agnt.exe'", ,32)
                Set oResults = CreateObject("Scripting.Dictionary")
                For Each oCols In oChldPrcs
                        oResults.Item(oCols.ProcessId) = CDBl(Left(oCols.CreationDate, 21))
                Next
                For Each sKey in oResults
                        oLogger.LogMessage sKey & " " & oResults.Item(sKey)
                Next
                Set VapiXPStartTimes = oResults
        End Function

        Sub WaitUntilThisProcessStartedFirst(iThisProcessId)
        ' Wait until this Vapi XP process is the first one to have been started
        ' before continuing with the test.
        ' This is because ALM will let you start multiple Vapi XP tests on one host
        ' but it causes problems with the test if you run more than one on one machine.
                Dim oResults, iStartTime
                iStartTime = Timer
                Do
                        Set oResults = VapiXPStartTimes
                        If Not ProcessStartedFirst(oResults, iThisProcessId) Then
                                        oLogger.LogMessage "Wait until process " & iThisProcessId & " was the first to be started"
                                        Xtools.Sleep 5000
                        End If
                Loop While Timer - iStartTime < 1800 And Not ProcessStartedFirst(oResults, iThisProcessId)
        End Sub

        Function ProcessStartedFirst(oResults, iProcessId)
        ' Return whether this was the first process started out of a list of processes
                Dim iMin, sItem
                For Each sItem in oResults
                        If IsEmpty(iMin) or oResults.Item(sItem) < iMin Then
                                                        iMin = oResults.Item(sItem)
                        End If
                Next
                ProcessStartedFirst = Not (oResults.Item(iProcessId) > iMin)
        End Function
End Class

Function ThisProcessId()
' Get the process ID of this process
' It does this by starting a child process
' And then getting the process ID of the child process' parent process (which is this process)
    Dim oShell, sCmd, oWMI, oChldPrcs, oCols
    Set oShell  = CreateObject("WScript.Shell")
    Set oWMI    = GetObject("winmgmts:{impersonationLevel=impersonate}!\\.\root\cimv2")
    sCmd = "/K " & Left(CreateObject("Scriptlet.TypeLib").Guid, 38)
    oShell.Run "%comspec% " & sCmd, 0
    Xtools.Sleep 100
    Set oChldPrcs = oWMI.ExecQuery("Select * From Win32_Process Where CommandLine Like '%" & sCmd & "'", ,32)

    For Each oCols In oChldPrcs
        ThisProcessId = oCols.ParentProcessId
        oCols.Terminate
        Exit For
    Next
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

    Dim myCon
    Set myCon = New ALMFunctions
    myCon.Initialise()

        myCon.Connect()
        myCon.PrepareTestExecution CurrentTestSet, CurrentTSTest, CurrentRun
        myCon.Disconnect()

        ' handle run-time errors
        If Err.Number <> 0 Then
                TDOutput.Print "Run-time error [" & Err.Number & "] : " & Err.Description
                TDHelper.AddStepToRun "ExecuteKeywordTest Output Runtime Error", "[" & Err.Number & "] : " & Err.Description, 0, 0, ""
                ' update execution status in "Test" mode
                CurrentRun.Status = "Failed"
                CurrentTSTest.Status = "Failed"
        End If

    On Error Goto 0
End Sub