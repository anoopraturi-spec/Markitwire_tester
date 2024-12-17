__author__ = 'Stephen.Swannell'

from mso_get_xml import *
from auto_reporting_base import *
from pyapi.util import *
from pyapi.deal import CompleteDirectDeal

class ESMA_Equities(AutoReportingBase):
    users = { 'sender'        : 'SRTbankAdapi1_ES1',
              'receiver'      : 'SRTbankBdapi1_ES1'}
               
    eio_trades  = ('{{' + os.path.join(MARKITWIRE_QTP_PATH, r'TradeData\SWDML\EquityIndex\4_9\49_EIO_AmericanStyle.xml.swdml.xml') + '}}',)
    
    permissionFiles = [os.path.join(MARKITWIRE_QTP_PATH, r'TestPermissions\Reporting\pyapi\ESMA\ESMA_PartSetup.txt'),
                       os.path.join(MARKITWIRE_QTP_PATH, r'TestPermissions\Reporting\pyapi\ESMA\ESMA_RepSetup.txt'),
                      ]

    xmlExceptions = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\XMLCompare\MSOXMLCompare_XPathExceptions.txt')
    
    permissionDelay = 5

    mso = mso_get_xml('TST05MSV')
    
    @gen_curried_tests(trade=eio_trades)
    def test_ESMA_mso_xml_example(self, trade):
        try:
            """
            TSF-6211: ESMA Equities - New - EIO
            """
            """Setup reporting"""
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA_ES1', 'SRTBKLEB_ES1'
            self.setRCP(self.sender, self.receiver)
            self.sender.reportingESMA, self.receiver.reportingESMA = True, False

            with SetDFData(self, everyESMA='Yes if ESMA'):
                self.DFINFO.swReportingRegimeInformation.swObligatoryReporting = False
                for who in (self.sender, self.receiver):
                    del who.pd.swDFReporting.swRegulatoryReportable
                    del who.pd.swHKMAReporting.swReportPTC
                    del who.pd.swHKMAReporting.swReportCONF
                
                """New deal to released"""
                deal = CompleteDirectDeal(self.sender, self.receiver, trade, **self.fnArgs(venues=(ESMA)))

                reportChecks = {'PTC_Requested':  {'MajorVersion': ['1'],
                                                   'AssetClass':   ['Equity'],
                                                   'Verification': ['Unverified'],
                                                   'EventID':      ['']},
                                'CONF_Requested': {'MajorVersion': ['1'],
                                                   'AssetClass':   ['Equity'],
                                                   'Verification': ['Electronic'],
                                                   'EventID':      ['']},}

                self.assertESMAReports(self.sender, deal['dealId'], ['NTR'], 'STATE:PTC', reportChecks=reportChecks['PTC_Requested'], reportStatus='Requested', showReports=True)

                self.assertESMAReports(self.sender, deal['dealId'], ['NTR'], 'STATE:CONF', reportChecks=reportChecks['CONF_Requested'], reportStatus='Requested', showReports=True)

                """check reports"""
                self.delayForReports(20)

                expected = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\ESMA_mso_xml_example\PTC_expected.xml')

                actual = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\ESMA_mso_xml_example\PTC_actual.xml')

                self.assertEqual(self.mso.CompareMSOXML(deal['dealId'],1,'Generated',expected,actual,
                                                           self.xmlExceptions,'STATE:PTC','EMIR'), 0)

                expected = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\ESMA_mso_xml_example\CONF_expected.xml')

                actual = os.path.join(MARKITWIRE_QTP_PATH, r'SupportFiles\MSOXML\PyAPI\ESMA_mso_xml_example\CONF_actual.xml')

                self.assertEqual(self.mso.CompareMSOXML(deal['dealId'],1,'Generated',expected,actual,
                                                           self.xmlExceptions,'STATE:CONF','EMIR'), 0)
        except RepCompException, e:
            print 'RepCompException: %s' % str(e)
            pass
        finally:
            self.outputRepCompFailures()

if __name__ == "__main__":
    main_test()
