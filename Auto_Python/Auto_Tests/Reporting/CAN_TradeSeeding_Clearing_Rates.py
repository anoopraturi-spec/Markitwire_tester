__author__ = 'Rachel.Beth'
""" Clearing Trades for CAN Seeding - Rates Asset class """


from auto_testbase import *
from pyapi.mwxml.mwPrivateData import PrivateData
from auto_logger import AutoLogger
from pyapi.deal import CompleteDirectDeal
from pyapi.swxml import (GetValue)
from pyapi.util import *
from pyapi.mwxml.mwSCML import *
import swig_pyapi
import os

from auto_permissions import PermissionFns

def runPerms(self,filename):
   self.permissionFns = PermissionFns(self)
   self.permissionFns.setupPermissions(filename,10)

def outputToFile(fileName, output):
    with open(fileName, 'a') as f:
        f.write(str(output) + '\n')

class CAN_TradeSeedingClearing(PyAPITestCase):

    users = {'sender':           'CASEEDbankAdapi2',
                 'receiver':        'CASEEDbankBdapi2',
                 'eurexclearer':         'eurex_automation2',
                 'lchclearer':     'LCH_AUTOMATION' }


    tradeD2D = ('{{' + os.path.join(os.environ['AUTOPYTHON_TEST_BASEPATH'],'TradeData','SWDML','SingleCurrencyInterestRateSwap',
                                    '4_2','Seeding','IRS_EUR10Y_TDateNov14_AutoClear.xml.swdml.xml') + '}}',)

    tradeD2C = ('{{' + os.path.join(os.environ['AUTOPYTHON_TEST_BASEPATH'],'TradeData','SWDML','SingleCurrencyInterestRateSwap',
                                    '4_2','Seeding','IRS_EUR10Y_TDateNov14_CC.xml.swdml.xml') + '}}',)


    start_count = 1
    trade_count = 2

    db = os.getenv('SW_UNIT_TEST_DB')

    log = AutoLogger().getAutoLogger()

    @gen_curried_tests(trade=tradeD2D)
    def test_D2DClearSeed(self,trade):
        """
        #AREG-497 - Clearing CASEEDBKLEA1/CASEEDBKLEB1/EUREX
        """
        logFile = os.path.join(os.environ['AUTOPYTHON_TEST_BASEPATH'], 'SupportFiles\\TradeSeeding\\CASEED\\D2D_ClearEurex.log')

        perm_file = ([os.path.join('Reporting', 'Seeding', 'CASEED_UserPermissions_Set1.txt')])

        runPerms(self,perm_file)

        self.sender.defaultLE, self.receiver.defaultLE = 'CASEEDBKLEA1', 'CASEEDBKLEB1'
        self.sender.bic,self.receiver.bic,self.eurexclearer.bic = self.sender.defaultLE, self.receiver.defaultLE,'EUXCDEFFXXX'
        self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()

        for x in range(self.start_count, self.trade_count):

            deal = CompleteDirectDeal(self.sender, self.receiver, trade)
            self.sender.waitFor({'dealId': deal['dealId'], 'majorVer': 2, 'contractState': 'Clearing', 'newStateStr': 'SentForClearing'})
            self.receiver.waitFor({'dealId': deal['dealId'], 'majorVer': 2, 'contractState': 'Clearing', 'newStateStr': 'SentForClearing'})


            dvh = self.eurexclearer.waitFor({'dealId': deal['dealId'], 'newStateStr': 'SentForClearing'})['dvh']
            chXML = SCML(Accept(ClearingServiceTradeReference=deal['dealId']),MatchingServiceTradeReference=deal['dealId'])
            self.eurexclearer.DealUpdate(dvh,chXML)

            self.log.info(deal['dealId'])

            #write to log file
            info = ['Trade Input: '+ str(x),self.db,' Cleared/Released: ' + str(deal['dealId'])]
            outputToFile(logFile, ','.join(info))


    @gen_curried_tests(trade=tradeD2D)
    def test_D2DClearDividedSeed(self,trade):
        """
        #AREG-497 - Clearing CASEEDBKLEA1/CASEEDBKLEB1/LCH
        """
        logFile = os.path.join(os.environ['AUTOPYTHON_TEST_BASEPATH'], 'SupportFiles\\TradeSeeding\\CASEED\\D2DClearDivided.log')

        perm_file = ([os.path.join('Reporting', 'Seeding', 'CASEED_ClearDivided.txt')])
        runPerms(self,perm_file)


        self.sender.defaultLE, self.receiver.defaultLE = 'CASEEDBKLEA2', 'CASEEDBKLEB2'
        self.sender.bic,self.receiver.bic,self.lchclearer.bic = self.sender.defaultLE, self.receiver.defaultLE,'LCHLGB22XXX'
        self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()

        for x in range(self.start_count, self.trade_count):
            deal = CompleteDirectDeal(self.sender, self.receiver, trade)

            self.sender.waitFor({'dealId': deal['dealId'], 'majorVer': 2, 'contractState': 'Clearing', 'newStateStr': 'SentForClearing'})
            self.receiver.waitFor({'dealId': deal['dealId'], 'majorVer': 2, 'contractState': 'Clearing', 'newStateStr': 'SentForClearing'})



            dvh = self.lchclearer.waitFor({'dealId': deal['dealId'], 'newStateStr': 'SentForClearing'})['dvh']
            id = "%s-2" % deal['dealId']
            chXML = SCML(Accept(ClearingServicePartyATradeReference=id,
                                ClearingServicePartyBTradeReference=id,
                                        AcceptText='Accepted'),
                                MatchingService='SWIRE',
                                MatchingServiceTradeReference=id)
            self.lchclearer.DealUpdate(dvh,chXML)
            self.log.info(deal['dealId'])
            self.log.info('Getting Beta trades')
            #Get Beta trades
            deal['sender'] = self.sender.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swmlA = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])

            deal['receiver'] = self.receiver.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swmlB = self.receiver.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['receiver'])

            BetaA = GetValue(swmlA, "//fpml:swExtendedTradeDetails/swTradeHeader/swAssociatedTrades/swAssociatedTrade")
            BetaB = GetValue(swmlB, "//fpml:swExtendedTradeDetails/swTradeHeader/swAssociatedTrades/swAssociatedTrade")


            info = ['Trade Input: '+ str(x),self.db,' Cancelled/Released: ' + str(deal['dealId']), " BetaA - " + str(BetaA) ," BetaB - " + str(BetaB)]
            outputToFile(logFile, ','.join(info))
            self.log.info(info)

    @gen_curried_tests(trade=tradeD2C)
    def test_D2C_ClearingSeed(self,trade):
        """
        #AREG-497 - Client Clearing CASEEDBKLEA1/CASEEDBKLEB1/LCH/CASEEDBKLEC1 - Clearing Broker
         """

        logFile = os.path.join(os.environ['AUTOPYTHON_TEST_BASEPATH'], 'SupportFiles\\TradeSeeding\\CASEED\\D2C_ClearEurex.log')

        self.sender.defaultLE, self.receiver.defaultLE, self.receiver.privateFundLE, self.receiver.clearingBrokerId  = 'CASEEDBKLEA1', 'CASEEDBKLEB1', 'CASEEDBKLEB1','CASEEDBKLEC1'
        self.sender.bic,self.receiver.bic,self.eurexclearer.bic = self.sender.defaultLE, self.receiver.defaultLE,'EUXCDEFFXXX'
        self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()

        perm_file = ([os.path.join('Reporting', 'Seeding', 'CASEED_revokeEurexMembershipPartyB.txt')])
        runPerms(self,perm_file)

        for x in range(self.start_count, self.trade_count):
            print x
            deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True)
            print deal['sender']
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
            deal['receiver'] = self.receiver.DealAffirm(deal['receiver'], '', PrivateData(swPrivateFundId=self.receiver.privateFundLE, swClearingBrokerId=self.receiver.clearingBrokerId,swTradingBookId='Book1').toxml(), '')
            deal['receiver'] = self.receiver.DealRelease(deal['receiver'], self.receiver.pd)
            deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})['dvh']
            deal['sender'] = self.sender.DealRelease(deal['sender'], self.sender.pd)

            self.sender.waitFor({'dealId': deal['dealId'], 'majorVer': 2, 'contractState': 'Clearing', 'newStateStr': 'SentForClearing'})
            self.receiver.waitFor({'dealId': deal['dealId'], 'majorVer': 2, 'contractState': 'Clearing', 'newStateStr': 'SentForClearing'})

            dvh = self.eurexclearer.waitFor({'dealId': deal['dealId'], 'newStateStr': 'SentForClearing'})['dvh']
            chXML = SCML(Accept(ClearingServiceTradeReference=deal['dealId']),MatchingServiceTradeReference=deal['dealId'])
            self.eurexclearer.DealUpdate(dvh,chXML)

            self.log.info('--',trade,'->','dealId:',deal['dealId'])
            info = ['Trade Input: '+ str(x),self.db,' Clearing/Released: ' + str(deal['dealId'])]
            outputToFile(logFile, ','.join(info))
            self.log.info(info)


if __name__ == "__main__":
      main_test()