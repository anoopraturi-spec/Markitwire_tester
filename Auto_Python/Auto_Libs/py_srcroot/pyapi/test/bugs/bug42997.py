import swig_pyapi

from pyapi.util import *
from pyapi.swxml import Parse, ImportFragmentAfter, SetValue
from pyapi.deal import CompleteDirectDeal, CompleteAmendment
from pyapi.mwxml.mwadditionalPayment import MakeAdditionalPayment

class TestBug42997(PyAPITestCase):

    community_id = 92
    users = {'sender': 'bankAdapi1', # ONBbankA
             'receiver': 'bankBdapi1'} # ONBbankB

    def _performPartialTermination(self, deal, notionals, payments):
        def makePmt(amt):
            return str(MakeAdditionalPayment(amt, 'USD', '2011-02-25', ['GBLO','USNY'], 'MODFOLLOWING', 'PartialTermination'))

        swdml = Parse(self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender']))
        for pmt in [makePmt(x) for x in payments]:
            swdml = ImportFragmentAfter(swdml, "//fpml:earlyTerminationProvision", pmt, namespace='fpml')
        for parent, newvalue in (('notionalStepSchedule',notionals[0]), ('fxLinkedNotionalSchedule', notionals[1])):
            swdml = SetValue(swdml, ".//fpml:%s/fpml:initialValue" % parent, newvalue)
        return CompleteAmendment(self.sender, self.receiver, deal['sender'], swdml)

    def testBug42997(self):

        # Run a direct deal to completion.
        path = '{{sample_trades/valid/swdml/4.2/Cross_Currency_Basis_Swap/bug42997_updated.xml.swdml.xml}}'
        deal = CompleteDirectDeal(self.sender, self.receiver, path)

        # Submit a Part-Term amendment to receiver with two p.t. additional payments
        # Notional drops from 12M to 10M
        deal = self._performPartialTermination(deal, ['10000000', '3000000'], [2000000, 12])

        # Try a second PT - the swdml now has 4 add'l payments in total, all PartialTermination.
        # Notional drops further, from 10M to 9M
        self._performPartialTermination(deal, ['9000000', '2500000'], [1000000, 12])

if __name__ == "__main__":
    PyAPITestProgram()
