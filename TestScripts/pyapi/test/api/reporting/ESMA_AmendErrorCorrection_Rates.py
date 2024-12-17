__author__ = 'rachel.beth'

import sys
sys.path.append('C:\\pycom\\py_srcroot\\pyapi\\test\\api\\reporting')
from mso_get_xml import *
from auto_reporting_base import *
from Trades import *
from pyapi.util import *
from pyapi.deal import CompleteDirectDeal, CompleteAmendment
from pyapi.swxml import *
from pyapi.mwxml.mwSinkUpdate import *

extendedDetails = '//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/swAmendmentType'
xpath_DF = '//fpml:SWDML/fpml:swTradeEventReportingDetails/fpml:swReportingRegimeInformation[fpml:swJurisdiction="DoddFrank"]/fpml:'

class ESMA_ErrorCorrecRates(AutoReportingBase):


    xmlExceptions = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\XMLCompare\MSOXMLCompare_XPathExceptions.txt')
    envName = os.environ.get('SW_UNIT_TEST_DB')
    mso = mso_get_xml(envName)

    sPartyA = "' AND rrld.detail_data.extract('//*:onBehalfOf/*:partyReference/@href') like 'partyA"
    sRegimePartyA = 'EMIR' + sPartyA

    sTransactionModeCancel = "' AND rr.transaction_mode='Cancel"
    sRegimeAModeCancel = 'EMIR' + sTransactionModeCancel + sPartyA


    users = { 'sender'          : 'SRTbankAdapi3_ES1',
              'receiver'        : 'SRTbankBdapi3_ES1'}

    trades = TradeFiles.irs_swdml


    permissionFiles =[os.path.join(MARKITWIRE_QTP_PATH,
                                   r'TestPermissions\Reporting\pyapi\ESMA\ESMA_PartSetup_Rates_AmendErrorCorrection.txt'),
                      os.path.join(MARKITWIRE_QTP_PATH,
                                   r'TestPermissions\Reporting\pyapi\ESMA\ESMA_RepSetup_Rates_AmendErrorCorrection.txt'),
                      os.path.join(MARKITWIRE_QTP_PATH,
                                   r'TestPermissions\Reporting\pyapi\JFSA\JFSA_RepSetup_Rates_DoNotReport.txt'),
                      os.path.join(MARKITWIRE_QTP_PATH,
                                   r'TestPermissions\Reporting\pyapi\CFTC\CFTC_RepSetupDoNotReport_Rates.txt'),
                      os.path.join(MARKITWIRE_QTP_PATH,
                                    r'TestPermissions\Reporting\pyapi\HKMA\HKMAGTR_RepSetup_Rates_DoNotReport.txt')]

    permissionDelay = 20


    @gen_curried_tests(trade=trades)
    def test_ESMA_AmendErrorCorrection_UTIChange(self, trade):
        """Test amendment (ErrorCorrection UTI Change)"""
        try:
            """Setup reporting"""
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA3_ES1', 'SRTBKLEB3_ES1'
            self.sender.bic, self.receiver.bic = self.sender.defaultLE, self.receiver.defaultLE
            self.sender.pd = self.receiver.pd = '<PrivateData/>'
            ecgenerateUTI = uuid4().hex.upper()

            """New deal to released"""
            deal = CompleteDirectDeal(self.sender, self.receiver, trade)

            deal['sender'] = self.sender.waitFor({'dealId':deal['dealId'], 'contractState': 'New',
                                                          'newStateStr': 'Released'})['dvh']
            deal['receiver'] = self.receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'New',
                                                          'newStateStr': 'Released'})['dvh']

            swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])


            notifCrit = {'dealId': deal['dealId'],
                         'majorVer': 1}

            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:PTC', reportStatus='Requested')
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Requested')

            self.assertESMAReports(self.sender, deal['dealId'], ['NTR'], 'STATE:PTC', reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')
            self.assertESMAReports(self.sender, deal['dealId'], ['NTR'], 'STATE:CONF', reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')


            """amendment Error Correction """


            values = { '//fpml:swTradeEventReportingDetails//fpml:swReportingRegimeInformation//fpml:swUniqueTransactionId//fpml:swTradeId': ecgenerateUTI,
                       extendedDetails : 'ErrorCorrection' }

            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'],swdml,override=values)


            notifCrit2 = {'dealId': deal['dealId'],
                         'majorVer': 2}

            self.waitForReportInfoNotification(self.sender, notifCrit2, (ESMA), 'STATE:PTC', reportStatus='Sent')
            self.waitForReportInfoNotification(self.sender, notifCrit2, (ESMA), 'STATE:CONF', reportStatus='Sent')

            self.assertESMAReports(self.sender, deal['dealId'], ['NTR','CTR','NTR'], 'STATE:PTC', reportChecks={'MajorVersion': ['1','1','2']}, reportStatus='Requested',showReports=True)
            self.assertESMAReports(self.sender, deal['dealId'], ['NTR','CTR','NTR'], 'STATE:CONF', reportChecks={'MajorVersion': ['1','1','2']}, reportStatus='Requested',showReports=True)
            self.assertESMAReports(self.receiver, deal['dealId'], [], 'STATE:PTC', reportStatus='Requested')
            self.assertESMAReports(self.receiver, deal['dealId'], ['NTR','CTR','NTR'], 'STATE:CONF', reportChecks={'MajorVersion': ['1','1','2']}, reportStatus='Requested',showReports=True)


            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:PTC', reportStatus='Completed')
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Completed')
            self.waitForReportInfoNotification(self.sender, notifCrit2, (ESMA), 'STATE:PTC', reportStatus='Completed')
            self.waitForReportInfoNotification(self.sender, notifCrit2, (ESMA), 'STATE:CONF', reportStatus='Completed')

            """mso check baselines"""


            'Check cancelled CONF Party A'

            expected = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\test_ESMA_AmendErrorCorrection_UTIChange\CONF_Cancel.xml')

            actual = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\test_ESMA_AmendErrorCorrection_UTIChange\ACTUALCONF_Cancel.xml')


            self.assertEqual(self.mso.CompareMSOXML(deal['dealId'],1,'Generated',expected,actual,
                                                    self.xmlExceptions,'STATE:CONF',self.sRegimeAModeCancel), 0)

            'Check ErrorCorrection PTC Party A'

            expected = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\test_ESMA_AmendErrorCorrection_UTIChange\PTC_ErrCorr.xml')

            actual = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\test_ESMA_AmendErrorCorrection_UTIChange\ACTUALPTC_ErrCorr.xml')

            self.assertEqual(self.mso.CompareMSOXML(deal['dealId'],2,'Generated',expected,actual,
                                                    self.xmlExceptions,'STATE:PTC',self.sRegimePartyA), 0)

            'Check cancelled PTC'

            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:PTC', reportStatus='Completed',transMode='Cancel')

            expected = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\test_ESMA_AmendErrorCorrection_UTIChange\PTC_Cancel.xml')

            actual = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\test_ESMA_AmendErrorCorrection_UTIChange\ACTUALPTC_Cancel.xml')

            self.assertEqual(self.mso.CompareMSOXML(deal['dealId'],1,'Generated',expected,actual,
                                                    self.xmlExceptions,'STATE:PTC',self.sRegimeAModeCancel), 0)

            'Check cancelled CONF Party A'

            expected = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\test_ESMA_AmendErrorCorrection_UTIChange\CONF_ErrCorr.xml')

            actual = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\test_ESMA_AmendErrorCorrection_UTIChange\ACTUALCONF_ErrCorr.xml')

            self.assertEqual(self.mso.CompareMSOXML(deal['dealId'],2,'Generated',expected,actual,
                                                    self.xmlExceptions,'STATE:CONF',self.sRegimePartyA), 0)

            """baseline comparisons"""

            kwargs = {'venues': [ESMA]}
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH,
                                                    r'RATES\pyapi\test_ESMA_AmendErrorCorrection_UTIChange\UTIChangeErrorCorrection.csv')})
            self.compareESMAReportingDetails(self.sender, deal['dealId'], **kwargs)


        except RepCompException, e:
            print 'RepCompException: %s' % str(e)
            pass
        finally:
            self.outputRepCompFailures()


    @gen_curried_tests(trade=trades)
    def test_ESMA_AmendErrorCorrection_PtyADoNotReport(self, trade):
        """Test amendment (ErrorCorrection Party A changes reportPTC and reportCONF to Do Not Report)"""

        try:
            """Setup reporting"""
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA3_ES1', 'SRTBKLEB3_ES1'
            self.sender.bic, self.receiver.bic = self.sender.defaultLE, self.receiver.defaultLE
            self.sender.pd = self.receiver.pd = '<PrivateData/>'

            """New deal to released"""
            deal = CompleteDirectDeal(self.sender, self.receiver, trade)

            deal['sender'] = self.sender.waitFor({'dealId':deal['dealId'], 'contractState': 'New',
                                                          'newStateStr': 'Released'})['dvh']
            deal['receiver'] = self.receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'New',
                                                          'newStateStr': 'Released'})['dvh']

            swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])

            notifCrit = {'dealId': deal['dealId'],
                         'majorVer': 1}

            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:PTC', reportStatus='Sent')
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Sent')

            self.assertESMAReports(self.sender, deal['dealId'], ['NTR'], 'STATE:PTC', reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')
            self.assertESMAReports(self.sender, deal['dealId'], ['NTR'], 'STATE:CONF', reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')


            """amendment Error Correction """
            values = {extendedDetails : 'ErrorCorrection' }

            self.sender.pd = PrivateData(swESMAReporting(swReportPTC='Do Not Report',swReportCONF='Do Not Report')).toxml()

            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'],swdml,override=values)
            swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])

            print deal

            notifCrit = {'dealId': deal['dealId'],
                         'majorVer': 2}
            self.waitForReportInfoNotification(self.receiver, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Sent')
            self.assertESMAReports(self.receiver, deal['dealId'], ['NTR','NTR'], 'STATE:CONF', reportChecks={'MajorVersion': ['1','2']}, reportStatus='Requested',showReports=True)

            self.assertESMAReports(self.sender, deal['dealId'], ['NTR'], 'STATE:CONF', reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',showReports=True)

            """mso xml baseline comparison"""


            expected = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\test_ESMA_AmendErrorCorrection_PtyADoNotReport\ESMA_CONF.xml')

            actual = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\test_ESMA_AmendErrorCorrection_PtyADoNotReport\ESMA_CONF_ACTUAL.xml')

            self.assertEqual(self.mso.CompareMSOXML(deal['dealId'],2,'Generated',expected,actual,
                                                    self.xmlExceptions,'STATE:CONF','EMIR'), 0)

            """Check only reports are now sent from side B"""

            self.waitForReportInfoNotification(self.receiver, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Completed')

            kwargs = {'venues': [ESMA]}
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH,
                                                    r'RATES\pyapi\test_ESMA_AmendErrorCorrection_PtyADoNotReport\ErrorCorrec_OnlyPtyBReports.csv')})
            self.compareESMAReportingDetails(self.receiver, deal['dealId'], **kwargs)


        except RepCompException, e:
            print 'RepCompException: %s' % str(e)
            pass
        finally:
            self.outputRepCompFailures()

    @gen_curried_tests(trade=trades)
    def test_ESMA_AmendErrorCorrection_PtyAAddJFSA(self, trade):
        """Test amendment (ErrorCorrection PtyA adds JFSA jurisdiction)LEs are set up to have JFSA but set to do not report"""

        try:
            """Setup reporting"""
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA3_ESJF1', 'SRTBKLEB3_ESJF1'
            self.sender.bic, self.receiver.bic = self.sender.defaultLE, self.receiver.defaultLE
            self.sender.pd = self.receiver.pd = '<PrivateData/>'


            """New deal to released"""
            deal = CompleteDirectDeal(self.sender, self.receiver, trade)

            deal['sender'] = self.sender.waitFor({'dealId':deal['dealId'], 'contractState': 'New',
                                                          'newStateStr': 'Released'})['dvh']
            deal['receiver'] = self.receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'New',
                                                          'newStateStr': 'Released'})['dvh']

            swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])

            notifCrit = {'dealId': deal['dealId'],
                         'majorVer': 1}

            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:PTC', reportStatus='Sent')
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Sent')

            self.assertESMAReports(self.sender, deal['dealId'], ['NTR'], 'STATE:PTC', reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')
            self.assertESMAReports(self.sender, deal['dealId'], ['NTR'], 'STATE:CONF', reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')

            """amendment Error Correction """
            values = {extendedDetails : 'ErrorCorrection' }

            '''Party A adds reporting to JFSA'''
            self.sender.pd = PrivateData(swJFSAReporting(swObligatoryReporting=True,swReportPTC='Yes if JFSA',swReportCONF='Yes if JFSA')).toxml()

            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'],swdml,override=values)

            print deal

            """mso xml baseline comparison"""
            notifCrit = {'dealId': deal['dealId'],
                         'majorVer': 2}
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Sent')
            self.assertESMAReports(self.sender, deal['dealId'], ['NTR','NTR'], 'STATE:CONF', reportChecks={'MajorVersion': ['1','2']}, reportStatus='Requested')

            self.waitForReportInfoNotification(self.receiver, notifCrit, (JFSA), 'STATE:CONF', reportStatus='Sent')
            self.assertESMAReports(self.receiver, deal['dealId'], [], 'STATE:CONF', reportStatus='Requested')

            'JFSA'
            expected = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\MultiJ\test_ESMA_AmendErrorCorrection_PtyAAddJFSA'
                                                         r'\ErrorCorr_JFSA_PTC.xml')

            actual = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\MultiJ\test_ESMA_AmendErrorCorrection_PtyAAddJFSA'
                                                       r'\ACTErrorCorr_JFSA_PTC.xml')

            self.assertEqual(self.mso.CompareMSOXML(deal['dealId'],2,'Generated',expected,actual,
                                                    self.xmlExceptions,'STATE:PTC','JFSA'), 0)

            'ESMA'
            expected = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\MultiJ\test_ESMA_AmendErrorCorrection_PtyAAddJFSA'
                                                         r'\ErrorCorr_ESMA_CONF.xml')

            actual = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\MultiJ\test_ESMA_AmendErrorCorrection_PtyAAddJFSA'
                                                       r'\ACTErrorCorr_ESMA_CONF.xml')

            self.assertEqual(self.mso.CompareMSOXML(deal['dealId'],2,'Generated',expected,actual,
                                                    self.xmlExceptions,'STATE:CONF','EMIR'), 0)


            """Check only reports are now sent from side B"""

            self.delayForReports(120)

            self.waitForReportInfoNotification(self.receiver, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Completed')
            self.waitForReportInfoNotification(self.receiver, notifCrit, (JFSA), 'STATE:CONF', reportStatus='Completed')


            kwargs = ({'baseline': os.path.join(REP_BASELINE_FILES_PATH,
                                                    r'RATES\pyapi\MultiJ\test_ESMA_AmendErrorCorrection_PtyAAddJFSA'
                                                    r'\ErrorCorr_ESMAJFSA_ESMA.csv')})
            self.compareESMAReportingDetails(self.receiver, deal['dealId'], **kwargs)

            kwargs = ({'baseline': os.path.join(REP_BASELINE_FILES_PATH,
                                                    r'RATES\pyapi\MultiJ\test_ESMA_AmendErrorCorrection_PtyAAddJFSA'
                                                    r'\ErrorCorr_ESMAJFSA_JFSA.csv')})
            self.compareJFSAReportingDetails(self.receiver, deal['dealId'], **kwargs)

        except RepCompException, e:
            print 'RepCompException: %s' % str(e)
            pass
        finally:
            self.outputRepCompFailures()

    @gen_curried_tests(trade=trades)
    def test_ESMA_AmendErrorCorrection_AddCFTC(self, trade):
        """Test amendment (ErrorCorrection adds CFTC jurisdiction)"""

        try:
            """Setup reporting"""
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA3_ESDF1', 'SRTBKLEB3_ESDF1'
            self.sender.bic, self.receiver.bic = self.sender.defaultLE, self.receiver.defaultLE
            self.sender.pd = self.receiver.pd = '<PrivateData/>'


            """New deal to released"""
            deal = CompleteDirectDeal(self.sender, self.receiver, trade)

            deal['sender'] = self.sender.waitFor({'dealId':deal['dealId'], 'contractState': 'New',
                                                          'newStateStr': 'Released'})['dvh']
            deal['receiver'] = self.receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'New',
                                                          'newStateStr': 'Released'})['dvh']

            swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])

            notifCrit = {'dealId': deal['dealId'],
                         'majorVer': 1}

            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:PTC', reportStatus='Sent')
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Sent')

            self.assertESMAReports(self.sender, deal['dealId'], ['NTR'], 'STATE:PTC', reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')
            self.assertESMAReports(self.sender, deal['dealId'], ['NTR'], 'STATE:CONF', reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')


            """amendment Error Correction """

            values = {extendedDetails: 'ErrorCorrection'}

            pdDFData = swDFReporting(swReportRT='Yes if RCP',swReportPET='Yes if RCP',
                                                   swReportCONF='Yes if RCP',swReportLIFECYCLE='Yes if RCP',swRegulatoryReportable=True)
            for who in (self.sender, self.receiver):
                who.pd = PrivateData(pdDFData,swPriceFormingEvent=True).toxml()

            self.dfinf = swTradeEventReportingDetails(
                swReportingRegimeInformation(swUniqueTransactionId('101TESTSRT',uuid4().hex.upper()),
                                             swJurisdiction='DoddFrank',
                                             swReportingCounterpartyReference={'href': 'partyA'}))

            self.dfinf.swReportingRegimeInformation.swObligatoryReporting = True


            swdml = RemoveNode(swdml, '//swml:swTradeEventReportingDetails')
            swdml = ImportFragmentAfter(swdml, '//swml:swLongFormTrade', self.dfinf, namespace='swml')


            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'],swdml,override=values)

            print deal

            notifCrit = {'dealId': deal['dealId'],
                         'majorVer': 2}

            self.waitForReportInfoNotification(self.sender, notifCrit, (DF), 'RT', reportStatus='Sent')
            self.assertDFReports(self.sender, deal['dealId'], ['NTR'], 'RT', reportChecks={'MajorVersion': ['2']}, reportStatus='Requested',showReports=True)

            self.waitForReportInfoNotification(self.sender, notifCrit, (DF), 'PET', reportStatus='Sent')
            self.assertDFReports(self.sender, deal['dealId'], ['NTR'], 'PET', reportChecks={'MajorVersion': ['2']}, reportStatus='Requested',showReports=True)

            self.waitForReportInfoNotification(self.sender, notifCrit, (DF), 'CONF', reportStatus='Sent')
            self.assertDFReports(self.sender, deal['dealId'], ['NTR'], 'CONF', reportChecks={'MajorVersion': ['2']}, reportStatus='Requested',showReports=True)

            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Sent')
            self.assertESMAReports(self.sender, deal['dealId'], ['NTR','NTR'], 'STATE:CONF', reportChecks={'MajorVersion': ['1','2']}, reportStatus='Requested',showReports=True)

            self.waitForReportInfoNotification(self.receiver, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Sent')
            self.assertESMAReports(self.receiver, deal['dealId'], [], 'STATE:CONF', reportStatus='Requested',showReports=True)



            """mso xml baseline comparison"""



            'DF'
            expected = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\MultiJ\test_ESMA_AmendErrorCorrection_AddCFTC'
                                                         r'\ErrorCorr_RT.xml')

            actual = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\MultiJ\test_ESMA_AmendErrorCorrection_AddCFTC'
                                                       r'\ACTErrorCorr_RT.xml')

            self.assertEqual(self.mso.CompareMSOXML(deal['dealId'],2,'Generated',expected,actual,
                                                    self.xmlExceptions,'RT','DF'), 0)

            expected = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\MultiJ\test_ESMA_AmendErrorCorrection_AddCFTC'
                                                         r'\ErrorCorr_PET.xml')

            actual = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\MultiJ\test_ESMA_AmendErrorCorrection_AddCFTC'
                                                       r'\ACTErrorCorr_PET.xml')

            self.assertEqual(self.mso.CompareMSOXML(deal['dealId'],2,'Generated',expected,actual,
                                                    self.xmlExceptions,'PET','DF'), 0)

            expected = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\MultiJ\test_ESMA_AmendErrorCorrection_AddCFTC'
                                                         r'\ErrorCorr_CONF.xml')

            actual = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\MultiJ\test_ESMA_AmendErrorCorrection_AddCFTC'
                                                       r'\ACTErrorCorr_CONF.xml')

            self.assertEqual(self.mso.CompareMSOXML(deal['dealId'],2,'Generated',expected,actual,
                                                    self.xmlExceptions,'CONF','DF'), 0)

            'ESMA'


            expected = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\MultiJ\test_ESMA_AmendErrorCorrection_AddCFTC'
                                                         r'\ErrorCorr_ESMACONFPtyA.xml')

            actual = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\MultiJ\test_ESMA_AmendErrorCorrection_AddCFTC'
                                                       r'\ACTErrorCorr_ESMACONFPtyA.xml')

            self.assertEqual(self.mso.CompareMSOXML(deal['dealId'],2,'Generated',expected,actual,
                                                    self.xmlExceptions,'STATE:CONF',self.sRegimePartyA), 0)



            """Check only reports are now sent from side A"""

            self.waitForReportInfoNotification(self.sender, notifCrit, (DF), 'CONF', reportStatus='Completed')
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:PTC', reportStatus='Completed')
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Completed')

            kwargs = ({'baseline': os.path.join(REP_BASELINE_FILES_PATH,
                                                    r'RATES\pyapi\MultiJ\test_ESMA_AmendErrorCorrection_AddCFTC'
                                                    r'\ErrorCorr_ESMACFTC_ESMA.csv')})
            self.compareESMAReportingDetails(self.sender, deal['dealId'], **kwargs)

            kwargs = ({'baseline': os.path.join(REP_BASELINE_FILES_PATH,
                                                    r'RATES\pyapi\MultiJ\test_ESMA_AmendErrorCorrection_AddCFTC'
                                                    r'\ErrorCorr_ESMACFTC_CFTC.csv')})

            self.compareDFReportingDetails(self.sender, deal['dealId'], **kwargs)



        except RepCompException, e:
            print 'RepCompException: %s' % str(e)
            pass
        finally:
            self.outputRepCompFailures()

    @gen_curried_tests(trade=trades)
    def test_ESMA_AmendErrorCorrection_PtyAAddHKMAGTR(self, trade):
        """Test amendment (ErrorCorrection PtyA adds HKMA jurisdiction)LEs are set up to have HKMA but set to do not report"""

        try:
            """Setup reporting"""
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA3_ESHK1', 'SRTBKLEB3_ESHK1'
            self.sender.bic, self.receiver.bic = self.sender.defaultLE, self.receiver.defaultLE
            self.sender.pd = self.receiver.pd = '<PrivateData/>'


            """New deal to released"""
            deal = CompleteDirectDeal(self.sender, self.receiver, trade)

            deal['sender'] = self.sender.waitFor({'dealId':deal['dealId'], 'contractState': 'New',
                                                          'newStateStr': 'Released'})['dvh']
            deal['receiver'] = self.receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'New',
                                                          'newStateStr': 'Released'})['dvh']

            swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])

            notifCrit = {'dealId': deal['dealId'],
                         'majorVer': 1}

            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:PTC', reportStatus='Sent')
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Sent')

            self.assertESMAReports(self.sender, deal['dealId'], ['NTR'], 'STATE:PTC', reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')
            self.assertESMAReports(self.sender, deal['dealId'], ['NTR'], 'STATE:CONF', reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')

            """amendment Error Correction """
            values = {extendedDetails : 'ErrorCorrection' }

            '''Party A adds reporting to HKMA'''
            self.sender.pd = PrivateData(swHKMAReporting(swObligatoryReporting=True,swReportPTC='Yes if HKMA',swReportCONF='Yes if HKMA')).toxml()


            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'],swdml,override=values)

            print deal

            notifCrit = {'dealId': deal['dealId'],
                         'majorVer': 2}

            self.waitForReportInfoNotification(self.sender, notifCrit, (HKMA), 'STATE:PTC', reportStatus='Sent')
            self.assertHKMAReports(self.sender, deal['dealId'], ['NTR'], 'STATE:PTC', reportChecks={'MajorVersion': ['2']}, reportStatus='Requested',showReports=True)

            self.waitForReportInfoNotification(self.sender, notifCrit, (HKMA), 'STATE:CONF', reportStatus='Sent')
            self.assertHKMAReports(self.sender, deal['dealId'], ['NTR'], 'STATE:CONF', reportChecks={'MajorVersion': ['2']}, reportStatus='Requested',showReports=True)

            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Sent')
            self.assertESMAReports(self.sender, deal['dealId'], ['NTR','NTR'], 'STATE:CONF', reportChecks={'MajorVersion': ['1','2']}, reportStatus='Requested',showReports=True)


            """mso xml baseline comparison"""
            notifCrit = {'dealId': deal['dealId'],
                         'majorVer': 2}
            self.waitForReportInfoNotification(self.receiver, notifCrit, (HKMA), 'STATE:CONF', reportStatus='Sent')

            'HKMA'
            expected = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\MultiJ\test_ESMA_AmendErrorCorrection_PtyAAddHKMAGTR'
                                                         r'\ErrorCorr_HKMA_PTC.xml')

            actual = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\MultiJ\test_ESMA_AmendErrorCorrection_PtyAAddHKMAGTR'
                                                         r'\ACTErrorCorr_HKMA_PTC.xml')

            self.assertEqual(self.mso.CompareMSOXML(deal['dealId'],2,'Generated',expected,actual,
                                                    self.xmlExceptions,'STATE:PTC','HKMA'), 0)

            expected = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\MultiJ\test_ESMA_AmendErrorCorrection_PtyAAddHKMAGTR'
                                                         r'\ErrorCorr_HKMA_CONF.xml')

            actual = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\MultiJ\test_ESMA_AmendErrorCorrection_PtyAAddHKMAGTR'
                                                         r'\ACTErrorCorr_HKMA_CONF.xml')

            self.assertEqual(self.mso.CompareMSOXML(deal['dealId'],2,'Generated',expected,actual,
                                                    self.xmlExceptions,'STATE:CONF','HKMA'), 0)

            'ESMA'

            self.delayForReports(90)
            self.waitForReportInfoNotification(self.receiver, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Sent')
            self.assertESMAReports(self.receiver, deal['dealId'], ['NTR','NTR'], 'STATE:CONF', reportChecks={'MajorVersion': ['1','2']}, reportStatus='Requested',showReports=True)


            expected = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\MultiJ\test_ESMA_AmendErrorCorrection_PtyAAddHKMAGTR'
                                                         r'\ErrorCorr_ESMA_CONF.xml')

            actual = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\MultiJ\test_ESMA_AmendErrorCorrection_PtyAAddHKMAGTR'
                                                       r'\ACTErrorCorr_ESMA_CONF.xml')

            self.assertEqual(self.mso.CompareMSOXML(deal['dealId'],2,'Generated',expected,actual,
                                                    self.xmlExceptions,'STATE:CONF','EMIR'), 0)


            """Check only reports are now sent from side B"""

            self.delayForReports(120)
            self.waitForReportInfoNotification(self.receiver, notifCrit, (HKMA), 'STATE:CONF', reportStatus='Completed')

            self.waitForReportInfoNotification(self.receiver, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Completed')



            kwargs = ({'baseline': os.path.join(REP_BASELINE_FILES_PATH,
                                                    r'RATES\pyapi\MultiJ\test_ESMA_AmendErrorCorrection_PtyAAddHKMAGTR'
                                                    r'\ErrorCorr_ESMAHKMA_ESMA.csv')})
            self.compareESMAReportingDetails(self.receiver, deal['dealId'], **kwargs)

            kwargs = ({'baseline': os.path.join(REP_BASELINE_FILES_PATH,
                                                    r'RATES\pyapi\MultiJ\test_ESMA_AmendErrorCorrection_PtyAAddHKMAGTR'
                                                    r'\ErrorCorr_ESMAHKMA_HKMA.csv')})

            self.compareHKMAReportingDetails(self.receiver, deal['dealId'], **kwargs)


        except RepCompException, e:
            print 'RepCompException: %s' % str(e)
            pass
        finally:
            self.outputRepCompFailures()

    @gen_curried_tests(trade=trades)
    def test_ESMA_AmendErrorCorrection_CounterpartyChange(self, trade):
        """Test amendment (ErrorCorrection to change counterparty )"""

        try:
            """Setup reporting"""
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA3_ES1', 'SRTBKLEB3_ES1'
            self.sender.bic, self.receiver.bic = self.sender.defaultLE, self.receiver.defaultLE
            self.sender.pd = self.receiver.pd = '<PrivateData/>'

            """New deal to released"""
            deal = CompleteDirectDeal(self.sender, self.receiver, trade)

            deal['sender'] = self.sender.waitFor({'dealId':deal['dealId'], 'contractState': 'New',
                                                          'newStateStr': 'Released'})['dvh']
            deal['receiver'] = self.receiver.waitFor({'dealId':deal['dealId'], 'contractState': 'New',
                                                          'newStateStr': 'Released'})['dvh']

            swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])

            notifCrit = {'dealId': deal['dealId'],
                         'majorVer': 1}

            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:PTC', reportStatus='Sent')
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Sent')

            self.assertESMAReports(self.sender, deal['dealId'], ['NTR'], 'STATE:PTC', reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',showReports=True)
            self.assertESMAReports(self.sender, deal['dealId'], ['NTR'], 'STATE:CONF', reportChecks={'MajorVersion': ['1']}, reportStatus='Requested',showReports=True)

            """amendment Error Correction """
            values = {extendedDetails : 'ErrorCorrection',
                      "//fpml:party[@id='partyB']/fpml:partyId":'SRTBKLEB3_ESHK1',
                      "//fpml:party[@id='partyB']/fpml:partyName":'SRTbklegalentityB3ESHK1',
            }

            """changing counterparty to counterparty within jurisdiction but is set to Do Not Report for ESMA"""


            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'],swdml,override=values)

            print deal

            swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])

            self.assertEqual(GetValue(swml, "//swml:party[@id='partyB']/fpml:partyId"), 'SRTBKLEB3_ESHK1')

            notifCrit = {'dealId': deal['dealId'],
                         'majorVer': 2}

            reportChecks = {'MajorVersion': ['1','2'],
                            'AssetClass':   ['InterestRate','InterestRate']}

            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:PTC', reportStatus='Sent')
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Sent')

            self.assertESMAReports(self.sender, deal['dealId'], ['NTR','NTR'], 'STATE:PTC', reportChecks=reportChecks, reportStatus='Requested',showReports=True)
            self.assertESMAReports(self.sender, deal['dealId'], ['NTR','NTR'], 'STATE:CONF', reportChecks=reportChecks, reportStatus='Requested',showReports=True)

            """Check mso """


            expected = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\test_ESMA_AmendErrorCorrection_CounterpartyChange'
                                                         r'\CptyChange_PTC.xml')

            actual = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\test_ESMA_AmendErrorCorrection_CounterpartyChange'
                                                       r'\ACTCptyChange_PTC.xml')

            self.assertEqual(self.mso.CompareMSOXML(deal['dealId'],2,'Generated',expected,actual,
                                                    self.xmlExceptions,'STATE:PTC','EMIR'), 0)

            expected = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\test_ESMA_AmendErrorCorrection_CounterpartyChange'
                                                         r'\CptyChange_CONF.xml')


            actual = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\test_ESMA_AmendErrorCorrection_CounterpartyChange'
                                                       r'\ACTCptyChange_CONF.xml')


            self.assertEqual(self.mso.CompareMSOXML(deal['dealId'],2,'Generated',expected,actual,
                                                    self.xmlExceptions,'STATE:CONF','EMIR'), 0)

            """Check only reports are now sent from side A"""

            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Completed')


            kwargs = {'venues': [ESMA]}
            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH,
                                                    r'RATES\pyapi\test_ESMA_AmendErrorCorrection_CounterpartyChange'
                                                    r'\ErrorCorr_CptyChange.csv')})
            self.compareESMAReportingDetails(self.receiver, deal['dealId'], **kwargs)


        except RepCompException, e:
            print 'RepCompException: %s' % str(e)
            pass
        finally:
            self.outputRepCompFailures()


if __name__ == "__main__":
    main_test()


