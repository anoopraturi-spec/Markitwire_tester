"""API test script for Bug 30276"""

from pyapi.util import *
from pyapi.deal import CompleteDirectDeal, CompletePositionChange, CompletePostTradeEvent



class TestBug30276(PyAPITestCase):
    """"Position Change rounding issue test"""

    community_id = 43
    users_config = {
        'mcas': ['Equity Index Option']
    }
    users = {'sender'  : 'bankAdapi1',
             'receiver': 'bankBdapi1'}

    def testPositionChangePrecision(self):
        """Tests a positionChange on a deal where there are rounding issues"""
        path = '{{sample_trades/valid/swdml/4.9/Equity_Index_Option/bug30276.xml.swdml.xml}}'

        posChangeXml = """<?xml version="1.0"?>
<PositionChange xmlns="http://www.fpml.org/2010/FpML-4-9" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.fpml.org/2010/FpML-4-9 swdml-eqdmain-4-9.xsd">
  <tradeDate>2009-06-11</tradeDate>
  <positionChangeType>Increase</positionChangeType>
  <equity>
    <equityOption>
      <numberOfOptions>20</numberOfOptions>
      <newNumberOfOptions>1020</newNumberOfOptions>
      <equityPremium>
        <payerPartyReference href="partyA"/>
        <receiverPartyReference href="partyB"/>
        <paymentAmount>
          <currency>HKD</currency>
          <amount>5.60</amount>
        </paymentAmount>
        <paymentDate>2009-06-12</paymentDate>
        <pricePerOption>
          <currency>HKD</currency>
          <amount>0.28</amount>
        </pricePerOption>
      </equityPremium>
    </equityOption>
  </equity>
</PositionChange>"""

        for fn in CompletePositionChange, CompletePostTradeEvent:
            # Load deal, address it and submit it
            deal = CompleteDirectDeal(self.sender, self.receiver, path)
            # Take the position change to completion
            fn(self.sender, self.receiver, deal['sender'], posChangeXml)

if __name__ == "__main__":
    PyAPITestProgram()
