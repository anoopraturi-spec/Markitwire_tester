__author__ = 'rachel.beth'

from auto_testbase import AutoTestCase, runAutoTest, ESMA, DF, JFSA, HKMA, CAN, payment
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


class MJ_Rates_1(AutoTestCase):
    auto_community_id = 'MJ1'
    users = {'outgoing':         'bankAdapi1_1',
             'remaining':        'bankBdapi1_1',
             'incoming':         'bankCdapi1_1',
             'sender':           'bankAdapi2_1',
             'receiver':         'bankBdapi2_1'}
    les = {'outgoingLE':         'BKLEA1_1',
           'outgoingLE2':        'BKLEA1_2',
           'remainingLE':        'BKLEB1_1',
           'remainingLE2':       'BKLEB1_2',
           'incomingLE':         'BKLEC1_1',
           'incomingLE2':        'BKLEC1_2',
           'senderLE_E':         'BKLEA2_1',
           'receiverLE_E':       'BKLEB2_1',
           'senderLE_J':         'BKLEA2_2',
           'receiverLE_J':       'BKLEB2_2',
           'senderLE_H':         'BKLEA2_3',
           'receiverLE_H':       'BKLEB2_3',
           'senderLE_C':         'BKLEA2_4',
           'receiverLE_C':       'BKLEB2_4', }

    x_permissionFiles = [os.path.join('Reporting', 'pyapi', 'MultiJ', 'MJ_Rates_1', 'CFTCESMA_PartSetup.txt'),
                       os.path.join('Reporting', 'pyapi', 'MultiJ', 'MJ_Rates_1', 'CFTCESMA_RepSetup.txt'),
                       os.path.join('Reporting', 'pyapi', 'MultiJ', 'MJ_Rates_1', 'AmendEC_PartSetup.txt'),
                       os.path.join('Reporting', 'pyapi', 'MultiJ', 'MJ_Rates_1', 'AmendEC_RepSetup.txt')]
    permissionDelay = 30

    swAmendmentTypeXPath = '//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swAmendmentType'

    #TODO Remove namespaces from permission files once TSF-6556 is complete
    #namespaces = {'outgoingnamespace':  generateNamespace(les('outgoingLE'))}

    @gen_curried_tests(trade=getattr(TradeFiles, 'irs_swdml_42'))
    def test_MJ_ChildAllocNovate_DFESMA(self, trade):
        """
        TSF-6466 Case: Create a test which novates a child allocation trade which is multijurisdiction CFTC + another
        MWDEV-40578 MTM 10.3.3 Regression Error : MTM Allocation Flow : Novation trades are moving to 'Error' status.
        """
        """Setup user le details"""
        self.log.info('setting up LE and PD')
        self.outgoing.bic = self.outgoing.defaultLE = self.les['outgoingLE']
        self.outgoing.secondLE = self.les['outgoingLE2']
        self.remaining.bic = self.remaining.defaultLE = self.les['remainingLE']
        self.remaining.secondLE = self.les['remainingLE2']
        self.incoming.bic = self.incoming.defaultLE = self.les['incomingLE']
        self.outgoing.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.remaining.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.incoming.pd = PrivateData(swTradingBookId='Book1').toxml()

        """New deal to released"""
        self.log.info('Submitting new direct deal to released')
        kwargs = {'allocations': [{'payerLE': self.outgoing.bic, 'receiverLE': self.remaining.secondLE},
                                  {'payerLE': self.outgoing.secondLE, 'receiverLE': self.remaining.secondLE}]}
        deal = CompleteDirectDeal(self.outgoing, self.remaining, trade, **kwargs)
        self.log.info('Deal Details: {0}'.format(deal))

        self.log.info('Check ESMA UTI matches USI')
        swml = self.outgoing.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        blockUSI = GetValue(swml, self.reportingFns.SW_USIDF + self.reportingFns.USIVALUE)
        self.assertEqual(GetValue(swml, self.reportingFns.SW_USIESMA + self.reportingFns.USIVALUE), blockUSI)

        """get new allocation child 1 and child 2, novate child 1"""
        self.log.info('Get New-Allocation Child Trade Ids')
        criteria = {'contractState': 'New-Allocation',
                    'newStateStr': 'Released',
                    'swAllocatedParentTradeId': deal['dealId']}
        deal['outgoing'] = [self.outgoing.waitFor(criteria) for i in xrange(2)]
        childId1 = deal['outgoing'][0]['dealId']
        self.log.info('New Allocation deal is ' + str(childId1))

        self.log.info('Check ESMA UTI matches USI')
        dvh = self.dealFns.GetLatestDVH(self.outgoing, childId1)
        swml = self.outgoing.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
        priorUSI = GetValue(swml, self.reportingFns.SW_USIDF + self.reportingFns.USIVALUE)
        self.assertEqual(GetValue(swml, self.reportingFns.SW_USIESMA + self.reportingFns.USIVALUE), priorUSI)

        swdml = self.outgoing.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, dvh)
        #get correct bics for the novation from the child allocation - party B is outgoing bic (payer on fixed)
        #FIXME: Not reliable. Look into better ways of getting party bics.
        self.outgoing.bic = GetValue(swdml, "//fpml:party[@id='partyB']/fpml:partyId")
        self.remaining.bic = GetValue(swdml, "//fpml:party[@id='partyA']/fpml:partyId")

        """Novate new allocation child 1"""
        self.log.info("Novate New-Allocation Child 1")
        feeLEs = [self.outgoing.bic, self.incoming.bic]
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
        novArgs = self.novationFns.fnArgsNovation(self.outgoing, submitOnly=False, addFee=True, feeXml=feeXml,
                                                  feeLEs=feeLEs, remainingAffirmWithChanges=False)
        novdeal = CompleteNovationDeal(self.outgoing, self.incoming, self.remaining, (deal['outgoing'][0]['dvh'], ''),
                                       **novArgs)
        self.log.info('Novation deal is: {0}'.format(novdeal))
        oldId, confId, newId = [novdeal[x]['dealId'] for x in ('olddeal', 'confirmation', 'newdeal')]

        """check for reports"""
        self.log.info('Check Reports')
        swmlnov = self.outgoing.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
        confdvh = novdeal['confirmation']['outgoing']
        swmlconf = self.outgoing.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, confdvh)

        self.log.info('Check USI and Block USI on reg reporting tab on novated trade for DF and ESMA')
        self.assertEqual(GetValue(swmlnov, self.reportingFns.SW_USIDF + self.reportingFns.USIVALUE), priorUSI)
        self.assertEqual(GetValue(swmlnov, self.reportingFns.SW_USIESMA + self.reportingFns.USIVALUE), priorUSI)
        self.assertEqual(GetValue(swmlnov, self.reportingFns.SW_BLOCKUSI + self.reportingFns.USIVALUE), blockUSI)
        self.assertEqual(GetValue(swmlnov, self.reportingFns.SW_BLOCKUTI_ES + self.reportingFns.USIVALUE), blockUSI)

        #Get fee usi (nov fee reg tab)
        feeUSI = GetValue(swmlconf, self.reportingFns.SW_USINOVFEE_DF + self.reportingFns.USIVALUE)

        newNovdvh = novdeal['newdeal']['incoming']
        swmlNewNov = self.incoming.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, newNovdvh)
        # Work out new-novation USI value by replacing an existing USI with the new-novation trade Id
        newNovUSI = re.sub(str(childId1), str(newId), priorUSI)
        self.log.info('Check USI on the new novation')
        self.assertEqual(GetValue(swmlNewNov, self.reportingFns.SW_USIDF + self.reportingFns.USIVALUE), newNovUSI)
        self.assertEqual(GetValue(swmlNewNov, self.reportingFns.SW_USIESMA + self.reportingFns.USIVALUE), newNovUSI)

        self.log.info('Check prior USI and UTI on the new novation')
        self.assertEqual(GetValue(swmlNewNov, self.reportingFns.SW_PRIORUSI + self.reportingFns.USIVALUE), priorUSI)
        self.assertEqual(GetValue(swmlNewNov, self.reportingFns.SW_PRIORUTI_ES + self.reportingFns.USIVALUE), priorUSI)

        self.log.info('Check USI on fee reg tab, Note ESMA does not support a Novation Fee USI/UTI')
        self.assertEqual(GetValue(swmlNewNov, self.reportingFns.SW_USINOVFEE_DF + self.reportingFns.USIVALUE), feeUSI)

        self.log.info('Outgoing checks report New-Allocated/Novated DF')
        notifCrit = {'dealId': oldId, 'majorVer': 2}
        self.reportingFns.waitForReportInfoNotification(self.outgoing, notifCrit, venue=DF, reportType='STATE')

        #Check DF reports of the new-allocated/novated trade
        self.reportingFns.assertReports(self.outgoing, oldId, ['NTR', 'NTR'], reportType='PET', venue=DF,
                                        reportChecks={'MajorVersion': ['1', '1']}, reportStatus='Requested')
        self.reportingFns.assertReports(self.outgoing, oldId, ['NTR'], reportType='CONF', venue=DF,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')
        self.reportingFns.assertReports(self.outgoing, oldId, ['NNF'], reportType='RT', venue=DF,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',
                                        facets=['NovFee'])
        self.reportingFns.assertReports(self.outgoing, oldId, ['NFN'], reportType='STATE', venue=DF,
                                        reportChecks={'MajorVersion': ['2']}, reportStatus='Requested')

        self.reportingFns.waitForReportInfoNotification(self.outgoing, notifCrit, venue=ESMA, reportType='STATE:CONF',
                                                        reportStatus='Requested')

        #Check ESMA reports of the new-allocated/novated trade
        self.reportingFns.assertReports(self.outgoing, oldId, ['NTR', 'NEX'], reportType='STATE:CONF', venue=ESMA,
                                        reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested')

        self.log.info('Comparing DF report baselines')
        baseline = os.path.join('RATES', 'pyapi', 'MultiJ', 'test_ChildAllocNovate_DFESMA',
                                'Outgoing_NewAlloc_Novated_DF.csv')
        self.reportingFns.compareReportingDetails(self.outgoing, oldId, venue=DF, baseline=baseline)

        self.log.info('Incoming checks report New-Novated DF')
        notifCrit = {'dealId': newId, 'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.incoming, notifCrit, venue=DF, reportType='CONF')

        #Check DF reports of the new-novated trade
        self.reportingFns.assertReports(self.incoming, confId, [], reportType='RT', venue=DF, reportStatus='Requested',
                                        facets=['NovFee'])
        self.reportingFns.assertReports(self.incoming, newId, ['NNT'], reportType='PET', venue=DF,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')
        self.reportingFns.assertReports(self.incoming, newId, ['NNT'], reportType='CONF', venue=DF,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')

        self.log.info('Comparing DF report baselines')
        basePath = os.path.join('RATES', 'pyapi', 'MultiJ', 'test_ChildAllocNovate_DFESMA')
        baseline = os.path.join(basePath, 'Incoming_NewNovated_DF.csv')
        self.reportingFns.compareReportingDetails(self.incoming, newId, venue=DF, baseline=baseline)

        self.log.info('Remaining checks report New-Allocated/Novated DF')
        baseline = os.path.join(basePath, 'Remaining_NewAlloc_Novated_DF.csv')
        self.reportingFns.compareReportingDetails(self.remaining, oldId, venue=DF, baseline=baseline)

        self.log.info('Remaining checks report New Novated DF')
        baseline = os.path.join(basePath, 'Remaining_NewNovated_DF.csv')
        self.reportingFns.compareReportingDetails(self.remaining, newId, venue=DF, baseline=baseline)

        self.log.info('Outgoing checks report New-Allocated/Novated ESMA')
        #As ESMA takes a long time for reports - wait for the notification from the allocated and new-allocated trades
        notifCrit = {'dealId': childId1, 'majorVer': 1}  # New Allocated
        self.reportingFns.waitForReportInfoNotification(self.outgoing, notifCrit, venue=ESMA, reportType='STATE:CONF')

        notifCrit = {'dealId': deal['dealId'], 'majorVer': 1}  # Allocated
        self.reportingFns.waitForReportInfoNotification(self.outgoing, notifCrit, venue=ESMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.outgoing, notifCrit, venue=ESMA, reportType='STATE:CONF')

        notifCrit = {'dealId': oldId, 'majorVer': 2}  # Novated
        self.reportingFns.waitForReportInfoNotification(self.outgoing, notifCrit, venue=ESMA, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.outgoing, notifCrit, venue=ESMA, reportType='STATE:CONF')

        self.log.info('Outgoing checks ESMA baseline reports')
        basePath = os.path.join('RATES', 'pyapi', 'MultiJ', 'test_ChildAllocNovate_DFESMA')
        baseline = os.path.join(basePath, 'Outgoing_NewAlloc_Novated_ESMA.csv')
        self.reportingFns.compareReportingDetails(self.outgoing, oldId, venue=ESMA, baseline=baseline)

        self.log.info('Incoming checks ESMA STATE:PTC report for New-Novated')
        notifCrit = {'dealId': newId, 'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.incoming, notifCrit, venue=ESMA, reportType='STATE:PTC',
                                                        reportStatus='Requested')
        #Check ESMA reports of the new-novated trade
        self.reportingFns.assertReports(self.incoming, newId, ['NTR'], reportType='STATE:PTC', venue=ESMA,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')

        self.log.info('Incoming checks ESMA STATE:CONF report for New-Novated')
        self.reportingFns.waitForReportInfoNotification(self.incoming, notifCrit, venue=ESMA, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.incoming, newId, ['NTR'], reportType='STATE:CONF', venue=ESMA,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')

        self.log.info('Waiting for ESMA STATE:CONF report to go to Completed')
        self.reportingFns.waitForReportInfoNotification(self.incoming, notifCrit, venue=ESMA, reportType='STATE:CONF')

        self.log.info('Incoming checks ESMA baseline reports')
        baseline = os.path.join(basePath, 'Incoming_NewNovated_ESMA.csv')
        self.reportingFns.compareReportingDetails(self.incoming, newId, venue=ESMA, baseline=baseline)

        self.log.info('Remaining checks report New-Allocated/Novated and New Novated ESMA')
        baseline = os.path.join(basePath, 'Outgoing_NewAlloc_Novated_ESMA.csv')
        self.reportingFns.compareReportingDetails(self.remaining, oldId, venue=ESMA, baseline=baseline)

        self.log.info('Remaining checks report New-Allocated/Novated and New Novated ESMA')
        baseline = os.path.join(basePath, 'Incoming_NewNovated_ESMA.csv')
        self.reportingFns.compareReportingDetails(self.remaining, newId, venue=ESMA, baseline=baseline)

    @gen_curried_tests(trade=getattr(TradeFiles, 'irs_swdml'))
    def test_ESMA_AmendErrorCorrection_PtyAAddJFSA(self, trade):
        """
        Test amendment (ErrorCorrection PtyA adds JFSA jurisdiction)LEs are set up to have JFSA but set to do not report
        """
        """Setup user le details"""
        self.log.info('setting up LE and PD')
        #self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA3_ESJF1', 'SRTBKLEB3_ESJF1'
        self.sender.bic = self.sender.defaultLE = self.les['senderLE_J']
        self.receiver.bic = self.receiver.defaultLE = self.les['receiverLE_J']
        self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()

        """New deal to released"""
        self.log.info('Submitting new direct deal to released')
        deal = CompleteDirectDeal(self.sender, self.receiver, trade)
        self.log.info('Trade Details: {0}'.format(deal))
        swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])

        self.log.info('Checking ESMA STATE:PTC Report')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=ESMA, reportType='STATE:PTC',
                                                        reportStatus='Sent')
        self.reportingFns.assertReports(self.sender, deal['dealId'], ['NTR'], reportType='STATE:PTC', venue=ESMA,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')

        self.log.info('Checking ESMA STATE:CONF Report')
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=ESMA, reportType='STATE:CONF',
                                                        reportStatus='Sent')
        self.reportingFns.assertReports(self.sender, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=ESMA,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')

        """Waiting for major 1 reports to go to completed"""
        self.log.info("Waiting for Major 1 reports to go to Completed")
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=ESMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=ESMA, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=ESMA, reportType='STATE:CONF')

        """amendment Error Correction """
        self.log.info('Performing an Amendment Error Correction - partyA adds reporting to JFSA')
        self.sender.pd = PrivateData(swJFSAReporting(swObligatoryReporting=True, swReportPTC='Yes if JFSA',
                                                     swReportCONF='Yes if JFSA')).toxml()
        deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], swdml,
                                 override={self.swAmendmentTypeXPath: 'ErrorCorrection'})
        self.log.info('Trade Details: {0}'.format(deal))

        """Check ESMA STATE:CONF Report Triggers"""
        self.log.info('Check ESMA STATE:CONF Report Triggers')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 2}
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=ESMA, reportType='STATE:CONF',
                                                        reportStatus='Sent')
        self.reportingFns.assertReports(self.sender, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:CONF',
                                        venue=ESMA, reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested')

        """Waiting for major 2 reports to go to completed"""
        self.log.info("Waiting for Major 2 reports to go to Completed")
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 2}
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=ESMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=ESMA, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=ESMA, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=JFSA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=JFSA, reportType='STATE:CONF')

        """Check for no JFSA STATE:CONF reports"""
        self.log.info('Check for no JFSA STATE:CONF reports')
        self.reportingFns.waitForReportInfoNotification(self.receiver, notifCrit, venue=JFSA, reportType='STATE:CONF',
                                                        reportStatus='Sent')
        self.reportingFns.assertReports(self.receiver, deal['dealId'], [], reportType='STATE:CONF', venue=JFSA,
                                        reportStatus='Requested')

        """mso xml baseline comparison"""
        self.log.info('Comparing MSOXML baselines for JFSA STATE:PTC')
        basePath = os.path.join('pyapi', 'MultiJ', 'test_ESMA_AmendErrorCorrection_PtyAAddJFSA')
        expected = os.path.join(basePath, 'ErrorCorr_JFSA_PTC.xml')
        actual = os.path.join(basePath, 'Actual_ErrorCorr_JFSA_PTC.xml')
        self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='JFSA', reportType='STATE:PTC', version=2)

        self.log.info('Comparing MSOXML baselines for ESMA STATE:CONF')
        expected = os.path.join(basePath, 'ErrorCorr_ESMA_CONF.xml')
        actual = os.path.join(basePath, 'Actual_ErrorCorr_ESMA_CONF.xml')
        self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='EMIR', reportType='STATE:CONF', version=2,
                                  onBehalfOf='partyA')

        """Check only reports are now sent from side B"""
        basePath = os.path.join('RATES', 'pyapi', 'MultiJ', 'test_ESMA_AmendErrorCorrection_PtyAAddJFSA')
        baseline = os.path.join(basePath, 'ErrorCorr_ESMAJFSA_ESMA.csv')
        self.reportingFns.compareReportingDetails(self.receiver, deal['dealId'], venue=ESMA, baseline=baseline)

        baseline = os.path.join(basePath, 'ErrorCorr_ESMAJFSA_JFSA.csv')
        self.reportingFns.compareReportingDetails(self.receiver, deal['dealId'], venue=JFSA, baseline=baseline)

    @gen_curried_tests(trade=getattr(TradeFiles, 'irs_swdml_42'))
    def test_ESMA_AmendErrorCorrection_AddCFTC(self, trade):
        """
        Test amendment (ErrorCorrection adds CFTC jurisdiction)
        """
        """Setup user le details"""
        self.log.info('setting up LE and PD')
        #self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA3_ESDF1', 'SRTBKLEB3_ESDF1'
        self.sender.bic = self.sender.defaultLE = self.les['senderLE_C']
        self.receiver.bic = self.receiver.defaultLE = self.les['receiverLE_C']
        self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()

        """New deal to released"""
        self.log.info('Submitting new direct deal to released')
        deal = CompleteDirectDeal(self.sender, self.receiver, trade)
        self.log.info('Trade Details: {0}'.format(deal))
        swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])

        self.log.info('Checking ESMA STATE:PTC Report Triggers')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=ESMA, reportType='STATE:PTC',
                                                        reportStatus='Sent')
        self.reportingFns.assertReports(self.sender, deal['dealId'], ['NTR'], reportType='STATE:PTC', venue=ESMA,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')

        self.log.info('Checking ESMA STATE:CONF Report')
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=ESMA, reportType='STATE:CONF',
                                                        reportStatus='Sent')
        self.reportingFns.assertReports(self.sender, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=ESMA,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')

        """Waiting for major 1 reports to go to completed"""
        self.log.info("Waiting for Major 1 reports to go to Completed")
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=ESMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=ESMA, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=ESMA, reportType='STATE:CONF')

        """amendment Error Correction """
        self.log.info('Performing an Amendment Error Correction - partyA adds reporting to DF')
        pdDFData = swDFReporting(swReportRT='Yes if RCP', swReportPET='Yes if RCP', swReportCONF='Yes if RCP',
                                 swReportLIFECYCLE='Yes if RCP', swRegulatoryReportable=True)
        for who in (self.sender, self.receiver):
            who.pd = PrivateData(pdDFData, swPriceFormingEvent=True).toxml()

        swdmlDF = swTradeEventReportingDetails(swReportingRegimeInformation(
            swUniqueTransactionId('101TESTSRT', uuid4().hex.upper()),
            swJurisdiction='DoddFrank', swReportingCounterpartyReference={'href': 'partyA'}))
        swdmlDF.swReportingRegimeInformation.swObligatoryReporting = True
        swdml = RemoveNode(swdml, '//swml:swTradeEventReportingDetails')
        swdml = ImportFragmentAfter(swdml, '//swml:swLongFormTrade', swdmlDF, namespace='swml')

        deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], swdml,
                                 override={self.swAmendmentTypeXPath: 'ErrorCorrection'})
        self.log.info('Trade Details: {0}'.format(deal))

        """Check ESMA STATE:CONF Report Triggers"""
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 2}
        for reportType in ['RT', 'PET', 'CONF']:
            self.log.info('Check DF {0} Report Triggers'.format(reportType))
            self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=DF, reportType=reportType,
                                                            reportStatus='Sent')
            self.reportingFns.assertReports(self.sender, deal['dealId'], ['NTR'], reportType=reportType, venue=DF,
                                            reportChecks={'MajorVersion': ['2']}, reportStatus='Requested')

        self.log.info('Check Sender ESMA STATE:CONF Report Triggers')
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=ESMA, reportType='STATE:CONF',
                                                        reportStatus='Sent')
        self.reportingFns.assertReports(self.sender, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:CONF',
                                        venue=ESMA, reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested')

        self.log.info('Check Receiver ESMA STATE:CONF Report Triggers')
        self.reportingFns.waitForReportInfoNotification(self.receiver, notifCrit, venue=ESMA, reportType='STATE:CONF',
                                                        reportStatus='Sent')
        self.reportingFns.assertReports(self.receiver, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:CONF',
                                        venue=ESMA, reportStatus='Requested')

        """Waiting for major 2 reports to go to completed"""
        self.log.info("Waiting for Major 2 reports to go to Completed")
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 2}
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=ESMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=ESMA, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=ESMA, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=DF, reportType='RT')
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=DF, reportType='PET')
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=DF, reportType='CONF')

        """mso xml baseline comparison"""
        self.log.info('Comparing MSOXML baselines for DF RT')
        basepath = os.path.join('pyapi', 'MultiJ', 'test_ESMA_AmendErrorCorrection_AddCFTC')

        for expected, reportType in [('ErrorCorr_RT.xml',   'RT'),
                                     ('ErrorCorr_PET.xml',  'PET'),
                                     ('ErrorCorr_CONF.xml', 'CONF')]:
            expected = os.path.join(basepath, expected)
            actual = expected + '.Actual.xml'
            self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='DF', reportType=reportType, version=2)

        self.log.info('Comparing MSOXML baselines for ESMA STATE:CONF')
        expected = os.path.join(basepath, 'ErrorCorr_ESMACONFPtyA.xml')
        actual = expected + '.Actual.xml'
        self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='EMIR', reportType='STATE:CONF', version=2,
                                  onBehalfOf='partyA')

        """Check only reports are now sent from side A"""
        self.log.info('Comparing report baselines')
        basepath = os.path.join('RATES', 'pyapi', 'MultiJ', 'test_ESMA_AmendErrorCorrection_AddCFTC')
        for venue, filename in [(ESMA, 'ErrorCorr_ESMACFTC_ESMA.csv'),
                                (DF,   'ErrorCorr_ESMACFTC_CFTC.csv')]:
            baseline = os.path.join(basepath, filename)
            self.reportingFns.compareReportingDetails(self.sender, deal['dealId'], venue=venue, baseline=baseline)

    @gen_curried_tests(trade=getattr(TradeFiles, 'irs_swdml_42'))
    def test_ESMA_AmendErrorCorrection_PtyAAddHKMAGTR(self, trade):
        """
        Test amendment (ErrorCorrection PtyA adds HKMA jurisdiction)LEs are set up to have HKMA but set to do not report
        """
        """Setup user le details"""
        self.log.info('setting up LE and PD')
        #self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA3_ESHK1', 'SRTBKLEB3_ESHK1'
        self.sender.bic = self.sender.defaultLE = self.les['senderLE_H']
        self.receiver.bic = self.receiver.defaultLE = self.les['receiverLE_H']
        self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()

        """New deal to released"""
        self.log.info('Submitting new direct deal to released')
        deal = CompleteDirectDeal(self.sender, self.receiver, trade)
        self.log.info('Trade Details: {0}'.format(deal))
        swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])

        self.log.info('Checking ESMA STATE:PTC Report Triggers')
        notifCrit = {'dealId': deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=ESMA, reportType='STATE:PTC',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.sender, deal['dealId'], ['NTR'], reportType='STATE:PTC', venue=ESMA,
                                            reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')

        self.log.info('Checking ESMA STATE:CONF Report Triggers')
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=ESMA, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.sender, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=ESMA,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')

        """Waiting for major 1 reports to go to completed"""
        self.log.info("Waiting for Major 1 reports to go to Completed")
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=ESMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=ESMA, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=ESMA, reportType='STATE:CONF')

        """amendment Error Correction """
        self.log.info('Performing an Amendment Error Correction - partyA adds reporting to HKMA')
        self.sender.pd = PrivateData(swHKMAReporting(swObligatoryReporting=True, swReportPTC='Yes if HKMA',
                                                     swReportCONF='Yes if HKMA')).toxml()

        deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], swdml,
                                 override={self.swAmendmentTypeXPath: 'ErrorCorrection'})
        self.log.info('Trade Details: {0}'.format(deal))

        """Check HKMA STATE:PTC and STATE:CONF CONF Report Triggers"""
        self.log.info("Check HKMA STATE:PTC and STATE:CONF CONF Report Triggers")
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 2}

        for reportType in ['STATE:PTC', 'STATE:CONF']:
            self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=HKMA, reportType=reportType,
                                                            reportStatus='Sent')

            self.reportingFns.assertReports(self.sender, deal['dealId'], ['NTR'], reportType=reportType, venue=HKMA,
                                            reportChecks={'MajorVersion': ['2']}, reportStatus='Requested')

        self.reportingFns.waitForReportInfoNotification(self.receiver, notifCrit, venue=HKMA, reportType='STATE:CONF',
                                                        reportStatus='Sent')

        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=ESMA, reportType='STATE:CONF',
                                                        reportStatus='Sent')
        self.reportingFns.assertReports(self.sender, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:CONF',
                                        venue=ESMA, reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested')

        self.log.info("Check ESMA STATE:CONF reports")
        self.reportingFns.waitForReportInfoNotification(self.receiver, notifCrit, venue=ESMA, reportType='STATE:CONF',
                                                        reportStatus='Sent')
        self.reportingFns.assertReports(self.receiver, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:CONF',
                                        venue=ESMA, reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested')

        """Waiting for major 2 reports to go to completed"""
        self.log.info("Waiting for Major 2 reports to go to Completed")
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 2}
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=ESMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=ESMA, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=ESMA, reportType='STATE:CONF')
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=HKMA, reportType='STATE:PTC')
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=HKMA, reportType='STATE:CONF')

        """mso xml baseline comparison"""
        self.log.info('Comparing MSOXML baselines for HKMA Reports')
        basepath = os.path.join('pyapi', 'MultiJ', 'test_ESMA_AmendErrorCorrection_PtyAAddHKMAGTR')

        for expected, reportType in [('ErrorCorr_HKMA_PTC.xml',  'STATE:PTC'),
                                     ('ErrorCorr_HKMA_CONF.xml', 'STATE:CONF')]:
            expected = os.path.join(basepath, expected)
            actual = expected + '.Actual.xml'
            self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='HKMA', reportType=reportType, version=2)

        self.log.info('Comparing MSOXML baselines for ESMA STATE:CONF')
        expected = os.path.join(basepath, 'ErrorCorr_ESMA_CONF.xml')
        actual = expected + '.Actual.xml'
        self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='EMIR', reportType='STATE:CONF', version=2,
                                  onBehalfOf='partyA')

        """Check only reports are now sent from side B"""
        self.log.info("Check only reports are now sent from side B")
        self.log.info('Comparing report baselines')
        basepath = os.path.join('RATES', 'pyapi', 'MultiJ', 'test_ESMA_AmendErrorCorrection_PtyAAddHKMAGTR')
        for venue, filename in [(ESMA, 'ErrorCorr_ESMAHKMA_ESMA.csv'),
                                (HKMA, 'ErrorCorr_ESMAHKMA_HKMA.csv')]:
            baseline = os.path.join(basepath, filename)
            self.reportingFns.compareReportingDetails(self.sender, deal['dealId'], venue=venue, baseline=baseline)

