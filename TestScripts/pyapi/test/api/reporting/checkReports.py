"""API test script for general rates DF reporting that doesn't fit into standard workflow testing"""

from test_reporting_base import *

from rates_gtr import *
from rates_gtr_1 import cases
from pyapi.swxml import Parse, SetValue, PrivateData, EvalXPath, RemoveNode, GetValue, GetAttribute, GetValues
from pyapi.deal import CompleteSubmittedDeal
from pyapi.mwxml.mwcancellation import cancellation
from pyapi.mwxml.mwSinkQuery import *
from pyapi.mwxml.mwReportingStatusQuery import *

class TestCheckReports(TestReportingBase):
    global FAILS
    users = { 'sender'        : 'SRTbankAdapi1_DF1',
              'receiver'      : 'SRTbankBdapi1_DF1',}

    path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_STUB_FLOAT_ONLY.xml.swdml.xml}}'

    def testNewDirectDeal(self):
        """ Test reports are generated for a New DirectDeal """
        try:
            self.sender.defaultLE, self.receiver.defaultLE = 'SRTBKLEA_REP', 'SRTBKLEB_REP'
            self.setRCP(self.sender, self.receiver)
            
            #print self.sender.userName
            #print Print(self.sender.pd)
            with SetDFData(self, every='Yes if RCP'):   # Sets specific reporting details in users pd
                #print Print(self.sender.pd)
                # A submits as RCP then withdraws
                deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.extArgs({'submitOnly': False}))
                
                self.delayForReports()
                
                # Scenario 1: Checking all expected reports (Baseline) against all actual reports
                print 'Test1'
                kwargs = {'baseline': r'\\filerc-wyn\robots\Logs\UKMSERVDPC085\Reports\pyCheckReports_Baseline3.csv'}
                self.compareDFReportingDetails(self.sender, deal['dealId'], **kwargs)

                # Scenario 1: Checking all expected reports (Baseline) against all actual reports
                print 'Test2'
                kwargs = {'baseline': r'\\filerc-wyn\robots\Logs\UKMSERVDPC085\Reports\pyCheckReports_Baseline2.csv'}
                self.compareDFReportingDetails(self.sender, deal['dealId'], **kwargs)

                # Scenario 1: Checking all expected reports (Baseline) against all actual reports
                print 'Test3'
                kwargs = {'baseline': r'\\filerc-wyn\robots\Logs\UKMSERVDPC085\Reports\pyCheckReports_Baseline.csv'}
                self.compareDFReportingDetails(self.sender, deal['dealId'], **kwargs)
                
                # Scenario 2: Does a report get generated which matches specific fields specified

        except Exception, e:
            pass
            
        finally:
            self.outputRepCompFailures()
                
if __name__ == "__main__":
    main_test()
