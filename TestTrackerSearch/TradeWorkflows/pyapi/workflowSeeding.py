"""API test script for seeding required trades for testing TCClient search functionality """

from swig_pyapi import *
from pyapi.util import *
from pyapi.swxml import *
from lxml import etree
import datetime
from datetime import timedelta
from datetime import datetime
import csv
import os
from collections import defaultdict
import threading
import time
import sys
from pyapi.mwxml.mwSinkUpdate import *
from pyapi.mwxml.mwExercise import GetPhysicalExerciseXml, GetCashExerciseXml
from pyapi.deal import CompleteDirectDeal, CompleteNovationDeal, CompleteAmendment, CompleteCancellation, CompleteExit, CompleteSwaptionPhysicalExercise, CompleteSwaptionCashExercise, CompletePrimeBrokeredDeal, CompletePositionChange, CompleteMatchDeal
from copy import deepcopy
import time

lock = threading.Lock()
class TestTrackerTradeSeeding(PyAPITestCase):
    # extract comunity prefix code from the PATH env variable
    comPrefixCode = str(os.environ['PYTHONPATH']).split(';')[len(str(os.environ['PYTHONPATH']).split(';')) - 1]
    users = { 'sender'      : comPrefixCode + 'bankAdapi1',
              'receiver'    : comPrefixCode + 'bankBdapi1',
              'incoming'    : comPrefixCode + 'bankCdapi1',
              'sender_ai1'   : comPrefixCode + 'bankAdapi2',
              'receiver_ai1' : comPrefixCode + 'bankBdapi2',
              'incoming_ai1'    : comPrefixCode + 'bankCdapi2',
              'sender_ai2'   : comPrefixCode + 'bankAdapi3',
              'receiver_ai2' : comPrefixCode + 'bankBdapi3',
              'incoming_ai2'    : comPrefixCode + 'bankCdapi3',
              }

    outsidenov_incomingLEBIC = comPrefixCode + 'BKLEC1' #self.incoming.legalEntities[0].BIC
    
    released = {'/sample_trades/workflows/trades/o_USD_VANILLA_REC.xml.swdml.xml'}
    amend = {'/sample_trades/workflows/trades/o_USD_VANILLA_REC.xml.swdml.xml'}
    cancel = {'/sample_trades/workflows/trades/o_USD_VANILLA_REC.xml.swdml.xml'}
    exit = {'/sample_trades/workflows/trades/o_USD_VANILLA_REC.xml.swdml.xml'}
    exercise = {'/sample_trades/workflows/trades/SWAPTION_USD_BUY_PAYERS.xml.swdml.xml'}
    novate = {'/sample_trades/workflows/trades/o_USD_VANILLA_REC.xml.swdml.xml'}
    outsidenovate = {'/sample_trades/workflows/trades/o_USD_IRS_OUTSIDENOVATION.xml.swdml.xml'}
    allocate = {'/sample_trades/workflows/trades/o_USD_VANILLA_REC.xml.swdml.xml'}
    primebroker = {'/sample_trades/workflows/trades/o_USD_VANILLA_REC.xml.swdml.xml'}
    match = {'/sample_trades/workflows/trades/o_USD_VANILLA_REC.xml.swdml.xml'}
    positionChange = {'/sample_trades/workflows/trades/4.9_EIS_AmPriv_FPV_true.xml.swdml.xml'}
    trader =""
    tradesXMLData = {}
    searchCriterionList = [] 
    tradesDataFile = "";
    createOutputFile = True
    lnamespace = {'ns':'http://www.fpml.org/2009/FpML-4-6'}
    root = None
    """ Retry count for our tests. Currently used only for 'testPositionChange' function """
    retryCount = 0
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
        """Build root object"""
        self.root = etree.fromstring(swml)
        
    def getSWMLEntry(self, xpath):
        """Get value of the tag from swml file"""
        #root = etree.fromstring(self.swml)        
        print "xpath ", xpath
        currentValue = self.root.xpath(xpath, namespaces=self.lnamespace) 
        print "xpath result ", currentValue
        if not currentValue:
            currentValue = ""
        else:
            currentValue = currentValue[0].text
        return currentValue

    def getSWMLAttributeValue(self, xpath, attributeName):
        """Get attribute value of the tag from swml file"""
        #root = etree.fromstring(self.swml)        
        print "xpath ", xpath
        currentValue = self.root.xpath(xpath, namespaces=self.lnamespace) 
        print "xpath result ", currentValue
        if not currentValue:
            currentValue = ""
        else:
            currentValue = currentValue[0].attrib[attributeName]
        return currentValue

    def getDate(self, daysDiff):
        now = datetime.now()
        dateToReturn = now + timedelta(days=daysDiff)
        return dateToReturn.strftime("%d %b %Y")

    def formatDate(self, sDate):
        if sDate.strip() !="":
            dtObj = datetime.strptime(sDate, '%Y-%m-%d')        
            return dtObj.strftime("%d %b %Y")
        else:
            return sDate
    
    def setTradesDetailsFile(self):
        print "setTradesDetailsFile"
        lock.acquire()
        print "Lock acquired"
        # TO Do: Add a check that directory exists. If not create the folder structure
        print "os.environ['PYTHONPATH'] ", os.environ['PYTHONPATH']
        if TestTrackerTradeSeeding.tradesDataFile == "":
            tempArr = str(os.environ['PYTHONPATH']).split(';')        
            fileName = tempArr[len(tempArr) - 2]
            TestTrackerTradeSeeding.tradesDataFile = fileName
            print "Output File " , TestTrackerTradeSeeding.tradesDataFile 
        lock.release()
         
    def addHeadersToTradesDetailsFile(self):
        lock.acquire()
        headers = sorted(self.headers)        
        print "in addHeadersToTradesDetailsFile"
        if TestTrackerTradeSeeding.createOutputFile:
            TestTrackerTradeSeeding.createOutputFile = False
            f = open(TestTrackerTradeSeeding.tradesDataFile, "w")                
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
            
    def getIRSSWMLData(self):        
        self.addItemToTradeXMLDataDict('Activity Date', self.getDate(0))
        self.addItemToTradeXMLDataDict('Amendment Type', self.getSWMLEntry("//ns:swHeader/ns:swAmendmentType"))
        # ? not so sure about End date
        self.addItemToTradeXMLDataDict('End Date', self.formatDate(self.getSWMLEntry("//ns:swapStream[@id='floatingLeg']/ns:calculationPeriodDates/ns:terminationDate/ns:unadjustedDate")))        
        self.addItemToTradeXMLDataDict('Trade ID', self.getSWMLEntry("//ns:swHeader/ns:tradeId"))        
        self.addItemToTradeXMLDataDict('Currency', self.getSWMLEntry("//ns:swapStream[@id='floatingLeg']/ns:calculationPeriodAmount/ns:calculation/ns:notionalSchedule/ns:notionalStepSchedule/ns:currency"))
        self.addItemToTradeXMLDataDict('Book ID', self.getSWMLEntry("//ns:swPrivateData/ns:swTradingBookId"))
        self.addItemToTradeXMLDataDict('Booking State', self.getSWMLEntry("//ns:swPrivateData/ns:swPrivateBookingState"))
        self.addItemToTradeXMLDataDict('Novation ID', self.getSWMLEntry("//ns:novation/ns:eventId"))
        self.addItemToTradeXMLDataDict('Allocation ID', self.getSWMLEntry("//ns:swHeader/ns:swBlockTradeId"))
        self.addItemToTradeXMLDataDict('Contract State',self.getSWMLEntry("//ns:swHeader/ns:swTradeStatus"))
        self.addItemToTradeXMLDataDict('Clearing House',self.getSWMLEntry("//ns:swPrivateData/ns:swClearingHouse/ns:partyName"))

        #payerPartyRef = self.getSWMLAttributeValue("//ns:swapStream[@id='floatingLeg']/ns:payerPartyReference", "href")
        #trader = self.getSWMLEntry("//ns:swTrader/ns:partyReference[@href='" + payerPartyRef + "']/ancestor::ns:swTrader/ns:swUserName")
        print "trader ", self.trader        
        self.addItemToTradeXMLDataDict('Trader',self.trader)
                
        self.addItemToTradeXMLDataDict('Trade Date', self.formatDate(self.getSWMLEntry("//ns:tradeDate")))
        # so far default value
        self.addItemToTradeXMLDataDict('Restructuring', 'false')
        #self.addItemToTradeXMLDataDict('Released By',self.getSWMLEntry("//ns:swNegotiationParties/ns:swTrader[@id='traderA']/ns:swUserName"))
        self.addItemToTradeXMLDataDict('Product Type',self.getSWMLEntry("//ns:swStructuredTradeDetails/ns:swTemplateName").split(' ')[0])
        self.addItemToTradeXMLDataDict('Private Batch ID',"is not set")
