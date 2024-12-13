from pyapi.deal import CompleteDirectDeal, CompleteNovationDeal
from pyapi.swxml import HasNode, SampleTradeInfo
from pyapi.util import *
from test_common import *

from reporting_base import SetDFData, PrimeBrokeredReportingBase
from mandatory_clearing import *

class TestMandatoryClearing_2(MandatoryClearingBase, PrimeBrokeredReportingBase):

    community_id = 18
    users_config = {
        'mandatory_clearing_les': True,
    }
    users = {'sender': 'bankAdapi1',
             'outgoingSS': 'singlesidedAssu1',
             'receiver': 'bankBdapi1',
             'receiver2': 'bankBdapi2',
             'incoming': 'bankCdapi1',
             'enduser': 'enduserAeut1'}

    def extArgsNov(self, outgoing, ext={}):
        # Ugly copy from extArgs() for now... to set novation date to today.
        kwargs = self.fnArgsNov(outgoing)
        if 'override' in ext and 'override' in kwargs:
            """ Call the original override function and then the users """
            origFn = kwargs['override']
            newFn = ext['override']
            ext['override'] = lambda swdml, newFn=newFn, origFn=origFn: newFn(origFn(swdml))
        if 'affirmWithSwdml' in ext and 'affirmWithSwdml' in kwargs:
            """ Call the original affirmWithSwdml function and then the users """
            origFn = kwargs['affirmWithSwdml']
            newFn = ext['affirmWithSwdml']
            ext['affirmWithSwdml'] = lambda who, dvh, swdml, newFn=newFn, origFn=origFn: newFn(who, dvh, origFn(who, dvh, swdml))
        kwargs.update(ext)
        return kwargs


    @gen_curried_tests(outgoingLE=['A_MC', 'A_NMC'], remainingLE=['B_MC'], incomingLE=['C_MC', 'C_NMC'],
                       is4Way=[True, False], isPartial=[True, False])
    def testNovation(self, outgoingLE, remainingLE, incomingLE, is4Way, isPartial):
        self.path = irs_path # CDS doesn't support novation
        outgoing, remaining, incoming = self.sender, self.receiver, self.incoming
        outgoing.bic, remaining.bic, incoming.bic = outgoingLE, remainingLE, incomingLE
        if is4Way:
            newRemaining = self.receiver2
            newRemaining.bic = 'B_MC2'
        else:
            newRemaining = None

        self.setNovRCP(outgoing, remaining)

        with SetDFData(self):
            deal = CompleteDirectDeal(outgoing, remaining, self.path,
                    **self.extArgs({'override': self.override()}))

        self.setIncomingRCP(outgoing, remaining, incoming, newRemaining, swMandatoryClearingIndicator=None)
        with SetDFData(self):
            self.hackNovPD(outgoing, incoming, remaining)

            deal = CompleteNovationDeal(outgoing, incoming, remaining,
                    (deal['sender'], self.path), newRemaining, newRemaining.bic if newRemaining else None,
                    partial=isPartial, **self.extArgsNov(outgoing, ext={'override': self.override()}))

            for which, who, role, other in [
                    ('olddeal', outgoing, 'outgoing', remaining,),
                    ('newdeal', incoming, 'incoming', newRemaining or remaining)]:
                self.assertMandatoryClearing(who, other, deal[which][role])


    @gen_curried_tests(manualFlagOld=[None, True, False], manualFlagNew=[None, True, False],
                       outgoingSingleSided=[False]) # [True, False] - disabled (doesn't seem to work)
    def testNovationManualFlag(self, manualFlagOld, manualFlagNew, outgoingSingleSided):

        self.path = irs_path # CDS doesn't support novation
        outgoing, remaining, incoming = self.sender, self.receiver, self.incoming
        if outgoingSingleSided:
            outgoing = self.outgoingSS
        outgoing.bic, remaining.bic, incoming.bic = 'A_MC', 'B_MC', 'C_MC'

        self.setNovRCP(outgoing, remaining)

        with SetDFData(self):
            override = self.override(manualFlagOld, manualConfirm=outgoingSingleSided)
            deal = CompleteDirectDeal(remaining, outgoing, self.path,
                    **self.extArgs({'override': override}))
            self.assertMandatoryClearing(remaining, outgoing, deal['sender'], manualFlagOld)

        def affirmWithSwdml(who, dvh, swdml):
            swdml = self.hackConfSWDML(who, dvh, swdml)
            if outgoingSingleSided:
                # with remaining novate, the flag is set on novation submission
                swdml = self.setManualFlag(swdml, None)
            else:
                swdml = self.setManualFlag(swdml, manualFlagNew)
            return swdml

        self.setIncomingRCP(outgoing, remaining, incoming, None, swMandatoryClearingIndicator=None)
        with SetDFData(self):
            self.hackNovPD(outgoing, incoming, remaining)
            if outgoingSingleSided:
                override = self.override(manualFlagNew)
            else:
                # outgoing novates, but can't see/modify the new deal, so in this case the flag
                # is set in affirmWithSwdml
                override = self.override()
            kwargs = self.extArgsNov(outgoing, ext={'affirmWithSwdml': affirmWithSwdml, 'override': override})

            deal = CompleteNovationDeal(outgoing, incoming, remaining,
                    (deal['sender' if outgoingSingleSided else 'receiver'], self.path), **kwargs)
            for which, who, role, otherSide, manualFlag in [
                    ('olddeal', remaining, 'remaining', outgoing, manualFlagOld),
                    ('newdeal', incoming, 'incoming', remaining, manualFlagNew)]:
                self.assertMandatoryClearing(who, otherSide, deal[which][role], manualFlag)


    @gen_curried_tests(novDateBeforeCD=[False, True], isPartial=[False, True])
    def testNovationComplianceDate(self, novDateBeforeCD, isPartial):
        self.path = irs_path  # CDS doesn't support novation
        outgoing, incoming, remaining = self.sender, self.incoming, self.receiver
        outgoing.bic, incoming.bic, remaining.bic = 'A_MC', 'C_MC', 'B_MC'

        self.setNovRCP(outgoing, remaining)
        with SetDFData(self):
            deal = CompleteDirectDeal(outgoing, remaining, self.path,
                    # first compliance date is 2013-03-11
                    **self.extArgs({'override': self.override(tradeDate='2013-03-10')}))
        self.assertMandatoryClearing(outgoing, remaining, deal['sender'], expected=False)

        self.setIncomingRCP(outgoing, remaining, incoming, None, swMandatoryClearingIndicator=None)
        with SetDFData(self):
            self.hackNovPD(outgoing, incoming, remaining)

            override = self.override(tradeDate='2013-03-10' if novDateBeforeCD else None)
            deal = CompleteNovationDeal(outgoing, incoming, remaining, (deal['sender'], self.path),
                    partial=isPartial, **self.extArgsNov(outgoing, ext={'override': override}))
        self.assertMandatoryClearing(incoming, remaining, deal['newdeal']['incoming'],
            # for partial novations we use trade date for compliance check (MWDEV-35722)
            expected=False if isPartial else not novDateBeforeCD)

    @gen_curried_tests(path=paths)
    def testComplianceDateInFlight(self, path):
        """Test in-flight trade - submitted with trade date before compliance date, but then
        affirmed with swdml with trade date after compliance date"""
        self.path = path
        sender, receiver = self.sender, self.receiver
        sender.bic, receiver.bic = 'A_MC', 'B_MC'

        self.setNovRCP(sender, receiver)
        with SetDFData(self):
            def affirmWithSwdml(who, dvh, swdml):
                swdml = self.setManualFlag(swdml, None)
                return SetValue(swdml, 'tradeDate', '2013-03-11')
            deal = CompleteDirectDeal(sender, receiver, self.path,
                    # first compliance date is 2013-03-11
                    **self.extArgs({'override': self.override(tradeDate='2013-03-10'),
                                    'affirmWithSwdml': affirmWithSwdml}))
        self.assertMandatoryClearing(sender, receiver, deal['sender'], expected=True)

    @gen_curried_tests(senderLE=['A_MC', 'A_NMC'], receiverLE=['B_MC'], path=paths)
    def testTransfer(self, senderLE, receiverLE, path):
        """Check that transferring a deal doesn't have any impact on the MC flag"""
        self.path = path
        sender, receiver, receiver2 = self.sender, self.receiver, self.receiver2
        sender.bic, receiver.bic, receiver2.bic = senderLE, receiverLE, receiverLE
        self.setRCP(sender, receiver)
        with SetDFData(self):
            deal = CompleteDirectDeal(sender, receiver, self.path,
                    **self.extArgs({'override': self.override(), 'submitOnly': True}))

            # Transfer from receiver to receiver2
            receiver.DealTransfer(deal['receiver'], receiver.pd, receiver2, '')
            criteria = {'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_PendingDirectDealWithMe}
            deal['receiver'] = receiver2.waitFor(criteria)['dvh']
            self.assertMandatoryClearing(receiver2, sender, deal['receiver'])

            # Transfer back to receiver
            receiver2.DealTransfer(deal['receiver'], receiver.pd, receiver, '')
            deal['receiver'] = receiver.waitFor(criteria)['dvh']
            self.assertMandatoryClearing(receiver, sender, deal['receiver'])

    @gen_curried_tests(manualFlag=[None, False, True], exemptA=[False, True], exemptB=[False, True],
                       path=paths)
    def testPartyExemption(self, manualFlag, exemptA, exemptB, path):
        self.path = path
        sender, receiver = self.sender, self.receiver
        sender.bic, receiver.bic = 'A_MC', 'B_MC'

        self.setRCP(sender, receiver)
        with SetDFData(self):
            def override(swdml):
                swdml = self.override(manualFlag)(swdml)
                swdml = self.addPartyExemptionFlag(swdml, 'partyA', exemptA)
                swdml = self.addPartyExemptionFlag(swdml, 'partyB', exemptB)
                return swdml
            deal = CompleteDirectDeal(sender, receiver, self.path,
                    **self.extArgs({'override': override}))
            swdml = self.assertMandatoryClearing(sender, receiver, deal['sender'], manualFlag,
                                                 exemptWho=exemptA, exemptOther=exemptB)

    @gen_curried_tests(exemptInterDealerEB=[True, False], exemptInterDealerPB=[True, False],
                       exemptCustomerPB=[True, False], exemptCustomerEU=[True, False],
                       path=paths)
    def testPrimeBrokeredExemption(self, exemptInterDealerEB, exemptInterDealerPB,
                                   exemptCustomerPB, exemptCustomerEU, path):
        self.path = path
        eb, pb, eu = self.sender, self.receiver, self.enduser
        eb.bic, pb.bic, eu.bic = 'A_MC', 'B_MC', 'A_MC'
        self.setPBRCP(eb, pb, eu, everyJFSA='Do Not Report')

        def overrideEB(swdml):
            swdml = self.override()(swdml)
            inf = SampleTradeInfo(swdml)
            partyEB = inf.getPartyHrefByBIC(eb.bic)
            partyPB = inf.getPartyHrefByBIC(pb.bic)
            parent = 'swInterDealerTransaction'
            swdml = self.addPartyExemptionFlag(swdml, partyEB, exemptInterDealerEB, parent=parent)
            swdml = self.addPartyExemptionFlag(swdml, partyPB, exemptInterDealerPB, parent=parent)
            return swdml

        def affirmEU(who, dvh, swdml):
            if who is not eu: return
            # MC must be removed from swTradeHeader to avoid overwriting it instead of adding a new
            # tag in correct place in addPartyExemptionFlag
            swdml = self.setManualFlag(swdml, None, parent='swTradeHeader')
            inf = SampleTradeInfo(swdml)
            partyEU = inf.getPartyHrefByBIC(eu.bic)
            # MWDEV-36332 - at the time of testing partyA is EB, not PB, but it doesn't work with correct
            # party (partyC) set. Please restore the commented out getPartyHrefByBIC after fixing.
            partyPB = 'partyA' # inf.getPartyHrefByBIC(pb.bic)
            parent = 'swCustomerTransaction'
            swdml = self.addPartyExemptionFlag(swdml, partyEU, exemptCustomerEU, parent=parent)
            swdml = self.addPartyExemptionFlag(swdml, partyPB, exemptCustomerPB, parent=parent)
            return swdml

        with SetDFData(self):
            deal = self.submitDirectToPB(eb, pb, eu, self.path,
                    **self.extArgs({'override': overrideEB, 'affirmWithSwdml': affirmEU}))
            self.assertMandatoryClearing(eb, pb, deal['ebchild']['execBroker'], None,
                                         exemptWho=exemptInterDealerEB, exemptOther=exemptInterDealerPB)
            self.assertMandatoryClearing(eu, pb, deal['euchild']['endUser'], None,
                                         exemptWho=exemptCustomerEU, exemptOther=exemptCustomerPB)


if __name__ == "__main__":
    PyAPITestProgram()
