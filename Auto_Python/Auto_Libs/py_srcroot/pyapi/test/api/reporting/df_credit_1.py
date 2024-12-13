"""API test script for Credit DF"""

from functools import wraps

from reporting_base import *
from credit_base import *
from pyapi.deal import GetNovationDealInfo, CompleteMatchDeal
from pyapi.swxml import *
from pyapi.mwxml.mwswTradeEventReportingDetails import *
from pyapi.mwxml.mwswBusinessConductDetails import *
from pyapi.mwxml.mwsharedxml import Dispute

reporting_cases = make_test_cases(
    fields=[ 'ReportingA', 'ReportingB'],
    cases=[  (False, True),
             (True,  False),
             (True,  True)  ] )

class TestDFCredit(CreditReportingBase):

    community_id = 3
    users_config = {
        'mcas': ['CDS Index'],
        'permissions': ['ViewAllLEs', 'AddressBook.ExternallyVisible', 'ViewNovationsTracker',
                        'RetrieveData', 'Trade.ZeroCouponIRS', 'ReportingJFSATab.NoJurisdiction',
                        'ReportingJFSATab.NoReportingPreference'],
        'permissions_roles': ['AllNovationsSubRole', 'NovateSubRole', 'DealSinkSysRole', 'DealerAPISysRole',
                              'BreakOverrideSubRole', 'ClearingHouseSysRole', 'ClearSubRole'],
        'credit_reporting_les': True,
        'num_banks_le': 2,
        'ai_users': ['sender_ai', 'incoming_ai']
    }
    users = {'outgoing':    'bankAdapi1',
             'sender_ai':   'bankAdapi2',
             'incoming_ai': 'bankBdapi1',
             'incoming':    'bankBdapi2',
             'remaining':   'bankCdapi1',
             'remaining2':  'bankCdapi2'}

    @gen_curried_tests(unit=['Amount', 'UpfrontPoints'])
    def testCEqCDFBackload_PriceNotation(self, unit):
        """ MWDEV-32014 Ensure that price notation details are submittable and returned correctly in SWML """
        self.outgoing.bic, self.incoming.bic = 'A1', 'B1'
        self.remaining.bic, self.remaining2.bic = 'C1', 'C2'
        self.setRCP(self.outgoing, self.remaining)
        path = '{{sample_trades/valid/swdml/4.9/Offline_Trade_Credit/Detail_OR_CDS-Index_iTraxxEU_STS_FullNovation.xml.swdml.xml}}'

        with SetDFData(self):
            self.DFINFO.set(swPriceNotation(swAmount='12', swUnit=unit))
            self.DFINFO.set(swAdditionalPriceNotation(swAmount='12', swUnit=unit))

            oldDeal = self._CompleteCEqCDeal(path, submitOnly=True)['olddeal']

            # Ensure the price notation details are correct
            swml = Parse(self.outgoing.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, oldDeal['outgoing']))
            for p in ['swml:swPriceNotation', 'swml:swAdditionalPriceNotation']:
                value = GetValue(swml, '//swml:swTradeEventReportingDetails/%s/swml:swUnit' % p)
                self.assertEqual(value, unit)

    @gen_curried_tests(addUSI=[True, False])
    def testRCPAndUSIMandatory(self, addUSI):
        """ RCP and USI must be provided in the swdml if a deal is in jurisdiction """
        for sender, receiver, path in ((self.sender_ai, self.incoming_ai, self.CDS_INDEX),
                                       (self.outgoing,  self.incoming_ai, self.OTCS_INDEX_INTERNAL)):
            sender.bic, receiver.bic = 'A_CREP', 'B1'
            self.setRCP(sender, receiver)
            with SetDFData(self):
                if addUSI:
                    del self.DFINFO.swReportingRegimeInformation.swReportingCounterpartyReference
                specifics = '%s is required' % ('DF Reporting Party' if addUSI else 'USI')
                with AssertAPIError(swig_pyapi.SWERR_InvalidDeal, specifics=specifics):
                    CompleteDirectDeal(sender, receiver, path, **self.extArgs({'submitOnly': True}, addUSI=addUSI))

    def testCreditVoluntaryReporting(self):
        """ Test that voluntary reporting is not valid for credit trades """
        self.sender_ai.bic, self.incoming_ai.bic = 'A_CREP', 'BCMASK'
        self.setRCP(self.incoming_ai, self.sender_ai)

        with SetDFData(self, voluntary=True):
            specifics = "Yes is not a valid value for DoddFrank PET agreement."
            with AssertAPIError(swig_pyapi.SWERR_InvalidXML, specifics=specifics):
                CompleteDirectDeal(self.incoming_ai, self.sender_ai, self.CDS_INDEX, **self.extArgs({'submitOnly': True}))

    def testMWDEV30383(self):
        """Check USI is not copied to Surviving Trade when Jurisdiction+RCP are not provided manually"""
        notional = self._generateNotional()
        self.sender_ai.bic, self.incoming_ai.bic = 'A1', 'B1'
        self.setRCP(self.sender_ai, self.incoming_ai)

        with SetDFData(self):
            if hasattr(self.DFINFO.swReportingRegimeInformation, 'swReportingCounterpartyReference'):
                del self.DFINFO.swReportingRegimeInformation.swReportingCounterpartyReference
            deal = CompleteMatchDeal(self.sender_ai, self.incoming_ai, self.CDS_INDEX, **self.fnArgs())

        def getSWML(who, deal):
            role = 'sender' if deal['sentBy'] == who else 'receiver'
            return Parse(who.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, deal[role]))
        senderSWML = getSWML(self.sender_ai, deal)
        cptySWML = getSWML(self.incoming_ai, deal)

        # Check USI is not present
        base = "//swml:swTradeEventReportingDetails//swml:swReportingRegimeInformation/swml:swUniqueTransactionId"
        for path in [base+"/swml:swIssuer", base+"/swml:swTradeId"]:
            self.assertFalse(HasNode(senderSWML, path))
            self.assertFalse(HasNode(cptySWML, path))

    @gen_curried_tests(case=reporting_cases, mismatch=[False, True])
    def testCMatching(self, case, mismatch):
        """Test correct surviving USI, and mismatch/DealCompare with different RCPs"""
        reportingA, reportingB = case
        if mismatch:
            self.sender_ai.SetCapability(swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS, 1)

        notional = self._generateNotional()
        self.sender_ai.bic, self.incoming_ai.bic = 'A1', 'B1'
        self.setRCP(self.sender_ai, self.incoming_ai)

        with SetDFData(self):
            self.DFINFO.swReportingRegimeInformation.swObligatoryReporting = reportingA
            if reportingA:
                ref = {'href': 'partyA' if (not mismatch or reportingB) else 'partyB'}
                self.DFINFO.swReportingRegimeInformation.swReportingCounterpartyReference = ref
            else:
                if hasattr(self.DFINFO.swReportingRegimeInformation, 'swReportingCounterpartyReference'):
                    del self.DFINFO.swReportingRegimeInformation.swReportingCounterpartyReference

            kwargs = self.extArgs({'override': lambda swdml: self._mungeNotional(swdml, notional)})
            deal0 = CompleteDirectDeal(self.sender_ai, self.incoming_ai, self.CDS_INDEX, **kwargs)

            senderUSI = self.dfinfo.swReportingRegimeInformation.swUniqueTransactionId.swTradeId

        self.sender_ai.bic, self.incoming_ai.bic = 'A1', 'B1'
        self.setRCP(self.incoming_ai, self.sender_ai)

        with SetDFData(self):
            self.DFINFO.swReportingRegimeInformation.swObligatoryReporting = reportingB
            if reportingB:
                # A and B are swapped by _mungeFn
                if mismatch:
                    # if both reporting, set RCP to incoming (!= sender)
                    # if only B reporting, set RCP to sender (!= null)
                    partyA, partyB = 'partyB', 'partyA'  # incoming, sender
                else:
                    # if both reporting, set RCP to sender (== sender)
                    # if only B reporting, set RCP to incoming
                    partyA, partyB = 'partyA', 'partyB'  # sender, incoming
                ref = {'href': partyA if reportingA else partyB}
                self.DFINFO.swReportingRegimeInformation.swReportingCounterpartyReference = ref
            else:
                if hasattr(self.DFINFO.swReportingRegimeInformation, 'swReportingCounterpartyReference'):
                    del self.DFINFO.swReportingRegimeInformation.swReportingCounterpartyReference

            kwargs = self.extArgs({'override': lambda swdml: self._mungeFn(swdml, notional)})
            deal1 = CompleteDirectDeal(self.incoming_ai, self.sender_ai, self.CDS_INDEX, **kwargs)

            cptyUSI = self.dfinfo.swReportingRegimeInformation.swUniqueTransactionId.swTradeId

        if mismatch:
            n = self.sender_ai.waitFor({'dealId': deal1['dealId'], 'newState':swig_pyapi.SWDS_MatchInfo})
            matchXML = Parse(n['newStateStr'])

            xpath = "//mi:matchInfo/tradeIdentifier[@id='MW-%s']/fpml:tradeId[2]" % deal1['dealId']
            cmpXml = self.sender_ai.DealCompare(deal0['sender'], GetValue(matchXML, xpath))
            self.assertEqual(EvalXPath(cmpXml, "count(//swTemplatedField[@id='DF Reporting Party'])"), 2)

            self.sender_ai.MatchDelete(deal0['sender'])
            self.incoming_ai.MatchDelete(deal1['sender'])

            self.sender_ai.SetCapability(swig_pyapi.SW_CAP_MATCHINFO_NOTIFICATIONS, 0)
        else:
            dealIds = set({deal0['dealId'], deal1['dealId']})
            n = self.sender_ai.waitFor({'dealId': dealIds, 'newStateStr': 'Done'})

            senderSWML = Parse(self.sender_ai.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, n['dvh']))
            survivingUSI = GetValue(senderSWML, "//swml:swUniqueTransactionId/swml:swTradeId")

            expectedUSI = cptyUSI if reportingB and not reportingA else senderUSI
            self.assertEqual(survivingUSI, expectedUSI)

    def testCEqCDFDispute(self):
        """ create a C=C backload, EE dispute, check swml - MWDEV-35822 """
        self.outgoing.bic, self.incoming.bic = 'A1', 'B_CREP'
        self.remaining.bic, self.remaining2.bic = 'C_CREP', 'C2'
        self.setRCP(self.outgoing, self.remaining)
        self.DFINFO.swReportingRegimeInformation.swReportingCounterpartyReference = {'href': 'partyC'}

        with SetDFData(self):
            newUSI = self._generateUSI()
            novDetails = swNewNovatedTradeReportingDetails(DF_GetRegimeInfo(newUSI, True, 'partyB'))
            self.DFINFO.swNewNovatedTradeReportingDetails = novDetails

            self.outgoing.pd.swBrokerLocation = 'ABW'
            self.outgoing.pd.swSalesLocation = 'AFG'
            self.outgoing.pd.swTraderLocation = 'AGO'
            self.outgoing.pd.swDeskLocation = 'AIA'

            # OR submits
            novData = self._CompleteCEqCDeal(self.OTC_INDEX_SWAPTION, submitOnly=True)
            oldDeal = novData['olddeal']
            newDeal = novData['newdeal']
            novConf = novData['confirmation']
            del self.DFINFO.swNewNovatedTradeReportingDetails

            # EE pickup
            ee_dvh = self.incoming.DealPickup(novConf['incoming'], PrivateData())
            n = self.outgoing.waitFor({'dealId':novConf['dealId'], 'newStateStr':'Pending'})

            # EE dispute
            self.incoming.DealDispute(ee_dvh, Dispute(Type='Novation', Message='foo'))

            # OR swml
            n = self.outgoing.waitFor({'dealId':novConf['dealId'], 'newStateStr':'Pending'})
            swml = Parse(self.outgoing.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, n['dvh']))
            p = "swml:swPrivateTradeEventReportingDetails/swml:"
            jfsaJuris = p+"swPartyReportingRegimeInformation[2]/swml:swJurisdiction"
            jfsaOblig = p+"swPartyReportingRegimeInformation[2]/swml:swObligatoryReporting"
            # check RP DF fields
            fieldsB = GetNode(swml, "//swml:swCounterPartyReportingFields[@href='partyB']")
            self.assertFalse(HasNode(fieldsB, jfsaJuris))
            self.assertFalse(HasNode(fieldsB, jfsaOblig))
            # check RP DF fields
            fieldsC = GetNode(swml, "//swml:swCounterPartyReportingFields[@href='partyC']")
            self.assertFalse(HasNode(fieldsC, jfsaJuris))
            self.assertFalse(HasNode(fieldsC, jfsaOblig))

    def testCEqCDFBackload(self):
        """ create a C=C backload, verify private data set by OR, EE and RP """
        self.outgoing.bic, self.incoming.bic = 'A1', 'B_CREP'
        self.remaining.bic, self.remaining2.bic = 'C_CREP', 'C2'
        self.setRCP(self.outgoing, self.remaining)
        self.DFINFO.swReportingRegimeInformation.swReportingCounterpartyReference = {'href': 'partyC'}

        with SetDFData(self):
            newUSI = self._generateUSI()
            novDetails = swNewNovatedTradeReportingDetails(DF_GetRegimeInfo(newUSI, True, 'partyB'))
            self.DFINFO.swNewNovatedTradeReportingDetails = novDetails

            self.outgoing.pd.swBrokerLocation = 'ABW'
            self.outgoing.pd.swSalesLocation = 'AFG'
            self.outgoing.pd.swTraderLocation = 'AGO'
            self.outgoing.pd.swDeskLocation = 'AIA'

            novData = self._CompleteCEqCDeal(self.OTC_INDEX_SWAPTION, submitOnly=True)
            oldDeal = novData['olddeal']
            newDeal = novData['newdeal']
            novConf = novData['confirmation']
            del self.DFINFO.swNewNovatedTradeReportingDetails

            swml = Parse(self.outgoing.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, novConf['outgoing']))
            for party in ('partyB', 'partyC'):
                self.assertEqual(GetValue(swml, ("//swml:swCounterPartyReportingFields[@href='%s']/"
                    "swml:swPrivateTradeEventReportingDetails/swml:swPartyReportingRegimeInformation/"
                    "swml:swReportingSpecification[1]/swml:swReportingInstruction") % party), 'Do Not Report')

            n = self.outgoing.waitFor({'dealId':oldDeal['dealId'], 'newStateStr':'Sent'})

            updXml = SinkUpdate(swPrivateData(swAdditionalField={'sequence':5, 'text':'value'}))
            self.outgoing.DealUpdate(n['dvh'], updXml)

            # no dealsinks before pickup...
            for session in [self.remaining, self.incoming]:
                dvh = session.DealGetVersionHandle(newDeal['dealId'], swig_pyapi.SWS_LATESTVERSION,
                                                   swig_pyapi.SWS_LATESTVERSION, swig_pyapi.SWS_MYSIDE)
                swml = Parse(session.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh))
                p = "//swml:swTradeEventReportingDetails/swml:swReportingRegimeInformation/swml:"
                self.assertEqual(GetValue(swml, p+"swUniqueTransactionId/swml:swTradeId"), newUSI)
                self.assertEqual(GetNode(swml, p+"swReportingCounterpartyReference").get("href"), 'partyA')

            # Novations cannot report RT (Done on Novation Execution), and are a PTE so only LifeCycle can change
            reportingNovation = swDFReporting(swReportLIFECYCLE="Yes if RCP")

            self.remaining.DealPickup(novConf['remaining'], PrivateData())
            n = self.remaining.waitFor({'dealId':newDeal['dealId'], 'newStateStr':'PickedUp'})
            # set some RP private DF data
            pd = swPrivateData(swCollateralized="Partially", swDFReporting=reportingNovation,
                               swBrokerLocation='BDI', swSalesLocation='BEL', swTraderLocation='BEN',
                               swDeskLocation='BFA')
            self.remaining.DealUpdate(n['dvh'], SinkUpdate(pd))

            n = self.incoming.waitFor({'dealId':novConf['dealId'], 'newState':swig_pyapi.SWDS_PendingDirectDealWithMe})
            dvh = self.incoming.DealPickup(n['dvh'], PrivateData())
            # set some EE private DF data
            pd = PrivateData(swBrokerLocation='CAF', swSalesLocation='CAN', swTraderLocation='CCK',
                             swDeskLocation='CHE')
            dvh = self.incoming.DealAffirm(dvh, '', pd, '')

            n = self.outgoing.waitFor({'dealId': novConf['dealId'],
                                       'newState':swig_pyapi.SWDS_IncomingRemainingAgreementPending})
            swml = Parse(self.outgoing.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, n['dvh']))
            # check OR DF fields
            self._checkLocations(GetNode(swml, "//swml:swPrivateData"), ['ABW', 'AFG','AGO','AIA'])
            # check RP DF fields
            fieldsC = GetNode(swml, "//swml:swCounterPartyReportingFields[@href='partyC']")
            fieldsB = GetNode(swml, "//swml:swCounterPartyReportingFields[@href='partyB']")
            p = "swml:swPrivateTradeEventReportingDetails/swml:"
            t = "swml:swTradeEventReportingDetails/swml:"
            instruction = p+"swPartyReportingRegimeInformation/swml:swReportingSpecification[1]/swml:swReportingInstruction"
            self.assertEqual(GetValue(fieldsC, instruction), 'Do Not Report')
            self._checkLocations(fieldsC, ['CAF', 'CAN','CCK','CHE'])
            # check EE DF fields
            self.assertEqual(GetValue(fieldsB, instruction), 'Do Not Report')
            collType = p+"swPartyTradeInformation/swml:swCollateralizationType"
            self.assertEqual(GetValue(fieldsB, collType), 'Partially')
            rcpRef = t+"swReportingRegimeInformation/swml:swReportingCounterpartyReference"
            remainingRef = GetNode(swml, "//fpml:novation/fpml:remainingParty").get("href")
            self.assertEqual(GetNode(fieldsB, rcpRef).get("href"), remainingRef)
            self._checkLocations(fieldsB, ['BDI', 'BEL','BEN','BFA'])

            self.outgoing.DealWithdraw(n['dvh'])

    def _setUSINamespaceClearing(self, swdml, new_usi_namespace, new_usi, mand_clearing):
        """ get the current swdml, put the new usi and namespace values into it and return new swdml """
        df_base = "//swml:swTradeEventReportingDetails/swml:swReportingRegimeInformation/"
        swdml = SetValue(swdml, df_base+"swml:swUniqueTransactionId/swml:swIssuer", new_usi_namespace)
        swdml = SetValue(swdml, df_base+"swml:swUniqueTransactionId/swml:swTradeId", new_usi)
        swdml = SetValue(swdml, df_base+"swml:swMandatoryClearingIndicator", mand_clearing)
        return swdml

    def _setDFReportingPrice(self, swdml, prices):
        key = { 'Reportable': '', 'Additional': 'Additional'}
        for which, price in prices.iteritems():
            if which in ['Reportable', 'Additional']:
                df_base = '//swml:swTradeEventReportingDetails/swml:sw%sPriceNotation' % key[which]
                swdml = SetValue(swdml, df_base, '')
                swdml = SetValue(swdml, df_base+'/swml:swUnit', price['unit'])
                swdml = SetValue(swdml, df_base+'/swml:swAmount', price['amount'])
        return swdml

    def _setDFMidMarketPrice(self, swdml, amount):
        bcd = swBusinessConductDetails(swMidMarketPrice(swUnit='BasisPoints', swAmount=amount))
        return ImportFragmentAfter(swdml, '//swml:swExtendedTradeDetails', bcd, namespace='swml')

    def _assertDFCptyValue(self, swml, party, key, expected):
        """ make sure that the value is set in the party section of the passed in swml """
        partyFields = GetNode(swml, "//swml:swCounterPartyReportingFields[@href='%s']" % party)
        # DF section and JF section should have the same values for shared fields
        value = GetValue(partyFields, "swml:swTradeEventReportingDetails/" + key, default=None)
        self.assertEqual(value, expected)

    def _testCEqCDFUpdate(self, ee_is_rcp, new_ee_values, new_rp_values):
        """ create a C=C backload, set the RCP, EE affirms with update to DF fields, RP affirms with update to DF fields, Both Release """
        self.outgoing.bic, self.incoming.bic = 'A1', 'B_CREP'
        self.remaining.bic, self.remaining2.bic = 'C_CREP', 'C2'
        self.setRCP(self.outgoing, self.remaining)
        rri = self.DFINFO.swReportingRegimeInformation
        rri.swReportingCounterpartyReference = {'href': 'party' + ('A' if ee_is_rcp else 'C')}

        # Offline Trade Credit detail trades are not reported
        with SetDFData(self, rt='Do Not Report', pfe=None):
            self.DFINFO.swNewNovatedTradeReportingDetails = swNewNovatedTradeReportingDetails(
                                DF_GetRegimeInfo(self._generateUSI(), True))
            rri = self.DFINFO.swNewNovatedTradeReportingDetails.swReportingRegimeInformation
            # test RP2 is used (this is a 4 way novation)
            rri.swReportingCounterpartyReference = {'href': 'party' + ('B' if ee_is_rcp else 'D')}

            def affirmWithSwdml(who, dvh, swdml):
                # EE/RP picks up and affirms with DF changes
                if who not in [self.incoming, self.remaining]: return swdml

                # and some shared data
                values = new_ee_values if who == self.incoming else new_rp_values
                swdml = self._setUSINamespaceClearing(swdml, values['USI Namespace'], values['USI'],
                                                      values['Clearing Indicator'])
                if 'Prices' in values:
                    swdml = self._setDFReportingPrice(swdml, values['Prices'])

                if who == self.incoming:
                    swdml = self._setDFMidMarketPrice(swdml,'4567.876')

                return swdml

            # OR submits the deal
            deal = self._CompleteCEqCDeal(self.OTC_INDEX_SWAPTION, affirmWithSwdml=affirmWithSwdml)
            del self.DFINFO.swNewNovatedTradeReportingDetails

            or_dvh = deal['confirmation']['outgoing']
            OR_swml = self.outgoing.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, or_dvh)
            self.assertEqual(GetValue(OR_swml, "//swml:swBusinessConductDetails/swml:swMidMarketPrice/swml:swAmount"), '4567.876000')
            # the final OR version
            return Parse(self.outgoing.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, or_dvh))

    @gen_curried_tests(ee_is_rcp=[False, True], no_prices=[False, True])
    def testCEqCDFUpdateEERP(self, ee_is_rcp, no_prices):
        """ create a C=C backload, RP2/EE is RCP, EE affirms, RP affirms with update to DF fields, Both Release """
        ee = {'namespace': "103EENEWEE",
              'usi': self._generateUSI()[:-3] + "EEE",
              'clearing': "false"} # ideally true, but LEs not configured for clearing
        ee['values'] = {'USI Namespace': ee['namespace'],
                        'USI': ee['usi'],
                        'Clearing Indicator': ee['clearing']}

        rp = {'namespace': "103RPNEWRP",
              'usi': self._generateUSI()[:-3]+ "RPP",
              'clearing': "false"}
        rp['values'] = {'USI Namespace': rp['namespace'],
                        'USI': rp['usi'],
                        'Clearing Indicator': rp['clearing']}

        if not no_prices:
            ee['values']['Prices'] = {'Reportable': {'unit': 'Price', 'amount': '10.000000'},
                                      'Additional': {'unit': 'Price', 'amount': '20.000000'}}
            rp['values']['Prices'] = {'Reportable': {'unit': 'Percentage', 'amount': '0.035000'},
                                      'Additional': {'unit': 'Percentage', 'amount': '0.045000'}}

        swml = self._testCEqCDFUpdate(ee_is_rcp, ee['values'], rp['values'])

        check = ee if ee_is_rcp else rp

        if no_prices:
            prices = {'Reportable': {'unit': 'Percentage',
                                     'amount': GetValue(swml, '//swml:fixedRate') + '000'}}
        else:
            prices = check['values']['Prices']

        # make sure we used the correct values for EE and RP
        for party in ["partyC", "partyB"]:
            rri = "swml:swReportingRegimeInformation/swml:"
            price = "swml:swPriceNotation/swml:"
            self._assertDFCptyValue(swml, party, rri+"swUniqueTransactionId/swml:swIssuer", check['namespace'])
            self._assertDFCptyValue(swml, party, rri+"swUniqueTransactionId/swml:swTradeId", check['usi'])
            self._assertDFCptyValue(swml, party, rri+"swMandatoryClearingIndicator", check['clearing'])
            self._assertDFCptyValue(swml, party, price+"swUnit", prices['Reportable']['unit'])
            self._assertDFCptyValue(swml, party, price+"swAmount", prices['Reportable']['amount'])
            addPrice = "swml:swAdditionalPriceNotation/swml:"
            if no_prices:
                self._assertDFCptyValue(swml, party, addPrice+"swUnit", None)
                self._assertDFCptyValue(swml, party, addPrice+"swAmount", None)
            else:
                self._assertDFCptyValue(swml, party, addPrice+"swUnit", prices['Additional']['unit'])
                self._assertDFCptyValue(swml, party, addPrice+"swAmount", prices['Additional']['amount'])

    def testCEqCDFUnilateralAttrsAndNoReports(self):
        """
        Check unilateral attributes are correctly set by uniamend in Offline Trade Credit detail trades.
        Also check that no reports are generated for these trades.
        """
        self.outgoing.bic, self.incoming.bic = 'A1', 'B_CREP'
        self.remaining.bic, self.remaining2.bic = 'C1', 'C2'
        self.setRCP(self.outgoing, self.remaining)

        with SetDFData(self):
            novDetails = swNewNovatedTradeReportingDetails(DF_GetRegimeInfo(self._generateUSI(), True, 'partyB'))
            self.DFINFO.swNewNovatedTradeReportingDetails = novDetails

            def afterPickup(who, dvh, **kwargs):
                # Don't set swExecutionVenueType again in further calls:
                del who.pd.swExecutionVenueType

                # Wait for new novated deal's pickup
                dealId, major, _, _ = who.DealGetIDVersionsAndSide(dvh)
                released = GetNovationDealInfo(self.outgoing, self.incoming, self.remaining, None,
                                               [(dealId, major)], {'olddeal': [], 'newdeal': []})
                ds_dvh = who.waitFor(
                    {'dealId': released['newdeal']['dealId'],
                     'contractState': 'New-Novated',
                     'newStateStr': 'PickedUp'})['dvh']

                # Uniamend
                return who.DealUpdate(ds_dvh, SinkUpdate(swPrivateData(swExecutionVenueType="SEF")))

            deal = self._CompleteCEqCDeal(self.OTC_INDEX_SWAPTION, afterPickup=afterPickup)
            del self.DFINFO.swNewNovatedTradeReportingDetails

            # Check the attribute has correct value in SWML
            OR_swml = Parse(self.outgoing.DealGetSWML(swig_pyapi.SWML_RECOMMENDED,
                                                      deal['confirmation']['outgoing']))
            path = ("//swml:swCounterPartyReportingFields[@href='%s']/swml:swPrivateTradeEventReportingDetails"
                    "/swml:swPartyTradeInformation/swml:swExecutionVenueType")
            for party in ('partyB', 'partyC'):
                self.assertEqual(GetValue(OR_swml, path % party), "SEF")

            # Check no reports were generated
            self.assertNoDFReports(self.outgoing, deal['olddeal']['dealId'])
            for session in [self.remaining, self.incoming]:
                self.assertNoDFReports(session, deal['newdeal']['dealId'])

    @gen_curried_tests(outLE=['A1', 'A_CREP'], inLE=['B1', 'B_CREP'])
    def testOTCS(self, outLE, inLE):
        """Check Offline Trade Credit Summary reports"""
        outgoing, incoming, remaining = self.outgoing, self.incoming_ai, self.remaining
        outgoing.bic, incoming.bic, remaining.bic = outLE, inLE, 'C1'
        notional = self._generateNotional()

        self.setRCP(outgoing, incoming)

        with SetDFData(self, every='Yes if RCP'):
            # PI submits:
            kwargs = self.extArgs({'override': lambda swdml: self._mungeNotional(swdml, notional)})
            deal = CompleteOTCSDeal(outgoing, incoming, self.remaining, self.OTCS_INDEX_INTERNAL, **kwargs)

            self.assertNoDFReports(outgoing, deal['dealId'])

            # AI submits:
            kwargs = self.extArgs({'override': lambda swdml: self._mungeFn(swdml, notional, True)})
            CompleteOTCSDeal(incoming, outgoing, self.remaining, self.OTCS_INDEX_INTERNAL, **kwargs)

        # in PrivateMatching, PI is always the surviving trade
        n = outgoing.waitFor({'dealId': deal['dealId'], 'newStateStr': 'Done'})
        outgoing.DealRelease(n['dvh'], PrivateData())

        # We only generate RT not PET and CONF for the block trade.
        expected =  ['NTR'] if incoming.reporting else []
        self.assertDFReportingState(incoming, n['dealId'], expected, 'RT')
        for rt in ('PET', 'CONF', 'STATE'):
            self.assertDFReportingState(incoming, n['dealId'], [], rt)
        # "[OR] might wish to report the trade directly but it will not be
        # reported on any of the MarkitSERV platforms":
        self.assertNoDFReports(self.outgoing, n['dealId'])

    def _OTCSUpdateWithdrawImpl(self, fn, expected, swdmlFn=None):
        outgoing, incoming, remaining = self.outgoing, self.incoming_ai, self.remaining
        outgoing.bic, incoming.bic, remaining.bic = 'A1', 'B_CREP', 'C1'
        self.setRCP(incoming, outgoing)

        with SetDFData(self):
            # AI submits a matching deal as RCP
            override = lambda swdml: self._mungeNotional(swdml, self._generateNotional())
            kwargs = self.extArgs({'override': override})
            deal_ai = CompleteOTCSDeal(incoming, outgoing, remaining, self.OTCS_INDEX_INTERNAL, **kwargs)

            if fn == incoming.MatchDelete:
                # Then withdraws it
                fn(deal_ai['sender'])
            else:
                # Or amends it
                swdml = Parse(incoming.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal_ai['sender']))
                swdml = self._mungeNotional(swdml, self._generateNotional())
                if swdmlFn is not None:
                    swdml = swdmlFn(swdml)
                # doesn't match when using self.incoming_ai.pd
                fn(deal_ai['sender'], swdml, PrivateData(), '')

            self.assertDFReportingState(incoming, deal_ai['dealId'], expected, 'RT')
            for rt in ('PET', 'CONF', 'STATE'):
                self.assertDFReportingState(incoming, deal_ai['dealId'], [], rt)

    def testOTCSWithdraw(self):
        """ Test that withdrawing a private matching deal cancels its RT report """
        self._OTCSUpdateWithdrawImpl(self.incoming_ai.MatchDelete, ['NTR', 'CTR'])

    def testOTCSMatchUpdate(self):
        """ Test that updating a private matching deals notional updates but does not cancel its RT report """
        self._OTCSUpdateWithdrawImpl(self.incoming_ai.MatchUpdate, ['NTR', 'NTR'])

    def testOTCSMatchUpdateUSI(self):
        """ Test that updating a private matching deal cancels its RT report """
        def updateUSI(swdml):
            return SetValues(swdml, '//swml:swUniqueTransactionId/swml:swTradeId', self._generateUSI())
        self._OTCSUpdateWithdrawImpl(self.incoming_ai.MatchUpdate, ['NTR', 'CTR', 'NTR'], updateUSI)

    def testOTCSNoReportsRCPOutgoing(self):
        """ Test that no reports are generated for Offline Trade Credit Summary if outgoing is the RCP"""
        outgoing, incoming, remaining = self.outgoing, self.incoming_ai, self.remaining
        outgoing.bic, incoming.bic, remaining.bic = 'A_CREP', 'B1', 'C1'
        self.setRCP(outgoing, incoming)

        with SetDFData(self):
            override = lambda swdml: self._mungeNotional(swdml, self._generateNotional())
            kwargs = self.extArgs({'override': override})
            deal = CompleteOTCSDeal(outgoing, incoming, remaining, self.OTCS_INDEX_INTERNAL, **kwargs)

        self.outgoing.DealWithdraw(deal['sender'])
        self.assertNoDFReports(outgoing, deal['dealId'])


if __name__ == "__main__":
    RunTestsIfEnabled()
