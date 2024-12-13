"""Test case for unilateral data updates"""

from operator import itemgetter

from pyapi.util import *
from pyapi.swxml import PrivateData
from pyapi.deal import CompleteDirectDeal, CompleteAmendment
from pyapi.mwxml.mwSinkUpdate import *

class TestUnilateralUpdate(PyAPITestCase):

    users = {'receiver': 'onb_unilateral_update_receiver',
             'sender': 'onb_unilateral_update_sender',
             # we need 2 additional senders with unilateral amend permissions
             'outgoing1': 'onb_unilateral_update_sender1',
             'outgoing2': 'onb_unilateral_update_sender2'}

    def testBug41828(self):
        deal = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_IRS_JPY_VANILLA_PAY_WITH_BREAK_2000_ISDA.xml.swdml.xml}}'
        deal = CompleteDirectDeal(self.outgoing1, self.receiver, deal)

        deal['sender'] = self.outgoing1.DealUpdate(deal['sender'], SinkUpdate(swPrivateData(swAdditionalField={'sequence':1,'text':'Foo'})))
        deal['sender'] = self.outgoing2.DealUpdate(deal['sender'], SinkUpdate(swPrivateData(swPrivateDealSinkConfirmation='1')))
        # Second update should succeed
        self.outgoing1.DealUpdate(deal['sender'], SinkUpdate(swPrivateData(swAdditionalField={'sequence':1,'text':'Bar'})))

    def testBug41828_2(self):
        deal = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_IRS_JPY_VANILLA_PAY_WITH_BREAK_2000_ISDA.xml.swdml.xml}}'
        dealId = CompleteDirectDeal(self.outgoing1, self.receiver, deal)['dealId']

        self.outgoing1.DealSinkUpdatePrivateData(dealId, 1, -1, 1, SinkUpdate(swPrivateData(swAdditionalField={'sequence':1,'text':'Foo'})))
        self.outgoing2.DealSinkUpdatePrivateData(dealId, 1, -1, 1, SinkUpdate(swPrivateData(swPrivateDealSinkConfirmation='1')))
        # Second update should succeed
        self.outgoing1.DealGetVersionHandle(dealId, -1, -1, -1)
        self.outgoing1.DealSinkUpdatePrivateData(dealId, 1, -1, 1, SinkUpdate(swPrivateData(swAdditionalField={'sequence':1,'text':'Bar'})))

    def assertAdditionalField1(self, who, dvh, expected):
        swml = who.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
        self.assertNotEqual(swml.find('<swAdditionalField fieldName="Additional Field 1" sequence="1">%s</swAdditionalField>' % expected), -1)

    def testMWDEV28076(self):
        """ Verify that unilateral data for non-picked up side is correct post withdraw """
        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_IRS_JPY_VANILLA_PAY_WITH_BREAK_2000_ISDA.xml.swdml.xml}}'
        sender, receiver = self.outgoing1, self.receiver

        def Pickup(deal):
            deal['receiver'] = receiver.DealPickup(deal['receiver'], receiver.pd)
            deal['sender'] = sender.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_AwaitingCptyAction})['dvh']
            return deal

        def Withdraw(deal):
            deal['receiver'] = receiver.DealWithdraw(deal['receiver'])
            deal['sender'] = sender.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Cancelled'})['dvh']
            return deal

        # Complete a deal with additional field 1 set
        seq = lambda text: {'sequence': 1, 'text': text}
        sender.pd = PrivateData(sender, swAdditionalField=seq('Sender1'))
        receiver.pd = PrivateData(receiver, swAdditionalField=seq('Receiver1'))
        major1 = CompleteDirectDeal(sender, receiver, path)

        # Create and withdraw an amendment where both have additional field 1 set to something new
        sender.pd.swAdditionalField, receiver.pd.swAdditionalField = seq('Sender2'), seq('Receiver2')
        major2 = Withdraw(Pickup(CompleteAmendment(sender, receiver, major1['sender'], '', submitOnly=True)))

        # From here on, we do not specify the value for Additional Field 1, it should be
        # carried forward from the last not-withdrawn major (major 1 in this case)
        sender.pd, receiver.pd = PrivateData(sender), PrivateData(receiver)
        for i in xrange(2):
            deal = CompleteAmendment(sender, receiver, major1['sender'], '', submitOnly=True)

            # Must be correct both before and after pickup
            self.assertAdditionalField1(sender, deal['sender'], 'Sender1')
            self.assertAdditionalField1(receiver, deal['receiver'], 'Receiver1')
            Pickup(deal)
            self.assertAdditionalField1(sender, deal['sender'], 'Sender1')
            self.assertAdditionalField1(receiver, deal['receiver'], 'Receiver1')
            Withdraw(deal)

        # If we now uniamend major 1, another amendment should pick up its new private data
        updXml = SinkUpdate(swPrivateData(swAdditionalField=seq('Receiver1New')))
        major1['receiver'] = self.receiver.DealUpdate(major1['receiver'], updXml)
        deal = CompleteAmendment(sender, receiver, major1['sender'], '', submitOnly=True)
        self.assertAdditionalField1(receiver, deal['receiver'], 'Receiver1New')
        # You cannot uniamend an earlier major until after you have picked up the later PTE,
        # so we don't need to worry about the entities previous version being incorrect
        # locally (see MWDEV-32852 commentary)
        updXml = SinkUpdate(swPrivateData(swAdditionalField=seq('foo')))
        self.assertAPIError(self.receiver.DealUpdate, (major1['receiver'], updXml), swig_pyapi.SWERR_ActionNotYetAvailable)

    def _testBug38120(self):
        """This test is here mostly because onb_unilateral_update_sender
        happens to have SWML.HidePrivate permission set"""
        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_USD_AUTOCLEAR.xml.swdml.xml}}'
        deal = CompleteDirectDeal(self.sender, self.receiver, path, submitOnly=True)
        # Fails with "element 'swNegotiationParties' is not allowed for content model '(swTrader+,swBroker?)'"
        self.sender.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])

    def assertUpdatePD(self, error, user, dvh, *args, **kwargs):
        su = SinkUpdate(*args, **kwargs)
        self.assertAPIError(user.DealUpdate, (dvh, su), error)

        id, major, private, side = user.DealGetIDVersionsAndSide(dvh)
        self.assertAPIError(user.DealSinkUpdatePrivateData, (id, major, private, side, su), error)

    def testUnilateralUpdate(self):
        # Send from receiver account that doesn't have default book set:
        # Bug 42466 - issue 1 (draft without private data):
        self.sender.pd = PrivateData()
        self.receiver.pd = PrivateData()
        path = '{{sample_trades/valid/swdml/4.9/Equity_Share_Swap/1859273_SWDML.xml.swdml.xml}}'
        deal = CompleteDirectDeal(self.receiver, self.sender, path, isDraft=True)

        # Update PD of trade not assigned to a book:
        self.assertUpdatePD(swig_pyapi.SWERR_ActionUnavailable, self.receiver, deal['sender'])

        # Bug 42466 - issue 2 (tc_client draft trade not visible from PyAPI):
        # first two ids are submitted by PyAPI, last one is from tc_client
        #for dealId in [1867702, 1867698, 1867566]:
        #    print 'Trying %s' % dealId
        #    self.receiver.DealGetVersionHandle(dealId, -1, -1, -1)
        self.sender.pd = '<PrivateData><swPrivateTradeId>123</swPrivateTradeId></PrivateData>'
        deal = CompleteDirectDeal(self.sender, self.receiver, path, submitOnly=True)
        del self.sender.pd

        # Update without having permissions for it:
        self.assertUpdatePD(swig_pyapi.SWERR_PermissionError, self.sender, deal['sender'],
                            swPrivateData(swPrivateTradeId='12345'))

        # Bug 42448 (InternalError when trying to update using other side's DVH):
        # self.receiver.DealUpdate(deal['sender'], SinkUpdate())

        # Update before pickup:
        self.assertUpdatePD(swig_pyapi.SWERR_ActionUnavailable, self.receiver, deal['receiver'])

        # Pickup without book:
        self.assertAPIError(self.receiver.DealPickup, (deal['receiver'], PrivateData()), swig_pyapi.SWERR_InvalidXML,
                            lambda ex: 'Book is required' in ex.specifics)

        # Pickup with book the user doesn't have permissions for:
        self.assertAPIError(self.receiver.DealPickup, (deal['receiver'], PrivateData(swTradingBookId='Book5')), swig_pyapi.SWERR_InvalidXML)

        # Pickup with invalid book:
        self.assertAPIError(self.receiver.DealPickup, (deal['receiver'], PrivateData(swTradingBookId='asdf')), swig_pyapi.SWERR_InvalidXML)

        deal['receiver'] = self.receiver.DealPickup(deal['receiver'], PrivateData(self.receiver))

        # Bug 42650: Update with book the user doesn't have permissions for
        self.assertUpdatePD(swig_pyapi.SWERR_PermissionError, self.receiver, deal['receiver'], swPrivateData(swTradingBookId='Book5'))

        # Update with invalid book:
        self.assertUpdatePD(swig_pyapi.SWERR_PermissionError, self.receiver, deal['receiver'], swPrivateData(swTradingBookId='asdf'))

        # Update with invalid currency
        self.assertUpdatePD(swig_pyapi.SWERR_InvalidDeal, self.receiver, deal['receiver'], swPrivateData(swBrokerageAmount(amount=11, currency='ASDF')))

        # Update booking state when it's 'pending':
        self.assertUpdatePD(swig_pyapi.SWERR_ActionUnavailable, self.receiver, deal['receiver'], swPrivateData(swPrivateBookingState='released'))

        deal['receiver'] = self.receiver.DealAffirm(deal['receiver'], '', PrivateData(), '')
        deal['receiver'] = self.receiver.DealRelease(deal['receiver'], PrivateData())

        # Update booking state with 'done' value, which can't be set manually:
        self.assertUpdatePD(swig_pyapi.SWERR_InvalidDeal, self.receiver, deal['receiver'], swPrivateData(swPrivateBookingState='done'))

        # Update disabled fields:
        for f in ('swClearingBatchId', 'swMarginRunPreference'):
            self.assertUpdatePD(swig_pyapi.SWERR_InvalidDeal, self.receiver, deal['receiver'], swPrivateData(**{f: '1'}))

        # Bug 42633 (Update fields not having permissions for them:)
        for f in ('swInterOpTradeId', 'swOtherPartyInterOpTradeId'):
            self.assertUpdatePD(swig_pyapi.SWERR_PermissionError, self.receiver, deal['receiver'], swPrivateData(**{f: '1'}))

        # Update with Batch Id field, which is not present in Equity Share Swap:
        self.assertUpdatePD(swig_pyapi.SWERR_InvalidDeal, self.receiver, deal['receiver'], swPrivateData(swBatchId = "37415"))

        # Swaption - Update PD for not permitted product:
        path =  '{{sample_trades/valid/swdml/3.0/Swaption/SWAPTION_USD_BUY_PAYERS.xml.swdml.xml}}'
        deal = CompleteDirectDeal(self.sender, self.receiver, path, submitOnly=True)
        deal['receiver'] = self.receiver.DealPickup(deal['receiver'], PrivateData(self.receiver))
        self.assertUpdatePD(swig_pyapi.SWERR_PermissionError, self.receiver, deal['receiver'])

        # IRS - Clearing permissions
        path = '{{sample_trades/valid/swdml/3.0/SingleCurrencyInterestRateSwap/Notifications_IRS_3_0.xml.swdml.xml}}'
        deal = CompleteDirectDeal(self.sender, self.receiver, path, submitOnly=True)
        deal['receiver'] = self.receiver.DealPickup(deal['receiver'], PrivateData(self.receiver))
        deal['receiver'] = self.receiver.DealAffirm(deal['receiver'], '', PrivateData(), '')
        deal['receiver'] = self.receiver.DealRelease(deal['receiver'], PrivateData())

        # receiver has no Clear permission:
        self.assertUpdatePD(swig_pyapi.SWERR_PermissionError, self.receiver, deal['receiver'], swPrivateData(swSendForClearing=True))

        # Receiver has Clear.Batch permission - not implemented
        #self.assertUpdatePD(swig_pyapi.SWERR_PermissionError, self.receiver, deal['receiver'], swPrivateData(swSendForClearing=True, swClearingBatchId='12345')))

        # outgoing2 is not permitted for LE - shouldn't be able to update swSendForClearing:
        dvh = self.outgoing2.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})['dvh']
        self.assertUpdatePD(swig_pyapi.SWERR_PermissionError, self.outgoing2, dvh, swPrivateData(swSendForClearing=True))

        # outgoing1 has no Clear.Batch permission - not implemented
        #self.assertUpdatePD(swig_pyapi.SWERR_PermissionError, self.outgoing1, dvh, swPrivateData(swSendForClearing='false', swClearingBatchId='12345')))

        # outgoing1 has Clear permission
        self.outgoing1.DealUpdate(dvh, SinkUpdate(swPrivateData(swSendForClearing=True)))


if __name__ == "__main__":
    print 'Some cases disabled pending bug fixes: Bug 42448, Bug 42466'
    PyAPITestProgram()
