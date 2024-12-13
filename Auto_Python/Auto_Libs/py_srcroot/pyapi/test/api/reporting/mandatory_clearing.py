import swig_pyapi
from pyapi.swxml import (GetValue, CreateTradeXml, ImportFragmentUnder, ImportFragmentBefore,
    SetValue, RemoveNode, GetNodes, HasNode, SetValues, PrivateData, NodeDoesNotExist,
    SampleTradeInfo)
from pyapi.util import *
from pyapi.mwxml.swMandatoryClearing import *
from pyapi.mwxml.mwinitialPayment import *
from reporting_base import ReportingBase, DF, ESMA, JFSA, HKMA


irs_path = '{{sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_IRS_EUR_EURIBOR_Mandatory_Clearable.xml.swdml.xml}}'
cds_path = '{{sample_trades/valid/swdml/4.9/CDS_Index/CDSIndex_CDX.NA.IG.10_7Y.xml.swdml.xml}}'

print 'warning - Mandatory clearing - CDS disabled pending mock CH setup'
# paths = [irs_path, cds_path]
paths = [irs_path]

xpath_MandatoryClearing = '//swml:swMandatoryClearing[swml:swJurisdiction="DoddFrank"]'
xpath_MandatoryClearingIndicator = xpath_MandatoryClearing + '/swml:swMandatoryClearingIndicator'
xpath_MandatoryClearing_RRI = '//swml:swTradeEventReportingDetails/swml:swReportingRegimeInformation[swml:swJurisdiction="DoddFrank"]/swml:swMandatoryClearingIndicator'
xpath_MandatoryClearing_Novation_RRI = '//swml:swNovationFeeTradeReportingDetails/swml:swReportingRegimeInformation[swml:swJurisdiction="DoddFrank"]/swml:swMandatoryClearingIndicator'
xpath_PartyExemptionFlag = xpath_MandatoryClearing + '/swml:swPartyExemption[swml:swPartyReference/@href="%s"]/swml:swExemption'
xpath_Notional = '//fpml:swapStream//fpml:notionalSchedule//fpml:initialValue|//fpml:creditDefaultSwap//fpml:protectionTerms//fpml:amount'

class MandatoryClearingBase(ReportingBase):

    @property
    def swdmlVersion(self):
        if self.path == cds_path:
            return swig_pyapi.SWDML_4_9
        else:
            return swig_pyapi.SWDML_4_2

    def override(self, manualFlag=None, tradeDate=None, manualConfirm=None):
        if tradeDate is None:
            tradeDate = '2013-03-11'
        def inner(swdml):
            fields = {'tradeDate': tradeDate}
            if HasNode(swdml, 'novation'):
                fields['novationDate'] = fields['novationTradeDate'] = tradeDate
            swdml = CreateTradeXml(swdml, fields)
            if HasNode(swdml, '//swml:expirationDate'):
                # not supported with custom trade date
                self.assertEqual(tradeDate, '2013-03-11')

                # expiration date must not be less than trade date
                xpath = '//swml:expirationDate/swml:adjustableDate/swml:unadjustedDate'
                swdml = SetValue(swdml, xpath, '2013-03-13')

                # start date must not be less than expiration date
                xpath = '//swml:calculationPeriodDates/swml:effectiveDate/swml:unadjustedDate'
                swdml = SetValues(swdml, xpath, '2013-03-15')

                # termination date must be greater than start date
                xpath = '//swml:calculationPeriodDates/swml:terminationDate/swml:unadjustedDate'
                swdml = SetValues(swdml, xpath, '2018-03-15')

            if manualFlag is not None:
                swdml = self.setManualFlag(swdml, manualFlag)
            if manualConfirm is not None:
                swdml = SetValue(swdml, 'swManualConfirmationRequired', 'true' if manualConfirm else 'false')
            return swdml
        return inner

    def setManualFlag(self, swdml, value, parent='swTradeHeader'):
        if value is None:
            for xpath in [xpath_MandatoryClearing,
                          xpath_MandatoryClearing_RRI,
                          xpath_MandatoryClearing_Novation_RRI]:
                swdml = RemoveNode(swdml, xpath)
            return swdml

        value = str(value).lower()
        try:
            swdml = SetValue(swdml, xpath_MandatoryClearingIndicator, value)
        except NodeDoesNotExist:
            # MC flag can be missing if this is done on submission
            mcInfo = swMandatoryClearing(swJurisdiction='DoddFrank', swSupervisoryBodyCategory='BroadBased',
                                         swMandatoryClearingIndicator=value)
            swdml = ImportFragmentUnder(swdml, parent, mcInfo, 'swml')
        # needs to be set in ReportingRegimeInformation as well if it's present:
        for xpath in [xpath_MandatoryClearing_RRI, xpath_MandatoryClearing_Novation_RRI]:
            if HasNode(swdml, xpath):
                swdml = SetValue(swdml, xpath, value)
        return swdml

    def addPartyExemptionFlag(self, swdml, party, value, parent='swTradeHeader'):
        value = str(value).lower()
        if not HasNode(swdml, xpath_MandatoryClearing):
            # MC node can be missing if this is done on submission
            mcInfo = swMandatoryClearing(swJurisdiction='DoddFrank', swSupervisoryBodyCategory='BroadBased')
            swdml = ImportFragmentUnder(swdml, parent, mcInfo, 'swml')

        node = swPartyExemption(swPartyReference={'href': party}, swExemption=value)
        swdml = ImportFragmentUnder(swdml, xpath_MandatoryClearing, node, 'swml')

        return swdml

    def setEligible(self, swdml, isEligible):
        if self.path == irs_path:
            value = 'EUR-EURIBOR-Reuters' if isEligible else 'EUR-LIBOR-BBA'
            swdml = SetValue(swdml, 'floatingRateIndex', value)
        else:
            if isEligible:
                if not HasNode(swdml, 'initialPayment'):
                    initialPayment = MakeInitialPayment(1000000, 'USD', '2013-04-03', '2013-04-03')
                    swdml = ImportFragmentBefore(swdml, 'periodicPayment', initialPayment, namespace='fpml')
            else:
                swdml = RemoveNode(swdml, 'initialPayment')
        return swdml

    def assertMandatoryClearing(self, who, other, dvh, expected=None, exemptWho=False, exemptOther=False):
        msg = 'actual: %s, expected: %s'
        if expected is None:
            expected = all('_MC' in session.bic for session in [who, other])
            msg += ' (derived)'
        msg += '\nwho:   %s\nother: %s'
        expected = str(bool(expected)).lower()
        swdml = who.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, dvh)
        actual = GetValue(swdml, xpath_MandatoryClearingIndicator)
        self.assertEqual(actual, expected, msg % (actual, expected, who, other))
        if other:
            inf = SampleTradeInfo(swdml)
            partyA = inf.getPartyHrefByBIC(who.bic)
            partyB = inf.getPartyHrefByBIC(other.bic)

            self.assertEqual(GetValue(swdml, xpath_PartyExemptionFlag % partyA), str(exemptWho).lower())
            self.assertEqual(GetValue(swdml, xpath_PartyExemptionFlag % partyB), str(exemptOther).lower())
        return swdml

    def hackConfSWDML(self, who, dvh, swdml, venues=[ESMA, HKMA, JFSA, DF]):
        filtered = [v for v in venues if v != HKMA]
        return super(MandatoryClearingBase, self).hackConfSWDML(who, dvh, swdml, filtered)

