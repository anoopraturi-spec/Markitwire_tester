__author__ = 'rachel.beth'

from auto_testbase import AutoTestCase, runAutoTest, DF, JFSA, HKMA, CAN, payment
from auto_tradedata import TradeFiles
from pyapi.swxml import GetValue, ImportFragmentAfter, RemoveNode
from pyapi.mwxml.mwPrivateData import PrivateData
from pyapi.deal import CompleteNovationDeal, CompleteDirectDeal, CompleteAmendment
from pyapi.mwxml.mwsharedxml import paymentAmount, paymentDate, dateAdjustments, businessCenters, swJFSAReporting, \
    swDFReporting, swHKMAReporting, swUniqueTransactionId
from pyapi.mwxml.mwswTradeEventReportingDetails import swTradeEventReportingDetails, swReportingRegimeInformation
from test_common import gen_curried_tests
from uuid import uuid4
import swig_pyapi
import os
import re


class MJ_Rates_1_CAN(AutoTestCase):
    checkMSOErrors = True

    auto_community_id = 'MJ3'
    communityFile = os.path.join(os.environ['AUTOPYTHON_TEST_BASEPATH'], 'TestUserMappings', 'ExternalCommunity',
                                 'Reporting', 'MJ', 'CAN_MJ_Rates_1_Community_MJ3.xls')
    userMap = {'outgoingA1_1':        'p1da1_1',
               'outgoingA1LE1':       'p1le1_1',
               'outgoingA1LE2':       'p1le1_2',
               'remainingB1_1':       'p2da1_1',
               'remainingB1LE1':      'p2le1_1',
               'remainingB1LE2':      'p2le1_2',
               'incomingC1_1':        'p3da1_1',
               'incomingC1LE1':       'p3le1_1',
               'senderA2_1':          'p1da2_1',
               'senderA2LE1':         'p1le2_1',
               'receiverB2_1':        'p2da2_1',
               'receiverB2LE1':       'p2le2_1',
               'senderA3_1':          'p1da3_1',
               'senderA3LE1':         'p1le3_1',
               'receiverB3_1':        'p2da3_1',
               'receiverB3LE1':       'p2le3_1',
               'senderA4_1':          'p1da4_1',
               'senderA4LE1':         'p1le4_1',
               'receiverB4_1':        'p2da4_1',
               'receiverB4LE1':       'p2le4_1'}

    swAmendmentTypeXPath = '//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swAmendmentType'

    @gen_curried_tests(trade=getattr(TradeFiles, 'irs_swdml_42'))
    def test_MJ_ChildAllocNovate_DFCAN(self, trade):
        """
        Assertion error on submitting Novation
        TSF-6466 Case: Create a test which novates a child allocation trade which is multijurisdiction CFTC + another
        MWDEV-40578 MTM 10.3.3 Regression Error : MTM Allocation Flow : Novation trades are moving to 'Error' status.
        """
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'CAN', 'CAN_MJ_Rates_1',
                                                            'test_MJ_ChildAllocNovate_DFCAN.txt')])

        """Setup user le details"""
        self.log.info('setting up LE and PD')
        self.outgoingA1_1.bic = self.outgoingA1_1.defaultLE = self.outgoingA1LE1.LEBIC
        self.outgoingA1_1.secondLE = self.outgoingA1LE2.LEBIC
        self.remainingB1_1.bic = self.remainingB1_1.defaultLE = self.remainingB1LE1.LEBIC
        self.remainingB1_1.secondLE = self.remainingB1LE2.LEBIC
        self.incomingC1_1.bic = self.incomingC1_1.defaultLE = self.incomingC1LE1.LEBIC
        self.outgoingA1_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.remainingB1_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.incomingC1_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('outgoingA1_1')
        self.processFns.Login('remainingB1_1')
        self.processFns.Login('incomingC1_1')

        """New deal to released"""
        self.log.info('Submitting new direct deal to released')
        kwargs = {'allocations': [{'payerLE': self.outgoingA1_1.bic, 'receiverLE': self.remainingB1_1.secondLE},
                                  {'payerLE': self.outgoingA1_1.secondLE, 'receiverLE': self.remainingB1_1.secondLE}]}
        deal = CompleteDirectDeal(self.outgoingA1_1, self.remainingB1_1, trade, **kwargs)
        self.log.info('Deal Details: {0}'.format(deal))

        self.log.info('Check CAN UTI matches USI')
        swml = self.outgoingA1_1.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        blockUSI = GetValue(swml, self.reportingFns.SW_USIDF + self.reportingFns.USIVALUE)
        self.assertEqual(GetValue(swml, self.reportingFns.SW_USICAN + self.reportingFns.USIVALUE), blockUSI)

        """get new allocation child 1 and child 2, novate child 1"""
        self.log.info('Get New-Allocation Child Trade Ids')
        criteria = {'contractState': 'New-Allocation',
                    'newStateStr': 'Released',
                    'swAllocatedParentTradeId': deal['dealId']}
        deal['outgoing'] = [self.outgoingA1_1.waitFor(criteria) for i in xrange(2)]
        childId1 = deal['outgoing'][0]['dealId']
        self.log.info('New Allocation deal is ' + str(childId1))

        self.log.info('Check CAN UTI matches USI')
        dvh = self.dealFns.GetLatestDVH(self.outgoingA1_1, childId1)
        swml = self.outgoingA1_1.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
        priorUSI = GetValue(swml, self.reportingFns.SW_USIDF + self.reportingFns.USIVALUE)
        self.assertEqual(GetValue(swml, self.reportingFns.SW_USICAN + self.reportingFns.USIVALUE), priorUSI)

        swdml = self.outgoingA1_1.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, dvh)
        #get correct bics for the novation from the child allocation - party B is outgoing bic (payer on fixed)
        #FIXME: Not reliable. Look into better ways of getting party bics.
        self.outgoingA1_1.bic = GetValue(swdml, "//fpml:party[@id='partyB']/fpml:partyId")
        self.remainingB1_1.bic = GetValue(swdml, "//fpml:party[@id='partyA']/fpml:partyId")

        """Novate new allocation child 1"""
        self.log.info("Novate New-Allocation Child 1")
        feeLEs = [self.outgoingA1_1.bic, self.incomingC1_1.bic]
        feeXml = payment(
                     paymentDate(
                         dateAdjustments(
                             businessCenters(businessCenter='USNY'),
                             businessDayConvention='MODFOLLOWING'),
                         unadjustedDate='2013-10-13'),
                     paymentAmount(currency='GBP', amount=123456),
                     payerPartyReference={'href': 'partyB'},
                     receiverPartyReference={'href': 'partyA'},
                     paymentType='Novation').toxml()
        novArgs = self.novationFns.fnArgsNovation(self.outgoingA1_1, submitOnly=False, addFee=True, feeXml=feeXml,
                                                  feeLEs=feeLEs, remainingAffirmWithChanges=False)
        novdeal = CompleteNovationDeal(self.outgoingA1_1, self.incomingC1_1, self.remainingB1_1, (deal['outgoing'][0]['dvh'], ''),
                                       **novArgs)
        self.log.info('Novation deal is: {0}'.format(novdeal))
        oldId, confId, newId = [novdeal[x]['dealId'] for x in ('olddeal', 'confirmation', 'newdeal')]

        """check for reports"""
        self.log.info('Check Reports')
        swmlnov = self.outgoingA1_1.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
        confdvh = novdeal['confirmation']['outgoing']
        swmlconf = self.outgoingA1_1.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, confdvh)

        self.log.info('Check USI and Block USI on reg reporting tab on novated trade for DF and CAN')
        self.assertEqual(GetValue(swmlnov, self.reportingFns.SW_USIDF + self.reportingFns.USIVALUE), priorUSI)
        self.assertEqual(GetValue(swmlnov, self.reportingFns.SW_USICAN + self.reportingFns.USIVALUE), priorUSI)
        self.assertEqual(GetValue(swmlnov, self.reportingFns.SW_BLOCKUSI + self.reportingFns.USIVALUE), blockUSI)
        self.assertEqual(GetValue(swmlnov, self.reportingFns.SW_BLOCKUTI_CN + self.reportingFns.USIVALUE), blockUSI)

        #Get fee usi (nov fee reg tab)
        feeUSI = GetValue(swmlconf, self.reportingFns.SW_USINOVFEE_DF + self.reportingFns.USIVALUE)

        newNovdvh = novdeal['newdeal']['incoming']
        swmlNewNov = self.incomingC1_1.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, newNovdvh)
        # Work out new-novation USI value by replacing an existing USI with the new-novation trade Id
        newNovUSI = re.sub(str(childId1), str(newId), priorUSI)
        self.log.info('Check USI on the new novation')
        self.assertEqual(GetValue(swmlNewNov, self.reportingFns.SW_USIDF + self.reportingFns.USIVALUE), newNovUSI)
        self.assertEqual(GetValue(swmlNewNov, self.reportingFns.SW_USICAN + self.reportingFns.USIVALUE), newNovUSI)

        self.log.info('Check prior USI and UTI on the new novation')
        self.assertEqual(GetValue(swmlNewNov, self.reportingFns.SW_PRIORUSI + self.reportingFns.USIVALUE), priorUSI)
        self.assertEqual(GetValue(swmlNewNov, self.reportingFns.SW_PRIORUTI_CN + self.reportingFns.USIVALUE), priorUSI)

        self.log.info('Check USI on fee reg tab')
        self.assertEqual(GetValue(swmlNewNov, self.reportingFns.SW_USINOVFEE_DF + self.reportingFns.USIVALUE), feeUSI)

        self.log.info('Outgoing checks report New-Allocated/Novated DF')
        notifCrit = {'dealId': oldId, 'majorVer': 2}
        self.reportingFns.waitForReportInfoNotification(self.outgoingA1_1, notifCrit, venue=DF, reportType='STATE')

        #Check DF reports of the new-allocated/novated trade
        self.log.info('Check DF reports of the new-allocated/novated trade')
        self.reportingFns.assertReports(self.outgoingA1_1, oldId, ['NTR', 'NTR'], reportType='PET', venue=DF,
                                        reportChecks={'MajorVersion': ['1', '1']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(self.outgoingA1_1, oldId, ['NTR'], reportType='CONF', venue=DF,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(self.outgoingA1_1, oldId, ['NNF'], reportType='RT', venue=DF,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',
                                        facets=['NovFee'], checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(self.outgoingA1_1, oldId, ['NFN'], reportType='STATE', venue=DF,
                                        reportChecks={'MajorVersion': ['2']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)

        self.reportingFns.waitForReportInfoNotification(self.outgoingA1_1, notifCrit, venue=CAN,
                                                        reportType='STATE:CONF', reportStatus='Requested')

        #Check CAN reports of the new-allocated/novated trade
        self.log.info('Check CAN reports of the new-allocated/novated trade')
        self.reportingFns.assertReports(self.outgoingA1_1, oldId, ['NTR', 'NEX'], reportType='STATE:CONF', venue=CAN,
                                        reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Comparing DF report baselines')
        baseline = os.path.join('RATES', 'pyapi', 'MultiJ', 'test_ChildAllocNovate_DFCAN',
                                'Outgoing_NewAlloc_Novated_DF.csv')
        self.reportingFns.compareReportingDetails(self.outgoingA1_1, oldId, venue=DF, baseline=baseline)

        self.log.info('Incoming checks report New-Novated DF')
        notifCrit = {'dealId': newId, 'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.incomingC1_1, notifCrit, venue=DF, reportType='CONF')

        #Check DF reports of the new-novated trade
        self.reportingFns.assertReports(self.incomingC1_1, confId, [], reportType='RT', venue=DF, reportStatus='Requested',
                                        facets=['NovFee'], checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(self.incomingC1_1, newId, ['NNT'], reportType='PET', venue=DF,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(self.incomingC1_1, newId, ['NNT'], reportType='CONF', venue=DF,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Comparing DF report baselines')
        basePath = os.path.join('RATES', 'pyapi', 'MultiJ', 'test_ChildAllocNovate_DFCAN')
        baseline = os.path.join(basePath, 'Incoming_NewNovated_DF.csv')
        self.reportingFns.compareReportingDetails(self.incomingC1_1, newId, venue=DF, baseline=baseline)

        self.log.info('Remaining checks report New-Allocated/Novated DF')
        baseline = os.path.join(basePath, 'Remaining_NewAlloc_Novated_DF.csv')
        self.reportingFns.compareReportingDetails(self.remainingB1_1, oldId, venue=DF, baseline=baseline)

        self.log.info('Remaining checks report New Novated DF')
        baseline = os.path.join(basePath, 'Remaining_NewNovated_DF.csv')
        self.reportingFns.compareReportingDetails(self.remainingB1_1, newId, venue=DF, baseline=baseline)

        self.log.info('Outgoing checks report New-Allocated/Novated CAN')
        #As CAN takes a long time for reports - wait for the notification from the allocated and new-allocated trades
        notifCrit = {'dealId': childId1, 'majorVer': 1}  # New Allocated
        self.reportingFns.waitForReportInfoNotification(self.outgoingA1_1, notifCrit, venue=CAN,
                                                        reportType='STATE:CONF')

        notifCrit = {'dealId': deal['dealId'], 'majorVer': 1}  # Allocated
        #self.reportingFns.waitForReportInfoNotification(self.outgoingA1_1, notifCrit, venue=CAN, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.outgoingA1_1, notifCrit, venue=CAN,
                                                        reportType='STATE:CONF')

        notifCrit = {'dealId': oldId, 'majorVer': 2}  # Novated
        self.reportingFns.waitForReportInfoNotification(self.outgoingA1_1, notifCrit, venue=CAN,
                                                        reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.outgoingA1_1, notifCrit, venue=CAN,
                                                        reportType='STATE:CONF')

        self.log.info('Outgoing checks CAN baseline reports')
        basePath = os.path.join('RATES', 'pyapi', 'MultiJ', 'test_ChildAllocNovate_DFCAN')
        baseline = os.path.join(basePath, 'Outgoing_NewAlloc_Novated_CAN.csv')
        self.reportingFns.compareReportingDetails(self.outgoingA1_1, oldId, venue=CAN, baseline=baseline)

        #self.log.info('Incoming checks CAN STATE:PTC report for New-Novated')
        #notifCrit = {'dealId': newId, 'majorVer': 1}
        #self.reportingFns.waitForReportInfoNotification(self.incoming, notifCrit, venue=CAN, reportType='STATE:PTC',
        #                                                reportStatus='Requested')

        #Check CAN reports of the new-novated trade
        #self.reportingFns.assertReports(self.incoming, newId, ['NTR'], reportType='STATE:PTC', venue=CAN,
        #                                reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',
        #                                checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Incoming checks CAN STATE:CONF report for New-Novated')
        self.reportingFns.waitForReportInfoNotification(self.incomingC1_1, {'dealId': newId, 'majorVer': 1}, venue=CAN,
                                                        reportType='STATE:CONF', reportStatus='Requested')
        self.reportingFns.assertReports(self.incomingC1_1, newId, ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Waiting for CAN STATE:CONF report to go to Completed')
        self.reportingFns.waitForReportInfoNotification(self.incomingC1_1, {'dealId': newId, 'majorVer': 1}, venue=CAN,
                                                        reportType='STATE:CONF')

        self.log.info('Incoming checks CAN baseline reports')
        baseline = os.path.join(basePath, 'Incoming_NewNovated_CAN.csv')
        self.reportingFns.compareReportingDetails(self.incomingC1_1, newId, venue=CAN, baseline=baseline)

        self.log.info('Remaining checks report New-Allocated/Novated and New Novated CAN')
        baseline = os.path.join(basePath, 'Outgoing_NewAlloc_Novated_CAN.csv')
        self.reportingFns.compareReportingDetails(self.remainingB1_1, oldId, venue=CAN, baseline=baseline)

        self.log.info('Remaining checks report New-Allocated/Novated and New Novated CAN')
        baseline = os.path.join(basePath, 'Incoming_NewNovated_CAN.csv')
        self.reportingFns.compareReportingDetails(self.remainingB1_1, newId, venue=CAN, baseline=baseline)

        self.processFns.CloseProgram('outgoingA1_1')
        self.processFns.CloseProgram('remainingB1_1')
        self.processFns.CloseProgram('incomingC1_1')

    @gen_curried_tests(trade=getattr(TradeFiles, 'irs_swdml_42'))
    def test_CAN_AmendErrorCorrection_PtyAAddJFSA(self, trade):
        """
        Test amendment (ErrorCorrection PtyA adds JFSA jurisdiction)LEs are set up to have JFSA but set to do not report
        """
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'CAN', 'CAN_MJ_Rates_1',
                                                            'test_CAN_AmendErrorCorrection_PtyAAddJFSA.txt')])

        """Setup user le details"""
        self.log.info('setting up LE and PD')
        self.senderA2_1.bic = self.senderA2_1.defaultLE = self.senderA2LE1.LEBIC
        self.receiverB2_1.bic = self.receiverB2_1.defaultLE = self.receiverB2LE1.LEBIC
        self.senderA2_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB2_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('senderA2_1')
        self.processFns.Login('receiverB2_1')

        """New deal to released"""
        self.log.info('Submitting new direct deal to released')
        deal = CompleteDirectDeal(self.senderA2_1, self.receiverB2_1, trade)
        self.log.info('Trade Details: {0}'.format(deal))
        swdml = self.senderA2_1.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])

        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        #self.log.info('Checking CAN STATE:PTC Report')
        #self.reportingFns.waitForReportInfoNotification(self.senderA2_1, notifCrit, venue=CAN, reportType='STATE:PTC',
        #                                                reportStatus='Requested')
        #self.reportingFns.assertReports(self.senderA2_1, deal['dealId'], ['NTR'], reportType='STATE:PTC', venue=CAN,
        #                                reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',
        #                                checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Checking CAN STATE:CONF Report')
        self.reportingFns.waitForReportInfoNotification(self.senderA2_1, notifCrit, venue=CAN, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.senderA2_1, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)

        """Waiting for major 1 reports to go to completed"""
        self.log.info("Waiting for Major 1 reports to go to Completed")
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        # self.reportingFns.waitForReportInfoNotification(self.senderA2_1, notifCrit, venue=CAN, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.senderA2_1, notifCrit, venue=CAN, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.senderA2_1, notifCrit, venue=CAN, reportType='STATE:CONF')

        """amendment Error Correction """
        self.log.info('Performing an Amendment Error Correction - partyA adds reporting to JFSA')
        self.senderA2_1.pd = PrivateData(swJFSAReporting(swObligatoryReporting=True, swReportPTC='Yes if JFSA',
                                                         swReportCONF='Yes if JFSA')).toxml()
        deal = CompleteAmendment(self.senderA2_1, self.receiverB2_1, deal['sender'], swdml,
                                 override={self.swAmendmentTypeXPath: 'ErrorCorrection'})
        self.log.info('Trade Details: {0}'.format(deal))

        """Check CAN STATE:CONF Report Triggers"""
        self.log.info('Check CAN STATE:CONF Report Triggers')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 2}
        self.reportingFns.waitForReportInfoNotification(self.senderA2_1, notifCrit, venue=CAN, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.senderA2_1, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:CONF',
                                        venue=CAN, reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)

        """Waiting for major 2 reports to go to completed"""
        self.log.info("Waiting for Major 2 reports to go to Completed")
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 2}
        # self.reportingFns.waitForReportInfoNotification(self.senderA2_1, notifCrit, venue=CAN, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.senderA2_1, notifCrit, venue=CAN, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.senderA2_1, notifCrit, venue=CAN, reportType='STATE:CONF')
        # self.reportingFns.waitForReportInfoNotification(self.senderA2_1, notifCrit, venue=JFSA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.senderA2_1, notifCrit, venue=JFSA, reportType='STATE:CONF')

        """Check for no JFSA STATE:CONF reports"""
        self.log.info('Check for no JFSA STATE:CONF reports')
        self.reportingFns.waitForReportInfoNotification(self.receiverB2_1, notifCrit, venue=JFSA,
                                                        reportType='STATE:CONF', reportStatus='Requested')
        self.reportingFns.assertReports(self.receiverB2_1, deal['dealId'], [], reportType='STATE:CONF', venue=JFSA,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)

        """mso xml baseline comparison"""
        self.log.info('Comparing MSOXML baselines for JFSA STATE:PTC')
        basePath = os.path.join('pyapi', 'MultiJ', 'test_CAN_AmendErrorCorrection_PtyAAddJFSA')
        expected = os.path.join(basePath, 'ErrorCorr_JFSA_PTC.xml')
        actual = os.path.join(basePath, 'Actual_ErrorCorr_JFSA_PTC.xml')
        self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='JFSA', reportType='STATE:PTC', version=2)

        self.log.info('Comparing MSOXML baselines for CAN STATE:CONF')
        expected = os.path.join(basePath, 'ErrorCorr_CAN_CONF.xml')
        actual = os.path.join(basePath, 'Actual_ErrorCorr_CAN_CONF.xml')
        self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='CAN', reportType='STATE:CONF', version=2,
                                  onBehalfOf='partyA')

        """Check only reports are now sent from side B"""
        self.log.info('Check only reports are now sent from side B')
        basePath = os.path.join('RATES', 'pyapi', 'MultiJ', 'test_CAN_AmendErrorCorrection_PtyAAddJFSA')
        baseline = os.path.join(basePath, 'ErrorCorr_CANJFSA_CAN.csv')
        self.reportingFns.compareReportingDetails(self.receiverB2_1, deal['dealId'], venue=CAN, baseline=baseline)

        baseline = os.path.join(basePath, 'ErrorCorr_CANJFSA_JFSA.csv')
        self.reportingFns.compareReportingDetails(self.receiverB2_1, deal['dealId'], venue=JFSA, baseline=baseline)

        self.processFns.CloseProgram('senderA2_1')
        self.processFns.CloseProgram('receiverB2_1')

    @gen_curried_tests(trade=getattr(TradeFiles, 'irs_swdml_42'))
    def test_CAN_AmendErrorCorrection_AddCFTC(self, trade):
        """
        Test amendment (ErrorCorrection adds CFTC jurisdiction)
        """
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'CAN', 'CAN_MJ_Rates_1',
                                                            'test_CAN_AmendErrorCorrection_AddCFTC.txt')])

        """Setup user le details"""
        self.log.info('setting up LE and PD')
        self.senderA3_1.bic = self.senderA3_1.defaultLE = self.senderA3LE1.LEBIC
        self.receiverB3_1.bic = self.receiverB3_1.defaultLE = self.receiverB3LE1.LEBIC
        self.senderA3_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB3_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('senderA3_1')
        self.processFns.Login('receiverB3_1')

        """New deal to released"""
        self.log.info('Submitting new direct deal to released')
        deal = CompleteDirectDeal(self.senderA3_1, self.receiverB3_1, trade)
        self.log.info('Trade Details: {0}'.format(deal))
        swdml = self.senderA3_1.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])

        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        #self.log.info('Checking CAN STATE:PTC Report Triggers')
        #self.reportingFns.waitForReportInfoNotification(self.senderA3_1, notifCrit, venue=CAN, reportType='STATE:PTC',
        #                                                reportStatus='Requested')
        #self.reportingFns.assertReports(self.senderA3_1, deal['dealId'], ['NTR'], reportType='STATE:PTC', venue=CAN,
        #                                reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')

        self.log.info('Checking CAN STATE:CONF Report')
        self.reportingFns.waitForReportInfoNotification(self.senderA3_1, notifCrit, venue=CAN, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.senderA3_1, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)

        """Waiting for major 1 reports to go to completed"""
        self.log.info("Waiting for Major 1 reports to go to Completed")
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        #self.reportingFns.waitForReportInfoNotification(self.senderA3_1, notifCrit, venue=CAN, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.senderA3_1, notifCrit, venue=CAN, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.senderA3_1, notifCrit, venue=CAN, reportType='STATE:CONF')

        """amendment Error Correction """
        self.log.info('Performing an Amendment Error Correction - partyA adds reporting to DF')
        pdDFData = swDFReporting(swReportRT='Yes if RCP', swReportPET='Yes if RCP', swReportCONF='Yes if RCP',
                                 swReportLIFECYCLE='Yes if RCP', swRegulatoryReportable=True)
        for who in (self.senderA3_1, self.receiverB3_1):
            who.pd = PrivateData(pdDFData, swPriceFormingEvent=True).toxml()

        swdmlDF = swTradeEventReportingDetails(swReportingRegimeInformation(
            swUniqueTransactionId('101TESTSRT', uuid4().hex.upper()),
            swJurisdiction='DoddFrank', swReportingCounterpartyReference={'href': 'partyA'}))
        swdmlDF.swReportingRegimeInformation.swObligatoryReporting = True
        swdml = RemoveNode(swdml, '//swml:swTradeEventReportingDetails')
        swdml = ImportFragmentAfter(swdml, '//swml:swLongFormTrade', swdmlDF, namespace='swml')

        deal = CompleteAmendment(self.senderA3_1, self.receiverB3_1, deal['sender'], swdml,
                                 override={self.swAmendmentTypeXPath: 'ErrorCorrection'})
        self.log.info('Trade Details: {0}'.format(deal))

        """Check CAN STATE:CONF Report Triggers"""
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 2}
        for reportType in ['RT', 'PET', 'CONF']:
            self.log.info('Check DF {0} Report Triggers'.format(reportType))
            self.reportingFns.waitForReportInfoNotification(self.senderA3_1, notifCrit, venue=DF, reportType=reportType,
                                                            reportStatus='Requested')
            self.reportingFns.assertReports(self.senderA3_1, deal['dealId'], ['NTR'], reportType=reportType, venue=DF,
                                            reportChecks={'MajorVersion': ['2']}, reportStatus='Requested',
                                            checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Check Sender CAN STATE:CONF Report Triggers')
        self.reportingFns.waitForReportInfoNotification(self.senderA3_1, notifCrit, venue=CAN, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.senderA3_1, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:CONF',
                                        venue=CAN, reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Check Receiver CAN STATE:CONF Report Triggers')
        self.reportingFns.waitForReportInfoNotification(self.receiverB3_1, notifCrit, venue=CAN,
                                                        reportType='STATE:CONF', reportStatus='Requested')
        self.reportingFns.assertReports(self.receiverB3_1, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:CONF',
                                        venue=CAN, reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)

        """Waiting for major 2 reports to go to completed"""
        self.log.info("Waiting for Major 2 reports to go to Completed")
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 2}
        #self.reportingFns.waitForReportInfoNotification(self.senderA3_1, notifCrit, venue=CAN, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.senderA3_1, notifCrit, venue=CAN, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.senderA3_1, notifCrit, venue=CAN, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.senderA3_1, notifCrit, venue=DF, reportType='RT')
        self.reportingFns.waitForReportInfoNotification(self.senderA3_1, notifCrit, venue=DF, reportType='PET')
        self.reportingFns.waitForReportInfoNotification(self.senderA3_1, notifCrit, venue=DF, reportType='CONF')

        """mso xml baseline comparison"""
        self.log.info('Comparing MSOXML baselines for DF RT')
        basepath = os.path.join('pyapi', 'MultiJ', 'test_CAN_AmendErrorCorrection_AddCFTC')

        for expected, reportType in [('ErrorCorr_RT.xml',   'RT'),
                                     ('ErrorCorr_PET.xml',  'PET'),
                                     ('ErrorCorr_CONF.xml', 'CONF')]:
            expected = os.path.join(basepath, expected)
            actual = expected + '.Actual.xml'
            self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='DF', reportType=reportType, version=2)

        self.log.info('Comparing MSOXML baselines for CAN STATE:CONF')
        expected = os.path.join(basepath, 'ErrorCorr_CANCONFPtyA.xml')
        actual = expected + '.Actual.xml'
        self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='CAN', reportType='STATE:CONF', version=2,
                                  onBehalfOf='partyA')

        """Check only reports are now sent from side A"""
        self.log.info('Comparing report baselines')
        basepath = os.path.join('RATES', 'pyapi', 'MultiJ', 'test_CAN_AmendErrorCorrection_AddCFTC')
        for venue, filename in [(CAN, 'ErrorCorr_CANCFTC_CAN.csv'),
                                (DF,   'ErrorCorr_CANCFTC_CFTC.csv')]:
            baseline = os.path.join(basepath, filename)
            self.reportingFns.compareReportingDetails(self.senderA3_1, deal['dealId'], venue=venue, baseline=baseline)

        self.processFns.CloseProgram('senderA3_1')
        self.processFns.CloseProgram('receiverB3_1')

    @gen_curried_tests(trade=getattr(TradeFiles, 'irs_swdml_42'))
    def test_CAN_AmendErrorCorrection_PtyAAddHKMAGTR(self, trade):
        """
        Test amendment (ErrorCorrection PtyA adds HKMA jurisdiction)LEs are set up to have HKMA but set to do not report
        """
        self.processFns.ExecutePermissionFile([os.path.join('Reporting', 'pyapi', 'CAN', 'CAN_MJ_Rates_1',
                                                            'test_CAN_AmendErrorCorrection_PtyAAddHKMAGTR.txt')])

        """Setup user le details"""
        self.log.info('setting up LE and PD')
        self.senderA4_1.bic = self.senderA4_1.defaultLE = self.senderA4LE1.LEBIC
        self.receiverB4_1.bic = self.receiverB4_1.defaultLE = self.receiverB4LE1.LEBIC
        self.senderA4_1.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiverB4_1.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('senderA4_1')
        self.processFns.Login('receiverB4_1')

        """New deal to released"""
        self.log.info('Submitting new direct deal to released')
        deal = CompleteDirectDeal(self.senderA4_1, self.receiverB4_1, trade)
        self.log.info('Trade Details: {0}'.format(deal))
        swdml = self.senderA4_1.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])

        notifCrit = {'dealId': deal['dealId'],
                     'majorVer': 1}
        #self.log.info('Checking CAN STATE:PTC Report Triggers')
        #self.reportingFns.waitForReportInfoNotification(self.senderA4_1, notifCrit, venue=CAN, reportType='STATE:PTC',
        #                                                reportStatus='Requested')
        #self.reportingFns.assertReports(self.senderA4_1, deal['dealId'], ['NTR'], reportType='STATE:PTC', venue=CAN,
        #                                    reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',
        #                                    checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Checking CAN STATE:CONF Report Triggers')
        self.reportingFns.waitForReportInfoNotification(self.senderA4_1, notifCrit, venue=CAN, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.senderA4_1, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)

        """Waiting for major 1 reports to go to completed"""
        self.log.info("Waiting for Major 1 reports to go to Completed")
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        #self.reportingFns.waitForReportInfoNotification(self.senderA4_1, notifCrit, venue=CAN, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.senderA4_1, notifCrit, venue=CAN, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.senderA4_1, notifCrit, venue=CAN, reportType='STATE:CONF')

        """amendment Error Correction """
        self.log.info('Performing an Amendment Error Correction - partyA adds reporting to HKMA')
        self.senderA4_1.pd = PrivateData(swHKMAReporting(swObligatoryReporting=True, swReportPTC='Yes if HKMA',
                                                         swReportCONF='Yes if HKMA')).toxml()

        deal = CompleteAmendment(self.senderA4_1, self.receiverB4_1, deal['sender'], swdml,
                                 override={self.swAmendmentTypeXPath: 'ErrorCorrection'})
        self.log.info('Trade Details: {0}'.format(deal))

        """Check HKMA STATE:PTC and STATE:CONF CONF Report Triggers"""
        self.log.info("Check HKMA STATE:PTC and STATE:CONF CONF Report Triggers")
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 2}

        for reportType in ['STATE:PTC', 'STATE:CONF']:
            self.reportingFns.waitForReportInfoNotification(self.senderA4_1, notifCrit, venue=HKMA,
                                                            reportType=reportType, reportStatus='Requested')

            self.reportingFns.assertReports(self.senderA4_1, deal['dealId'], ['NTR'], reportType=reportType, venue=HKMA,
                                            reportChecks={'MajorVersion': ['2']}, reportStatus='Requested',
                                            checkMSOForErrors=self.checkMSOErrors)

        self.reportingFns.waitForReportInfoNotification(self.receiverB4_1, notifCrit, venue=HKMA,
                                                        reportType='STATE:CONF', reportStatus='Requested')

        self.log.info("Check sender CAN STATE:CONF reports")
        self.reportingFns.waitForReportInfoNotification(self.senderA4_1, notifCrit, venue=CAN, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.senderA4_1, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:CONF',
                                        venue=CAN, reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)

        self.log.info("Check receiver CAN STATE:CONF reports")
        self.reportingFns.waitForReportInfoNotification(self.receiverB4_1, notifCrit, venue=CAN,
                                                        reportType='STATE:CONF', reportStatus='Requested')
        self.reportingFns.assertReports(self.receiverB4_1, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:CONF',
                                        venue=CAN, reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)

        """Waiting for major 2 reports to go to completed"""
        self.log.info("Waiting for Major 2 reports to go to Completed")
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 2}
        #self.reportingFns.waitForReportInfoNotification(self.senderA4_1, notifCrit, venue=CAN, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.senderA4_1, notifCrit, venue=CAN, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.senderA4_1, notifCrit, venue=CAN, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.senderA4_1, notifCrit, venue=HKMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.senderA4_1, notifCrit, venue=HKMA, reportType='STATE:CONF')

        """mso xml baseline comparison"""
        self.log.info('Comparing MSOXML baselines for HKMA Reports')
        basepath = os.path.join('pyapi', 'MultiJ', 'test_CAN_AmendErrorCorrection_PtyAAddHKMAGTR')

        for expected, reportType in [('ErrorCorr_HKMA_PTC.xml',  'STATE:PTC'),
                                     ('ErrorCorr_HKMA_CONF.xml', 'STATE:CONF')]:
            expected = os.path.join(basepath, expected)
            actual = expected + '.Actual.xml'
            self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='HKMA', reportType=reportType, version=2)

        self.log.info('Comparing MSOXML baselines for CAN STATE:CONF')
        expected = os.path.join(basepath, 'ErrorCorr_CAN_CONF.xml')
        actual = expected + '.Actual.xml'
        self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='CAN', reportType='STATE:CONF', version=2,
                                  onBehalfOf='partyA')

        """Check only reports are now sent from side B"""
        self.log.info("Check only reports are now sent from side B")
        self.log.info('Comparing report baselines')
        basepath = os.path.join('RATES', 'pyapi', 'MultiJ', 'test_CAN_AmendErrorCorrection_PtyAAddHKMAGTR')
        for venue, filename in [(CAN, 'ErrorCorr_CANHKMA_CAN.csv'),
                                (HKMA, 'ErrorCorr_CANHKMA_HKMA.csv')]:
            baseline = os.path.join(basepath, filename)
            self.reportingFns.compareReportingDetails(self.senderA4_1, deal['dealId'], venue=venue, baseline=baseline)

        self.processFns.CloseProgram('senderA4_1')
        self.processFns.CloseProgram('receiverB4_1')

if __name__ == "__main__":
    runAutoTest()
