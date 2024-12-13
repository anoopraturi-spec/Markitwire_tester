"""API test script for Credit DF"""

from functools import wraps

from reporting_base import *
from credit_base import *
from pyapi.deal import CompleteSubmittedMatchDeal, CompleteBackloadAndNovateDeal
from pyapi.swxml import *
from pyapi.mwxml.mwswTradeEventReportingDetails import *
import pyapi.mwxml.mwReportingStatusUpdate as rsu
from rates_gtr_10 import doTestESMAFields

_p = "swml:swPrivateTradeEventReportingDetails/swml:"
_t = "swml:swTradeEventReportingDetails/swml:"
collType = _p + "swPartyTradeInformation/swml:swCollateralizationType"
tradingCapacity = _p + "swPartyTradeInformation/swml:swTradingCapacity"
commercialActivity = _p + "swPartyTradeInformation/swml:swCommercialActivity"
collateralPortfolioCode = _p + "swPartyTradeInformation/swml:swCollateralPortfolioCode"
role = _p + "swPartyTradeInformation/swml:swRelatedBusinessUnit[3]/swml:swRole"
branchLocation = _p + "swPartyExtension/swml:swBusinessUnit[2]/swml:swCountry"
compression = _p + "swOriginatingEvent"
instruction = _p + "swPartyReportingRegimeInformation/swml:swReportingSpecification[1]/swml:swReportingInstruction"
rcpRef = _t + "swReportingRegimeInformation/swml:swReportingCounterpartyReference"
_u = "swReportingRegimeInformation[1]/swml:swUniqueTransactionId/swml:"
swIssuer = _t + _u + "swIssuer"
swTradeId = _t + _u + "swTradeId"
class TestJFCredit1(CreditReportingBase):

    community_id = 16
    users_config = {
        'permissions': ['DealSetReportingStatusUser'],
        'mcas': ['CDS Index'],
        'jfsa_reporting_les': True,
        'num_banks_le': 2,
        'ai_users': ['sender_ai', 'receiver_ai']
    }
    users = {'outgoing':    'bankAdapi1',
             'sender_ai':   'bankAdapi2',
             'receiver_ai': 'bankBdapi2',
             'incoming':    'bankBdapi1',
             'remaining':   'bankCdapi1',
             'remaining2':  'bankCdapi2'}

    def getSRS(self, dvh, whoFrom, whoTo, status, atomicUpdate, includeDF, includeJF, includeESMA):
        """ create a block of XML for DealSetReportingStatus """
        numBlocks = 1
        if includeDF: numBlocks += 1
        if includeJF: numBlocks += 1
        if includeESMA: numBlocks += 1
        deals = []
        while numBlocks > 0:
            deals.append(rsu.deal(dvh=dvh, reportTo='', reportRegime='', regulator='', requestType='DSMatch',
                          messageType='', status=status, bicFrom=whoFrom.getALegalEntity(), bicTo=whoTo.getALegalEntity(),
                          idContext='101ABCDEF', idValue=dvh,
                          reportType='CONF', transactionMode='New', transactionType='Trade'))
            numBlocks -= 1
        # odrf block is always present
        i = 0
        deals[i].reportTo, deals[i].reportRegime, deals[i].regulator = 'DTCC GTR', 'ODRF', 'Credit'
        # DF block if required
        if includeDF:
            i += 1
            deals[i].reportTo, deals[i].reportRegime, deals[i].regulator = 'DTCC SDR', 'DF', 'CFTC'
        # JF block if required
        if includeJF:
            i += 1
            deals[i].reportTo, deals[i].reportRegime, deals[i].regulator = 'DTCC JFSA', 'JFSA', 'JFSA'
        # ESMA block if required
        if includeESMA:
            i += 1
            deals[i].reportTo, deals[i].reportRegime, deals[i].regulator = 'DTCC ESMA', 'EMIR', 'ESMA'

        srs = rsu.ReportingStatusUpdate(deal=deals, atomicUpdate=True)
        return srs

    def testJFSAProductAvailability(self):
        """ check that JFSA reporting is disabled for Offline Trade Credit Summary trades """
        self.outgoing.bic, self.remaining.bic = 'A1', 'C_JREP'
        self.setRCP(self.outgoing, self.remaining)

        with SetDFData(self):
            self.outgoing.pd.swJFSAReporting = swJFSAReporting(swObligatoryReporting=True)
            with AssertAPIError(swig_pyapi.SWERR_InvalidDeal, specifics='requires overriding JF Within Jurisdiction but this is not enabled'):
                CompleteDirectDeal(self.outgoing, self.remaining, self.OTCS_INDEX_INTERNAL),

    cases = make_test_cases(
        fields=["le1", "le2", "exp_jur"],
        cases=[
               ("B_JREP", "C_JREP", "true"),
               ("B1", "C1", "false"),
              ])
    @gen_curried_tests(case=cases)
    def testJFWithinJurisDefaulting(self, case):
        """ check that mechanism for defaulting JF Within Jurisdiction works as expected """
        le1, le2, exp_jur = case
        xpath_jf_jur = "//swml:swPrivateTradeEventReportingDetails/swml:swPartyReportingRegimeInformation/swml:swJurisdiction[text()='JFSA']/following-sibling::swml:swObligatoryReporting"

        self.incoming.bic, self.remaining.bic = le1, le2
        deal = CompleteDirectDeal(self.incoming, self.remaining, self.CDS_INDEX, submitOnly=True)
        swml = Parse(self.incoming.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender']))
        if exp_jur == "true":
            self.assertEqual(GetValue(swml, xpath_jf_jur), exp_jur)
        else:
            self.assertEqual(HasNode(swml, xpath_jf_jur), False)

    @gen_curried_tests(juris=['JFSA', 'ESMA'])
    def testRegularFlow(self, juris):
        """ test regular ESMA/JFSA flow """
        self.incoming.bic, self.remaining.bic = 'B1', 'C1'
        self.setRCP(self.incoming, self.remaining)
        with SetDFData(self):
            usi = swUniqueTransactionId('106AAAACRD', self._generateUSI())
            self.DFINFO.swReportingRegimeInformation.swUniqueTransactionId.swIssuer = usi.swIssuer
            self.usi = usi.swTradeId
            if juris == 'JFSA':
                self.incoming.pd.swJFSAReporting = swJFSAReporting(swObligatoryReporting=True)
            else:
                self.incoming.pd.swESMAReporting = swESMAReporting(swObligatoryReporting=True)
            deal = CompleteDirectDeal(self.incoming, self.remaining, self.CDS_INDEX, **self.extArgs({'submitOnly': True}, makeId=False))
            swml = Parse(self.incoming.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal['sender']))
            xp_jur = "//swml:swPrivateTradeEventReportingDetails/swml:swPartyReportingRegimeInformation/swml:swJurisdiction[text()='%s']/following-sibling::swml:swObligatoryReporting"
            self.assertEqual(GetValue(swml, xp_jur % juris), 'true')
            self.assertEqual(usi, getUSI(swml, 'DoddFrank'))

    cases = make_test_cases(
        fields=["ee_es", "rp_es", "ee_override_jurisdiction", "rp_override_jurisdiction", "shouldFail"],
        cases=[
               (True,  True,  False, False, False), # OR determines Juri for both EE and RP. EE and RP Affirm with NO pd Changes
               (True,  True,  True,  True,  False), # OR determines Juri for both EE and RP. EE and RP remove jurisdiction (Affirm with pd changes)
               (True,  True,  True,  False, False), # OR determines Juri for both EE and RP. EE removes jurisdiction (Affirms with pd changes)
               (False, False, False, False, False), # OR determines NO Juri for both EE and RP. EE and RP Affirm with NO pd Changes
               (True,  False, False, False, False), # OR determines Juri for EE and NO Juri for and RP. EE and RP Affirm with NO pd Changes
               (False, True,  False, False, False), # OR determines Juri for RP and NO Juri for and EE. EE and RP Affirm with NO pd Changes
               (True,  False, True,  False, False), # OR determines Juri for EE and NO Juri for RP. EE removes esma jurisdiction (Affirms with pd changes) and RP Affirms with NO pd Changes
               (True,  False, False, True,  True ), # OR determines NO Juri for RP. RP attempts to add esma jurisdiction (Affirms with pd changes) this is NOT allowed so test is expected to fail
               (False, True,  True,  False, True ), # OR determines NO Juri for EE. EE attempts to add esma jurisdiction (Affirms with pd changes) this is NOT allowed so test is expected to fail
              ])
    @gen_curried_tests(case=cases)
    def testCEqCESBackload(self, case):
        """ create a C=C backload DF+ES, verify private data set by OR, EE and RP. Check SRS """
        ee_es, rp_es, ee_override_jurisdiction, rp_override_jurisdiction, shouldFail = case
        self.outgoing.bic, self.incoming.bic = 'A1', 'B_JREP'
        self.remaining.bic, self.remaining2.bic = 'C_JREP', 'C2'
        self.setRCP(self.outgoing, self.remaining)

        with AssertAPIErrorIf(shouldFail, swig_pyapi.SWERR_InvalidDeal,
                              specifics='The submitted deal requires overriding ES Within Jurisdiction but this is not enabled for this combination of deal details'):
            with SetDFData(self, pfe=False, every='Do Not Report', everyESMA='Do Not Report'):
                newUSI = self._generateUSI()
                # the swCreditNovationESMAReporting container specifies whether the RP and EE are within jurisdiction
                es = swCreditNovationESMAReporting(swESMAEEObligatoryReporting=ee_es, swESMARPObligatoryReporting=rp_es)
                self.outgoing.pd.swBrokerLocation = 'ABW'
                self.outgoing.pd.swSalesLocation = 'AFG'
                self.outgoing.pd.swTraderLocation = 'AGO'
                self.outgoing.pd.swDeskLocation = 'AIA'
                self.outgoing.pd.swOutgoingReAffirmsNovation = True
                self.outgoing.pd.swCreditNovationESMAReporting = es
                self.remaining.pd.swOutgoingReAffirmsNovation = True
                #print "OR PD: "
                #print swxml.Print(self.outgoing.pd)
                # Called to generate the private data for all parties at various points in the flow
                def getPD(session, dvh, func):
                    newPd = PrivateData()
                    if func == self.incoming.DealAffirm or func == self.remaining.DealAffirm:
                        # EE/RP affirm conf with unilateral changes
                        newPd = PrivateData(swBrokerLocation='CAF', swSalesLocation='CAN', swTraderLocation='CCK',
                                           swDeskLocation='CHE', swCollateralPortfolioCode='123', swBranchLocation='ABW')
                        # if ESMA Jurisdiction was determined by OR, the EE/RP is able to opt out of ESMA reporting by
                        # setting swESMAReporting/swObligatoryReporting in the private data to false on Affirm
                        # if ESAM Jurisdiction was NOT determied by OR, the EE/RP should NOT be able to set ESMA jurisdiction
                        # (swESMAReporting/swObligatoryReporting in the private data to true) and the test should fail
                        if (func == self.incoming.DealAffirm and ee_override_jurisdiction) or (func == self.remaining.DealAffirm and rp_override_jurisdiction):
                            if shouldFail:
                                #attempt to determine ESAM juri when OR did not. test should fail
                                newPd.swESMAReporting = swESMAReporting(swObligatoryReporting=True)
                            else:
                                #attempt to opt out of ESAM juri when OR did determine. test should pass
                                newPd.swESMAReporting = swESMAReporting(swObligatoryReporting=False)
                        #print "EE/RP Affirm with pd changes: "
                        #print  swxml.Print(newPd)
                    return newPd

                 # set up the private data
                for session in [self.remaining, self.incoming]:
                    session.pd, session._pd = getPD, session.pd

                def override(swdml):
                    inf = deepcopy(self.DFINFO)
                    inf.swReportingRegimeInformation.swReportingCounterpartyReference = {'href': 'partyC'}
                    inf.swNewNovatedTradeReportingDetails = swNewNovatedTradeReportingDetails(DF_GetRegimeInfo(newUSI, True, 'partyB'))
                    inf.swReportingRegimeInformation.swUniqueTransactionId.swTradeId = self._generateUSI()
                    swdml = ImportFragmentAfter(swdml, '//swml:swLongFormTrade', str(inf), namespace='swml')
                    #print "----------------------------------"
                    #print swxml.Print(swdml)
                    return swdml

                def afterSubmit(who, dvh, swdml, **kwargs):
                    if who == self.outgoing:
                        swml = Parse(who.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh))
                        for party in ('partyB', 'partyC'):
                            self.assertEqual('Do Not Report', GetValue(swml,
                                      ("//swml:swCounterPartyReportingFields[@href='%s']/"
                                       "swml:swPrivateTradeEventReportingDetails/swml:swPartyReportingRegimeInformation/"
                                       "swml:swReportingSpecification[1]/swml:swReportingInstruction") % party))

                        oldDealId = int(GetValue(swml, '//fpml:oldTransactionReference/fpml:partyTradeIdentifier[1]//fpml:tradeId'))
                        oldDeal = who.waitFor({'dealId': oldDealId, 'newStateStr': 'Sent'})
                        updXml = SinkUpdate(swPrivateData(swAdditionalField={'sequence': 5, 'text': 'value'}))
                        who.DealUpdate(oldDeal['dvh'], updXml)
                    return dvh

                def afterPickup(who, dvh, **kwargs):
                    if who == self.remaining:
                        # RP unilateral update new deal
                        swml = Parse(who.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh))
                        newDealId = int(GetValue(swml, '//fpml:newTransactionReference/fpml:partyTradeIdentifier[1]/fpml:tradeId'))
                        newDeal = who.waitFor({'dealId': newDealId, 'newStateStr': 'PickedUp'})
                        # Novations cannot report RT (Done on Novation Execution), and are a PTE so only LifeCycle can change
                        updXml = SinkUpdate(swPrivateData(swCollateralized='Partially',
                                swDFReporting=swDFReporting(swReportLIFECYCLE='Yes if RCP'),
                                swBrokerLocation='BDI', swSalesLocation='BEL', swTraderLocation='BEN',
                                swDeskLocation='BFA'))
                        dvh = who.DealUpdate(newDeal['dvh'], updXml)
                    return dvh

                deal = CompleteBackloadAndNovateDeal(self.outgoing, self.incoming, self.remaining,
                         self.OTC_INDEX_SWAPTION, self.remaining2, self.remaining2.bic,
                         afterSubmit=afterSubmit, afterPickup=afterPickup,
                         override=override)

                del self.outgoing.pd
                del self.remaining.pd
                del self.incoming.pd

                conf = deal['confirmation']
                newDeal = deal['newdeal']

                # check the swml from the OR side
                swml = Parse(self.outgoing.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, conf['outgoing']))
                #print swxml.Print(swml)
                self._checkLocations(GetNode(swml, "//swml:swPrivateData"), ['ABW', 'AFG','AGO','AIA'])
                fieldsC = GetNode(swml, "//swml:swCounterPartyReportingFields[@href='partyC']")
                self.assertEqual(GetValue(fieldsC, instruction), 'Do Not Report')
                self.assertEqual(GetValue(fieldsC, tradingCapacity), 'Principal')
                self.assertEqual(GetValue(fieldsC, collateralPortfolioCode), '123')
                self.assertEqual(GetValue(fieldsC, branchLocation), 'ABW')
                self.assertEqual(GetValue(fieldsC, commercialActivity), 'false')
                self.assertEqual(GetValue(fieldsC, role), 'Branch')
                # if ee_es is false (OR determined jurisdiction to be false) or the EE sets ESMA jurisdiction to false (overrides's the OR's decision) on Affirming, we expect the node NOT to be present
                self._checkJuris(fieldsC, 'ESMA', ((not ee_es) or ee_override_jurisdiction))
                self._checkLocations(fieldsC, ['CAF', 'CAN','CCK','CHE'])
                fieldsB = GetNode(swml, "//swml:swCounterPartyReportingFields[@href='partyB']")
                self.assertEqual(GetValue(fieldsB, instruction), 'Do Not Report')
                self.assertEqual(GetValue(fieldsB, collType), 'Partially')
                # if rp_es is false (OR determined jurisdiction to be false) or the RP sets ESMA jurisdiction to false (overrides's the OR's decision) on Affirming, we expect the node NOT to be present
                self._checkJuris(fieldsB, 'ESMA', ((not rp_es) or rp_override_jurisdiction))
                remainingRef = GetAttribute(swml, "//fpml:novation/fpml:remainingParty", "href")
                self.assertEqual(GetAttribute(fieldsB, rcpRef, "href"), remainingRef)
                self._checkLocations(fieldsB, ['CAF', 'CAN','CCK','CHE'])
                self.assertEqual(GetValue(fieldsB, tradingCapacity), 'Principal')
                self.assertEqual(GetValue(fieldsB, collateralPortfolioCode), '123')
                self.assertEqual(GetValue(fieldsB, branchLocation), 'ABW')
                self.assertEqual(GetValue(fieldsB, commercialActivity), 'false')
                self.assertEqual(GetValue(fieldsB, role), 'Branch')
                # check the swml from the EE side
                swml = Parse(self.incoming.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, conf['incoming']))
                self._checkJuris(GetNode(swml, "//swml:swPrivateData"), 'ESMA', ((not ee_es) or ee_override_jurisdiction))
                field = GetNode(swml,"//swml:swStructuredTradeDetails")
                #print "EE SWML"
                #print swxml.Print(swml)
                # check the swml from the RP side
                swml = Parse(self.remaining.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, conf['remaining']))
                #print "RP SWML"
                #print swxml.Print(swml)
                self._checkJuris(GetNode(swml, "//swml:swPrivateData"), 'ESMA', ((not rp_es) or rp_override_jurisdiction))

                # set the reporting status for ODRF and DF
                srs = self.getSRS(newDeal['remaining'], self.remaining, self.incoming, 'Sent', True, True, False, False)
                n = self.remaining.DealSetReportingStatus(srs, 0)
                self.assertEqual(GetValue(n, '/dealResults/failed'), '0')
                # check notifications
                n = self.incoming.waitFor({'dealId': newDeal['dealId'], 'newState': swig_pyapi.SWDS_ReportInfo}) # ODRF
                n = self.incoming.waitFor({'dealId': newDeal['dealId'], 'newState': swig_pyapi.SWDS_ReportInfo}) # DF

                # set the reporting status for ESMA
                srs = self.getSRS(newDeal['remaining'], self.remaining, self.incoming, 'Warning', False, False, False, True)
                n = self.remaining.DealSetReportingStatus(srs, 0)
                self.assertEqual(GetValue(n, '/dealResults/failed'), '0')
                # check notifications
                n = self.incoming.waitFor({'dealId': newDeal['dealId'], 'newState': swig_pyapi.SWDS_ReportInfo}) # EMIR

    def testCEqCJFBackload(self):
        """ create a C=C backload DF+JF, verify private data set by OR, EE and RP. Check SRS """
        self.outgoing.bic, self.incoming.bic = 'A1', 'B_JREP'
        self.remaining.bic, self.remaining2.bic = 'C_JREP', 'C2'
        self.setRCP(self.outgoing, self.remaining)

        with SetDFData(self, pfe=False, every='Do Not Report', everyJFSA='Do Not Report'):
            newUSI = self._generateUSI()

            self.outgoing.pd.swBrokerLocation = 'ABW'
            self.outgoing.pd.swSalesLocation = 'AFG'
            self.outgoing.pd.swTraderLocation = 'AGO'
            self.outgoing.pd.swDeskLocation = 'AIA'
            self.outgoing.pd.swOutgoingReAffirmsNovation = True
            self.remaining.pd.swOutgoingReAffirmsNovation = True

            jf = swJFSAReporting(swObligatoryReporting=True)

            def getPD(session, dvh, func):
                if func == self.incoming.DealAffirm:
                    # EE affirm conf with unilateral changes
                    return PrivateData(swBrokerLocation='CAF', swSalesLocation='CAN', swTraderLocation='CCK',
                                       swDeskLocation='CHE', swJFSAReporting=jf)
                else:
                    return PrivateData()

            for session in [self.remaining, self.incoming]:
                session.pd, session._pd = getPD, session.pd

            def override(swdml):
                inf = deepcopy(self.DFINFO)
                inf.swReportingRegimeInformation.swReportingCounterpartyReference = {'href': 'partyC'}
                inf.swNewNovatedTradeReportingDetails = swNewNovatedTradeReportingDetails(DF_GetRegimeInfo(newUSI, True, 'partyB'))
                inf.swReportingRegimeInformation.swUniqueTransactionId.swTradeId = self._generateUSI()
                swdml = ImportFragmentAfter(swdml, '//swml:swLongFormTrade', str(inf), namespace='swml')
                return swdml

            def afterSubmit(who, dvh, swdml, **kwargs):
                if who == self.outgoing:
                    swml = Parse(who.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh))
                    for party in ('partyB', 'partyC'):
                        self.assertEqual('Do Not Report', GetValue(swml,
                                ("//swml:swCounterPartyReportingFields[@href='%s']/"
                                 "swml:swPrivateTradeEventReportingDetails/swml:swPartyReportingRegimeInformation/"
                                 "swml:swReportingSpecification[1]/swml:swReportingInstruction") % party))

                    oldDealId = int(GetValue(swml, '//fpml:oldTransactionReference/fpml:partyTradeIdentifier[1]//fpml:tradeId'))
                    oldDeal = who.waitFor({'dealId': oldDealId, 'newStateStr': 'Sent'})
                    updXml = SinkUpdate(swPrivateData(swAdditionalField={'sequence': 5, 'text': 'value'}))
                    who.DealUpdate(oldDeal['dvh'], updXml)
                return dvh

            def afterPickup(who, dvh, **kwargs):
                if who == self.remaining:
                    # RP unilateral update new deal
                    swml = Parse(who.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh))
                    newDealId = int(GetValue(swml, '//fpml:newTransactionReference/fpml:partyTradeIdentifier[1]/fpml:tradeId'))
                    newDeal = who.waitFor({'dealId': newDealId, 'newStateStr': 'PickedUp'})
                    # Novations cannot report RT (Done on Novation Execution), and are a PTE so only LifeCycle can change
                    updXml = SinkUpdate(swPrivateData(swCollateralized='Partially',
                            swDFReporting=swDFReporting(swReportLIFECYCLE='Yes if RCP'),
                            swBrokerLocation='BDI', swSalesLocation='BEL', swTraderLocation='BEN',
                            swDeskLocation='BFA', swJFSAReporting=jf))
                    dvh = who.DealUpdate(newDeal['dvh'], updXml)
                return dvh

            deal = CompleteBackloadAndNovateDeal(self.outgoing, self.incoming, self.remaining,
                    self.OTC_INDEX_SWAPTION, self.remaining2, self.remaining2.bic,
                    afterSubmit=afterSubmit, afterPickup=afterPickup,
                    override=override)

            del self.remaining.pd
            del self.incoming.pd

            conf = deal['confirmation']
            newDeal = deal['newdeal']

            # check the swml from the OR side
            swml = Parse(self.outgoing.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, conf['outgoing']))
            # check OR DF fields
            self._checkLocations(GetNode(swml, "//swml:swPrivateData"), ['ABW', 'AFG','AGO','AIA'])
            # check EE DF fields
            fieldsC = GetNode(swml, "//swml:swCounterPartyReportingFields[@href='partyC']")
            self.assertEqual(GetValue(fieldsC, instruction), 'Do Not Report')
            self._checkJuris(fieldsC, 'JFSA')
            self._checkLocations(fieldsC, ['CAF', 'CAN','CCK','CHE'])
            # check RP DF fields
            fieldsB = GetNode(swml, "//swml:swCounterPartyReportingFields[@href='partyB']")
            self.assertEqual(GetValue(fieldsB, instruction), 'Do Not Report')
            self.assertEqual(GetValue(fieldsB, collType), 'Partially')
            self._checkJuris(fieldsB, 'JFSA')

            remainingRef = GetAttribute(swml, "//fpml:novation/fpml:remainingParty", "href")
            self.assertEqual(GetAttribute(fieldsB, rcpRef, "href"), remainingRef)
            self._checkLocations(fieldsB, ['BDI', 'BEL','BEN','BFA'])

            # check the swml from the EE side
            swml = Parse(self.incoming.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, conf['incoming']))
            self._checkJuris(GetNode(swml, "//swml:swPrivateData"), 'JFSA')

            # check the swml from the RP side
            swml = Parse(self.remaining.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, conf['remaining']))
            self._checkJuris(GetNode(swml, "//swml:swPrivateData"), 'JFSA')

            # set the reporting status
            srs = self.getSRS(newDeal['remaining'], self.remaining, self.incoming, 'Sent', True, True, True, False)
            n = self.remaining.DealSetReportingStatus(srs, 0)
            self.assertEqual(GetValue(n, '/dealResults/failed'), '0')

            # check notifications
            n = self.incoming.waitFor({'dealId': newDeal['dealId'], 'newState': swig_pyapi.SWDS_ReportInfo}) # ODRF
            n = self.incoming.waitFor({'dealId': newDeal['dealId'], 'newState': swig_pyapi.SWDS_ReportInfo}) # DF
            n = self.incoming.waitFor({'dealId': newDeal['dealId'], 'newState': swig_pyapi.SWDS_ReportInfo}) # JFSA

            # check GetReportingStatus
            # n = self.getReportHistory(self.incoming, newDeal['dealId'], JF, 'CONF', basic=True, cache=False)
            # n = self.getReportHistory(self.incoming, novConf['dealId'], DF, 'CONF', basic=True, cache=False)

    def testCEqCJFOnlyBackload(self):
        """ create a C=C backload JF only, verify private data set by OR, EE and RP. Check SRS """
        prefix = self.community_prefix
        self.outgoing.bic, self.incoming.bic = 'A1', 'B1'
        self.remaining.bic, self.remaining2.bic = 'C1', 'C2'

        self.outgoing.pd = PrivateData()
        self.outgoing.pd.swOutgoingReAffirmsNovation = True

        jf = swJFSAReporting(swObligatoryReporting=True)

        def getPD(session, dvh, func):
            if func == self.incoming.DealAffirm:
                # EE affirm conf with unilateral changes
                return PrivateData(swBrokerLocation='CAF', swSalesLocation='CAN', swTraderLocation='CCK',
                                   swDeskLocation='CHE', swJFSAReporting=jf)
            else:
                return PrivateData()
        self.incoming.pd = getPD

        def afterSubmit(who, dvh, swdml, **kwargs):
            if who == self.outgoing:
                # OR unilateral update old deal
                swml = Parse(who.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh))
                oldDealId = int(GetValue(swml, '//fpml:oldTransactionReference/fpml:partyTradeIdentifier[1]//fpml:tradeId'))
                oldDeal = who.waitFor({'dealId': oldDealId, 'newStateStr': 'Sent'})
                updXml = SinkUpdate(swPrivateData(swAdditionalField={'sequence': 5, 'text': 'value'}))
                who.DealUpdate(oldDeal['dvh'], updXml)
            return dvh

        def afterPickup(who, dvh, **kwargs):
            if who == self.remaining:
                # RP unilateral update new deal
                swml = Parse(who.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh))
                newDealId = int(GetValue(swml, '//fpml:newTransactionReference/fpml:partyTradeIdentifier[1]/fpml:tradeId'))
                newDeal = who.waitFor({'dealId': newDealId, 'newStateStr': 'PickedUp'})
                updXml = SinkUpdate(swPrivateData(swCollateralized="Partially",
                        swBrokerLocation='BDI', swSalesLocation='BEL', swTraderLocation='BEN',
                        swDeskLocation='BFA', swJFSAReporting=jf))
                who.DealUpdate(newDeal['dvh'], updXml)
            return dvh

        deal = CompleteBackloadAndNovateDeal(self.outgoing, self.incoming, self.remaining,
                self.OTC_INDEX_SWAPTION, self.remaining2, self.remaining2.bic,
                afterSubmit=afterSubmit, afterPickup=afterPickup)

        conf = deal['confirmation']
        newDeal = deal['newdeal']

        # check the swml from the OR side
        swml = Parse(self.outgoing.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, conf['outgoing']))
        # check RP DF fields
        fieldsC = GetNode(swml, "//swml:swCounterPartyReportingFields[@href='partyC']")
        self._checkJuris(fieldsC, 'JFSA')
        self._checkLocations(fieldsC, ['CAF', 'CAN','CCK','CHE'])

        # check EE DF fields
        fieldsB = GetNode(swml, "//swml:swCounterPartyReportingFields[@href='partyB']")
        self.assertEqual(GetValue(fieldsB, collType), 'Partially')
        self._checkJuris(fieldsB, 'JFSA')
        self._checkLocations(fieldsB, ['BDI', 'BEL','BEN','BFA'])

        # check the swml from the EE side
        swml = Parse(self.incoming.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, conf['incoming']))
        self._checkJuris(GetNode(swml, "//swml:swPrivateData"), 'JFSA')

        # check the swml from the RP side
        swml = Parse(self.remaining.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, conf['remaining']))
        self._checkJuris(GetNode(swml, "//swml:swPrivateData"), 'JFSA')

        # set the reporting status
        srs = self.getSRS(newDeal['remaining'], self.remaining, self.incoming, 'Sent', True, False, True, False)
        n = self.remaining.DealSetReportingStatus(srs, 0)
        self.assertEqual(GetValue(n, '/dealResults/failed'), '0')

        # check notifications
        n = self.incoming.waitFor({'dealId': newDeal['dealId'], 'newState': swig_pyapi.SWDS_ReportInfo}) # ODRF
        n = self.incoming.waitFor({'dealId': newDeal['dealId'], 'newState': swig_pyapi.SWDS_ReportInfo}) # JFSA

        # check GetReportingStatus
        # n = self.getReportHistory(self.incoming, newDeal['dealId'], JF, 'CONF', basic=True, cache=False)
        # n = self.getReportHistory(self.incoming, novConf['dealId'], DF, 'CONF', basic=True, cache=False)

    def _checkJuris(self, node, jurisdiction, node_should_not_be_present = False):
        xpathPPRI = _p + "swPartyReportingRegimeInformation[swml:swJurisdiction='"+jurisdiction+"']"
        if node_should_not_be_present:
            self.assertFalse(HasNode(node, xpathPPRI))
        else:
            self.assertEqual(GetValue(node, xpathPPRI + '/swml:swObligatoryReporting'), "true")

    def testESMAFields(self):
        """ check submission of the new cross-juridistion fields introduced as part of ESMA support """
        self.sender = self.outgoing
        self.receiver = self.remaining
        doTestESMAFields(self, self.CDS_INDEX)


if __name__ == "__main__":
    RunTestsIfEnabled()
