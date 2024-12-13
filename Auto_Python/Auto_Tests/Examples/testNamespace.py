__author__ = 'rachel.beth'

from auto_testbase import AutoTestCase, runAutoTest, ESMA, DF, payment
from auto_tradedata import TradeFiles
from pyapi.swxml import ImportFragmentAfter, RemoveNode
from pyapi.mwxml.mwPrivateData import PrivateData
from pyapi.deal import CompleteDirectDeal, CompleteAmendment
from pyapi.mwxml.mwsharedxml import swDFReporting, swUniqueTransactionId
from pyapi.mwxml.mwswTradeEventReportingDetails import swTradeEventReportingDetails, swReportingRegimeInformation
from test_common import gen_curried_tests
from uuid import uuid4
import swig_pyapi
import os


class Test_GenerateNamespace(AutoTestCase):
    auto_community_id = 'MJ1'
    users = {'sender':           'bankAdapi2_1',
             'receiver':         'bankBdapi2_1'}
    les = {'outgoingLE':         'BKLEA1_1',
           'remainingLE':        'BKLEB1_1',
           'senderLE_C':         'BKLEA2_4',
           'receiverLE_C':       'BKLEB2_4',}

    permissionFiles = [os.path.join('Reporting', 'pyapi', 'MultiJ', 'MJ_Rates_1', 'CFTCESMA_PartSetup.txt'),
                       os.path.join('Reporting', 'pyapi', 'MultiJ', 'MJ_Rates_1', 'CFTCESMA_RepSetup.txt'),
                       os.path.join('Reporting', 'pyapi', 'MultiJ', 'MJ_Rates_1', 'AmendEC_PartSetup.txt'),
                       os.path.join('Reporting', 'pyapi', 'MultiJ', 'MJ_Rates_1', 'AmendEC_RepSetup.txt')]
    permissionDelay = 30

    swAmendmentTypeXPath = '//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swAmendmentType'

    @gen_curried_tests(trade=getattr(TradeFiles, 'irs_swdml_42'))
    def test_GenerateNamespace(self, trade):
        """
        Test amendment (ErrorCorrection adds CFTC jurisdiction)
        Based on test_ESMA_AmendErrorCorrection_AddCFTC
        Used to show namespace generation
        """
        """Setup user le details"""
        self.log.info('setting up LE and PD')
        self.sender.bic = self.sender.defaultLE = self.les['senderLE_C']
        self.receiver.bic = self.receiver.defaultLE = self.les['receiverLE_C']
        self.sender.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.receiver.pd = PrivateData(swTradingBookId='Book1').toxml()
        self.sender.namespace = self.reportingFns.generateNamespace(self.sender.bic)
        self.receiver.namespace = self.reportingFns.generateNamespace(self.receiver.bic)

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
            swUniqueTransactionId(self.sender.namespace, uuid4().hex.upper()),
            swJurisdiction='DoddFrank', swReportingCounterpartyReference={'href': 'partyA'}))
        swdmlDF.swReportingRegimeInformation.swObligatoryReporting = True
        swdml = RemoveNode(swdml, '//swml:swTradeEventReportingDetails')
        swdml = ImportFragmentAfter(swdml, '//swml:swLongFormTrade', swdmlDF, namespace='swml')

        deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], swdml,
                                 override={self.swAmendmentTypeXPath: 'ErrorCorrection'})
        self.log.info('Trade Details: {0}'.format(deal))

if __name__ == "__main__":
    runAutoTest()