##        self.addItemToTradeXMLDataDict('Clear If Eligible',self.getSWMLEntry("//ns:swPrivateData/ns:swClearing/ns:swEligibleForClearing"))

##        receiverSide = self.getSWMLAttributeValue("//ns:swapStream[@id='floatingLeg']/ns:receiverPartyReference", "href")
##        print "receiverSide ", receiverSide
##        partyName = self.getSWMLEntry("//ns:party[@id='" + receiverSide + "']/ns:partyName")
##        print "partyName ", partyName
##        communityCode = partyName[0:partyName.index("bkleg")]
##        print "communityCode ", communityCode
##        participantId = self.getSWMLEntry("//ns:swTrader/ns:partyReference[@href='" + receiverSide + "']/ancestor::ns:swTrader/ns:swParticipantId")
##        sideName = participantId[len(communityCode + "BK" ) : len(participantId)]
##        partyID = communityCode + "bank" + sideName        
##        self.addItemToTradeXMLDataDict('Counterparty',"%s|%s" % (partyID, partyName))

##        payerPartyReference = self.getSWMLAttributeValue("//ns:swapStream[@id='floatingLeg']/ns:payerPartyReference", "href")
##        entity = self.getSWMLEntry("//ns:party[@id='" + payerPartyReference + "']/ns:partyName")
##        self.addItemToTradeXMLDataDict('Entity',entity)
        
        self.addItemToTradeXMLDataDict('Floating Rate Index',self.getSWMLEntry("//ns:floatingRateCalculation/ns:floatingRateIndex"))
        manualConfirmation = "Set" if self.getSWMLEntry("//ns:swManualConfirmationRequired") == "true" else "Not set"
        self.addItemToTradeXMLDataDict('Manual Confirmation',manualConfirmation)
        self.addItemToTradeXMLDataDict('Novation Date',self.formatDate(self.getSWMLEntry("//ns:novation/ns:novationDate")))
        self.addItemToTradeXMLDataDict('Novation Trade Date',self.formatDate(self.getSWMLEntry("//ns:novation/ns:novationTradeDate")))
        
        eligibleForClearingSwml = self.getSWMLEntry("//ns:swClearing/ns:swEligibleForClearing")
        eligibleForClearing = "Not Determined"
        if eligibleForClearingSwml == "true":
            eligibleForClearing = "Yes"
        if eligibleForClearingSwml == "false":
            eligibleForClearing = "No"
        self.addItemToTradeXMLDataDict('Eligible For Clearing',eligibleForClearing)

        clientClearing = self.getSWMLEntry("//ns:swTradeHeader/ns:swClientClearing")
        if not clientClearing:
            clientClearing = "false"
        self.addItemToTradeXMLDataDict('Client Clearing',clientClearing)
        
    def getEquitySWMLData(self):        
        self.addItemToTradeXMLDataDict('Activity Date', self.getDate(0))
        self.addItemToTradeXMLDataDict('Amendment Type', self.getSWMLEntry("//ns:swHeader/ns:swAmendmentType"))
        # ? not so sure about End date
        self.addItemToTradeXMLDataDict('End Date', self.formatDate(self.getSWMLEntry("//ns:terminationDate[@id='interestTerminationDate']/ns:adjustableDate/ns:unadjustedDate")))        
        self.addItemToTradeXMLDataDict('Trade ID', self.getSWMLEntry("//ns:swHeader/ns:tradeId"))

        paymentCurrencyAttr = self.getSWMLAttributeValue("//ns:interestAmount/ns:paymentCurrency", "href")
        currency = self.getSWMLEntry("//ns:amount/ns:paymentCurrency[@id='" + paymentCurrencyAttr + "']/ns:currency")
        self.addItemToTradeXMLDataDict('Currency', currency)
        
        self.addItemToTradeXMLDataDict('Book ID', self.getSWMLEntry("//ns:swPrivateData/ns:swTradingBookId"))
        self.addItemToTradeXMLDataDict('Booking State', self.getSWMLEntry("//ns:swPrivateData/ns:swPrivateBookingState"))
        self.addItemToTradeXMLDataDict('Novation ID', self.getSWMLEntry("//ns:novation/ns:eventId"))
        self.addItemToTradeXMLDataDict('Allocation ID', self.getSWMLEntry("//ns:swHeader/ns:swBlockTradeId"))
        self.addItemToTradeXMLDataDict('Contract State',self.getSWMLEntry("//ns:swHeader/ns:swTradeStatus"))
        self.addItemToTradeXMLDataDict('Clearing House',self.getSWMLEntry("//ns:swPrivateData/ns:swClearingHouse/ns:partyName"))

        #payerPartyRef = self.getSWMLAttributeValue("//ns:swapStream[@id='floatingLeg']/ns:payerPartyReference", "href")
        #trader = self.getSWMLEntry("//ns:swTrader/ns:partyReference[@href='" + payerPartyRef + "']/ancestor::ns:swTrader/ns:swUserName")
        print "trader ", self.trader                       
        self.addItemToTradeXMLDataDict('Trader',self.trader)
                
        self.addItemToTradeXMLDataDict('Trade Date', self.formatDate(self.getSWMLEntry("//ns:tradeDate")))
        # so far default value
        self.addItemToTradeXMLDataDict('Restructuring', 'false')
        #self.addItemToTradeXMLDataDict('Released By',self.getSWMLEntry("//ns:swNegotiationParties/ns:swTrader[@id='traderA']/ns:swUserName"))
        self.addItemToTradeXMLDataDict('Product Type',self.getSWMLEntry("//ns:swStructuredTradeDetails/ns:swProductType"))
        self.addItemToTradeXMLDataDict('Private Batch ID',"is not set")
        self.addItemToTradeXMLDataDict('Clear If Eligible',self.getSWMLEntry("//ns:swPrivateData/ns:swClearing/ns:swEligibleForClearing"))

