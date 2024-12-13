"""API test script for broker functionality"""

from os import getenv
import time
from swig_pyapi import *
from pyapi.util import *
from test_common import *
from pyapi.swxml import *
from pyapi.mwxml.mwswbMultiPartDealId import swbMultiPartDealId
from pyapi.mwxml.mwswbTradeHeader import *

class TestBroker(PyAPITestCase):

    users = {'broker': 'brokeractions_ba',
             'broker2': 'brokeractions_ba_2',
             'dapi1': 'brokeractions A'}

    def CheckInvalid4Args(self, func, newBrokerId, bug40856=False):
        """Check 4 arg broker functions """
        self.assertAPIError(func, (None, -1, -1, '_1'), SWERR_BadParameter)
        self.assertAPIError(func, ('', -1, -1, '_1'), SWERR_BadParameter)
        self.assertAPIError(func, ('Foo', -1, -1, '_1'), SWERR_UnknownID)
        self.assertAPIError(func, (newBrokerId, -10, -1, '_1'), SWERR_BadParameter)
        if not bug40856:
            self.assertAPIError(func, (newBrokerId, 999999999, -1, '_1'), SWERR_UnknownDeal)
        self.assertAPIError(func, (newBrokerId, -1, -1, None), SWERR_BadParameter)
        self.assertAPIError(func, (newBrokerId, -1, -1, ''), SWERR_BadParameter)
        self.assertAPIError(func, (newBrokerId, -1, -1, '??'), SWERR_UnknownRecipID)

    def CheckInvalidIDs(self, func):
        """Check that invalid broker ID's are correctly processed """
        # FIXME: InvalidXML?
        self.assertAPIError(func, (None,), SWERR_BadParameter)
        self.assertAPIError(func, ('',), SWERR_BadParameter)
        self.assertAPIError(func, ('Foo|bar',), SWERR_BadParameter)
        self.assertAPIError(func, ('Foobar',), SWERR_UnknownID)
        self.assertAPIError(func, ('12345678901234567890123456789012345678901',), SWERR_BadParameter)
        # swMultiPartDealId XML
        self.assertAPIError(func, (swbMultiPartDealId('', '1/1'),), SWERR_BadParameter)
        self.assertAPIError(func, (swbMultiPartDealId('Foo|bar', '1/1'),), SWERR_BadParameter)
        self.assertAPIError(func, (swbMultiPartDealId('Foobar', '1/1'),), SWERR_UnknownID)
        self.assertAPIError(func, (swbMultiPartDealId('12345678901234567890123456789012345678901', '1/1'),), SWERR_BadParameter)
        self.assertAPIError(func, (swbMultiPartDealId('Foobar', ''),), SWERR_UnknownID)
        self.assertAPIError(func, (swbMultiPartDealId('Foobar', '1|1'),), SWERR_BadParameter)
        self.assertAPIError(func, (swbMultiPartDealId('Foobar', '9'*21),), SWERR_BadParameter)
        self.assertAPIError(func, ('<swbMultiPartDealId>',), SWERR_BadParameter)
        self.assertAPIError(func, ('<swbMultiPartDealId/>',), SWERR_BadParameter)

    cases = make_test_cases(
        fields=["isTrilateral", "useDeprecated", "reject"],
        cases=[# Test various Broker functions with a bilateral trade. Use deprecated functions
               (False, True, True),
               # Test various Broker functions with a bilateral trade
               (False, False, True),
               # Test various Broker functions with a trilateral (client clearing) trade
               (True, False, True),
               # MWDEV-24440
               (True, False, False),
               ])
    @gen_curried_tests(case=cases)
    def testBroker(self, case):
        isTrilateral, useDeprecated, reject = case
        bug40856 = True # FIXME Bug 40856

        broker = self.broker

        users = ('Broker Actions Dealer A', 'Broker Actions Dealer B', 'Broker Actions Dealer C')
        LEs = ('ONBBKLEA1', 'ONBBKLEB1', 'ONBBKLEC1')
        parties = ('ONBBKA', 'ONBBKB', 'ONBBKC')

        # SW_SubmitNewBrokeredDeal(Ex)

        # Deprecated functions use Recipient XML's, new functions use one RecipientsXml
        # third recipient is the Prime Broker
        recipient3Xml = GetRecipientXml('_3', parties[2], users[2])
        swbml42_bilat = self.readSrcFile('sample_trades/valid/swbml/4.2/SingleCurrencyInterestRateSwap/o_IRS_USD_30TH_ROLLS_SWBML_42.xml.swbml.xml')
        if isTrilateral:
            # Sample trade for trilateral trade (Broker, Executing Broker, Client, Prime Broker)
            swbml42_trilat = AddGiveUpXML(swbml42_bilat)
            # swbml2 is used for checking swml version validation in resubmit
            swbml2 = self.readSrcFile('sample_trades/valid/swbml/3.0/SingleCurrencyInterestRateSwap/USD_VANILLA_PAY.xml.swbml.xml')
            swbml2 = AddGiveUpXML(swbml2)
            dealXml = ReaddressBrokeredDeal(swbml42_trilat,
                                            MockSession(broker.participantId, 'BrokerCode1'),
                                            MockSession(users[0], LEs[0]),
                                            MockSession(users[1], LEs[1]),
                                            MockSession(users[2], LEs[2]))
            origXml = Print(dealXml)
            # Build a valid RecipientsXml
            recipient1Xml = GetRecipientXml('_1', parties[0], users[0])
            recipient2Xml = GetRecipientXml('_2', parties[1], users[1])
            recipientsXml = etree.tostring(GetRecipientsXml([recipient1Xml, recipient2Xml, recipient3Xml]))
            # Bad deal and recipient xml
            badUserXml = ReaddressBrokeredDeal(swbml42_trilat,
                                               MockSession(users[0], LEs[0]),
                                               MockSession(users[1], LEs[1]),
                                               MockSession(users[2], LEs[2]),
                                               MockSession(broker.participantId, 'BrokerCode1'))
            unknownIdDealXml = Parse(origXml.replace('_3', '_4'))
            recipientUnknownLEPartAXml = GetRecipientXml('_1', 'invalid_ONBBKA', users[0])
            recipientUnknownUserPartAXml = GetRecipientXml('_1', parties[0], 'Unknown')
            recipientUnknownLEPartBXml = GetRecipientXml('_2', 'invalid_ONBBKB', users[1])
            recipientUnknownUserPartBXml = GetRecipientXml('_2', parties[1], 'Uknown')
            recipientUnknownIdPartAXml = GetRecipientXml('_4', parties[0], users[0])
            recipientUnknownIdPartBXml = GetRecipientXml('_4', parties[1], users[1])
            recipientUnknownIdPartCXml = GetRecipientXml('_4', parties[2], users[2])
        else:
            # Bilateral trade (Broker, Side A, Side B)
            swbml = self.readSrcFile('sample_trades/valid/swbml/3.0/SingleCurrencyInterestRateSwap/bug25308b.xml.swbml.xml')
            swbml2 = swbml42_bilat
            origXml = swbml % (LEs[0], users[0], LEs[1], users[1], 'BrokerCode1', broker.participantId)
            dealXml = Parse(origXml)
            recipient1Xml = GetRecipientXml('_1', parties[0], users[0])
            recipient2Xml = GetRecipientXml('_2', parties[1], users[1])
            badUserXml = swbml % (LEs[0], users[0], LEs[1], 'IDontExist', 'BrokerCode1', broker.participantId)
            recipientUnknownLEPartAXml = GetRecipientXml('_1', 'invalidONBBKA', users[0])
            recipientUnknownUserPartAXml = GetRecipientXml('_1', parties[0], 'Unknown')
            recipientUnknownLEPartBXml = GetRecipientXml('_2', 'invalidONBBKB', users[1])
            recipientUnknownUserPartBXml = GetRecipientXml('_2', parties[1], 'Unknown')
            recipientUnknownIdPartAXml = GetRecipientXml('_4', parties[0], users[0])
            recipientUnknownIdPartBXml = GetRecipientXml('_4', parties[1], users[1])
            if not useDeprecated:
                recipientsXml = etree.tostring(GetRecipientsXml([recipient1Xml, recipient2Xml]))

        noOneRXml = '<Recipient id="_2"><ParticipantId>%s</ParticipantId></Recipient>' % parties[1]
        badPartRXml = '<Recipient id="_2"><ParticipantId>IDontExist</ParticipantId></Recipient>'
        badUserRXml = '<Recipient id="_2"><ParticipantId>%s</ParticipantId><UserId>IDontExist</UserId></Recipient>' % parties[1]
        badGroupRXml = '<Recipient id="_2"><ParticipantId>%s</ParticipantId><GroupId>IDontExist</GroupId></Recipient>' % parties[1]
        # groupId|userId is optional in Recipient dtd but mandatory in Recipients dtd
        for arg in [ [ dealXml, noOneRXml, SWERR_NoRecipients if useDeprecated else SWERR_InvalidXML],
                     [ dealXml, badPartRXml, SWERR_UnknownParticipant if useDeprecated else SWERR_InvalidXML],
                     [ badUserXml, badUserRXml, SWERR_UnknownUserOrGroup],
                     [ dealXml, badGroupRXml, SWERR_UnknownUserOrGroup] ]:
            if useDeprecated:
                self.assertAPIError(broker.SubmitNewBrokeredDeal, (recipient1Xml, arg[1], arg[0]), arg[2])
            else:
                recips = [recipient1Xml, Parse(arg[1])]
                if isTrilateral:
                    arg1 = arg[1]
                    arg1 = arg1.replace('_2', '_3')
                    arg1 = arg1.replace(parties[1], parties[2])
                    recips = [recipient1Xml, recipient2Xml, Parse(arg1)]
                recipsXml = etree.tostring(GetRecipientsXml(recips))
                self.assertAPIError(broker.SubmitNewBrokeredDealEx, (recipsXml, arg[0]), arg[2])

        for xxml, err in { None : SWERR_BadParameter,
                           '' : SWERR_BadParameter,
                           'Not xml' : SWERR_InvalidXML,
                           '<WrongXmlType/>' : SWERR_InvalidXML }.iteritems():
            if useDeprecated:
                self.assertAPIError(broker.SubmitNewBrokeredDeal, (xxml, recipient2Xml, dealXml), err)
                self.assertAPIError(broker.SubmitNewBrokeredDeal, (recipient1Xml, xxml, dealXml), err)
                self.assertAPIError(broker.SubmitNewBrokeredDeal, (recipient1Xml, recipient2Xml, xxml), err)
            else:
                self.assertAPIError(broker.SubmitNewBrokeredDealEx, (xxml, dealXml), err)
                self.assertAPIError(broker.SubmitNewBrokeredDealEx, (recipientsXml, xxml), err)

        if useDeprecated:
            self.assertAPIError(broker.SubmitNewBrokeredDeal, (recipient1Xml, recipient1Xml, dealXml), SWERR_BadRecipCombination)
            self.assertAPIError(broker.SubmitNewBrokeredDeal, (recipient2Xml, recipient2Xml, dealXml), SWERR_BadRecipCombination)
        else:
            class tag3(object):
                def __init__(self, xml):
                    self.__dict__.setdefault('__tag3_xml', xml)

            recips_cases = [# id forced to be unique in dtd:
                            [recipient1Xml, tag3(recipient2Xml), recipient1Xml],
                            [tag3(recipient2Xml), recipient2Xml, recipient2Xml],
                            # bilateral must have 2 recips, trilateral >= 3:
                            [recipient1Xml]]
            if not isTrilateral:
                recips_cases += [(recipient1Xml, recipient2Xml, recipient3Xml)] # invalid for bilateral
            else:
                # both prime broker participant ids should be the same
                recips_cases += [((recipient1Xml, recipient2Xml, recipient3Xml, GetRecipientXml('_4', 'ONBBKD', 'DealerD')),
                                  SWERR_RecipientMismatch)]
            for recips in recips_cases:
                recips, exc = isinstance(recips[0], tuple) and recips or (recips, SWERR_InvalidXML)
                recips = map(lambda r: getattr(r, '__tag3_xml', r),
                             filter(lambda r: isTrilateral or not isinstance(r, tag3), recips))
                recipsXml = etree.tostring(GetRecipientsXml(recips))
                curDealXml = Print(dealXml)
                if len(recips) > 3:
                    # Add fourth party to XML if necessary
                    curDealXml = curDealXml.replace('</swbHeader>', '<swbRecipient id="_4"><partyReference href="partyD"/></swbRecipient></swbHeader>').replace(
                                                    '</FpML>', '<party id="partyD"><partyId>ONBBKLED1</partyId><partyName>DealerD</partyName></party></FpML>')
                self.assertAPIError(broker.SubmitNewBrokeredDealEx, (recipsXml, curDealXml), exc)

        num_active = broker.GetActiveDealCount()
        active_xml = Parse(broker.GetActiveDealInfo())
        active = broker.GetActiveDealIDs().split()

        dealXml, newBrokerId = InstallNewBrokeredDealId(dealXml)

        if isTrilateral:
            # Bug 42743 : invalid CH should give SWERR_InvalidDeal
            for cc in (False, True):
                hdr = swbTradeHeader(swbClearingHouse('INVALID_ONBCH_INVALID', 'Invalid'),
                                     swbAutoSendForClearing=True, swbClientClearing=cc).toxml()
                invalidCHXml = ImportFragmentBefore(Clone(dealXml), 'swbProductTerm', hdr, namespace='swml')
                self.assertAPIError(broker.SubmitNewBrokeredDealEx, (recipientsXml, invalidCHXml), SWERR_InvalidDeal)

        # Submit a brokered deal to give us something to work with
        # Submitting the same deal id again gives SWERR_DuplicateID
        if useDeprecated:
            submit_dvh = broker.SubmitNewBrokeredDeal(recipient1Xml, recipient2Xml, dealXml)
            self.assertAPIError(broker.SubmitNewBrokeredDeal, (recipient1Xml, recipient2Xml, dealXml), SWERR_DuplicateID)
        else:
            submit_dvh = broker.SubmitNewBrokeredDealEx(recipientsXml, dealXml)
            self.assertAPIError(broker.SubmitNewBrokeredDealEx, (recipientsXml, dealXml), SWERR_DuplicateID)

        # The DVH returned from either submit should be the latest broker DVH
        newPrettyId = broker.GetSwapsWireIDfromBrokerID(newBrokerId)
        latest_dvh = broker.DealGetVersionHandle(newPrettyId, SWS_LATESTVERSION, SWS_LATESTVERSION, SWS_MYSIDE)
        self.assertEqual(submit_dvh, latest_dvh)

        # Check the submit notification is correct
        n = self.dapi1.waitFor({'brokerId': newBrokerId, 'dealId': newPrettyId,
                                'newState': SWDS_PendingBrokeredDeal}) # Bug 46291 - dealer must get the broker id.
        dapi1_dvh = n['dvh']
        n = self.broker.waitFor({'brokerId': newBrokerId, 'dealId': newPrettyId,
                                 'newState': SWDS_Active, #'dvh' : submit_dvh,
                                 'productType' : 'Single Currency Interest Rate Swap'})


        #### SW_GetActiveDealCount ####
        self.assertEqual(broker.GetActiveDealCount(), num_active + 1)

        #### SW_GetActiveDealIDs ####
        self.assertEqual(len(broker.GetActiveDealIDs().split()), len(active) + 1)

        #### SW_GetActiveDealInfo ####
        self.assertEqual(len(EvalXPath(broker.GetActiveDealInfo(), '//Deal')), len(active) + 1)

        #### SW_GetSwapsWireIDfromBrokerID #####
        self.CheckInvalidIDs(broker.GetSwapsWireIDfromBrokerID)

        #### SW_GetBrokerIDfromSwapsWireID ####
        # valid, unknown sw id
        self.assertAPIError(broker.GetBrokerIDfromSwapsWireID, (0,), SWERR_UnknownDeal)
        self.assertAPIError(broker.GetBrokerIDfromSwapsWireID, (-1,), SWERR_BadParameter)
        # Correct sw id
        id = broker.GetBrokerIDfromSwapsWireID(newPrettyId)
        self.assertEqual(id, newBrokerId)

        #### SW_DealGetBrokerRevisionNumber / SW_DealGetBrokerContractVersionNumber ####
        verFuncs = [broker.DealGetBrokerRevisionNumber, broker.DealGetBrokerContractVersionNumber]
        for i in [0, 1]:
            self.CheckInvalidIDs(verFuncs[i])
            # Correct broker id. We expect contract version 1, revision 0 for new a deal
            self.assertEqual(i, verFuncs[i](newBrokerId))

        #### SW_BrokeredDealGetState ####
        # Invalid versions
        self.assertAPIError(broker.BrokeredDealGetState, (newBrokerId, -2, -1), SWERR_BadParameter)
        if not bug40856:
            self.assertAPIError(broker.BrokeredDealGetState, (newBrokerId, 999999999, -1), SWERR_UnknownDeal)
        self.assertAPIError(broker.BrokeredDealGetState, (newBrokerId, -1, 2), SWERR_BadParameter)
        self.assertAPIError(broker.BrokeredDealGetState, ('', -1, -1), SWERR_BadParameter)
        self.assertAPIError(broker.BrokeredDealGetState, (None, -1, -1), SWERR_BadParameter)

        # Correct broker id
        bstate = broker.DealStateStr(broker.BrokeredDealGetState(newBrokerId, -1, -1))
        self.assertEqual(bstate, 'Active')

        #### SW_BrokeredDealGetInfo ####
        self.CheckInvalidIDs(broker.BrokeredDealGetInfo)

        # Correct broker id
        infoXml = Parse(broker.BrokeredDealGetInfo(newBrokerId))
        infoVals = {
            'BrokerTradeId' : newBrokerId,
            'SwapsWireTradeId' : str(newPrettyId),
            'ContractVersion' : '1', # We expect contract version 1, revision 0 for new a deal
            'Version' : '0',
            'DealState' : 'Active'
        }
        for k, v in infoVals.iteritems():
            self.assertEqual(GetValue(infoXml, 'Deal/%s' % k), v)

        #### SW_BrokeredDealGetRecipientIDs ####
        self.CheckInvalidIDs(broker.BrokeredDealGetRecipientIDs)
        recips = broker.BrokeredDealGetRecipientIDs(newBrokerId)
        self.assertEqual(recips, '_1 _2 ' if not isTrilateral else '_1 _2 _3 ') # Note the trailing whitespace - lame!

        #### SW_BrokeredDealGetXML ####
        # Invalid versions
        self.assertAPIError(broker.BrokeredDealGetXML, (newBrokerId, swig_pyapi.SWS_LATESTVERSION, 0), SWERR_BadParameter)
        self.assertAPIError(broker.BrokeredDealGetXML, (newBrokerId, -2, swig_pyapi.SWS_LATESTVERSION), SWERR_BadParameter)
        self.assertAPIError(broker.BrokeredDealGetXML, (newBrokerId, swig_pyapi.SWS_LATESTVERSION, -2), SWERR_BadParameter)
        self.assertAPIError(broker.BrokeredDealGetXML, (newBrokerId, 999999999, swig_pyapi.SWS_LATESTVERSION), SWERR_UnknownDeal)
        self.assertAPIError(broker.BrokeredDealGetXML, (newBrokerId, swig_pyapi.SWS_LATESTVERSION, 2), SWERR_BadParameter)
        self.assertAPIError(broker.BrokeredDealGetXML, ('', swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION), SWERR_BadParameter)
        self.assertAPIError(broker.BrokeredDealGetXML, (None, swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_LATESTVERSION), SWERR_BadParameter)
        # Valid versions
        for rev, major in { 0 : swig_pyapi.SWS_LATESTVERSION,
                            0 : 1,
                            swig_pyapi.SWS_LATESTVERSION : swig_pyapi.SWS_LATESTVERSION }.iteritems():
            Parse(broker.BrokeredDealGetXML(newBrokerId, rev, major)) # Make sure they parse

        #### SW_BrokeredDealGetStatusByRecipient ####
        # Invalid args
        self.CheckInvalid4Args(broker.BrokeredDealGetStatusByRecipient, newBrokerId, bug40856=bug40856)

        ids = [ '_1', '_2' ]
        if isTrilateral:
            ids.append('_3')
        for id in ids:
            state = broker.BrokeredDealGetStatusByRecipient(newBrokerId, -1, -1, id)
            self.assertEqual(broker.DealerDealStateStr(state), 'Not picked up')

        #### SW_BrokeredDealGetRecipientXML ####
        self.CheckInvalid4Args(broker.BrokeredDealGetRecipientXML, newBrokerId)

        recipVals = {
            '_1' : { 'ParticipantId' : parties[0], 'UserId' : users[0] },
            '_2' : { 'ParticipantId' : parties[1], 'UserId' : users[1] }
        }
        if isTrilateral:
            recipVals['_3'] = { 'ParticipantId' : parties[2], 'UserId' : users[2] }
        for id, vals in recipVals.iteritems():
            rXml = broker.BrokeredDealGetRecipientXML(newBrokerId, -1, -1, id)
            rXml = Parse(rXml)
            for k, v in vals.iteritems():
                self.assertEqual(GetValue(rXml, k), v)

        #### SW_BrokeredDealGetPickupIdentityByRecipient ####
        self.CheckInvalid4Args(broker.BrokeredDealGetPickupIdentityByRecipient, newBrokerId, bug40856=bug40856)

        # Returns an empty string even if the deal wasn't rejected
        for id in ids:
            reason = broker.BrokeredDealGetPickupIdentityByRecipient(newBrokerId, -1, -1, id)
            self.assertEqual(reason, '')

        #### SW_BrokeredDealGetRejectReasonByRecipient ####
        self.CheckInvalid4Args(broker.BrokeredDealGetRejectReasonByRecipient, newBrokerId, bug40856=bug40856)

        # Returns an empty string even if the deal wasn't rejected
        for id in ids:
            reason = broker.BrokeredDealGetRejectReasonByRecipient(newBrokerId, -1, -1, id)
            self.assertEqual(reason, '')

        #### SW_DealTerminate ####
        self.CheckInvalidIDs(broker.DealTerminate)

        # Try to terminate the submitted deal -> SWERR_ActionUnavailable
        self.assertAPIError(broker.DealTerminate, (newBrokerId,), SWERR_ActionUnavailable)

        #### SW_GetEndedDealInfo ####
        oneDay = 24 * 60 * 60
        initialTime = int(time.mktime(time.localtime()))
        # Invalid args
        self.assertAPIError(broker.GetEndedDealInfo, (initialTime, initialTime - oneDay), SWERR_BadParameter)
        self.assertAPIError(broker.GetEndedDealInfo, (initialTime, initialTime), SWERR_BadParameter)
        # Should have no ended deals since the test started
        self.assertEqual(broker.GetEndedDealInfo(initialTime, initialTime + oneDay), '<?xml version="1.0" encoding="iso-8859-1" standalone="no" ?><DealInfo/>\n')

        #### SW_DealWithdraw ####
        self.CheckInvalidIDs(broker.DealWithdraw)

        #### invalidate cache to force CacheManager::UpdateCache on GetActiveDealIDs ####
        def getState():
            return EvalXPath(broker.GetActiveDealInfo(),
                    '//Deal[BrokerTradeId/text()="%s"]/DealState/text()' % newBrokerId)

        self.assertEqual(getState(), ['Active'])

        # Bug 42900: withdraw using other user than submitter
        self.assertAPIError(self.broker2.DealWithdraw, (newBrokerId,) , SWERR_ActionUnavailable)

        if reject:
            rejection_reason = 'rejection reason %s' % time.time()
            # this should invalidate cache (and force CacheManager::UpdateCache)
            self.dapi1.DealRejectDK(dapi1_dvh, rejection_reason)
            reject_dvh = self.broker.waitFor({'dealId': newPrettyId, 'newState': SWDS_Withdrawn})['dvh']
            self.assertEquals(self.broker.BrokeredDealGetRejectReasonByRecipient(newBrokerId, 0, 1, '_1'), rejection_reason)

            self.assertEqual(getState(), ['Withdrawn'])

        # Withdraw the deal
        withdrawn_dvh = broker.DealWithdraw(newBrokerId)
        self.assertNotEqual(withdrawn_dvh, submit_dvh) # Must get a new DVH
        latest_dvh = broker.DealGetVersionHandle(newPrettyId, SWS_LATESTVERSION, SWS_LATESTVERSION, SWS_MYSIDE)
        # If we didn't reject, we expect the latest DVH to be the brokeres withdrawn.
        # If we did reject, we expect it to be the reject DVH, so different.
        self.assertEqual(withdrawn_dvh == latest_dvh, not reject)

        if not reject:
            # If the trade wasn't rejected, we get a DVH from the withdraw which should
            # match our notification.
            n = self.broker.waitFor({'dealId': newPrettyId, 'newState': SWDS_Withdrawn,
                                     #'dvh' : withdrawn_dvh,
                                     'productType' : 'Single Currency Interest Rate Swap'})

        # A second Withdraw succeeds and returns the same DVH
        self.assertEqual(broker.DealWithdraw(newBrokerId), withdrawn_dvh)

        #### SW_GetSwapsWireIDfromBrokerID (withdrawn deal) #####
        self.assertEqual(broker.GetSwapsWireIDfromBrokerID(newBrokerId), newPrettyId)

        #### SW_GetBrokerIDfromSwapsWireID (withdrawn deal) ####
        self.assertEqual(broker.GetBrokerIDfromSwapsWireID(newPrettyId), newBrokerId)

        #### SW_DealGetBrokerRevisionNumber / SW_DealGetBrokerContractVersionNumber (withdrawn deal) ####
        for i in [0, 1]:
            # Withdrawing the deal does not change its revision number, its still cv=1,minor=0
            self.assertEqual(verFuncs[i](newBrokerId), i)

        #### SW_BrokeredDealGetState (withdrawn deal) ####
        bstate = broker.DealStateStr(broker.BrokeredDealGetState(newBrokerId, -1, -1))
        self.assertEqual(bstate, 'Withdrawn')

        #### SW_BrokeredDealGetInfo (withdrawn deal) ####
        infoXml = Parse(broker.BrokeredDealGetInfo(newBrokerId))
        infoVals = {
            'BrokerTradeId' : newBrokerId,
            'SwapsWireTradeId' : str(newPrettyId),
            'ContractVersion' : '1', # Still cv=1, minor=0
            'Version' : '0',
            'DealState' : 'Withdrawn'
        }
        for k, v in infoVals.iteritems():
            self.assertEqual(GetValue(infoXml, 'Deal/%s' % k), v)

        #### SW_ReSubmitNewBrokeredDeal(Ex)  (withdrawn deal) ####
        resubArgs = [
            [ None, recipient2Xml, dealXml, SWERR_BadParameter ],
            [ '', recipient2Xml, dealXml, SWERR_BadParameter ],
            [ 'Foo', recipient2Xml, dealXml, SWERR_InvalidXML ]
        ]
        for args in resubArgs:
            if useDeprecated:
                self.assertAPIError(broker.ReSubmitNewBrokeredDeal, (args[0], args[1], args[2]), args[3])
            else:
                self.assertAPIError(broker.ReSubmitNewBrokeredDealEx, (args[0], args[2]), args[3])

        newXml = origXml.replace('_broker_tradeid_', newBrokerId)
        resubArgs = [
            [ recipientUnknownIdPartAXml, recipient2Xml, newXml.replace('_1', '_4'), SWERR_InvalidXML if isTrilateral else SWERR_BadRecip1],
            [ recipientUnknownLEPartAXml, recipient2Xml, newXml, SWERR_UnknownParticipant],
            [ recipientUnknownUserPartAXml, recipient2Xml, newXml, SWERR_UnknownUserOrGroup],
            [ recipient1Xml, recipientUnknownLEPartBXml, newXml, SWERR_UnknownParticipant],
            [ recipient1Xml, recipientUnknownUserPartBXml, newXml, SWERR_UnknownUserOrGroup],
            [ recipient1Xml, recipientUnknownIdPartBXml, newXml.replace('_2', '_4'), SWERR_InvalidXML if isTrilateral else SWERR_BadRecip2],
            [ recipient1Xml, recipient1Xml, dealXml, SWERR_BadRecipCombination if useDeprecated else SWERR_InvalidXML],
            [ recipient2Xml, recipient2Xml, dealXml, SWERR_BadRecipCombination if useDeprecated else SWERR_InvalidXML],
            [ recipient1Xml, recipient2Xml, None, SWERR_BadParameter ],
            [ recipient1Xml, recipient2Xml, '', SWERR_BadParameter ],
            # 1st arg empty already tested above
            [ recipient1Xml, None, dealXml, SWERR_BadParameter],
            [ recipient1Xml, '', dealXml, SWERR_BadParameter],
        ]
        for args in resubArgs:
            if useDeprecated:
                self.assertAPIError(broker.ReSubmitNewBrokeredDeal, (args[0], args[1], args[2]), args[3])
            else:
                if args[1] is None or not len(args[1]):
                    # empty recipsXml for Ex tested above
                    continue
                recips = args[0:2]
                if isTrilateral:
                    recips.append(recipient3Xml)
                recipsXml = GetRecipientsXml(recips)
                with AssertAPIError(args[3]):
                    broker.ReSubmitNewBrokeredDealEx(recipsXml, args[2])

        if isTrilateral:
            # One more case for trilateral
            recipsXml = GetRecipientsXml([recipient1Xml, recipient2Xml, recipientUnknownIdPartCXml])
            self.assertAPIError(broker.ReSubmitNewBrokeredDealEx, (recipsXml, newXml.replace('_3', '_4')), SWERR_InvalidXML)

            # Test that we cannot resubmit a trilateral as a bilateral (Bug 40725):
            newXml_bilat = swbml42_bilat.replace('_broker_tradeid_', newBrokerId)
            newXml_bilat = ReaddressBrokeredDeal(newXml_bilat, broker,
                                  MockSession(parties[0], LEs[0]),
                                  MockSession(parties[1], LEs[1]))
            recipsXml_bilat = GetRecipientsXml([recipient1Xml, recipient2Xml])
            self.assertAPIError(broker.ReSubmitNewBrokeredDealEx, (recipsXml_bilat, newXml_bilat), SWERR_InvalidXML)
        else:
            # Cannot resubmit a bilateral deal as a trilateral one.
            # Bodge the bilateral trade to add trilateral data
            recipsXml = GetRecipientsXml([recipient1Xml, recipient2Xml, recipient3Xml])
            trilateralXml = origXml.replace('_broker_tradeid_', newBrokerId)
            trilateralXml = AddGiveUpXML(trilateralXml)
            trilateralXml = ReaddressBrokeredDeal(trilateralXml,
                                                  MockSession(broker.participantId, 'BrokerCode1'),
                                                  MockSession(users[0], LEs[0]),
                                                  MockSession(users[1], LEs[1]),
                                                  MockSession(users[2], LEs[2]))
            self.assertAPIError(broker.ReSubmitNewBrokeredDealEx, (recipsXml, trilateralXml), SWERR_InvalidXML)

        # resubmission with invalid contents
        # FIXME: Add cases for other mismatches (e.g. equities)
        # FIXME: Add case for trade source mismatch with a valid permissioned trade source
        for contents, exc in [({'//swml:swbBrokerTradeId': '_bad_tradeid'}, SWERR_UnknownID),
                              (swbml2,                                      SWERR_InvalidDeal),      # SWBML version mismatch
                              ({'//swml:swbTradeSource':   'invalid'},      SWERR_PermissionError)]: # Invalid Trade Source
            if isinstance(contents, dict):
                # just replace some nodeValues from xpath result
                newXml = CreateTradeXml(dealXml, contents)
            else:
                # use whole new xml file
                newXml = Parse(contents)
                newXml = ReaddressBrokeredDeal(newXml, broker,
                                      MockSession(parties[0], LEs[0]),
                                      MockSession(parties[1], LEs[1]))
                newXml, brokerId = InstallNewBrokeredDealId(newXml, newBrokerId)
            if useDeprecated:
                self.assertAPIError(broker.ReSubmitNewBrokeredDeal, (recipient1Xml, recipient2Xml, newXml), exc)
            elif isinstance(contents, tuple):
                self.assertAPIError(broker.ReSubmitNewBrokeredDealEx, (recipientsXml, newXml), exc)

        # Resubmit a deal with a never before seen deal id
        newXml = Parse(Print(dealXml))
        newXml, _ = InstallNewBrokeredDealId(newXml)
        if useDeprecated:
            self.assertAPIError(broker.ReSubmitNewBrokeredDeal, (recipient1Xml, recipient2Xml, newXml), SWERR_UnknownID)
        else:
            self.assertAPIError(broker.ReSubmitNewBrokeredDealEx, (recipientsXml, newXml), SWERR_UnknownID)

        # Resubmit the deal
        if useDeprecated:
            resubmit_dvh = broker.ReSubmitNewBrokeredDeal(recipient1Xml, recipient2Xml, dealXml)
        else:
            resubmit_dvh = broker.ReSubmitNewBrokeredDealEx(recipientsXml, dealXml)

        # Should now have a new DVH that differs from the withdrawn one.
        self.assertNotEqual(withdrawn_dvh, resubmit_dvh)
        latest_dvh = broker.DealGetVersionHandle(newPrettyId, SWS_LATESTVERSION, SWS_LATESTVERSION, SWS_MYSIDE)

        # Should get a notification which matches the resubmit DVH
        n = self.broker.waitFor({'dealId': newPrettyId, 'newState': SWDS_Active,
                                 #'dvh' : resubmit_dvh,
                                 'productType' : 'Single Currency Interest Rate Swap'})

        # Withdraw the deal
        withdraw_dvh = broker.DealWithdraw(newBrokerId)
        n = self.broker.waitFor({'dealId': newPrettyId, 'newState': SWDS_Withdrawn,
                                 #'dvh' : withdraw_dvh,
                                 'productType' : 'Single Currency Interest Rate Swap'})

        #### SW_DealTerminate ####
        terminate_dvh = broker.DealTerminate(newBrokerId)
        self.assertNotEqual(terminate_dvh, withdraw_dvh)
        n = self.broker.waitFor({'dealId': newPrettyId, 'newState': SWDS_Terminated,
                                 #'dvh' : terminate_dvh,
                                 'productType' : 'Single Currency Interest Rate Swap'})

        # Can't withdraw after terminating
        self.assertAPIError(broker.DealWithdraw, (newBrokerId,), SWERR_ActionUnavailable)

        # Can't re-terminate
        self.assertAPIError(broker.DealTerminate, (newBrokerId,), SWERR_ActionUnavailable)
        # Can't re-submit either
        if useDeprecated:
            self.assertAPIError(broker.ReSubmitNewBrokeredDeal, (recipient1Xml, recipient2Xml, dealXml), SWERR_ActionUnavailable)
        else:
            self.assertAPIError(broker.ReSubmitNewBrokeredDealEx, (recipientsXml, dealXml), SWERR_ActionUnavailable)

        #### SW_GetEndedDealInfo (terminated deal) ####
        infoXml = Parse(broker.GetEndedDealInfo(initialTime - oneDay, initialTime + oneDay))
        deal_node = GetNode(infoXml,
                '/DealInfo/Deal[SwapsWireTradeId="%s"]' % newPrettyId)
        infoVals = {
            'BrokerTradeId' : newBrokerId,
            'SwapsWireTradeId' : str(newPrettyId),
            'ContractVersion' : '1', # Resubmitted deal has cv=1, minor=1
            'Version' : '1',
            'DealState' : 'Terminated'
        }
        for k, v in infoVals.iteritems():
            self.assertEqual(GetValue(deal_node, '%s' % k), v)

    def testMWDEV_22480(self):
            recipA = MockSession('ONBBKA', 'ONBBKLEA1', 'Broker Actions Dealer A')
            recipB = MockSession('ONBBKB', 'ONBBKLEB1', 'Broker Actions Dealer B')

            swbml = self.readSrcFile('sample_trades/valid/swbml/4.2/SingleCurrencyInterestRateSwap/o_IRS_USD_30TH_ROLLS_SWBML_42.xml.swbml.xml')
            swbml = ReaddressBrokeredDeal(swbml, self.broker, recipA, recipB)
            rxmlA = GetRecipientXml('_1', recipA.participantId, recipA.userName)
            rxmlB = GetRecipientXml('_2', recipB.participantId, recipB.userName)

            # Send to the same users with the same id -> SWERR_InvalidXML
            self.assertAPIError(self.broker.SubmitNewBrokeredDealEx, (GetRecipientsXml([rxmlA, rxmlA]), swbml), SWERR_InvalidXML)
            # Send to same users with different id -> SWERR_DupUserOrGroup
            self.assertAPIError(self.broker.SubmitNewBrokeredDealEx, (GetRecipientsXml([rxmlA, GetRecipientXml('_2', recipA.participantId, recipA.userName)]), swbml), SWERR_DupUserOrGroup)

            # Submit a bilateral brokered deal, correctly addressed
            swbml, brokerId = InstallNewBrokeredDealId(swbml)
            self.broker.SubmitNewBrokeredDealEx(GetRecipientsXml([rxmlA, rxmlB]), swbml)
            # Withdraw it
            self.broker.DealWithdraw(brokerId)
            # Resubmit with invalid BIC for sender and reciever cases
            for which in ('receiver', 'payer'):
                allocations = [ {'%sLE' % which: 'UNKNOWN_BIC'} ]
                swbml = MakeAllocationTradeXml(swbml, allocations)
                # Should get SWERR_InvalidLegalEntity
                self.assertAPIError(self.broker.ReSubmitNewBrokeredDealEx, (GetRecipientsXml([rxmlA, rxmlB]), swbml), SWERR_InvalidLegalEntity)

if __name__ == "__main__":
    PyAPITestProgram()
