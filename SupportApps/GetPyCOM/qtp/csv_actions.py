# Functions to support csv to xml and submission

from pyapi.util import *
from pyapi.swxml import ReaddressDirectDeal, Parse, EvalXPath, GetValue, Print, ReverseDeal, SetValue
from pyapi.deal import CompleteDirectDeal
import os
import time

def generateUniqueNotional():
    return str(int(time.strftime('%Y%j%H%M%S')) - 2010000000000) + '.' + str(int(time.time() * 100) % 100)

def updateUSIValue(swdml, usi):
    swdml = Parse(swdml)
    print 'updateUSIValue with: %s' % str(usi)
    xpath = '//fpml:swTradeEventReportingDetails/fpml:swReportingRegimeInformation/fpml:swUniqueTransactionId/fpml:swTradeId[@tradeIdScheme=\"http://www.fpml.org/coding-scheme/external/unique-transaction-identifier\"]'
    for node in EvalXPath(swdml, xpath):
        node.text = str(usi).replace(".", "")
    return swdml

def updateNotional(swdml, notional):
    swdml = Parse(swdml)
    product = GetValue(swdml, 'swProductType')
    if product in ('SingleCurrencyInterestRateSwap','OIS','Single Currency Basis Swap'):
        xpath = '//fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:initialValue'
    else:
        raise ValueError('unhandled product type: %s' % product)	

    for node in EvalXPath(swdml, xpath):
        node.text = unicode(notional)
    
    return swdml

def updatePayRecDirection(swdml):
    # Switch payer/receiver
    ret_swdml = ReverseDeal(swdml, (('receiverPartyReference', 'payerPartyReference'),))

    return ret_swdml
    
def updateMandatoryClearing(swdml):
    swdml = Parse(swdml)
    for node in EvalXPath(swdml, '//fpml:swMandatoryClearing'):
        node.getparent().remove(node)
    return swdml

def updateSideADeal(swdml, notional):
    # Update notional with unique value
    swdml = updateNotional(swdml, notional)

    # Update USI with unique value
    swdml = updateUSIValue(swdml, notional)

    return swdml

def updateSideBDeal(swdml, notional):
    # Update notional with unique value
    swdml = updateNotional(swdml, notional)

    # Update USI with unique value
    swdml = updateUSIValue(swdml, notional)

    # Switch payer and receiver
    swdml = updatePayRecDirection(swdml)
    
    return swdml

	
def SubmitAllCSVData(sender, receiver, csvFile):
    """
    Sender submits all csv trade records to receiver
    """
    #isfile?
    ret = {}
    print 'ENTER: SubmitAllCSVData'
    f = file(csvFile, 'r').readlines()
    cols = f[0]
    data = f[1:]
    for row in data:
        key = cols.split(',')
        for index, item in enumerate(key):
            if item == 'g_OurRef':
                uniqueIndex = index
        notional = generateUniqueNotional()
        xml = sender.CSVToXML('LongSWDML', '4-2', swig_pyapi.SW_CSV_FAMILY_BACKLOAD, cols, row)
        xml = ReaddressDirectDeal(xml, sender, receiver)
        deal = CompleteDirectDeal(sender, receiver, xml, override=lambda swdml: updateUSIValue(swdml, notional))
        ret[deal['dealId']] = row.split(',')[uniqueIndex]
        print '--',row.split(',')[uniqueIndex],'->','dealId:',deal['dealId']
    return ret

def SubmitAllCSVDataAutoMatch(sender, receiver, csvFile,senderLE,receiverLE):
    #"""
    #submits the csv data by both sides to enable auto matching
    #"""
    ret = {}
    print 'ENTER: SubmitAllCSVDataAutoMatch'
    f = file(csvFile, 'r').readlines()
    cols = f[0]
    data = f[1:]
    for row in data:
        key = cols.split(',')
        for index, item in enumerate(key):
            if item == 'g_OurRef':
                uniqueIndex = index
        notional = generateUniqueNotional()
        xml = sender.CSVToXML('LongSWDML', '4-2', swig_pyapi.SW_CSV_FAMILY_BACKLOAD, cols, row)
        pd=sender.CSVToXML(swig_pyapi.SW_XMLTYPE_PRIVATE_DATA_XML, '', swig_pyapi.SW_CSV_FAMILY_BACKLOAD, cols, row)
        sender.pd = SetValue(pd,'//PrivateData/swTradingBookId',"Book1")
        print 'Privatedata', pd
        # Sender submits
        time.sleep(2) # delays for 2 seconds
        sender.defaultLE = senderLE
        receiver.defaultLE = receiverLE
        xml = ReaddressDirectDeal(xml, sender, receiver)
        deal_a = CompleteDirectDeal(sender, receiver, xml, override=lambda swdml: updateSideADeal(swdml, notional))
        if type(deal_a) is list:
           deal_a = deal_a[0]

        # Receiver Submits
        time.sleep(2) # delays for 2 seconds
        xml = ReaddressDirectDeal(xml, receiver, sender)
        receiver.pd = sender.pd
        deal_b = CompleteDirectDeal(receiver, sender, xml, override=lambda swdml: updateSideBDeal(swdml, notional))
        if type(deal_b) is list:
            deal_b = deal_b[0]

        # Get the survivor
        withdrawn = {}
        surviving=  {}
        for who, candidate in ((sender, deal_a), (receiver, deal_b)):
            # Return found notification which matches criteria
            n = who.waitFor({'dealId':set((deal_a['dealId'], deal_b['dealId'])),
                             'contractState':'New-Match', 'newState':swig_pyapi.SWDS_DealUpdated, 'newStateStr':'Released'})
            print 'n is', n['dealId']            
            # Which dealId was it that we got back?           
            if n['dealId'] == candidate['dealId']:
                surviving['dealId'] = n['dealId']                
            else:
                withdrawn['dealId'] = candidate['dealId']             

        ret[surviving['dealId']] = row.split(',')[uniqueIndex]
    return ret


