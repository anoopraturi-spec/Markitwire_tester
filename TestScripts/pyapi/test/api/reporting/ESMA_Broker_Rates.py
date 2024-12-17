__author__ = 'rachel.beth'

from mso_get_xml import *
from auto_reporting_base import *
from Trades import *
from pyapi.util import *
from pyapi.deal import CompleteBrokeredDeal
from pyapi.mwxml.mwPrivateData import *

class ESMA_Broker_Rates(AutoReportingBase):
    xmlExceptions = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\XMLCompare\MSOXMLCompare_XPathExceptions.txt')
    envName = os.environ.get('SW_UNIT_TEST_DB')
    mso = mso_get_xml(envName)

    users = {'broker': 'SRTbrokerAbr1_ES1',
             'receiverA1': 'SRTbankAdapi1_ES4',
             'receiverB1': 'SRTbankBdapi1_ES4'}

    trades = getattr(TradeFiles, 'irs_swbml_42')

    sPartyA = "' AND rrld.detail_data.extract('//*:onBehalfOf/*:partyReference/@href') like 'partyA"

    sRegimePartyA = 'EMIR' + sPartyA

    sPartyB = "' AND rrld.detail_data.extract('//*:onBehalfOf/*:partyReference/@href') like 'partyB"

    sRegimePartyB = 'EMIR' + sPartyB

    permissionFiles =[os.path.join(MARKITWIRE_QTP_PATH,
                                 r'TestPermissions\Reporting\pyapi\ESMA\ESMA_BrokerPartSetup_Rates.txt'),
                      os.path.join(MARKITWIRE_QTP_PATH,
                                   r'TestPermissions\Reporting\pyapi\ESMA\ESMA_RepSetup_Broker_Rates.txt')]

    permissionDelay = 20

    @gen_curried_tests(trade=trades)
    def test_ESMA_BrokerAccept_Affirm(self, trade):
        """Test broker new deal workflow accept affirm"""

        try:
            self.receiverA1.defaultLE, self.receiverB1.defaultLE = 'SRTBKLEA_ES4', 'SRTBKLEB_ES4'
            self.receiverA1.bic, self.receiverB1.bic = self.receiverA1.defaultLE, self.receiverB1.defaultLE
            self.receiverA1.pd = self.receiverB1.pd = PrivateData(swTradingBookId='Book1').toxml()

            """Broker submits new deal"""
            deal = CompleteBrokeredDeal(self.broker, self.receiverA1, self.receiverB1, trade, submitOnly=True)

            print deal

            """ReceiverA1 picks up broker deal and accepts trade"""

            deal['receiverA1'] = self.receiverA1.DealPickup(deal['receiverA'], self.receiverA1.pd)

            deal['receiverA1'] = self.receiverA1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']

            deal['receiverA1'] = self.receiverA1.DealAccept(deal['receiverA1'], self.receiverA1.pd)



            """ReceiverB1 picks up broker deal and accepts trade"""
            deal['receiverB1'] = self.receiverB1.DealPickup(deal['receiverB'], self.receiverB1.pd)

            deal['receiverB1'] = self.receiverB1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']

            deal['receiverB1'] = self.receiverB1.DealAccept(deal['receiverB1'], self.receiverB1.pd)

            deal['receiverB1'] = \
                self.receiverB1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})[
                    'dvh']

            deal['receiverB1'] = self.receiverB1.waitFor(
                {'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'AcceptedWithThirdParty'})['dvh']

            """ReceiverA1 affirms"""

            deal['receiverA1'] = self.receiverA1.waitFor({'dealId': deal['dealId'],
                                                          'contractState': 'New', 'newStateStr': 'Accepted'})['dvh']

            deal['receiverA1'] = self.receiverA1.waitFor(
                {'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'AcceptedWithThirdParty'})['dvh']

            deal['receiverA1'] = self.receiverA1.DealAffirm(deal['receiverA1'], '', self.receiverA1.pd, '')

            deal['receiverA1'] = self.receiverA1.waitFor({'dealId': deal['dealId'],
                                                          'contractState': 'New', 'newStateStr': 'Affirm'})['dvh']

            """check reports PTC generated at first affirm"""
            notifCrit = {'dealId': deal['dealId'], 'majorVer': 1}

            self.waitForReportInfoNotification(self.receiverA1, notifCrit, (ESMA), 'STATE:PTC',
                                               reportStatus='Requested')

            self.assertESMAReports(self.receiverA1, deal['dealId'], ['NTR'], 'STATE:PTC', reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')

            """ ReceiverB1 affirms"""
            deal['receiverB1'] = self.receiverB1.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION,
                                                                      swig_pyapi.SWS_LATESTVERSION,
                                                                      swig_pyapi.SWS_MYSIDE)

            deal['receiverB1'] = self.receiverB1.DealAffirm(deal['receiverB1'], '', self.receiverB1.pd, '')

            self.receiverB1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'CptyAffirm'})

            self.receiverB1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})

            deal['receiverA1'] = \
                self.receiverA1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})['dvh']


            self.waitForReportInfoNotification(self.receiverA1, notifCrit, (ESMA), 'STATE:CONF',
                                               reportStatus='Requested')

            self.assertESMAReports(self.receiverA1, deal['dealId'], ['NTR'], 'STATE:CONF', reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')

            self.waitForReportInfoNotification(self.receiverB1, notifCrit, (ESMA), 'STATE:CONF',
                                               reportStatus='Requested')

            self.assertESMAReports(self.receiverB1, deal['dealId'], ['NTR'], 'STATE:CONF', reportChecks={'MajorVersion': ['1']}, reportStatus='Requested')



            """ReceiverA1 releases"""

            deal['receiverA1'] = self.receiverA1.DealRelease(deal['receiverA1'], self.receiverA1.pd)

            self.receiverA1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})

            """ReceiverB1 releases"""

            deal['receiverB1'] = self.receiverB1.DealRelease(deal['receiverB1'], self.receiverB1.pd)

            self.receiverB1.waitFor({'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Released'})

            """mso xml baseline comparison"""


            """PTC"""

            expected = os.path.join(MARKITWIRE_QTP_PATH,
                                    r'SupportFiles\MSOXML\PyAPI\test_ESMA_Broker_Accept_Affirm\New_PTC.xml')

            actual = os.path.join(MARKITWIRE_QTP_PATH,
                                  r'SupportFiles\MSOXML\PyAPI\test_ESMA_Broker_Accept_Affirm\ACTUALNew_PTC.xml')

            self.assertEqual(self.mso.CompareMSOXML(deal['dealId'], 1, 'Generated', expected, actual,
                                                    self.xmlExceptions, 'STATE:PTC', 'EMIR'), 0)

            """CONF"""

            self.waitForReportInfoNotification(self.receiverA1, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Sent')

            self.assertESMAReports(self.receiverA1, deal['dealId'], ['NTR'], 'STATE:CONF', reportChecks={'MajorVersion': ['1']}, reportStatus='Sent')


            expected = os.path.join(MARKITWIRE_QTP_PATH,
                                    r'SupportFiles\MSOXML\PyAPI\test_ESMA_Broker_Accept_Affirm\New_CONF_ptyA.xml')

            actual = os.path.join(MARKITWIRE_QTP_PATH,
                                  r'SupportFiles\MSOXML\PyAPI\test_ESMA_Broker_Accept_Affirm\ACTUALNew_CONF_ptyA.xml')

            self.assertEqual(self.mso.CompareMSOXML(deal['dealId'], 1, 'Generated', expected, actual,
                                                    self.xmlExceptions, 'STATE:CONF', self.sRegimePartyA), 0)

            expected = os.path.join(MARKITWIRE_QTP_PATH,
                                    r'SupportFiles\MSOXML\PyAPI\test_ESMA_Broker_Accept_Affirm\New_CONF_ptyB.xml')

            actual = os.path.join(MARKITWIRE_QTP_PATH,
                                  r'SupportFiles\MSOXML\PyAPI\test_ESMA_Broker_Accept_Affirm\ACTUALNew_CONF_ptyB.xml')

            self.assertEqual(self.mso.CompareMSOXML(deal['dealId'], 1, 'Generated', expected, actual,
                                                    self.xmlExceptions, 'STATE:CONF', self.sRegimePartyB), 0)

            """baseline csv comparisons"""

            self.waitForReportInfoNotification(self.receiverA1, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Completed')

            self.assertESMAReports(self.receiverA1, deal['dealId'], ['NTR'], 'STATE:CONF', reportChecks={'MajorVersion': ['1']}, reportStatus='Completed')

            kwargs = {'venues': [ESMA]}

            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH,
                                                    r'RATES\pyapi\test_ESMA_Broker_Accept_Affirm\ESMA_ReceiverA.csv')})

            self.compareESMAReportingDetails(self.receiverA1, deal['dealId'], **kwargs)

            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH,
                                                    r'RATES\pyapi\test_ESMA_Broker_Accept_Affirm\ESMA_ReceiverA.csv')})

            self.compareESMAReportingDetails(self.receiverB1, deal['dealId'], **kwargs)

        except RepCompException, e:
            print 'RepCompException: %s' % str(e)
            pass
        finally:
            self.outputRepCompFailures()

    @gen_curried_tests(trade=trades)
    def test_ESMA_BrokerAcceptAffirm(self, trade):
        """Test broker new deal workflow acceptaffirm"""

        try:
            self.receiverA1.defaultLE, self.receiverB1.defaultLE = 'SRTBKLEA_ES4', 'SRTBKLEB_ES4'
            self.receiverA1.bic, self.receiverB1.bic = self.receiverA1.defaultLE, self.receiverB1.defaultLE
            self.receiverA1.pd = self.receiverB1.pd = PrivateData(swTradingBookId='Book1').toxml()

            """Broker submits new deal"""
            deal = CompleteBrokeredDeal(self.broker, self.receiverA1, self.receiverB1, trade, submitOnly=True)

            print deal

            """ReceiverA1 picks up brokered deal"""

            deal['receiverA1'] = self.receiverA1.DealPickup(deal['receiverA'], self.receiverA1.pd)

            deal['receiverA1'] = self.receiverA1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']

            """check reports - no PTC exists"""
            """https://msjira.markitserv.com/browse/MWDEV-40185"""
            notifCrit = {'dealId': deal['dealId'], 'majorVer': 1}

            """ReceiverA1 AcceptAffirms"""
            deal['receiverA1'] = self.receiverA1.DealAcceptAffirm(deal['receiverA1'], self.receiverA1.pd)

            """ReceiverB1 picks up brokered deal"""
            deal['receiverB1'] = self.receiverB1.DealPickup(deal['receiverB'], self.receiverB1.pd)

            deal['receiverB1'] = self.receiverB1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']

            """ReceiverB1 AcceptAffirms"""
            deal['receiverB1'] = self.receiverB1.DealAcceptAffirm(deal['receiverB1'], self.receiverB1.pd)

            deal['receiverB1'] = self.receiverB1.waitFor({'dealId': deal['dealId'],
                                                          'contractState': 'New', 'newStateStr': 'Accepted'})['dvh']

            deal['receiverB1'] = self.receiverB1.waitFor(
                {'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'AcceptedWithThirdParty'})['dvh']

            deal['receiverA1'] = self.receiverA1.waitFor({'dealId': deal['dealId'],
                                                          'contractState': 'New', 'newStateStr': 'Accepted'})['dvh']

            deal['receiverA1'] = self.receiverA1.waitFor(
                {'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'AcceptedWithThirdParty'})['dvh']

            deal['receiverB1'] = self.receiverB1.waitFor(
                {'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})['dvh']

            deal['receiverA1'] = self.receiverA1.waitFor(
                {'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})['dvh']

            """check CONF generated"""
            self.waitForReportInfoNotification(self.receiverA1, notifCrit, (ESMA), 'STATE:CONF',
                                               reportStatus='Requested')

            self.waitForReportInfoNotification(self.receiverB1, notifCrit, (ESMA), 'STATE:CONF',
                                               reportStatus='Requested')

            reportChecks = {'MajorVersion': ['1'],
                            'AssetClass':   ['InterestRate'],
                            'IDContext': ['0000452A']}

            self.assertESMAReports(self.receiverA1, deal['dealId'], ['NTR'], 'STATE:CONF', reportChecks=reportChecks, reportStatus='Requested')

            """ReceiverA1 releases"""

            deal['receiverA1'] = self.receiverA1.DealRelease(deal['receiverA1'], self.receiverA1.pd)

            """ReceiverB1 releases"""

            deal['receiverB1'] = self.receiverB1.DealRelease(deal['receiverB1'], self.receiverB1.pd)

            """mso xml baseline comparison"""


            """PTC - does not exist for acceptaffirm scenario - checked in csv baselines"""

            """CONF EXPECTING REPORTS TO BE THE SAME AS IN TEST ESMA_Broker_Accept_Affirm"""

            self.waitForReportInfoNotification(self.receiverA1, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Sent')
            self.waitForReportInfoNotification(self.receiverB1, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Sent')


            self.assertESMAReports(self.receiverA1, deal['dealId'], [], 'STATE:CONF', reportStatus='Sent')
            self.assertESMAReports(self.receiverB1, deal['dealId'], ['NTR'], 'STATE:CONF', reportStatus='Sent')


            expected = os.path.join(MARKITWIRE_QTP_PATH,
                                    r'SupportFiles\MSOXML\PyAPI\test_ESMA_Broker_Accept_Affirm\New_CONF_ptyA.xml')

            actual = os.path.join(MARKITWIRE_QTP_PATH,
                                  r'SupportFiles\MSOXML\PyAPI\test_ESMA_Broker_Accept_Affirm\ACTUALNew_CONF_ptyA.xml')

            self.assertEqual(self.mso.CompareMSOXML(deal['dealId'], 1, 'Generated', expected, actual,
                                                    self.xmlExceptions, 'STATE:CONF', self.sRegimePartyA), 0)

            expected = os.path.join(MARKITWIRE_QTP_PATH,
                                    r'SupportFiles\MSOXML\PyAPI\test_ESMA_Broker_Accept_Affirm\New_CONF_ptyB.xml')

            actual = os.path.join(MARKITWIRE_QTP_PATH,
                                  r'SupportFiles\MSOXML\PyAPI\test_ESMA_Broker_Accept_Affirm\ACTUALNew_CONF_ptyB.xml')

            self.assertEqual(self.mso.CompareMSOXML(deal['dealId'], 1, 'Generated', expected, actual,
                                                    self.xmlExceptions, 'STATE:CONF', self.sRegimePartyB), 0)

            """csv baseline comparisons"""

            self.waitForReportInfoNotification(self.receiverB1, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Completed')


            reportChecks = {'MajorVersion': ['1'],
                            'AssetClass':   ['InterestRate'],
                            'IDContext': ['0000452A']}

            self.assertESMAReports(self.receiverB1, deal['dealId'], ['NTR'], 'STATE:CONF', reportChecks=reportChecks, reportStatus='Completed')

            kwargs = {'venues': [ESMA]}

            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH,
                                                    r'RATES\pyapi\test_ESMA_Broker_AcceptAffirm\ESMA_ReceiverA.csv')})

            self.compareESMAReportingDetails(self.receiverA1, deal['dealId'], **kwargs)

            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH,
                                                    r'RATES\pyapi\test_ESMA_Broker_AcceptAffirm\ESMA_ReceiverA.csv')})

            self.compareESMAReportingDetails(self.receiverB1, deal['dealId'], **kwargs)

        except RepCompException, e:
            print 'RepCompException: %s' % str(e)
            pass
        finally:
            self.outputRepCompFailures()

    @gen_curried_tests(trade=trades)
    def test_ESMA_BrokerRejectResubmit_PtyBPullsReAffirms(self, trade):
        """Test broker new deal workflow reject resubmit"""

        try:
            self.receiverA1.defaultLE, self.receiverB1.defaultLE = 'SRTBKLEA_ES4', 'SRTBKLEB_ES4'
            self.receiverA1.bic, self.receiverB1.bic = self.receiverA1.defaultLE, self.receiverB1.defaultLE
            self.receiverA1.pd = self.receiverB1.pd = PrivateData(swTradingBookId='Book1').toxml()

            """Broker submits new deal"""
            deal = CompleteBrokeredDeal(self.broker, self.receiverA1, self.receiverB1, trade, submitOnly=True)
            print deal

            """ReceiverB1 picks up broker deal and acceptaffirms trade"""
            deal['receiverB1'] = self.receiverB1.DealPickup(deal['receiverB'], self.receiverB1.pd)

            deal['receiverB1'] = self.receiverB1.waitFor({'dealId': deal['dealId'], 'newStateStr': 'PickedUp'})['dvh']

            deal['receiverB1'] = self.receiverB1.DealAcceptAffirm(deal['receiverB1'], self.receiverB1.pd)

            """ReceiverA1 picks up"""
            deal['receiverA1'] = self.receiverA1.DealPickup(deal['receiverA'], self.receiverA1.pd)

            """Broker Withdraws and Resubmits deal"""
            deal['broker'] = self.broker.DealWithdraw(deal['brokerId'])

            deal = CompleteBrokeredDeal(self.broker, self.receiverA1, self.receiverB1, trade,
                                        resubmit=True, brokerId=deal['brokerId'], submitOnly=True)
            print deal

            """ReceiverB1 re-affirms trade"""

            deal['receiverB1'] = self.receiverB1.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION,
                                                                      swig_pyapi.SWS_LATESTVERSION,
                                                                      swig_pyapi.SWS_MYSIDE)
            deal['receiverB1'] = self.receiverB1.DealAcceptAffirm(deal['receiverB1'], self.receiverB1.pd)

            self.receiverB1.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})

            """ReceiverA1 accepts"""

            deal['receiverA1'] = self.receiverA1.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION,
                                                                      swig_pyapi.SWS_LATESTVERSION,
                                                                      swig_pyapi.SWS_MYSIDE)

            deal['receiverA1'] = self.receiverA1.DealAccept(deal['receiverA1'], self.receiverA1.pd)
            self.receiverA1.waitFor({'dealId':deal['dealId'], 'contractState': 'New', 'newStateStr': 'Accepted'})



            """ReceiverB1 pulls trade and re-affirms"""

            deal['receiverB1'] = self.receiverB1.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION,
                                                                      swig_pyapi.SWS_LATESTVERSION,
                                                                      swig_pyapi.SWS_MYSIDE)

            deal['receiverB1'] = self.receiverB1.DealPull(deal['receiverB1'])

            deal['receiverB1'] = self.receiverB1.DealAffirm(deal['receiverB1'], '', self.receiverB1.pd, '')

            """check reports"""
            notifCrit = {'dealId': deal['dealId'], 'majorVer': 1}

            self.waitForReportInfoNotification(self.receiverA1, notifCrit, (ESMA), 'STATE:PTC',
                                               reportStatus='Requested')


            self.assertESMAReports(self.receiverA1, deal['dealId'], [], 'STATE:PTC', reportStatus='Requested')


            """ReceiverA1 affirms"""

            deal['receiverA1'] = self.receiverA1.waitFor({'dealId': deal['dealId'], 'contractState': 'New',
                                                          'newStateStr': 'CptyAffirm'})['dvh']



            self.waitForReportInfoNotification(self.receiverB1, notifCrit, (ESMA), 'STATE:PTC',
                                               reportStatus='Requested')


            self.assertESMAReports(self.receiverB1, deal['dealId'], ['NTR','NTR'], 'STATE:PTC', reportStatus='Requested')


            deal['receiverA1'] = self.receiverA1.DealAffirm(deal['receiverA1'], '', self.receiverA1.pd, '')

            deal['receiverB1'] = self.receiverB1.waitFor(
                {'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})['dvh']

            deal['receiverA1'] = self.receiverA1.waitFor(
                {'dealId': deal['dealId'], 'contractState': 'New', 'newStateStr': 'Done'})['dvh']

            """check CONF generated"""
            self.waitForReportInfoNotification(self.receiverA1, notifCrit, (ESMA), 'STATE:CONF',
                                               reportStatus='Sent')

            self.waitForReportInfoNotification(self.receiverB1, notifCrit, (ESMA), 'STATE:CONF',
                                               reportStatus='Sent')

            reportChecks = {'MajorVersion': ['1'],
                            'AssetClass':   ['InterestRate'],
                            'IDContext': ['0000452A']}

            self.assertESMAReports(self.receiverA1, deal['dealId'], ['NTR'], 'STATE:CONF', reportChecks=reportChecks, reportStatus='Sent')
            self.assertESMAReports(self.receiverB1, deal['dealId'], [], 'STATE:CONF', reportStatus='Sent')

            """ReceiverA1 releases"""

            deal['receiverA1'] = self.receiverA1.DealRelease(deal['receiverA1'], self.receiverA1.pd)

            """ReceiverB1 releases"""

            deal['receiverB1'] = self.receiverB1.DealRelease(deal['receiverB1'], self.receiverB1.pd)

            """mso xml baseline comparison"""

            """PTC"""

            expected = os.path.join(MARKITWIRE_QTP_PATH,
                                    r'SupportFiles\MSOXML\PyAPI\test_ESMA_BrokerRejectResubmit_PtyBPullsReAffirms\New_PTC.xml')

            actual = os.path.join(MARKITWIRE_QTP_PATH,
                                  r'SupportFiles\MSOXML\PyAPI\test_ESMA_BrokerRejectResubmit_PtyBPullsReAffirms\ACTUALNew_PTC.xml')

            self.assertEqual(self.mso.CompareMSOXML(deal['dealId'], 1, 'Generated', expected, actual,
                                                    self.xmlExceptions, 'STATE:PTC', 'EMIR'), 0)

            """CONF"""

            expected = os.path.join(MARKITWIRE_QTP_PATH,
                                    r'SupportFiles\MSOXML\PyAPI\test_ESMA_BrokerRejectResubmit_PtyBPullsReAffirms\New_CONF_ptyA.xml')

            actual = os.path.join(MARKITWIRE_QTP_PATH,
                                  r'SupportFiles\MSOXML\PyAPI\test_ESMA_BrokerRejectResubmit_PtyBPullsReAffirms\ACTUALNew_CONF_ptyA.xml')

            self.assertEqual(self.mso.CompareMSOXML(deal['dealId'], 1, 'Generated', expected, actual,
                                                    self.xmlExceptions, 'STATE:CONF', self.sRegimePartyA), 0)

            expected = os.path.join(MARKITWIRE_QTP_PATH,
                                    r'SupportFiles\MSOXML\PyAPI\test_ESMA_BrokerRejectResubmit_PtyBPullsReAffirms\New_CONF_ptyB.xml')

            actual = os.path.join(MARKITWIRE_QTP_PATH,
                                  r'SupportFiles\MSOXML\PyAPI\test_ESMA_BrokerRejectResubmit_PtyBPullsReAffirms\ACTUALNew_CONF_ptyB.xml')

            self.assertEqual(self.mso.CompareMSOXML(deal['dealId'], 1, 'Generated', expected, actual,
                                                    self.xmlExceptions, 'STATE:CONF', self.sRegimePartyB), 0)


            """baseline csv comparisons"""

            self.waitForReportInfoNotification(self.receiverA1, notifCrit, (ESMA), 'STATE:PTC', reportStatus='Completed')

            self.waitForReportInfoNotification(self.receiverA1, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Completed')

            self.assertESMAReports(self.receiverA1, deal['dealId'], [], 'STATE:PTC', reportStatus='Completed')

            self.assertESMAReports(self.receiverA1, deal['dealId'], ['NTR'], 'STATE:CONF', reportChecks=reportChecks, reportStatus='Completed',showReports=True)


            """waiting for second PTC"""
            self.waitForReportInfoNotification(self.receiverB1, notifCrit, (ESMA), 'STATE:PTC', reportStatus='Completed')

            kwargs = {'venues': [ESMA]}

            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH,
                                                    r'RATES\pyapi\test_ESMA_BrokerRejectResubmit_PtyBPullsReAffirms\ReceiversAB.csv')})

            self.compareESMAReportingDetails(self.receiverA1, deal['dealId'], **kwargs)

            kwargs.update({'baseline': os.path.join(REP_BASELINE_FILES_PATH,
                                                    r'RATES\pyapi\test_ESMA_BrokerRejectResubmit_PtyBPullsReAffirms\ReceiversAB.csv')})

            self.compareESMAReportingDetails(self.receiverB1, deal['dealId'], **kwargs)

        except RepCompException, e:
            print 'RepCompException: %s' % str(e)
            pass
        finally:
            self.outputRepCompFailures()

if __name__ == "__main__":
    main_test()
