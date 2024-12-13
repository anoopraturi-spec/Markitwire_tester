from pyapi.util import PyAPITestCase, PyAPITestProgram
from pyapi.swxml import *
import swig_pyapi

import time

from credit_matching_base import DealData

def overrideNotional(xml, notionalValue):
    xml = Parse(xml)
    product_type = GetValue(xml, 'swProductType')
    if product_type == 'SingleCurrencyInterestRateSwap':
        xpath = '//fpml:swapStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:initialValue'
    elif product_type == 'Offline Trade Credit Summary':
        xpath = '//fpml:trade/fpml:creditDefaultSwap/fpml:protectionTerms/fpml:calculationAmount/fpml:amount'
    else:
        raise ValueError('Unhandled product type: %s' % product_type)
    xml = SetValues(xml, xpath, notionalValue)
    return xml

class TestMatching(PyAPITestCase):

    community_id = 125
    users_config = {
        'ai_users': ['ee_session'],
        'permissions': ['ViewNonPickedUpTrades']
    }
    users = {'or_session': 'bankAdapi1',
             'ee_session': 'bankBdapi1',
             'ee_session_pi': 'bankBdapi2',
             'rp_session': 'bankCdapi1'}

    def _randomiseNotional(self):
        # Randomise the notional to avoid false matches
        agreedNotional = str(int(time.strftime('%Y%j%H%M%S')) - 2010000000000) + '.' + str(int(time.time() * 100) % 100)
        self.internalSummary = overrideNotional(self.internalSummary, agreedNotional)
        self.externalSummary = overrideNotional(self.externalSummary, agreedNotional)

    def setUp(self):
        super(TestMatching, self).setUp()

        swdml = self.parseSrcFile('sample_trades/valid/swdml/4.9/Offline_Trade_Credit_Summary/NC_MW_004_Summary_OR_CDS-Single-Name.xml.swdml.xml')
        self.internalSummary = ReaddressDirectDeal(swdml, self.or_session, self.ee_session, self.rp_session)

        swdml = self.parseSrcFile('sample_trades/valid/swdml/4.9/Offline_Trade_Credit_Summary/NC_MW_004_Summary_EE_CDS-Single-Name.xml.swdml.xml')
        self.externalSummary = ReaddressDirectDeal(swdml, self.ee_session, self.or_session, self.rp_session)

        self._randomiseNotional()

    def setSomething(self, field, val1, val2):
        SetValue(self.internalSummary, DealData.field_xpaths[field], val1)
        SetValue(self.externalSummary, DealData.field_xpaths[field], val2)

    def setRedIDs(self, red1, red2):
        self.setSomething('red6', red1, red2)

    def setISINs(self, isin1, isin2):
        self.setSomething('isin', isin1, isin2)

    def setEntityNames(self, name1, name2):
        self.setSomething('re_name', name1, name2)

    def setTradeDates(self, date1, date2):
        self.setSomething('tradeDate', date1, date2)

    def setDocumentType(self, doctype1, doctype2):
        SetValue(self.internalSummary, "//fpml:contractualMatrix/fpml:matrixTerm", doctype1)
        SetValue(self.externalSummary, "//fpml:contractualMatrix/fpml:matrixTerm", doctype2)

    def _testMatches(self, IRS=False):
        dvh = self.or_session.SubmitNewDirectDeal(self.internalSummary, PrivateData(), self.ee_session.getRecipientXml('partyB'), '')
        internalSummaryId, majorVersion, privateVersion, side = self.or_session.DealGetIDVersionsAndSide(dvh)
        dvh = self.ee_session.SubmitNewMatchDeal(self.externalSummary, PrivateData(), self.or_session.getRecipientXml('partyA'), '')
        externalSummaryId, majorVersion, privateVersion, side = self.ee_session.DealGetIDVersionsAndSide(dvh)

        # The matchers deal should be withdrawn by a match with the OR's deal
        n = self.ee_session.waitFor({'swReplacedByTradeId':internalSummaryId, 'newStateStr':'WithdrawnByMatch'})
        self.assertEqual(n['dealId'], externalSummaryId)

        self.assertAPIError(self.ee_session_pi.SubmitMatchCancellation, (n['dvh'], '', PrivateData(), self.ee_session_pi, ''), swig_pyapi.SWERR_WrongUserType)

        # release to enable amending
        dvh = self.or_session.waitFor({'dealId':internalSummaryId, 'newState':swig_pyapi.SWDS_AffirmedDeal})['dvh']
        dvh = self.or_session.DealRelease(dvh, PrivateData())

        if not IRS:
            error = swig_pyapi.SWERR_ActionUnavailable
            self.assertAPIError(self.or_session.SubmitAmendment, (dvh, self.internalSummary, PrivateData(), self.ee_session, ""), error)
            dvh = self.ee_session.waitFor({'dealId': internalSummaryId, 'newStateStr':'Released'})['dvh']
            self.assertAPIError(self.ee_session.SubmitMatchAmendment, (dvh, self.internalSummary, PrivateData(), self.or_session, ""), error)
            return

        # Generate some 4-2 IRS TradeXML to trigger trade-xml-not-match validation
        shortXml = self.readSrcFile('sample_trades/valid/sf_swdml/4.2/Irs/sfBug26997.xml.swdml.xml')
        cols='Version,ShortFormInput,ProductType,ProductSubType,RecordType,Action,Book,ParticipantName,Users,Groups,MessageText,InternalTradeId,TradeId,AllocDirectionReversed,AllocBuyer,AllocSeller,AllocAmount,AllocIndependentAmount,AllocAddpayment1,AllocAddPayAmount1,AllocAddPayDirectionReversed1,AllocAddpayment2,AllocAddPayAmount2,AllocAddPayDirectionReversed2,AllocInternalTradeId,AllocSalesCredit,ParticipantSupplement,PartyAId,PartyBId,DirectionA,TradeDate,StartDateTenor,EndDateTenor,StartDateDay,Tenor,StartDate,FirstFixedPeriodStartDate,FirstFloatPeriodStartDate,FirstFloatPeriodStartDate_2,EndDate,FixedPaymentFreq,FloatPaymentFreq,FloatPaymentFreq_2,FloatRollFreq,FloatRollFreq_2,RollsType,RollDay,MonthEndRolls,FixedRate,Currency,Notional,FixedDayBasis,FloatDayBasis,FloatDayBasis_2,FixedConvention,FixedCalcPeriodDatesConvention,FixedTerminationDateConvention,FloatConvention,FloatCalcPeriodDatesConvention,FloatTerminationDateConvention,FloatConvention_2,FloatTerminationDateConvention_2,FloatingRateIndex,FloatingRateIndex_2,InflationLag,IndexSource,InterpolationMethod,InitialIndexLevel,RelatedBond,IndexTenor1,IndexTenor1_2,LinearInterpolation,LinearInterpolation_2,IndexTenor2,IndexTenor2_2,SpreadOverIndex,SpreadOverIndex_2,FirstFixingRate,FirstFixingRate_2,FixingDaysOffset,FixingDaysOffset_2,FixingHolidayCentres,FixingHolidayCentres_2,ResetInArrears,ResetInArrears_2,FirstFixingDifferent,FirstFixingDifferent_2,FirstFixingDaysOffset,FirstFixingDaysOffset_2,FirstFixingHolidayCentres,FirstFixingHolidayCentres_2,PaymentHolidayCentres,PaymentHolidayCentres_2,PaymentLag,PaymentLag_2,RollHolidayCentres,RollHolidayCentres_2,AdjustFixedStartDate,AdjustFloatStartDate,AdjustFloatStartDate_2,AdjustFixedRollEnd,AdjustFixedFinalRollEnd,AdjustFloatFinalRollEnd,AdjustFinalRollEnd_2,CompoundingMethod,CompoundingMethod_2,AveragingMethod,AveragingMethod_2,FloatingRateMultiplier,FloatingRateMultiplier_2,DesignatedMaturity,DesignatedMaturity_2,ResetFreq,ResetFreq_2,WeeklyRollConvention,WeeklyRollConvention_2,RateCutOffDays,RateCutOffDays_2,CalculationPeriodDays,FraDiscounting,HasBreak,BreakFromSwap,BreakOverride,BreakCalculationMethod,BreakFirstDateTenor,BreakFrequency,BreakOptionA,BreakDate,BreakExpirationDate,BreakEarliestTime,BreakCalcAgentA,BreakExpiryTime,BreakLocation,BreakHolidayCentre,BreakSettlement,BreakValuationDate,BreakValuationTime,BreakSource,BreakReferenceBanks,BreakQuotation,ExchangeUnderlying,SwapSpread,BondId1,BondName1,BondAmount1,BondPrice1,BondId2,BondName2,BondAmount2,BondPrice2,StubAt,FixedStub,FloatStub,FloatStub_2,MasterAgreement,ManualConfirm,ExclFromClearing,NonStdSettlInst,AddPayDirectionA,AddPayReason,AddPayCurrency,AddPayAmount,AddPayDate,AddPayConvention,AddPayHolidays,OptionStyle,OptionType,OptionExpirationDate,OptionExpirationDateConvention,OptionHolidayCenters,OptionEarliestTime,OptionExpiryTime,OptionLocation,OptionCalcAgent,OptionAutomaticExercise,OptionThreshold,ManualExercise,OptionWrittenExerciseConf,PremiumAmount,PremiumCurrency,PremiumPaymentDate,PremiumHolidayCentres,Strike,OptionSettlement,OptionCashSettlementValuationTime,OptionCashSettlementValuationDate,OptionCashSettlementPaymentDate,OptionCashSettlementMethod,OptionCashSettlementQuotationRate,OptionCashSettlementRateSource,OptionCashSettlementReferenceBanks,SettlementRate,CreateAffirmReleaseSwap,SwapBook,Straddle,ContractualDefinitions,SettlementCurrency,ReferenceCurrency,SettlementRateOption,FxFixingPeriod,FxFixingDayConvention,FxFixingCentres,CalcAgentA,'
        data=',false,Single Currency Interest Rate Swap,,Trade,New,Book1,METRO,jonemetro1,,Test Message,jon_1,,,,,,,,,,,,,,,,SWEULE,METRO123,Buy,01-May-2007,,,,120M,05-Jul-2007,,,,05-Jul-2017,6M,6M,,6M,,Standard,5,false,0.1,EUR,10000000.0,ACT/365.FIXED,ACT/365.FIXED,,MODF,,MODF,MODF,,MODF,,,GBP-LIBOR-BBA,,,,,,,,,,,,,0,,,,0,,GBLO,,false,,false,,,,,,GBLO,,0,,GBLO,,false,false,,true,true,true,,N,,,,,,,,,,,,,,,,false,,false,Standard,,,,,,,,,,,,,,,,,,,,,,,,,,,Start,Short,Short,,ISDA,false,false,false,,,,,,,,European,Payers,05-Jul-2007,FOLL,GBLO,9am,11am,GBLO,Seller,true,0.0,,false,10000.0,GBP,06-Jul-2007,,0.1,Cash,11am,0,0,Par Yield Curve - Unadjusted,Mid,ISDA Source,Agreed on exercise,,,,,ISDA2006,,,,,,,,'
        tradeXml = self.or_session.CSVToXML(swig_pyapi.SW_XMLTYPE_TRADE_XML, '', swig_pyapi.SW_CSV_FAMILY_MATCH, cols, data)
        # it needs to be other than match to fail
        tradeXml = tradeXml.replace('<SWDMLVersion>Match</SWDMLVersion>',
                                    '<SWDMLVersion>4-2</SWDMLVersion>')

        long_form_required_cases = (shortXml,  # short form, not trade xml -> not allowed
                                    tradeXml,) # trade xml, not match -> not allowed
        dvh = self.ee_session.waitFor({'dealId': internalSummaryId, 'newStateStr': 'Released'})['dvh']
        for deal in long_form_required_cases:
            self.assertAPIError(self.ee_session.SubmitMatchAmendment, (dvh, deal, PrivateData(), self.or_session, ""), swig_pyapi.SWERR_InvalidXML)


    def _testTransferAffirm(self):
        dvh = self.or_session.SubmitNewDirectDeal(self.internalSummary, PrivateData(), self.ee_session.getRecipientXml('partyB'), '')
        internalSummaryId, majorVersion, privateVersion, side = self.or_session.DealGetIDVersionsAndSide(dvh)
        dvh = self.ee_session_pi.DealGetVersionHandle(internalSummaryId, -1, -1, -1)
        dvh = self.ee_session_pi.DealTransferAffirm(dvh)
        externalSummaryId, majorVersion, privateVersion, side = self.ee_session.DealGetIDVersionsAndSide(dvh)
        n = self.ee_session.waitFor({'dealId': externalSummaryId, 'newStateStr':'Done'}, timeout=10)

    def testMatchesBydefault(self):
        self._testMatches()
        self._testTransferAffirm()

    def testBug37974(self):
        self.setRedIDs('123456789', '123456789')
        self.setISINs('isin A', 'isin B')
        self.setEntityNames('entity name A', 'entity name B')

        self._testMatches()

    def testBug39449(self):
        self.setTradeDates('2001-01-01', '2001-01-02')

        self._testMatches()

    def testMWDEV30095(self):
        # test at least that the master agreement date is now ignored for matching
        self.setSomething('master_agreement_date', '2006-03-01', '2006-03-02')
        self._testMatches()

    def testMWDEV31535(self):
        # test that the MDTT is ignored for matching if one side is blank
        self.setDocumentType("", "StandardNorthAmericanCorporate")
        self._testMatches()
        self.setDocumentType("StandardNorthAmericanCorporate", "")
        self._testMatches()

    def testIRS(self):
        contents = self.readSrcFile('sample_trades/valid/swdml/4.2/SingleCurrencyInterestRateSwap/o_IRS_EUR_2000_ISDA.xml.swdml.xml')
        self.internalSummary = ReaddressDirectDeal(contents, self.or_session, self.ee_session, self.rp_session)
        self.externalSummary = ReaddressDirectDeal(contents, self.ee_session, self.or_session, self.rp_session)
        self.externalSummary = ReverseDealReceiverPayer(self.externalSummary)
        self._randomiseNotional()
        self._testMatches(True)

if __name__ == "__main__":
    PyAPITestProgram()
