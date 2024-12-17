""" Script to submit all swdml files in a dir modifying tradeDate prior to submission """

import glob
from pyapi.util import *
from pyapi.deal import CompleteDirectDeal
from pyapi.swxml import SetValue, PrivateData, NodeDoesNotExist, RemoveNode, GetValue, Print
from datetime import date, timedelta
import calendar

debug = False
tenor = 6
overrideDate = date.today()

directory = ['M:\MarkitWire_QTP\TradeData\SWDML\IRS\3.0\Seeding',
             'M:\MarkitWire_QTP\TradeData\SWDML\FRA\3.0\Seeding',
             'M:\MarkitWire_QTP\TradeData\SWDML\OIS\3.0\Seeding',
             'M:\MarkitWire_QTP\TradeData\SWDML\BasisSwap\4.2\Seeding',
             'M:\MarkitWire_QTP\TradeData\SWDML\CapFloor\3.0\Seeding',
             'M:\MarkitWire_QTP\TradeData\SWDML\CrossCurrencyIRS\4.2\Seeding',
             'M:\MarkitWire_QTP\TradeData\SWDML\ZCInflationSwap\4.2\Seeding',
             'M:\MarkitWire_QTP\TradeData\SWDML\Swaption\3.0\Seeding',
             'M:\MarkitWire_QTP\TradeData\SWDML\CrossCurrencyBasisSwap\4.2\Seeding',]
             
extension = '.xml.swdml.xml'

def buildTradeList(dir, extension):
    """ Build list of all trades in a dir """
    trades = []
    trades.extend(glob.glob(os.path.join(dir, '*' + extension)))
    return trades

autoSendForClearingProducts = ["Single Currency Interest Rate Swap", "OIS", "Single Currency Basis Swap",]
fixedFloatStreamProducts = ["SingleCurrencyInterestRateSwap",]
floatFloatStreamProducts = ["Single Currency Basis Swap", "Cross Currency Basis Swap"]
singleFloatStreamProducts = ["CapFloor"]
fra = ["FRA",]
swaption = ["Swaption",]

def SetClearingOff(swdml):
    try:
        product = GetValue(swdml, '//fpml:swProductType')
        if product in autoSendForClearingProducts:
            swdml = SetValue(swdml, 'swAutoSendForClearing', 'false')
        else:
            swdml = RemoveNode(swdml, 'swAutoSendForClearing')
        return swdml
    except NodeDoesNotExist:
        return swdml

def outputToFile(fileName, output):
    global debug
    with open(fileName, 'a') as f:
        if debug:
            print str(output),
        f.write(str(output) + '\n')
                