##        receiverSide = self.getSWMLAttributeValue("//ns:returnLeg[@legIdentifier='returnLeg']/ns:receiverPartyReference", "href")
##        print "receiverSide ", receiverSide
##        partyName = self.getSWMLEntry("//ns:party[@id='" + receiverSide + "']/ns:partyName")
##        print "partyName ", partyName
##        communityCode = partyName[0:partyName.index("bkleg")]
##        print "communityCode ", communityCode
##        participantId = self.getSWMLEntry("//ns:swTrader/ns:partyReference[@href='" + receiverSide + "']/ancestor::ns:swTrader/ns:swParticipantId")
##        sideName = participantId[len(communityCode + "BK" ) : len(participantId)]
##        partyID = communityCode + "bank" + sideName        
##        self.addItemToTradeXMLDataDict('Counterparty',"%s|%s" % (partyID, partyName))

##        payerPartyReference = self.getSWMLAttributeValue("//ns:returnLeg[@legIdentifier='returnLeg']/ns:payerPartyReference", "href")
##        entity = self.getSWMLEntry("//ns:party[@id='" + payerPartyReference + "']/ns:partyName")
##        self.addItemToTradeXMLDataDict('Entity',entity)
        
        self.addItemToTradeXMLDataDict('Floating Rate Index',self.getSWMLEntry("//ns:floatingRateCalculation/ns:floatingRateIndex"))
        manualConfirmation = "Set" if self.getSWMLEntry("//ns:swManualConfirmationRequired") == "true" else "Not set"
        self.addItemToTradeXMLDataDict('Manual Confirmation',manualConfirmation)
        self.addItemToTradeXMLDataDict('Novation Date',self.formatDate(self.getSWMLEntry("//ns:novation/ns:novationDate")))
        self.addItemToTradeXMLDataDict('Novation Trade Date',self.formatDate(self.getSWMLEntry("//ns:novation/ns:novationTradeDate")))
        self.addItemToTradeXMLDataDict('e',self.formatDate(self.getSWMLEntry("//ns:novation/ns:novationTradeDate")))

        eligibleForClearingSwml = self.getSWMLEntry("//ns:swClearing/ns:swEligibleForClearing")
        eligibleForClearing = "Not Determined"
        if eligibleForClearingSwml == "true":
            eligibleForClearing = "Yes"
        if eligibleForClearingSwml == "false":
            eligibleForClearing = "No"
        self.addItemToTradeXMLDataDict('Eligible For Clearing',eligibleForClearing)

        self.addItemToTradeXMLDataDict('Equity Backload Indicator',"Backloaded" if self.getSWMLEntry("//ns:swBackLoadingFlag") == "true" else "Not Backloaded")

        clientClearing = self.getSWMLEntry("//ns:swTradeHeader/ns:swClientClearing")
        if not clientClearing:
            clientClearing = "false"
        self.addItemToTradeXMLDataDict('Client Clearing',clientClearing)
        
    def getCounteparty(self, receiverObject):
        participantId = receiverObject.participantId        
        partyID = self.getSWMLAttributeValue("//ns:swHeader/ns:swNegotiationParties/ns:swTrader/ns:swParticipantId[text()='" + participantId + "']/ancestor::ns:swTrader/ns:partyReference", "href");        
        sideName = participantId[len(self.comPrefixCode + "BK" ) : len(participantId)]
        partyName = self.comPrefixCode + "bank" + sideName
        legalEntity = self.getSWMLEntry("//ns:party[@id='" + partyID + "']/ns:partyName")
        self.addItemToTradeXMLDataDict('Counterparty',"%s|%s" % (partyName, legalEntity))

    def getLegalEntity(self, receiverObject):
        participantId = receiverObject.participantId        
        partyID = self.getSWMLAttributeValue("//ns:swHeader/ns:swNegotiationParties/ns:swTrader/ns:swParticipantId[text()='" + participantId + "']/ancestor::ns:swTrader/ns:partyReference", "href");
        legalEntity = self.getSWMLEntry("//ns:party[@id='" + partyID + "']/ns:partyName")
        self.addItemToTradeXMLDataDict('Entity',legalEntity)
        
    def appendDictToTradesFile(self):
        # lock this function so it's only accessed by one thread. Only this thread will write a complete row in output file.
        lock.acquire()
        # get the current dictionary. This dictionary will have only one trade data.
        dictOfData = self.tradesXMLData
        print "Writing Trade ID ", dictOfData['Trade ID']
        print "Dict ", dictOfData
        keys = sorted(dictOfData.keys())        
        f = open(TestTrackerTradeSeeding.tradesDataFile, "a")
        # build a string out of all values of this dictionary
        dataLine = ",".join([dictOfData[k] for k in keys])
        print "DataLine ", dataLine
        # write in the file
        f.write(dataLine + "\n")
        f.close()
        lock.release()        

