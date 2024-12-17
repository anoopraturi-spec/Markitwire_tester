__author__ = 'Sam.Christopher'
""" Enhance functionality from dev's rates_gtr_1.py"""

from mso_get_xml import *
from auto_reporting_base import *
from Trades import *
from pyapi.util import *
from pyapi.deal import CompleteDirectDeal

class ESMA_Rates_2(AutoReportingBase):

    xmlExceptions = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\XMLCompare\MSOXMLCompare_XPathExceptions.txt')
    envName = os.environ.get('SW_UNIT_TEST_DB')
    mso = mso_get_xml(envName)

    print envName

    users = {'sender'          : 'SRTbankAdapi1',
             'receiver'        : 'SRTbankBdapi1'}

    trades = getattr(TradeFiles, 'irs_swdml')
    permissionFiles =[os.path.join(MARKITWIRE_QTP_PATH, r'TestPermissions\Reporting\pyapi\ESMA\ESMA_RepSetup_Classification_NON.txt')]
    permissionDelay = 20

    @gen_curried_tests(trade=trades)
    def test_VerifyExceedsClearingThresholdTag(self, trade):
        """Test 'exceedsClearingThreshold' tags are generated for Non-FIN """
        """https://msjira.markitserv.com/browse/TSF-6579"""

        try:
            """Setup reporting"""
            self.sender.defaultLE = 'SRTBKLEA_REP'
            self.receiver.defaultLE = 'SRTBKLEB_REP'
            self.sender.bic = self.sender.defaultLE
            self.receiver.bic = self.receiver.defaultLE
            self.sender.pd = self.receiver.pd = '<PrivateData/>'

            """New deal to released"""
            deal = CompleteDirectDeal(self.sender, self.receiver, trade)

            """Wait for Requested report to get triggered"""
            notifCrit = {'dealId': deal['dealId'],
                         'majorVer': 1}
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:PTC', reportStatus='Requested')
            notifCrit = {'dealId': deal['dealId'],
                         'majorVer': 1}
            self.waitForReportInfoNotification(self.sender, notifCrit, (ESMA), 'STATE:CONF', reportStatus='Requested')

            import time

            filename = self.repActualPath +  "\MSOReport_" + str(deal['dealId']) + '_' + 'XML_' +  str(time.strftime('%Y%j%H%M%S')) + '.xml'

            expected = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\test_ESMA_VerifyExceedsClearingThresholdTag\ESMA_PTC.xml')

            actual = filename

            self.mso.GetMSOXML(deal['dealId'],1,'Generated',filename,'EMIR','STATE:PTC')

            self.assertEqual(compareXML(expected,actual,self.xmlExceptions),0)

        except RepCompException, e:
            print 'RepCompException: %s' % str(e)
            pass
        finally:
            self.outputRepCompFailures()

if __name__ == "__main__":
    main_test()