class MJ_Rates_1_CAN(AutoTestCase):
    doExecuteThisBit = False
    checkMSOErrors = False

    auto_community_id = 'MJ3'
    communityFile = os.path.join(os.environ['AUTOPYTHON_TEST_BASEPATH'], 'TestUserMappings', 'ExternalCommunity',
                                 'Reporting', 'MJ', 'MJ_Rates_1_Community_MJ3.xls')
    userMap = {'outgoing':         'p1da1',
               'sender':           'p1da2',
               'outgoingLE':       'p1le1',
               'outgoingLE2':      'p1le2',
               'senderLE_E':       'p1le3',
               'senderLE_J':       'p1le4',
               'senderLE_H':       'p1le5',
               'senderLE_C':       'p1le6',
               'remaining':        'p2da1',
               'receiver':         'p2da2',
               'remainingLE':      'p2le1',
               'remainingLE2':     'p2le2',
               'receiverLE_E':     'p2le3',
               'receiverLE_J':     'p2le4',
               'receiverLE_H':     'p2le5',
               'receiverLE_C':     'p2le6',
               'incoming':         'p3da1',
               'incomingLE':       'p3le1',
               'incomingLE2':      'p3le2'}

    permissionFiles = [os.path.join('Reporting', 'pyapi', 'MultiJ', 'MJ_Rates_1', 'MJ3_PartSetup.txt'),
                       os.path.join('Reporting', 'pyapi', 'MultiJ', 'MJ_Rates_1', 'MJ3_RepSetup.txt'),
                       os.path.join('Reporting', 'pyapi', 'MultiJ', 'MJ_Rates_1', 'MJ3_AmendEC_PartSetup_Rates.txt'),
                       os.path.join('Reporting', 'pyapi', 'MultiJ', 'MJ_Rates_1', 'MJ3_AmendEC_RepSetup_Rates.txt'),]

    permissionDelay = 30

    swAmendmentTypeXPath = '//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swAmendmentType'

    #TODO Remove namespaces from permission files once TSF-6556 is complete
    #namespaces = {'outgoingnamespace':  generateNamespace(les('outgoingLE'))}

    @gen_curried_tests(trade=getattr(TradeFiles, 'irs_swdml_42'))
    def test_MJ_ChildAllocNovate_DFCAN(self, trade):
        """
        Assertion error on submitting Novation
        TSF-6466 Case: Create a test which novates a child allocation trade which is multijurisdiction CFTC + another
        MWDEV-40578 MTM 10.3.3 Regression Error : MTM Allocation Flow : Novation trades are moving to 'Error' status.
        """
        """Setup user le details"""
        self.log.info('setting up LE and PD')
        self.outgoing.bic = self.outgoing.defaultLE = self.outgoingLE.LEBIC
        self.outgoing.secondLE = self.outgoingLE2.LEBIC
        self.remaining.bic = self.remaining.defaultLE = self.remainingLE.LEBIC
        self.remaining.secondLE = self.remainingLE2.LEBIC
        self.incoming.bic = self.incoming.defaultLE = self.incomingLE.LEBIC
        self.outgoing.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.remaining.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.incoming.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('outgoing')
        self.processFns.Login('remaining')
        self.processFns.Login('incoming')

        """New deal to released"""
        self.log.info('Submitting new direct deal to released')
        kwargs = {'allocations': [{'payerLE': self.outgoing.bic, 'receiverLE': self.remaining.secondLE},
                                  {'payerLE': self.outgoing.secondLE, 'receiverLE': self.remaining.secondLE}]}
        deal = CompleteDirectDeal(self.outgoing, self.remaining, trade, **kwargs)
        self.log.info('Deal Details: {0}'.format(deal))

        self.log.info('Check CAN UTI matches USI')
        swml = self.outgoing.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        print swml
        blockUSI = GetValue(swml, self.reportingFns.SW_USIDF + self.reportingFns.USIVALUE)
        self.assertEqual(GetValue(swml, self.reportingFns.SW_USICAN + self.reportingFns.USIVALUE), blockUSI)

        """get new allocation child 1 and child 2, novate child 1"""
        self.log.info('Get New-Allocation Child Trade Ids')
        criteria = {'contractState': 'New-Allocation',
                    'newStateStr': 'Released',
                    'swAllocatedParentTradeId': deal['dealId']}
        deal['outgoing'] = [self.outgoing.waitFor(criteria) for i in xrange(2)]
        childId1 = deal['outgoing'][0]['dealId']
        self.log.info('New Allocation deal is ' + str(childId1))

        self.log.info('Check CAN UTI matches USI')
        dvh = self.dealFns.GetLatestDVH(self.outgoing, childId1)
        swml = self.outgoing.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
        print swml
        priorUSI = GetValue(swml, self.reportingFns.SW_USIDF + self.reportingFns.USIVALUE)
        self.assertEqual(GetValue(swml, self.reportingFns.SW_USICAN + self.reportingFns.USIVALUE), priorUSI)

        swdml = self.outgoing.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, dvh)
        #get correct bics for the novation from the child allocation - party B is outgoing bic (payer on fixed)
        #FIXME: Not reliable. Look into better ways of getting party bics.
        self.outgoing.bic = GetValue(swdml, "//fpml:party[@id='partyB']/fpml:partyId")
        self.remaining.bic = GetValue(swdml, "//fpml:party[@id='partyA']/fpml:partyId")

        """Novate new allocation child 1"""
        self.log.info("Novate New-Allocation Child 1")
        feeLEs = [self.outgoing.bic, self.incoming.bic]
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
        novArgs = self.novationFns.fnArgsNovation(self.outgoing, submitOnly=False, addFee=True, feeXml=feeXml,
                                                  feeLEs=feeLEs, remainingAffirmWithChanges=False)
        novdeal = CompleteNovationDeal(self.outgoing, self.incoming, self.remaining, (deal['outgoing'][0]['dvh'], ''),
                                       **novArgs)
        self.log.info('Novation deal is: {0}'.format(novdeal))
        oldId, confId, newId = [novdeal[x]['dealId'] for x in ('olddeal', 'confirmation', 'newdeal')]

        """check for reports"""
        self.log.info('Check Reports')
        swmlnov = self.outgoing.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
        confdvh = novdeal['confirmation']['outgoing']
        swmlconf = self.outgoing.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, confdvh)

        self.log.info('Check USI and Block USI on reg reporting tab on novated trade for DF and CAN')
        self.assertEqual(GetValue(swmlnov, self.reportingFns.SW_USIDF + self.reportingFns.USIVALUE), priorUSI)
        self.assertEqual(GetValue(swmlnov, self.reportingFns.SW_USICAN + self.reportingFns.USIVALUE), priorUSI)
        self.assertEqual(GetValue(swmlnov, self.reportingFns.SW_BLOCKUSI + self.reportingFns.USIVALUE), blockUSI)
        self.assertEqual(GetValue(swmlnov, self.reportingFns.SW_BLOCKUTI_CN + self.reportingFns.USIVALUE), blockUSI)

        #Get fee usi (nov fee reg tab)
        feeUSI = GetValue(swmlconf, self.reportingFns.SW_USINOVFEE_DF + self.reportingFns.USIVALUE)

        newNovdvh = novdeal['newdeal']['incoming']
        swmlNewNov = self.incoming.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, newNovdvh)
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
        self.reportingFns.waitForReportInfoNotification(self.outgoing, notifCrit, venue=DF, reportType='STATE')

        #Check DF reports of the new-allocated/novated trade
        self.log.info('Check DF reports of the new-allocated/novated trade')
        self.reportingFns.assertReports(self.outgoing, oldId, ['NTR', 'NTR'], reportType='PET', venue=DF,
                                        reportChecks={'MajorVersion': ['1', '1']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(self.outgoing, oldId, ['NTR'], reportType='CONF', venue=DF,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(self.outgoing, oldId, ['NNF'], reportType='RT', venue=DF,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',
                                        facets=['NovFee'], checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(self.outgoing, oldId, ['NFN'], reportType='STATE', venue=DF,
                                        reportChecks={'MajorVersion': ['2']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)

        self.reportingFns.waitForReportInfoNotification(self.outgoing, notifCrit, venue=CAN, reportType='STATE:CONF',
                                                        reportStatus='Requested')

        #Check CAN reports of the new-allocated/novated trade
        self.log.info('Check CAN reports of the new-allocated/novated trade')
        self.reportingFns.assertReports(self.outgoing, oldId, ['NTR', 'NEX'], reportType='STATE:CONF', venue=CAN,
                                        reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)

        if self.doExecuteThisBit:
            self.log.info('Comparing DF report baselines')
            baseline = os.path.join('RATES', 'pyapi', 'MultiJ', 'test_ChildAllocNovate_DFESMA',
                                    'Outgoing_NewAlloc_Novated_DF.csv')
            self.reportingFns.compareReportingDetails(self.outgoing, oldId, venue=DF, baseline=baseline)

            self.log.info('Incoming checks report New-Novated DF')
            notifCrit = {'dealId': newId, 'majorVer': 1}
            self.reportingFns.waitForReportInfoNotification(self.incoming, notifCrit, venue=DF, reportType='CONF')

        #Check DF reports of the new-novated trade
        self.reportingFns.assertReports(self.incoming, confId, [], reportType='RT', venue=DF, reportStatus='Requested',
                                        facets=['NovFee'], checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(self.incoming, newId, ['NNT'], reportType='PET', venue=DF,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)
        self.reportingFns.assertReports(self.incoming, newId, ['NNT'], reportType='CONF', venue=DF,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)

        if self.doExecuteThisBit:
            self.log.info('Comparing DF report baselines')
            basePath = os.path.join('RATES', 'pyapi', 'MultiJ', 'test_ChildAllocNovate_DFESMA')
            baseline = os.path.join(basePath, 'Incoming_NewNovated_DF.csv')
            self.reportingFns.compareReportingDetails(self.incoming, newId, venue=DF, baseline=baseline)

            self.log.info('Remaining checks report New-Allocated/Novated DF')
            baseline = os.path.join(basePath, 'Remaining_NewAlloc_Novated_DF.csv')
            self.reportingFns.compareReportingDetails(self.remaining, oldId, venue=DF, baseline=baseline)

            self.log.info('Remaining checks report New Novated DF')
            baseline = os.path.join(basePath, 'Remaining_NewNovated_DF.csv')
            self.reportingFns.compareReportingDetails(self.remaining, newId, venue=DF, baseline=baseline)

            self.log.info('Outgoing checks report New-Allocated/Novated ESMA')
            #As ESMA takes a long time for reports - wait for the notification from the allocated and new-allocated trades
            notifCrit = {'dealId': childId1, 'majorVer': 1}  # New Allocated
            self.reportingFns.waitForReportInfoNotification(self.outgoing, notifCrit, venue=ESMA, reportType='STATE:CONF')

            notifCrit = {'dealId': deal['dealId'], 'majorVer': 1}  # Allocated
            self.reportingFns.waitForReportInfoNotification(self.outgoing, notifCrit, venue=ESMA, reportType='STATE:PTC')
            self.reportingFns.waitForReportInfoNotification(self.outgoing, notifCrit, venue=ESMA, reportType='STATE:CONF')

            notifCrit = {'dealId': oldId, 'majorVer': 2}  # Novated
            self.reportingFns.waitForReportInfoNotification(self.outgoing, notifCrit, venue=ESMA, reportType='STATE:CONF')
            self.reportingFns.waitForReportInfoNotification(self.outgoing, notifCrit, venue=ESMA, reportType='STATE:CONF')

            self.log.info('Outgoing checks ESMA baseline reports')
            basePath = os.path.join('RATES', 'pyapi', 'MultiJ', 'test_ChildAllocNovate_DFESMA')
            baseline = os.path.join(basePath, 'Outgoing_NewAlloc_Novated_ESMA.csv')
            self.reportingFns.compareReportingDetails(self.outgoing, oldId, venue=ESMA, baseline=baseline)

            self.log.info('Incoming checks ESMA STATE:PTC report for New-Novated')
            notifCrit = {'dealId': newId, 'majorVer': 1}
            self.reportingFns.waitForReportInfoNotification(self.incoming, notifCrit, venue=ESMA, reportType='STATE:PTC',
                                                            reportStatus='Requested')

        #Check CAN reports of the new-novated trade
        if self.doExecuteThisBit:
            self.reportingFns.assertReports(self.incoming, newId, ['NTR'], reportType='STATE:PTC', venue=CAN,
                                            reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',
                                            checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Incoming checks CAN STATE:CONF report for New-Novated')
        self.reportingFns.waitForReportInfoNotification(self.incoming, notifCrit, venue=CAN, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.incoming, newId, ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)

        if self.doExecuteThisBit:
            self.log.info('Waiting for ESMA STATE:CONF report to go to Completed')
            self.reportingFns.waitForReportInfoNotification(self.incoming, notifCrit, venue=ESMA, reportType='STATE:CONF')

            self.log.info('Incoming checks ESMA baseline reports')
            baseline = os.path.join(basePath, 'Incoming_NewNovated_ESMA.csv')
            self.reportingFns.compareReportingDetails(self.incoming, newId, venue=ESMA, baseline=baseline)

            self.log.info('Remaining checks report New-Allocated/Novated and New Novated ESMA')
            baseline = os.path.join(basePath, 'Outgoing_NewAlloc_Novated_ESMA.csv')
            self.reportingFns.compareReportingDetails(self.remaining, oldId, venue=ESMA, baseline=baseline)

            self.log.info('Remaining checks report New-Allocated/Novated and New Novated ESMA')
            baseline = os.path.join(basePath, 'Incoming_NewNovated_ESMA.csv')
            self.reportingFns.compareReportingDetails(self.remaining, newId, venue=ESMA, baseline=baseline)

        self.processFns.CloseProgram('outgoing')
        self.processFns.CloseProgram('remaining')
        self.processFns.CloseProgram('incoming')

    @gen_curried_tests(trade=getattr(TradeFiles, 'irs_swdml_42'))
    def test_CAN_AmendErrorCorrection_PtyAAddJFSA(self, trade):
        """
        Test amendment (ErrorCorrection PtyA adds JFSA jurisdiction)LEs are set up to have JFSA but set to do not report
        """
        """Setup user le details"""
        self.log.info('setting up LE and PD')
        self.sender.bic = self.sender.defaultLE = self.senderLE_J.LEBIC
        self.receiver.bic = self.receiver.defaultLE = self.receiverLE_J.LEBIC
        self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('sender')
        self.processFns.Login('receiver')

        """New deal to released"""
        self.log.info('Submitting new direct deal to released')
        deal = CompleteDirectDeal(self.sender, self.receiver, trade)
        self.log.info('Trade Details: {0}'.format(deal))
        swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])

        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        if self.doExecuteThisBit:
            self.log.info('Checking CAN STATE:PTC Report')
            self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=CAN, reportType='STATE:PTC',
                                                            reportStatus='Requested')
            self.reportingFns.assertReports(self.sender, deal['dealId'], ['NTR'], reportType='STATE:PTC', venue=CAN,
                                            reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',
                                            checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Checking CAN STATE:CONF Report')
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=CAN, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.sender, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)

        if self.doExecuteThisBit:
            """Waiting for major 1 reports to go to completed"""
            self.log.info("Waiting for Major 1 reports to go to Completed")
            notifCrit = {'dealId':   deal['dealId'],
                         'majorVer': 1}
            self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=CAN, reportType='STATE:PTC')
            self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=CAN, reportType='STATE:CONF')
            self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=CAN, reportType='STATE:CONF')

        """amendment Error Correction """
        self.log.info('Performing an Amendment Error Correction - partyA adds reporting to JFSA')
        self.sender.pd = PrivateData(swJFSAReporting(swObligatoryReporting=True, swReportPTC='Yes if JFSA',
                                                     swReportCONF='Yes if JFSA')).toxml()
        deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], swdml,
                                 override={self.swAmendmentTypeXPath: 'ErrorCorrection'})
        self.log.info('Trade Details: {0}'.format(deal))

        """Check CAN STATE:CONF Report Triggers"""
        self.log.info('Check CAN STATE:CONF Report Triggers')
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 2}
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=CAN, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.sender, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:CONF',
                                        venue=CAN, reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)

        if self.doExecuteThisBit:
            """Waiting for major 2 reports to go to completed"""
            self.log.info("Waiting for Major 2 reports to go to Completed")
            notifCrit = {'dealId':   deal['dealId'],
                         'majorVer': 2}
            self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=CAN, reportType='STATE:PTC')
            self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=CAN, reportType='STATE:CONF')
            self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=CAN, reportType='STATE:CONF')
            self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=JFSA, reportType='STATE:PTC')
            self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=JFSA, reportType='STATE:CONF')

        """Check for no JFSA STATE:CONF reports"""
        self.log.info('Check for no JFSA STATE:CONF reports')
        self.reportingFns.waitForReportInfoNotification(self.receiver, notifCrit, venue=JFSA, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver, deal['dealId'], [], reportType='STATE:CONF', venue=JFSA,
                                        reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)

        if self.doExecuteThisBit:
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
            self.reportingFns.compareReportingDetails(self.receiver, deal['dealId'], venue=CAN, baseline=baseline)

            baseline = os.path.join(basePath, 'ErrorCorr_CANJFSA_JFSA.csv')
            self.reportingFns.compareReportingDetails(self.receiver, deal['dealId'], venue=JFSA, baseline=baseline)

        self.processFns.CloseProgram('sender')
        self.processFns.CloseProgram('receiver')

    @gen_curried_tests(trade=getattr(TradeFiles, 'irs_swdml_42'))
    def test_CAN_AmendErrorCorrection_AddCFTC(self, trade):
        """
        Test amendment (ErrorCorrection adds CFTC jurisdiction)
        """
        """Setup user le details"""
        self.log.info('setting up LE and PD')
        self.sender.bic = self.sender.defaultLE = self.senderLE_C.LEBIC
        self.receiver.bic = self.receiver.defaultLE = self.receiverLE_C.LEBIC
        self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('sender')
        self.processFns.Login('receiver')

        """New deal to released"""
        self.log.info('Submitting new direct deal to released')
        deal = CompleteDirectDeal(self.sender, self.receiver, trade)
        self.log.info('Trade Details: {0}'.format(deal))
        swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])

        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 1}
        if self.doExecuteThisBit:
            self.log.info('Checking CAN STATE:PTC Report Triggers')
            self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=CAN, reportType='STATE:PTC',
                                                            reportStatus='Requested')
            self.reportingFns.assertReports(self.sender, deal['dealId'], ['NTR'], reportType='STATE:PTC', venue=CAN,
                                            reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')

        self.log.info('Checking CAN STATE:CONF Report')
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=CAN, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.sender, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)

        if self.doExecuteThisBit:
            """Waiting for major 1 reports to go to completed"""
            self.log.info("Waiting for Major 1 reports to go to Completed")
            notifCrit = {'dealId':   deal['dealId'],
                         'majorVer': 1}
            self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=CAN, reportType='STATE:PTC')
            self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=CAN, reportType='STATE:CONF')
            self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=CAN, reportType='STATE:CONF')

        """amendment Error Correction """
        self.log.info('Performing an Amendment Error Correction - partyA adds reporting to DF')
        pdDFData = swDFReporting(swReportRT='Yes if RCP', swReportPET='Yes if RCP', swReportCONF='Yes if RCP',
                                 swReportLIFECYCLE='Yes if RCP', swRegulatoryReportable=True)
        for who in (self.sender, self.receiver):
            who.pd = PrivateData(pdDFData, swPriceFormingEvent=True).toxml()

        swdmlDF = swTradeEventReportingDetails(swReportingRegimeInformation(
            swUniqueTransactionId('101TESTSRT', uuid4().hex.upper()),
            swJurisdiction='DoddFrank', swReportingCounterpartyReference={'href': 'partyA'}))
        swdmlDF.swReportingRegimeInformation.swObligatoryReporting = True
        swdml = RemoveNode(swdml, '//swml:swTradeEventReportingDetails')
        swdml = ImportFragmentAfter(swdml, '//swml:swLongFormTrade', swdmlDF, namespace='swml')

        deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], swdml,
                                 override={self.swAmendmentTypeXPath: 'ErrorCorrection'})
        self.log.info('Trade Details: {0}'.format(deal))

        """Check CAN STATE:CONF Report Triggers"""
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 2}
        for reportType in ['RT', 'PET', 'CONF']:
            self.log.info('Check DF {0} Report Triggers'.format(reportType))
            self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=DF, reportType=reportType,
                                                            reportStatus='Requested')
            self.reportingFns.assertReports(self.sender, deal['dealId'], ['NTR'], reportType=reportType, venue=DF,
                                            reportChecks={'MajorVersion': ['2']}, reportStatus='Requested',
                                            checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Check Sender CAN STATE:CONF Report Triggers')
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=CAN, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.sender, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:CONF',
                                        venue=CAN, reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Check Receiver CAN STATE:CONF Report Triggers')
        self.reportingFns.waitForReportInfoNotification(self.receiver, notifCrit, venue=CAN, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:CONF',
                                        venue=CAN, reportStatus='Requested', checkMSOForErrors=self.checkMSOErrors)

        if self.doExecuteThisBit:
            """Waiting for major 2 reports to go to completed"""
            self.log.info("Waiting for Major 2 reports to go to Completed")
            notifCrit = {'dealId':   deal['dealId'],
                         'majorVer': 2}
            self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=ESMA, reportType='STATE:PTC')
            self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=ESMA, reportType='STATE:CONF')
            self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=ESMA, reportType='STATE:CONF')
            self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=DF, reportType='RT')
            self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=DF, reportType='PET')
            self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=DF, reportType='CONF')

            """mso xml baseline comparison"""
            self.log.info('Comparing MSOXML baselines for DF RT')
            basepath = os.path.join('pyapi', 'MultiJ', 'test_ESMA_AmendErrorCorrection_AddCFTC')

            for expected, reportType in [('ErrorCorr_RT.xml',   'RT'),
                                         ('ErrorCorr_PET.xml',  'PET'),
                                         ('ErrorCorr_CONF.xml', 'CONF')]:
                expected = os.path.join(basepath, expected)
                actual = expected + '.Actual.xml'
                self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='DF', reportType=reportType, version=2)

            self.log.info('Comparing MSOXML baselines for ESMA STATE:CONF')
            expected = os.path.join(basepath, 'ErrorCorr_ESMACONFPtyA.xml')
            actual = expected + '.Actual.xml'
            self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='EMIR', reportType='STATE:CONF', version=2,
                                      onBehalfOf='partyA')

            """Check only reports are now sent from side A"""
            self.log.info('Comparing report baselines')
            basepath = os.path.join('RATES', 'pyapi', 'MultiJ', 'test_ESMA_AmendErrorCorrection_AddCFTC')
            for venue, filename in [(ESMA, 'ErrorCorr_ESMACFTC_ESMA.csv'),
                                    (DF,   'ErrorCorr_ESMACFTC_CFTC.csv')]:
                baseline = os.path.join(basepath, filename)
                self.reportingFns.compareReportingDetails(self.sender, deal['dealId'], venue=venue, baseline=baseline)

        self.processFns.CloseProgram('sender')
        self.processFns.CloseProgram('receiver')

    @gen_curried_tests(trade=getattr(TradeFiles, 'irs_swdml_42'))
    def test_CAN_AmendErrorCorrection_PtyAAddHKMAGTR(self, trade):
        """
        Test amendment (ErrorCorrection PtyA adds HKMA jurisdiction)LEs are set up to have HKMA but set to do not report
        """
        """Setup user le details"""
        self.log.info('setting up LE and PD')
        self.sender.bic = self.sender.defaultLE = self.senderLE_H.LEBIC
        self.receiver.bic = self.receiver.defaultLE = self.receiverLE_H.LEBIC
        self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()

        self.processFns.Login('sender')
        self.processFns.Login('receiver')

        """New deal to released"""
        self.log.info('Submitting new direct deal to released')
        deal = CompleteDirectDeal(self.sender, self.receiver, trade)
        self.log.info('Trade Details: {0}'.format(deal))
        swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])

        notifCrit = {'dealId': deal['dealId'],
                     'majorVer': 1}
        if self.doExecuteThisBit:
            self.log.info('Checking CAN STATE:PTC Report Triggers')
            self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=CAN, reportType='STATE:PTC',
                                                            reportStatus='Requested')
            self.reportingFns.assertReports(self.sender, deal['dealId'], ['NTR'], reportType='STATE:PTC', venue=CAN,
                                                reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',
                                                checkMSOForErrors=self.checkMSOErrors)

        self.log.info('Checking CAN STATE:CONF Report Triggers')
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=CAN, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.sender, deal['dealId'], ['NTR'], reportType='STATE:CONF', venue=CAN,
                                        reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)

        if self.doExecuteThisBit:
            """Waiting for major 1 reports to go to completed"""
            self.log.info("Waiting for Major 1 reports to go to Completed")
            notifCrit = {'dealId':   deal['dealId'],
                         'majorVer': 1}
            self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=CAN, reportType='STATE:PTC')
            self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=CAN, reportType='STATE:CONF')
            self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=CAN, reportType='STATE:CONF')

        """amendment Error Correction """
        self.log.info('Performing an Amendment Error Correction - partyA adds reporting to HKMA')
        self.sender.pd = PrivateData(swHKMAReporting(swObligatoryReporting=True, swReportPTC='Yes if HKMA',
                                                     swReportCONF='Yes if HKMA')).toxml()

        deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], swdml,
                                 override={self.swAmendmentTypeXPath: 'ErrorCorrection'})
        self.log.info('Trade Details: {0}'.format(deal))

        """Check HKMA STATE:PTC and STATE:CONF CONF Report Triggers"""
        self.log.info("Check HKMA STATE:PTC and STATE:CONF CONF Report Triggers")
        notifCrit = {'dealId':   deal['dealId'],
                     'majorVer': 2}

        for reportType in ['STATE:PTC', 'STATE:CONF']:
            self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=HKMA, reportType=reportType,
                                                            reportStatus='Requested')

            self.reportingFns.assertReports(self.sender, deal['dealId'], ['NTR'], reportType=reportType, venue=HKMA,
                                            reportChecks={'MajorVersion': ['2']}, reportStatus='Requested',
                                            checkMSOForErrors=self.checkMSOErrors)

        self.reportingFns.waitForReportInfoNotification(self.receiver, notifCrit, venue=HKMA, reportType='STATE:CONF',
                                                        reportStatus='Requested')

        self.log.info("Check sender CAN STATE:CONF reports")
        self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=CAN, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.sender, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:CONF',
                                        venue=CAN, reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)

        self.log.info("Check receiver CAN STATE:CONF reports")
        self.reportingFns.waitForReportInfoNotification(self.receiver, notifCrit, venue=CAN, reportType='STATE:CONF',
                                                        reportStatus='Requested')
        self.reportingFns.assertReports(self.receiver, deal['dealId'], ['NTR', 'NTR'], reportType='STATE:CONF',
                                        venue=CAN, reportChecks={'MajorVersion': ['1', '2']}, reportStatus='Requested',
                                        checkMSOForErrors=self.checkMSOErrors)

        if self.doExecuteThisBit:
            """Waiting for major 2 reports to go to completed"""
            self.log.info("Waiting for Major 2 reports to go to Completed")
            notifCrit = {'dealId':   deal['dealId'],
                         'majorVer': 2}
            self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=CAN, reportType='STATE:PTC')
            self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=CAN, reportType='STATE:CONF')
            self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=CAN, reportType='STATE:CONF')
            self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=HKMA, reportType='STATE:PTC')
            self.reportingFns.waitForReportInfoNotification(self.sender, notifCrit, venue=HKMA, reportType='STATE:CONF')

            """mso xml baseline comparison"""
            self.log.info('Comparing MSOXML baselines for HKMA Reports')
            basepath = os.path.join('pyapi', 'MultiJ', 'test_ESMA_AmendErrorCorrection_PtyAAddHKMAGTR')

            for expected, reportType in [('ErrorCorr_HKMA_PTC.xml',  'STATE:PTC'),
                                         ('ErrorCorr_HKMA_CONF.xml', 'STATE:CONF')]:
                expected = os.path.join(basepath, expected)
                actual = expected + '.Actual.xml'
                self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='HKMA', reportType=reportType, version=2)

            self.log.info('Comparing MSOXML baselines for ESMA STATE:CONF')
            expected = os.path.join(basepath, 'ErrorCorr_ESMA_CONF.xml')
            actual = expected + '.Actual.xml'
            self.msoFns.compareMSOXML(deal['dealId'], expected, actual, regime='EMIR', reportType='STATE:CONF', version=2,
                                      onBehalfOf='partyA')

            """Check only reports are now sent from side B"""
            self.log.info("Check only reports are now sent from side B")
            self.log.info('Comparing report baselines')
            basepath = os.path.join('RATES', 'pyapi', 'MultiJ', 'test_ESMA_AmendErrorCorrection_PtyAAddHKMAGTR')
            for venue, filename in [(ESMA, 'ErrorCorr_ESMAHKMA_ESMA.csv'),
                                    (HKMA, 'ErrorCorr_ESMAHKMA_HKMA.csv')]:
                baseline = os.path.join(basepath, filename)
                self.reportingFns.compareReportingDetails(self.sender, deal['dealId'], venue=venue, baseline=baseline)

        self.processFns.CloseProgram('sender')
        self.processFns.CloseProgram('receiver')

if __name__ == "__main__":
    runAutoTest()