##    def testNew(self):
##        """ Workflow which covers
##            ContractState=New
##        """
##        self.setTradesDetailsFile()       
##        self.addHeadersToTradesDetailsFile()       
##        print "testNew"
##        for cur_file in self.released:
##            fname = PyAPITestCase.srcFilePath(cur_file)            
##            deal = CompleteDirectDeal(self.sender, self.receiver, '{{'+fname+'}}')            
##            print "Deal ", deal            
##            swml = self.sender.DealGetSWML('4-6', deal[0]['sender'])            
##            print "SWML ", swml
##            self.initTradesDataDict()
##            self.setSWMLRoot(swml)                
##            self.getIRSSWMLData()                
##            self.appendDictToTradesFile()
        
    def testAllocated(self):
        """ Workflow which covers
            ContractState=Allocated 
            ContractState=New-Allocation
        """
        self.setTradesDetailsFile()       
        self.addHeadersToTradesDetailsFile()
        self.trader = self.sender.userName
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
            self.getIRSSWMLData()
            self.getCounteparty(self.receiver)
            self.getLegalEntity(self.sender)
            self.appendDictToTradesFile() 

            for i in range(2):
                naDealInfo = self.sender.waitFor({'newStateStr': 'Released', 'swAllocatedParentTradeId': deal[0]['dealId']})
                print "New Allocated Deal Info %i: %s " % (i, naDealInfo)
                swml = self.sender.DealGetSWML('4-6', naDealInfo['dvh'])
                print "New Allocated SWML %i: %s " % (i, swml)
                self.initTradesDataDict()
                self.setSWMLRoot(swml)                
                self.getIRSSWMLData()
                self.getCounteparty(self.receiver)
                self.getLegalEntity(self.sender)
                self.appendDictToTradesFile()
        
    def testAmended(self):
        """ Workflow which covers
            Amended
        """
        self.setTradesDetailsFile()       
        self.addHeadersToTradesDetailsFile()
        self.trader = self.sender.userName
        print "testAmended"
        for cur_file in self.amend:
            fname = PyAPITestCase.srcFilePath(cur_file)
            pd = '<PrivateData/>'
            deal = CompleteDirectDeal(self.sender, self.receiver, '{{'+fname+'}}')[0]
            
            print "New Deal ", deal             
            swml = self.sender.DealGetSWML('4-6', deal['sender'])            
            print "SWML ", swml
            print "*" * 20
            print self.sender.DealGetSWDML('4-2', deal['sender'])   
            print "*" * 20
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
            self.getIRSSWMLData()
            self.getCounteparty(self.receiver)
            self.getLegalEntity(self.sender)
            self.appendDictToTradesFile()         

    def testCancel(self):
        """ Workflow which covers
            Cancelled
        """
        self.setTradesDetailsFile()       
        self.addHeadersToTradesDetailsFile()
        self.trader = self.sender.userName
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
            self.getIRSSWMLData()
            self.getCounteparty(self.receiver)
            self.getLegalEntity(self.sender)
            self.appendDictToTradesFile() 

    def testExit(self):
        """ Workflow which covers
            Exit
        """
        # Get Trade Data Output File from PYPHONPATH
        self.setTradesDetailsFile()
        # Add headers to the output file
        self.addHeadersToTradesDetailsFile()
        # set the trader
        self.trader = self.sender.userName
        print "testExit"
        # insert trades and grab trades info
        for cur_file in self.exit:
            fname = PyAPITestCase.srcFilePath(cur_file)
            pd = '<PrivateData/>'
            # create direct deal
            deal = CompleteDirectDeal(self.sender, self.receiver, '{{'+fname+'}}')[0]
            print "New Deal ", deal
            # get the swml using the dvh of the sender
            swml = self.sender.DealGetSWML('4-6', deal['sender'])            
            print "SWML ", swml
            # create a new dictionary for that new trade. Dictionary will contain keys (our headers) and value will be "" (blank)
            self.initTradesDataDict()
            # set the root for our XML object. When then can use it to get the data with xpath
            self.setSWMLRoot(swml)
            # because it will be old trade we just populate Trade ID (actually we override previously "" value)
            self.addItemToTradeXMLDataDict('Trade ID', self.getSWMLEntry("//ns:swHeader/ns:tradeId"))
            # save new dictionary to a file
            self.appendDictToTradesFile()

            # Create an Exit trade using new trade inserted above
            deal = CompleteExit(self.sender, self.receiver, deal['sender'], 'Exiting')[0]
            print "Cancelled Deal ", deal
            # get the swml
            swml = self.sender.DealGetSWML('4-6', deal['sender'])
            # create a new dictionary for that new trade. Dictionary will contain keys (out headers) and value will be "" (blank)
            self.initTradesDataDict()
            # set the root for our XML object. When then can use it to get the data with xpath
            self.setSWMLRoot(swml)
            # because it will be the latest version of trade we collect more information from the swml
            self.getIRSSWMLData()
            self.getCounteparty(self.receiver)
            self.getLegalEntity(self.sender)
            # save new dictionary to a file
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
        # set the trader
        self.trader = self.sender.userName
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
                
                print "Exp DVH ", novData['olddeal'][0]['outgoing']
                
                swml = self.sender.DealGetSWML('4-6', novData['olddeal'][0]['outgoing']) 
                print "SWML ", swml
                
                self.initTradesDataDict()
                self.setSWMLRoot(swml)                
                self.getIRSSWMLData()
                self.getCounteparty(self.receiver)
                self.getLegalEntity(self.sender)
                self.appendDictToTradesFile()

    def testOutsideNovation(self):
        """ Worflow which covers
            ContractState=New-OutsideNovation
            BookingState=Released
        """
        self.setTradesDetailsFile()       
        self.addHeadersToTradesDetailsFile()
        self.trader = self.sender.userName        
        print "testOutsideNovation"
        for cur_file in self.outsidenovate:
            fname = PyAPITestCase.srcFilePath(cur_file)
            pd = '<PrivateData/>'
            swdml = PyAPITestCase.parseSrcFile(cur_file)

            swdml = RemoveNode(Parse(swdml), '//fpml:swOutsideNovation/fpml:swTransferor/fpml:partyId')
            swdml = RemoveNode(Parse(swdml), '//fpml:swOutsideNovation/fpml:swTransferor')
            
            swdml = ImportFragmentBefore(swdml, '//fpml:swOutsideNovation/fpml:transferee',
                '<swTransferor>' +
                '  <partyId>%s</partyId>' % self.outsidenov_incomingLEBIC +
                '</swTransferor>', namespace='fpml')
            print "Sender: ", self.sender.userName
            swdml = swxml.ReaddressDirectDeal(swdml, self.sender, self.receiver)
            novData = CompleteDirectDeal(self.sender, self.receiver, swdml)[0]
            self.assertEqual(self.sender.waitFor({'dealId': novData['dealId'], 'newState': SWDS_DealUpdated, 'newStateStr': 'Released'})['contractState'], 'New-OutsideNovation')
            print "Outside Novated Deal ", novData            
            swml = self.sender.DealGetSWML('4-6', novData['sender'])            
            print "SWML ", swml
            self.initTradesDataDict()
            self.setSWMLRoot(swml)                
            self.getIRSSWMLData()
            self.getCounteparty(self.receiver)
            self.getLegalEntity(self.sender)
            self.appendDictToTradesFile()
            
    def testExercise(self):
        """ Workflow which covers
            ContractState=Exercise-Cash
            ContractState=Exercise-Physical
            BookingState=Released
        """
        self.setTradesDetailsFile()       
        self.addHeadersToTradesDetailsFile()
        # set the trader
        self.trader = self.sender.userName
        print "testOutsideNovation"
        for cur_file in self.exercise:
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
            
            # If action fails grant user OneStepPhysicalExercise/Trade.Exercise permissions
            deal = CompleteSwaptionPhysicalExercise(self.sender, self.receiver, deal['sender'])[0]            
            self.assertEqual(self.sender.waitFor({'dealId': deal['dealId'], 'majorVer': 2, 'newState': SWDS_DealUpdated, 'newStateStr': 'Released'})['contractState'], 'Exercised-Physical')
            print "SwaptionPhysicalExercise ", deal            
            swml = self.sender.DealGetSWML('4-6', deal['sender'])            
            print "SWML ", swml
            self.initTradesDataDict()
            self.setSWMLRoot(swml)                
            self.getIRSSWMLData()
            self.getCounteparty(self.receiver)
            self.getLegalEntity(self.sender)
            self.appendDictToTradesFile() 

            deal = CompleteDirectDeal(self.sender, self.receiver, '{{'+fname+'}}')[0]
            print "New Deal ", deal            
            swml = self.sender.DealGetSWML('4-6', deal['sender'])            
            print "SWML ", swml
            self.initTradesDataDict()
            self.setSWMLRoot(swml)                
            self.addItemToTradeXMLDataDict('Trade ID', self.getSWMLEntry("//ns:swHeader/ns:tradeId"))               
            self.appendDictToTradesFile()
            
            deal = CompleteSwaptionCashExercise(self.sender, self.receiver, deal['sender'])[0]
            
            self.assertEqual(self.sender.waitFor({'dealId': deal['dealId'], 'majorVer': 2, 'newState': SWDS_DealUpdated, 'newStateStr': 'Released'})['contractState'], 'Exercised-Cash')
            print "SwaptionCashExercise ", deal            
            swml = self.sender.DealGetSWML('4-6', deal['sender'])            
            print "SWML ", swml
            self.initTradesDataDict()
            self.setSWMLRoot(swml)                
            self.getIRSSWMLData()
            self.getCounteparty(self.receiver)
            self.getLegalEntity(self.sender)
            self.appendDictToTradesFile()

    def testPrimeBrokered(self):
        if self.retryCount > 3:
            return

        try:
            self.createPrimeBrokered()
        except PyAPIError:
            print "testPrimeBrokered failed %s. Retry again" % (self.retryCount)
            self.retryCount += 1
            self.testPrimeBrokered()

    def createPrimeBrokered(self):
        """ Workflow which covers
            ContractState=PrimeBrokered
            ContractState=New-PrimeBrokered
            BookingState=Released
        """
        self.setTradesDetailsFile()       
        self.addHeadersToTradesDetailsFile()
        self.trader = self.sender.userName
        print "createPrimeBrokered"
        for cur_file in self.primebroker:
            fname = PyAPITestCase.srcFilePath(cur_file)
            dvhs = CompletePrimeBrokeredDeal(self.sender, self.incoming, self.receiver, '{{'+fname+'}}')            
            #self.dealOutput(self.sender.userName, dvhs['pb'][0], 'Contract State|PrimeBrokered;Booking State|is|Released')
            #self.dealOutput(self.sender.userName, dvhs['execBroker'][0], 'Contract State|New-PrimeBrokered;Booking State|is|Released')
            print "*" * 20
            print dvhs
            print "*" * 20
            self.assertEqual(self.sender.waitFor({'dealId': dvhs['primeBroker'][0]['dealId'], 'newState': SWDS_DealUpdated, 'newStateStr': 'Released'})['contractState'], 'PrimeBrokered')
            #self.assertEqual(self.sender.waitFor({'dealId': dvhs['execBroker'][0]['dealId'], 'newState': SWDS_DealUpdated, 'newStateStr': 'Released'})['contractState'], 'New-PrimeBrokered')
            print "DVHS ", dvhs
            print dvhs['primeBroker'][0]['dealId']            
            swml = self.receiver.DealGetSWML('4-6', dvhs['primeBroker'][0]['primeBroker'])           
            print "SWML ", swml
            self.initTradesDataDict()
            self.setSWMLRoot(swml)                
            self.getIRSSWMLData()
            self.getCounteparty(self.incoming)
            self.getLegalEntity(self.sender)
            self.appendDictToTradesFile()
            
            print dvhs['execBroker'][0]['dealId']
            swml = self.receiver.DealGetSWML('4-6', dvhs['execBroker'][0]['primeBroker'])
            print "SWML ", swml
            self.initTradesDataDict()
            self.setSWMLRoot(swml)                
            self.getIRSSWMLData()
            self.getCounteparty(self.receiver)
            self.getLegalEntity(self.sender)
            self.appendDictToTradesFile()
    
    def _generateNotional(self):
        return str(int(time.strftime('%Y%j%H%M%S')) - 2010000000000) + '.' + str(int(time.time() * 100) % 100)
    
    def _updateNotional(self, swdml, notional):
        for node in EvalXPath(swdml, '//fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:initialValue'):
            node.text = unicode(notional)
        return swdml
        
    def _updateNotionalAndSwitchDir(self, swdml, notional):
        return ReverseDealReceiverPayer(self._updateNotional(swdml, notional))

    def testMatch(self):
        """ Workflow which covers
            ContractState=New-Match
            BookingState=Released
        """
        self.setTradesDetailsFile()       
        self.addHeadersToTradesDetailsFile()
        self.trader = self.sender_ai1.userName
        print "testMatch"
        for cur_file in self.match:
            fname = PyAPITestCase.srcFilePath(cur_file)
            notional = self._generateNotional()

            self.sender_ai1.verbose = True
            self.receiver_ai1.verbose = True
            # Sender submits a matching deal, receiver submits its counterpart               
            deal_a = CompleteDirectDeal(self.sender_ai1, self.receiver_ai1, '{{'+fname+'}}', override=lambda swdml: self._updateNotional(swdml, notional))[0]
            print deal_a
            deal_b = CompleteDirectDeal(self.receiver_ai1, self.sender_ai1, '{{'+fname+'}}', override=lambda swdml: self._updateNotionalAndSwitchDir(swdml, notional))[0]
            print deal_b
            # Get the survivor
            deal = CompleteMatchDeal(self.sender_ai1, self.receiver_ai1, deal_a, deal_b)[0]
            print deal
            swml = self.sender_ai1.DealGetSWML('4-6', deal['sender'])            
            print "SWML ", swml
            self.initTradesDataDict()
            self.setSWMLRoot(swml)                
            self.getIRSSWMLData()
            self.getCounteparty(self.receiver_ai1)
            self.getLegalEntity(self.sender_ai1)
            self.appendDictToTradesFile()

    def _updateOutsideNovationParty(self, swdml, remaining, transferee, transferor):
        swdml = PyAPITestCase.parseSrcFile(swdml)
        swdml = RemoveNode(Parse(swdml), '//fpml:swOutsideNovation/fpml:swTransferor/fpml:partyId')
        swdml = RemoveNode(Parse(swdml), '//fpml:swOutsideNovation/fpml:swTransferor')
        swdml = ImportFragmentBefore(swdml, '//fpml:swOutsideNovation/fpml:transferee',
                                              '<swTransferor>' +
                                                '  <partyId>%s</partyId>' % transferor +
                                              '</swTransferor>', namespace='fpml')
        return swxml.ReaddressDirectDeal(swdml, remaining, transferee)

    def testOutsideNovationMatch(self):
        """ Workflow which covers
            ContractState=New-OutsideNovation-Match
            BookingState=Released
        """
        # Note: This func requires a code change in deal.py for CompleteMatchDeal()
        #self.sender_ai2.verbose = True
        #self.receiver_ai2.verbose = True
        self.setTradesDetailsFile()       
        self.addHeadersToTradesDetailsFile()
        self.trader = self.sender_ai2.userName
        print "testOutsideNovationMatch"
        for cur_file in self.outsidenovate:
            fname = PyAPITestCase.srcFilePath(cur_file)
            pd = '<PrivateData/>'
            notional = self._generateNotional()
            deal_a = CompleteDirectDeal(self.sender_ai2, self.receiver_ai2, self._updateOutsideNovationParty(cur_file, self.sender_ai2, self.receiver_ai2, self.outsidenov_incomingLEBIC), override=lambda swdml: self._updateNotional(swdml, notional))[0]
            deal_b = CompleteDirectDeal(self.receiver_ai2, self.sender_ai2, self._updateOutsideNovationParty(cur_file, self.receiver_ai2, self.sender_ai2, self.outsidenov_incomingLEBIC), override=lambda swdml: self._updateNotionalAndSwitchDir(swdml, notional))[0]
            # Get the survivor
            deal = CompleteMatchDeal(self.sender_ai2, self.receiver_ai2, deal_a, deal_b, isOutsideNovation=True)[0]
            print deal
            swml = self.sender_ai2.DealGetSWML('4-6', deal['sender'])
            print "SWML ", swml            
            self.initTradesDataDict()
            self.setSWMLRoot(swml)                
            self.getIRSSWMLData()
            self.getCounteparty(self.receiver_ai2)
            self.getLegalEntity(self.sender_ai2)
            self.appendDictToTradesFile()

    def testAmendedMatch(self):
        """ Workflow which covers
            ContractState=Amended-Match
            BookingState=Pending
        """
        self.setTradesDetailsFile()       
        self.addHeadersToTradesDetailsFile()
        self.trader = self.sender_ai1.userName
        print "testAmendedMatch"
        for cur_file in self.match:
            fname = PyAPITestCase .srcFilePath(cur_file)
            pd = '<PrivateData/>'
            notional = self._generateNotional()

            # Sender submits a matching deal, receiver submits its counterpart               
            deal_a = CompleteDirectDeal(self.sender_ai1, self.receiver_ai1, '{{'+fname+'}}', override=lambda swdml: self._updateNotional(swdml, notional))[0]
            deal_b = CompleteDirectDeal(self.receiver_ai1, self.sender_ai1, '{{'+fname+'}}', override=lambda swdml: self._updateNotionalAndSwitchDir(swdml, notional))[0]
            # Get the survivor
            deal = CompleteMatchDeal(self.sender_ai1, self.receiver_ai1, deal_a, deal_b)[0]
            deal['sender'] = self.sender_ai1.SubmitMatchAmendment(deal['sender'], swxml.ReaddressDirectDeal(PyAPITestCase.parseSrcFile(cur_file), self.sender_ai1, self.receiver), pd, self.receiver, '')
            deal2 = {'dealId': self.sender_ai1.DealGetIDVersionsAndSide(deal['sender'])[0]}
            self.assertEqual(self.sender_ai1.waitFor({'newState': swig_pyapi.SWDS_DealUpdated, 'dvh': deal['sender'], 'majorVer': 1, 'newStateStr': 'Sent'})['contractState'], 'Amended-Match')
            print deal
            print self.sender_ai1.DealGetIDVersionsAndSide(deal['sender'])
            print deal2
            swml = self.sender_ai1.DealGetSWML('4-6', deal['sender'])
            print "SWML ", swml            
            self.initTradesDataDict()
            self.setSWMLRoot(swml)                
            self.getIRSSWMLData()
            self.getCounteparty(self.receiver_ai1)
            self.getLegalEntity(self.sender_ai1)
            self.appendDictToTradesFile()

    def testCancelledMatch(self):
        """ Workflow which covers
            ContractState=Cancelled-Match
            BookingState=Pending
        """
        self.setTradesDetailsFile()       
        self.addHeadersToTradesDetailsFile()
        self.trader = self.sender_ai1.userName
        print "testCancelledMatch"
        for cur_file in self.match:
            fname = PyAPITestCase .srcFilePath(cur_file)
            pd = '<PrivateData/>'
            notional = self._generateNotional()

            # Sender submits a matching deal, receiver submits its counterpart               
            deal_a = CompleteDirectDeal(self.sender_ai1, self.receiver_ai1, '{{'+fname+'}}', override=lambda swdml: self._updateNotional(swdml, notional))[0]
            deal_b = CompleteDirectDeal(self.receiver_ai1, self.sender_ai1, '{{'+fname+'}}', override=lambda swdml: self._updateNotionalAndSwitchDir(swdml, notional))[0]
            # Get the survivor
            deal = CompleteMatchDeal(self.sender_ai1, self.receiver_ai1, deal_a, deal_b)[0]
            deal['sender'] = self.sender_ai1.SubmitMatchCancellation(deal['sender'], '', pd, self.receiver, '')
            deal2 = {'dealId': self.sender_ai1.DealGetIDVersionsAndSide(deal['sender'])[0]}            
            self.assertEqual(self.sender_ai1.waitFor({'newState': swig_pyapi.SWDS_DealUpdated, 'dvh': deal['sender'], 'majorVer': 1, 'newStateStr': 'Sent'})['contractState'], 'Cancelled-Match')
            print deal
            print self.sender_ai1.DealGetIDVersionsAndSide(deal['sender'])
            print deal2
            swml = self.sender_ai1.DealGetSWML('4-6', deal['sender'])
            print "SWML ", swml            
            self.initTradesDataDict()
            self.setSWMLRoot(swml)                
            self.getIRSSWMLData()
            self.getCounteparty(self.receiver_ai1)
            self.getLegalEntity(self.sender_ai1)
            self.appendDictToTradesFile()

    def testPositionChange(self):
        """ Workflow which covers
            ContractState=Amended
            BookingState=Released
            AmendmentType=Partial Termination
        """
        self.setTradesDetailsFile()       
        self.addHeadersToTradesDetailsFile()
        self.trader = self.sender.userName
        print "testPositionChange"
        for cur_file in self.positionChange:
            fname = PyAPITestCase.srcFilePath(cur_file)
            deal = CompleteDirectDeal(self.sender, self.receiver, '{{'+fname+'}}')[0]
            swdml = ReaddressDirectDeal(PyAPITestCase.readSrcFile(cur_file), self.sender, self.receiver)
            positionChangeXml = GeneratePositionChangeXML(swdml, amendmentType='Termination', terminationType='Partial', numberOfUnits='1')
            deal = CompletePositionChange(self.sender, self.receiver, deal['sender'], positionChangeXml)[0]
            print deal
            swml = self.sender.DealGetSWML('4-9', deal['sender'])            
            print "SWML ", swml
            self.lnamespace = {'ns':'http://www.fpml.org/2010/FpML-4-9'}
            self.initTradesDataDict()
            self.setSWMLRoot(swml)                
            self.getEquitySWMLData()
            self.getCounteparty(self.receiver)
            self.getLegalEntity(self.sender)
            self.appendDictToTradesFile()
        
    def testNew(self):
        """ Workflow which covers
            ContractState=New
            BookingState=Pending
            BookingState=Done
            BookingState=Released
            BookingState=Cleared
            BookingState=Error
            BookingState=Expired
            BookingState=Novated
            BookingState=Received
            BookingState=Validate
            BookingState=Withdrawn
        """
        self.setTradesDetailsFile()       
        self.addHeadersToTradesDetailsFile()
        self.trader = self.sender.userName
        print "testNew"
        pd = '<PrivateData/>'
        for cur_file in self.released:
            fname = PyAPITestCase.srcFilePath(cur_file)
            # BS=Pending
            deal = CompleteDirectDeal(self.sender, self.receiver, '{{'+fname+'}}', submitOnly=True)[0]
            print deal
            swml = self.sender.DealGetSWML('4-6', deal['sender'])            
            print "SWML ", swml
            self.initTradesDataDict()
            self.setSWMLRoot(swml)                
            self.getIRSSWMLData()
            self.getCounteparty(self.receiver)
            self.getLegalEntity(self.sender)
            self.appendDictToTradesFile()
            #self.dealOutput(self.sender.userName, deal, 'Contract State|New;Booking State|is|Pending')
            # BS=Done
            deal = CompleteDirectDeal(self.sender, self.receiver, '{{'+fname+'}}', submitOnly=True)[0]            
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], pd)
            deal['receiver'] = self.receiver.DealAffirm(deal['receiver'], '', pd, 'By pyapi')
            print deal
            swml = self.receiver.DealGetSWML('4-6', deal['receiver'])            
            print "SWML ", swml
            self.initTradesDataDict()
            self.setSWMLRoot(swml)                
            self.getIRSSWMLData()
            self.getCounteparty(self.receiver)
            self.getLegalEntity(self.sender)
            self.appendDictToTradesFile()
            #self.dealOutput(self.sender.userName, deal, 'Contract State|New;Booking State|is|Done')
            # BS=Released
            deal = CompleteDirectDeal(self.sender, self.receiver, '{{'+fname+'}}')[0]
            #self.dealOutput(self.sender.userName, deal, 'Contract State|New;Booking State|is|Released')
            self.assertEqual(self.sender.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})['contractState'], 'New')
            print deal
            swml = self.sender.DealGetSWML('4-6', deal['sender'])            
            print "SWML ", swml
            self.initTradesDataDict()
            self.setSWMLRoot(swml)                
            self.getIRSSWMLData()
            self.getCounteparty(self.receiver)
            self.getLegalEntity(self.sender)
            self.appendDictToTradesFile()            
            # BS=Cleared, Error, Expired, Novated, Received, Validated
            for bs in ('Cleared', 'Error', 'Expired', 'Novated', 'Received', 'Validated'):
                deal = CompleteDirectDeal(self.sender, self.receiver, '{{'+fname+'}}')[0]                
                dvh = self.sender.DealUpdate(deal['sender'], SinkUpdate(swPrivateData(swPrivateBookingState=bs)))
                self.assertEqual(self.sender.waitFor({'dealId': deal['dealId'], 'newStateStr': bs})['contractState'], 'New')
                print deal
                swml = self.sender.DealGetSWML('4-6', dvh)            
                print "SWML ", swml
                self.initTradesDataDict()
                self.setSWMLRoot(swml)                
                self.getIRSSWMLData()
                self.getCounteparty(self.receiver)
                self.getLegalEntity(self.sender)
                self.appendDictToTradesFile()                
                #self.dealOutput(self.sender.userName, deal, 'Contract State|New;Booking State|is|%s' % (bs))
            # BS=Withdrawn
            deal = CompleteDirectDeal(self.sender, self.receiver, '{{'+fname+'}}', submitOnly=True)[0]
            deal['sender'] = self.sender.DealWithdraw(deal['sender'])
            print deal
            swml = self.sender.DealGetSWML('4-6', deal['sender'])            
            print "SWML ", swml
            self.initTradesDataDict()
            self.setSWMLRoot(swml)                
            self.getIRSSWMLData()
            self.getCounteparty(self.receiver)
            self.getLegalEntity(self.sender)
            self.appendDictToTradesFile()    
            #self.dealOutput(self.sender.userName, deal, 'Contract State|New;Booking State|is|Withdrawn')
            
if __name__ == "__main__":
    main_test()
    