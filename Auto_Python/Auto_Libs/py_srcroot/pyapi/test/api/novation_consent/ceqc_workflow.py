"""API test script for C=C workflow"""

from pyapi.util import *
from pyapi.swxml import *
from pyapi.deal import DealProcess, CompleteBackloadAndNovateDeal
from pyapi.mwxml.mwSinkUpdate import *
from pyapi.mwxml.mwsharedxml import Dispute
from test_common import *
from operator import attrgetter

import os
import sys
import string


class TestCEqCWorkflow(PyAPITestCase):
    users = {'OR': 'onb_cequalsc_or_2',
             'RP': 'onb_cequalsc_rp_2',
             'EE_PI': 'onb_cequalsc_ee_2'}

    path = '{{sample_trades/valid/swdml/4.9/Offline_Trade_Credit/NC_MW_019A_Detail_OR_CDS-Single-Name_SNAC.xml.swdml.xml}}'

    def __FinishDeal(self, dealId, *sessions):
        dvhs = DealProcess(sessions, [(dealId, 1)], isNovation=True)[0]
        return [dvhs[n.userId] for n in sessions]

    def __ORSubmitDetails(self, OR, EE, RP, outgoingReaffirmsNovation=False, privateData=None):
        if privateData:
            pd = self.__BuildWorkflowFieldsPrivateData(privateData)
        else:
            pd = PrivateData()
        if outgoingReaffirmsNovation:
            pd.swOutgoingReAffirmsNovation = outgoingReaffirmsNovation

        swdml = self.parseSampleTrade(self.path)
        parties = GetNovationPartiesHrefMap(swdml, OR, EE, RP)
        recipXml = GetRecipientsXml([party.getRecipientXml(href) for party, href in parties])
        swdml = ReaddressDirectDeal2(swdml, ((href, party.getALegalEntity()) for party, href in parties))
        dvh = OR.SubmitNewBackloadAndNovateDeal(swdml, pd, recipXml, '')
        dealId, majorVersion, privateVersion, side = OR.DealGetIDVersionsAndSide(dvh)
        return dealId, dvh

    def __EE_AffirmsDetails(self, EE, dealId, privateData=PrivateData()):
        dvh = EE.waitFor(
            {'dealId': dealId,
             'contractState': 'New',
             'newState': swig_pyapi.SWDS_PendingDirectDealWithMe})['dvh']
        dvh = EE.DealPickup(dvh, privateData)
        dvh = EE.DealAffirm(dvh, '', privateData, '')
        return dvh

    def __CheckDisputeNotAvailable(self, who, dvh, **kwargs):
        with AssertAPIError(swig_pyapi.SWERR_ActionUnavailable):
            who.DealDispute(dvh, Dispute(Type="Novation", Message="foo"))
        return dvh

    def __CheckDisputeRPAfterAffirm(self, who, dvh, **kwargs):
        if who == self.RP:
            return self.__CheckDisputeNotAvailable(who, dvh, **kwargs)
        return dvh

    @gen_curried_tests(earlyAffirm=[True,False])
    def testCannotDispute(self, earlyAffirm):
        args = {'earlyAffirm': earlyAffirm,
                'afterSubmit': self.__CheckDisputeNotAvailable,
                'beforePickup': self.__CheckDisputeNotAvailable,
                'beforeRelease': self.__CheckDisputeNotAvailable,
                'afterAffirm': self.__CheckDisputeRPAfterAffirm}
        deal = CompleteBackloadAndNovateDeal(self.OR, self.EE_PI, self.RP, self.path, **args)

    def __CheckBlockID(self, who, dvh, **kwargs):
        if who == self.RP:
            self.assertFalse(HasNode(who.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh), 'swNovationBlockId'))
        return dvh

    @gen_curried_tests(earlyAffirm=[True,False])
    def testRPCantSeeBlockIDInSWML(self, earlyAffirm):
        args = {'earlyAffirm': earlyAffirm,
                'beforePickup': self.__CheckBlockID,
                'beforeRelease': self.__CheckBlockID}
        deal = CompleteBackloadAndNovateDeal(self.OR, self.EE_PI, self.RP, self.path, **args)

    def __BuildWorkflowFieldsPrivateData(self, pd, sinkUpdate=False):
        if sinkUpdate:
            xml = SinkUpdate(swPrivateData())
            pdNode = xml.swPrivateData
        else:
            xml = pdNode = PrivateData()
        pdNode.set(swDSMatchWorkflowFields(
                swDSMatchComment='DSMatchComment%s' % pd['Comment'],
                swDSMatchSuperId='DSMatchSuperId%s' % pd['SuperId'],
                swDSMatchDeskId='DSMatchDeskId%s' % pd['DeskId'],
                swDSMatchDesignatedPartyId='DSMatchPartyId%s' % pd['PartyId'],
                swDSMatchBrokerName='DSMatchBrokerName%s' % pd['BrokerName']))
        return xml

    def __GenerateWorkflowFields(self, pd={}):
        import random
        def __generate(stop, key):
            r = random.randrange(1, stop)
            while r == key:
                r = random.randrange(1, stop)
            return r
        return {'Comment': __generate(1000000, pd.get('Comment', None)),
                'SuperId': __generate(1000000, pd.get('SuperId', None)),
                'DeskId': __generate(1000000, pd.get('DeskId', None)),
                'PartyId': __generate(100, pd.get('PartyId', None)),
                'BrokerName': __generate(1000000, pd.get('BrokerName', None))}

    @gen_curried_tests(ORPulls=[True, False])
    def testWorkflowFields(self, ORPulls):
        OR, RP, EE_PI = attrgetter('OR', 'RP', 'EE_PI')(self)

        OR_pd = self.__GenerateWorkflowFields()
        dealId, OR_dvh = self.__ORSubmitDetails(OR, EE_PI, RP, privateData=OR_pd)

        dvh = RP.waitFor(
            {'dealId': dealId,
             'contractState': 'New',
             'newState': swig_pyapi.SWDS_PendingDirectDealWithMe})['dvh']

        RP_swml = RP.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
        OR_pd_keys = ((i, i) for i in OR_pd.keys() if i not in ["Comment"])
        for i, j in OR_pd_keys:
            if j in ["PartyId"]:
                j = "DesignatedPartyId"

            self.assertEqual(GetValue(RP_swml, "//swml:swDSMatchCounterPartyWorkflowFields[@href='partyC']/swml:swDSMatch%s" % j),
                             "DSMatch%s%s" % (i, OR_pd[i]))

        OR_swml = OR.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, OR_dvh)
        oldDealId = int(GetValue(OR_swml, '//swml:SWML/fpml:novation/fpml:oldTransactionReference/fpml:partyTradeIdentifier[1]/fpml:tradeId'))

        OR_pd_keys = ((i, i) for i in OR_pd.keys() if i not in ["Comment"])
        for i, j in OR_pd_keys:
            if j in ["PartyId"]:
                j = "DesignatedPartyId"
            self.assertEqual(GetValue(OR_swml, "//swml:swDSMatch%s" % j), "DSMatch%s%s" % (i, OR_pd[i]))
            self.assertFalse(HasNode(OR_swml, "//swml:swDSMatchCounterPartyWorkflowFields[@href='partyB']/swml:swDSMatch%s" % j))
            self.assertFalse(HasNode(OR_swml, "//swml:swDSMatchCounterPartyWorkflowFields[@href='partyC']/swml:swDSMatch%s" % j))

        if ORPulls:
            EE_PI.waitFor(
                {'dealId': dealId,
                 'contractState': 'New',
                 'newState': swig_pyapi.SWDS_PendingDirectDealWithMe})

            OR_dvh = OR.DealPull(OR_dvh)

            EE_PI.waitFor(
                {'dealId': dealId,
                 'contractState': 'New',
                 'newState': swig_pyapi.SWDS_PendingDirectDealWithMe})

            OR_pd = self.__GenerateWorkflowFields(OR_pd)
            OR.DealAffirm(OR_dvh, '', self.__BuildWorkflowFieldsPrivateData(OR_pd), '')

            OR.waitFor(
                {'dealId': oldDealId,
                 'contractState': 'Novated-Partial',
                 'newState': swig_pyapi.SWDS_DealUpdated,
                 'newStateStr': 'Affirm'})

            RP_DVH = RP.waitFor(
                {'dealId': dealId,
                 'contractState': 'New',
                 'newState': swig_pyapi.SWDS_PendingDirectDealWithMe})['dvh']

            RP_swml = RP.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, RP_DVH)
            OR_pd_keys = ((i, i) for i in OR_pd.keys() if i not in ["Comment"])
            for i, j in OR_pd_keys:
                if j in ["PartyId"]:
                    j = "DesignatedPartyId"
                self.assertEqual(GetValue(RP_swml, "//swml:swDSMatchCounterPartyWorkflowFields[@href='partyC']/swml:swDSMatch%s" % j),
                                 "DSMatch%s%s" % (i, OR_pd[i]))
        # EE affirms details
        EE_PI_pd = self.__GenerateWorkflowFields()
        EE_DVH = self.__EE_AffirmsDetails(EE_PI, dealId, self.__BuildWorkflowFieldsPrivateData(EE_PI_pd))

        EE_DVH = EE_PI.waitFor(
            {'dealId': dealId,
             'contractState': 'New',
             'newState': swig_pyapi.SWDS_NovationFeeAgreedWithCounterparty})['dvh']

        EE_swml = EE_PI.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, EE_DVH)
        EE_pd_keys = ((i, i) for i in EE_PI_pd.keys())
        for i, j in EE_pd_keys:
            if j in ["PartyId"]:
                j = "DesignatedPartyId"
            self.assertEqual(GetValue(EE_swml, "//swml:swDSMatch%s" % j), "DSMatch%s%s" % (i, EE_PI_pd[i]))

        # OR sees the fee has been agreed
        dvh = OR.waitFor(
            {'dealId': dealId,
             'contractState': 'New',
             'newState': swig_pyapi.SWDS_IncomingRemainingAgreementPending})['dvh']

        RP.waitFor(
            {'dealId': dealId,
             'contractState': 'New',
             'newState': swig_pyapi.SWDS_PendingDirectDealWithMe})['dvh']

        OR_pd = self.__GenerateWorkflowFields(OR_pd)
        OR.DealUpdate(dvh, self.__BuildWorkflowFieldsPrivateData(OR_pd, True))

        # OR sees the fee has been agreed
        dvh = OR.waitFor(
            {'dealId': dealId,
             'contractState': 'New',
             'newState': swig_pyapi.SWDS_IncomingRemainingAgreementPending})['dvh']

        # RP affirms details
        RP_pd = self.__GenerateWorkflowFields()
        dvh = RP.waitFor(
            {'dealId': dealId,
             'contractState': 'New',
             'newState': swig_pyapi.SWDS_PendingDirectDealWithMe})['dvh']

        dvh = RP.DealPickup(dvh, PrivateData())
        dvh = RP.DealAffirm(dvh, '', self.__BuildWorkflowFieldsPrivateData(RP_pd), '')

        RP_swml = RP.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
        RP_pd_keys = ((i, i) for i in RP_pd.keys())
        for i, j in RP_pd_keys:
            if j in ["PartyId"]:
                j = "DesignatedPartyId"
            self.assertEqual(GetValue(RP_swml, "//swml:swDSMatchWorkflowFields/swml:swDSMatch%s" % j), "DSMatch%s%s" % (i, RP_pd[i]))
            if i not in ["Comment"]:
                self.assertEqual(GetValue(RP_swml, "//swml:swDSMatchCounterPartyWorkflowFields[@href='partyC']/swml:swDSMatch%s" % j),
                                 "DSMatch%s%s" % (i, OR_pd[i]))

        # RP changes its private data
        RP_pd = self.__GenerateWorkflowFields(RP_pd)
        dvh = RP.DealUpdate(dvh, self.__BuildWorkflowFieldsPrivateData(RP_pd, True))

        RP_swml = RP.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
        RP_pd_keys = ((i, i) for i in RP_pd.keys())
        for i, j in RP_pd_keys:
            if j in ["PartyId"]:
                j = "DesignatedPartyId"
            self.assertEqual(GetValue(RP_swml, "//swml:swDSMatchWorkflowFields/swml:swDSMatch%s" % j), "DSMatch%s%s" % (i, RP_pd[i]))
            if i not in ["Comment"]:
                self.assertEqual(GetValue(RP_swml, "//swml:swDSMatchCounterPartyWorkflowFields[@href='partyC']/swml:swDSMatch%s" % j),
                                 "DSMatch%s%s" % (i, OR_pd[i]))

        # RP can now release
        RP.DealRelease(dvh, PrivateData())

        # OR and EE wait for done and then release
        _, OR_dvh = self.__FinishDeal(dealId, EE_PI, OR)
        OR_swml = OR.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, OR_dvh)
        RP_pd_keys = ((i, i) for i in RP_pd.keys())
        for i, j in RP_pd_keys:
            if j in ["PartyId"]:
                j = "DesignatedPartyId"
            self.assertEqual(GetValue(OR_swml, "//swml:swDSMatchCounterPartyWorkflowFields[@href='partyB']/swml:swDSMatch%s" % j),
                             "DSMatch%s%s" % (i, RP_pd[i]))
            self.assertEqual(GetValue(OR_swml, "//swml:swDSMatchCounterPartyWorkflowFields[@href='partyC']/swml:swDSMatch%s" % j),
                             "DSMatch%s%s" % (i, EE_PI_pd[i]))
        # there should not be an early affirm chat message
        chat_msgs = GetValues(OR_swml, "//swml:swDialog/swml:swTraderMessage/swml:swMessageStatus")
        assert('EarlyAffirm' not in chat_msgs)

    def testWorkflowFieldsEarlyAffirm(self):
        OR, RP, EE_PI = attrgetter('OR', 'RP', 'EE_PI')(self)

        OR_pd = self.__GenerateWorkflowFields()
        dealId, OR_dvh = self.__ORSubmitDetails(OR, EE_PI, RP, privateData=OR_pd)

        dvh = RP.waitFor(
            {'dealId': dealId,
             'contractState': 'New',
             'newState': swig_pyapi.SWDS_PendingDirectDealWithMe})['dvh']

        RP_swml = RP.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
        OR_pd_keys = ((i, i) for i in OR_pd.keys() if i not in ["Comment"])
        for i, j in OR_pd_keys:
            if j in ["PartyId"]:
                j = "DesignatedPartyId"
            self.assertEqual(GetValue(RP_swml, "//swml:swDSMatchCounterPartyWorkflowFields[@href='partyC']/swml:swDSMatch%s" % j),
                             "DSMatch%s%s" % (i, OR_pd[i]))

        OR_swml = OR.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, OR_dvh)

        OR_pd_keys = ((i, i) for i in OR_pd.keys() if i not in ["Comment"])
        for i, j in OR_pd_keys:
            if j in ["PartyId"]:
                j = "DesignatedPartyId"
            self.assertEqual(GetValue(OR_swml, "//swml:swDSMatch%s" % j), "DSMatch%s%s" % (i, OR_pd[i]))
            self.assertFalse(HasNode(OR_swml, "//swml:swDSMatchCounterPartyWorkflowFields[@href='partyB']/swml:swDSMatch%s" % j))
            self.assertFalse(HasNode(OR_swml, "//swml:swDSMatchCounterPartyWorkflowFields[@href='partyC']/swml:swDSMatch%s" % j))

        # RP affirms details
        RP_pd = self.__GenerateWorkflowFields()
        dvh = RP.DealPickup(dvh, PrivateData())
        dvh = RP.DealAffirm(dvh, '', self.__BuildWorkflowFieldsPrivateData(RP_pd), '')

        RP_swml = RP.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
        RP_pd_keys = ((i, i) for i in RP_pd.keys())
        for i, j in RP_pd_keys:
            if j in ["PartyId"]:
                j = "DesignatedPartyId"
            self.assertEqual(GetValue(RP_swml, "//swml:swDSMatchWorkflowFields/swml:swDSMatch%s" % j), "DSMatch%s%s" % (i, RP_pd[i]))
            if i not in ["Comment"]:
                self.assertEqual(GetValue(RP_swml, "//swml:swDSMatchCounterPartyWorkflowFields[@href='partyC']/swml:swDSMatch%s" % j),
                                 "DSMatch%s%s" % (i, OR_pd[i]))

        # RP changes its private data
        RP_pd = self.__GenerateWorkflowFields(RP_pd)
        dvh = RP.DealUpdate(dvh, self.__BuildWorkflowFieldsPrivateData(RP_pd, True))

        RP_swml = RP.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
        RP_pd_keys = ((i, i) for i in RP_pd.keys())
        for i, j in RP_pd_keys:
            if j in ["PartyId"]:
                j = "DesignatedPartyId"
            self.assertEqual(GetValue(RP_swml, "//swml:swDSMatchWorkflowFields/swml:swDSMatch%s" % j), "DSMatch%s%s" % (i, RP_pd[i]))
            if i not in ["Comment"]:
                self.assertEqual(GetValue(RP_swml, "//swml:swDSMatchCounterPartyWorkflowFields[@href='partyC']/swml:swDSMatch%s" % j),
                                 "DSMatch%s%s" % (i, OR_pd[i]))

        EE_PI.waitFor(
            {'dealId': dealId,
             'contractState': 'New',
             'newState': swig_pyapi.SWDS_PendingDirectDealWithMe})

        # EE affirms details
        EE_PI_pd = self.__GenerateWorkflowFields()
        EE_DVH = self.__EE_AffirmsDetails(EE_PI, dealId, self.__BuildWorkflowFieldsPrivateData(EE_PI_pd))

        EE_DVH = EE_PI.waitFor(
            {'dealId': dealId,
             'contractState': 'New',
             'newState': swig_pyapi.SWDS_NovationFeeAgreedWithCounterparty})['dvh']

        EE_swml = EE_PI.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, EE_DVH)
        EE_pd_keys = ((i, i) for i in EE_PI_pd.keys())
        for i, j in EE_pd_keys:
            if j in ["PartyId"]:
                j = "DesignatedPartyId"
            self.assertEqual(GetValue(EE_swml, "//swml:swDSMatch%s" % j), "DSMatch%s%s" % (i, EE_PI_pd[i]))

        # OR sees the fee has been agreed
        dvh = OR.waitFor(
            {'dealId': dealId,
             'contractState': 'New',
             'newState': swig_pyapi.SWDS_IncomingRemainingAgreementPending})['dvh']

        # RP changes its private data
        for i in range(0, 2):
            dvh = RP.waitFor(
                {'dealId': dealId,
                 'contractState': 'New',
                 'newState': swig_pyapi.SWDS_AwaitingCptyAction})['dvh']

        # Wait for done and then release
        EE_dvh, OR_dvh, RP_dvh = self.__FinishDeal(dealId, EE_PI, OR, RP)

        RP_swml = RP.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, RP_dvh)
        RP_pd_keys = ((i, i) for i in RP_pd.keys())
        for i, j in RP_pd_keys:
            if j in ["PartyId"]:
                j = "DesignatedPartyId"
            self.assertEqual(GetValue(RP_swml, "//swml:swDSMatchWorkflowFields/swml:swDSMatch%s" % j), "DSMatch%s%s" % (i, RP_pd[i]))
            if i not in ["Comment"]:
                self.assertEqual(GetValue(RP_swml, "//swml:swDSMatchCounterPartyWorkflowFields[@href='partyC']/swml:swDSMatch%s" % j),
                                 "DSMatch%s%s" % (i, OR_pd[i]))

        OR_swml = OR.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, OR_dvh)
        RP_pd_keys = ((i, i) for i in RP_pd.keys())
        for i, j in RP_pd_keys:
            if j in ["PartyId"]:
                j = "DesignatedPartyId"
            self.assertEqual(GetValue(OR_swml, "//swml:swDSMatchCounterPartyWorkflowFields[@href='partyB']/swml:swDSMatch%s" % j),
                             "DSMatch%s%s" % (i, RP_pd[i]))
            self.assertEqual(GetValue(OR_swml, "//swml:swDSMatchCounterPartyWorkflowFields[@href='partyC']/swml:swDSMatch%s" % j),
                             "DSMatch%s%s" % (i, EE_PI_pd[i]))
        # early affirm should now appear in chat history for C=C OR queries
        chat_msgs = GetValues(OR_swml, "//swml:swDialog/swml:swTraderMessage/swml:swMessageStatus")
        assert('EarlyAffirm' in chat_msgs)

    def __TRIRename(self, session, oldDVH, oldTRI, parentId, isReleased = False):
        tri_new = GenerateNewBrokeredDealId()
        dvh = session.DealUpdate(oldDVH, SinkUpdate(swPrivateData(swPrivateTradeId=tri_new)))
        parent_dvh = None
        if not isReleased:
            parent_dvh = session.waitFor({'dealId':parentId, 'newState': swig_pyapi.SWDS_AffirmedDeal, 'newStateStr': 'Done'})['dvh']

        swml = session.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)

        self.assertEqual(GetValue(swml, "//swml:swPrivateTradeId[1]"), tri_new)
        self.assertEqual(GetValue(swml, "//swml:swPrivateTradeId[@status='old']"), oldTRI)

        return dvh, tri_new, parent_dvh

    def testTRIEarlyAffirm(self):
        OR, RP, EE_PI = attrgetter('OR', 'RP', 'EE_PI')(self)

        dealId, _ = self.__ORSubmitDetails(OR, EE_PI, RP)

        dvh = RP.waitFor(
            {'dealId': dealId,
             'contractState': 'New',
             'newState': swig_pyapi.SWDS_PendingDirectDealWithMe})['dvh']

        # RP affirms details
        RP_tri = GenerateNewBrokeredDealId()
        dvh = RP.DealPickup(dvh, PrivateData())
        dvh = RP.DealAffirm(dvh, '', PrivateData(RP, swPrivateTradeId=RP_tri), '')

        RP_swml = RP.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)

        newDealId = int(GetValue(RP_swml, '//swml:SWML/fpml:novation/fpml:newTransactionReference/fpml:partyTradeIdentifier[1]/fpml:tradeId'))

        self.assertEqual(GetValue(RP_swml, "swPrivateTradeId"), RP_tri)
        self.assertEqual(GetValue(RP_swml, "swOldPrivateTradeId"), "123456")

        # RP changes its private data
        RP_tri = GenerateNewBrokeredDealId()
        dvh = RP.DealUpdate(dvh, SinkUpdate(swPrivateData(swPrivateTradeId=RP_tri)))

        RP_swml = RP.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
        self.assertEqual(GetValue(RP_swml, "swPrivateTradeId"), RP_tri)
        self.assertEqual(GetValue(RP_swml, "swOldPrivateTradeId"), "123456")

        EE_PI.waitFor(
            {'dealId': dealId,
             'contractState': 'New',
             'newState': swig_pyapi.SWDS_PendingDirectDealWithMe})['dvh']

        # EE affirms details
        EE_tri = GenerateNewBrokeredDealId()
        EE_DVH = self.__EE_AffirmsDetails(EE_PI, dealId, PrivateData(EE_PI, swPrivateTradeId=EE_tri))

        EE_DVH = EE_PI.waitFor(
            {'dealId': dealId,
             'contractState': 'New',
             'newState': swig_pyapi.SWDS_NovationFeeAgreedWithCounterparty})['dvh']

        EE_swml = EE_PI.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, EE_DVH)
        self.assertEqual(GetValue(EE_swml, "swPrivateTradeId"), EE_tri)

        newDealId = int(GetValue(EE_swml, '//swml:SWML/fpml:novation/fpml:newTransactionReference/fpml:partyTradeIdentifier[1]/fpml:tradeId'))

        # OR sees the fee has been agreed
        dvh = OR.waitFor(
            {'dealId': dealId,
             'contractState': 'New',
             'newState': swig_pyapi.SWDS_IncomingRemainingAgreementPending})['dvh']

        self.assertEqual(GetValue(OR.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh), '//swml:SWML/fpml:novation/fpml:newTransactionReference/fpml:partyTradeIdentifier[1]/fpml:tradeId'), EE_tri)

        for i in range(0, 2):
            dvh = RP.waitFor(
                {'dealId': dealId,
                 'contractState': 'New',
                 'newState': swig_pyapi.SWDS_AwaitingCptyAction})['dvh']

        # Wait for done and then release
        self.__FinishDeal(dealId, OR)

        RP_dvh = RP.waitFor({'dealId': dealId,
                             'newState': swig_pyapi.SWDS_AffirmedDeal})['dvh']
        RP_ds_dvh = RP.waitFor({'dealId': newDealId,
                                'newState': swig_pyapi.SWDS_DealUpdated,
                                'newStateStr': 'Done'})['dvh']
        EE_dvh = EE_PI.waitFor({'dealId': dealId,
                                'newState': swig_pyapi.SWDS_AffirmedDeal})['dvh']
        EE_ds_dvh = EE_PI.waitFor({'dealId': newDealId,
                                'newState': swig_pyapi.SWDS_DealUpdated,
                                'newStateStr': 'Done'})['dvh']

        # PostDone update
        for i in range(0, 10):
            RP_ds_dvh, RP_tri, RP_dvh = self.__TRIRename(RP, RP_ds_dvh, RP_tri, dealId)
            EE_ds_dvh, EE_tri, EE_dvh = self.__TRIRename(EE_PI, EE_ds_dvh, EE_tri, dealId)

        RP.DealRelease(RP_dvh, PrivateData())
        EE_PI.DealRelease(EE_dvh, PrivateData())

        RP_ds_dvh = RP.waitFor({'dealId': newDealId, 'newState': swig_pyapi.SWDS_DealUpdated, 'newStateStr': 'Released'})['dvh']
        EE_ds_dvh = EE_PI.waitFor({'dealId': newDealId, 'newState': swig_pyapi.SWDS_DealUpdated, 'newStateStr': 'Released'})['dvh']

        for i in range(0, 10):
            RP_ds_dvh, RP_tri, _ = self.__TRIRename(RP, RP_ds_dvh, RP_tri, dealId, True)
            EE_ds_dvh, EE_tri, _ = self.__TRIRename(EE_PI, EE_ds_dvh, EE_tri, dealId, True)

if __name__ == "__main__":
    PyAPITestProgram()
