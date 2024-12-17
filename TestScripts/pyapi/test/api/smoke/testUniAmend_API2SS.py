# A pyapi implementation of QTP Smoke v3.0 test UniAmend_API2SS

from pyapi.util import *
from datetime import date, timedelta
import calendar
from pyapi.swxml import SetValue, GetValue
from pyapi.deal import CompleteDirectDeal
from pyapi.mwxml.mwPrivateData import *
from pyapi.mwxml.mwSinkQuery import *
from pyapi.mwxml.mwSinkUpdate import *

ess_direct_deal = '{{M:\MarkitWire_QTP\TradeData\SWDML\EquityShareSwap\4.9\Smoke_4.9_ESS_SWDML_swPaymentDateOffset_noIA.xml.swdml.xml}}'

class Test__UniAmend_API2SS(PyAPITestCase):

    if os.environ.get('SW_CLIENTFACING', 'no') == 'no':
        # host is not client facing, probably a TnH env
        users = {'sender':     'MWTESTbankCdapi2',
                 'receiver':   'MWTESTsinglesidedAssu1',
                 'ds_sender':  'MWTESTbankCds1'}
                     #senderLE       #receiverLE
        leSets = [ ( 'MWTESTBKLEC1', 'MWTESTSSLEA1' ),]
    else:
        users = {'sender':     'MWTESTbankCdapi2',
                 'receiver':   'MWTESTsinglesidedAssu1',
                 'ds_sender':  'MWTESTbankCds1'}
                     #senderLE       #receiverLE
        leSets = [ ( 'MWTESTBKLEC1', 'MWTESTSSLEA1_SSP' ),]
    
    def testUniAmend_API2SS(self):
        """
        MWTestName = UniAmend_API2SS
        MWTestDescription = 
        MWTestProcess = Exported\Smoke\ALL_ENV\UniAmend_API2SS.txt
        MWUserMap = Smoke\ALL_ENV_UserMap\SV2_DAPI2SS.txt
        MWTestData = SWDML\EquityShareSwap\4.9\Smoke_4.9_ESS_SWDML.xml
        """
        for les in self.leSets:
            self.sender.defaultLE, self.receiver.defaultLE = les
            salesCredit = '40000'
            privTradeId = 'TEST16'
            deal = CompleteDirectDeal(self.sender, self.receiver, ess_direct_deal, submitOnly=True)[0]
            self.sender.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_DealUpdated, 'newStateStr': 'Sent'})
            self.sender.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_AwaitingCptyAction, 'newStateStr': 'Pending'})
            self.sender.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_DealUpdated, 'newStateStr': 'Done'})
            
            deal['ds_sender'] = self.ds_sender.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_DealUpdated, 'newStateStr': 'Done'})['dvh']
            self.ds_sender.DealUpdatePrivateData(deal['ds_sender'], SinkUpdate(swPrivateData(swSalesCredit=salesCredit, swPrivateTradeId=privTradeId)))
            deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_DealUpdated, 'newStateStr': 'Done'})['dvh']
            
            deal['sender'] = self.sender.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
            swml = self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])        
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swSalesCredit'), salesCredit)
            self.assertEqual(GetValue(swml, '//swml:swPrivateData/swml:swPrivateTradeId'), privTradeId)
            
            deal['sender'] = self.sender.DealRelease(deal['sender'], "<PrivateData/>")
        
if __name__ == "__main__":
    main_test()
