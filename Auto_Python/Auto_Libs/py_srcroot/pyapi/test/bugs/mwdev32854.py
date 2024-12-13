from pyapi.util import *
from pyapi.deal import CompleteDirectDeal, CompleteNovationDeal
from pyapi.swxml import *
from test_common import *

# MWDEV-32854 - DF - Remaining initiated novation direction swaping.
class TestMWDEV32854(PyAPITestCase):

    community_id = 113
    users_config = {'num_banks_le': 2, 'permissions': ['SingleSidedDeal.Trade']}
    users = {'outgoing': 'bankAdapi1',
             'outgoing2': 'singlesidedAssu1',
             'remaining': 'bankBdapi1',
             'remaining2': 'bankBdapi2',
             'incoming': 'bankCdapi1'}

    cases = make_test_cases(
        fields=['sender',    'receiver', 'is4way'],
        cases=[('outgoing',  'remaining', False),
               ('remaining', 'outgoing2', False),
               ('outgoing',  'remaining', True),
               ('remaining', 'outgoing2', True)])
    @gen_curried_tests(case=cases)
    def testMWDEV32854(self, case):
        path = '{{sample_trades/valid/swdml/3.0/Swaption/SWAPTION_USD_BUY_PAYERS.xml.swdml.xml}}'
        sender, receiver, is4way = case
        sender, receiver = getattr(self, sender), getattr(self, receiver)
        override = {'swManualConfirmationRequired': 'true'} if receiver.singleSided else {}

        deal = CompleteDirectDeal(sender, receiver, path, override=override)
        outgoing, remaining = (sender, receiver) if not receiver.singleSided else (receiver, sender)
        deal = CompleteNovationDeal(outgoing, self.incoming, remaining, (deal['sender'], ''),
                        self.remaining2 if is4way else None)

        swml = Parse(remaining.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['newdeal']['remaining']))

        newDealRP = GetAttribute(swml, '//swml:novation/swml:remainingParty', 'href')
        newDealEE = GetAttribute(swml, '//swml:novation/swml:transferee', 'href')
        newDealOR = GetAttribute(swml, '//swml:novation/swml:transferor', 'href')
        if is4way:
            newDealRP2 = GetAttribute(swml, '//swml:novation/swml:otherRemainingParty', 'href')

        self.assertEqual(newDealEE, '#partyB' if outgoing.singleSided else '#partyA')
        self.assertEqual(newDealRP, '#partyA' if outgoing.singleSided and not is4way else '#partyB' if not is4way else '#partyD')
        self.assertEqual(newDealOR, '#partyC')
        if is4way:
            self.assertEqual(newDealRP2, '#partyA' if outgoing.singleSided else '#partyB')

if __name__ == "__main__":
    PyAPITestProgram()
