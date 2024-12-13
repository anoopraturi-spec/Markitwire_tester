"""API test script for general rates DF reporting that doesn't fit into standard workflow testing"""

from rates_gtr import *
from rates_gtr_1 import cases
from pyapi.swxml import Parse, SetValue, PrivateData, RemoveNode, GetValue, GetAttribute, GetValues, GetNode
from pyapi.deal import CompleteSubmittedDeal
from pyapi.mwxml.mwcancellation import cancellation
from pyapi.mwxml.mwSinkQuery import *
from pyapi.mwxml.mwReportingStatusQuery import *
from pyapi.mwxml.mwswBusinessConductDetails import *

class TestDFReporting(ReportingBase):

    community_id = 11
    users_config = {
        'additional_chs': 1,
        'reporting_les': True,
        'permissions': ['ViewNonPickedUpTrades', 'PreSendTransfer.AmendCancel', 'Clear'],
        'users_permissions': {'sender_np': ['ReportingAll.Nothing', 'ReportingDFTab.Nothing',
                                            'ReportingESMATab.Nothing', 'ReportingHKMATab.Nothing',
                                            'ReportingJFSATab.Nothing'],
                              'receiver_np': ['ReportingAll.Nothing', 'ReportingDFTab.Nothing',
                                              'ReportingESMATab.Nothing', 'ReportingHKMATab.Nothing',
                                              'ReportingJFSATab.Nothing']}
        }
    users = { 'sender'        : 'bankAdapi1',
              'receiver'      : 'bankBdapi1',
              'receiver2'     : 'bankBdapi2',
              'sender_np'     : 'bankAdapi3',
              'receiver_np'   : 'bankBdapi3' }


    path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_STUB_FLOAT_ONLY.xml.swdml.xml}}'

    def updateUniUsi(self, who, dvh, **kwargs):
        if who.reporting:
            dvh = who.DealUpdate(dvh, SinkUpdate(swPrivateData(swDFReporting(swUSI=self._generateUSI()))))
        return dvh

    def updateNonRCPUniUsi(self, who, dvh, **kwargs):
        return who.DealUpdate(dvh, SinkUpdate(swPrivateData(swDFReporting(swUSI=self._generateUSI()))))

    def omitUSIFn(self, who, dvh, swdml):
        """ omit the USI tags reporting counterparty on affirm """
        if who.reporting:
            swdml = RemoveNode(swdml, '//swml:SWDML/swml:swTradeEventReportingDetails/swml:swReportingRegimeInformation[swml:swJurisdiction="DoddFrank"]/swml:swUniqueTransactionId')
        return swdml

    def blankUSIFn(self, who, dvh, swdml):
        """ blank the USI tags reporting counterparty on affirm """
        if who.reporting:
            swdml = SetValue(swdml, '//swml:SWDML/swml:swTradeEventReportingDetails/swml:swReportingRegimeInformation[swml:swJurisdiction="DoddFrank"]/swml:swUniqueTransactionId/swml:swIssuer', '')
            swdml = SetValue(swdml, '//swml:SWDML/swml:swTradeEventReportingDetails/swml:swReportingRegimeInformation[swml:swJurisdiction="DoddFrank"]/swml:swUniqueTransactionId/swml:swTradeId', '')
        return swdml

    def mungeFn(self, who, dvh, swdml):
        """ Change the notional on affirm """
        swdml = Parse(swdml)
        for stream in ['floatingLeg', 'fixedLeg']:
            swdml = SetValue(swdml, ".//fpml:swapStream[@id='%s']//fpml:notionalStepSchedule/fpml:initialValue" % stream, '100000')
        return swdml

    def testRT_ReportAgreement(self):
        """ Test RT report agreement options """
        self.sender.bic, self.receiver.bic = 'A_REP', 'B_REP'
        self.setRCP(self.sender, self.receiver)

        # Yes/Yes if DF are not valid for RT reports
        for reportAgreement in ('Yes', 'Yes if DF'):
            with SetDFData(self, rt=reportAgreement):
                with AssertAPIError(swig_pyapi.SWERR_InvalidXML):
                    CompleteDirectDeal(self.sender, self.receiver, self.path, **self.extArgs({'submitOnly': True}))

        # Yes if RCP/No indicate we want/dont want reports respectively
        for reportAgreement, expected in {'Yes if RCP':['NTR'], 'Do Not Report':[]}.iteritems():
            with SetDFData(self, rt=reportAgreement):
                deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.extArgs({'submitOnly': True}))
                self.assertDFReportingState(self.sender, deal['dealId'], expected, 'RT')

    def testNotDFRegulatoryReportable(self):
        """ Test swRegulatoryReportable can't be true when DF is false """
        self.sender.bic, self.receiver.bic = 'A1', 'B1'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Yes if RCP'):
            self.sender.pd.swDFReporting.swRegulatoryReportable = True
            with AssertAPIError(swig_pyapi.SWERR_InvalidDeal):
                deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.extArgs({'submitOnly': True}))

    def testWithdraw(self):
        """ Test withdraw generates a cancel if the withdrawing party is the RCP (MWDEV-30184) """
        self.sender.bic, self.receiver.bic = 'A_REP', 'B_REP'
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, every='Yes if RCP', everyESMA='Yes if ESMA', everyHKMA='Yes if HKMA', everyJFSA='Yes if JFSA', opv='Electronic', reportableHKMA=True):
            # A submits as RCP then withdraws
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.extArgs({'submitOnly': True}))
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
            deal['receiver'] = self.receiver.DealWithdraw(deal['receiver'])
            deal['sender'] = self.sender.waitFor({'dealId':deal['dealId'], 'newStateStr':'Cancelled'})['dvh']
            deal['sender'] = self.sender.DealAcknowledge(deal['sender'])
            # We expect RT|PET NEW TRADE on the submit followed by RT|PET CANCEL TRADE on withdraw
            # No CONF reports are made since we never got to affirmation
            for rt in ['RT', 'PET', 'CONF']:
                expected =  ['NTR','CTR'] if rt in ['RT','PET'] else []
                self.assertDFReportingState(self.sender, deal['dealId'], expected, rt)
            for rt in ['STATE:PTC', 'STATE:CONF']:
                self.assertESMAReportingState(self.sender, deal['dealId'], ['NTR','CTR'] if rt == 'STATE:PTC' else [], rt)
                self.assertESMAReportingState(self.receiver, deal['dealId'], [], rt)
                self.assertHKMAReportingState(self.sender, deal['dealId'], ['NTR','CTR'] if rt == 'STATE:PTC' else [], rt)
                self.assertHKMAReportingState(self.receiver, deal['dealId'], [], rt)
                self.assertJFSAReportingState(self.sender, deal['dealId'], ['NTR','CTR'] if rt == 'STATE:PTC' else [], rt)
                self.assertJFSAReportingState(self.receiver, deal['dealId'], [], rt)

    @gen_curried_tests(case=cases, prePickup=[False,True])
    def testAmendWithdraw(self, case, prePickup):
        """ Test withdraw generates a cancel on a biamended trade """
        self.sender.bic, self.receiver.bic, _ = case
        self.setRCP(self.sender, self.receiver)

        # Sender withdraws amendment pre or post pickup
        with SetDFData(self, every='Yes if RCP', everyESMA='Yes if ESMA', everyHKMA='Yes if HKMA', everyJFSA='Yes if JFSA', voluntary=True, reportableHKMA=True):
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.fnArgs())
            # Deal is bi-amended then withdrawn. Receiver does 2 uniamends and sender 1,
            # so that each has 2 STATE reports to cancel (for testing MWDEV-34979 changes)
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **self.extArgs({'submitOnly': True}, makeId=False))
            if not prePickup:
                deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
                for i in xrange(2):
                    updXml = SinkUpdate(swPrivateData(swDFReporting(swPriorUSINamespace='102ABCDEF%s' % ['G','H'][i])))
                    deal['receiver'] = self.receiver.DealUpdate(deal['receiver'], updXml)
                deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newState': swig_pyapi.SWDS_AwaitingCptyAction, 'newStateStr': 'Pending'})['dvh']
            deal['sender'] = self.sender.DealPull(deal['sender'])
            updXml = SinkUpdate(swPrivateData(swDFReporting(swPriorUSINamespace='102ABCDEFG')))
            deal['sender'] = self.sender.DealUpdate(deal['sender'], updXml)
            deal['sender'] = self.sender.DealWithdraw(deal['sender'])
            deal['receiver'] = self.receiver.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Withdrawn'})['dvh']
            if not prePickup:
                deal['receiver'] = self.receiver.DealAcknowledge(deal['receiver'])
            # In DF, we expect RT NEW TRADE on submit followed RT NEW AMEND and a RT CANCEL AMEND on withdraw
            # We expect PET NEW TRADE and CONF NEW TRADE for the original trade
            # We expect 2 x STATE NEW AMEND followed by 2 x STATE CANCEL AMEND for the biamend.
            for who in (self.sender, self.receiver):
                expected = ['NTR'] if who.reporting else []
                if who.reporting and (who == self.sender or not prePickup):
                    expected += ['NAM', 'NAM', 'CAM']
                self.assertDFReportingState(who, deal['dealId'], expected, 'RT')
                for rt in ('PET', 'CONF'):
                    expected = ['NTR'] if (who.reporting or who.voluntary) else []
                    self.assertDFReportingState(who, deal['dealId'], expected, rt)
                expected = []
                if (who.reporting or who.voluntary) and (who == self.sender or not prePickup):
                    expected = ['NAM','CAM','NAM','CAM']
                self.assertDFReportingState(who, deal['dealId'], expected, 'STATE')

            # In ESMA/HKMA/JFSA, we expect STATE NEW TRADE for the original deal, then
            # STATE NEW TRADE|STATE CANCEL TRADE for the amendment, again only
            # for the sender on the amendment.
            for who in (self.sender, self.receiver):
                self.assertESMAReportingState(who, deal['dealId'], ['NTR','NTR','CTR'] if who.isVisible() and who == self.sender else [], 'STATE:PTC')
                self.assertESMAReportingState(who, deal['dealId'], ['NTR'] if who.isVisible() else [], 'STATE:CONF')
                self.assertHKMAReportingState(who, deal['dealId'], ['NTR','NTR','CTR'] if who.isVisible() and who == self.sender else [], 'STATE:PTC')
                self.assertHKMAReportingState(who, deal['dealId'], ['NTR'] if who.isVisible() else [], 'STATE:CONF')
                self.assertJFSAReportingState(who, deal['dealId'], ['NTR','NTR','CTR'] if who.isVisible() and who == self.sender else [], 'STATE:PTC')
                self.assertJFSAReportingState(who, deal['dealId'], ['NTR'] if who.isVisible() else [], 'STATE:CONF')

    @gen_curried_tests(case=cases)
    def testAmendReceiverWithdraw(self, case):
        """ Test receiver withdraw generates a cancel on a biamended trade """
        self.sender.bic, self.receiver.bic, _ = case
        self.setRCP(self.sender, self.receiver)

        # Receiver withdraws amendment (post-pickup as thats the only way they get control)
        with SetDFData(self, every='Yes if RCP', voluntary=True):
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.fnArgs())
            # Deal is bi-amended then withdrawn
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **self.extArgs({'submitOnly': True}, makeId=False))
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
            deal['receiver'] = self.receiver.DealWithdraw(deal['receiver'])
            deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Withdrawn'})['dvh']
            deal['sender'] = self.sender.DealAcknowledge(deal['sender'])
            # We expect RT NEW TRADE on the submit followed RT NEW AMEND and a RT CANCEL AMEND on withdraw
            # We expect PET NEW TRADE and CONF NEW TRADE for original trade
            for who in (self.sender, self.receiver):
                expected = ['NTR'] if who.reporting else []
                expected += ['NAM', 'CAM'] if who == self.sender and who.reporting else []
                self.assertDFReportingState(who, deal['dealId'], expected, 'RT')
                for rt in ('PET', 'CONF'):
                    expected = ['NTR'] if (who.reporting or who.voluntary) else []
                    self.assertDFReportingState(who, deal['dealId'], expected, rt)

    def testReject(self):
        """ Test RT cancel is not sent until ack of a reject """
        self.sender.bic, self.receiver.bic = 'A_REP', 'B_REP'
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, every='Yes if RCP', opv='Electronic'):
            # A submits as RCP with OPV set
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.extArgs({'submitOnly': True}))
            # B rejects
            deal['receiver'] = self.receiver.DealReject(deal['receiver'], '')
            # A acknowledges the reject
            deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'newStateStr':'Cancelled'})['dvh']
            deal['sender'] = self.sender.DealAcknowledge(deal['sender'])
            # We expect RT|PET NEW TRADE for the initial submission, then RT|PET CANCEL TRADE following the acknowledge
            for rt in ('RT','PET'):
                self.assertDFReportingState(self.sender, deal['dealId'], ['NTR','CTR'], rt)
            # No CONF reports are made since we never got to affirmation
            self.assertDFReportingState(self.sender, deal['dealId'], [], 'CONF')

    @gen_curried_tests(case=midMarketPriceCases)
    def testBusinessConduct(self, case):
        """ Test new business conduct capability (Mid Market Price)"""
        typ, ccy, price = case
        self.sender.bic, self.receiver.bic = 'A_REP', 'B_REP'
        self.setRCP(self.sender, self.receiver)

        with SetCapability(self.sender, swig_pyapi.SW_CAP_INCLUDE_BUSINESS_CONDUCT_DETAILS_SWML):
            with SetDFData(self, every='Yes if RCP', opv='Electronic'):
                # A submits as RCP with OPV set
                delPrice = lambda swdml: self.addMMPrice(swdml, swBusinessConductDetails(swMidMarketPrice()))
                addPrice = lambda swdml: self.addMMPrice(swdml, self.makeMidMarketPrice(price, typ, ccy))
                noPrice = lambda swdml : swdml
                deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.extArgs({'override': noPrice if typ is None else addPrice}))
                swdml = self.sender.DealGetSWDML(swig_pyapi.SWDML_4_2, deal['sender'])
                self.verifyMMPrice(swdml, price, typ, ccy)
                # now do a check that changing Price to Level, removes the currency
                # and vice versa
                if typ in ['Price','Level']:
                    newPrice = ('777.909090', 'Level', None) if typ == 'Price' else ('999.707070', 'Price', "USD")
                    changePrice = lambda swdml: self.addMMPrice(swdml, self.makeMidMarketPrice(*newPrice))
                    deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **self.extArgs({'override':changePrice}, makeId=False))
                    swdml = self.sender.DealGetSWDML(swig_pyapi.SWDML_4_2, deal['sender'])
                    self.verifyMMPrice(swdml, *newPrice)
                # now delete the MidMarketPrice
                if typ != 'Percentage':
                    deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **self.extArgs({'override':delPrice}, makeId=False))
                    swdml = self.sender.DealGetSWDML(swig_pyapi.SWDML_4_2, deal['sender'])
                    # should now have disappeared
                    self.assertFalse(HasNode(swdml, '//swml:swBusinessConductDetails/swml:swMidMarketPrice'))

                if typ in ['Price', 'Level']: # on these values we flip them to check adding/removing currency works
                    # now change the value again, on cancellation
                    newPrice = ('777.909090', 'Price', 'GBP') if typ == 'Level' else ('123.456000', 'Level', None)
                    cXml = cancellation(self.makeMidMarketPrice(*newPrice), swCancellationType='BookedInError',
                                        swModificationTradeDate='2012-01-24', swModificationEffectiveDate='2012-01-24')
                    # Then cancelled
                    with SetDFData(self, every='Yes if RCP', pfe=None):
                        deal = CompleteCancellation(self.sender, self.receiver, deal['sender'], cXml.toxml(), **self.extArgs({'submitOnly': True}))
                        swdml = self.sender.DealGetSWDML(swig_pyapi.SWDML_4_2, deal['sender'])
                        self.verifyMMPrice(swdml, *newPrice)
                elif typ in ['Percentage']: # here we delete the price
                    cXml = cancellation(swBusinessConductDetails(), swCancellationType='BookedInError',
                                        swModificationTradeDate='2012-01-24', swModificationEffectiveDate='2012-01-24')
                    # Then cancelled
                    with SetDFData(self, every='Yes if RCP', pfe=None):
                        deal = CompleteCancellation(self.sender, self.receiver, deal['sender'], cXml.toxml(), **self.extArgs({'submitOnly': True}))
                        swdml = self.sender.DealGetSWDML(swig_pyapi.SWDML_4_2, deal['sender'])
                        # should now have disappeared
                        self.assertFalse(HasNode(swdml, '//swml:swBusinessConductDetails/swml:swMidMarketPrice'))
                elif typ in['BasisPoints']:
                    # use this case to test PartialTermination
                    # For part.term notionals must be less than original
                    def doPA(swdml):
                        for k,v in { '//fpml:swapStream[1]//fpml:notionalStepSchedule/fpml:initialValue': 10000,
                                     '//fpml:swapStream[2]//fpml:notionalStepSchedule/fpml:initialValue': 10000,
                                     '//swml:swStructuredTradeDetails/swml:swExtendedTradeDetails/swml:swAmendmentType': 'PartialTermination' }:
                            swdml = SetValue(swdml, k ,v)
                        return swdml
                    newMM = ('777.333111', 'BasisPoints', None)
                    changePrice = lambda swdml: self.addMMPrice(swdml, self.makeMidMarketPrice(*newMM))
                    cp_and_pa = lambda swdml : changePrice(doPA(swdml))
                    deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **self.extArgs({'override':changePrice}, makeId=False))
                    swdml = self.sender.DealGetSWDML(swig_pyapi.SWDML_4_2, deal['sender'])
                    self.verifyMMPrice(swdml, *newMM)

    def testPartialTermination(self):
        """ Test Partial Termination"""
        self.sender.bic, self.receiver.bic = 'A_REP', 'B_REP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Yes if RCP', everyESMA='Yes if ESMA', everyHKMA='Yes if HKMA', everyJFSA='Yes if JFSA', reportableHKMA=True):
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.fnArgs())
            def doPA(swdml):
                pt={ '//fpml:swapStream[1]//fpml:notionalStepSchedule/fpml:initialValue': 10000,
                     '//fpml:swapStream[2]//fpml:notionalStepSchedule/fpml:initialValue': 10000,
                     '//swml:swStructuredTradeDetails/swml:swExtendedTradeDetails/swml:swAmendmentType': 'PartialTermination'}
                for k,v in pt.items():
                    swdml = SetValue(swdml, k ,v)
                return swdml
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **self.extArgs({'override':doPA}, makeId=False))
        ## now EXIT
        cXml = cancellation(swBusinessConductDetails(), swCancellationType='BookedInError',
                            swModificationTradeDate='2012-01-24', swModificationEffectiveDate='2012-01-24')
        # Then cancelledwith SetDFData(self, every='Yes if RCP', pfe=None):
        with SetDFData(self, every='Yes if RCP', everyESMA='Yes if ESMA', everyHKMA='Yes if HKMA', everyJFSA='Yes if JFSA', pfe=None, reportableHKMA=True):
            deal = CompleteCancellation(self.sender, self.receiver, deal['sender'], cXml.toxml(), **self.fnArgs(makeId=False))
        for who in (self.sender, self.receiver):
            self.assertDFReportingState(who, deal['dealId'], ['NTR','CTR', 'NTE', 'CTE'] if who.reporting else [], 'RT')
            self.assertDFReportingState(who, deal['dealId'], ['NTR'] if who.reporting or who.voluntary else [], 'PET')
            self.assertDFReportingState(who, deal['dealId'], ['NTR'] if who.reporting  or who.voluntary else [], 'CONF')
            self.assertESMAReportingState(who, deal['dealId'], ['NTR','NTR'] if who.isVisible() and who == self.sender else [], 'STATE:PTC')
            self.assertESMAReportingState(who, deal['dealId'], ['NTR','NTR', 'NEX'] if who.isVisible() else [], 'STATE:CONF')
            self.assertHKMAReportingState(who, deal['dealId'], ['NTR','NTR'] if who.isVisible() and who == self.sender else [] , 'STATE:PTC')
            self.assertHKMAReportingState(who, deal['dealId'], ['NTR','NTR', 'NEX'] if who.isVisible() else [], 'STATE:CONF')
            self.assertJFSAReportingState(who, deal['dealId'], ['NTR','NTR'] if who.isVisible() and who == self.sender else [], 'STATE:PTC')
            self.assertJFSAReportingState(who, deal['dealId'], ['NTR','NTR', 'NEX'] if who.isVisible() else [], 'STATE:CONF')

    @gen_curried_tests(case=(('Yes', 'No', 'TRCalculate')))
    def testLargeSizeTrade(self, case):
        self.sender.bic, self.receiver.bic = 'A_REP', 'B_REP'
        self.setRCP(self.sender, self.receiver)
        xp ='//swml:swLargeSizeTrade'
        def checkOK(s, c, w):
            self.assertFalse(HasNode(s, w)) if c == 'TRCalculate' else self.assertEqual(c,GetValue(s, w))

        with SetDFData(self, every='Yes if RCP', opv='Electronic',largeSizeTrade=case):
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.extArgs({'submitOnly': True}))
            checkOK(Parse(self.sender.DealGetSWML(swig_pyapi.SWML_4_2, deal['sender'])),
                    case, xp)
            # sink update, flip or stay
            suCase = {'TRCalculate':'TRCalculate', 'Yes':'No', 'No':'Yes'}[case]
            su = SinkUpdate(swPrivateData(swDFReporting(swLargeSizeTrade=suCase)))
            deal['sender'] = self.sender.DealUpdate(deal['sender'], su)
            checkOK(Parse(self.sender.DealGetSWML(swig_pyapi.SWML_4_2, deal['sender'])),
                    suCase, xp)

    def testCancelBookedInError(self):
        """Test a direct deal which is then cancelled as booked in error"""
        # Note: Different from the rates gtr test in that we create 2 RT reports
        # at major 1 to ensure that the sproc only cancels the latest.
        self.sender.bic, self.receiver.bic = 'A_REP', 'B_REP'
        self.setRCP(self.sender, self.receiver)

        cXml = cancellation(swCancellationType='BookedInError',
                            swModificationTradeDate='2012-01-24', swModificationEffectiveDate='2012-01-24')
        with SetDFData(self, every='Yes if RCP'):
            # A submits as RCP. B affirms back with a notional change
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.extArgs({'affirmWithSwdml':self.mungeFn}))
            # Deal is bi-amanded
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **self.fnArgs(makeId=False))
        # Then cancelled
        with SetDFData(self, every='Yes if RCP', pfe=None):
            deal = CompleteCancellation(self.sender, self.receiver, deal['sender'], cXml.toxml(), **self.fnArgs())

        # We expect the latest RT report for major 1 and 2 to be cancelled
        # on affirmation of the cancel
        self.assertDFReportingState(self.sender, deal['dealId'], ['NTR','NTR','CTR','NAM','CAM'], 'RT')
        # We expect a single PET NEW TRADE for major 1 on affirmation
        self.assertDFReportingState(self.sender, deal['dealId'], ['NTR'], 'PET')
        # We expect a single CONF NEW TRADE for major 1 on affirmation
        self.assertDFReportingState(self.sender, deal['dealId'], ['NTR'], 'CONF')
        # We expect two STATE NEW AMEND on affirmation of the amendment,
        # and STATE NEW CANCEL on affirmation of the cancellation
        self.assertDFReportingState(self.sender, deal['dealId'], ['NAM','NAM','NEX'], 'STATE')

        # Test Cancel(Booked in error) for a deal that has been error corrected.
        with SetDFData(self, every='Yes if RCP'):
            # A submits as RCP. B affirms back with a notional change
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.extArgs({'affirmWithSwdml':self.mungeFn}))
            # Deal is bi-amanded (Error Correction)
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **self.extArgs({'override': SetEC}, makeId=False))
        # Then cancelled (Booked in Error)
        with SetDFData(self, every='Yes if RCP', pfe=None):
            deal = CompleteCancellation(self.sender, self.receiver, deal['sender'], cXml.toxml(), **self.fnArgs())

        # We expect RT NEW TRADE for direct deal, RT NEW TRADE and RT CANCEL TRADE for Error-Correction biamendment
        # and RT NEW TRADE and RT CANCEL TRADE for Booked in Error cancellation.
        for who in (self.sender, self.receiver):
            for rt in ('RT', 'PET', 'CONF'):
                # We expect PET NEW TRADE for major 1 and 2 on affirmation
                # We expect CONF NEW TRADE for major 1 and 2 on affirmation
                expected = ['NTR', 'NTR'] if who.reporting else []
                expected += ['CTR','NTR','CTR'] if (who.reporting and rt == 'RT') else []
                self.assertDFReportingState(who, deal['dealId'], expected, rt)
            # We expect STATE NEW GLOBAL CANCEL on affirmation of the cancellation
            expected = ['NEX'] if who.reporting else []
            self.assertDFReportingState(who, deal['dealId'], expected, 'STATE')

    def testMWDEV37699(self):
        self.sender.bic, self.receiver.bic= 'A_REP', 'B_REP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Yes if RCP', everyESMA='Yes if ESMA', everyHKMA='Yes if HKMA', everyJFSA='Yes if JFSA', voluntary=True, reportableHKMA=True):
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.fnArgs())
            for who, dvh in ( (getattr(self, name), deal[name]) for name in ('sender', 'receiver')):
                hn = HasNode(Parse(who.DealGetSWML(swig_pyapi.SWML_4_2, dvh)),
                            '//swml:swPartyReportingRegimeInformation[swml:swJurisdiction="ESMA"]/swml:swReportTo')
                self.assertTrue(hn)
                hn = HasNode(Parse(who.DealGetSWML(swig_pyapi.SWML_4_2, dvh)),
                            '//swml:swPartyReportingRegimeInformation[swml:swJurisdiction="HKMA"]/swml:swReportTo')
                self.assertTrue(hn)

    @gen_curried_tests(case=cases, changeUSI=(False, True))
    def testAmendErrorCorrectUSI(self, case, changeUSI):
        """Test amendment (ErrorCorrection) where USI is changed twice """

        # Error correct a new deal to change the USI, with and without
        # the receiver affirming the error correction with a different USI.
        self.sender.bic, self.receiver.bic, _ = case
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Yes if RCP', everyESMA='Yes if ESMA', everyHKMA='Yes if HKMA', everyJFSA='Yes if JFSA', voluntary=True, reportableHKMA=True):
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.fnArgs(venues=[DF, ESMA, HKMA, JFSA]))

            # GTR doesn't support changing USI and UTI independently when there is an open position on both
            # Disabled - MWDEV-40473
            if False and self.sender.isVisible() and self.receiver.isVisible():
                # sender submits with a new USI but same UTI
                with AssertAPIError(swig_pyapi.SWERR_InvalidDeal):
                    amendArgs = {'override': SetEC}
                    amendArgs = self.extArgs(amendArgs, makeId=True)
                    CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **amendArgs)
                # sender submits with a new UTI but same USI
                with AssertAPIError(swig_pyapi.SWERR_InvalidDeal):
                    amendArgs = {'override': SetEC}
                    amendArgs = self.extArgs(amendArgs, makeId=True, venues=[ESMA, JFSA, HKMA])
                    CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **amendArgs)

            def changeUSIUTIFn(who, swdml, dvh):
                newUSI=self._generateUSI()
                return self.changeUSIFn(who, swdml, dvh, usi=newUSI, uti=newUSI, venues=[DF, ESMA, HKMA, JFSA])

            amendArgs = {'override': SetEC} if not changeUSI else {'override': SetEC, 'affirmWithSwdml': changeUSIUTIFn}
            amendArgs = self.extArgs(amendArgs, makeId=True, venues=[DF, ESMA, HKMA, JFSA]) # Note a new USI and UTI are used
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **amendArgs)

            # MWDEV-32480 - Error correct the error correction again with yet another USI and UTI
            amendArgs = {'override': SetEC} if not changeUSI else {'override': SetEC, 'affirmWithSwdml': changeUSIUTIFn}
            amendArgs = self.extArgs(amendArgs, makeId=True, venues=[DF, ESMA, HKMA, JFSA]) # Note a new USI and UTI are used
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **amendArgs)

            # We expect RT|PET|CONF NEW TRADE for the initial deal, then RT|PET|CONF CANCEL TRADE
            # for the major 1 deal due to the error correction, then RT|PET|CONF NEW TRADE for the
            # 2 error corrections with new USI. If the receiver affirmed the error correction with a
            # new USI and the sender reported, then the sender expects RT CANCEL TRADE/RT NEW TRADE
            # on the error correction too.  (since the receivers affirm superceeded their original USI).
            # note: propagation of USI/UTI and non-nugatoriness of UTI means an extra affirm for sender per amendment.
            for who in (self.sender, self.receiver):
                for rt in ('RT','PET','CONF'):
                    expected = ['NTR','CTR','NTR','CTR','NTR'] if who.reporting or (who.voluntary and rt != 'RT') else []
                    # There will only be a "ping-pong" if the sender is the RCP
                    if rt == 'RT' and len(expected) and changeUSI and self.sender.reporting:
                        expected += ['CTR','NTR','CTR','NTR'] # CANCEL/NEW for the USI negotiation
                    self.assertDFReportingState(who, deal['dealId'], expected, rt)
                self.assertDFReportingState(who, deal['dealId'], [], 'STATE')

            expected_ptc = ['NTR','CTR','NTR','CTR','NTR']
            expected_conf = ['NTR','CTR','NTR','CTR','NTR']
            if changeUSI and self.sender.isVisible():
                expected_ptc += ['CTR'] # CANCEL for the USI/UTI negotiation

            # IanR: It seems slightly odd that the last PTC report is a cancel, however given
            # at done it will be reported with a snapshot STATE:CONF the PTC is techically not required
            # however, after disucssion with Toby, we wondered if this would still be correct
            # for products that did not support CONF or where the user chose not to report CONF on MW

            self.assertESMAReportingState(self.sender, deal['dealId'], expected_ptc if self.sender.isVisible() else [], 'STATE:PTC')
            self.assertESMAReportingState(self.receiver, deal['dealId'], ['NTR', 'CTR', 'NTR', 'CTR'] if self.sender.isVisible() and self.receiver.isVisible() and changeUSI else [], 'STATE:PTC')
            self.assertESMAReportingState(self.sender, deal['dealId'], expected_conf if self.sender.isVisible() else [], 'STATE:CONF')
            self.assertESMAReportingState(self.receiver, deal['dealId'], expected_conf if self.receiver.isVisible() else [], 'STATE:CONF')
            self.assertHKMAReportingState(self.sender, deal['dealId'], expected_ptc if self.sender.isVisible() else [], 'STATE:PTC')
            self.assertHKMAReportingState(self.receiver, deal['dealId'], ['NTR', 'CTR', 'NTR', 'CTR'] if self.sender.isVisible() and self.receiver.isVisible() and changeUSI else [], 'STATE:PTC')
            self.assertHKMAReportingState(self.sender, deal['dealId'], expected_conf if self.sender.isVisible() else [], 'STATE:CONF')
            self.assertHKMAReportingState(self.receiver, deal['dealId'], expected_conf if self.receiver.isVisible() else [], 'STATE:CONF')
            self.assertJFSAReportingState(self.sender, deal['dealId'], expected_ptc if self.sender.isVisible() else [], 'STATE:PTC')
            self.assertJFSAReportingState(self.receiver, deal['dealId'], ['NTR', 'CTR', 'NTR', 'CTR'] if self.sender.isVisible() and self.receiver.isVisible() and changeUSI else [], 'STATE:PTC')
            self.assertJFSAReportingState(self.sender, deal['dealId'], expected_conf if self.sender.isVisible() else [], 'STATE:CONF')
            self.assertJFSAReportingState(self.receiver, deal['dealId'], expected_conf if self.receiver.isVisible() else [], 'STATE:CONF')


        # Error correct a new deal to change the USI/UTI, then withdraw the error correction
        self.sender.bic, self.receiver.bic, _ = case
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Yes if RCP', everyESMA='Yes if ESMA', everyHKMA='Yes if HKMA', everyJFSA='Yes if JFSA', voluntary=True, reportableHKMA=True):
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.fnArgs())
            amendArgs = self.extArgs({'override': SetEC, 'submitOnly':True}, makeId=True, venues=[DF, ESMA, HKMA, JFSA]) # Note a new USI is used
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **amendArgs)
            # Reciever picks up/uni-amends to ensure they report RT
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
            deal['receiver'] = self.receiver.DealUpdate(deal['receiver'],
                                                        SinkUpdate(swPrivateData(swDFReporting(swPriorUSINamespace='101ABCDEFG'),
                                                                                 swJFSAReporting(swPriorUTINamespace='101BIGTOP40'),
                                                                                 swESMAReporting(swPriorUTINamespace='101BIGTOP40'),
                                                                                 swHKMAReporting(swPriorUTINamespace='101BIGTOP40'))))
            # Sender pulls and withdraws the error correction
            deal['sender'] = self.sender.waitFor({'dealId':deal['dealId'], 'newStateStr':'Pending'})['dvh']
            deal['sender'] = self.sender.DealPull(deal['sender'])
            deal['sender'] = self.sender.DealWithdraw(deal['sender'])
            deal['receiver'] = self.receiver.waitFor({'dealId':deal['dealId'], 'newStateStr':'Cancelled'})['dvh']
            deal['receiver'] = self.receiver.DealAcknowledge(deal['receiver'])
            # For RT reports, we expect: RT NEW TRADE on initial submission,
            # RT CANCEL (maj 1)|NEW(maj 2) TRADE when the EC is submitted/affirmed,
            # then RT NEW(maj 1)|CANCEL(maj 2) TRADE when the EC is withdrawn.
            # We expect PET|CONF NEW TRADE for major 1 and no STATE reports.
            for who in (self.sender, self.receiver):
                expected = ['NTR','CTR','NTR', 'NTR','CTR'] if who.reporting else []
                self.assertDFReportingState(who, deal['dealId'], expected, 'RT')
                for rt in ('PET','CONF'):
                    self.assertDFReportingState(who, deal['dealId'], ['NTR'] if who.reporting or who.voluntary else [], rt)
                self.assertDFReportingState(who, deal['dealId'], [], 'STATE')
                self.assertESMAReportingState(who, deal['dealId'], ['NTR'] if who.isVisible() else [], 'STATE:CONF')
                self.assertHKMAReportingState(who, deal['dealId'], ['NTR'] if who.isVisible() else [], 'STATE:CONF')
                self.assertJFSAReportingState(who, deal['dealId'], ['NTR'] if who.isVisible() else [], 'STATE:CONF')

            self.assertESMAReportingState(self.sender, deal['dealId'], ['NTR','CTR','NTR','CTR'] if self.sender.isVisible() else [], 'STATE:PTC')
            self.assertESMAReportingState(self.receiver, deal['dealId'], ['NTR','CTR'] if self.receiver.isVisible() else [], 'STATE:PTC')
            self.assertHKMAReportingState(self.sender, deal['dealId'], ['NTR','CTR','NTR','CTR'] if self.sender.isVisible() else [], 'STATE:PTC')
            self.assertHKMAReportingState(self.receiver, deal['dealId'], ['NTR','CTR'] if self.receiver.isVisible() else [], 'STATE:PTC')
            self.assertJFSAReportingState(self.sender, deal['dealId'], ['NTR','CTR','NTR','CTR'] if self.sender.isVisible() else [], 'STATE:PTC')
            self.assertJFSAReportingState(self.receiver, deal['dealId'], ['NTR','CTR'] if self.receiver.isVisible() else [], 'STATE:PTC')

    def testAmendErrorCorrectWithdraw(self):
        """Test amendment (ErrorCorrection) which is then withdrawn"""

        self.sender.bic, self.receiver.bic = 'A_REP', 'B_MASK'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Yes if RCP', voluntary=True):
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.fnArgs())
            amendArgs = self.extArgs({'override': SetEC, 'submitOnly':True}, makeId=False)
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **amendArgs)
            # Reciever picks up/uni-amends to ensure they report RT
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
            deal['receiver'] = self.receiver.DealUpdate(deal['receiver'],
                                                        SinkUpdate(swPrivateData(swDFReporting(swPriorUSINamespace='101ABCDEFG'),
                                                                                 swJFSAReporting(swPriorUTINamespace='101BIGTOP40'),
                                                                                 swESMAReporting(swPriorUTINamespace='101BIGTOP40'),
                                                                                 swHKMAReporting(swPriorUTINamespace='101BIGTOP40'))))
            # Sender pulls and withdraws the error correction
            deal['sender'] = self.sender.waitFor({'dealId':deal['dealId'], 'newStateStr':'Pending'})['dvh']
            deal['sender'] = self.sender.DealPull(deal['sender'])
            deal['sender'] = self.sender.DealWithdraw(deal['sender'])
            deal['receiver'] = self.receiver.waitFor({'dealId':deal['dealId'], 'newStateStr':'Cancelled'})['dvh']
            deal['receiver'] = self.receiver.DealAcknowledge(deal['receiver'])
            # For RT reports, we expect: RT NEW TRADE on initial submission,
            # RT NEW(maj 2) TRADE when the EC is submitted/affirmed,
            # then RT CANCEL(maj 2) TRADE when the EC is withdrawn and
            # RT NEW(maj 1) TRADE to reinstate the major 1 version.
            # We expect PET|CONF NEW TRADE for major 1 and no STATE reports.
            for who in (self.sender, self.receiver):
                expected = ['NTR','NTR','NTR','CTR'] if who.reporting else []
                self.assertDFReportingState(who, deal['dealId'], expected, 'RT')
                for rt in ('PET','CONF'):
                    self.assertDFReportingState(who, deal['dealId'], ['NTR'] if who.reporting or who.voluntary else [], rt)
                self.assertDFReportingState(who, deal['dealId'], [], 'STATE')

    @gen_curried_tests(case=cases, initialPFE=(False, True))
    def testAmendErrorCorrectPFE(self, case, initialPFE):
        """Test amendment (ErrorCorrection) where Price Forming Event is changed """
        finalPFE = not initialPFE

        self.sender.bic, self.receiver.bic, _ = case
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Yes if RCP', everyESMA='Yes if ESMA', everyHKMA='Yes if HKMA', everyJFSA='Yes if JFSA', voluntary=True, pfe=initialPFE, reportableHKMA=True):
            self.receiver.pd.swPriceFormingEvent =  self.sender.swPriceFormingEvent = initialPFE
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.fnArgs())
        with SetDFData(self, every='Yes if RCP', everyESMA='Yes if ESMA', everyHKMA='Yes if HKMA', everyJFSA='Yes if JFSA', voluntary=True, pfe=finalPFE, reportableHKMA=True):
            self.receiver.pd.swPriceFormingEvent = self.sender.swPriceFormingEvent = finalPFE
            amendArgs = self.extArgs({'override': SetEC}, makeId=False)
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **amendArgs)

        for who in (self.sender, self.receiver):
            expected = ['NTR'] if initialPFE and (who.reporting) else []
            if who.reporting:
                expected += ['NTR'] if finalPFE else ['CTR']
            self.assertDFReportingState(who, deal['dealId'], expected, 'RT')
            for rt in ('PET','CONF'):
                expected = ['NTR','NTR'] if (who.reporting or who.voluntary) else []
                self.assertDFReportingState(who, deal['dealId'], expected, rt)

            self.assertESMAReportingState(who, deal['dealId'], ['NTR', 'NTR'] if who.isVisible() and who == self.sender else [], 'STATE:PTC')
            self.assertESMAReportingState(who, deal['dealId'], ['NTR', 'NTR'] if who.isVisible() else [], 'STATE:CONF')
            self.assertHKMAReportingState(who, deal['dealId'], ['NTR', 'NTR'] if who.isVisible() and who == self.sender else [], 'STATE:PTC')
            self.assertHKMAReportingState(who, deal['dealId'], ['NTR', 'NTR'] if who.isVisible() else [], 'STATE:CONF')
            self.assertJFSAReportingState(who, deal['dealId'], ['NTR', 'NTR'] if who.isVisible() and who == self.sender else [], 'STATE:PTC')
            self.assertJFSAReportingState(who, deal['dealId'], ['NTR', 'NTR'] if who.isVisible() else [], 'STATE:CONF')

    def testAmendErrorCorrectPTEChangingRCP(self):
        """Test amendment (ErrorCorrection) which is then amended to change the RCP"""
        # Submit and error correct a deal
        self.sender.bic, self.receiver.bic = 'A_REP', 'B1'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Yes if RCP'):
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.fnArgs())
            amendArgs = self.extArgs({'override': SetEC}, makeId=False)
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **amendArgs)

        # Bi-amend to change the RCP
        self.sender.bic, self.receiver.bic = 'A1', 'B_REP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Yes if RCP'):
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **self.fnArgs(makeId=False))
            # We expect the original deal to report as normally, then re-report for the error correction.
            # The switch from A as RCP to B should send STATE NEW EXIT for A.
            prefix = self.community_prefix
            self.assertDFReportingState(self.sender, deal['dealId'], ['NTR','NTR'], 'RT', leFilter = (prefix+'BKA_REP', prefix+'BKA1'))
            self.assertDFReportingState(self.sender, deal['dealId'], ['NTR','NTR'], 'PET', leFilter = (prefix+'BKA_REP', prefix+'BKA1'))
            self.assertDFReportingState(self.sender, deal['dealId'], ['NTR','NTR'], 'CONF', leFilter = (prefix+'BKA_REP', prefix+'BKA1'))
            self.assertDFReportingState(self.sender, deal['dealId'], ['NEX'], 'STATE', leFilter = (prefix+'BKA_REP', prefix+'BKA1'))

    def testDraft(self):
        """ Test reports are not sent for drafts """
        self.sender.bic, self.receiver.bic = 'A_REP', 'B_REP'
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, every='Yes if RCP', opv='Electronic'):
            for continueDraft in [False, True]:
                # Set OPV for both users so we can tell PETs aren't sent
                # Direct deal submitted as draft
                deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.extArgs({'submitOnly':True, 'isDraft':True}))
                # Sender uni-updates to set OPV. Note deal is still a draft
                deal['sender'] = self.sender.DealUpdate(deal['sender'], SinkUpdate(swPrivateData(swOffPlatformVerificationType='Electronic')))
                # Sender amends the draft
                swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_4_2, deal['sender'])
                deal['sender'] = self.sender.DealAmendDraft(deal['sender'], swdml, self.sender.pd, self.receiver, '')
                if continueDraft:
                    deal['sender'] = self.sender.DealAffirm(deal['sender'], '', self.sender.pd, 'pyapi affirm draft')
                    deal = CompleteSubmittedDeal(self.sender, self.receiver, deal['sender'])
                    for who in (self.sender, self.receiver):
                        for rt in ('RT','PET','CONF'):
                            expected = [] if not who.reporting else ['NTR','NTR'] if rt=='PET' else ['NTR']
                            self.assertDFReportingState(who, deal['dealId'], expected, rt)
                        self.assertDFReportingState(who, deal['dealId'], [], 'STATE')
                else:
                    # Sender deletes the draft deal
                    deal['sender'] = self.sender.DealDeleteDraft(deal['sender'])
                    # We expect no reports at all
                    for who in (self.sender, self.receiver):
                        for rt in ('RT','PET','CONF','STATE'):
                            self.assertDFReportingState(who, deal['dealId'], [], rt)

    @gen_curried_tests(continueDraft=[False, True])
    def testDraftAmend(self, continueDraft):
        """ Test reports are not sent for draft amendments"""
        self.sender.bic, self.receiver.bic = 'A_REP', 'B_REP'
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, every='Yes if RCP', opv='Electronic'):
            # Amendment submitted as draft
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.fnArgs())
            deal = CompleteAmendment(self.sender, self.receiver,  deal['sender'], self.path, **self.extArgs({'submitOnly': True, 'isDraft': True}, makeId=False))

            if continueDraft:
                # Continue Amendment and check reports
                deal = CompleteAmendment(self.sender, self.receiver,  deal['sender'], self.path, **self.extArgs({'continueDraft': continueDraft}, makeId=False))

                for who in (self.sender, self.receiver):
                    # For the draft amendment continuation we expect RT NEW TRADE and NEW AMEND
                    #  2x PET NEW TRADE as we have OPV set
                    #  CONF NEW TRADE and 2x STATE NEW AMEND
                    for rt in ('RT', 'PET', 'CONF'):
                        expected = [] if not who.reporting else ['NTR','NTR'] if rt == 'PET' else ['NTR', 'NAM'] if rt == 'RT' else ['NTR']
                        self.assertDFReportingState(who, deal['dealId'], expected, rt)
                    expected = [] if not who.reporting else ['NAM','NAM']
                    self.assertDFReportingState(who, deal['dealId'], expected, 'STATE')
            else:
                for who in (self.sender, self.receiver):
                    # We expect RT|PET|CONF NEW TRADE for the original deal.
                    # (NB: As we have OPV set, we expect 2 PETs).
                    for rt in ('RT','PET','CONF'):
                        expected = [] if not who.reporting else ['NTR','NTR'] if rt == 'PET' else ['NTR']
                        self.assertDFReportingState(who, deal['dealId'], expected, rt)
                    self.assertDFReportingState(who, deal['dealId'], [], 'STATE')

    def testDraftTransferAutoClear(self):
        """ MWDEV-34709 """
        sender, sender2, receiver = self.receiver, self.receiver2, self.sender # This test reverses sender and reciever
        sender.bic, sender2.bic, receiver.bic = 'B1', 'B1', 'A_REP'
        self.setRCP(sender, receiver)
        # HKMA doesn't support FRA
        with SetDFData(self, every='Yes if RCP', opv='Electronic', reportableHKMA=False):
            # Non RCP saves auto clearing draft and transfers it to another user who completes it
            sender2.pd = sender.pd
            receiver.bic = self.community_prefix+'BKA1' # Frig the LE so the deal will clear
            path = '{{sample_trades/valid/swdml/4.2/FRA/o_FRA_USD_AUTOCLEAR.xml.swdml.xml}}'
            deal = CompleteDirectDeal(sender, receiver, path, **self.extArgs({'submitOnly':True,'isDraft':True}))
            deal['sender'] = sender.DealTransfer(deal['sender'], sender.pd, sender2, '')
            sender2.waitFor({'dvh': deal['sender']})
            deal['sender'] = sender2.DealPickup(deal['sender'], sender2.pd)
            deal['sender'] = sender2.DealAffirm(deal['sender'], '', sender2.pd, 'pyapi affirm draft')
            deal = CompleteSubmittedDeal(sender2, receiver, deal['sender'])
            # FIXME: Deal goes to SentForClearing, not directly to clearing complete.
            sender2.waitFor({'dealId': deal['dealId'], 'newStateStr':'SentForClearing'})
            for who in (sender, receiver):
                for rt in ('RT','PET','CONF'):
                    expected = ['NTR'] if who.reporting else []
                    self.assertDFReportingState(who, deal['dealId'], expected, rt)
                self.assertDFReportingState(who, deal['dealId'], [], 'STATE')

    @gen_curried_tests(transferUniamend=('', 'preDone', 'postDone'))
    def testTransfer(self, transferUniamend):
        """ Test RT are not sent for transfers """
        self.sender.bic, self.receiver.bic, self.receiver2.bic = 'A1', 'B_REP', 'B_REP'
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, every='Yes if RCP'):
            self.receiver2.pd, self.receiver2.reporting = self.receiver.pd, self.receiver.reporting
            # A submits with B as the RCP
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.extArgs({'submitOnly': True}))
            # B transfers to B2
            if transferUniamend == 'preDone':
                self.receiver.pd.swPriceFormingEvent, self.receiver2.pd.swPriceFormingEvent = False, False
            deal['receiver'] = self.receiver.DealTransfer(deal['receiver'], self.receiver.pd, self.receiver2, '')
            deal['receiver'] = self.receiver2.waitFor({'dealId':deal['dealId'], 'newState':swig_pyapi.SWDS_PendingDirectDealWithMe})['dvh']
            # B2 picks up and affirms
            deal['receiver'] = self.receiver2.DealPickup(deal['receiver'], self.receiver2.pd)
            deal['receiver'] = self.receiver2.DealAffirm(deal['receiver'], '', self.receiver2.pd, '')
            # B2 Transfers to B, B picks up.
            if transferUniamend == 'postDone':
                self.receiver.pd.swPriceFormingEvent, self.receiver2.pd.swPriceFormingEvent = False, False
            deal['receiver'] = self.receiver2.DealTransfer(deal['receiver'], self.receiver2.pd, self.receiver, '')
            self.receiver.waitFor({'dealId':deal['dealId'], 'dvh':deal['receiver']})
            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
            if transferUniamend == '':
                # PFE remained true throughout the deal completion. We expect RT|PET|CONF NEW TRADE
                # on affirmation, then again on the post done transfer pickup.
                self.assertStandardDFDirectReports(self.sender, self.receiver, deal['dealId'], extras=['RT','PET','CONF'])
            elif transferUniamend == 'preDone':
                # PFE was false before the first affirm. We expect PET|CONF NEW TRADE and no RT's.
                self.assertStandardDFDirectReports(self.sender, self.receiver, deal['dealId'], extras=['PET','CONF'], skip=['RT'])
                self.assertDFReportingState(self.receiver, deal['dealId'], [], 'RT')
            else:
                # PFE was true when done and then set false by transfering post done.
                # We expect  RT|PET|CONF NEW TRADE on affirmation and again on post done transfer pickup,
                # since the transfer private data disabled PFE we expect the RT to be cancelled.
                self.assertStandardDFDirectReports(self.sender, self.receiver, deal['dealId'], extras=['PET','CONF'], skip=['RT'])
                self.assertDFReportingState(self.receiver, deal['dealId'], ['NTR','CTR'], 'RT')

    @gen_curried_tests(transferUniamend=('atTransfer', 'atTransferPickup'))
    def testTransferMWDEV_36309(self, transferUniamend):
        """ Test the pre-Done transfer scenarios from MWDEV-36309 """
        # NOTE: sender/receiver are reversed in these tests
        sender, sender2, receiver = self.receiver, self.receiver2, self.sender
        sender.bic, sender2.bic, receiver.bic = 'B_REP', 'B_REP', 'A1'
        self.setRCP(sender, receiver)

        with SetDFData(self, every='Yes if RCP'):
            sender2.pd, sender2.reporting = sender.pd, sender.reporting
            # A submits as the RCP, then transfers to A2, setting PFE to False
            deal = CompleteDirectDeal(sender, receiver, self.path, **self.extArgs({'submitOnly': True}))
            if transferUniamend == 'atTransfer':
                sender.pd.swPriceFormingEvent, sender2.pd.swPriceFormingEvent = False, False
            deal['sender'] = sender.DealTransfer(deal['sender'], sender.pd, sender2, '')
            # A2 picks up, B affirms, deal goes to done
            deal['sender'] = sender2.waitFor({'dealId':deal['dealId'], 'newStateStr':'Transferred'})['dvh']
            if transferUniamend == 'atTransferPickup':
                sender.pd.swPriceFormingEvent, sender2.pd.swPriceFormingEvent = False, False
            deal['sender'] = sender2.DealPickup(deal['sender'], sender2.pd)
            deal['receiver'] = receiver.DealPickup(deal['receiver'], receiver.pd)
            deal['receiver'] = receiver.DealAffirm(deal['receiver'], '', receiver.pd, '')
            # FIXME: We expect that the final affirm will re-rerun eligiblity for A,
            # however it appears this is not thie case.
            self.assertStandardDFDirectReports(sender, receiver, deal['dealId'])

    def testTransferNPUReject(self):
        """ MWDEV-34186 Non picked up transfers do not report when rejected """
        self.sender.bic, self.receiver.bic, self.receiver2.bic = 'A1', 'B_REP', 'B_REP'
        self.setRCP(self.receiver, self.sender)

        # Note: Sender and receiver are reversed in this test
        with SetDFData(self, every='Yes if RCP', opv='Electronic'):
            self.receiver2.pd, self.receiver2.reporting = self.receiver.pd, self.receiver.reporting
            # B submits as RCP to A
            deal = CompleteDirectDeal(self.receiver, self.sender, self.path, **self.extArgs({'submitOnly': True}))
            # B transfers to B2
            deal['sender'] = self.receiver.DealTransfer(deal['sender'], self.receiver.pd, self.receiver2, '')
            deal['sender'] = self.receiver2.waitFor({'dealId':deal['dealId'], 'newStateStr':'Transferred'})['dvh']
            # A Rejects
            deal['receiver'] = self.sender.DealReject(deal['receiver'], '')
            # B2 Acks
            deal['sender'] = self.receiver2.waitFor({'dealId':deal['dealId'], 'newStateStr':'Cancelled'})['dvh']
            # B2 can neither Pickup or Acknowledge (in tc_client, only 'Close' is available)
            with AssertAPIError(swig_pyapi.SWERR_ActionUnavailable):
                self.receiver2.DealPickup(deal['sender'], self.receiver2.pd)
            with AssertAPIError(swig_pyapi.SWERR_ActionUnavailable):
                self.receiver2.DealAcknowledge(deal['sender'])
            # We expect RT NEW TRADE/RT CANCEL TRADE on the reject
            for rt in ('RT', 'PET', 'CONF', 'STATE'):
                self.assertDFReportingState(self.receiver2, deal['dealId'], ['NTR','CTR'] if rt in ('RT','PET') else [], rt)

    def testNegotiateRCP__A_RCP(self):
        """ Test changing the RCP sends/cancels correctly """
        self.sender.bic, self.receiver.bic = 'A_REP', 'B_REP'
        self.setRCP(self.sender, self.receiver)

        changeNotional = lambda: self.extArgs({'affirmWithSwdml':self.mungeFn})

        with SetDFData(self, every='Yes if RCP'):
            # Enable reports for B when RCP
            self.receiver.pd.swPriceFormingEvent = True
            self.receiver.pd.swDFReporting.swRegulatoryReportable = True
            for rt in ('RT', 'PET', 'CONF'):
                setattr(self.receiver.pd.swDFReporting, 'swReport'+rt, 'Yes if RCP')

            # 1) A submits as RCP, B affirms back with changed economics only
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **changeNotional())
            # We expect RT NEW TRADE for A's initial submission and then RT NEW TRADE
            # again when they affirm B's changes to the economics, then PET|CONF NEW TRADE post affirmation
            self.assertStandardDFDirectReports(self.sender, self.receiver, deal['dealId'], extras=['RT'])

    def testFlipRCPonPTE(self):
        """Test changing RCP on a PTE generates an Exit (actually a RemoveJurisdiction report)."""

        self.sender.bic, self.receiver.bic = 'A_REP', 'B_REP'
        self.setRCP(self.sender, self.receiver)

        changeRCP = lambda: self.extArgs({'affirmWithSwdml':  self.changeRCPFn}, makeId=False)

        with SetDFData(self, every = 'Yes if RCP'):

            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.fnArgs())

            # we are going to flip
            # do not need the other side to report for this test but good to confirm they have
            self.receiver.pd.swDFReporting.swRegulatoryReportable = True
            self.receiver.pd.swDFReporting.swReportLIFECYCLE = 'Yes if RCP'

            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **changeRCP())

            self.assertDFReportingState(self.sender, deal['dealId'], [ 'NTR', 'NAM', 'CAM' ], 'RT')
            self.assertDFReportingState(self.sender, deal['dealId'], [ 'NTR' ], 'PET')
            self.assertDFReportingState(self.sender, deal['dealId'], [ 'NTR' ], 'CONF')

            # and this next assert is the reason we wrote this test
            # this is not an Exit. This is a RemoveJurisdiction but we cannot tell that as yet without
            # looking at the generated report.
            # the Exit shows before the amend whic is a BAD thing
            self.assertDFReportingState(self.sender, deal['dealId'], [ 'NEX', 'NAM' ], 'STATE')

            # why 2 amends? I do not know but it is not what testing
            self.assertDFReportingState(self.receiver, deal['dealId'], [ 'NAM', 'NAM' ], 'STATE')

    def testRemoveJurisdiction(self):
        """Remove jurisdiction on first major."""

        self.sender.bic, self.receiver.bic = 'A_REP', 'B1'
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, every='Yes if RCP', everyESMA='Yes if ESMA', everyHKMA='Yes if HKMA', reportableHKMA=True, opv = 'Electronic'):

            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.extArgs({'submitOnly': True}))

            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
            swdml = self.receiver.DealGetSWDML(swig_pyapi.SWDML_4_2, deal['receiver'])
            swdml = self.mungeFn(self.receiver, deal['receiver'], swdml)
            deal['receiver'] = self.receiver.DealAffirm(deal['receiver'], swdml, self.receiver.pd, 'pyapi affirm')

            deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_AwaitingMyAction})['dvh']
            self.sender.pd.swDFReporting.swRegulatoryReportable = False
            self.sender.pd.swPriceFormingEvent =  False
            self.sender.pd.swESMAReporting.swObligatoryReporting = False
            self.sender.pd.swHKMAReporting.swObligatoryReporting = False

            deal['sender'] = self.sender.DealAffirm(deal['sender'], '', self.sender.pd, 'affirming without jur')

            self.assertDFReportingState(self.sender, deal['dealId'], [ 'NTR', 'CTR' ], 'RT')
            self.assertDFReportingState(self.sender, deal['dealId'], [ 'NTR', 'CTR' ], 'PET')
            self.assertDFReportingState(self.sender, deal['dealId'], [], 'CONF')

            self.assertHKMAReportingState(self.sender, deal['dealId'], ['NTR','NEX'], 'STATE:PTC')
            self.assertHKMAReportingState(self.sender, deal['dealId'], [], 'STATE:CONF')
            self.assertESMAReportingState(self.sender, deal['dealId'], ['NTR', 'NEX' ], 'STATE:PTC')
            self.assertESMAReportingState(self.sender, deal['dealId'], [], 'STATE:CONF')

    def testRemoveJurisdictionPTE(self):
        """Remove regime jurisdiction. We should see -Js."""

        self.sender.bic, self.receiver.bic = 'A_REP', 'B1'
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, every='Yes if RCP', everyESMA='Yes if ESMA'):

            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.fnArgs())

            # major 2
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **self.extArgs({'submitOnly': True}, makeId=False))

            deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)

            deal['sender'] = self.sender.waitFor({'dealId': deal['dealId'], 'contractState': 'Amended', 'newState': swig_pyapi.SWDS_AwaitingCptyAction, 'newStateStr': 'Pending'})['dvh']
            deal['sender'] = self.sender.DealPull(deal['sender'])

            # now sender says - enough i want to go out of J
            self.sender.pd.swDFReporting.swRegulatoryReportable = False
            self.sender.pd.swPriceFormingEvent =  False
            self.sender.pd.swESMAReporting.swObligatoryReporting = False

            # affirm needed to put on a notification for CompleteSubmittedDeal to work out what to do next
            deal['sender'] = self.sender.DealAffirm(deal['sender'], '', self.sender.pd, 'affirming without jur')
            deal = CompleteSubmittedDeal(self.sender, self.receiver, deal['sender'])

            self.assertDFReportingState(self.sender, deal['dealId'], [ 'NTR', 'NAM','CAM' ], 'RT')
            self.assertDFReportingState(self.sender, deal['dealId'], [ 'NTR' ], 'PET')
            self.assertDFReportingState(self.sender, deal['dealId'], [ 'NTR' ], 'CONF')
            self.assertDFReportingState(self.sender, deal['dealId'], [ 'NAM', 'NEX' ], 'STATE')
            # the first exit is spurious but do not know yet what to do about it
            # it happens because non-DF considers a -J to be an rcp flip
            # and considers that therefore you need to exit the last version
            # that is wrong ... but it is right if you -J because of a change of LE
            # and lots of tests look for that
            self.assertESMAReportingState(self.sender, deal['dealId'], ['NTR', 'NTR','NEX'], 'STATE:PTC')
            self.assertESMAReportingState(self.sender, deal['dealId'], ['NTR' ], 'STATE:CONF')

    def testNegotiateRCP__B_Affirm_B_As_RCP(self):
        """ Test changing the RCP sends/cancels correctly """
        self.sender.bic, self.receiver.bic = 'A_REP', 'B_REP'
        self.setRCP(self.sender, self.receiver)

        changeRCP = lambda: self.extArgs({'affirmWithSwdml':self.changeRCPFn})

        with SetDFData(self, every='Yes if RCP'):
            # Enable reports for B when RCP
            self.sender.reporting = False
            self.receiver.reporting = True
            self.receiver.pd.swPriceFormingEvent = True
            self.receiver.pd.swDFReporting.swRegulatoryReportable = True
            for rt in ('RT', 'PET', 'CONF'):
                setattr(self.receiver.pd.swDFReporting, 'swReport'+rt, 'Yes if RCP')
            # 2) A submits as RCP, B affirms back as RCP
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **changeRCP())
            # We expect RT NEW TRADE for A's initial submission and then RT CANCEL TRADE
            # when A accepts B's change of RCP by affirming it
            self.assertDFReportingState(self.sender, deal['dealId'], ['NTR', 'CTR'], 'RT')
            # We expect RT NEW TRADE for B from their initial affirm as RCP
            self.assertDFReportingState(self.receiver, deal['dealId'], ['NTR'], 'RT')
            # We expect no PET|CONF reports for A as they were not RCP when bilaterally affirmed
            self.assertDFReportingState(self.sender, deal['dealId'], [], 'PET')
            self.assertDFReportingState(self.sender, deal['dealId'], [], 'CONF')
            # We expect PET|CONF NEW TRADE for B post affirmation
            self.assertDFReportingState(self.receiver, deal['dealId'], ['NTR'], 'PET')
            self.assertDFReportingState(self.receiver, deal['dealId'], ['NTR'], 'CONF')

    def testNegotiateRCP__B_RCP(self):
        """ Test changing the RCP sends/cancels correctly """
        self.sender.bic, self.receiver.bic = 'A_REP', 'B_REP'
        self.setRCP(self.sender, self.receiver)

        changeNotional = lambda: self.extArgs({'affirmWithSwdml':self.mungeFn})

        with SetDFData(self, every='Yes if RCP'):
            # Enable reports for B when RCP
            self.receiver.pd.swPriceFormingEvent = True
            self.receiver.pd.swDFReporting.swRegulatoryReportable = True
            for rt in ('RT', 'PET', 'CONF'):
                setattr(self.receiver.pd.swDFReporting, 'swReport'+rt, 'Yes if RCP')
            # 3) A submits with B as RCP, B affirms back with changed economics only
            self.DFINFO.swReportingRegimeInformation.swReportingCounterpartyReference={'href': 'partyB'}
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **changeNotional())
            # A does not report
            self.assertDFReportingState(self.sender, deal['dealId'], [], 'RT')
            # We expect RT NEW TRADE from B's affirm as RCP
            self.assertDFReportingState(self.receiver, deal['dealId'], ['NTR'], 'RT')
            # We expect no PET|CONF reports for A as they were not RCP when bilaterally affirmed
            self.assertDFReportingState(self.sender, deal['dealId'], [], 'PET')
            self.assertDFReportingState(self.sender, deal['dealId'], [], 'CONF')
            # We expect PET|CONF NEW TRADE for B post affirmation
            self.assertDFReportingState(self.receiver, deal['dealId'], ['NTR'], 'PET')
            self.assertDFReportingState(self.receiver, deal['dealId'], ['NTR'], 'CONF')

    def testNegotiateRCP__B_Affirm_A_As_RCP(self):
        """ Test changing the RCP sends/cancels correctly """
        self.sender.bic, self.receiver.bic = 'A_REP', 'B_REP'
        self.setRCP(self.sender, self.receiver)

        changeRCP = lambda: self.extArgs({'affirmWithSwdml':self.changeRCPFn})

        with SetDFData(self, every='Yes if RCP'):
            # Enable reports for B when RCP
            self.receiver.pd.swPriceFormingEvent = True
            self.receiver.pd.swDFReporting.swRegulatoryReportable = True
            for rt in ('RT', 'PET', 'CONF'):
                setattr(self.receiver.pd.swDFReporting, 'swReport'+rt, 'Yes if RCP')
            # 4) A submits with B as RCP, B affirms back with A as RCP
            self.sender.reporting = True
            self.receiver.reporting = False
            self.DFINFO.swReportingRegimeInformation.swReportingCounterpartyReference={'href': 'partyB'}
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **changeRCP())
            # We expect RT NEW TRADE from A's affirm of B's change of RCP to A
            self.assertDFReportingState(self.sender, deal['dealId'], ['NTR'], 'RT')
            # B does not report
            self.assertDFReportingState(self.receiver, deal['dealId'], [], 'RT')
            # We expect PET|CONF NEW TRADE for A post affirmation
            self.assertDFReportingState(self.sender, deal['dealId'], ['NTR'], 'PET')
            self.assertDFReportingState(self.sender, deal['dealId'], ['NTR'], 'CONF')
            # We expect no PET|CONF reports for B as they were not RCP when bilaterally affirmed
            self.assertDFReportingState(self.receiver, deal['dealId'], [], 'PET')
            self.assertDFReportingState(self.receiver, deal['dealId'], [], 'CONF')

    @gen_curried_tests(omit=[True,False])
    def testRCPAffirmUSI(self, omit):
        """ Test reports are sent correctly when RCP affirms with USI tags omitted/cannot blankUSI on affirm """
        self.sender.bic, self.receiver.bic = 'A1', 'B_REP'
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, every='Yes if RCP'):
            amendArgs = self.extArgs({'affirmWithSwdml':self.omitUSIFn if omit else self.blankUSIFn})
            if omit:
                # A submits with B as RCP, B affirms with no USI tags - Reports normally
                deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **amendArgs)
                self.assertStandardDFDirectReports(self.sender, self.receiver, deal['dealId'])
            else:
                # A submits with B as RCP, B affirms with blank USI tags - fails as mandatory for RCP
                with AssertAPIError(swig_pyapi.SWERR_InvalidDeal):
                    CompleteDirectDeal(self.sender, self.receiver, self.path, **amendArgs)

    def testAddUniUSIFromInitialBlank(self):
        """ Deal is submitted without a USI then uniamended to have one """
        self.sender.bic, self.receiver.bic = 'A1', 'B_REP'
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, every='Yes if RCP', opv='Electronic'):
            # A submits to B as RCP with no USI and OPV set (so we report PET)
            # B picks up and adds USI, deal is completed
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.extArgs({'afterPickup': self.updateUniUsi}, addUSI=False))
            # We expect standard reporting with an extra RT|PET from the UniAmend
            self.assertStandardDFDirectReports(self.sender, self.receiver, deal['dealId'], extras=['RT','PET'])

    @gen_curried_tests(changeContext=[False, True])
    def testNegotiateUSI(self, changeContext):
        """ Test reports are sent/cancelled correctly when the USI/USI Namespace change """
        self.sender.bic, self.receiver.bic = 'A_REP', 'B_REP'
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, every='Yes if RCP', opv='Electronic'):
            # A submits as RCP with OPV set
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.extArgs({'submitOnly': True}))
            # A pulls
            deal['sender'] = self.sender.DealPull(deal['sender'])
            # Either the USI or USI context is changed and A Affirms again
            swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_4_2, deal['sender'])
            swdml = self.changeUSIFn(self.sender, deal['sender'], swdml, changeContext)
            deal['sender'] = self.sender.DealAffirm(deal['sender'], swdml, self.sender.pd, '')
            # Deal is taken to released
            deal = CompleteSubmittedDeal(self.sender, self.receiver, deal['sender'])
            # We expect RT|PET NEW TRADE and RT|PET CANCEL TRADE for the initial USI values,
            # then another RT|PET NEW TRADE for the new USI values on submit, and PET NEW TRADE
            self.assertDFReportingState(self.sender, deal['dealId'], ['NTR','CTR','NTR'], 'RT')
            self.assertDFReportingState(self.sender, deal['dealId'], ['NTR','CTR','NTR','NTR'], 'PET')
            # We expect CONF NEW TRADE at done
            self.assertDFReportingState(self.sender, deal['dealId'], ['NTR'], 'CONF')

    def testErrorCorrectAmendmentChangingUSI(self):
        # MWDEV-31145
        self.sender.bic, self.receiver.bic = 'A_REP', 'B_REP'
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, every='Yes if RCP'):
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.fnArgs())
            usi = self.usi
            # Non-error correction bi-amends cannot change the USI
            with AssertAPIError(swig_pyapi.SWERR_InvalidDeal):
                CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **self.fnArgs())
            self.usi = usi
            # Perform a bi-amend with the same USI
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **self.fnArgs(makeId=False))
            # Error corrections of post trade events cannot change the USI
            amendArgs = self.extArgs({'override': SetEC}, makeId=True) # Note a new USI is used
            with AssertAPIError(swig_pyapi.SWERR_InvalidDeal):
                CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **amendArgs)

    def testUnilateralUSI(self):
        """ Test reports are sent/cancelled correctly when the USI/USI Namespace change via unilateral USI """
        self.sender.bic, self.receiver.bic = 'A_REP', 'B_REP'
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, every='Yes if RCP'):
            # A submits as RCP, uniamends the USI then the deal is completed
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.extArgs({'afterSubmit': self.updateUniUsi}))

            # We expect: (behaviour altered for MWDEV-32088)
            # RT NEW TRADE for the initial RCP submission, RT CANCEL TRADE for the
            # USI uniamend and RT NEW TRADE for new USI values. PET|CONF report as normal
            self.assertDFReportingState(self.sender, deal['dealId'], ['NTR','CTR','NTR'], 'RT')
            self.assertStandardDFDirectReports(self.sender, self.receiver, deal['dealId'], skip=['RT'])

            # Uni USI cannot be updated post Done
            with AssertAPIError(swig_pyapi.SWERR_InvalidDeal):
                self.updateUniUsi(self.sender, deal['sender'])

        # MWDEV-32734 Non-RCP cant uni-update the USI
        # MWDEV-33137 Non-RCP cant uni-update the USI on a non eligible deal
        for case in (('A_REP', 'B_REP'), ('A1', 'B1')):
            self.sender.bic, self.receiver.bic = case
            self.setRCP(self.sender, self.receiver)
            with SetDFData(self, every='Yes if RCP'):
                with AssertAPIError(swig_pyapi.SWERR_InvalidDeal):
                    CompleteDirectDeal(self.sender, self.receiver, self.path, beforeAffirm=self.updateNonRCPUniUsi)

    # MWDEV-32678
    def testUnilateralUSIReverse(self):
        """ Test reports are sent correctly when the USI/USI Namespace change via unilateral USI when non-RCP submits """
        self.sender.bic, self.receiver.bic = 'A1', 'B_REP'
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, every='Yes if RCP'):
            # A submits as Non-RCP, B Picks Up and uniamends USI, deal is completed
            args = self.extArgs({'afterPickup': self.updateUniUsi, 'affirmWithSwdml':self.omitUSIFn})
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **args)

            # We expect: (behaviour altered for MWDEV-32088 and MWDEV-32678)
            # Normal reporting with an extra RT from the uniamend setting the USI.
            self.assertStandardDFDirectReports(self.sender, self.receiver, deal['dealId'], skip=['RT'])
            self.assertDFReportingState(self.receiver, deal['dealId'], ['NTR','NTR'], 'RT')

    def testUnilateralUSIPostAffirmWithChanges(self):
        """ Test reports are sent correctly when the USI/USI Namespace change via unilateral USI after the RCP affirms with changes when non-RCP submits """

        self.sender.bic, self.receiver.bic = 'A1', 'B_REP'
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, every='Yes if RCP'):
            # A submits as Non-RCP, B Picks Up and uniamends USI, affirms with changes, uniamends again, deal is completed
            args = self.extArgs({'afterPickup': self.updateUniUsi,
                                 'affirmWithSwdml': lambda who, dvh, swdml: self.omitUSIFn(who, dvh, self.mungeFn(who, dvh, swdml)),
                                 'afterAffirm': self.updateUniUsi})
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **args)

            # We expect: (behaviour altered for MWDEV-32088 and MWDEV-32678)
            # Normal reporting with RT|NEW TRADE on RCP Uniamend and affirm
            # RT|CANCEL+NEW TRADE with new USI values uniamend post RCP affirm
            self.assertDFReportingState(self.receiver, deal['dealId'], ['NTR','NTR','CTR','NTR'], 'RT')
            self.assertStandardDFDirectReports(self.sender, self.receiver, deal['dealId'], skip=['RT'])


    # MWDEV-32178
    @gen_curried_tests(swmlVer=[swig_pyapi.SWML_4_2, swig_pyapi.SWML_RECOMMENDED])
    def testUnilateralUSIFlipRCP(self, swmlVer):
        """ Test reports are sent/cancelled correctly when the USI/USI Namespace change via unilateral USI when arguing RCP """

        # MWDEV-32301 Make sure this works with both partyX and #partyX hrefs
        self.sender.bic, self.receiver.bic = 'A_REP', 'B_REP'
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, every='Yes if RCP'):
            # Enable reports for B when RCP
            self.receiver.pd.swPriceFormingEvent = True
            for rt in ('RT', 'PET', 'CONF'):
                setattr(self.receiver.pd.swDFReporting, 'swReport'+rt, 'Yes if RCP')

            def dealsinkUpdateUSI(who, dvh, swdml, **kwargs):
                if who == self.receiver:
                    uniUSI = SinkUpdate(swPrivateData(swDFReporting(swUSI=self._generateUSI(), swRegulatoryReportable=True)))
                    return self.receiver2.DealUpdate(dvh, uniUSI)
                return dvh

            amendArgs = self.extArgs({'affirmWithSwdml':self.changeRCPFn, 'afterAffirm':dealsinkUpdateUSI, 'swdmlVersion':swmlVer})

            # A submits as RCP, B picks up, Affirms making themselves RCP
            # B's dealsink then uniamends changing the USI
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **amendArgs)

            # We expect: (behaviour altered for MWDEV-32088)
            # RT|NEW TRADE for the initial RCP submission (sender)
            # RT|CANCEL TRADE for the initial RCP when the RCP is swapped (sender)
            # RT|NEW TRADE for new RCP on the initial USI values (receiver)
            # RT|CANCEL TRADE on the initial USI when USI is changed (receiver)
            # RT|NEW TRADE for the new USI values (receiver)
            # PET|NEW TRADE with the new USI values on submit (receiver)
            self.sender.reporting, self.receiver.reporting = False, True
            self.assertDFReportingState(self.sender, deal['dealId'], ['NTR','CTR'], 'RT')
            self.assertDFReportingState(self.receiver, deal['dealId'], ['NTR','CTR','NTR','NTR'], 'RT')
            self.assertStandardDFDirectReports(self.sender, self.receiver, deal['dealId'], skip=['RT', 'PET', 'CONF'])

    def testChangeEventId(self):
        """ Test messages are sent/cancelled correctly when the Event Id changes """
        self.sender.bic, self.receiver.bic = 'A_REP', 'B_REP'
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, every='Yes if RCP'):
            self.sender.pd.swDFReporting.swEventIdentifier = 0
            # Event Id is only editable post major 1
            with AssertAPIError(swig_pyapi.SWERR_InvalidDeal):
                CompleteDirectDeal(self.sender, self.receiver, self.path, **self.extArgs({'submitOnly': True}))
            del self.sender.pd.swDFReporting.swEventIdentifier
            # A submits as RCP, deal goes to released
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.fnArgs())
            # A submits an amendment with an event id of 2
            self.sender.pd.swDFReporting.swEventIdentifier = 2
            kwargs = self.fnArgs(makeId=False)
            kwargs.update({'submitOnly':True})
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **kwargs)
            # A pulls it and resubmits it with an event id of 3
            deal['sender'] = self.sender.DealPull(deal['sender'])
            self.sender.pd.swDFReporting.swEventIdentifier = 3
            deal['sender'] = self.sender.DealAffirm(deal['sender'], '', self.sender.pd, '')
            # Deal is taken to released
            deal = CompleteSubmittedDeal(self.sender, self.receiver, deal['sender'])
            # We expect RT NEW TRADE for the initial deal, then RT NEW AMEND and RT CANCEL AMEND
            # for the amendment with event id 2, followed by RT NEW AMEND for amendment/event id 3
            self.assertDFReportingState(self.sender, deal['dealId'], ['NTR','NAM','CAM','NAM'], 'RT')
            # We expect STATE NEW AMEND for the amendment on submit, then a STATE CANCEL AMEND/
            # STATE NEW AMEND pair for the resubmit, then a further STATE NEW AMEND on done.
            self.assertDFReportingState(self.sender, deal['dealId'], ['NAM','CAM','NAM','NAM'], 'STATE')
            # We expect PET|CONF NEW TRADE for the initial deal at major 1
            self.assertStandardDFDirectReports(self.sender, self.receiver, deal['dealId'], skip=['RT', 'STATE'])

    def testEventIdGeneration(self):
        """Test Event Id is generated correctly when not provided on an amendment"""
        self.sender.bic, self.receiver.bic = 'A_REP', 'B_REP'
        self.setRCP(self.sender, self.receiver)

        xpathEid= '//swml:swEventId[@id="DoddFrank_EventID"]/swml:swEventIdentifier'
        xpathERef = '//swml:swEventIdentifierReference'
        with SetDFData(self, rt='Yes if RCP'):
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.fnArgs())
            swml = Parse(self.sender.DealGetSWML(swig_pyapi.SWML_4_2, deal['sender']))
            self.assertFalse(HasNode(swml, xpathEid))
            self.assertFalse(HasNode(swml, xpathERef))

            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path)
            swml = Parse(self.sender.DealGetSWML(swig_pyapi.SWML_4_2, deal['sender']))
            self.assertEqual(GetValue(swml, xpathEid), 'MWMV2')
            self.assertEqual(GetAttribute(swml, xpathERef, 'href'), 'DoddFrank_EventID')

    def testUnilateralChanges(self):
        """ Test that unilateral changes are elided from reporting correctly """
        self.sender.bic, self.receiver.bic = 'A_REP', 'B_REP'
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, every='Do Not Report', opv='Electronic'):
            # A submits as RCP with reporting disabled, no reports are generated
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.extArgs({'submitOnly': True}))
            # A dealsink ack without changing reporting does not evoke a report
            dsAck = SinkUpdate(swPrivateData(swPrivateDealSinkConfirmation=1))
            deal['sender'] = self.sender.DealUpdate(deal['sender'], dsAck)
            # A unilateral update that changes a reporting field should evoke a report
            updXml = SinkUpdate(swPrivateData(swDFReporting(swReportRT='Yes if RCP', swReportPET='Yes if RCP')))
            deal['sender'] = self.sender.DealUpdate(deal['sender'], updXml)
            # A further dealsink ack shouldn't create a new report.
            # Turning off reports cancels any existing ones
            updXml = SinkUpdate(swPrivateData(swDFReporting(swReportRT='Do Not Report', swReportPET='Do Not Report')))
            deal['sender'] = self.sender.DealUpdate(deal['sender'], updXml)
            for rt in ('RT', 'PET'):
                # Sender thus expects NEW TRADE and CANCEL TRADE only
                self.assertDFReportingState(self.sender, deal['dealId'], ['NTR','CTR'], rt)
                # Receiver should not have generated any reports
                self.assertDFReportingState(self.receiver, deal['dealId'], [], rt)
            # FIXME: Test updating other reporting fields

        # FIXME: Test enabling PET and CONF post release

    def testBlankingOPV(self):
        # MWDEV-30240 Setting OPV to blank should cancel
        self.sender.bic, self.receiver.bic = 'A_REP', 'B_REP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Yes if RCP', opv='Electronic'):
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.extArgs({'submitOnly': True}))
            deal['sender'] = self.sender.DealPull(deal['sender'])
            updXml = SinkUpdate(swPrivateData(swOffPlatformVerificationType=''))
            deal['sender'] = self.sender.DealUpdate(deal['sender'], updXml)
            # We expect A PET NEW|CANCEL TRADE since OPV was set, then cancelled
            self.assertDFReportingState(self.sender, deal['dealId'], ['NTR','CTR'], 'PET')

    def testOPVFromStatic(self):
        # MWDEV-32315
        # Submitting with OPV blank should report unverified PET if unverified
        # is set in static (as it is here for LE 'A_UREP'). Unverified PET should
        # also be sent for error corrections.
        self.sender.bic, self.receiver.bic = 'A_UREP', 'B_REP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Yes if RCP', opv=''):
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.fnArgs())
            amendArgs = self.extArgs({'override': SetEC}, makeId=False)
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **amendArgs)
            # We expect an unverified then a verified PET for the sender
            # on submit, and again for the error correction.
            self.assertDFReportingState(self.sender, deal['dealId'], ['NTR','NTR','NTR','NTR'], 'PET')

    @gen_curried_tests(a_is_rcp=(True, False))
    def testEarlyDirect(self, a_is_rcp):
        """Test early reporting for direct deals """

        # 1) A submits as a voluntary report to early reporter B with B as the RCP
        # 2) A submits to early reporter B with themselves as the RCP
        self.sender.bic, self.receiver.bic = (('A_MASK', 'A_REP')[a_is_rcp], 'B_ERLY')
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, every='Yes if RCP', voluntary=True, opv='Electronic'):
            # Set the submitter/RCP's OPV flag so they report unverified PET
            self.sender.pd.swPriceFormingEvent, self.receiver.pd.swPriceFormingEvent = True, True
            self.sender.pd.swOffPlatformVerificationType, self.receiver.pd.swOffPlatformVerificationType = 'Electronic', 'Electronic'
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.fnArgs())
            # if A is the RCP, B does not report. We expect RT|PET NEW TRADE for A.
            # Otherwise We expect early RT|PET NEW TRADE reports for B, once on A's submit,
            # and again on B's affirm. For A we expect RT|PET NEW TRADE on
            # their submit and again on B's affirm taking the deal to done.
            for who in (self.sender, self.receiver):
                for rt in ('RT', 'PET'):
                    if a_is_rcp:
                        expected = [] if who ==self.receiver else ['NTR'] if rt == 'RT' else ['NTR','NTR']
                    else:
                        expected = ['NTR','NTR'] if who.reporting or (who.voluntary and rt == 'PET') else []
                    self.assertDFReportingState(who, deal['dealId'], expected, rt)

    def _submitAndPullEarlyReport(self):
        # A submits to early reporter B with B as the RCP, then pulls
        self.sender.bic, self.receiver.bic = 'A1', 'B_ERLY'
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, every='Yes if RCP', opv='Electronic'):
            # Set the senders OPV flag so they report PET immediately
            self.sender.pd.swPriceFormingEvent, self.receiver.pd.swPriceFormingEvent = True, True
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.extArgs({'submitOnly': True}))
            # Sender withdraws
            deal['sender'] = self.sender.DealPull(deal['sender'])
        return deal

    @gen_curried_tests(reaffirm=(True, False))
    def testEarlyDirectPullAffirmResubmit(self, reaffirm):
        """Test early reporting for direct deals that are pulled then withdrawn/resubmitted"""
        deal = self._submitAndPullEarlyReport()
        with SetDFData(self, every='Yes if RCP', opv='Electronic'):
            if reaffirm:
                deal['sender'] = self.sender.DealAffirm(deal['sender'], '', self.sender.pd, '')
            else:
                deal['sender'] = self.sender.DealWithdraw(deal['sender'])
            # If withdrawn, we expect early RT|PET NEW TRADE reports for B and
            # no reports for A, then RT|PET CANCEL TRADE on the withdraw.
            # If reaffirmed, we expect early RT|PET NEW TRADE reports for B only from the
            # first submit - subsequent pulls and reaffirms do not send early reports.
            for who in (self.sender, self.receiver):
                for rt in ('RT', 'PET'):
                    if reaffirm:
                        expected = ['NTR'] if who.reporting else []
                    else:
                        expected =  ['NTR','CTR'] if who.reporting else []
                    self.assertDFReportingState(who, deal['dealId'], expected, rt)

    def errorCorrectSetBackload(self, swdml, isBackload):
        """ Error correct a deal to swap whether its a backload deal """
        swdml = RemoveNode(swdml, '//swml:swBackLoadingFlag')
        if isBackload:
            swdml = ImportFragmentAfter(swdml, '//swml:swStandardSettlementInstructions', '<swBackLoadingFlag>true</swBackLoadingFlag>', namespace='swml')
        return SetEC(swdml)

    @gen_curried_tests(case=cases)
    def testBackload(self, case):
        """Test that backloaded deals report as STATE NEW TRADE, not RT/PET/CONF"""
        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/USD_VANILLA_BACKLOAD.xml.swdml.xml}}'
        self.sender.bic, self.receiver.bic, _ = case
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Yes if RCP', voluntary=True, pfe=False):
            # In DF, backloaded deals are reported as STATE NEW TRADE only.
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
            # Error correcting backloaded without changing the backloaded flag deals sends STATE NEW TRADE again.
            amendArgs = self.extArgs({'override': SetEC}, makeId=False)
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path, **amendArgs)
            for who in (self.sender, self.receiver):
                for rt in ('RT', 'PET', 'CONF'):
                    self.assertDFReportingState(who, deal['dealId'], [], rt)
                reporting = who.reporting or who.voluntary
                expected = ['NTR', 'NTR', 'NTR', 'NTR'] if reporting and who == self.sender else ['NTR', 'NTR'] if reporting else []
                self.assertDFReportingState(who, deal['dealId'], expected, 'STATE')

    def testBackloadPreference(self):
        """Test that backloaded deals report STATE using the CONF reporting pref (MWDEV-36493)"""
        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/USD_VANILLA_BACKLOAD.xml.swdml.xml}}'
        self.sender.bic, self.receiver.bic = 'A_REP', 'B1'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, conf='Do Not Report', lifecycle='Yes if RCP', pfe=False):
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
            self.assertDFReportingState(self.sender, deal['dealId'], [], 'STATE')
        with SetDFData(self, conf='Yes if RCP', lifecycle='Do Not Report', pfe=False):
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
            self.assertDFReportingState(self.sender, deal['dealId'], ['NTR','NTR'], 'STATE')

    @gen_curried_tests(withdraw=[True,False], revert=[True,False])
    def testBackloadECToNonBackload(self, withdraw, revert):
        # MWDEV-32806: Error correct a deal from backloaded to non backloaded (and possibly back again)
        # FIXME: Voluntary reporting
        path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/USD_VANILLA_BACKLOAD.xml.swdml.xml}}'
        clearBackloaded = lambda swdml: self.errorCorrectSetBackload(swdml, False)
        setBackloaded = lambda swdml: self.errorCorrectSetBackload(swdml, True)

        self.sender.bic, self.receiver.bic = 'A_REP', 'B_REP'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Yes if RCP', pfe=False, opv='Electronic'):
            deal = CompleteDirectDeal(self.sender, self.receiver, path, **self.fnArgs())
        with SetDFData(self, every='Yes if RCP', pfe=True, opv='Electronic'):
            amendArgs = self.extArgs({'override':clearBackloaded}, makeId=False)
            if withdraw and not revert:
                amendArgs.update({'submitOnly': True})
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path, **amendArgs)
        if not revert:
            if withdraw:
                deal['sender'] = self.sender.DealWithdraw(deal['sender'])
        else:
            # MWDEV-32353 (et al): Can't set PFE to true when EC'ing back to backloaded
            amendArgs = self.extArgs({'override':setBackloaded}, makeId=False)
            with SetDFData(self, every='Yes if RCP', pfe=True, opv='Electronic'):
                with AssertAPIError(swig_pyapi.SWERR_InvalidXML):
                    CompleteAmendment(self.sender, self.receiver, deal['sender'], path, **amendArgs)

            with SetDFData(self, every='Yes if RCP', pfe=False, opv='Electronic'):
                if withdraw:
                    amendArgs.update({'submitOnly': True})
                deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], path, **amendArgs)
                if withdraw:
                    deal['sender'] = self.sender.DealWithdraw(deal['sender'])
        # In DF, the backloaded deal is reported as STATE NEW TRADE (twice if
        # the submitter is the RCP, once on submit, once on affirm).
        # Error correcting it to non backloaded sends STATE CANCEL TRADE
        # to cancel the STATE, then RT|PET NEW TRADE.
        # If the error correction gets to done we send CONF NEW TRADE,
        # if withdrawn then RT|PET CANCEL TRADE and STATE NEW TRADE to
        # reinstate the original report.

        # If we then revert the error correction we send RT|PET CANCEL TRADE
        # to cancel the RT|PET, then STATE NEW TRADE.
        # If the reverting error correction gets to done we send STATE NEW TRADE,
        # if withdrawn then STATE CANCEL TRADE and RT|PET NEW TRADE to
        # reinstate the original report.
        for who in (self.sender, self.receiver):
            reporting = who.reporting or who.voluntary
            for rt in ('RT', 'PET', 'CONF'):
                if withdraw and not revert:
                    expected = [] if not reporting or rt == 'CONF' else ['NTR','CTR']
                else:
                    expected = [] if not reporting else ['NTR','NTR'] if rt == 'PET' else ['NTR']
                if reporting and revert and rt != 'CONF':
                    expected += ['CTR','NTR'] if withdraw else ['CTR']
                self.assertDFReportingState(who, deal['dealId'], expected, rt)

            expected = ['NTR','NTR','CTR'] if reporting and who == self.sender else ['NTR','CTR'] if reporting else []
            if not revert:
                if withdraw and not revert and len(expected):
                    expected += ['NTR']
            elif len(expected):
                expected += ['NTR','CTR'] if withdraw else ['NTR','NTR']
                if withdraw and revert:
                    expected.insert(1, 'CTR') # We cancel the initial STATE too
            self.assertDFReportingState(who, deal['dealId'], expected, 'STATE')

    @gen_curried_tests(withdraw=[True,False])
    def testNonBackloadECToBackload(self, withdraw):
        # MWDEV-32806: Error correct a deal from non backloaded to backloaded
        # FIXME: Voluntary reporting
        setBackloaded = lambda swdml: self.errorCorrectSetBackload(swdml, True)
        self.sender.bic, self.receiver.bic = 'A_REP', 'B_MASK'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Yes if RCP', opv='Electronic', voluntary=True):
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.fnArgs())

        # MWDEV-32353 (et al): Can't set PFE to false when EC'ing back to non-backloaded
        amendArgs = self.extArgs({'override':setBackloaded}, makeId=False)
        with SetDFData(self, every='Yes if RCP', pfe=True, opv='Electronic', voluntary=True):
            with AssertAPIError(swig_pyapi.SWERR_InvalidXML):
                CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **amendArgs)

        with SetDFData(self, every='Yes if RCP', pfe=False, opv='Electronic', voluntary=True):
            if withdraw:
                amendArgs.update({'submitOnly': True})
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **amendArgs)
            if withdraw:
                # Make sure receiver reports PET
                deal['receiver'] = self.receiver.DealPickup(deal['receiver'], self.receiver.pd)
                deal['sender'] = self.sender.waitFor({'dealId':deal['dealId'], 'newState':swig_pyapi.SWDS_AwaitingCptyAction})['dvh']
                deal['sender'] = self.sender.DealWithdraw(deal['sender'])
                deal['receiver'] = self.receiver.waitFor({'dealId':deal['dealId'], 'newStateStr':'Cancelled'})['dvh']
                deal['receiver'] = self.receiver.DealAcknowledge(deal['receiver'])
        # We expect normal RT|PET|CONF reporting for the initial deal.
        # Error correcting non backloaded deal to backloaded sends RT|PET CANCEL TRADE
        # For the original deal, then STATE NEW TRADE for the backloaded deal.
        # If the error correction is withdrawn we send STATE CANCEL TRADE to cancel it
        # and RT|PET NEW TRADE to reinstate the original report.
        for who in (self.sender, self.receiver):
            expected = [] if who.voluntary else ['NTR','CTR','NTR'] if withdraw else ['NTR','CTR']
            self.assertDFReportingState(who, deal['dealId'], expected, 'RT')
            expected = ['NTR','CTR'] if who.voluntary else ['NTR','NTR','CTR']
            if withdraw:
                if who.voluntary:
                    expected = ['NTR'] # We don't cancel previous reports on ChatCloseAck, so nothing to reinstate
                else:
                    expected += ['NTR']
            self.assertDFReportingState(who, deal['dealId'], expected, 'PET')
            expected = ['NTR'] if withdraw else ['NTR','CTR']
            self.assertDFReportingState(who, deal['dealId'], ['NTR'], 'CONF') # Note we dont cancel CONF
            if withdraw:
                expected = ['NTR','CTR'] if who == self.sender else []
            else:
                expected = ['NTR', 'NTR'] if who == self.sender else ['NTR']
            self.assertDFReportingState(who, deal['dealId'], expected, 'STATE')

    def testQueryByUSI(self):
        """ Test booking a trade and Querying by USI."""
        self.sender.bic, self.receiver.bic = 'A_REP', 'B_REP'
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, rt='Yes if RCP'):
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.extArgs({'submitOnly': True}))
        # QueryDeals
        swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_4_2, deal['sender'])
        usiXPathRoot = '//swml:SWDML//swml:swReportingRegimeInformation[swml:swJurisdiction="DoddFrank"]/swml:swUniqueTransactionId/'
        usiNS = GetValue(swdml, usiXPathRoot + 'swml:swIssuer')
        usi = GetValue(swdml, usiXPathRoot + 'swml:swTradeId')
        res = self.sender.QueryDeals(SinkQuery(USI=usi, USINamespace=usiNS, ExtendedInfo=1))
        ids = [int(value) for value in GetValues(res, 'tradeId')]
        self.assertIn(deal['dealId'], ids)
        # now check that when querying with extendedInfo, result has USI and USINamespace present
        uniqueNSs = list(set(GetValues(res, '//swTemplatedField[@id="USI Namespace"]')))
        uniqueUSIs = list(set(GetValues(res, '//swTemplatedField[@id="USI Value"]')))
        self.assertItemsEqual([usiNS], uniqueNSs)
        self.assertItemsEqual([usi], uniqueUSIs)
        # now check with various match styles
        # the queries are so slow, we add the tradeId to make sure we get the data in a 'reasonable' time
        for match, text in [("prefix", usi[:10]), ("suffix", usi[-10:]), ("contains", usi[10:-10])]:
            msq = SinkQuery(USI={'text': text, 'match': match },
                            USINamespace={'text': usiNS },
                            ExtendedInfo=1)
            res = self.sender.QueryDeals(msq)
            uniqueNSs = list(set(GetValues(res, '//swTemplatedField[@id="USI Namespace"]')))
            uniqueUSIs = list(set(GetValues(res, '//swTemplatedField[@id="USI Value"]')))
            self.assertItemsEqual([usiNS], uniqueNSs)
            self.assertItemsEqual([usi], uniqueUSIs)

        # GetReportingStatus
        with SetCapability(self.sender, swig_pyapi.SW_CAP_REPORTING_STATUS_XMLFORMAT):
            rsq = ReportingStatusQuery(reportId=self.usi, reportIdContext='101ABCDEFG')
            res = self.sender.DealGetReportingStatus(rsq, 0)
        # Verify the returned details are all for the requested USI+NS
        uniqueNSs = list(set(GetValues(res,'//trade/reportingStatusData/regulatoryReportingTradeIdentifier/swIssuer')))
        uniqueUSIs = list(set(GetValues(res,'//trade/reportingStatusData/regulatoryReportingTradeIdentifier/swTradeId')))
        self.assertItemsEqual([usiNS], uniqueNSs)
        self.assertItemsEqual([usi], uniqueUSIs)

        # now check the multiple
        with SetDFData(self, rt='Yes if RCP'):
            deal2 = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.extArgs({'submitOnly': True}))
        # QueryDeals
        swdml2 = self.sender.DealGetSWDML(swig_pyapi.SWML_4_2, deal2['sender'])
        usiNS2 = GetValue(swdml2, usiXPathRoot + 'swml:swIssuer')
        usi2 = GetValue(swdml2, usiXPathRoot + 'swml:swTradeId')
        msq = SinkQuery(USI={'text': ';'.join([usi, usi2]), 'match' : 'oneof' },
                        USINamespace={'text': usiNS },
                        ExtendedInfo=1)
        res = self.sender.QueryDeals(msq)
        uniqueNSs = list(set(GetValues(res, '//swTemplatedField[@id="USI Namespace"]')))
        uniqueUSIs = list(set(GetValues(res, '//swTemplatedField[@id="USI Value"]')))
        self.assertItemsEqual([usiNS], uniqueNSs)
        self.assertItemsEqual([usi, usi2], uniqueUSIs)

    @gen_curried_tests(statusType=['XML', 'CSV'])
    def testStatus(self, statusType):
        """ Test that the XML or CSV format output for reporting works """
        with SetCapability([self.sender, self.receiver],
                           swig_pyapi.SW_CAP_REPORTING_STATUS_XMLFORMAT,
                           1 if statusType == 'XML' else 0, old_value=0):
            self.sender.bic, self.receiver.bic = 'A_REP', 'B_REP'
            self.setRCP(self.sender, self.receiver)

            with SetDFData(self, rt='Yes if RCP'):
                deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.extArgs({'submitOnly': True}))

            for actor in (self.sender, self.receiver):
                notif = actor.waitFor({'dealId': deal['dealId'], 'newState': swig_pyapi.SWDS_ReportInfo})['newStateStr']
                hist = self.getReportHistory(actor, deal['dealId'], DF, 'RT', True)
                self.assertEqual(notif, hist)

    def testPermissions(self):
        """Users without the various DFReportingTab permissions should fail to do certain actions."""
        self.sender_np.bic, self.receiver_np.bic = 'A_REP', 'B_REP'
        self.setRCP(self.sender_np, self.receiver_np)

        with SetDFData(self, rt='Yes if RCP'):
            with AssertAPIError(swig_pyapi.SWERR_InvalidDeal):
                deal = CompleteDirectDeal(self.sender_np, self.receiver_np, self.path, **self.extArgs({'submitOnly': True}))

    def testUnilateralUpdates(self):
        """Users without the various DFReportingTab permissions should fail to do unilateral updates actions."""
        self.sender.bic, self.receiver.bic = 'A_REP', 'B_REP'
        self.setRCP(self.sender, self.receiver)

        deal = None
        with SetDFData(self, rt='Yes if RCP'):
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.extArgs({'submitOnly': True}))

        self.sender_np.bic, self.receiver_np.bic = 'A_REP', 'B_REP'
        self.setRCP(self.sender_np, self.receiver_np)
        with AssertAPIError(swig_pyapi.SWERR_InvalidDeal):
            su = SinkUpdate(swPrivateData(swOffPlatformVerificationType='Electronic'))
            deal = self.sender_np.DealUpdate(deal['sender'], su)

    def testMultipleRepStatus(self):
        """Test that querying mutiple trades gets xml in correct format. MWDEV-31146"""
        self.sender.bic, self.receiver.bic = 'A_REP', 'B_REP'
        self.setRCP(self.sender, self.receiver)

        dealIds = []
        with SetDFData(self, rt='Yes if RCP'):
            for i in xrange(3):
                dealIds += [str(CompleteDirectDeal(self.sender, self.receiver, self.path, **self.extArgs({'submitOnly': True}))['dealId'])]

        with SetCapability(self.sender, swig_pyapi.SW_CAP_REPORTING_STATUS_XMLFORMAT):
            res = self.sender.DealGetReportingStatus(ReportingStatusQuery(deals(tradeId=dealIds)), 0)
        uniqueResults = list(set(GetValues(res,'//trade/tradeID')))
        self.assertItemsEqual(sorted(dealIds), sorted(uniqueResults))

    def testDuplicateUSIs(self):
        """Test a couple of duplicate usi cases"""
        self.sender.bic, self.receiver.bic = 'A_REP', 'B_REP'
        self.setRCP(self.sender, self.receiver)

        with SetDFData(self, rt='Yes if RCP'):
            # Complete a direct deal with usi A
            kwargs = self.extArgs({'submitOnly': True}) # generates a new usi
            usiA = self.usi
            dealA = CompleteDirectDeal(self.sender, self.receiver, self.path, **kwargs)

            # Submitting another deal with the same usi (A) should fail with 'duplicate id' error
            # Even is 'receiver' is submitting ...
            with AssertAPIError(swig_pyapi.SWERR_DuplicateID):
                CompleteDirectDeal(self.sender, self.receiver, self.path, **kwargs)
                CompleteDirectDeal(self.receiver, self.sender, self.path, **kwargs)

            # Just submit a new direct deal with a new usi B
            kwargs = self.extArgs({'submitOnly': True}) # generates a new usi
            usiB = self.usi
            dealB = CompleteDirectDeal(self.sender, self.receiver, self.path, **kwargs)

            # Submitting another deal with the same usi (B) should fail with 'duplicate id' error
            # (even though deal not picked up by other side)
            # Even is 'receiver' is submitting ...
            with AssertAPIError(swig_pyapi.SWERR_DuplicateID):
                CompleteDirectDeal(self.sender, self.receiver, self.path, **kwargs)
                CompleteDirectDeal(self.receiver, self.sender, self.path, **kwargs)

            # Withdraw original B trade
            self.sender.DealWithdraw(dealB['sender'])

            # Now the deal should submit ok with that usi (B) again
            dealB = CompleteDirectDeal(self.sender, self.receiver, self.path, **kwargs)

            # Trying to uniamend that deal to have usi A should fail (as it already exists)
            with AssertAPIError(swig_pyapi.SWERR_DuplicateID):
                dealB['sender'] = self.sender.DealUpdate(dealB['sender'], SinkUpdate(swPrivateData(swDFReporting(swUSI=usiA))))

            # Uniamned the deal A to have usi C
            kwargs = self.extArgs({'submitOnly': True}) # generates a new usi
            usiC = self.usi
            self.sender.DealUpdate(dealA['sender'], SinkUpdate(swPrivateData(swDFReporting(swUSI=usiC))))

            # Trying to uniamend deal B to have usi C as well, should fail
            with AssertAPIError(swig_pyapi.SWERR_DuplicateID):
                dealB['sender'] = self.sender.DealUpdate(dealB['sender'], SinkUpdate(swPrivateData(swDFReporting(swUSI=usiC))))

            # Should also error when trying to enter a new deal with usi C
            with AssertAPIError(swig_pyapi.SWERR_DuplicateID):
                CompleteDirectDeal(self.sender, self.receiver, self.path, **kwargs)
                CompleteDirectDeal(self.receiver, self.sender, self.path, **kwargs)


    jfsaAmendOblCases = make_test_cases(
        fields=[  'Sender', 'Receiver' ],
        cases=[ ( 'A_REP',  'B_REP'  ),
                ( 'A_REP',  'B1'     ),
                ( 'A1',     'B1'     ),
                ( 'A1',     'B_REP'  )])

    @gen_curried_tests(case=jfsaAmendOblCases, amendCase=jfsaAmendOblCases)
    def testAmendESMAHKMAJFSAObligation(self, case, amendCase):
        self.sender.bic, self.receiver.bic = case
        self.setRCP(self.sender, self.receiver)

        prefix = self.community_prefix
        self.sender.les = (prefix+'BK'+case[0], prefix+'BK'+amendCase[0])
        self.receiver.les = (prefix+'BK'+case[1], prefix+'BK'+amendCase[1])

        with SetDFData(self, every="Do Not Report", everyESMA='Yes if ESMA', everyHKMA='Yes if HKMA', everyJFSA='Yes if JFSA', reportableHKMA=True):
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.fnArgs())

        sender_visible = self.sender.isVisible()
        receiver_visible = self.receiver.isVisible()

        self.sender.bic, self.receiver.bic = amendCase
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every="Do Not Report", everyESMA='Yes if ESMA', everyHKMA='Yes if HKMA', everyJFSA='Yes if JFSA', reportableHKMA=True):
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **self.fnArgs(makeId=False))

        for who, vis in ((self.sender, sender_visible), (self.receiver, receiver_visible)):

            if vis:
                if who == self.sender:
                    ptcExpect = [ 'NTR' ]
                else:
                    ptcExpect = []

                confExpect = [ 'NTR' ]

            else:
                ptcExpect, confExpect = ([], [])

            # visibility is different after the amend
            if who.isVisible():
                if who == self.sender:
                    ptcExpect += [ 'NTR' ]
                confExpect += [ 'NTR' ]
            elif confExpect:
                confExpect += [ 'NEX' ]

            self.assertESMAReportingState(who, deal['dealId'], ptcExpect, 'STATE:PTC', leFilter = who.les)
            self.assertESMAReportingState(who, deal['dealId'], confExpect, 'STATE:CONF', leFilter = who.les)

            self.assertHKMAReportingState(who, deal['dealId'], ptcExpect, 'STATE:PTC', leFilter = who.les)
            self.assertHKMAReportingState(who, deal['dealId'], confExpect, 'STATE:CONF', leFilter = who.les)
            self.assertJFSAReportingState(who, deal['dealId'], ptcExpect, 'STATE:PTC', leFilter = who.les)
            self.assertJFSAReportingState(who, deal['dealId'], confExpect, 'STATE:CONF', leFilter = who.les)

    @disabled("test fails for non-DF and DF. Looks like never implemented")
    def testExitReportOnLEChange(self):
        """ Test Exit report on LE change after pickup resulting in out of jurisdiction """

        self.sender.bic, self.receiver.bic = 'A_REP', 'B1'
        self.setRCP(self.sender, self.receiver)

        def changeLE(who, dvh, swdml):

            if who == self.receiver:
                return self.mungeFn(who, dvh, swdml)
            else:
                swdml = Parse(swdml)
                swdml = SetValue(swdml,'//swml:SWDML/swml:swLongFormTrade/swml:swStructuredTradeDetails/swml:FpML/swml:party[@id="partyA"]/swml:partyName', '0011BKA1')
                swdml = SetValue(swdml,'//swml:SWDML/swml:swLongFormTrade/swml:swStructuredTradeDetails/swml:FpML/swml:party[@id = "partyA"]/swml:partyId', '0011BKA1')
                return swdml

        with SetDFData(self, every='Yes if RCP', everyESMA='Yes if ESMA', everyHKMA='Yes if HKMA', everyJFSA='Yes if JFSA', opv='Electronic', reportableHKMA=True):
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.extArgs({'affirmWithSwdml': changeLE}))

            #self.assertHKMAReportingState(self.sender, deal['dealId'], ['NTR','NEX'], 'STATE:PTC')
            self.assertESMAReportingState(self.sender, deal['dealId'], ['NTR','NEX'], 'STATE:PTC')

    def mungeToDFChangeUSI_UTI(self, who, dvh, swdml, addUSIA, addUSIB):
        swdml = RemoveNode(swdml, '//swml:SWDML/swml:swTradeEventReportingDetails')
        regimeInfo = self.regimeInfo(True, addUSIB if who == self.receiver else addUSIA, False)
        return ImportFragmentAfter(swdml, '//swml:swLongFormTrade', regimeInfo, namespace='swml')

    @gen_curried_tests(addUSIA=[True, False], addUSIB=[True, False])
    @disabled('Test never enabled')
    def testJFSAToDF(self, addUSIA, addUSIB):
        self.sender.bic, self.receiver.bic = 'A_JFRS', 'B_JFRS'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every="Do Not Report", everyJFSA='Yes if JFSA', regulatoryReportable=False):
            extArgs = self.extArgs({'affirmWithSwdml':lambda who, dvh, swdml: self.mungeToDFChangeUSI_UTI(who, dvh, swdml, addUSIA, addUSIB)}, venues=[JFSA])
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **extArgs)

        self.assertJFSAReportingState(self.sender, deal['dealId'], ['NTR', 'CTR', 'NTR'] if addUSIA or addUSIB else ['NTR'], 'STATE:PTC')
        self.assertJFSAReportingState(self.receiver, deal['dealId'], ['NTR'] if not addUSIA else ['NTR', 'CTR', 'NTR'], 'STATE:PTC')
        self.assertJFSAReportingState(self.sender, deal['dealId'], ['NTR'], 'STATE:CONF')
        self.assertJFSAReportingState(self.receiver, deal['dealId'], ['NTR'], 'STATE:CONF')

    def testMWDEV35687(self):
        self.sender.bic, self.receiver.bic = 'A1', 'B1'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every="Do Not Report", everyJFSA='Yes if JFSA'):
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.fnArgs(venues=[]))

        self.sender.bic, self.receiver.bic = 'A_JFRS', 'B1'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every="Do Not Report", everyJFSA='Yes if JFSA', regulatoryReportable=False):
            CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **self.fnArgs(makeId=True, addUSI=False, addJFSAUTI=True, venues=[JFSA]))

    @disabled("Tests a rule that has been disabled as part of MWDEV-40578 - disabling this test also until the validity of that rule is decided.")
    def testMWDEV35746_2(self):
        # Submit and error correct a deal
        self.sender.bic, self.receiver.bic = 'A_JFRS', 'B_JFRS'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Do Not Report', everyJFSA='Yes if JFSA', regulatoryReportable=False):
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.fnArgs(venues=[JFSA]))
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **self.fnArgs(makeId=False, venues=[JFSA]))
            with AssertAPIError(swig_pyapi.SWERR_InvalidDeal):
                amendArgs = self.extArgs({'override': SetEC}, makeId=True, venues=[JFSA])
                deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **amendArgs)

    @gen_curried_tests(addDF=[False, True])
    def testMWDEV36276(self, addDF):
        # Submit and error correct a deal
        self.sender.bic, self.receiver.bic = 'A_JFRS', 'B_JFRS'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Do Not Report', everyJFSA='Yes if JFSA', regulatoryReportable=False):
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.fnArgs(venues=[JFSA]))
            venues = [JFSA, DF] if addDF else [JFSA]
            amendArgs = self.extArgs({'override': SetEC}, makeId=True, venues=venues)
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **amendArgs)
            deal = CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **self.fnArgs(makeId=False, addUSI=False, addJFSAUTI=False, venues=[JFSA]))

    def testMWDEV37598(self):
        with SetCapability(self.sender, swig_pyapi.SW_CAP_REPORTING_STATUS_XMLFORMAT):
            self.sender.bic, self.receiver.bic = 'A_LEI', 'B_JFRS'
            self.setRCP(self.sender, self.receiver)
            with SetDFData(self, every='Do Not Report', everyJFSA='Yes if JFSA', regulatoryReportable=False):
                deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.fnArgs(venues=[JFSA]))
                self.assertJFSAReportingState(self.sender, deal['dealId'], [], 'STATE:PTC')
                self.assertJFSAReportingState(self.receiver, deal['dealId'], ['NTR'], 'STATE:CONF')

    def testMWDEV36176(self):
        self.sender.bic, self.receiver.bic = 'A_JFUTI', 'B_JFUTI'
        self.setRCP(self.sender, self.receiver)
        with SetDFData(self, every='Yes if RCP', everyJFSA='Yes if JFSA'):
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.extArgs({'submitOnly': True}))
            deal['sender'] = self.sender.DealPull(deal['sender'])
            swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_4_2, deal['sender'])
            swdml = self.changeUSIFn(self.sender, deal['sender'], swdml, True)
            deal['sender'] = self.sender.DealAffirm(deal['sender'], swdml, self.sender.pd, '')
            # Deal is taken to released
            deal = CompleteSubmittedDeal(self.sender, self.receiver, deal['sender'])
            CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path, **self.fnArgs(makeId=False, addUSI=False))

    def testMWDEV36616(self):
        deal = self._submitAndPullEarlyReport()
        swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_4_2, deal['sender'])
        swdml = self.changeUSIFn(self.sender, deal['sender'], swdml)
        swdml = self.changeRCPFn(self.sender, deal['sender'], swdml, receiverOnly=False)
        pdItems = ('swReportRT', 'swReportPET', 'swReportCONF', 'swReportLIFECYCLE')
        for k in pdItems:
            setattr(self.sender.pd.swDFReporting, k, 'Yes if RCP')
            setattr(self.receiver.pd.swDFReporting, k, 'Do Not Report')
        setattr(self.sender.pd, 'swPriceFormingEvent', True)
        setattr(self.sender.pd.swDFReporting, 'swRegulatoryReportable', True)
        deal['sender'] = self.sender.DealAffirm(deal['sender'], swdml, self.sender.pd, '')
        # Deal is taken to released
        deal = CompleteSubmittedDeal(self.sender, self.receiver, deal['sender'])
        # Deal is now biamended without throwing error 'GTR doesn't support changing the ID during a post trade event, please cancel and rebook'
        CompleteAmendment(self.sender, self.receiver, deal['sender'], self.path)

    def testBIE(self):

        self.sender.bic, self.receiver.bic = 'A_REP', 'B_MASK'
        self.setRCP(self.sender, self.receiver)

        cXml = cancellation(swCancellationType='BookedInError',
                            swModificationTradeDate='2012-01-24', swModificationEffectiveDate='2012-01-24')

        with SetDFData(self, every='Yes if RCP', everyHKMA='Yes if HKMA', reportableHKMA=True):
            # A submits as RCP. B affirms back with a notional change
            deal = CompleteDirectDeal(self.sender, self.receiver, self.path, **self.extArgs({'affirmWithSwdml':self.mungeFn}))

        # Then cancelled
        with SetDFData(self, every='Yes if RCP', pfe=None, everyHKMA='Yes if HKMA', reportableHKMA=True):
            deal = CompleteCancellation(self.sender, self.receiver, deal['sender'], cXml.toxml(), **self.fnArgs())

        #print 'deal: ', deal['dealId']
        # We expect the latest RT report for major 1 and 2 to be cancelled
        # on affirmation of the cancel
        self.assertDFReportingState(self.sender, deal['dealId'], ['NTR','NTR','CTR'], 'RT')
        # We expect a single PET NEW TRADE for major 1 on affirmation
        self.assertDFReportingState(self.sender, deal['dealId'], ['NTR'], 'PET')
        # We expect a single CONF NEW TRADE for major 1 on affirmation
        self.assertDFReportingState(self.sender, deal['dealId'], ['NTR'], 'CONF')
        # We expect two STATE NEW AMEND on affirmation of the amendment,
        # and STATE NEW CANCEL on affirmation of the cancellation
        self.assertDFReportingState(self.sender, deal['dealId'], ['NEX'], 'STATE')

        self.assertHKMAReportingState(self.sender, deal['dealId'], ['NTR'], 'STATE:PTC')
        self.assertHKMAReportingState(self.sender, deal['dealId'], ['NTR','NEX'], 'STATE:CONF')

if __name__ == "__main__":
    RunTestsIfEnabled()
