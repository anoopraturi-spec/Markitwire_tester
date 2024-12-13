import itertools
from swig_pyapi import *
from pyapi.util import *
from pyapi.deal import CompleteDirectDeal
from pyapi.swxml import GetValues, PrivateData
from pyapi.mwxml.mwSinkQuery import *


# MWDEV-18333 - [pyapi] SWML Generated for a earlier DVH which was
# pending at the time shows swPrivateProcessState of Widthdrawn if
# deal is later withdrawn if the deal is not picked up
class TestViewNotPickedUp(PyAPITestCase):

    users = {'sender':                     'bug30803sender',
             'senderObserverWithoutVNPUT': 'bug30803senderobserver',
             'receiver':                   'bug30803receiver',
             'observerWithoutVNPUT':       'bug30803observer1',
             'observerWithVNPUT':          'bug30803observer2'}

    def assertVisibility(self, deal, who, isPickedUp):
        canSeeNPU = who in ['sender', 'receiver', 'observerWithVNPUT']
        session = self.users[who]
        side = 'sender' if 'sender' in who else 'receiver'
        dvh = deal[side]

        def GetQueryIds(session, qXml):
            return [int(value) for value in GetValues(session.QueryDeals(qXml), 'tradeId')]

        for (npuVisible, puVisible, bookingStates), addKwargs in\
                itertools.product(
                    [# just PU:
                     (False, True, ''),
                     (False, True, SWS_XMLTAG_BKSTATE_EXPT_EXP),
                     # just NPU:
                     (True, False, SWS_XMLTAG_BKSTATE_NOTPICKEDUP),
                     # all deals:
                     (True, True, "%s;%s" % (SWS_XMLTAG_BKSTATE_NOTPICKEDUP,
                                             SWS_XMLTAG_BKSTATE_EXPT_EXP))],
                    [{}, {'AllVersions': 1}]):
            if 'AllVersions' in addKwargs or SWS_XMLTAG_BKSTATE_EXPT_EXP in bookingStates:
                # MWDEV-23544: remove this 'if(...)continue' to reproduce
                continue

            def check():
                if bookingStates:
                    args = [sqPrivateData(swPrivateBookingState=bookingStates)]
                else:
                    args = []
                # Fetch the deal:
                deals = GetQueryIds(session, SinkQuery(
                    *args, tradeId=deal['dealId'], **addKwargs))
                # Validate visibility:
                visible = {True: puVisible, False: npuVisible}[isPickedUp[side]]
                self.assertEqual(
                    deal['dealId'] in deals, visible,
                    ', '.join(map(str, (session.userId, isPickedUp[side], visible,
                                        bookingStates, addKwargs))))
            if not canSeeNPU and npuVisible:
                # no NPU permission and trying to fetch NPU deals
                with AssertAPIError(SWERR_InvalidPermissions):
                    check()
            else:
                check()

        if canSeeNPU or isPickedUp[side]:
            # Should be able to see the deal
            advhs = session.DealGetAllVersionHandles(deal['dealId'], SWS_LATESTVERSION, SWS_MYSIDE)
            # If we see first version (either by canSeeNPU or being the sender),
            # and it's also picked up by receiver, we should see two versions
            expect = 2 if ((canSeeNPU or side == 'sender') and isPickedUp['receiver']) else 1
            self.assertEqual(len(advhs), expect, '%s != %s, %s' % (
                len(advhs), expect, session.userId))
            session.DealGetVersionHandle(deal['dealId'], SWS_LATESTVERSION, SWS_LATESTVERSION, SWS_MYSIDE)
            session.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
        else:
            # Can't see the deal -> SWERR_UnknownDeal
            self.assertAPIError(session.DealGetAllVersionHandles, (deal['dealId'], SWS_LATESTVERSION, SWS_MYSIDE), SWERR_UnknownDeal)
            self.assertAPIError(session.DealGetVersionHandle, (deal['dealId'], 1, SWS_LATESTVERSION, SWS_MYSIDE), SWERR_UnknownDeal)
            self.assertAPIError(session.DealGetSWML, (swig_pyapi.SWML_RECOMMENDED, dvh), SWERR_UnknownDeal)

    def testViewNotPickedUp(self):
        # Sender submits the deal and receiver waits for it
        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_IRS_EUR_2000_ISDA.xml.swdml.xml}}'
        deal = CompleteDirectDeal(self.sender, self.receiver, path, submitOnly=True)

        # Sender and receiver can see the deal. Observers need ViewNonPickedUpTrades to see it
        for who in self.users.keys():
            # picked up only by sender
            self.assertVisibility(deal, who,
                isPickedUp={'sender': True, 'receiver': False})

        # Reciever picks up, sender is notified. Everyone can see it
        deal['receiver'] = self.receiver.DealPickup(deal['receiver'], PrivateData())
        self.sender.waitFor({'newState': SWDS_AwaitingCptyAction, 'dealId': deal['dealId']})

        # Now everyone can see it
        for who in self.users.keys():
            self.assertVisibility(deal, who,
                isPickedUp={'sender': True, 'receiver': True})

        deal['receiver'] = self.receiver.DealAffirm(deal['receiver'],
            '', PrivateData(), 'message')

        # Now it's NPU for sender:
        # MWDEV-23544 uncomment to reproduce
        #for who in self.users.keys():
        #    self.assertVisibility(deal, who,
        #        isPickedUp={'sender': False, 'receiver': True})
        print 'Some QueryDeals NPU checking disabled, pending MWDEV-23544 fix.'


if __name__ == "__main__":
    PyAPITestProgram()
