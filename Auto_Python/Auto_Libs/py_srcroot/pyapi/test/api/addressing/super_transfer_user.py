"""Super transfer user tests"""

from swig_pyapi import *

from pyapi.util import *
from pyapi.swxml import GetValue, GetAttribute, EvalXPath, Parse, PrivateData
from pyapi.deal import CompleteDirectDeal
from pyapi.mwxml.mwTransferRecipient import *
from test_common import *

class SwmlChecker(object):
    """Check that STUs transfer operation is recorded, and that STU is recorded as well.

    Because STU is not necessarily a recipient of the trade, we have to take steps to
    make sure that STU is recorded correctly in the SWML.

    This class needs to be mixed into a unittest.TestCase
    """

    def __init__(self):
        self.traderInParties = None

    def getText(self, node):
        nodes = node.childNodes
        data = ""
        for n in nodes:
            if n.nodeType == n.TEXT_NODE:
                data = data + n.data
        return data

    def checkTrader(self, trader):
        userName = GetValue(trader, "swUserName")
        # name could be NNNNbankAdealerapi4 or NNNNbankAtracker1
        if 'dealerapi4' in userName or 'tracker1' in userName:
            self.traderInParties = '#' + trader.get("id")

    def checkParties(self, swml):
        traders = EvalXPath(swml, "//swml:swTrader")
        for trader in traders:
            self.checkTrader(trader)
            if self.traderInParties:
                return

        self.fail()

    def isSuperUserTransfer(self, message):

        # is it stu?
        trader = GetAttribute(message, "swSenderReference", "href")
        if trader != self.traderInParties:
            return False

        # is it a transfer?
        status = GetValue(message, "swMessageStatus")
        if status != "Transfer":
            return False

        # does the message text look right?
        messageText = GetValue(message, "swMessageText")
        return messageText.startswith('Transferred by STU')

    def checkMessages(self, swml):
        """Check that the messages in the SWML contain a transfer by STU"""

        messages = EvalXPath(swml, "//swml:swTraderMessage")
        for message in messages:
            if self.isSuperUserTransfer(message):
                return
        self.fail("No message beginning with the text 'Transferred by STU ....'")

    def checkSwml(self, swmlString):
        """Check that the parties and messages in the SWML are consistent."""

        swml = Parse(swmlString)
        self.checkParties(swml)
        self.checkMessages(swml)

    def checkBook(self, swml, book):
        foundBook = GetValue(swml, "//swml:swPrivateData/swml:swTradingBookId")
        self.assertEqual(foundBook, book)

