# A pyapi implementation of QTP Smoke v3.0 test BAPI2API2API_TransferPrePickUp

from pyapi.util import *
from datetime import date, timedelta
import calendar
from pyapi.swxml import *
from pyapi.deal import CompleteBrokeredDeal

eso_brokered_deal = '{{M:\MarkitWire_QTP\TradeData\SWBML\EquityShareOption\4_9\ESO_AmericasPrivate_4.9.xml.swbml.xml}}'

class Test__BAPI2API2API_TransferPrePickUp(PyAPITestCase):

    if os.environ.get('SW_CLIENTFACING', 'no') == 'no':
        # host is not client facing, probably a TnH env
        users = {'broker':     'MWTESTbrokerAbr2',
                 'receiverA':  'MWTESTbankAdapi2',
                 'receiverA2': 'MWTESTbankAdapi3',
                 'receiverB':  'MWTESTbankBdapi2'}
    else:
        users = {'broker':     'MWTESTbrokerAbra2',
                 'receiverA':  'MWTESTbankAdapi2',
                 'receiverA2': 'MWTESTbankAdapi3',
                 'receiverB':  'MWTESTbankBdapi2'}

    def testBAPI2API2API_TransferPrePickUp(self):
        """
        MWTestName = BAPI2API2API_TransferPrePickUp
        MWTestDescription = 
        MWTestProcess = Exported\Smoke\ALL_ENV\BAPI2API2API_TransferPrePickUp.txt
        MWUserMap = Smoke\ALL_ENV_UserMap\SV2_BAPI_Users.txt
        MWTestData = SWBML\EquityShareOption\4_9\ESO_AmericasPrivate_4.9.xml.swbml.xml
        """
                       #BrokerLE       #ReceiverALE    #ReceiverBLE
        for les in [ ( 'MWTESTBRLEA1', 'MWTESTBKLEA1', 'MWTESTBKLEB1' ),]:
            ignore, self.receiverA.defaultLE, self.receiverB.defaultLE = les
                        
            kwargs = {'submitOnly': True}
            deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, eso_brokered_deal, **kwargs)[0]
            deal['receiverA'] = self.receiverA.DealTransfer(deal['receiverA'], "<PrivateData/>", self.receiverA2, 'Please take this deal')
            deal['receiverA2'] = self.receiverA2.waitFor({'dealId':deal['dealId'], 'newState':swig_pyapi.SWDS_PendingBrokeredDeal})['dvh']
            deal['receiverA2'] = self.receiverA2.DealPickup(deal['receiverA2'], "<PrivateData><swTradingBookId>Book1</swTradingBookId></PrivateData>")
            deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], "<PrivateData><swTradingBookId>Book1</swTradingBookId></PrivateData>")
            deal['receiverA2'] = self.receiverA2.DealAcceptAffirm(deal['receiverA2'], "<PrivateData/>")
            deal['receiverB'] = self.receiverB.DealAcceptAffirm(deal['receiverB'], "<PrivateData/>")
            deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done'})['dvh']
            deal['receiverB'] = self.receiverB.DealRelease(deal['receiverB'], "<PrivateData/>")
            deal['receiverA2'] = self.receiverA2.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done'})['dvh']
            deal['receiverA2'] = self.receiverA2.DealRelease(deal['receiverA2'], "<PrivateData/>")

if __name__ == "__main__":
    main_test()
