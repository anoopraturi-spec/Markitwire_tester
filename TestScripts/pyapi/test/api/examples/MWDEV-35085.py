# A pyapi implementation of QTP Issues

from pyapi.util import *
from pyapi.swxml import *
from pyapi.deal import CompleteDirectDeal

trade = '{{M:\MarkitWire_QTP\TradeData\SWDML\SingleCurrencyInterestRateSwap\3_0\30_IRS_MXN_10y_ZCFixedFloat.xml.swdml.xml}}'

class Test__MWDEV_35085(PyAPITestCase):

    users = {'sender':         'SWROBOT05bankAdapi1',
             'senderTransfer': 'SWROBOT05bankAdapi2',
             'receiver':       'SWROBOT05enduserAeut1'}
    
    def x_testMWDEV_35085(self):
        """
        
        """
        self.sender.defaultLE, self.receiver.defaultLE = 'ROBOT05BKLEA1R', 'ROBOT05EULEA1R'
                    
        kwargs = {'submitOnly': True}
        deal = CompleteDirectDeal(self.sender, self.receiver, trade, **kwargs)[0]
        deal['sender'] = self.sender.DealTransfer(deal['sender'], "<PrivateData><swTradingBookId>Book1</swTradingBookId></PrivateData>", self.senderTransfer, 'Please continue this trade')
        deal['senderTransfer'] = self.senderTransfer.waitFor({'dealId':deal['dealId'], 'newStateStr':'Transferred'})['dvh']
        deal['senderTransfer'] = self.senderTransfer.DealPickup(deal['senderTransfer'], "<PrivateData><swTradingBookId>Book1</swTradingBookId></PrivateData>")

    def testMWDEV_35085_1(self):
        """
        
        """
        self.sender.defaultLE, self.receiver.defaultLE = 'ROBOT05BKLEA1R', 'ROBOT05EULEA1R'

        self.senderTransfer.Logout()
        
        kwargs = {'submitOnly': True}
        deal = CompleteDirectDeal(self.sender, self.receiver, trade, **kwargs)[0]
        deal['sender'] = self.sender.DealTransfer(deal['sender'], "<PrivateData><swTradingBookId>Book1</swTradingBookId></PrivateData>", self.senderTransfer, 'Please continue this trade')
        self.senderTransfer.Login()
        #deal['senderTransfer'] = self.senderTransfer.waitFor({'dealId':deal['dealId'], 'newStateStr':'Transferred'})['dvh']
        #deal['senderTransfer'] = self.senderTransfer.DealPickup(deal['senderTransfer'], "<PrivateData><swTradingBookId>Book1</swTradingBookId></PrivateData>")

if __name__ == "__main__":
    main_test()
