from publishing_base import *

swdmls = ['{{sample_trades/valid/swdml/4.9/CDS_Matrix/CDSMatrix_StandardJapanCorporate_5Y_WithCalcAgentCenter.xml.swdml.xml}}',
          '{{sample_trades/valid/swdml/4.9/CDS_Index/CDSIndexTranche_iTraxx_Asia_ex-Japan_Series_Number_2_Version_1.xml.swdml.xml}}',]

swbmls = ['{{sample_trades/valid/swbml/4.6/CDS_Matrix/CDSMatrix-STEC_1M-Tenor.xml.swbml.xml}}',
          '{{sample_trades/valid/swbml/4.6/CDS_Index/SWBML4-6_CDSIndex_Tranche_USD_CDX_EMDIV.xml.swbml.xml}}',]




class TestPublishing(PublishingBase):

# FIXME: use commented out users for negative testing (or remove them) - shouldn't go to publish
    users = {'sender': 'bug45377_os',
             'receiver': 'bug45377_rs',
             'subscriber': 'swapsub_user1',
             'clearer': 'bug45377_ch_c',
 #            'sender_nosub': 'bug45377_o',
 #            'subscriber_nosub': 'bug45377_r',
             'broker': 'bug45377_broker'
             }

    @gen_curried_tests(path=swdmls)
    def testInvalidSubmittedPrivateTradeId(self, path):
        self.sender.pd = PrivateData(self.sender.dsFields, swPrivateTradeId='A' * 41)
        with AssertAPIError(swig_pyapi.SWERR_InvalidXML, specifics="Internal Trade ID must not be longer than 40 characters."):
            CompleteDirectDeal(self.sender, self.receiver, path)

    @gen_curried_tests(path=swdmls)
    def testDirectDealInvalidScenarios(self, path):
        for scenario in SCENARIOS_FAIL:
            self.sender.pd = mkpd(self.sender, scenario['pd'])
            with AssertAPIError(swig_pyapi.SWERR_InvalidXML, specifics=scenario['expected']):
                CompleteDirectDeal(self.sender, self.receiver, path)

    cases = make_test_cases(
        fields=('accept', 'swClearIfEligible', 'swSendForConfirmation'),
        cases=[(True, False, None),
               (False, False, True),
               (True,  True, None),
               (False, None, None)])

    otherPdCases = make_test_cases(
        fields=('swClearIfEligible', 'swSendForConfirmation'),
        cases=[(True, False),
               (False, True)])

    @gen_curried_tests(path=swdmls, case=cases, otherPd=otherPdCases, genId=[True, False])
    def testDirectDealScenarios(self, path, case, otherPd, genId):
        scenario = getDirectScenario(case, otherPd, genId)
        self.sender.pd = mkpd(self.sender, scenario['pd'])
        o_pId = None
        if scenario['genId']:
            o_pId = self.sender.pd.swPrivateTradeId = str(uuid.uuid4())

        deal = CompleteDirectDeal(self.sender, self.receiver, path, submitOnly=True)
        del self.sender.pd
        r_pId = self.takeToPublishingPending(deal, scenario, o_pId)
        if not (getattr(scenario['pd'], 'swClearIfEligible', False) or getattr(scenario['otherPd'], 'swClearIfEligible', False)):
            self.takeToPMLUpdated(deal['dealId'], scenario, o_pId, r_pId, path)

    def testDirectDealWithCDSMaster(self):
        path = '{{sample_trades/valid/swdml/4.9/CDS_Master/CDSMaster_StandardCreditEuropean_WithoutAddTerm.xml.swdml.xml}}'
        self.sender.pd = PrivateData(self.sender.dsFields, swSendForConfirmation=False)
        with AssertAPIError(swig_pyapi.SWERR_InvalidDeal, specifics='requires overriding Send For Confirmation'):
            CompleteDirectDeal(self.sender, self.receiver, path)

    def testBrokeredDealWithCDSMaster(self):
        path = '{{sample_trades/valid/swbml/4.6/CDS_Master/MWDEV-27743_SWBML4-6_CDSMaster.xml.swbml.xml}}'

        for o_sends, r_sends, exception in [(True, True,  swig_pyapi.SWERR_InvalidXML),
                                            (False, False, None),
                                            (True, False, swig_pyapi.SWERR_InvalidXML),
                                            (False, True, swig_pyapi.SWERR_InvalidXML)]:
            self.sender.pd = PrivateData(self.sender.dsFields, swSendForConfirmation=o_sends)
            self.receiver.pd = PrivateData(self.receiver.dsFields, swSendForConfirmation=r_sends)
            with AssertAPIErrorIf(exception, exception):
                CompleteBrokeredDeal(self.broker, self.sender, self.receiver, path)

    @gen_curried_tests(path=swbmls)
    def testBrokeredDealInvalidScenarios(self, path):
        for scenario in BROKER_SCENARIOS_FAIL:
            self.sender.pd = mkpd(self.sender, scenario['pd'])
            with AssertAPIError(swig_pyapi.SWERR_InvalidXML, specifics=scenario['expected']):
                CompleteBrokeredDeal(self.broker, self.sender, self.receiver, path)


    @gen_curried_tests(path=swbmls)
    def testBrokeredDealScenarios(self, path):
        for scenario in BROKER_SCENARIOS_SUCCESS:
            o_pId, r_pId = None, None
            if scenario['genId']:
                o_pId, r_pId = str(uuid.uuid4()), str(uuid.uuid4())

            for who, pId in ((self.sender, o_pId), (self.receiver, r_pId)):
                who.pd = mkpd(who, scenario['pd'])
                if pId:
                    who.pd.swPrivateTradeId = pId

            deal = CompleteBrokeredDeal(self.broker, self.sender, self.receiver, path)
            o_dvh = deal['receiverA']
            r_dvh = deal['receiverB']
            del self.sender.pd
            del self.receiver.pd

            for sc in BROKER_SCENARIOS_FAIL:
                updXml = SinkUpdate(swPrivateData(swClearIfEligible=sc['pd'].swClearIfEligible,
                                                  swSendForConfirmation=sc['pd'].swSendForConfirmation))
                with AssertAPIError(sc['exception'], specifics=sc['expectedUpdate']):
                    self.sender.DealUpdate(o_dvh, updXml)

            # D2D affirmation credit trades no longer go to clearing
            #if scenario['pd'].swClearIfEligible:
            #    self.takeToClearingWithdrawn(deal['dealId'])


    triCases = make_test_cases(
        fields=['tri_originator', 'side', 'response'],
        cases=[('sender',   'partyA', 'success'),
               ('receiver', 'partyB', 'success'),
               ('sender',   'partyA', 'reject'),
               ('receiver', 'partyB', 'reject'),])
    @gen_curried_tests(path=swdmls, triCase=triCases)
    def testTRIRename(self, path, triCase):
        tri_originator, side, response = triCase
        tri_originator = getattr(self, tri_originator)

        deal = CompletePublishingDeal(self.sender, self.receiver, self.subscriber, path)
        new_pid = '2345'
        originator_dvh = deal['sender'] if side == 'partyA' else deal['receiver']
        partyId = 'ONBBLEHS1' if side == 'partyA' else 'ONBBLEII1'
        dealId = deal['dealId']
        originator_swml = tri_originator.DealGetSWML("4.9", originator_dvh)
        originator_swml = objectify.fromstring(originator_swml)
        pdata = originator_swml.swPrivateData
        originator_initial_pti = pdata.swPrivateTradeId

        # update private internal trade id
        originator_dvh = tri_originator.DealUpdate(originator_dvh, SinkUpdate(swPrivateData(tri_originator.dsFields, swPrivateTradeId=new_pid)))
        originator_swml = tri_originator.DealGetSWML("4.9", originator_dvh)
        originator_swml = objectify.fromstring(originator_swml)
        pdata = originator_swml.swPrivateData
        # SWML of originator should now contain the new pid in a pending status.
        # example:  <swPrivateTradeId status="pending">2345</swPrivateTradeId>
        self.assertEqual(str(pdata.swPrivateTradeId[0]), originator_initial_pti)
        self.assertEqual(str(pdata.swPrivateTradeId[1]), new_pid)

        # subscriber is waiting to receive notification for a TRI update request
        s_1  = self.subscriber.waitFor({'dealId': dealId, 'newStateStr': "TRIUpdate"})
        s_2  = self.subscriber.waitFor({'dealId': dealId, 'newStateStr': "TRIUpdate"})
        subscriber_dvh =  s_1['dvh'] if s_1['minorVer'] > s_2['minorVer'] else s_2['dvh']

        # get the publishing XML
        publishing_swml = self.subscriber.DealGetXML(subscriber_dvh, "4.9", swig_pyapi.SWX_Publishing)
        # the private trade id should be in pending status
        for p, value in [('/dtccp:swPrivateTradeId[@status="pending"]', new_pid) , ('/dtccp:swPrivateTradeId[not(@status)]', originator_initial_pti)]:
            self.assertEqual(GetValue(publishing_swml,'//dtccp:DSMatchPrivateData/dtccp:DSMatchWorkFlowFields[@href="%s"]%s' % (side, p)) , value)

        if response == "success":
            pml_response = PML(TradeEnrich(TRIUpdate(AcceptTRI(AcceptText='Success'), MatchingTradeReference='123')), MarkitWireTradeReference=dealId, MarkitWirePartyID=partyId)
            newStateStr = "TRIUpdateAcceptedForPublishing"
        else:
            pml_response = PML(TradeEnrich(TRIUpdate(Reject(RejectReason(ReasonCode='ABCD', ReasonText='Error')), MatchingTradeReference='123')), MarkitWireTradeReference=dealId, MarkitWirePartyID=partyId)
            newStateStr = "TRIUpdateRejectedForPublishing"

        # indicate to server whether the TRI request has been successful or not. The server will in turn
        # notify the originator of the TRI request
        subscriber_dvh = self.subscriber.DealUpdate(subscriber_dvh, pml_response)
        publishing_swml = self.subscriber.DealGetXML(subscriber_dvh, "4.9", swig_pyapi.SWX_Publishing)

        # the server will notify the originator when the server completes the processing
        # of the TRI update request (basically when the server receives the ack from the subscriber)
        # wait till the server sends a TRIUpdateAcceptedForPublishing or TRIUpdateRejectedForPublishing notification
        originator_dvh = tri_originator.waitFor({'dealId': deal['dealId'], 'newStateStr': newStateStr})['dvh']
        originator_swml = tri_originator.DealGetSWML("4.9", originator_dvh)
        swml_originator_pti = GetValue(originator_swml, 'swPrivateTradeId')

        # get the latest DVH for this deal (should be same as the one returned in the notification to the dealer)
        # originator_latest_dvh = tri_originator.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        # originator_swml_using_latest_dvh = tri_originator.DealGetSWML("4.9", originator_latest_dvh)

        # subscriber_latest_dvh  = self.subscriber.DealGetVersionHandle(deal['dealId'], swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
        # publishing_swml_using_latest_dvh = self.subscriber.DealGetXML(subscriber_latest_dvh, "4.9", swig_pyapi.SWX_Publishing)

        if response == "success":
            # internal private id should now be confirmed
            path = '//dtccp:DSMatchPrivateData/dtccp:DSMatchWorkFlowFields[@href="%s"]/dtccp:swPrivateTradeId' % side

            # PLEASE NOTE WHEN THE ASSERTS BELOW FAIL:
            #
            # The self.subscriber.DealGetVersionHandle may sometimes return a different DVH to the one returned
            # by the self.subscriber.DealUpdate. Since NO other user modified the deal between the 2 calls, both
            # DVHs should be the same
            #
            # When this happens, the publishing XMLs will be different: the XML returned using the DVH from the self.subscriber.DealUpdate
            # call will contain one node, which is expected. The XML returned using the DVH from GetLatestDVH will contain 2 nodes, which
            # is incorrect. This implies that the DVH returned by the DealGetVersionHandle is NOT up-to-date

            self.assertEqual(GetValue(publishing_swml, path), new_pid)
            # self.assertEqual(GetValue(publishing_swml_using_latest_dvh, path), new_pid)
            # SWML fetched using the DVH in the TRIUpdateAcceptedForPublishing notification sent to client
            self.assertEqual(swml_originator_pti, new_pid)
            # ensure SWML fetched by originator using GetLatestVersionHanlde is consistant with that retrieved using the DVH in the notification
            # originator_swml_using_latest_dvh  = objectify.fromstring(originator_swml_using_latest_dvh)
            # pdata = originator_swml_using_latest_dvh.swPrivateData
            # swml_originator_pti = pdata.swPrivateTradeId

        else:
            # old should be restored as request was rejected
            path = '//dtccp:DSMatchPrivateData/dtccp:DSMatchWorkFlowFields[@href="%s"]/dtccp:swPrivateTradeId' % side
            self.assertEqual(GetValue(publishing_swml, path), originator_initial_pti)
            # self.assertEqual(GetValue(publishing_swml_using_latest_dvh, path), originator_initial_pti)
            self.assertEqual(swml_originator_pti, originator_initial_pti)
            # ensure SWML fetched by originator using GetLatestVersionHanlde is consistant with that retrieved using the DVH in the notification
            # originator_swml_using_latest_dvh = objectify.fromstring(originator_swml_using_latest_dvh)
            # pdata = originator_swml_using_latest_dvh.swPrivateData
            # swml_originator_pti = pdata.swPrivateTradeId


    def testTRIRecovery(self):
        tri_originator = self.sender
        side = 'partyA'
        path = swdmls[0]

        new_pid = '2345'
        deal = CompletePublishingDeal(self.sender, self.receiver, self.subscriber, path)
        originator_dvh = deal['sender'] if side == 'partyA' else deal['receiver']
        partyId = 'ONBBLEHS1' if side == 'partyA' else 'ONBBLEII1'
        dealId = deal['dealId']

        # subscriber is offline
        self.subscriber.Logout()

        # update private internal trade id
        originator_dvh = tri_originator.DealUpdate(originator_dvh, SinkUpdate(swPrivateData(tri_originator.dsFields, swPrivateTradeId=new_pid)))

        # subscriber is back online
        self.subscriber.Login('swapsub_user1', 'swapsub_user1')
        # use GetVersionHandle (wont be used in recovery but doing this is still expected to work) to get the latest DVH related to the TRI
        # update notification, which we've missed
        s_dvh = self.subscriber.DealGetVersionHandle(deal['dealId'], -1, -1, -1)
        # get the publishing XML
        publishing_swml = self.subscriber.DealGetXML(s_dvh, "4.9", swig_pyapi.SWX_Publishing)
        # the private trade id should be in pending status
        path = '//dtccp:DSMatchPrivateData/dtccp:DSMatchWorkFlowFields[@href="%s"]/dtccp:swPrivateTradeId[@status="pending"]' % side
        self.assertEqual(GetValue(publishing_swml, path), new_pid)

        # perform a deal sink query to retrieve all the credit trades where the pending pti attribute contains a value
        query = SinkQuery(sqPrivateData(swPrivatePendingPTI=True), ExtendedInfo=1)
        xml = self.subscriber.QueryDeals(query)
        for row in GetNodes(xml, '//QueryRow', allow_empty=False):
            if str(dealId) == GetValue(row, "tradeId"):
                pending_tri = GetValue(row, 'swTemplatedField[@id="Pending Private Trade ID"]')
                dvh = GetValue(row, 'swTemplatedField[@id="DVH"]')
                publishing_swml = self.subscriber.DealGetXML(dvh, "4.9", swig_pyapi.SWX_Publishing)
                self.assertEqual(GetValue(publishing_swml, path), new_pid)
                self.assertEqual(pending_tri, new_pid)

    @gen_curried_tests(response=['accept', 'reject'])
    def testUnsolicitedTRIUpdate(self, response):
        path = '{{sample_trades/valid/swdml/4.9/CDS_Matrix/CDSMatrix_StandardJapanCorporate_5Y_WithCalcAgentCenter.xml.swdml.xml}}'
        tri_originator = self.sender
        side = 'partyA'

        deal = CompletePublishingDeal(self.sender, self.receiver, self.subscriber, path)
        new_pid = '2345'
        originator_dvh = deal['sender'] if side == 'partyA' else deal['receiver']
        partyId = 'ONBBLEHS1' if side == 'partyA' else 'ONBBLEII1'
        dealId = deal['dealId']
        originator_swml = tri_originator.DealGetSWML("4.9", originator_dvh)
        originator_swml = objectify.fromstring(originator_swml)
        pdata = originator_swml.swPrivateData
        originator_initial_pti = pdata.swPrivateTradeId

        # update private internal trade id
        originator_dvh = tri_originator.DealUpdate(originator_dvh, SinkUpdate(swPrivateData(tri_originator.dsFields, swPrivateTradeId=new_pid)))

        # subscriber is waiting to receive notification for a TRI update request
        s_1  = self.subscriber.waitFor({'dealId': dealId, 'newStateStr': "TRIUpdate"})
        s_2  = self.subscriber.waitFor({'dealId': dealId, 'newStateStr': "TRIUpdate"})
        subscriber_dvh =  s_1['dvh'] if s_1['minorVer'] > s_2['minorVer'] else s_2['dvh']

        if response == "success":
            pml_response = PML(TradeEnrich(TRIUpdate(AcceptTRI(AcceptText='Success'), MatchingTradeReference='123')), MarkitWireTradeReference=dealId, MarkitWirePartyID=partyId)
            newStateStr = "TRIUpdateAcceptedForPublishing"
        else:
            pml_response = PML(TradeEnrich(TRIUpdate(Reject(RejectReason(ReasonCode='ABCD', ReasonText='Error')), MatchingTradeReference='123')), MarkitWireTradeReference=dealId, MarkitWirePartyID=partyId)
            newStateStr = "TRIUpdateRejectedForPublishing"

        # indicate to server whether the TRI request has been successful or not. The server will in turn
        # notify the originator of the TRI request
        subscriber_dvh = self.subscriber.DealUpdate(subscriber_dvh, pml_response)

        # the server will notify the originator when the server completes the processing
        # of the TRI update request (basically when the server receives the ack from the subscriber)
        # wait till the server sends a TRIUpdateAcceptedForPublishing or TRIUpdateRejectedForPublishing notification
        originator_dvh = tri_originator.waitFor({'dealId': deal['dealId'], 'newStateStr': newStateStr})['dvh']
        originator_swml = tri_originator.DealGetSWML("4.9", originator_dvh)
        swml_originator_pti = GetValue(originator_swml, 'swPrivateTradeId')

        if response == "success":
            # internal private id should now be confirmed
            # SWML fetched using the DVH in the TRIUpdateAcceptedForPublishing notification sent to client
            self.assertEqual(swml_originator_pti, new_pid)

        else:
            # old should be restored as request was rejected
            self.assertEqual(swml_originator_pti, originator_initial_pti)

        # Attempt to update an non-existing TRI request
        with AssertAPIError(swig_pyapi.SWERR_InvalidXML):
            self.subscriber.DealUpdate(subscriber_dvh, pml_response)


    @gen_curried_tests(response=['accept', 'reject'])
    def testBadPartyId(self, response):
        # complete a normal publishing deal
        path = '{{sample_trades/valid/swdml/4.9/CDS_Matrix/CDSMatrix_StandardJapanCorporate_5Y_WithCalcAgentCenter.xml.swdml.xml}}'
        deal = CompletePublishingDeal(self.sender, self.receiver, self.subscriber, path)
        deal_id = deal['dealId']
        sender_dvh = deal['sender']
        # call the real test for each type of response

        # make a unilateral update
        private_trade_id = 'PTI-12345' + response
        pd_xml = SinkUpdate(swPrivateData(self.sender.dsFields, swPrivateTradeId=private_trade_id))
        sender_dvh = self.sender.DealUpdate(sender_dvh, pd_xml)
        # wait for the subscriber notification (two sides because of wierd implementation)
        # possible race here, try to resolve using minorVer (Which may be the same for both messages...)
        # Looking at the test both notifications are the same so the below is either wrong or the code
        # is not doing what's intended.
        subscriber_deal_1 = self.subscriber.waitFor({'dealId': deal_id, 'newStateStr': 'TRIUpdate'})
        subscriber_deal_2 = self.subscriber.waitFor({'dealId': deal_id, 'newStateStr': 'TRIUpdate'})
        if (subscriber_deal_1['minorVer'] > subscriber_deal_2['minorVer']):
            subscriber_dvh = subscriber_deal_1['dvh']
        else:
            subscriber_dvh = subscriber_deal_2['dvh']
        # set up the expected messages
        error_message = 'Invalid MarkitWirePartyID in TRIUpdate message'
        partyId = 'ONBBLEHS1'
        if (response == 'accept'):
            pml = PML(TradeEnrich(TRIUpdate(AcceptTRI(AcceptText='accepted'), MatchingTradeReference=private_trade_id)),
                MarkitWireTradeReference=deal_id, MarkitWirePartyID='FAKEPARTY')
            new_state_str = 'TRIUpdateAcceptedForPublishing'
        else:
            pml = PML(TradeEnrich(TRIUpdate(Reject(RejectReason(ReasonCode='test', ReasonText='test_publishing.py')),
                MatchingTradeReference=private_trade_id)), MarkitWireTradeReference=deal_id, MarkitWirePartyID='FAKEPARTY')
            new_state_str = 'TRIUpdateRejectedForPublishing'
        # send the invalid ack from the subscriber, this should throw an exception
        with AssertAPIError(swig_pyapi.SWERR_InvalidXML, specifics=error_message):
            self.subscriber.DealUpdate(subscriber_dvh, pml)
        # correct the partyId and send the valid ack from the subscriber
        pml.MarkitWirePartyID = partyId
        subscriber_dvh = self.subscriber.DealUpdate(subscriber_dvh, pml)
        # wait for the notification on the sender before continuing
        self.sender.waitFor({'dealId': deal_id, 'newStateStr': new_state_str})


    def testDuplicateTRIUpdate(self):
        # This test ensures that if a TRI request is issued whilst one is pending, the update of the 2nd request by DS match will be
        # rejected by MW.
        path = '{{sample_trades/valid/swdml/4.9/CDS_Matrix/CDSMatrix_StandardJapanCorporate_5Y_WithCalcAgentCenter.xml.swdml.xml}}'
        tri_originator = self.sender
        side = 'partyA'

        deal = CompletePublishingDeal(self.sender, self.receiver, self.subscriber, path)
        new_pid = '2345'
        duplicate_pid = '6789'
        originator_dvh = deal['sender'] if side == 'partyA' else deal['receiver']
        partyId = 'ONBBLEHS1' if side == 'partyA' else 'ONBBLEII1'
        dealId = deal['dealId']
        originator_swml = tri_originator.DealGetSWML("4.9", originator_dvh)
        originator_swml = objectify.fromstring(originator_swml)
        pdata = originator_swml.swPrivateData
        originator_initial_pti = pdata.swPrivateTradeId

        # issue a TRI update
        originator_dvh = tri_originator.DealUpdate(originator_dvh, SinkUpdate(swPrivateData(tri_originator.dsFields, swPrivateTradeId=new_pid)))
        originator_swml = tri_originator.DealGetSWML("4.9", originator_dvh)
        originator_swml = objectify.fromstring(originator_swml)
        pdata = originator_swml.swPrivateData
        # SWML of originator should now contain the new pid in a pending status.
        # example:  <swPrivateTradeId status="pending">2345</swPrivateTradeId>
        self.assertEqual(str(pdata.swPrivateTradeId[0]), originator_initial_pti)
        self.assertEqual(str(pdata.swPrivateTradeId[1]), new_pid)

        # subscriber is waiting to receive notification for a TRI update request
        s_1  = self.subscriber.waitFor({'dealId': dealId, 'newStateStr': "TRIUpdate"})
        s_2  = self.subscriber.waitFor({'dealId': dealId, 'newStateStr': "TRIUpdate"})
        subscriber_dvh_1 =  s_1['dvh'] if s_1['minorVer'] > s_2['minorVer'] else s_2['dvh']
        # get the publishing XML
        publishing_swml = self.subscriber.DealGetXML(subscriber_dvh_1, "4.9", swig_pyapi.SWX_Publishing)
        # the private trade id should be in pending status
        for p, value in [('/dtccp:swPrivateTradeId[@status="pending"]', new_pid) , ('/dtccp:swPrivateTradeId[not(@status)]', originator_initial_pti)]:
            self.assertEqual(GetValue(publishing_swml,'//dtccp:DSMatchPrivateData/dtccp:DSMatchWorkFlowFields[@href="%s"]%s' % (side, p)) , value)

        # issue another TRI update whilst there is already one pending
        originator_dvh = tri_originator.DealUpdate(originator_dvh, SinkUpdate(swPrivateData(tri_originator.dsFields, swPrivateTradeId=duplicate_pid)))
        originator_swml = tri_originator.DealGetSWML("4.9", originator_dvh)
        originator_swml = objectify.fromstring(originator_swml)
        pdata = originator_swml.swPrivateData
        # SWML of originator should should STILL contain the new pid in a pending status.
        self.assertEqual(str(pdata.swPrivateTradeId[0]), originator_initial_pti) # confirmed
        self.assertEqual(str(pdata.swPrivateTradeId[1]), new_pid)                # pending

        # subscriber is waiting to receive notification for the duplicate TRI update request
        s_1  = self.subscriber.waitFor({'dealId': dealId, 'newStateStr': "TRIUpdate"})
        s_2  = self.subscriber.waitFor({'dealId': dealId, 'newStateStr': "TRIUpdate"})
        subscriber_dvh_2 =  s_1['dvh'] if s_1['minorVer'] > s_2['minorVer'] else s_2['dvh']
        # get the publishing XML
        publishing_swml = self.subscriber.DealGetXML(subscriber_dvh_2, "4.9", swig_pyapi.SWX_Publishing)
        # the private trade id should be in a pending status and the value of the pending attribute should STILL be that of the first pid
        for p, value in [('/dtccp:swPrivateTradeId[@status="pending"]', new_pid) , ('/dtccp:swPrivateTradeId[not(@status)]', originator_initial_pti)]:
            self.assertEqual(GetValue(publishing_swml,'//dtccp:DSMatchPrivateData/dtccp:DSMatchWorkFlowFields[@href="%s"]%s' % (side, p)) , value)

        pml_response = PML(TradeEnrich(TRIUpdate(AcceptTRI(AcceptText='Success'), MatchingTradeReference='123')), MarkitWireTradeReference=dealId, MarkitWirePartyID=partyId)
        newStateStr = "TRIUpdateAcceptedForPublishing"

        ## notify the originator of the TRI request
        subscriber_dvh_2 = self.subscriber.DealUpdate(subscriber_dvh_2, pml_response)
        originator_dvh = tri_originator.waitFor({'dealId': deal['dealId'], 'newStateStr': newStateStr})['dvh']
        originator_swml = tri_originator.DealGetSWML("4.9", originator_dvh)
        # internal private id should now be confirmed
        self.assertEqual(GetValue(originator_swml, 'swPrivateTradeId'), new_pid)

        ## Attempting to update the second TRI rename request should fail as there is NO pending request outstanding
        ## This means the the 2nd TRI update request that was issued whilst an existing TRI request was pending will NOT be committed.
        with AssertAPIError(swig_pyapi.SWERR_InvalidXML):
            self.subscriber.DealUpdate(subscriber_dvh_2, pml_response)

if __name__ == "__main__":
    PyAPITestProgram()
