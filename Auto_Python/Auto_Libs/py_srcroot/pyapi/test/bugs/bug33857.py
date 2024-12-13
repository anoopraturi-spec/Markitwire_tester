""" API test script for Bug 33857. Limited to test of cancelled IRS as the full test would take a long time
and the underlying mechanism is the same in the other cases. """

from pyapi.util import *
from pyapi.swxml import Parse, ImportFragmentAfter
from pyapi.mwxml.mwadditionalPayment import MakeAdditionalPayment
from pyapi.deal import CompleteDirectDeal, CompleteCancellation, CompletePostTradeEvent

class TestBug33857(PyAPITestCase):

    community_id = 63
    users_config = {
        'interop_perms': [('EUB', 'BKA')],
        'interop_users': ['receiverInterop']
    }
    users = {'sender': 'bankAdapi1',          # ONBBankA
             'receiver': 'enduserAeut1',      # ONBenduserA
             'receiverInterop': 'enduserBeut1'} # ONBInteropEndUser

    def impl(self, receiver, interop):
        # Complete and cancel the deal
        path = '{{sample_trades/valid/swdml/3.0/SingleCurrencyInterestRateSwap/MWDEV_20524.xml.swdml.xml}}'
        deal = CompleteDirectDeal(self.sender, receiver, path, override={'swInteroperable': str(interop).lower()})
        swdml = Parse(self.sender.DealGetSWDML(swig_pyapi.SWML_3_0, deal['sender']))
        deal = CompleteCancellation(self.sender, receiver, deal['sender'], '')
        # Amend the cancellation
        pmt = MakeAdditionalPayment(5000, 'EUR', '2010-02-08', ['EUTA'], 'MODFOLLOWING', 'Cancellation', '#')
        pmt.payerPartyReference, pmt.receiverPartyReference = pmt.receiverPartyReference, pmt.payerPartyReference
        swdml = ImportFragmentAfter(swdml, '//fpml:earlyTerminationProvision', pmt, namespace='fpml')
        if interop:
            self.assertAPIError(CompletePostTradeEvent, (self.sender, receiver, deal['sender'], swdml),
                                swig_pyapi.SWERR_ActionUnavailable)
        else:
            swdml = ImportFragmentAfter(swdml, '//swml:swStandardSettlementInstructions',
                                               '<swInteroperable>%s</swInteroperable>' % str(interop).lower(), namespace='swml')
            CompletePostTradeEvent(self.sender, receiver, deal['sender'], swdml)

    def testBug33857_notInterop(self):
        """ check that a non-interoperable trade can be bi-amended when cancelled """
        self.impl(self.receiver, False)

    def testBug33857_interop(self):
        """ check that an interoperable trade can not be bi-amended when cancelled """
        self.impl(self.receiverInterop, True)

if __name__ == "__main__":
    PyAPITestProgram()

