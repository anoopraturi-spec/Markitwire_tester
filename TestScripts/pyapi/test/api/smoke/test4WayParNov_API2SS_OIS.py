# A pyapi implementation of QTP Smoke v3.0 test 4WayParNov_API2SS_OIS

from pyapi.util import *
from datetime import date, timedelta
import calendar
from pyapi.swxml import SetValue
from pyapi.deal import CompleteDirectDeal, CompleteNovationDeal

ois_direct_deal = '{{M:\MarkitWire_QTP\TradeData\SWDML\OIS\3_0\Smoke_OIS001_USD_SWDML30.xml.swdml.xml}}'

class Test__4WayParNov_API2SS_OIS(PyAPITestCase):

    if os.environ.get('SW_CLIENTFACING', 'no') == 'no':
        # host is not client facing, probably a TnH env
        users = {'outgoing':   'MWTESTbankBdapi5',
                 'remaining':  'MWTESTsinglesidedAssu1',
                 'incoming':   'MWTESTbankCdapi4'}
                     #OutgoingLE     #RemainingLE    #RemainingLE2   #IncomingLE
        leSets = [ ( 'MWTESTBKLEB1', 'MWTESTSSLEA1', 'MWTESTSSLEA2', 'MWTESTBKLEC1' ),]
    else:
        users = {'outgoing':   'MWTESTbankBdapi5',
                 'remaining':  'MWTESTsinglesidedAssu1',
                 'incoming':   'MWTESTbankCdapi4'}
                     #OutgoingLE     #RemainingLE        #RemainingLE2       #IncomingLE
        leSets = [ ( 'MWTESTBKLEB1', 'MWTESTSSLEA1_SSP', 'MWTESTSSLEA2_SSP', 'MWTESTBKLEC1' ),]
    
    def test4WayParNov_API2SS_OIS(self):
        """
        MWTestName = 4WayParNov_API2SS_OIS
        MWTestDescription = 
        MWTestProcess = Exported\Smoke\ALL_ENV\4WayParNov_API2SS_OIS.txt
        MWUserMap = Smoke\ALL_ENV_UserMap\SV2_NovA2SS.txt
        MWTestData = SWDML\OIS\3_0\Smoke_OIS001_USD_SWDML30.xml.swdml.xml
        """
        for les in self.leSets:
            self.outgoing.defaultLE, self.remaining.defaultLE, self.remaining.secondLE, self.incoming.defaultLE = les
        
            deal = CompleteDirectDeal(self.outgoing, self.remaining, ois_direct_deal)[0]
            deal = CompleteNovationDeal(self.outgoing, self.incoming, self.remaining, (deal['sender'], ois_direct_deal), self.remaining, self.remaining.secondLE, partial=True)
        
if __name__ == "__main__":
    main_test()
