Option Explicit
 
  ' Delete output files
  Dim FSO
  Set FSO = CreateObject("scripting.filesystemobject")
  If  FSO.FileExists("N:\Perforce\testing\MarkitWire_QTP\SupportApps\ReportPerformance\Report_performance.xlsb") Then
      FSO.deletefile "N:\Perforce\testing\MarkitWire_QTP\SupportApps\ReportPerformance\Report_performance.xlsb", True
  End If
  If  FSO.FileExists("N:\Perforce\testing\MarkitWire_QTP\SupportApps\ReportPerformance\Temp1.xlsb") Then
      FSO.deletefile "N:\Perforce\testing\MarkitWire_QTP\SupportApps\ReportPerformance\Temp1.xlsb", True
  End If

  Dim xlApp 
  Dim xlBook 

  Set xlApp = CreateObject("Excel.Application")
  xlApp.Visible = True
  xlApp.DisplayAlerts = False
  Set xlBook = xlApp.Workbooks.Open("N:\Perforce\testing\MarkitWire_QTP\SupportApps\ReportPerformance\master\Report_performanceMaster.xlsb")  
  xlBook.Application.Run "Thisworkbook.RefreshAndUpdate"
  xlBook.Application.Run "Thisworkbook.Send"
  xlApp.ActiveWorkbook.Close False
  xlApp.Quit 

  Set xlBook = Nothing 
  Set xlApp = Nothing 