class EMIR_TradeSeeding_Rates(PyAPITestCase):
    useESMASD = True
    if useESMASD:
        users = {'sender':       'ESMASDenduserAeut1',
                 'receiver':     'ESMASDsinglesidedAssu1'}

        user_LEs = [['ESMASDEULEA1', 'ESMASDSSLEA1'],]
    else:
        users = {'sender':       'SRTbankAdapi1',
                 'receiver':     'SRTbankBdapi1'}

        user_LEs = [['SRTBKLEA1', 'SRTBKLEB1'],]

    def testEMIR_TradeSeeding_Rates(self):
        global tenor
        global overrideDate
        
        print '\ntestEMIR_TradeSeeding_Rates:'

        basePath = 'X:\EMIR_Seeding'
        successFile = os.path.join(basePath, 'success.log')
        failureFile = os.path.join(basePath, 'failure.log')
        tempFile = os.path.join(basePath, 'temp.xml')
        
        def override(swdml):
            global tenor
            global overrideDate
            swdml = SetClearingOff(swdml)
            swdml = SetValue(swdml, '//swml:swManualConfirmationRequired', 'true')
            
            # Calculate endDate and breakDate
            termDate = overrideDate + timedelta(tenor*365/12)
            breakDate = overrideDate + timedelta(1)
            
            rollConvention = str(termDate.day)
            # the 31st is not allowed as a rolldate by the XML stylesheet, so we have to use EOM (end of month) instead.
            if rollConvention == "31":
                rollConvention = "EOM"

            swdml = SetValue(swdml, '//fpml:tradeHeader/fpml:tradeDate', overrideDate)
            product = GetValue(swdml, '//fpml:swProductType')
            if product in fixedFloatStreamProducts:
                for leg in ['floatingLeg', 'fixedLeg']:
                    swdml = SetValue(swdml, '//fpml:swapStream[@id="%s"]//fpml:effectiveDate/fpml:unadjustedDate' % leg, overrideDate.strftime('%Y-%m-%d'))
                    swdml = SetValue(swdml, '//fpml:swapStream[@id="%s"]//fpml:terminationDate/fpml:unadjustedDate' % leg, termDate.strftime('%Y-%m-%d'))
                    swdml = SetValue(swdml, '//fpml:cashSettlementPaymentDate/fpml:adjustableDates/fpml:unadjustedDate', breakDate.strftime('%Y-%m-%d'))
                    swdml = SetValue(swdml, '//fpml:swapStream[@id="%s"]//fpml:rollConvention' % leg, rollConvention)
            if product in floatFloatStreamProducts:
                for leg in ['floatingLeg', 'floatingLeg2']:
                    swdml = SetValue(swdml, '//fpml:swapStream[@id="%s"]//fpml:effectiveDate/fpml:unadjustedDate' % leg, overrideDate.strftime('%Y-%m-%d'))
                    swdml = SetValue(swdml, '//fpml:swapStream[@id="%s"]//fpml:terminationDate/fpml:unadjustedDate' % leg, termDate.strftime('%Y-%m-%d'))
                    swdml = SetValue(swdml, '//fpml:swapStream[@id="%s"]//fpml:rollConvention' % leg, rollConvention)
            if product in singleFloatStreamProducts:
                for leg in ['floatingLeg']:
                    swdml = SetValue(swdml, '//fpml:capFloorStream[@id="%s"]//fpml:effectiveDate/fpml:unadjustedDate' % leg, overrideDate.strftime('%Y-%m-%d'))
                    swdml = SetValue(swdml, '//fpml:capFloorStream[@id="%s"]//fpml:terminationDate/fpml:unadjustedDate' % leg, termDate.strftime('%Y-%m-%d'))
                    swdml = SetValue(swdml, '//fpml:capFloorStream[@id="%s"]//fpml:rollConvention' % leg, rollConvention)
            if product in fra:
                swdml = SetValue(swdml, '//fpml:fra//fpml:adjustedEffectiveDate', overrideDate.strftime('%Y-%m-%d'))
                swdml = SetValue(swdml, '//fpml:fra//fpml:adjustedTerminationDate', termDate.strftime('%Y-%m-%d'))
                swdml = SetValue(swdml, '//fpml:fra/fpml:paymentDate/fpml:unadjustedDate', breakDate.strftime('%Y-%m-%d'))
                swdml = SetValue(swdml, '//fpml:fra/fpml:calculationPeriodNumberOfDays', '182')
            if product in swaption:
                swdml = SetValue(swdml, '//fpml:cashSettlementPaymentDate/fpml:businessDateRange/fpml:unadjustedFirstDate', breakDate.strftime('%Y-%m-%d'))
            outputToFile(tempFile, Print(swdml))
            return swdml


        for le in self.user_LEs:
            outputToFile(successFile, '-'*60)
            outputToFile(failureFile, '-'*60)
            
            ### Set required tenor
            tenor = 6  #6month tenor
            #tenor = 10*12   #10year tenor
            outputToFile(successFile, 'using tenor: 6m')
            outputToFile(failureFile, 'using tenor: 6m')
            
            ### Set required overrideDate
            #overrideDate = date(2012, 8, 15)
            overrideDate = date(2012, 8, 16)
            #overrideDate = date(2012, 6, 6)
            overrideDate = date.today() + timedelta(days=1)
            outputToFile(successFile, 'using tradeDate: ' + overrideDate.strftime('%Y-%m-%d'))
            outputToFile(failureFile, 'using tradeDate: ' + overrideDate.strftime('%Y-%m-%d'))

            outputToFile(successFile, 'using legal entities: ' + str(le))
            outputToFile(failureFile, 'using legal entities: ' + str(le))
            
            self.sender.defaultLE, self.receiver.defaultLE = le
            self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
            self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()

            for dir in directory:
                for trade in buildTradeList(dir, extension):
                    try:
                        deal = CompleteDirectDeal(self.sender, self.receiver, '{{' + trade + '}}', override=override)[0]
                        outputToFile(successFile, str(deal['dealId']) + ': ' + trade)
                    except Exception, e:
                        outputToFile(failureFile, 'FAILED: ' + trade)
                        outputToFile(failureFile, e)
            
if __name__ == '__main__':
    main_test()
