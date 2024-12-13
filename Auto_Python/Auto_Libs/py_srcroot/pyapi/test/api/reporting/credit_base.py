"""Utilities for testing credit reporting."""

from copy import deepcopy
from pyapi.deal import CompleteBackloadAndNovateDeal, CompleteOTCSDeal
from pyapi.swxml import ImportFragmentAfter, GetValue
from reporting_base import ReportingBase, DF, ESMA, JFSA, HKMA

class CreditReportingBase(ReportingBase):

    OTCS_INDEX_INTERNAL = '{{sample_trades/valid/swdml/4.9/Offline_Trade_Credit_Summary/NC_MW_008_Summary_OR_CDS-Index_Swaption_iTraxxEU_STS.xml.swdml.xml}}'
    OTC_INDEX_SWAPTION = '{{sample_trades/valid/swdml/4.9/Offline_Trade_Credit/NC_MW_008_Detail_OR_CDS-Index_Swaption_iTraxxEU_STS.xml.swdml.xml}}'
    CDS_INDEX = '{{sample_trades/valid/swdml/4.9/CDS_Index/CDSIndexTranche_iTraxx_Asia_ex-Japan_Series_Number_2_Version_1.xml.swdml.xml}}'

    def _CompleteCEqCDeal(self, path, **kwargs):
        """ create a C=C deal. set DF data unless noDF=True """
        # set up parties and directions
        outgoing, incoming, remaining = self.outgoing, self.incoming, self.remaining
        # 4-way novation for this specific file
        if path == self.OTC_INDEX_SWAPTION:
            newRemaining = self.remaining2
            newRemainingLE = self.remaining2.bic
        else:
            newRemaining = None
            newRemainingLE = None

        def override(swdml):
            # include the df data unless excluded
            if 'noDF' not in kwargs or kwargs['noDF'] != True:
                inf = deepcopy(self.DFINFO)
                inf.swReportingRegimeInformation.swUniqueTransactionId.swTradeId = self._generateUSI()
                swdml = ImportFragmentAfter(swdml, '//swml:swLongFormTrade', str(inf), namespace='swml')
            return swdml

        return CompleteBackloadAndNovateDeal(outgoing, incoming, remaining, path,
                newRemaining, newRemainingLE, override=override, **kwargs)

    def _checkLocations(self, node, locs):
        """ check the locations in the swml node match the locs array passed in [broker,sales,trader,desk] """
        # failures here are probably from C=C tests where 4-9.workflowfields.template.xml does not match 3-0.privatereportingdata.template.xml
        base = 'swml:swPrivateTradeEventReportingDetails/'
        # the reference objects - assuming fixed order.
        pti = base + "swml:swPartyTradeInformation/"
        self.assertEqual(GetValue(node, pti+"swml:swRelatedParty/swml:swRole"), "ExecutingBroker")
        self.assertEqual(GetValue(node, pti+"swml:swRelatedBusinessUnit[2]/swml:swRole"), "Trader")
        self.assertEqual(GetValue(node, pti+"swml:swRelatedPerson/swml:swPersonReference[@href='reportingTraderA']"), "")
        # the individual values
        pe = base + "swml:swPartyExtension/"
        self.assertEqual(GetValue(node, base+"swml:swAdditionalParty[@id='brokerA']/swml:swCountry"), locs[0])
        self.assertEqual(GetValue(node, pe+"swml:swBusinessUnit[@id='salesA']/swml:swCountry"), locs[1])
        self.assertEqual(GetValue(node, pe+"swml:swReferencedPerson[@id='reportingTraderA']/swml:swCountry"), locs[2])
        self.assertEqual(GetValue(node, pe+"swml:swReferencedPerson[@id='reportingTraderA']/swml:swBusinessUnitReference[@href='tradingDeskA']"), "")
        self.assertEqual(GetValue(node, pe+"swml:swBusinessUnit[@id='tradingDeskA']/swml:swCountry"), locs[3])

    def hackConfSWDML(self, who, dvh, swdml, venues=[ESMA, HKMA, JFSA, DF]):
        filtered = [v for v in venues if v != HKMA]
        return super(CreditReportingBase, self).hackConfSWDML(who, dvh, swdml, filtered)

