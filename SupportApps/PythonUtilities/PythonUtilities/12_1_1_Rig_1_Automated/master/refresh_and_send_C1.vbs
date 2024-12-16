Option Explicit
 
  ' Delete output files
  Dim FSO
  Set FSO = CreateObject("scripting.filesystemobject")
  If  FSO.FileExists("X:\ALMReports\Perforce\testing\docs\ALMReports\12_1_1_Rig_1_Automated\ALM_Automation_Status_12.1.1_Rig_1_Cycle_1.xlsb") Then
      FSO.deletefile "X:\ALMReports\Perforce\testing\docs\ALMReports\12_1_1_Rig_1_Automated\ALM_Automation_Status_12.1.1_Rig_1_Cycle_1.xlsb", True
  End If
  If  FSO.FileExists("X:\ALMReports\Perforce\testing\docs\ALMReports\12_1_1_Rig_1_Automated\Temp2.xlsb") Then
      FSO.deletefile "X:\ALMReports\Perforce\testing\docs\ALMReports\12_1_1_Rig_1_Automated\Temp2.xlsb", True
  End If

  Dim xlApp 
  Dim xlBook 

  Set xlApp = CreateObject("Excel.Application")
  xlApp.Visible = True
  xlApp.DisplayAlerts = False
  Set xlBook = xlApp.Workbooks.Open("X:\ALMReports\Perforce\testing\docs\ALMReports\12_1_1_Rig_1_Automated\master\ALM_Automation_Status_12.1.1_Rig_1_Cycle_1Master.xlsb")
  xlBook.Application.Run "Thisworkbook.RefreshAndUpdate"
  xlBook.Application.Run "Thisworkbook.Send"
  xlApp.ActiveWorkbook.Close False
  xlApp.Quit 

  Set xlBook = Nothing 
  Set xlApp = Nothing 

