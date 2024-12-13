import swig_pyapi
import pyapi.swxml

from pyapi.util import *
from pyapi.swxml import Parse, ImportFragmentAfter
from pyapi.deal import CompleteDirectDeal, CompleteAmendment
from pyapi.mwxml.mwadditionalPayment import MakeAdditionalPayment

class TestBug43514(PyAPITestCase):

    community_id = 94
    users = {'sender'  : 'bankAdapi1',
             'receiver': 'bankBdapi1'}

    def testBug43514(self):

        # Run a direct deal to completion.
        path = '{{sample_trades/valid/swdml/4.2/Cross_Currency_IRS/MWDEV_24743_updated.xml.swdml.xml}}'
        deal = CompleteDirectDeal(self.sender, self.receiver, path)

        # Submit an amendment with small notional change
        override={'//fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:initialValue': '9999999',
                  '//fpml:calculationPeriodAmount/fpml:calculation/fpml:fxLinkedNotionalSchedule/fpml:initialValue': '19000000'}
        deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], '', override=override)

        # Complete a Partial Termination with 2 extra additional payments
        def AddPayments(swdml):
            swdml = Parse(swdml)
            for amt in ('12', '2000000'):
                swdml = ImportFragmentAfter(swdml, 'earlyTerminationProvision',
                                            MakeAdditionalPayment(amt, 'USD', '2011-02-25', ['GBLO','USNY'], 'MODFOLLOWING', 'PartialTermination').toxml(), namespace='fpml')
            return swdml
        CompleteAmendment(self.sender, self.receiver, deal['sender'], '', override=AddPayments)

if __name__ == "__main__":
    PyAPITestProgram()
