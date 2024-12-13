__author__ = 'Rachel.Beth'
""" Clearing Trades for CAN Seeding - Rates Asset class """

from pyapi.mwxml.mwPrivateData import PrivateData
from auto_testbase import AutoTestCase, runAutoTest
from auto_tradedata import TradeFiles
from pyapi.util import *
from pyapi.deal import CompleteDirectDeal, CompleteNovationDeal,CompletePrimeBrokeredDeal
from pyapi.swxml import (GetValues, MakeAllocationTradeXml)
from test_common import gen_curried_tests
import swig_pyapi
import os


def outputToFile(fileName, output):
    with open(fileName, 'a') as f:
        f.write(str(output) + '\n')



class CAN_TradeSeeding(AutoTestCase):

    auto_community_id = 'CASEED'

    users = {'sender':           'bankAdapi1',
             'receiver':        'bankBdapi1',
             'incoming':         'bankCdapi1'}

    les = {'senderLE':           'BKLEA1',
           'senderLE2':           'BKLEA2',
           'receiverLE':         'BKLEB1',
           'receiverLE2':         'BKLEB2',
           'incomingLE':          'BKLEC1'}



    rates_trades = getattr(TradeFiles, 'canseed_rates_swdml')

    ratesPB_trades = getattr(TradeFiles, 'canseed_ratesPB_swdml')

    #---- Comment out above rates_trades, ratesPB_trades and use the below option if going to be changing the data regularly ----

    #rates_trades = ('{{' + os.path.join(os.environ['AUTOPYTHON_TEST_BASEPATH'],'TradeData','SWDML','SingleCurrencyInterestRateSwap',
    #                                '4_2','Seeding','IRS_EUR10Y_TDateNov14.xml.swdml.xml') + '}}',)

    #ratesPB_trades = ('{{' + os.path.join(os.environ['AUTOPYTHON_TEST_BASEPATH'],'TradeData','SWDML','SingleCurrencyInterestRateSwap',
     #                               '4_2','Seeding','IRS_EUR10Y_TDateNov14_PrimeBroker.xml.swdml.xml') + '}}',)

    permissionFiles =[os.path.join(os.environ['AUTOPYTHON_TEST_BASEPATH'],
                                  r'TestPermissions\Reporting\Seeding\CASEED_UserPermissions_Set1.txt'),
                      os.path.join(os.environ['AUTOPYTHON_TEST_BASEPATH'],
                                  r'TestPermissions\Reporting\MultiJurisdiction\Seeding\CASEED_CFTCASICESMAHKMADirect.txt')]
    permissionDelay = 30


    start_count = 1
    trade_count = 3

    db = os.getenv('SW_UNIT_TEST_DB')


    @gen_curried_tests(trade=rates_trades)
    def test_NewReleaseSeed(self,trade):
        """
        #AREG-497 - Bilateral trade CASEEDBKLEA1/CASEEDBKLEB1
        """
        logFile = os.path.join(os.environ['AUTOPYTHON_TEST_BASEPATH'], 'SupportFiles\\TradeSeeding\\CASEED\\NewReleaseSeed.log')

        self.sender.defaultLE, self.receiver.defaultLE = self.les['senderLE'], self.les['receiverLE']
        self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()

        for x in range(self.start_count, self.trade_count):
            deal = CompleteDirectDeal(self.sender, self.receiver, trade)
            info = ['Trade Input: '+ str(x),self.db,' New/Released: ' + str(deal['dealId'])]
            outputToFile(logFile, ','.join(info))



    @gen_curried_tests(trade=rates_trades)
    def test_AllocationSeed(self,trade):

        """
        #AREG-497 - allocation with 50% split with CASEEDBKLEA1/CASEEDBKLEB1 + ASEEDBKLEA2/CASEEDBKLEB2
        """
        logFile = os.path.join(os.environ['AUTOPYTHON_TEST_BASEPATH'], 'SupportFiles\\TradeSeeding\\CASEED\\AllocationSeed.log')

        self.sender.defaultLE, self.receiver.defaultLE, self.sender.secondLE, self.receiver.secondLE = self.les['senderLE'], self.les['receiverLE'],self.les['senderLE2'], self.les['receiverLE2']
        self.sender.bic, self.receiver.bic = self.sender.defaultLE, self.receiver.defaultLE
        self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()

        for x in range(self.start_count, self.trade_count):
            deal = CompleteDirectDeal(self.sender, self.receiver, trade, submitOnly=True)
            swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
            notional = GetValues(swml, "//fpml:notionalStepSchedule/fpml:initialValue")[0]
            alloc1notional = float(notional)/100*50
            alloc2notional = float(notional) - float(alloc1notional)
            self.assertEqual(float(notional), alloc1notional + alloc2notional)

            alloc1 = {'payerLE': self.sender.bic, 'receiverLE': self.receiver.bic, 'amount': alloc1notional}
            alloc2 = {'payerLE': self.sender.secondLE, 'receiverLE': self.receiver.secondLE, 'amount': alloc2notional}



            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
            self.receiver.waitFor({'newStateStr': 'PickedUp', 'contractState': 'New', 'dealId': deal['dealId'],
                                       'newState': swig_pyapi.SWDS_DealUpdated})
            swdml = self.receiver.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['receiver'])
            xml = MakeAllocationTradeXml(swdml, [alloc1, alloc2])
            deal['receiver'] = self.receiver.DealAffirm(deal['receiver'], xml, self.receiver.pd, 'Reaffirming changes')

            deal['receiver'] = self.receiver.waitFor({'newStateStr': 'Affirm', 'contractState': 'New', 'dealId': deal['dealId'],
                                       'newState': swig_pyapi.SWDS_DealUpdated})['dvh']
            deal['sender'] = self.sender.waitFor({'newStateStr': 'CptyAffirm', 'contractState': 'New', 'dealId': deal['dealId'],
                                       'newState': swig_pyapi.SWDS_DealUpdated})['dvh']
            deal['sender'] = self.sender.DealGetVersionHandle(deal['dealId'], 1, swig_pyapi.SWS_LATESTVERSION,
                                                                      swig_pyapi.SWS_MYSIDE)
            self.log.info(deal['sender'])
            deal['sender'] = self.sender.DealAffirm(deal['sender'], '', self.sender.pd, '')
            self.log.info('Sender releases')
            self.sender.DealRelease(deal['sender'], self.sender.pd)
            deal['receiver'] = self.receiver.waitFor({'newStateStr': 'Done', 'contractState': 'New', 'dealId': deal['dealId'],
                                       'newState': swig_pyapi.SWDS_DealUpdated})['dvh']
            self.log.info('Receiver releases')
            self.receiver.DealRelease(deal['receiver'], self.receiver.pd)

            """get new allocation child 1 and child 2"""
            self.log.info('Get New-Allocation Child Trade Ids')
            criteria = {'contractState': 'New-Allocation',
                        'newStateStr': 'Released',
                        'swAllocatedParentTradeId': deal['dealId']}
            deal['sender'] = [self.sender.waitFor(criteria) for i in xrange(2)]
            childId1 = deal['sender'][0]['dealId']
            childId2 = deal['sender'][1]['dealId']
            self.log.info('New Allocation deal is ' + str(childId1))
            self.log.info('New Allocation deal is ' + str(childId2))
            info = ['Trade Input: '+ str(x),self.db,' Allocated/Released: ' + str(deal['dealId']),'New-Allocation/Released: '+ str(childId1),'' + str(childId2)]
            outputToFile(logFile, ','.join(info))


    @gen_curried_tests(trade=rates_trades)
    def test_NovationSeed(self,trade):
        """
        #AREG-497 - Full Novation CASEEDBKLEA1/CASEEDBKLEB1/CASEEDBKLEC1
        """

        logFile = os.path.join(os.environ['AUTOPYTHON_TEST_BASEPATH'], 'SupportFiles\\TradeSeeding\\CASEED\\NovationSeed.log')

        self.sender.defaultLE, self.receiver.defaultLE, self.incoming.defaultLE = self.les['senderLE'], self.les['receiverLE'],self.les['incomingLE']
        self.sender.bic, self.receiver.bic, self.incoming.bic = self.sender.defaultLE, self.receiver.defaultLE, self.incoming.defaultLE
        self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.incoming.pd = PrivateData(swTradingBookId='Book1').toxml()


        for x in range(self.start_count, self.trade_count):
            deal = CompleteDirectDeal(self.sender, self.receiver, trade)
            info = ['New/Released (To be Novated): '+ str(deal['dealId'])]
            outputToFile(logFile, ','.join(info))
            novdeal = CompleteNovationDeal(self.sender, self.incoming, self.receiver, (deal['sender'], trade))

            self.log.info('Novation deal is: {0}'.format(novdeal))
            oldDeal, novConf, newDeal = novdeal['olddeal'], novdeal['confirmation'],  novdeal['newdeal']
            self.sender.waitFor({'dealId': oldDeal['dealId'], 'contractState': 'Novated'})
            info = ['Trade Input: '+ str(x),self.db,'Novated/Released: ' + str(oldDeal['dealId']),'New-Novated/Released: '+ str(newDeal['dealId']),'Confirmation: ' + str(novConf['dealId'])]
            outputToFile(logFile, ','.join(info))


    @gen_curried_tests(trade=ratesPB_trades)
    def test_PrimeBrokerSeed(self,trade):
        """
        #AREG-497 - PrimeBrokered CASEEDBKLEA1 (PB) /CASEEDBKLEB1 (EB) /CASEEDBKLEC1 (Client)
        """
        logFile = os.path.join(os.environ['AUTOPYTHON_TEST_BASEPATH'], 'SupportFiles\\TradeSeeding\\CASEED\\PrimeBrokerSeed.log')

        pb = self.sender
        eb = self.receiver
        eu = self.incoming
        pb.defaultLE, eb.defaultLE, eu.defaultLE = self.les['senderLE'], self.les['receiverLE'],self.les['incomingLE']
        pb.pd = PrivateData(swTradingBookId='Book1').toxml()
        eb.pd = PrivateData(swTradingBookId='Book1').toxml()
        eu.pd = PrivateData(swTradingBookId='Book1').toxml()

        for x in range(self.start_count, self.trade_count):
            deal = CompletePrimeBrokeredDeal(eb, eu, pb, trade)
            parent = deal['parent']

            """get new primebrokerIds child 1 and child 2"""
            self.log.info('Get New-PB Child Trade Ids')
            childId1 = pb.waitFor({'swPrimeBrokerTradeId': parent['dealId'], 'contractState': 'New-PrimeBrokered', 'newStateStr': 'Released'})['dealId']
            childId2 = pb.waitFor({'swPrimeBrokerTradeId': parent['dealId'], 'contractState': 'New-PrimeBrokered', 'newStateStr': 'Released'})['dealId']
            self.log.info('New PrimeBroker deal is ' + str(childId1))
            self.log.info('New PrimeBroker deal is ' + str(childId2))
            info = ['Trade Input: '+ str(x),self.db,'PrimeBrokered/Released: ' + str(parent['dealId']),'New-PrimeBrokered/Released: '+ str(childId1),'' + str(childId2)]
            outputToFile(logFile, ','.join(info))




if __name__ == "__main__":
      runAutoTest()