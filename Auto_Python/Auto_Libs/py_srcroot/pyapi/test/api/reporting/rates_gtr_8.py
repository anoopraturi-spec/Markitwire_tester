from rates_gtr import *

class TestRatesGTR_8(RatesReportingBase):

    community_id = 27
    users_config = {
        'participant_attributes': {'GTRReportable': 'T'},
        'permissions': ['Clear'],
        'reporting_les': True,
    }
    users = { 'sender'      : 'bankAdapi1',
              'receiver'    : 'bankBdapi1',
              'receiver2'   : 'bankBdapi2',
              'incoming'    : 'bankCdapi1',
              'clearer'     : 'clearinghouseAch1' }

    swdmlVersion = swig_pyapi.SWDML_4_2
    feeXml = payment(paymentDate(dateAdjustments(businessDayConvention='MODFOLLOWING'), unadjustedDate='2013-10-13'),
                     paymentAmount(currency='GBP', amount=1234),
                     payerPartyReference={'href':'partyA'},
                     receiverPartyReference={'href':'partyB'},
                     paymentType='Novation')

    @gen_curried_tests(path=nov_deals, case=cases[:len(cases)/2], isPartial=[True, False], is4way=[True, False])
    def testNovationWithClearing(self, path, case, isPartial, is4way):
        """Test full/partial/4way novation scenarios for all LE combinations.
           Additionally, test clearing/declearing the old and new trades post novation."""
        self.doNovationWithClearing(path, case, isPartial, is4way)

    fee_cases = make_test_cases(
        fields=[ 'IncomingLE', 'OutgoingLE', 'Valid' ],
        cases=[ ('C_REP',      'A1',         True),   # Incoming uses an alternate LE on the fee
                ('C1',         'A_REP',      False)]) # Outgoing canot have an alternate fee LE

    @gen_curried_tests(case=fee_cases)
    def testNovationFeeLE(self, case):
        """Test 3 way novations where the Fee LE differs from the old/new deal (MWDEV-35848)"""
        isValid = case[2]
        if isValid:
            print 'FIXME: MWDEV-35848: No extract support yet, skipping'
            return
        path = nov_deals[0]
        self.sender.bic, self.receiver.bic, self.incoming.bic = 'A1', 'B1', 'C1'
        outgoing, remaining = self.sender, self.receiver
        self.setNovRCP(outgoing, remaining)

        # Complete the full/partial novation between the LEs
        with SetDFData(self, every='Yes if RCP'):
            initialDeal = CompleteDirectDeal(outgoing, self.receiver, path, **self.fnArgs())

            self.setIncomingRCP(self.sender, self.receiver, self.incoming, None)

        with SetDFData(self, rt='Do Not Report', pet='Yes if RCP', conf='Yes if RCP', lifecycle='Yes if RCP', fee='Yes if RCP'):
            feeLEs = ['ONBBKLE'+case[0], 'ONBBKLE'+case[1]]
            for who, le in ((outgoing, feeLEs[1]), (self.incoming, feeLEs[0])):
                # Hack in whether the alternate fee LE is reportable
                if le.endswith('REP'):
                    who.reportingFee = True
                    who.pd.swFeeDFReporting = swFeeDFReporting(swReportRT='Yes if RCP')
            self.hackNovPD(outgoing, self.incoming, self.receiver)
            args = self.fnArgsNov(outgoing, addFee=True, feeXml = self.feeXml, feeLEs = feeLEs, feeRCPParty='partyD')
            with AssertAPIErrorIf(not isValid, swig_pyapi.SWERR_InvalidDeal):
                novData = CompleteNovationDeal(outgoing, self.incoming, self.receiver, (initialDeal['sender'], path), **args)
            if not isValid:
                return
            for who in (outgoing, remaining, self.incoming):
                who.pd = who.oldpd

            feeUSI = self.dfinfo.swNovationFeeTradeReportingDetails.swReportingRegimeInformation.swUniqueTransactionId

            # Check the Fee reports
            # In DF, we expect RT NEW NOVATIONFEE for the fee
            for who, le in ((outgoing, feeLEs[1]), (self.incoming, feeLEs[0])):
                for rt in ('PET', 'CONF','STATE'):
                    self.assertDFReportingState(who, novData['confirmation']['dealId'],[], rt, facets=['NovFee'])
                expected = ['NNF'] if le.endswith('REP') else []
                self.assertDFReportingState(who, novData['confirmation']['dealId'], expected, 'RT', facets=['NovFee'])

if __name__ == "__main__":
    RunTestsIfEnabled()

