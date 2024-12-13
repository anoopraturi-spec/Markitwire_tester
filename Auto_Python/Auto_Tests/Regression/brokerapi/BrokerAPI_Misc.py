# A pyapi implementation of QTP Process Sheet: c:\Perforce\testing\MarkitWire_QTP\TestProcesses\BAPI_API2API_Misc_Processes.xls

from pyapi.util import *
from auto_testbase import *
from auto_tradedata import *

class Test__BrokerAPI_Misc(AutoTestBase):
    """ These tests correspond to ALM tests root\QTPTests\00 RegressionTestsByStream\Rates\BAPI\BAPI_Rates
    """
    auto_community_id = 'SRT'
    users = {'broker':           'brokerAbr1_bamisc',
             'sender':           'bankAdapi1_bamisc',
             'sender2':          'bankAdapi2_bamisc',
             'ds_sender':        'bankAds1_bamisc',
             'receiver':         'bankBdapi1_bamisc',
             'receiver2':        'bankBdapi2_bamisc',
             'ds_receiver':      'bankBds1_bamisc'}
    les = {'receiverALE':        'BKLEA1',
           'receiverBLE':        'BKLEB1'}

    permissionFiles = [os.path.join(MARKITWIRE_QTP_PATH, 'TestPermissions', 'Regression', 'pyapi', 'BrokerAPI_Misc_PartSetup.txt'),]
    permissionDelay = 30

    rates_trades = getattr(TradeFiles, 'rates_swbml')

    @gen_curried_tests(trade=rates_trades)
    def testBrokerAPI_Misc_Test1(self, trade):
        """
        MWTestName = 
        MWTestProcess = 
        """
        self.log.info(self)
        pass
        #print trade, '-->', deal['dealId']
            
if __name__ == "__main__":
    run_autotest()