class TestBase(SwmlChecker):
    """Super transfer user tests"""

    # originally STU had trader perms
    # but then they changed it so that most of the time STU has tracker perms
    community_id = 99
    users_config = {
        'users_permissions': {'stuTrader': ['Transfer.SuperUser', 'PreSendTransfer'],
                              'stuTracker': ['Transfer.SuperUser', 'PreSendTransfer']},
        'revoke_igs': {'stuTrader': ['bkintA1'],
                       'stuTracker': ['bkintA1']},
        'permissions': ['Transfer', 'ViewNonPickedUpTrades'],
        'num_books': 2
    }
    users = {'submitter': 'bankBdapi1',
             'receiver': 'bankAdapi1',
             'transferee': 'bankAdapi2',
             'stuTrader': 'bankAdapi4',
             'stuTracker': 'bankAtk1',
             'transferee2': 'bankAdapi3'}

    def getIG(self):
        return self.community_prefix + 'bkintA1'

    def __init__(self):
        SwmlChecker.__init__(self)

    def createDeal(self):
        # Load deal, address it and submit it
        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_IRS_JPY_VANILLA_PAY_WITH_BREAK_2000_ISDA.xml.swdml.xml}}'
        return CompleteDirectDeal(self.submitter, self.receiver, path, submitOnly=True)

    def submitterRelease(self, dealId):
        subdvh = self.submitter.waitFor({'dealId': dealId, 'newStateStr': 'Done', 'newState': SWDS_AffirmedDeal})['dvh']
        subdvh = self.submitter.DealRelease(subdvh, PrivateData(self.submitter))
        self.submitter.waitFor({'dealId': dealId, 'newStateStr': 'Released'})

    def transfer(self, transferXml, target, pickup, withdraw=False):

        # Load deal, address it and submit it
        deal = self.createDeal()
        pd = PrivateData()

        if pickup:
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], PrivateData(self.receiver))
            pd = "<PrivateData><swTradingBookId>Book2</swTradingBookId></PrivateData>"

        if withdraw:
            # Sender withdraws the deal. STU cannot transfer it.
            deal['sender'] = self.submitter.DealWithdraw(deal['sender'])
            deal['receiver'] = self.receiver.waitFor({'dealId':deal['dealId'], 'newStateStr':'Withdrawn'})['dvh']
            self.assertAPIError(self.stu.DealTransfer, (deal['receiver'], pd, transferXml, ""), swig_pyapi.SWERR_ActionUnavailable)
            return

        # Transfer to transferee
        # We use the receivers dvh because we know the STU is in the same participant.
        studvh = self.stu.DealTransfer(deal['receiver'], pd, transferXml, "")

        if pickup:
            swml = self.stu.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, studvh)
            self.checkBook(swml, 'Book2')

        # this should never be possible for stu after a transfer
        self.assertAPIError(self.stu.DealPickup, (studvh, PrivateData(self.stu)), swig_pyapi.SWERR_ActionUnavailable)

        # if original receiver picked up then they will get an an awaiting close ack
        # so that know to close the deal

        if pickup:
            deal['receiver'] = self.receiver.waitFor({'dealId': deal['dealId'], 'newState': SWDS_AwaitingAcknowledgement, 'newStateStr': 'Pending'})['dvh']
            deal['receiver'] = self.receiver.DealAcknowledge(deal['receiver'])
        elif not pickup and target == self.receiver:
            # in this case the receiver gets the pending notification that any target
            # recipient would usually see
            # handled in the target notifications below
            pass
        else:
            deal['receiver'] = self.receiver.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Pending', 'newState': SWDS_PendingDirectDealWithMe})['dvh']

        # transferee cleanup
        # no pickup necessary as should be picked up when transferred
        pd = PrivateData(target)

        if pickup and target == self.receiver:
            # we can pass the dvh explicitly as target and receiver are the same user
            # all handling has already been dealt with above
            targetdvh = deal['receiver']
        elif pickup:
            targetdvh = target.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Pending', 'newState': SWDS_IncomingTransfer})['dvh']
        else:
            targetdvh = target.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Pending', 'newState': SWDS_PendingDirectDealWithMe})['dvh']

            if target == self.receiver:
                deal['receiver'] = targetdvh

        targetdvh = target.DealPickup(targetdvh, pd)
        swml = target.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, targetdvh)
        targetdvh = target.DealAffirm(targetdvh, swml, pd, "By pyapi")
        targetdvh = target.DealRelease(targetdvh, pd)

        target.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})

        # need to get the SWML to see the negotiation xml - which covers
        # the message action history
        swml2 = target.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, targetdvh)
        self.checkSwml(swml2)

        # submitter cleanup
        self.submitterRelease(deal['dealId'])

    def prePickupTransfer(self, transferXml, target):
        self.transfer(transferXml = transferXml, target = target, pickup = False)

    def prePickupTransferWithdraw(self, transferXml, target):
        self.transfer(transferXml = transferXml, target = target, pickup = False, withdraw = True)

    def postPickupTransfer(self, transferXml, target):
        self.transfer(transferXml = transferXml, target = target, pickup = True)

    def testPostPickupTransfer(self):
        """Tests a deal being transferred by super user after it has been picked up by the original receiver"""
        self.postPickupTransfer(transferXml = self.transferee.userName, target = self.transferee)

    def testPostPickupTransferToContainingGroup(self):
        """Tests a deal being transferred by super user from a member to a group containing the member."""
        self.postPickupTransfer(TransferRecipient(GroupId=self.getIG()), self.transferee)

    def testPostPickupCannotTransferFromReceiverToReceiver(self):
        """ STU should not be able to transfer from someone who has picked up to the same user """
        self.assertAPIError(self.postPickupTransfer, (self.receiver.userName, self.receiver), swig_pyapi.SWERR_ActionUnavailable)

    def testPostPickupCannotTransferFromReceiverToReceiverInGroup(self):
        """The receiver will be removed from the group.
        An error should be raised when receiver tries to pick up the deal after the transfer."""
        # The original self.receiver should not be able to pick up the deal after a transfer if they have already picked up the deal
        self.assertAPIError(self.postPickupTransfer, (TransferRecipient(GroupId=self.getIG()), self.receiver), swig_pyapi.SWERR_ActionUnavailable)

    def testPrePickupCanTransferFromReceiverToReceiver(self):
        """Prior to pickup, there is nothing to distinguish between the possibly large list of initial addressees.
        There is no reason to assume that any of them need special treatment if the trade is transferred to a new group where some of them will now see the trade as a transfer."""
        self.prePickupTransfer(self.receiver.userName, self.receiver)

    def testPrePickupCanTransferFromReceiverToReceiverInGroup(self):
        """Prior to pickup, there is nothing to distinguish between the possibly large list of initial addressees.
        There is no reason to assume that any of them need special treatment if the trade is transferred to a new group where some of them will now see the trade as a transfer."""
        self.prePickupTransfer(TransferRecipient(GroupId=self.getIG()), self.receiver)

    def testPrePickupTransfer(self):
        """Tests a deal being transferred by super-user before it is picked up by the original receiver"""
        self.prePickupTransfer(self.transferee.userName, self.transferee)

    def testPrePickupTransferFromReceiverToReceiverWithdraw(self):
        """Ensure that a withdrawn trade cannot be transferred by the receiver before pickup"""
        self.prePickupTransferWithdraw(self.receiver.userName, self.receiver)

    def testPrePickupTransferFromReceiverToReceiverInGroupWithdraw(self):
        """Ensure that a withdrawn trade cannot be transferred to a group before pickup"""
        self.prePickupTransferWithdraw(TransferRecipient(GroupId=self.getIG()), self.receiver)

    def testPrePickupTransferWithdraw(self):
        """Ensure that a withdrawn trade cannot be transferred by the STU before pickup"""
        self.prePickupTransferWithdraw(self.transferee.userName, self.transferee)

    def testTransferToDone(self):
        """Should be able to transfer a trade up to but not past Done status.  """
        # submit the deal
        deal = self.createDeal()

        # receiver picks up
        deal['receiver'] = self.receiver.DealPickup(deal['receiver'], PrivateData(self.receiver))

        # receiver affirms taking deal to done
        pd = PrivateData(self.receiver)
        swml = self.receiver.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['receiver'])
        deal['receiver'] = self.receiver.DealAffirm(deal['receiver'], swml, pd, "self.receiver affirms")

        # stu now transfers
        studvh = self.stu.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        studvh = self.stu.DealTransfer(studvh, PrivateData(), self.transferee.userName, "")

        # transferee now releases
        pd = PrivateData(self.transferee)
        trandvh = self.transferee.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done', 'newState': SWDS_IncomingTransfer})['dvh']
        trandvh = self.transferee.DealPickup(trandvh, pd)
        trandvh = self.transferee.DealRelease(trandvh, pd)
        self.transferee.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})

        # at this stage it should not be possible for stu to transfer back to X
        studvh = self.stu.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)

        self.assertAPIError(self.stu.DealTransfer, (studvh, PrivateData(), self.receiver.userName, ""), swig_pyapi.SWERR_ActionUnavailable)
        # STU should not be able to transfer a deal which has been released

        # submitter cleanup
        self.submitterRelease(deal['dealId'])

    def playTestBug32817(self):
        """Check that STU can transfer a trade which has already been transferred. """

        # submit the deal but switch direction
        self.submitter, self.receiver = self.receiver, self.submitter
        deal = self.createDeal()

        # stu transfers
        studvh = self.stu.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        studvh = self.stu.DealTransfer(studvh, PrivateData(), self.transferee.userName, "")

        # receiver picks up
        deal['receiver'] = self.receiver.DealPickup(deal['receiver'], PrivateData(self.receiver))

        # stu transfers again
        studvh = self.stu.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)

        studvh = self.stu.DealTransfer(studvh, PrivateData(), self.transferee2.userName, "")

        # new transferee takes the deal to completion
        tran2dvh = self.transferee2.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Pending', 'newState': SWDS_IncomingTransfer})['dvh']
        tran2dvh = self.transferee2.DealPickup(tran2dvh, PrivateData())
        pd = PrivateData(self.transferee2)
        swml = self.transferee2.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, tran2dvh)

        tran2dvh = self.transferee2.DealAffirm(tran2dvh, swml, pd, "self.transferee affirms")
        tran2dvh = self.transferee2.DealRelease(tran2dvh, PrivateData())
        self.transferee2.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})

        # submitter cleanup
        self.submitterRelease(deal['dealId'])

    def transferTwice(self, withPickup):
        """Check that STU can transfer a trade which has already been transferred. """

        # submit the deal
        deal = self.createDeal()

        # receiver transfers
        if withPickup:
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], PrivateData(self.receiver))

        # receiver now transfers
        pd = "<PrivateData><swTradingBookId>Book2</swTradingBookId></PrivateData>"

        deal['receiver'] = self.receiver.DealTransfer(deal['receiver'], PrivateData(), self.transferee.userName, "")

        state = SWDS_PendingDirectDealWithMe
        if withPickup:
            state = SWDS_IncomingTransfer

        trandvh = self.transferee.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Pending', 'newState': state})['dvh']

        # now stu transfers to another recipient
        studvh = self.stu.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)

        studvh = self.stu.DealTransfer(studvh, PrivateData(), self.transferee2.userName, "")

        # new transferee takes the deal to completion
        tran2dvh = self.transferee2.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Pending', 'newState': state})['dvh']
        tran2dvh = self.transferee2.DealPickup(tran2dvh, PrivateData())
        pd = PrivateData(self.transferee2)
        swml = self.transferee2.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, tran2dvh)
        tran2dvh = self.transferee2.DealAffirm(tran2dvh, swml, pd, "self.transferee affirms")
        tran2dvh = self.transferee2.DealRelease(tran2dvh, PrivateData())
        self.transferee2.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})

        # submitter cleanup
        self.submitterRelease(deal['dealId'])

    def testTransferTwice(self):
        """Show that STU can transfer a trade which has already been transferred (pre-pickup case)"""
        self.transferTwice(withPickup = False)

    def testTransferTransferred(self):
        """Show that STU can transfer a trade which has already been transferred (post-pickup case)"""
        self.transferTwice(withPickup = True)

    def stuTransferDraft(self, withTransferPickup):
        """Test that STU can transfer a draft trade - see MWDEV-26312"""
        # NOTE: in this case the 'receiver' actually creates the draft (since the STU users are in his participant)
        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_IRS_JPY_VANILLA_PAY_WITH_BREAK_2000_ISDA.xml.swdml.xml}}'
        deal = CompleteDirectDeal(self.receiver, self.submitter, path, isDraft=True)

        # Transfer draft to another user
        deal['sender'] = self.receiver.DealTransfer(deal['sender'], PrivateData(), self.transferee.userName, "")
        trandvh = self.transferee.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Pending', 'newState': SWDS_IncomingTransfer})['dvh']

        if withTransferPickup:
            trandvh = self.transferee.DealPickup(trandvh, PrivateData(self.transferee))

        # STU transfer it to someone else
        studvh = self.stu.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)

        studvh = self.stu.DealTransfer(studvh, PrivateData(), self.transferee2.userName, "")

        # Original owner loses trade - notified if picked up
        if withTransferPickup:
            trandvh = self.transferee.waitFor({'dealId': deal['dealId'], 'newState': SWDS_AwaitingAcknowledgement, 'newStateStr': 'Pending'})['dvh']
            #trandvh = self.transferee.DealAcknowledge(trandvh)

        # Transferee receives it
        trandvh = self.transferee2.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Pending', 'newState': SWDS_IncomingTransfer})['dvh']

        if withTransferPickup:
            trandvh = self.transferee2.DealPickup(trandvh, PrivateData(self.transferee2))

        # STU transfer it back
        studvh = self.stu.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)

        studvh = self.stu.DealTransfer(studvh, PrivateData(), self.transferee.userName, "")

        # Current owner loses trade - notified if picked up
        if withTransferPickup:
            trandvh = self.transferee2.waitFor({'dealId': deal['dealId'], 'newState': SWDS_AwaitingAcknowledgement, 'newStateStr': 'Pending'})['dvh']
            #trandvh = self.transferee2.DealAcknowledge(trandvh)

        # Transferee receives it
        #trandvh = self.transferee.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Pending', 'newState': SWDS_IncomingTransfer})['dvh']

        #if withTransferPickup:
        #    trandvh = self.transferee.DealPickup(trandvh, PrivateData(self.transferee2))

    @disabled('')
    def testSTUTransferOfDraftWithoutPickups(self):
        self.stuTransferDraft(False)

    def testSTUTransferOfDraftWithPickups(self):
        self.stuTransferDraft(True)

    def ordinaryTransfer(self, pickup, transferee, transferXml = None):
        """Check that ordinary pre and post pickup transfers work OK."""
        # receiver transfers to Y
        if not transferXml:
            transferXml = self.transferee.userName

        deal = self.createDeal()

        # receiver picks up
        if pickup:
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], PrivateData(self.receiver))

        deal['receiver'] = self.receiver.DealTransfer(deal['receiver'], PrivateData(), transferXml, "")

        # transferee cleanup
        # no pickup necessary as should be picked up when transferred
        pd = PrivateData(transferee)

        if pickup:
            trandvh = transferee.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Pending', 'newState': SWDS_IncomingTransfer})['dvh']
        else:
            trandvh = transferee.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Pending', 'newState': SWDS_PendingDirectDealWithMe})['dvh']

        trandvh = transferee.DealPickup(trandvh, pd)
        swml = transferee.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, trandvh)
        trandvh = transferee.DealAffirm(trandvh, swml, pd, "By pyapi")
        trandvh = transferee.DealRelease(trandvh, pd)
        transferee.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Released'})

        # submitter cleanup
        self.submitterRelease(deal['dealId'])

class TestBug30255Trader(TestBase, PyAPITestCase):

    def __init__(self, methodName):
        unittest.TestCase.__init__(self, methodName)
        TestBase.__init__(self)

    def setUp(self):
        PyAPITestCase.setUp(self)
        self.stu = self.stuTrader

    def testAll(self):
        # STU should not be able to transfer from self to self
        self.assertAPIError(self.postPickupTransfer, (self.stuTrader.userName, self.stu), swig_pyapi.SWERR_DealTransferToSelf)

        # test OrdinaryPrePickupTransferToStu
        self.ordinaryTransfer(transferXml = self.stuTrader.userName, transferee = self.stu, pickup = False)

        # test OrdinaryPostPickupTransfer
        self.ordinaryTransfer(pickup = True, transferee = self.transferee)

        # test OrdinaryPrePickupTransfer
        self.ordinaryTransfer(pickup = False, transferee = self.transferee)


class TestBug30255Tracker(TestBase, PyAPITestCase):

    def setUp(self):
        PyAPITestCase.setUp(self)
        self.stu = self.stuTracker

    def __init__(self, methodName):
        unittest.TestCase.__init__(self, methodName)
        TestBase.__init__(self)


if __name__ == "__main__":
    PyAPITestProgram()
