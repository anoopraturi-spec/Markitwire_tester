Option Explicit

Public Sub ImportTestSet(xlApp, xlTestSet, xlImportTestSet, sCommunity)
  xlTestSet.Sheets("Community").Range("A2").Value = sCommunity
  xlImportTestSet.Sheets("Main").Range("C21").Value = "Root\ToBeDeleted\" & sCommunity
  xlTestSet.Sheets("APIBrokeredDealReleased").Activate
  xlApp.Run "ImportExcel_TestSetQC.xls!ImportExcel_QCTestSet"
  xlTestSet.Sheets("APIBrokeredDealSubmit").Activate
  xlApp.Run "ImportExcel_TestSetQC.xls!ImportExcel_QCTestSet"
  xlTestSet.Sheets("APIDirectDealReleased").Activate
  xlApp.Run "ImportExcel_TestSetQC.xls!ImportExcel_QCTestSet"
  xlTestSet.Sheets("APIDirectDealSubmit").Activate
  xlApp.Run "ImportExcel_TestSetQC.xls!ImportExcel_QCTestSet"
End Sub

Dim xlApp 
Dim xlTestSet, xlImportTestSet

Set xlApp = CreateObject("Excel.Application") 
Set xlTestSet = xlApp.Workbooks.Open("N:\Perforce\testing\MarkitWire_QTP\TestSuites\GoldenImageTradeSeeding_TestSuite.xls")
Set xlImportTestSet = xlApp.Workbooks.Open("N:\Perforce\testing\MarkitWire_QTP\QCMacros\ImportExcel_TestSetQC.xls")

xlApp.Visible = True
ImportTestSet xlApp, xlTestSet, xlImportTestSet, "SWDWS015"
ImportTestSet xlApp, xlTestSet, xlImportTestSet, "SWDWS071"
ImportTestSet xlApp, xlTestSet, xlImportTestSet, "SWDWS072"
ImportTestSet xlApp, xlTestSet, xlImportTestSet, "SWDWS088"
ImportTestSet xlApp, xlTestSet, xlImportTestSet, "SWWS033"
ImportTestSet xlApp, xlTestSet, xlImportTestSet, "SWWS035"
ImportTestSet xlApp, xlTestSet, xlImportTestSet, "SWWS038"
ImportTestSet xlApp, xlTestSet, xlImportTestSet, "SWWS045"
  
xlApp.Quit 

Set xlTestSet = Nothing 
Set xlImportTestSet = Nothing 
Set xlApp = Nothing 



 