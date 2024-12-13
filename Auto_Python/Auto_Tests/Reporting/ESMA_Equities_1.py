__author__ = 'Stephen.Swannell'
""" ESMA tests for Rates Asset class """

#FIXME: Add in MSOXML checks into all tests
#FIXME: All parties should check for reports

from auto_testbase import AutoTestCase, runAutoTest, ESMA
from auto_tradedata import TradeFiles
from pyapi.util import *
from pyapi.deal import CompleteDirectDeal, CompletePositionChange, CompletePostTradeEvent, CompleteNovationDeal, \
    CompleteAmendment
from pyapi.swxml import GeneratePositionChangeXML
from pyapi.mwxml.mwExercise import GetEquityExerciseXml
from pyapi.mwxml.mwPrivateData import PrivateData
from test_common import gen_curried_tests


class ESMA_Equities_1(AutoTestCase):
    auto_community_id = 'ES1'
    communityFile = os.path.join(os.environ['AUTOPYTHON_TEST_BASEPATH'], 'TestUserMappings', 'ExternalCommunity',
                                 'Reporting', 'ESMA', 'ESMA_Equities_1_Community.xls')

    userMap = {'sender_1_1':       'p1da1_1',
               'senderLE_1_1':     'p1le1_1',
               'receiver_1_1':     'p2da1_1',
               'receiverLE_1_1':   'p2le1_1',
               'sender_2_1':       'p1da2_1',
               'senderLE_2_1':     'p1le2_1',
               'receiver_2_1':     'p2da2_1',
               'receiverLE_2_1':   'p2le2_1',
               'sender_3_1':       'p1da3_1',
               'senderLE_3_1':     'p1le3_1',
               'receiver_3_1':     'p2da3_1',
               'receiverLE_3_1':   'p2le3_1',
               'incoming_3_1':     'p3da3_1',
               'incomingLE_3_1':   'p3le3_1',
               'sender_4_1':       'p1da4_1',
               'senderLE_4_1':     'p1le4_1',
               'receiver_4_1':     'p2da4_1',
               'receiverLE_4_1':   'p2le4_1',
               'incoming_4_1':     'p3da4_1',
               'incomingLE_4_1':   'p3le4_1',
               'sender_5_1':       'p1da5_1',
               'senderLE_5_1':     'p1le5_1',
               'receiver_5_1':     'p2da5_1',
               'receiverLE_5_1':   'p2le5_1',
               'sender_6_1':       'p1da6_1',
               'senderLE_6_1':     'p1le6_1',
               'receiver_6_1':     'p2da6_1',
               'receiverLE_6_1':   'p2le6_1',
               'sender_7_1':       'p1da7_1',
               'senderLE_7_1':     'p1le7_1',
               'receiver_7_1':     'p2da7_1',
               'receiverLE_7_1':   'p2le7_1',
               'sender_8_1':       'p1da8_1',
               'senderLE_8_1':     'p1le8_1',
               'receiver_8_1':     'p2da8_1',
               'receiverLE_8_1':   'p2le8_1',
               'sender_9_1':       'p1da9_1',
               'senderLE_9_1':     'p1le9_1',
               'receiver_9_1':     'p2da9_1',
               'receiverLE_9_1':   'p2le9_1'}


    @gen_curried_tests(trade=getattr(TradeFiles, 'eso_swdml'))
    def test_ESMA_Increase(self, trade):
        """
        TSF-5765: ESMA Equities - Increase - ESO
        """
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'ESMA', 'ESMA_Equities_1',
                                                            'test_ESMA_Increase.txt')])

        # Setup user le details
        self.log.info('setting up LE and PD')
        self.sender_1_1.bic = self.sender_1_1.defaultLE = self.senderLE_1_1.LEBIC
        self.receiver_1_1.bic = self.receiver_1_1.defaultLE = self.receiverLE_1_1.LEBIC
        self.sender_1_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_1_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('sender_1_1')
        self.processFns.Login('receiver_1_1')

        # New deal to released
        self.log.info('Submitting new direct deal to released')
        deal = CompleteDirectDeal(self.sender_1_1, self.receiver_1_1, trade)
        self.log.info('Trade Details: {0}'.format(deal))

        """Waiting for Major 1 reports to go to Completed"""
        self.log.info('Waiting for Major 1 reports to go to Completed')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender_1_1, notifCrit, venue=ESMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender_1_1, notifCrit, venue=ESMA, reportType='STATE:CONF')

        """increase"""
        self.log.info('Performing Increase')
        swdml = self.sender_1_1.DealGetSWDML('4.9', deal['sender'])
        pcxml = GeneratePositionChangeXML(swdml, amendmentType='Increase', numberOfUnits='500', newNumberOfUnits='1000')
        deal = CompletePositionChange(self.sender_1_1, self.receiver_1_1, deal['sender'], pcxml, submitOnly=True)
        self.log.info('Trade Details: {0}'.format(deal))

        """check reports"""
        self.log.info('Checking for ESMA STATE:PTC report triggers')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender_1_1, notifCrit, venue=ESMA, reportType='STATE:PTC',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_1_1, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:PTC',
                                        venue=ESMA, reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested')

        """affirm increase"""
        self.log.info('Affirming increase')
        deal['receiver'] = self.receiver_1_1.DealPickup(deal['receiver'], self.receiver_1_1.pd)
        deal['receiver'] = self.receiver_1_1.DealAffirm(deal['receiver'], '', self.receiver_1_1.pd, '')
        deal['sender'] = self.sender_1_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done', 'majorVer': 2,
                                                  'newState': swig_pyapi.SWDS_AffirmedDeal})['dvh']

        """check reports"""
        self.log.info('Checking for ESMA STATE:CONF report triggers')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 2}
        self.reportingFns.waitForReportInfoNotification(self.sender_1_1, notifCrit, venue=ESMA, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_1_1, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:CONF',
                                        venue=ESMA, reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested')

        self.log.info('Waiting for Completed Report Info Notifications')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 2}
        self.reportingFns.waitForReportInfoNotification(self.sender_1_1, notifCrit, venue=ESMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender_1_1, notifCrit, venue=ESMA, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.sender_1_1, notifCrit, venue=ESMA, reportType='STATE:CONF')

        """baseline comparisons"""
        self.log.info('Comparing report baselines')
        for name, who in [('Sender',   self.sender_1_1),
                          ('Receiver', self.receiver_1_1)]:
            baseline = os.path.join('EQUITY', 'pyapi', 'test_ESMA_Increase', '{0}_Increase.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, deal['dealId'], venue=ESMA, baseline=baseline)

        self.processFns.CloseProgram('sender_1_1')
        self.processFns.CloseProgram('receiver_1_1')

    @gen_curried_tests(trade=getattr(TradeFiles, 'eio_swdml'))
    def test_ESMA_Exercise(self, trade):
        """
        TSF-5769: ESMA Equities - Exercise - EIO
        """
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'ESMA', 'ESMA_Equities_1',
                                                            'test_ESMA_Exercise.txt')])

        """Setup user le details"""
        self.log.info('setting up LE and PD')
        self.sender_2_1.bic = self.sender_2_1.defaultLE = self.senderLE_2_1.LEBIC
        self.receiver_2_1.bic = self.receiver_2_1.defaultLE = self.receiverLE_2_1.LEBIC
        self.sender_2_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_2_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('sender_2_1')
        self.processFns.Login('receiver_2_1')

        """New deal to released"""
        self.log.info('Submitting new direct deal to released')
        deal = CompleteDirectDeal(self.sender_2_1, self.receiver_2_1, trade)
        self.log.info('Trade Details: {0}'.format(deal))

        """Waiting for Major 1 reports to go to Completed"""
        self.log.info('Waiting for Major 1 reports to go to Completed')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender_2_1, notifCrit, venue=ESMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender_2_1, notifCrit, venue=ESMA, reportType='STATE:CONF')

        """exercise"""
        self.log.info('Performing exercise')
        eexml = GetEquityExerciseXml('FullExercise', '46000', '0', '2012-12-21')
        deal = CompletePostTradeEvent(self.sender_2_1, self.receiver_2_1, deal['sender'], eexml, submitOnly=True)
        self.log.info('Trade Details: {0}'.format(deal))

        """check reports"""
        self.log.info('Checking for ESMA STATE:PTC report triggers')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 2}
        self.reportingFns.waitForReportInfoNotification(self.sender_2_1, notifCrit, venue=ESMA, reportType='STATE:PTC',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_2_1, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:PTC',
                                        venue=ESMA, reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested')

        """affirm exercise"""
        self.log.info('Affirm exercise')
        deal['receiver'] = self.receiver_2_1.DealPickup(deal['receiver'], self.receiver_2_1.pd)
        deal['receiver'] = self.receiver_2_1.DealAffirm(deal['receiver'], '', self.receiver_2_1.pd, '')
        deal['sender'] = self.sender_2_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done', 'majorVer': 2,
                                                  'newState': swig_pyapi.SWDS_AffirmedDeal})['dvh']

        """check reports"""
        self.log.info('Checking for ESMA STATE:CONF report triggers')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 2}
        self.reportingFns.waitForReportInfoNotification(self.sender_2_1, notifCrit, venue=ESMA, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_2_1, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:CONF',
                                        venue=ESMA, reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested')

        """Waiting for Major 2 reports to go to Completed"""
        self.log.info('Waiting for Major 2 reports to go to Completed')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 2}
        self.reportingFns.waitForReportInfoNotification(self.sender_2_1, notifCrit, venue=ESMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender_2_1, notifCrit, venue=ESMA, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.sender_2_1, notifCrit, venue=ESMA, reportType='STATE:CONF')

        """baseline comparisons"""
        self.log.info('Comparing report baselines')
        for name, who in [('Sender', self.sender_2_1),
                          ('Receiver', self.receiver_2_1)]:
            baseline = os.path.join('EQUITY', 'pyapi', 'test_ESMA_Exercise', '{0}_Exercise.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, deal['dealId'], venue=ESMA, baseline=baseline)

        self.processFns.CloseProgram('sender_2_1')
        self.processFns.CloseProgram('receiver_2_1')

    @gen_curried_tests(trade=getattr(TradeFiles, 'svs_swdml') + getattr(TradeFiles, 'ess_swdml'))
    def test_ESMA_NovatePartial(self, trade):
        """
        TSF-5766: ESMA Equities - Partial Novation - ESVS
        """
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'ESMA', 'ESMA_Equities_1',
                                                            'test_ESMA_NovatePartial.txt')])

        """Setup user le details"""
        self.log.info('setting up LE and PD')
        self.sender_3_1.bic = self.sender_3_1.defaultLE = self.senderLE_3_1.LEBIC
        self.receiver_3_1.bic = self.receiver_3_1.defaultLE = self.receiverLE_3_1.LEBIC
        self.incoming_3_1.bic = self.incoming_3_1.defaultLE = self.incomingLE_3_1.LEBIC
        self.sender_3_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_3_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.incoming_3_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('sender_3_1')
        self.processFns.Login('receiver_3_1')
        self.processFns.Login('incoming_3_1')

        """New deal to released"""
        self.log.info('Submitting new direct deal to released')
        deal = CompleteDirectDeal(self.sender_3_1, self.receiver_3_1, trade)
        self.log.info('Trade Details: {0}'.format(deal))

        """Waiting for Major 1 reports to go to Completed"""
        self.log.info('Waiting for Major 1 reports to go to Completed')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender_3_1, notifCrit, venue=ESMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender_3_1, notifCrit, venue=ESMA, reportType='STATE:CONF')

        """partial novate"""
        self.log.info('Submitting Partial Novation')
        outgoing = self.sender_3_1
        remaining = self.receiver_3_1
        incoming = self.incoming_3_1

        novData = CompleteNovationDeal(outgoing, incoming, remaining, (deal['sender'], trade), partial=True,
                                       submitOnly=True)
        self.log.info('Trade Details: {0}'.format(novData))
        oldDeal, novConf, newDeal = novData['olddeal'], novData['confirmation'],  novData['newdeal']
        outgoing.waitFor({'dealId': oldDeal['dealId'], 'contractState': 'Novated-Partial'})

        """check reports"""
        self.log.info('Checking for ESMA STATE:PTC report triggers')
        notifCrit = {'dealId':   oldDeal['dealId'],
                     'majorVer': 2}
        self.reportingFns.waitForReportInfoNotification(outgoing, notifCrit, venue=ESMA, reportType='STATE:PTC',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(outgoing, oldDeal['dealId'], ['NTR', 'NTR'], reportType='STATE:PTC', venue=ESMA,
                                        reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested')

        """Incoming affirm novation"""
        self.log.info('Incoming affirm novation')
        novConf['incoming'] = incoming.DealPickup(novConf['incoming'], incoming.pd)
        novConf['incoming'] = incoming.DealAffirm(novConf['incoming'], '', incoming.pd, '')

        """Remaining affirm novation"""
        self.log.info('Remaining affirm novation')
        for i in xrange(2):
            novConf['remaining'] = remaining.waitFor({'dealId': novConf['dealId'],
                                                      'newState': swig_pyapi.SWDS_PendingDirectDealWithMe})['dvh']
        novConf['remaining'] = remaining.DealPickup(novConf['remaining'], remaining.pd)
        novConf['remaining'] = remaining.DealAffirm(novConf['remaining'], '', remaining.pd, '')

        """check reports"""
        self.log.info('Checking for ESMA STATE:PTC report triggers')
        notifCrit = {'dealId':   newDeal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(incoming, notifCrit, venue=ESMA, reportType='STATE:PTC',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(incoming, newDeal['dealId'], ['NTR'], reportType='STATE:PTC', venue=ESMA,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')
        self.reportingFns.assertReports(remaining, oldDeal['dealId'], [], reportType='STATE:PTC', venue=ESMA,
                                        reportStatus='Requested')

        self.log.info('Checking for ESMA STATE:CONF report triggers')
        notifCrit = {'dealId':   oldDeal['dealId'],
                     'majorVer': 2}
        self.reportingFns.waitForReportInfoNotification(outgoing, notifCrit, venue=ESMA, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(outgoing, oldDeal['dealId'], ['NTR', 'NTR'], reportType='STATE:CONF',
                                        venue=ESMA, reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested')
        self.reportingFns.assertReports(remaining, oldDeal['dealId'], ['NTR', 'NTR'], reportType='STATE:CONF',
                                        venue=ESMA, reportStatus='Requested')

        """Release novation trades"""
        self.log.info('Release novation trades')
        for who in (outgoing, incoming):
            self.dealFns.WaitForDoneThenRelease(who, novConf['dealId'])
        novConf['remaining'] = remaining.waitFor({'dealId': newDeal['dealId'], 'newStateStr': 'Done',
                                                  'contractState': 'New-Novated'})['dvh']
        novConf['remaining'] = self.dealFns.GetLatestDVH(remaining, novConf['dealId'],
                                                         major=swig_pyapi.SWS_LATESTVERSION)
        remaining.DealRelease(novConf['remaining'], remaining.pd)

        """check reports"""
        self.log.info('Checking for ESMA STATE:CONF report triggers')
        notifCrit = {'dealId':   newDeal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(remaining, notifCrit, venue=ESMA, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.waitForReportInfoNotification(incoming, notifCrit, venue=ESMA, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(remaining, newDeal['dealId'], ['NTR'], reportType='STATE:CONF', venue=ESMA,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')
        self.reportingFns.assertReports(incoming, newDeal['dealId'], ['NTR'], reportType='STATE:CONF', venue=ESMA,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')

        """Waiting for reports to go Completed"""
        self.log.info('Waiting for New-Novated deal reports to go to Completed')
        notifCrit = {'dealId':   newDeal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(incoming, notifCrit, venue=ESMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(incoming, notifCrit, venue=ESMA, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(remaining, notifCrit, venue=ESMA, reportType='STATE:CONF')

        self.log.info('Waiting for Novated deal reports to go to Completed')
        notifCrit = {'dealId':   oldDeal['dealId'],
                     'majorVer': 2}
        self.reportingFns.waitForReportInfoNotification(outgoing, notifCrit, venue=ESMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(outgoing, notifCrit, venue=ESMA, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(outgoing, notifCrit, venue=ESMA, reportType='STATE:CONF')

        """baseline comparisons"""
        self.log.info('Comparing report baselines')
        for name, who in [('Remaining', remaining),
                          ('Outgoing',  outgoing)]:
            baseline = os.path.join('EQUITY', 'pyapi', 'test_ESMA_NovatePartial', '{0}_OldDeal.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, oldDeal['dealId'], venue=ESMA, baseline=baseline)

        for name, who in [('Remaining', remaining),
                          ('Incoming',  incoming)]:
            baseline = os.path.join('EQUITY', 'pyapi', 'test_ESMA_NovatePartial', '{0}_NewDeal.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, newDeal['dealId'], venue=ESMA, baseline=baseline)

        self.processFns.CloseProgram('sender_3_1')
        self.processFns.CloseProgram('receiver_3_1')
        self.processFns.CloseProgram('incoming_3_1')

    @gen_curried_tests(trade=getattr(TradeFiles, 'ess_swdml'))
    def test_ESMA_NovateFull(self, trade):
        """
        TSF-5767: ESMA Equities - Full Novation - ESS
        """
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'ESMA', 'ESMA_Equities_1',
                                                            'test_ESMA_NovateFull.txt')])

        """Setup user le details"""
        self.log.info('setting up LE and PD')
        self.sender_4_1.bic = self.sender_4_1.defaultLE = self.senderLE_4_1.LEBIC
        self.receiver_4_1.bic = self.receiver_4_1.defaultLE = self.receiverLE_4_1.LEBIC
        self.incoming_4_1.bic = self.incoming_4_1.defaultLE = self.incomingLE_4_1.LEBIC
        self.sender_4_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_4_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.incoming_4_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('sender_4_1')
        self.processFns.Login('receiver_4_1')
        self.processFns.Login('incoming_4_1')

        """New deal to released"""
        self.log.info('Submitting new direct deal to released')
        deal = CompleteDirectDeal(self.sender_4_1, self.receiver_4_1, trade)
        self.log.info('Trade Details: {0}'.format(deal))

        """Waiting for Major 1 reports to go to Completed"""
        self.log.info('Waiting for Major 1 reports to go to Completed')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender_4_1, notifCrit, venue=ESMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender_4_1, notifCrit, venue=ESMA, reportType='STATE:CONF')

        """Full novate"""
        self.log.info('Submitting Full Novation')
        outgoing = self.sender_4_1
        remaining = self.receiver_4_1
        incoming = self.incoming_4_1

        novData = CompleteNovationDeal(outgoing, incoming, remaining, (deal['sender'], trade), partial=False,
                                       submitOnly=True)
        self.log.info('Trade Details: {0}'.format(novData))
        oldDeal, novConf, newDeal = novData['olddeal'], novData['confirmation'],  novData['newdeal']
        outgoing.waitFor({'dealId': oldDeal['dealId'], 'contractState': 'Novated'})

        """check reports"""
        self.log.info('Checking for ESMA STATE:PTC report triggers')
        notifCrit = {'dealId':   oldDeal['dealId'],
                     'majorVer': 2}
        self.reportingFns.waitForReportInfoNotification(outgoing, notifCrit, venue=ESMA, reportType='STATE:PTC',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(outgoing, oldDeal['dealId'], ['NTR'], reportType='STATE:PTC', venue=ESMA,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')

        """Incoming affirm novation"""
        self.log.info('Incoming affirm novation')
        novConf['incoming'] = incoming.DealPickup(novConf['incoming'], incoming.pd)
        novConf['incoming'] = incoming.DealAffirm(novConf['incoming'], '', incoming.pd, '')

        """Remaining affirm novation"""
        self.log.info('Remaining affirm novation')
        for i in xrange(2):
            novConf['remaining'] = remaining.waitFor({'dealId': novConf['dealId'],
                                                      'newState': swig_pyapi.SWDS_PendingDirectDealWithMe})['dvh']
        novConf['remaining'] = remaining.DealPickup(novConf['remaining'], remaining.pd)
        novConf['remaining'] = remaining.DealAffirm(novConf['remaining'], '', remaining.pd, '')

        """check reports"""
        self.log.info('Checking for ESMA STATE:PTC report triggers')
        notifCrit = {'dealId':   newDeal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(incoming, notifCrit, venue=ESMA, reportType='STATE:PTC',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(incoming, newDeal['dealId'], ['NTR'], reportType='STATE:PTC', venue=ESMA,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')
        self.reportingFns.assertReports(remaining, oldDeal['dealId'], [], reportType='STATE:PTC', venue=ESMA,
                                        reportStatus='Requested')

        self.log.info('Checking for ESMA STATE:CONF report triggers')
        notifCrit = {'dealId':   oldDeal['dealId'],
                     'majorVer': 2}
        self.reportingFns.waitForReportInfoNotification(outgoing, notifCrit, venue=ESMA, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(outgoing, oldDeal['dealId'], ['NTR', 'NEX'], reportType='STATE:CONF',
                                        venue=ESMA, reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested')
        self.reportingFns.assertReports(remaining, oldDeal['dealId'], ['NTR', 'NEX'], reportType='STATE:CONF',
                                        venue=ESMA, reportStatus='Requested')

        """Release novation trades"""
        self.log.info('Release novation trades')
        for who in (outgoing, incoming):
            self.dealFns.WaitForDoneThenRelease(who, novConf['dealId'])
        novConf['remaining'] = remaining.waitFor({'dealId': newDeal['dealId'], 'newStateStr': 'Done',
                                                  'contractState': 'New-Novated'})['dvh']
        novConf['remaining'] = self.dealFns.GetLatestDVH(remaining, novConf['dealId'],
                                                         major=swig_pyapi.SWS_LATESTVERSION)
        remaining.DealRelease(novConf['remaining'], remaining.pd)

        """check reports"""
        self.log.info('Checking for ESMA STATE:CONF report triggers')
        notifCrit = {'dealId':   newDeal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(remaining, notifCrit, venue=ESMA, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.waitForReportInfoNotification(incoming, notifCrit, venue=ESMA, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(remaining, newDeal['dealId'], ['NTR'], reportType='STATE:CONF', venue=ESMA,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')
        self.reportingFns.assertReports(incoming, newDeal['dealId'], ['NTR'], reportType='STATE:CONF', venue=ESMA,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')

        """Waiting for New-Novated trade reports to go to Completed"""
        self.log.info('Waiting for New-Novated trade reports to go to Completed')
        notifCrit = {'dealId':   newDeal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(incoming, notifCrit, venue=ESMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(incoming, notifCrit, venue=ESMA, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(remaining, notifCrit, venue=ESMA, reportType='STATE:CONF')

        """Waiting for Novated trade reports to go to Completed"""
        self.log.info('Waiting for Novated trade reports to go to Completed')
        notifCrit = {'dealId':   oldDeal['dealId'],
                     'majorVer': 2}
        self.reportingFns.waitForReportInfoNotification(outgoing, notifCrit, venue=ESMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(outgoing, notifCrit, venue=ESMA, reportType='STATE:CONF')

        """baseline comparisons"""
        self.log.info('Comparing report baselines')
        for name, who in [('Remaining', remaining),
                          ('Outgoing', outgoing)]:
            baseline = os.path.join('EQUITY', 'pyapi', 'test_ESMA_NovateFull', '{0}_OldDeal.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, oldDeal['dealId'], venue=ESMA, baseline=baseline)

        for name, who in [('Remaining', remaining),
                          ('Incoming', incoming)]:
            baseline = os.path.join('EQUITY', 'pyapi', 'test_ESMA_NovateFull', '{0}_NewDeal.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, newDeal['dealId'], venue=ESMA, baseline=baseline)

        self.processFns.CloseProgram('sender_4_1')
        self.processFns.CloseProgram('receiver_4_1')
        self.processFns.CloseProgram('incoming_4_1')

    @gen_curried_tests(trade=getattr(TradeFiles, 'eio_swdml'))
    def test_ESMA_Amendment(self, trade):
        """
        TSF-5762: ESMA Equities - Amendment - EIO
        """
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'ESMA', 'ESMA_Equities_1',
                                                            'test_ESMA_Amendment.txt')])

        """Setup user le details"""
        self.log.info('setting up LE and PD')
        self.sender_5_1.bic = self.sender_5_1.defaultLE = self.senderLE_5_1.LEBIC
        self.receiver_5_1.bic = self.receiver_5_1.defaultLE = self.receiverLE_5_1.LEBIC
        self.sender_5_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_5_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('sender_5_1')
        self.processFns.Login('receiver_5_1')

        """New deal to released"""
        self.log.info('Submitting new direct deal to released')
        deal = CompleteDirectDeal(self.sender_5_1, self.receiver_5_1, trade)
        self.log.info('Trade Details: {0}'.format(deal))

        """Waiting for Major 1 reports to go to Completed"""
        self.log.info('Waiting for Major 1 reports to go to Completed')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender_5_1, notifCrit, venue=ESMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender_5_1, notifCrit, venue=ESMA, reportType='STATE:CONF')

        """Submit a bilateral amendment"""
        self.log.info('Submitting bilateral amendment')
        values = {'//fpml:maximumNumberOfOptions':    47000,
                  '//fpml:numberOfOptions':           47000,
                  '//fpml:paymentAmount/fpml:amount': 282000}
        deal = CompleteAmendment(self.sender_5_1, self.receiver_5_1, deal['sender'], trade, override=values,
                                 submitOnly=True)
        self.log.info('Trade Details: {0}'.format(deal))

        """check reports"""
        self.log.info('Checking for ESMA STATE:PTC report triggers')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 2}
        self.reportingFns.waitForReportInfoNotification(self.sender_5_1, notifCrit, venue=ESMA, reportType='STATE:PTC',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_5_1, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:PTC',
                                        venue=ESMA, reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested')

        """affirm amendment"""
        self.log.info('Affirm amendment')
        deal['receiver'] = self.receiver_5_1.DealPickup(deal['receiver'], self.receiver_5_1.pd)
        deal['receiver'] = self.receiver_5_1.DealAffirm(deal['receiver'], '', self.receiver_5_1.pd, '')
        deal['sender'] = self.sender_5_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done', 'majorVer': 2,
                                                  'newState': swig_pyapi.SWDS_AffirmedDeal})['dvh']

        """check reports"""
        self.log.info('Checking for ESMA STATE:CONF report triggers')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 2}
        self.reportingFns.waitForReportInfoNotification(self.sender_5_1, notifCrit, venue=ESMA, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_5_1, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:CONF',
                                        venue=ESMA, reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver_5_1, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:CONF',
                                        venue=ESMA, reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested')

        """Waiting for Major 2 reports to go to Completed"""
        self.log.info('Waiting for Major 2 reports to go to Completed')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 2}
        self.reportingFns.waitForReportInfoNotification(self.sender_5_1, notifCrit, venue=ESMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender_5_1, notifCrit, venue=ESMA, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.sender_5_1, notifCrit, venue=ESMA, reportType='STATE:CONF')

        """baseline comparisons"""
        self.log.info('Comparing report baselines')
        for name, who in [('Sender', self.sender_5_1),
                          ('Receiver', self.receiver_5_1)]:
            baseline = os.path.join('EQUITY', 'pyapi', 'test_ESMA_Amendment', '{0}_Amend.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, deal['dealId'], venue=ESMA, baseline=baseline)

        self.processFns.CloseProgram('sender_5_1')
        self.processFns.CloseProgram('receiver_5_1')

    @gen_curried_tests(trade=getattr(TradeFiles, 'equity_swdml'))
    def test_ESMA_NewDirectDeal(self, trade):
        """
        TSF-6211: ESMA Equities - New - EIO
        TSF-5758: ESMA Equities - New - ESDS
        """
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'ESMA', 'ESMA_Equities_1',
                                                            'test_ESMA_NewDirectDeal.txt')])

        """Setup user le details"""
        self.log.info('setting up LE and PD')
        self.sender_6_1.bic = self.sender_6_1.defaultLE = self.senderLE_6_1.LEBIC
        self.receiver_6_1.bic = self.receiver_6_1.defaultLE = self.receiverLE_6_1.LEBIC
        self.sender_6_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_6_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('sender_6_1')
        self.processFns.Login('receiver_6_1')

        """New deal to released"""
        self.log.info('Submitting new direct deal')
        deal = CompleteDirectDeal(self.sender_6_1, self.receiver_6_1, trade, submitOnly=True)
        self.log.info('Trade Details: {0}'.format(deal))

        """check reports"""
        self.log.info('Checking for ESMA STATE:PTC report triggers')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender_6_1, notifCrit, venue=ESMA, reportType='STATE:PTC',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_6_1, deal['dealId'], ['NTR'], reportType='STATE:PTC', venue=ESMA,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')

        """affirm deal"""
        self.log.info('Affirm new direct deal')
        deal['receiver'] = self.receiver_6_1.DealPickup(deal['receiver'], self.receiver_6_1.pd)
        deal['receiver'] = self.receiver_6_1.DealAffirm(deal['receiver'], '', self.receiver_6_1.pd, '')
        deal['sender'] = self.sender_6_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done', 'majorVer': 1,
                                                  'newState': swig_pyapi.SWDS_AffirmedDeal})['dvh']

        """check reports"""
        self.log.info('Checking for ESMA STATE:CONF report triggers')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender_6_1, notifCrit, venue=ESMA, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_6_1, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=ESMA,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver_6_1, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=ESMA,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')

        """Waiting for Major 1 reports to go to Completed"""
        self.log.info('Waiting for Major 1 reports to go to Completed')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender_6_1, notifCrit, venue=ESMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender_6_1, notifCrit, venue=ESMA, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.sender_6_1, notifCrit, venue=ESMA, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.receiver_6_1, notifCrit, venue=ESMA,
                                                        reportType='STATE:CONF')

        """baseline comparisons"""
        self.log.info('Comparing report baselines')
        for name, who in [('Sender', self.sender_6_1),
                          ('Receiver', self.receiver_6_1)]:
            baseline = os.path.join('EQUITY', 'pyapi', 'test_ESMA_New', '{0}_New.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, deal['dealId'], venue=ESMA, baseline=baseline)

        self.processFns.CloseProgram('sender_6_1')
        self.processFns.CloseProgram('receiver_6_1')

    @gen_curried_tests(trade=getattr(TradeFiles, 'ivs_swdml'))
    def test_ESMA_PartialTermination(self, trade):
        """Test amendment (PartialTermination)"""
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'ESMA', 'ESMA_Equities_1',
                                                            'test_ESMA_PartialTermination.txt')])

        """Setup user le details"""
        self.log.info('setting up LE and PD')
        self.sender_7_1.bic = self.sender_7_1.defaultLE = self.senderLE_7_1.LEBIC
        self.receiver_7_1.bic = self.receiver_7_1.defaultLE = self.receiverLE_7_1.LEBIC
        self.sender_7_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_7_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('sender_7_1')
        self.processFns.Login('receiver_7_1')

        """New deal to released"""
        self.log.info('Submitting new direct deal to released')
        deal = CompleteDirectDeal(self.sender_7_1, self.receiver_7_1, trade)
        self.log.info('Trade Details: {0}'.format(deal))

        """Waiting for Major 1 reports to go to Completed"""
        self.log.info('Waiting for Major 1 reports to go to Completed')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender_7_1, notifCrit, venue=ESMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender_7_1, notifCrit, venue=ESMA, reportType='STATE:CONF')

        """Submitting PartialTermination Post Trade Event"""
        swdml = self.sender_7_1.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        posChange = GeneratePositionChangeXML(swdml, amendmentType='Termination', terminationType='Partial',
                                              numberOfUnits='1', newNumberOfUnits='999')
        deal = CompletePostTradeEvent(self.sender_7_1, self.receiver_7_1, deal['sender'], posChange, submitOnly=True)
        self.log.info('Trade Details: {0}'.format(deal))

        """check reports"""
        self.log.info('Checking for ESMA STATE:PTC report triggers')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 2}
        self.reportingFns.waitForReportInfoNotification(self.sender_7_1, notifCrit, venue=ESMA, reportType='STATE:PTC',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_7_1, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:PTC',
                                        venue=ESMA, reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested')

        """Affirm Partial Termination"""
        deal['receiver'] = self.receiver_7_1.DealPickup(deal['receiver'], self.receiver_7_1.pd)
        deal['receiver'] = self.receiver_7_1.DealAffirm(deal['receiver'], '', self.receiver_7_1.pd, '')
        deal['sender'] = self.sender_7_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done', 'majorVer': 2,
                                                  'newState': swig_pyapi.SWDS_AffirmedDeal})['dvh']

        """check reports"""
        self.log.info('Checking for ESMA STATE:CONF report triggers')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 2}
        self.reportingFns.waitForReportInfoNotification(self.sender_7_1, notifCrit, venue=ESMA, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_7_1, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:CONF',
                                        venue=ESMA, reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver_7_1, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:CONF',
                                        venue=ESMA, reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested')

        """Waiting for Major 2 reports to go to Completed"""
        self.log.info('Waiting for Major 2 reports to go to Completed')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 2}
        self.reportingFns.waitForReportInfoNotification(self.sender_7_1, notifCrit, venue=ESMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender_7_1, notifCrit, venue=ESMA, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.sender_7_1, notifCrit, venue=ESMA, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.receiver_7_1, notifCrit, venue=ESMA, reportType='STATE:CONF')

        """baseline comparisons"""
        self.log.info('Comparing report baselines')
        for name, who in [('Sender', self.sender_7_1),
                          ('Receiver', self.receiver_7_1)]:
            baseline = os.path.join('EQUITY', 'pyapi', 'test_ESMA_PartialTermination',
                                    '{0}_PartialTerm.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, deal['dealId'], venue=ESMA, baseline=baseline)

        self.processFns.CloseProgram('sender_7_1')
        self.processFns.CloseProgram('receiver_7_1')

    @gen_curried_tests(trade=getattr(TradeFiles, 'eis_swdml'))
    def test_ESMA_FullTermination(self, trade):
        """
        Test amendment (FullTermination)
        """
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'ESMA', 'ESMA_Equities_1',
                                                            'test_ESMA_FullTermination.txt')])

        """Setup user le details"""
        self.log.info('setting up LE and PD')
        self.sender_8_1.bic = self.sender_8_1.defaultLE = self.senderLE_8_1.LEBIC
        self.receiver_8_1.bic = self.receiver_8_1.defaultLE = self.receiverLE_8_1.LEBIC
        self.sender_8_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_8_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('sender_8_1')
        self.processFns.Login('receiver_8_1')

        # New deal to released
        self.log.info('Submitting new direct deal to released')
        deal = CompleteDirectDeal(self.sender_8_1, self.receiver_8_1, trade)
        self.log.info('Trade Details: {0}'.format(deal))

        # Waiting for Major 1 reports to go to Completed
        self.log.info('Waiting for Major 1 reports to go to Completed')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender_8_1, notifCrit, venue=ESMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender_8_1, notifCrit, venue=ESMA, reportType='STATE:CONF')

        # Submitting FullTermination Post Trade Event
        self.log.info('Submitting Full Termination Post Trade Event')
        swdml = self.sender_8_1.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        # Have to set newNumberOfUnits to a string containing '0 in order that it sets the Fee
        posChange = GeneratePositionChangeXML(swdml, amendmentType='Termination', terminationType='Full',
                                              numberOfUnits=1000, newNumberOfUnits='0')
        deal = CompletePostTradeEvent(self.sender_8_1, self.receiver_8_1, deal['sender'], posChange, submitOnly=True)
        self.log.info('Trade Details: {0}'.format(deal))

        # Affirm Full Termination
        deal['receiver'] = self.receiver_8_1.DealPickup(deal['receiver'], self.receiver_8_1.pd)
        deal['receiver'] = self.receiver_8_1.DealAffirm(deal['receiver'], '', self.receiver_8_1.pd, '')
        deal['sender'] = self.sender_8_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done', 'majorVer': 1,
                                                  'newState': swig_pyapi.SWDS_AffirmedDeal})['dvh']

        # check reports
        self.log.info('Checking for ESMA STATE:CONF report triggers')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender_8_1, notifCrit, venue=ESMA, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_8_1, deal['dealId'], ['NEX'], reportType='STATE:CONF',
                                        venue=ESMA, reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver_8_1, deal['dealId'], ['NEX'], reportType='STATE:CONF',
                                        venue=ESMA, reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')

        # Waiting for Major 1 (Due to EQSM) reports to go to Completed
        self.log.info('Waiting for Major 1 (Due to EQSM) reports to go to Completed')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender_8_1, notifCrit, venue=ESMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender_8_1, notifCrit, venue=ESMA, reportType='STATE:CONF')

        # baseline comparisons
        self.log.info('Comparing report baselines')
        for name, who in [('Sender', self.sender_8_1),
                          ('Receiver', self.receiver_8_1)]:
            baseline = os.path.join('EQUITY', 'pyapi', 'test_ESMA_FullTermination', '{0}_FullTerm.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, deal['dealId'], venue=ESMA, baseline=baseline)

        self.processFns.CloseProgram('sender_8_1')
        self.processFns.CloseProgram('receiver_8_1')

    @gen_curried_tests(trade=getattr(TradeFiles, 'ids_swdml'))
    def test_ESMA_Cancel(self, trade):
        """
        TSF-5768: ESMA Equities - Cancel - EIDS
        """
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'ESMA', 'ESMA_Equities_1',
                                                            'test_ESMA_Cancel.txt')])

        """Setup user le details"""
        self.log.info('setting up LE and PD')
        self.sender_9_1.bic = self.sender_9_1.defaultLE = self.senderLE_9_1.LEBIC
        self.receiver_9_1.bic = self.receiver_9_1.defaultLE = self.receiverLE_9_1.LEBIC
        self.sender_9_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver_9_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('sender_9_1')
        self.processFns.Login('receiver_9_1')

        """New deal to released"""
        self.log.info('Submitting new direct deal to released')
        deal = CompleteDirectDeal(self.sender_9_1, self.receiver_9_1, trade)
        self.log.info('Trade Details: {0}'.format(deal))

        """check reports"""
        self.log.info('Checking for ESMA STATE:PTC report triggers')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender_9_1, notifCrit, venue=ESMA, reportType='STATE:PTC',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.sender_9_1, deal['dealId'], ['NTR'], reportType='STATE:PTC', venue=ESMA,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver_9_1, deal['dealId'], [], reportType='STATE:PTC', venue=ESMA,
                                        reportStatus='Requested')

        """Waiting for Major 1 reports to go to Completed"""
        self.log.info('Waiting for Major 1 reports to go to Completed')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender_9_1, notifCrit, venue=ESMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender_9_1, notifCrit, venue=ESMA, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.receiver_9_1, notifCrit, venue=ESMA,
                                                        reportType='STATE:CONF')

        """Submitting FullTermination Post Trade Event"""
        self.log.info('Submitting Cancellation')
        deal['sender'] = self.sender_9_1.SubmitCancellation(deal['sender'], '', self.sender_9_1.pd, self.receiver_9_1,
                                                            'cancel msg')
        self.sender_9_1.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled', 'newStateStr': 'Sent'})

        """affirm cancellation"""
        self.log.info('Continue cancellation')
        deal['receiver'] = self.receiver_9_1.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled',
                                                      'newState': swig_pyapi.SWDS_PendingDirectDealWithMe})['dvh']
        deal['receiver'] = self.receiver_9_1.DealPickup(deal['receiver'], self.receiver_9_1.pd)
        deal['receiver'] = self.receiver_9_1.DealAffirm(deal['receiver'], '', self.receiver_9_1.pd, '')
        deal['sender'] = self.sender_9_1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done',
                                                  'contractState': 'Cancelled',
                                                  'newState': swig_pyapi.SWDS_AffirmedDeal})['dvh']

        """check reports"""
        self.log.info('Checking for ESMA STATE:CONF report triggers')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 2}
        self.reportingFns.waitForReportInfoNotification(self.sender_9_1, notifCrit, venue=ESMA, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        reportChecks = {'MajorVersion': ['1',            '2'],
                        'AssetClass':   ['Equity',       'Equity'],
                        'Verification': ['Electronic',   'Electronic'],
                        'EventID':      ['',             'MWMV2']}
        self.reportingFns.assertReports(self.sender_9_1, deal['dealId'], ['NTR', 'NGC'], reportType='STATE:CONF',
                                        venue=ESMA, reportChecks=reportChecks, reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver_9_1, deal['dealId'], ['NTR', 'NGC'], reportType='STATE:CONF',
                                        venue=ESMA, reportChecks=reportChecks, reportStatus='Requested')

        """release cancellation"""
        self.log.info('Release cancelled trade')
        deal['sender'] = self.sender_9_1.DealRelease(deal['sender'], self.sender_9_1.pd)
        deal['receiver'] = self.receiver_9_1.waitFor({'dealId': deal['dealId'], 'contractState': 'Cancelled',
                                                      'newStateStr': 'Done'})['dvh']
        deal['receiver'] = self.receiver_9_1.DealRelease(deal['receiver'], self.receiver_9_1.pd)

        """waitFor completed reports"""
        self.log.info('Waiting for Major 2 reports to go to Completed')
        notifCrit = {'dealId': deal['dealId'],
                     'majorVer': 2}
        self.reportingFns.waitForReportInfoNotification(self.sender_9_1, notifCrit, venue=ESMA, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.sender_9_1, notifCrit, venue=ESMA, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.receiver_9_1, notifCrit, venue=ESMA, reportType='STATE:CONF')

        """baseline comparisons"""
        self.log.info('Comparing Report Baselines')
        for name, who in [('Sender',   self.sender_9_1),
                          ('Receiver', self.receiver_9_1)]:
            baseline = os.path.join('EQUITY', 'pyapi', 'test_ESMA_Cancellation', '{0}_Cancellation.csv'.format(name))
            self.reportingFns.compareReportingDetails(who, deal['dealId'], venue=ESMA, baseline=baseline)

        self.processFns.CloseProgram('sender_9_1')
        self.processFns.CloseProgram('receiver_9_1')

if __name__ == "__main__":
    runAutoTest()
