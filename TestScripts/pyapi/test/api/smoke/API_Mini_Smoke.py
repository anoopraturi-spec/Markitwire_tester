#An initial placeholder for the API only Mini Smoke test

from pyapi.util import *
from datetime import date, timedelta
import calendar
from pyapi.swxml import SetValue
from pyapi.deal import CompleteDirectDeal, CompleteBrokeredDeal, CompleteNovationDeal

irs_direct_deal = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_USD_VANILLA_REC.xml.swdml.xml}}'
ois_direct_deal = '{{sample_trades/valid/swdml/3.0/OIS/OIS_USD_VANILLA_PAY.xml.swdml.xml}}'
eso_brokered_deal = '{{sample_trades/valid/swbml/4.9/Equity_Share_Option/ESO_AEJ.xml.swbml.xml}}'

class TestAPIMiniSmoke(PyAPITestCase):

    users = {'sender':     'SWDWS042bankAdapi1',
             'receiver':   'SWDWS042bankBdapi1',
             'broker':     'SWDWS042brokerAbr1',
             'receiverA':  'SWDWS042bankAdapi1',
             'receiverA2': 'SWDWS042bankAdapi2',
             'receiverB':  'SWDWS042bankBdapi1',
             'outgoing':   'SWDWS042bankAdapi1',
             'remaining':  'SWDWS042singlesidedAssu1',
             'remaining2': 'SWDWS042singlesidedAssu1',
             'incoming':   'SWDWS042bankBdapi1'}
    
    def testDealerAPI_ToRelease(self):
        """
        MWTestName = DealerAPI_ToRelease
        MWTestDescription = API Create deal to Cpty API and both releases the deal
        MWTestProcess = Exported\DealerAPI\DealerAPI_Test4.txt
        MWUserMap = DAPI2DAPI_Users.txt
        MWTestData = SWDML\SingleCurrencyInterestRateSwap\4_2\42_64_30586_CME_AUD.xml.swdml.xml
        """
        CompleteDirectDeal(self.sender, self.receiver, irs_direct_deal)

    def testDealerAPI_Reject(self):
        """
        MWTestName = DealerAPI_Reject
        MWTestDescription = 
        MWTestProcess = Exported\DealerAPI\DealerAPI_Test5.txt
        MWUserMap = DAPI2DAPI_Users.txt
        MWTestData = SWDML\SingleCurrencyInterestRateSwap\4_2\42_64_30586_CME_AUD.xml.swdml.xml
        """
        deal = CompleteDirectDeal(self.sender, self.receiver, irs_direct_deal, submitOnly=True)[0]
        deal['receiver'] = self.receiver.DealReject(deal['receiver'], "Reject Message")
        
    def testDealerAPI_PullWithdraw(self):
        """
        MWTestName = DealerAPI_PullWithdraw
        MWTestDescription = 
        MWTestProcess = Exported\DealerAPI\DealerAPI_Test10.txt
        MWUserMap = DAPI2DAPI_Users.txt
        MWTestData = SWDML\SingleCurrencyInterestRateSwap\4_2\42_64_30586_CME_AUD.xml.swdml.xml
        """
        deal = CompleteDirectDeal(self.sender, self.receiver, irs_direct_deal, submitOnly=True)[0]
        deal['receiver'] = self.receiver.DealPickup(deal['receiver'], "<PrivateData/>")
        deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Pending'})['dvh']
        deal['sender'] = self.sender.DealPull(deal['sender'])
        deal['sender'] = self.sender.DealWithdraw(deal['sender'])
        self.sender.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Withdrawn'})
        self.receiver.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Cancelled'})
        
    def testBAPI2API2API_TransferPrePickUp(self):
        """
        MWTestName = BAPI2API2API_TransferPrePickUp
        MWTestDescription = 
        MWTestProcess = Exported\Transfer_BAPI2API2API_ESO.txt
        MWUserMap = SV2_BAPI_Users.txt
        MWTestData = SWBML\EquityShareOption\4_9\ESO_AmericasPrivate_4.9.xml.swbml.xml
        """
        deal = CompleteBrokeredDeal(self.broker, self.receiverA, self.receiverB, eso_brokered_deal, submitOnly=True)[0]
        deal['receiverA'] = self.receiverA.DealTransfer(deal['receiverA'], "<PrivateData/>", self.receiverA2, 'Please take this deal')
        deal['receiverA2'] = self.receiverA2.waitFor({'dealId':deal['dealId'], 'newState':swig_pyapi.SWDS_PendingBrokeredDeal})['dvh']
        deal['receiverA2'] = self.receiverA2.DealPickup(deal['receiverA2'], "<PrivateData/>")
        deal['receiverB'] = self.receiverB.DealPickup(deal['receiverB'], "<PrivateData/>")
        deal['receiverA2'] = self.receiverA2.DealAcceptAffirm(deal['receiverA2'], "<PrivateData/>")
        deal['receiverB'] = self.receiverB.DealAcceptAffirm(deal['receiverB'], "<PrivateData/>")
        deal['receiverB'] = self.receiverB.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done'})['dvh']
        deal['receiverB'] = self.receiverB.DealRelease(deal['receiverB'], "<PrivateData/>")
        deal['receiverA2'] = self.receiverA2.waitFor({'dealId':deal['dealId'], 'newStateStr':'Done'})['dvh']
        deal['receiverA2'] = self.receiverA2.DealRelease(deal['receiverA2'], "<PrivateData/>")

    def test4WayParNov_API2SS_OIS(self):
        """
        MWTestName = 4WayParNov_API2SS_OIS
        MWTestDescription = 
        MWTestProcess = Exported\4WayParNov_API2SS_OIS.txt
        MWUserMap = SV2_NovA2SS.txt
        MWTestData = SWDML\OIS\3_0\Smoke_OIS001_USD_SWDML30.xml.swdml.xml
        """
        setManualConf = lambda swdml: SetValue(swdml, '//swml:swManualConfirmationRequired', 'true')
        kwArgs = {'override': setManualConf}
        deal = CompleteDirectDeal(self.outgoing, self.remaining, ois_direct_deal, **kwArgs)[0]
        deal = CompleteNovationDeal(self.outgoing, self.incoming, self.remaining, (deal['sender'], ''), self.remaining2, self.remaining.legalEntities[1].BIC, partial=True)

if __name__ == "__main__":
    main_test()
