#Written by vpatel/jdriver to reproduce bug 41433.

import swig_pyapi
import pyapi.swxml

from pyapi.util import *
from pyapi.swxml import Parse, ImportFragmentAfter, ImportFragmentBefore, RemoveNode, SetValue, SetValues, GetValue, PrivateData
from pyapi.deal import CompleteDirectDeal, CompleteAmendment
from pyapi.mwxml.mwadditionalPayment import MakeAdditionalPayment

class TestBug41433(PyAPITestCase):

    community_id = 85
    users = {'sender': 'bankAdapi1',
             'receiver': 'bankBdapi1'}

    def testBug41433(self):
        pd = PrivateData()

        # Run a direct deal to completion - note it has two additional payments.
        deal = CompleteDirectDeal(self.sender, self.receiver,  '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/bug41433_deal.xml.swdml.xml}}')

        # Submit a Part-Term amendment to receiver adding an extra additional payment (3)
        swdml = Parse(self.sender.DealGetSWDML(swig_pyapi.SWML_4_2, deal['sender']))
        pmt = MakeAdditionalPayment(56900, 'USD', '2010-09-09', ['GBLO','USNY'], 'MODFOLLOWING', 'PartialTermination')
        pmt.payerPartyReference, pmt.receiverPartyReference = pmt.receiverPartyReference, pmt.payerPartyReference
        swdml = ImportFragmentAfter(swdml, '//fpml:additionalPayment', pmt, namespace='fpml')
        swdml = ImportFragmentAfter(swdml, '//swml:swStub', '<swAmendmentType>PartialTermination</swAmendmentType>', namespace='swml')
        pre_withdraw_dvh = deal['sender']

        # Notional for partial termination must be 'LESS' than original
        oldNotional = GetValue(swdml, ".//fpml:swapStream[1]//fpml:notionalStepSchedule/fpml:initialValue")
        swdml = SetValues(swdml, ".//fpml:swapStream//fpml:notionalStepSchedule/fpml:initialValue", int(oldNotional) - 1)

        dvh = self.sender.SubmitAmendment(pre_withdraw_dvh, swdml, PrivateData(), self.receiver, "")

        # Try to change new add'l payment 3 - should be allowed as this is the 'current' payment
        dvh = self.sender.DealPull(dvh)
        swdml = RemoveNode(swdml, '//fpml:additionalPayment[3]')
        pmt.paymentAmount.amount += 1
        swdml = ImportFragmentAfter(swdml, '//fpml:additionalPayment', pmt, namespace='fpml')
        dvh = self.sender.DealAffirm(dvh, swdml, PrivateData(), '')

        # Now try to also change historic add'l payment 1.
        # This should fail as it is a Partial-Termination.
        dvh = self.sender.DealPull(dvh)
        swdml = RemoveNode(swdml, '//fpml:additionalPayment[1]')
        pmt.paymentDate.unadjustedDate='2010-11-12'
        pmt.paymentAmount.amount = 113261
        swdml = ImportFragmentBefore(swdml, '//fpml:additionalPayment', pmt, namespace='fpml')
        self.assertAPIError(self.sender.DealAffirm, (dvh, swdml, PrivateData(), ''), swig_pyapi.SWERR_InvalidDeal)

        # Withdraw that amendment and start again as a normal 'Amendment'
        # (Can't change amendment-type after initial submission.)
        self.sender.DealWithdraw(dvh)

        # If we change the amendment type to normal 'Amendment' it should then be allowed
        # as 'Amendment' can change any of the additional payments.
        swdml = SetValue(swdml, '//swml:swAmendmentType', 'Amendment')
        CompleteAmendment(self.sender, self.receiver, pre_withdraw_dvh, swdml)

if __name__ == "__main__":
    PyAPITestProgram()
