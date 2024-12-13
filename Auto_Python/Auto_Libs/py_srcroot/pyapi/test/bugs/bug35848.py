"""Super transfer users should not be able to transfer New-Match trades."""

from pyapi.util import *
from pyapi.swxml import Parse, GetValue, GetNodes
from pyapi.deal import CompleteDirectDeal

SWDML = '{{sample_trades/valid/swdml/3.0/SingleCurrencyInterestRateSwap/GBP_ADDLPAY_bug35848.xml.swdml.xml}}'

class TestBug33318(PyAPITestCase):

    community_id = 66
    users_config = {
        'interop_perms': [('EUA', 'BKA')],
        'interop_users': ['receiver'],
        'ai_users': ['sender']
    }
    users = {'sender': 'bankAdapi1',
             'receiver': 'enduserAeut1'}

    def testBug35848_interop(self):
        """ submit a new interoperable trade for matching with 5 additional payments (max allowed) """

        # deal booked against interoperable participant
        # Submit only as sender is AI
        deal = CompleteDirectDeal(self.sender, self.receiver, SWDML,
                override={'//swml:swTradeHeader/swInteroperable': 'true'})
        # check SWML has 5 additional payments and the type of each one
        swml = Parse(self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender']))
        addtlPayments = GetNodes(swml, "additionalPayment")
        expectedTypes = ["UpfrontFee", "AmendmentFee", "PartialTermination", "AmendmentFee", "PartialTermination"]
        for paymentNode, expectedType in zip(addtlPayments, expectedTypes):
            self.assertEqual(expectedType, GetValue(paymentNode, 'paymentType'))
        # check interoperable flag in SWML
        self.assertEqual(GetValue(swml, "swInteroperable"), "true")


if __name__ == "__main__":
    PyAPITestProgram()
