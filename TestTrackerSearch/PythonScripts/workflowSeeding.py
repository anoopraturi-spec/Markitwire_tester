"""API test script for seeding required trades for testing TCClient search functionality """

from swig_pyapi import *
from pyapi.util import *
from pyapi.swxml import *
from pyapi.deal import CompleteDirectDeal, CompleteNovationDeal, CompleteAmendment, CompleteCancellation, CompleteExit, CompleteSwaptionPhysicalExercise, CompleteSwaptionCashExercise
from lxml import etree
import datetime
from datetime import timedelta
import csv
import os
from collections import defaultdict
import threading
import time

lock = threading.Lock()
class TestTrackerTradeSeeding(PyAPITestCase):

    users = { 'sender'      : 'VM94bankAdapi1',
              'receiver'    : 'VM94bankBdapi1',
              'incoming'    : 'VM94bankCdapi1'}

    released = {'/sample_trades/workflows/trades/o_USD_VANILLA_REC.xml.swdml.xml'}
    amend = {'/sample_trades/workflows/trades/o_USD_VANILLA_REC.xml.swdml.xml'}
    cancel = {'/sample_trades/workflows/trades/o_USD_VANILLA_REC.xml.swdml.xml'}
    exit = {'/sample_trades/workflows/trades/o_USD_VANILLA_REC.xml.swdml.xml'}
    novate = {'/sample_trades/workflows/trades/o_USD_VANILLA_REC.xml.swdml.xml'}
    allocate = {'/sample_trades/workflows/trades/o_USD_VANILLA_REC.xml.swdml.xml'}
    
    tradesXMLData = {}
    searchCriterionList = []
    outputDir = ""
    tradesDataFile = "";
    createOutputFile = True
    root = None
    headers = ['Activity Date','Additional Matrix Provisions','Additional Terms','Adjustment Method','All Cleared','Amendment Type','Attachment Point','Backload Indicator',
               'Block USI Namespace','Block USI Value','Book ID','Booking State','Broker','Broker Id','Calculation Agent','Calculation Agent Business Centre',
               'Cancellation Type','CDS Non Std Defaults','CDS Ref Entity','CDS Ref Obligation','Clear If Eligible','Cleared Physical','Clearing House','Client Clearing',
               'Commodity','Commodity Category','Contract State','Counterparty','Currency','Data Migration Trade ID','Draft Flag','Effective Date','Eligible For Clearing',
               'End Date','Entity','Equity Backload Indicator','Equity Backload Migration Ref A','Equity Backload Migration Ref B','Exhaustion Point','First Payment Date',
               'First Period Start Date','Floating Rate Index','Futures Commission Merchant','Independent Amount Currency','Index Annex Date','Index Family','Index Name',
               'Index RED ID','Intended Clearing House','InterOp Trade ID','Interoperable','Manual Confirmation','MarkitSERV Block ID','MarkitSERV NCM ID',
               'Modified Equity Delivery','Net USI Namespace','Net USI Value','Non Deliverable','Novation Date','Novation Trade Date','Option Expiry Date','Option Style',
               'Other Party InterOp Trade ID','Pending Private Trade ID','PreCleared','Prior USI Namespace','Prior USI Value','Private Batch ID','Product Type',
               'Related Exchange','Released By','Report Summary','Restructuring','RIC','Settled Entity Matrix Date','Settlement Method','Sub-Product Type','Termination Date',
               'Trade Date','Trade ID','Trader','USI Namespace','USI Value','Zero Coupon (Fixed)','Zero Coupon (Floating)', 'Novation ID', 'Allocation ID']

    
    def setSWMLRoot(self, swml):
        self.root = etree.fromstring(swml)
        
    def getSWMLEntry(self, xpath):
        #root = etree.fromstring(self.swml)        
        print "xpath ", xpath
        currentValue = self.root.xpath(xpath, namespaces={'ns':'http://www.fpml.org/2009/FpML-4-6'}) 
        print "xpath result ", currentValue
        if not currentValue:
            currentValue = ""
        else:
            currentValue = currentValue[0].text
        return currentValue
    
    def getDate(self, daysDiff):
        now = datetime.datetime.now()
        dateToReturn = now + timedelta(days=daysDiff)
        return dateToReturn.strftime("%d %b %Y")
    
    def setTradesDetailsFile(self):        
        if self.outputDir == "":
            tempArr = str(os.environ['PYTHONPATH']).split(';')
            self.outputDir = tempArr[len(tempArr) - 1]
            self.tradesDataFile = self.outputDir + "\TradesData1.csv"            
         
    def loadSearchCriterionDictionary(self):        
        searchCriterionFile = self.outputDir + "\SearchDialogCriterion1.csv"
        print searchCriterionFile        
        if os.path.exists(searchCriterionFile):
            print 'Reading search criterion file %s' % searchCriterionFile
            reader=csv.reader(open(searchCriterionFile))
            for row in reader:
                if row[0] not in self.searchCriterionList:
                    self.searchCriterionList.append(row[0])
            sorted(self.searchCriterionList)
            
    def addHeadersToTradesDetailsFile(self):        
        headers = sorted(self.headers)
        lock.acquire()
        print "in addHeadersToTradesDetailsFile"
        if os.path.exists(self.outputDir):
            if TestTrackerTradeSeeding.createOutputFile:
                TestTrackerTradeSeeding.createOutputFile = False
                f = open(self.tradesDataFile, "w")                
                headerLine = ",".join(headers)
                print "List ", headerLine                
                f.write(headerLine + "\n")
                f.close()
        lock.release()

    def initTradesDataDict(self):        
        self.tradesXMLData = {}
        headers = self.headers
        for k in headers:
             self.tradesXMLData[k] = ""
        
    def addItemToTradeXMLDataDict(self, itemKey, itemValue):
    	if itemKey in self.tradesXMLData:
            self.tradesXMLData[itemKey] = itemValue
        else:
            print "Key %s not in the list %s" % (itemKey, self.tradesXMLData.keys())
    	
    def addDinamicEntryToTradesDataFile(self):        
        self.addItemToTradeXMLDataDict('Activity Date', self.getDate(0))
        # ? not so sure about End date
        self.addItemToTradeXMLDataDict('End Date', self.getSWMLEntry("//ns:swapStream[@id='floatingLeg']/ns:calculationPeriodDates/ns:terminationDate/ns:unadjustedDate"))
        self.addItemToTradeXMLDataDict('Trade ID', self.getSWMLEntry("//ns:swHeader/ns:tradeId"))        
        self.addItemToTradeXMLDataDict('Currency', self.getSWMLEntry("//ns:swapStream[@id='floatingLeg']/ns:calculationPeriodAmount/ns:calculation/ns:notionalSchedule/ns:notionalStepSchedule/ns:currency"))
        self.addItemToTradeXMLDataDict('Book ID', self.getSWMLEntry("//ns:swPrivateData/ns:swTradingBookId"))
        self.addItemToTradeXMLDataDict('Booking State', self.getSWMLEntry("//ns:swPrivateData/ns:swPrivateBookingState"))
        self.addItemToTradeXMLDataDict('Novation ID', self.getSWMLEntry("//ns:novation/ns:eventId"))
        self.addItemToTradeXMLDataDict('Allocation ID', self.getSWMLEntry("//ns:swHeader/ns:swBlockTradeId"))
        self.addItemToTradeXMLDataDict('Contract State',self.getSWMLEntry("//ns:swHeader/ns:swTradeStatus"))
        self.addItemToTradeXMLDataDict('Clearing House',self.getSWMLEntry("//ns:swPrivateData/ns:swClearingHouse/ns:partyName"))
        self.addItemToTradeXMLDataDict('Trader',self.getSWMLEntry("//ns:swNegotiationParties/ns:swTrader[@id='traderA']/ns:swUserName"))
        # ? not so sure about Termination date
        self.addItemToTradeXMLDataDict('Trade Date', self.getSWMLEntry("//ns:swapStream[@id='floatingLeg']/ns:calculationPeriodDates/ns:terminationDate/ns:unadjustedDate"))
        # so far default value
        self.addItemToTradeXMLDataDict('Zero Coupon (Floating)', 'Not Set')
        # so far default value
        self.addItemToTradeXMLDataDict('Zero Coupon (Fixed)', 'Not Set')
        # so far default value
        self.addItemToTradeXMLDataDict('Restructuring', 'false')
        self.addItemToTradeXMLDataDict('Released By',self.getSWMLEntry("//ns:swNegotiationParties/ns:swTrader[@id='traderA']/ns:swUserName"))
        self.addItemToTradeXMLDataDict('Product Type',self.getSWMLEntry("//ns:swStructuredTradeDetails/ns:swTemplateName").split(' ')[0])
        self.addItemToTradeXMLDataDict('Private Batch ID',"is not set")
        self.addItemToTradeXMLDataDict('Clear If Eligible',self.getSWMLEntry("//ns:swPrivateData/ns:swClearing/ns:swEligibleForClearing"))
        partyName = self.getSWMLEntry("//ns:party[@id='partyB']/ns:partyName")
        partyID = partyName[0:partyName.index("bkleg")] + "bankB"
        self.addItemToTradeXMLDataDict('Counterparty',"%s|%s" % (partyID, partyName))
        self.addItemToTradeXMLDataDict('Entity',self.getSWMLEntry("//ns:party[@id='partyA']/ns:partyName"))
        self.addItemToTradeXMLDataDict('Floating Rate Index',self.getSWMLEntry("//ns:floatingRateCalculation/ns:floatingRateIndex"))
        manualConfirmation = "Set" if self.getSWMLEntry("//ns:swManualConfirmationRequired") == "true" else "Not set"
        self.addItemToTradeXMLDataDict('Manual Confirmation',manualConfirmation)
        self.addItemToTradeXMLDataDict('Novation Date',self.getSWMLEntry("//ns:novation/ns:novationDate"))
        self.addItemToTradeXMLDataDict('Novation Trade Date',self.getSWMLEntry("//ns:novation/ns:novationTradeDate"))
        

    def appendDictToTradesFile(self):
        lock.acquire()
        dictOfData = self.tradesXMLData
        print "Writing Trade ID ", dictOfData['Trade ID']
        print "Dict ", dictOfData
        keys = sorted(dictOfData.keys())        
        f = open(self.tradesDataFile, "a")                
        dataLine = ",".join([dictOfData[k] for k in keys])
        print "DataLine ", dataLine                
        f.write(dataLine + "\n")
        f.close()
        lock.release()        

    def testAllocated(self):
        """ Workflow which covers
            ContractState=Allocated 
            ContractState=New-Allocation
        """
        self.setTradesDetailsFile()       
        self.addHeadersToTradesDetailsFile()       
        print "testAllocated"
        for cur_file in self.allocate:
            fname = PyAPITestCase.srcFilePath(cur_file)
            kwArgs = {'allocations':[{} for i in xrange(2)]}
            deal = CompleteDirectDeal(self.sender, self.receiver, '{{'+fname+'}}', **kwArgs)
            
            print "New Deal ", deal
            swml = self.sender.DealGetSWML('4-6', deal[0]['sender'])
            print "New SWML ", swml
            self.initTradesDataDict()
            self.setSWMLRoot(swml)                
            self.addItemToTradeXMLDataDict('Trade ID', self.getSWMLEntry("//ns:swHeader/ns:tradeId"))               
            self.appendDictToTradesFile()
            
            aDealInfo = self.sender.waitFor({'dealId': deal[0]['dealId'], 'majorVer': 2, 'newStateStr': 'Released'})            
            print "Allocated Deal Info: ", aDealInfo
            swml = self.sender.DealGetSWML('4-6', aDealInfo['dvh'])
            print "Allocated SWML ", swml
            
            self.initTradesDataDict()
            self.setSWMLRoot(swml)                
            self.addDinamicEntryToTradesDataFile()                
            self.appendDictToTradesFile() 

            for i in range(2):
                naDealInfo = self.sender.waitFor({'newStateStr': 'Released', 'swAllocatedParentTradeId': deal[0]['dealId']})
                print "New Allocated Deal Info %i: %s " % (i, naDealInfo)
                swml = self.sender.DealGetSWML('4-6', naDealInfo['dvh'])
                print "New Allocated SWML %i: %s " % (i, swml)
                self.initTradesDataDict()
                self.setSWMLRoot(swml)                
                self.addDinamicEntryToTradesDataFile()                
                self.appendDictToTradesFile()
            
           

    def testNew(self):
        """ Workflow which covers
            ContractState=New
        """
        self.setTradesDetailsFile()       
        self.addHeadersToTradesDetailsFile()       
        print "testNew"
        for cur_file in self.released:
            fname = PyAPITestCase.srcFilePath(cur_file)            
            deal = CompleteDirectDeal(self.sender, self.receiver, '{{'+fname+'}}')            
            print "Deal ", deal            
            swml = self.sender.DealGetSWML('4-6', deal[0]['sender'])            
            print "SWML ", swml
            self.initTradesDataDict()
            self.setSWMLRoot(swml)                
            self.addDinamicEntryToTradesDataFile()                
            self.appendDictToTradesFile()
        
    def testAmended(self):
        """ Workflow which covers
            Amended
        """
        self.setTradesDetailsFile()       
        self.addHeadersToTradesDetailsFile()
        print "testAmended"
        for cur_file in self.amend:
            fname = PyAPITestCase.srcFilePath(cur_file)
            pd = '<PrivateData/>'
            deal = CompleteDirectDeal(self.sender, self.receiver, '{{'+fname+'}}')[0]
            
            print "New Deal ", deal             
            swml = self.sender.DealGetSWML('4-6', deal['sender'])            
            print "SWML ", swml
            self.initTradesDataDict()
            self.setSWMLRoot(swml)                
            self.addItemToTradeXMLDataDict('Trade ID', self.getSWMLEntry("//ns:swHeader/ns:tradeId"))               
            self.appendDictToTradesFile()
            
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], '')[0]
            print "Amended Deal ", deal             
            swml = self.sender.DealGetSWML('4-6', deal['sender'])            
            print "SWML ", swml
            self.initTradesDataDict()
            self.setSWMLRoot(swml)                
            self.addDinamicEntryToTradesDataFile()                
            self.appendDictToTradesFile()         

    def testCancel(self):
        """ Workflow which covers
            Cancelled
        """
        self.setTradesDetailsFile()       
        self.addHeadersToTradesDetailsFile()
        print "testCancelled"
        for cur_file in self.cancel:
            fname = PyAPITestCase.srcFilePath(cur_file)
            pd = '<PrivateData/>'
            deal = CompleteDirectDeal(self.sender, self.receiver, '{{'+fname+'}}')[0]
            print "New Deal ", deal             
            swml = self.sender.DealGetSWML('4-6', deal['sender'])            
            print "SWML ", swml            
            self.initTradesDataDict()
            self.setSWMLRoot(swml)                
            self.addItemToTradeXMLDataDict('Trade ID', self.getSWMLEntry("//ns:swHeader/ns:tradeId"))               
            self.appendDictToTradesFile()
            
            deal = CompleteCancellation(self.sender, self.receiver, deal['sender'], '')[0]
            print "Cancelled Deal ", deal
            swml = self.sender.DealGetSWML('4-6', deal['sender']) 
            print "SWML ", swml
            self.initTradesDataDict()
            self.setSWMLRoot(swml)                
            self.addDinamicEntryToTradesDataFile()                
            self.appendDictToTradesFile() 

    def testExit(self):
        """ Workflow which covers
            Exit
        """
        self.setTradesDetailsFile()       
        self.addHeadersToTradesDetailsFile()
        print "testExit"
        for cur_file in self.exit:
            fname = PyAPITestCase.srcFilePath(cur_file)
            pd = '<PrivateData/>'
            
            deal = CompleteDirectDeal(self.sender, self.receiver, '{{'+fname+'}}')[0]
            print "New Deal ", deal             
            swml = self.sender.DealGetSWML('4-6', deal['sender'])            
            print "SWML ", swml            
            self.initTradesDataDict()
            self.setSWMLRoot(swml)                
            self.addItemToTradeXMLDataDict('Trade ID', self.getSWMLEntry("//ns:swHeader/ns:tradeId"))               
            self.appendDictToTradesFile()
            
            deal = CompleteExit(self.sender, self.receiver, deal['sender'], 'Exiting')[0]
            print "Cancelled Deal ", deal
            swml = self.sender.DealGetSWML('4-6', deal['sender']) 
            self.initTradesDataDict()
            self.setSWMLRoot(swml)                
            self.addDinamicEntryToTradesDataFile()                
            self.appendDictToTradesFile() 

    def testNovation(self):
        """ Workflow which covers
            ContractState=Novate
            ContractState=New-Novated
            ContractState=Partial-Novate
            ContractState=New-Partial-Novated
        """
        self.setTradesDetailsFile()       
        self.addHeadersToTradesDetailsFile()
        print "testNovation"
        for cur_file in self.novate:
            fname = PyAPITestCase.srcFilePath(cur_file)
            pd = '<PrivateData/>'
            for isPartial in {True, False}:
                oldDeal = CompleteDirectDeal(self.sender, self.receiver, '{{'+fname+'}}')[0]
                print "Old Deal ", oldDeal             
                swml = self.sender.DealGetSWML('4-6', oldDeal['sender'])            
                print "SWML ", swml
                
                self.initTradesDataDict()
                self.setSWMLRoot(swml)
                self.addItemToTradeXMLDataDict('Trade ID', self.getSWMLEntry("//ns:swHeader/ns:tradeId")) 
                self.appendDictToTradesFile()
                
                novData = CompleteNovationDeal(self.sender, self.incoming, self.receiver, (oldDeal['sender'], '{{'+fname+'}}'), partial=isPartial)
                
                print "Novated Deal ", novData
                
                #print "Exp DVH ", novData['confirmation'][0]['remaining']
                print "Exp DVH ", novData['olddeal'][0]['outgoing']
                
                swml = self.sender.DealGetSWML('4-6', novData['olddeal'][0]['outgoing']) 
                print "SWML ", swml
                
                self.initTradesDataDict()
                self.setSWMLRoot(swml)                
                self.addDinamicEntryToTradesDataFile()                
                self.appendDictToTradesFile()
                
if __name__ == "__main__":
    main_test()
    