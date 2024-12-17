# A pyapi implementation of QTP Smoke v3.0 test 3WayFullNovation_B2A2A_EIO

from pyapi.util import *
from datetime import date, timedelta
import calendar
from pyapi.swxml import SetValue
from pyapi.deal import CompleteBrokeredDeal, CompleteNovationDeal

eio_brokered_deal = '{{M:\MarkitWire_QTP\TradeData\SWBML\EquityIndexOption\4_9\EIO_AmericasISDA2009_4.9.xml.swbml.xml}}'

class Test__3WayFullNovation_B2A2A_EIO(PyAPITestCase):

    if os.environ.get('SW_CLIENTFACING', 'no') == 'no':
        # host is not client facing, probably a TnH env
        users = {'broker':     'MWTESTbrokerAbr3',
                 'outgoing':   'MWTESTbankAdapi4',
                 'remaining':  'MWTESTbankBdapi4',
                 'incoming':   'MWTESTbankCdapi3'}
    else:
        users = {'broker':     'MWTESTbrokerAbra3',
                 'outgoing':   'MWTESTbankAdapi4',
                 'remaining':  'MWTESTbankBdapi4',
                 'incoming':   'MWTESTbankCdapi3'}
    
    def test3WayFullNovation_B2A2A_EIO(self):
        """
        MWTestName = 3WayFullNovation_B2A2A_EIO
        MWTestDescription = 
        MWTestProcess = Exported\Smoke\ALL_ENV\3WayFullNovation_B2A2A_EIO.txt
        MWUserMap = Smoke\ALL_ENV_UserMap\SV2_Nov.txt
        MWTestData = SWBML\EquityIndexOption\4_9\EIO_AmericasISDA2009_4.9.xml.swbml.xml
        """
                       #BrokerLE       #OutgoingLE     #RemainingLE    #IncomingLE
        for les in [ ( 'MWTESTBRLEA1', 'MWTESTBKLEA1', 'MWTESTBKLEB1', 'MWTESTBKLEC1' ),]:
            ignore, self.outgoing.defaultLE, self.remaining.defaultLE, self.incoming.defaultLE = les
        
            deal = CompleteBrokeredDeal(self.broker, self.outgoing, self.remaining, eio_brokered_deal)[0]
            deal = CompleteNovationDeal(self.outgoing, self.incoming, self.remaining, (deal['receiverA'], ''), partial=False)
        
if __name__ == "__main__":
    main_test()
