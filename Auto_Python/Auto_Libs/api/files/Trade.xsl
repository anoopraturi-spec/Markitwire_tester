<?xml version="1.0"?>
<xsl:stylesheet xmlns:xsl="http://www.w3.org/1999/XSL/Transform" xmlns:lcl="http://www.markitserv.com/detail/SWDMLTrade.xsl" version="1.0" exclude-result-prefixes="lcl">
  <!--
This file was generated from Trade.xsd using the
stylesheet tools/xsl/xsd2xsl.xsl. It should be regenerated whenever
the XSD changes.

Usage:

In the extract stylesheet:

    <xsl:import href="Trade.xsl"/>
    <xsl:template match="/">
        <xsl:call-template name="Trade">
            <xsl:with-param name="..."/>
        </xsl:call-template>
    </xsl:template>

   Defintions for trade XML element content...
-->
  <xsl:template name="lcl:Trade">
    <xsl:param name="SWBMLVersion" select="/.."/>
    <xsl:param name="BrokerSubmitted" select="/.."/>
    <xsl:param name="BrokerTradeId" select="/.."/>
    <xsl:param name="TotalLegs" select="/.."/>
    <xsl:param name="BrokerLegId" select="/.."/>
    <xsl:param name="StrategyType" select="/.."/>
    <xsl:param name="StrategyComment" select="/.."/>
    <xsl:param name="BrokerTradeVersionId" select="/.."/>
    <xsl:param name="LinkedTradeId" select="/.."/>
    <xsl:param name="TradeSource" select="/.."/>
    <xsl:param name="MessageText" select="/.."/>
    <xsl:param name="AllocatedTrade" select="/.."/>
    <xsl:param name="Allocation" select="/.."/>
    <xsl:param name="EmptyBlockTrade" select="/.."/>
    <xsl:param name="PrimeBrokerTrade" select="/.."/>
    <xsl:param name="ReversePrimeBrokerLegalEntities" select="/.."/>
    <xsl:param name="Recipient">
      <xsl:call-template name="lcl:Trade.Recipient"/>
    </xsl:param>
    <xsl:param name="PartyAId">
      <xsl:call-template name="lcl:Trade.PartyAId"/>
    </xsl:param>
    <xsl:param name="PartyAName" select="/.."/>
    <xsl:param name="PartyBId">
      <xsl:call-template name="lcl:Trade.PartyBId"/>
    </xsl:param>
    <xsl:param name="PartyBName" select="/.."/>
    <xsl:param name="PartyCId">
      <xsl:call-template name="lcl:Trade.PartyCId"/>
    </xsl:param>
    <xsl:param name="PartyCName" select="/.."/>
    <xsl:param name="PartyDId">
      <xsl:call-template name="lcl:Trade.PartyDId"/>
    </xsl:param>
    <xsl:param name="PartyDName" select="/.."/>
    <xsl:param name="PartyGId">
      <xsl:call-template name="lcl:Trade.PartyGId"/>
    </xsl:param>
    <xsl:param name="PartyGName" select="/.."/>
    <xsl:param name="NominalTerm" select="/.."/>
    <xsl:param name="FixedRatePayer" select="/.."/>
    <xsl:param name="FloatingRatePayer" select="/.."/>
    <xsl:param name="OptionBuyer" select="/.."/>
    <xsl:param name="TradeDate" select="/.."/>
    <xsl:param name="StartDate" select="/.."/>
    <xsl:param name="EndDate" select="/.."/>
    <xsl:param name="FixedPaymentFreq" select="/.."/>
    <xsl:param name="FloatPaymentFreq" select="/.."/>
    <xsl:param name="FloatPaymentFreq_2" select="/.."/>
    <xsl:param name="FloatRollFreq" select="/.."/>
    <xsl:param name="FloatRollFreq_2" select="/.."/>
    <xsl:param name="RollsType" select="/.."/>
    <xsl:param name="RollsMethod" select="/.."/>
    <xsl:param name="RollDay" select="/.."/>
    <xsl:param name="MonthEndRolls" select="/.."/>
    <xsl:param name="FirstPeriodStartDate" select="/.."/>
    <xsl:param name="FirstPaymentDate" select="/.."/>
    <xsl:param name="LastRegularPaymentDate" select="/.."/>
    <xsl:param name="FixedRate" select="/.."/>
    <xsl:param name="initialPoints" select="/.."/>
    <xsl:param name="quotationStyle" select="/.."/>
    <xsl:param name="RecoveryRate" select="/.."/>
    <xsl:param name="FixedSettlement" select="/.."/>
    <xsl:param name="Strike" select="/.."/>
    <xsl:param name="StrikePercentage" select="/.."/>
    <xsl:param name="StrikeDate" select="/.."/>
    <xsl:param name="Currency" select="/.."/>
    <xsl:param name="Currency_2" select="/.."/>
    <xsl:param name="Notional" select="/.."/>
    <xsl:param name="Notional_2" select="/.."/>
    <xsl:param name="InitialNotional" select="/.."/>
    <xsl:param name="FixedAmount" select="/.."/>
    <xsl:param name="FixedAmountCurrency" select="/.."/>
    <xsl:param name="FixedDayBasis" select="/.."/>
    <xsl:param name="FloatDayBasis" select="/.."/>
    <xsl:param name="FloatDayBasis_2" select="/.."/>
    <xsl:param name="FixedConvention" select="/.."/>
    <xsl:param name="FixedCalcPeriodDatesConvention" select="/.."/>
    <xsl:param name="FixedTerminationDateConvention" select="/.."/>
    <xsl:param name="FloatConvention" select="/.."/>
    <xsl:param name="FloatCalcPeriodDatesConvention" select="/.."/>
    <xsl:param name="FloatTerminationDateConvention" select="/.."/>
    <xsl:param name="FloatConvention_2" select="/.."/>
    <xsl:param name="FloatTerminationDateConvention_2" select="/.."/>
    <xsl:param name="FloatingRateIndex" select="/.."/>
    <xsl:param name="FloatingRateIndex_2" select="/.."/>
    <xsl:param name="InflationLag" select="/.."/>
    <xsl:param name="IndexSource" select="/.."/>
    <xsl:param name="InterpolationMethod" select="/.."/>
    <xsl:param name="InitialIndexLevel" select="/.."/>
    <xsl:param name="RelatedBond" select="/.."/>
    <xsl:param name="IndexTenor1" select="/.."/>
    <xsl:param name="IndexTenor1_2" select="/.."/>
    <xsl:param name="LinearInterpolation" select="/.."/>
    <xsl:param name="LinearInterpolation_2" select="/.."/>
    <xsl:param name="NoStubLinearInterpolation" select="/.."/>
    <xsl:param name="NoStubLinearInterpolation2" select="/.."/>
    <xsl:param name="IndexTenor2" select="/.."/>
    <xsl:param name="IndexTenor2_2" select="/.."/>
    <xsl:param name="InitialInterpolationIndex" select="/.."/>
    <xsl:param name="InitialInterpolationIndex_2" select="/.."/>
    <xsl:param name="SpreadOverIndex" select="/.."/>
    <xsl:param name="SpreadOverIndex_2" select="/.."/>
    <xsl:param name="FirstFixingRate" select="/.."/>
    <xsl:param name="FirstFixingRate_2" select="/.."/>
    <xsl:param name="FixingDaysOffset" select="/.."/>
    <xsl:param name="FixingDaysOffset_2" select="/.."/>
    <xsl:param name="FixingHolidayCentres" select="/.."/>
    <xsl:param name="FixingHolidayCentres_2" select="/.."/>
    <xsl:param name="ResetInArrears" select="/.."/>
    <xsl:param name="ResetInArrears_2" select="/.."/>
    <xsl:param name="FirstFixingDifferent" select="/.."/>
    <xsl:param name="FirstFixingDifferent_2" select="/.."/>
    <xsl:param name="FirstFixingDaysOffset" select="/.."/>
    <xsl:param name="FirstFixingDaysOffset_2" select="/.."/>
    <xsl:param name="FirstFixingHolidayCentres" select="/.."/>
    <xsl:param name="FirstFixingHolidayCentres_2" select="/.."/>
    <xsl:param name="PaymentHolidayCentres" select="/.."/>
    <xsl:param name="PaymentHolidayCentres_2" select="/.."/>
    <xsl:param name="PaymentLag" select="/.."/>
    <xsl:param name="PaymentLag_2" select="/.."/>
    <xsl:param name="RollHolidayCentres" select="/.."/>
    <xsl:param name="RollHolidayCentres_2" select="/.."/>
    <xsl:param name="AdjustFixedStartDate" select="/.."/>
    <xsl:param name="AdjustFloatStartDate" select="/.."/>
    <xsl:param name="AdjustFloatStartDate_2" select="/.."/>
    <xsl:param name="AdjustRollEnd" select="/.."/>
    <xsl:param name="AdjustFloatRollEnd" select="/.."/>
    <xsl:param name="AdjustFloatRollEnd_2" select="/.."/>
    <xsl:param name="AdjustFixedFinalRollEnd" select="/.."/>
    <xsl:param name="AdjustFinalRollEnd" select="/.."/>
    <xsl:param name="AdjustFinalRollEnd_2" select="/.."/>
    <xsl:param name="CompoundingMethod" select="/.."/>
    <xsl:param name="CompoundingMethod_2" select="/.."/>
    <xsl:param name="AveragingMethod" select="/.."/>
    <xsl:param name="AveragingMethod_2" select="/.."/>
    <xsl:param name="FloatingRateMultiplier" select="/.."/>
    <xsl:param name="FloatingRateMultiplier_2" select="/.."/>
    <xsl:param name="DesignatedMaturity" select="/.."/>
    <xsl:param name="DesignatedMaturity_2" select="/.."/>
    <xsl:param name="ResetFreq" select="/.."/>
    <xsl:param name="ResetFreq_2" select="/.."/>
    <xsl:param name="WeeklyRollConvention" select="/.."/>
    <xsl:param name="WeeklyRollConvention_2" select="/.."/>
    <xsl:param name="RateCutOffDays" select="/.."/>
    <xsl:param name="RateCutOffDays_2" select="/.."/>
    <xsl:param name="InitialExchange" select="/.."/>
    <xsl:param name="FinalExchange" select="/.."/>
    <xsl:param name="MarkToMarket" select="/.."/>
    <xsl:param name="IntermediateExchange" select="/.."/>
    <xsl:param name="MTMRateSource" select="/.."/>
    <xsl:param name="MTMRateSourcePage" select="/.."/>
    <xsl:param name="MTMFixingDate" select="/.."/>
    <xsl:param name="MTMFixingHolidayCentres" select="/.."/>
    <xsl:param name="MTMFixingTime" select="/.."/>
    <xsl:param name="MTMLocation" select="/.."/>
    <xsl:param name="MTMCutoffTime" select="/.."/>
    <xsl:param name="CalculationPeriodDays" select="/.."/>
    <xsl:param name="FraDiscounting" select="/.."/>
    <xsl:param name="NoBreak" select="/.."/>
    <xsl:param name="HasBreak" select="/.."/>
    <xsl:param name="BreakType" select="/.."/>
    <xsl:param name="BreakFirstDate" select="/.."/>
    <xsl:param name="BreakFrequency" select="/.."/>
    <xsl:param name="ExchangeUnderlying" select="/.."/>
    <xsl:param name="SpreadCurrency" select="/.."/>
    <xsl:param name="SwapSpread" select="/.."/>
    <xsl:param name="BondId1" select="/.."/>
    <xsl:param name="BondName1" select="/.."/>
    <xsl:param name="BondAmount1" select="/.."/>
    <xsl:param name="BondPrice1" select="/.."/>
    <xsl:param name="BondId2" select="/.."/>
    <xsl:param name="BondName2" select="/.."/>
    <xsl:param name="BondAmount2" select="/.."/>
    <xsl:param name="BondPrice2" select="/.."/>
    <xsl:param name="StubAt" select="/.."/>
    <xsl:param name="FixedStub" select="/.."/>
    <xsl:param name="FloatStub" select="/.."/>
    <xsl:param name="FloatStub_2" select="/.."/>
    <xsl:param name="FrontAndBackStubs" select="/.."/>
    <xsl:param name="FixedBackStub" select="/.."/>
    <xsl:param name="FloatBackStub" select="/.."/>
    <xsl:param name="BackStubIndexTenor1" select="/.."/>
    <xsl:param name="BackStubIndexTenor2" select="/.."/>
    <xsl:param name="BackStubLinearInterpolation" select="/.."/>
    <xsl:param name="BackStubInitialInterpIndex" select="/.."/>
    <xsl:param name="NoBackStubLinearInterpolation" select="/.."/>
    <xsl:param name="FirstFixedRegPdStartDate" select="/.."/>
    <xsl:param name="FirstFloatRegPdStartDate" select="/.."/>
    <xsl:param name="LastFixedRegPdEndDate" select="/.."/>
    <xsl:param name="LastFloatRegPdEndDate" select="/.."/>
    <xsl:param name="MasterAgreement" select="/.."/>
    <xsl:param name="MasterAgreementDate" select="/.."/>
    <xsl:param name="MasterAgreementVersion" select="/.."/>
    <xsl:param name="ProductType" select="/.."/>
    <xsl:param name="OptionType" select="/.."/>
    <xsl:param name="OptionExpirationDate" select="/.."/>
    <xsl:param name="OptionHolidayCentres" select="/.."/>
    <xsl:param name="OptionEarliestTime" select="/.."/>
    <xsl:param name="OptionExpiryTime" select="/.."/>
    <xsl:param name="OptionSpecificExpiryTime" select="/.."/>
    <xsl:param name="OptionLocation" select="/.."/>
    <xsl:param name="OptionAutomaticExercise" select="/.."/>
    <xsl:param name="OptionThreshold" select="/.."/>
    <xsl:param name="ManualExercise" select="/.."/>
    <xsl:param name="OptionWrittenExerciseConf" select="/.."/>
    <xsl:param name="OptionSettlement" select="/.."/>
    <xsl:param name="OptionCashSettlementMethod" select="/.."/>
    <xsl:param name="OptionCashSettlementQuotationRate" select="/.."/>
    <xsl:param name="OptionCashSettlementRateSource" select="/.."/>
    <xsl:param name="OptionCashSettlementReferenceBanks" select="/.."/>
    <xsl:param name="ClearedPhysicalSettlement" select="/.."/>
    <xsl:param name="Premium">
      <xsl:call-template name="lcl:Trade.Premium"/>
    </xsl:param>
    <xsl:param name="PremiumHolidayCentres" select="/.."/>
    <xsl:param name="AssociatedFuture" select="/.."/>
    <xsl:param name="DocsType" select="/.."/>
    <xsl:param name="DocsSubType" select="/.."/>
    <xsl:param name="OptionsComponentSecurityIndexAnnex" select="/.."/>
    <xsl:param name="OptionHedgingDisruption" select="/.."/>
    <xsl:param name="OptionLossOfStockBorrow" select="/.."/>
    <xsl:param name="OptionMaximumStockLoanRate" select="/.."/>
    <xsl:param name="OptionIncreasedCostOfStockBorrow" select="/.."/>
    <xsl:param name="OptionInitialStockLoanRate" select="/.."/>
    <xsl:param name="OptionIncreasedCostOfHedging" select="/.."/>
    <xsl:param name="OptionForeignOwnershipEvent" select="/.."/>
    <xsl:param name="OptionEntitlement" select="/.."/>
    <xsl:param name="ContractualDefinitions" select="/.."/>
    <xsl:param name="ContractualSupplement" select="/.."/>
    <xsl:param name="RestructuringCreditEvent" select="/.."/>
    <xsl:param name="CalculationAgentCity" select="/.."/>
    <xsl:param name="RefEntName" select="/.."/>
    <xsl:param name="RefEntStdId" select="/.."/>
    <xsl:param name="REROPairStdId" select="/.."/>
    <xsl:param name="RefOblRERole" select="/.."/>
    <xsl:param name="RefOblSecurityIdType" select="/.."/>
    <xsl:param name="RefOblSecurityId" select="/.."/>
    <xsl:param name="BloombergID" select="/.."/>
    <xsl:param name="RefOblMaturity" select="/.."/>
    <xsl:param name="RefOblCoupon" select="/.."/>
    <xsl:param name="RefOblPrimaryObligor" select="/.."/>
    <xsl:param name="BorrowerNames" select="/.."/>
    <xsl:param name="FacilityType" select="/.."/>
    <xsl:param name="CreditAgreementDate" select="/.."/>
    <xsl:param name="IsSecuredList" select="/.."/>
    <xsl:param name="DesignatedPriority" select="/.."/>
    <xsl:param name="OptionalEarlyTermination" select="/.."/>
    <xsl:param name="ReferencePrice" select="/.."/>
    <xsl:param name="ReferencePolicy" select="/.."/>
    <xsl:param name="PaymentDelay" select="/.."/>
    <xsl:param name="StepUpProvision" select="/.."/>
    <xsl:param name="WACCapInterestProvision" select="/.."/>
    <xsl:param name="InterestShortfallCapIndicator" select="/.."/>
    <xsl:param name="InterestShortfallCompounding" select="/.."/>
    <xsl:param name="InterestShortfallCapBasis" select="/.."/>
    <xsl:param name="InterestShortfallRateSource" select="/.."/>
    <xsl:param name="MortgagePaymentFrequency" select="/.."/>
    <xsl:param name="MortgageFinalMaturity" select="/.."/>
    <xsl:param name="MortgageOriginalAmount" select="/.."/>
    <xsl:param name="MortgageInitialFactor" select="/.."/>
    <xsl:param name="MortgageSector" select="/.."/>
    <xsl:param name="IndexName" select="/.."/>
    <xsl:param name="IndexId" select="/.."/>
    <xsl:param name="IndexSeries" select="/.."/>
    <xsl:param name="IndexVersion" select="/.."/>
    <xsl:param name="IndexAnnexDate" select="/.."/>
    <xsl:param name="IndexTradedRate" select="/.."/>
    <xsl:param name="UpfrontFee" select="/.."/>
    <xsl:param name="UpfrontFeeAmount" select="/.."/>
    <xsl:param name="UpfrontFeeDate" select="/.."/>
    <xsl:param name="UpfrontFeePayer" select="/.."/>
    <xsl:param name="AttachmentPoint" select="/.."/>
    <xsl:param name="ExhaustionPoint" select="/.."/>
    <xsl:param name="AdditionalPayment" select="/.."/>
    <xsl:param name="EquityRic" select="/.."/>
    <xsl:param name="OptionQuantity" select="/.."/>
    <xsl:param name="OptionExpiryMonth" select="/.."/>
    <xsl:param name="OptionExpiryYear" select="/.."/>
    <xsl:param name="Price" select="/.."/>
    <xsl:param name="OptionStyle" select="/.."/>
    <xsl:param name="ExchangeLookAlike" select="/.."/>
    <xsl:param name="AdjustmentMethod" select="/.."/>
    <xsl:param name="RelatedExchange" select="/.."/>
    <xsl:param name="MasterConfirmationDate" select="/.."/>
    <xsl:param name="Multiplier" select="/.."/>
    <xsl:param name="SettlementCurrency" select="/.."/>
    <xsl:param name="SettlementCurrency_2" select="/.."/>
    <xsl:param name="SettlementDateOffset" select="/.."/>
    <xsl:param name="SettlementType" select="/.."/>
    <xsl:param name="SettlementDate" select="/.."/>
    <xsl:param name="FxDeterminationMethod" select="/.."/>
    <xsl:param name="ReferencePriceSource" select="/.."/>
    <xsl:param name="ReferencePricePage" select="/.."/>
    <xsl:param name="ReferencePriceTime" select="/.."/>
    <xsl:param name="ReferencePriceCity" select="/.."/>
    <xsl:param name="ReferenceCurrency" select="/.."/>
    <xsl:param name="ReferenceCurrency_2" select="/.."/>
    <xsl:param name="DcRequired" select="/.."/>
    <xsl:param name="DcEventTypeA" select="/.."/>
    <xsl:param name="DcRic" select="/.."/>
    <xsl:param name="DcDescription" select="/.."/>
    <xsl:param name="DcExpiryMonth" select="/.."/>
    <xsl:param name="DcExpiryYear" select="/.."/>
    <xsl:param name="DcQuantity" select="/.."/>
    <xsl:param name="DcPrice" select="/.."/>
    <xsl:param name="DcCurrency" select="/.."/>
    <xsl:param name="DcDelta" select="/.."/>
    <xsl:param name="DcExpiryDate" select="/.."/>
    <xsl:param name="DcFuturesCode" select="/.."/>
    <xsl:param name="DcOffshoreCross" select="/.."/>
    <xsl:param name="DcOffshoreCrossLocation" select="/.."/>
    <xsl:param name="DcExchangeID" select="/.."/>
    <xsl:param name="DcDeltaOptionQuantity" select="/.."/>
    <xsl:param name="AveragingInOut" select="/.."/>
    <xsl:param name="AveragingDateTimes">
      <xsl:call-template name="lcl:Trade.AveragingDateTimes"/>
    </xsl:param>
    <xsl:param name="MarketDisruption" select="/.."/>
    <xsl:param name="AveragingFrequency" select="/.."/>
    <xsl:param name="AveragingStartDate" select="/.."/>
    <xsl:param name="AveragingEndDate" select="/.."/>
    <xsl:param name="ReferenceFXRate" select="/.."/>
    <xsl:param name="HedgeLevel" select="/.."/>
    <xsl:param name="Basis" select="/.."/>
    <xsl:param name="ImpliedLevel" select="/.."/>
    <xsl:param name="PremiumPercent" select="/.."/>
    <xsl:param name="StrikePercent" select="/.."/>
    <xsl:param name="BaseNotional" select="/.."/>
    <xsl:param name="BreakOutTrade" select="/.."/>
    <xsl:param name="SplitCollateral" select="/.."/>
    <xsl:param name="OpenUnits" select="/.."/>
    <xsl:param name="DeclaredCashDividendPercentage" select="/.."/>
    <xsl:param name="DeclaredCashEquivalentDividendPercentage" select="/.."/>
    <xsl:param name="DividendPayer" select="/.."/>
    <xsl:param name="DividendReceiver" select="/.."/>
    <xsl:param name="DividendPeriods">
      <xsl:call-template name="lcl:Trade.DividendPeriods"/>
    </xsl:param>
    <xsl:param name="SpecialDividends" select="/.."/>
    <xsl:param name="MaterialDividend" select="/.."/>
    <xsl:param name="FixedPayer" select="/.."/>
    <xsl:param name="FixedReceiver" select="/.."/>
    <xsl:param name="FixedPeriods">
      <xsl:call-template name="lcl:Trade.FixedPeriods"/>
    </xsl:param>
    <xsl:param name="VegaNotional" select="/.."/>
    <xsl:param name="ExpectedN" select="/.."/>
    <xsl:param name="ExpectedNOverride" select="/.."/>
    <xsl:param name="VarianceAmount" select="/.."/>
    <xsl:param name="VarianceStrikePrice" select="/.."/>
    <xsl:param name="VolatilityStrikePrice" select="/.."/>
    <xsl:param name="VarianceCapIndicator" select="/.."/>
    <xsl:param name="VarianceCapFactor" select="/.."/>
    <xsl:param name="ObservationStartDate" select="/.."/>
    <xsl:param name="ValuationDate" select="/.."/>
    <xsl:param name="InitialSharePriceOrIndexLevel" select="/.."/>
    <xsl:param name="ClosingSharePriceOrClosingIndexLevelIndicator" select="/.."/>
    <xsl:param name="FuturesPriceValuation" select="/.."/>
    <xsl:param name="AllDividends" select="/.."/>
    <xsl:param name="SettlementCurrencyVegaNotional" select="/.."/>
    <xsl:param name="VegaFxRate" select="/.."/>
    <xsl:param name="IndependentAmount">
      <xsl:call-template name="lcl:Trade.IndependentAmount"/>
    </xsl:param>
    <xsl:param name="Brokerage" select="/.."/>
    <xsl:param name="SettlementRateOption" select="/.."/>
    <xsl:param name="SettlementRateOption_2" select="/.."/>
    <xsl:param name="FxFixingAdjustableDate" select="/.."/>
    <xsl:param name="FxFixingPeriod" select="/.."/>
    <xsl:param name="FxFixingDayConvention" select="/.."/>
    <xsl:param name="FxFixingCentres" select="/.."/>
    <xsl:param name="FxFixingPeriod_2" select="/.."/>
    <xsl:param name="FxFixingDayConvention_2" select="/.."/>
    <xsl:param name="FxFixingCentres_2" select="/.."/>
    <xsl:param name="CalcAgentA" select="/.."/>
    <xsl:param name="DefaultSettlementMethod" select="/.."/>
    <xsl:param name="SettlementPriceDefaultElectionMethod" select="/.."/>
    <xsl:param name="SettlementMethodElectionDate" select="/.."/>
    <xsl:param name="SettlementMethodElectingParty" select="/.."/>
    <xsl:param name="NotionalFutureValue" select="/.."/>
    <xsl:param name="DispLegs">
      <xsl:call-template name="lcl:Trade.DispLegs"/>
    </xsl:param>
    <xsl:param name="DispLegsSW">
      <xsl:call-template name="lcl:Trade.DispLegsSW"/>
    </xsl:param>
    <xsl:param name="BalanceOfPeriod" select="/.."/>
    <xsl:param name="BulletIndicator" select="/.."/>
    <xsl:param name="BulletFirstContractMonth" select="/.."/>
    <xsl:param name="BulletLastContractMonth" select="/.."/>
    <xsl:param name="BulletContractYear" select="/.."/>
    <xsl:param name="BulletContractTradingDay" select="/.."/>
    <xsl:param name="ClearingVenue" select="/.."/>
    <xsl:param name="ClientClearing" select="/.."/>
    <xsl:param name="ExternalInteropabilityId" select="/.."/>
    <xsl:param name="InteropNettingString" select="/.."/>
    <xsl:param name="AutoSendForClearing" select="/.."/>
    <xsl:param name="JFSAMandatoryClearingIndicator" select="/.."/>
    <xsl:param name="CFTCMandatoryClearingIndicator" select="/.."/>
    <xsl:param name="CFTCClearingExemptIndicator1PartyId" select="/.."/>
    <xsl:param name="CFTCClearingExemptIndicator1Value" select="/.."/>
    <xsl:param name="CFTCClearingExemptIndicator2PartyId" select="/.."/>
    <xsl:param name="CFTCClearingExemptIndicator2Value" select="/.."/>
    <xsl:param name="CFTCInterAffiliateExemption" select="/.."/>
    <xsl:param name="PBEBTradeCFTCMandatoryClearingIndicator" select="/.."/>
    <xsl:param name="PBEBTradeJFSAMandatoryClearingIndicator" select="/.."/>
    <xsl:param name="PBEBTradeCFTCClearingExemptIndicator1PartyId" select="/.."/>
    <xsl:param name="PBEBTradeCFTCClearingExemptIndicator1Value" select="/.."/>
    <xsl:param name="PBEBTradeCFTCClearingExemptIndicator2PartyId" select="/.."/>
    <xsl:param name="PBEBTradeCFTCClearingExemptIndicator2Value" select="/.."/>
    <xsl:param name="PBEBTradeCFTCInterAffiliateExemption" select="/.."/>
    <xsl:param name="PBClientTradeCFTCMandatoryClearingIndicator" select="/.."/>
    <xsl:param name="PBClientTradeJFSAMandatoryClearingIndicator" select="/.."/>
    <xsl:param name="PBClientTradeCFTCClearingExemptIndicator1PartyId" select="/.."/>
    <xsl:param name="PBClientTradeCFTCClearingExemptIndicator1Value" select="/.."/>
    <xsl:param name="PBClientTradeCFTCClearingExemptIndicator2PartyId" select="/.."/>
    <xsl:param name="PBClientTradeCFTCClearingExemptIndicator2Value" select="/.."/>
    <xsl:param name="PBClientTradeCFTCInterAffiliateExemption" select="/.."/>
    <xsl:param name="ClearingHouseId" select="/.."/>
    <xsl:param name="IntendedClearingHouse" select="/.."/>
    <xsl:param name="TraderId" select="/.."/>
    <xsl:param name="TraderId_2" select="/.."/>
    <xsl:param name="ClientClearingBroker" select="/.."/>
    <xsl:param name="EBClearingBroker" select="/.."/>
    <xsl:param name="PartyAClearingBroker" select="/.."/>
    <xsl:param name="PartyBClearingBroker" select="/.."/>
    <xsl:param name="DisplayPartyLE_Party" select="/.."/>
    <xsl:param name="DisplayPartyLE_Value" select="/.."/>
    <xsl:param name="ClearingNettingParty" select="/.."/>
    <xsl:param name="ClearingNettingString" select="/.."/>
    <xsl:param name="ClearingNettingParty_2" select="/.."/>
    <xsl:param name="ClearingNettingString_2" select="/.."/>
    <xsl:param name="CreditAcceptanceParty" select="/.."/>
    <xsl:param name="CreditAcceptanceIssuer" select="/.."/>
    <xsl:param name="CreditAcceptanceToken" select="/.."/>
    <xsl:param name="CreditAcceptanceParty_2" select="/.."/>
    <xsl:param name="CreditAcceptanceIssuer_2" select="/.."/>
    <xsl:param name="CreditAcceptanceToken_2" select="/.."/>
    <xsl:param name="CommodityReferencePrice" select="/.."/>
    <xsl:param name="CommodityReferencePrice_2" select="/.."/>
    <xsl:param name="CommonPricing" select="/.."/>
    <xsl:param name="DeliveryDates" select="/.."/>
    <xsl:param name="DeliveryDates_2" select="/.."/>
    <xsl:param name="DeliveryLocation" select="/.."/>
    <xsl:param name="FloatCalculationFrequency" select="/.."/>
    <xsl:param name="FloatCalculationFrequency_2" select="/.."/>
    <xsl:param name="PhysicalCommodity" select="/.."/>
    <xsl:param name="PhysicalElectricityProduct" select="/.."/>
    <xsl:param name="PhysicalElectricityForceMajeure" select="/.."/>
    <xsl:param name="PhysicalGasDeliveryType" select="/.."/>
    <xsl:param name="ForwardUnderlyer" select="/.."/>
    <xsl:param name="FuturesRollConvention" select="/.."/>
    <xsl:param name="FuturesRollConvention_2" select="/.."/>
    <xsl:param name="LoadShape" select="/.."/>
    <xsl:param name="LoadShape_2" select="/.."/>
    <xsl:param name="NotionalLots" select="/.."/>
    <xsl:param name="NotionalQuantity" select="/.."/>
    <xsl:param name="NotionalQuantity_2" select="/.."/>
    <xsl:param name="PricingDayType" select="/.."/>
    <xsl:param name="PricingDayType_2" select="/.."/>
    <xsl:param name="PricingFrequency" select="/.."/>
    <xsl:param name="PricingFrequency_2" select="/.."/>
    <xsl:param name="PricingHolidayCentres" select="/.."/>
    <xsl:param name="PricingHolidayCentres_2" select="/.."/>
    <xsl:param name="PricingLagInterval" select="/.."/>
    <xsl:param name="PricingLagInterval_2" select="/.."/>
    <xsl:param name="PricingLagSkipInterval" select="/.."/>
    <xsl:param name="PricingLagSkipInterval_2" select="/.."/>
    <xsl:param name="PricingRange" select="/.."/>
    <xsl:param name="PricingRange_2" select="/.."/>
    <xsl:param name="SettlementDaysConvention" select="/.."/>
    <xsl:param name="SettlementDaysType" select="/.."/>
    <xsl:param name="SpecifiedPrice" select="/.."/>
    <xsl:param name="SpecifiedPrice_2" select="/.."/>
    <xsl:param name="UnitFrequency" select="/.."/>
    <xsl:param name="Units" select="/.."/>
    <xsl:param name="Units_2" select="/.."/>
    <xsl:param name="ValueDate" select="/.."/>
    <xsl:param name="ModifiedEquityDelivery" select="/.."/>
    <xsl:param name="SettledEntityMatrixSource" select="/.."/>
    <xsl:param name="SettledEntityMatrixDate" select="/.."/>
    <xsl:param name="AdditionalTerms" select="/.."/>
    <xsl:param name="Rule15A-6" select="/.."/>
    <xsl:param name="DFData" select="/.."/>
    <xsl:param name="JFSAData" select="/.."/>
    <xsl:param name="ESMAData" select="/.."/>
    <xsl:param name="HKMAData" select="/.."/>
    <xsl:param name="UniqueTradeIdentifier" select="/.."/>
    <xsl:param name="MidMarketPriceType" select="/.."/>
    <xsl:param name="MidMarketPriceValue" select="/.."/>
    <xsl:param name="MidMarketPriceCurrency" select="/.."/>
    <xsl:param name="IntentToBlankMidMarketCurrency" select="/.."/>
    <xsl:param name="IntentToBlankMidMarketPrice" select="/.."/>
    <xsl:param name="EffectiveDate" select="/.."/>
    <xsl:param name="TerminationDate" select="/.."/>
    <xsl:param name="DFEmbeddedOptionType" select="/.."/>
    <xsl:param name="GenProdPrimaryAssetClass" select="/.."/>
    <xsl:param name="GenProdSecondaryAssetClass" select="/.."/>
    <xsl:param name="ProductId" select="/.."/>
    <xsl:param name="OptionDirectionA" select="/.."/>
    <xsl:param name="OptionPremium" select="/.."/>
    <xsl:param name="OptionPremiumCurrency" select="/.."/>
    <xsl:param name="OptionStrike" select="/.."/>
    <xsl:param name="OptionStrikeType" select="/.."/>
    <xsl:param name="OptionStrikeCurrency" select="/.."/>
    <xsl:param name="FirstExerciseDate" select="/.."/>
    <xsl:param name="FloatingDayCountConvention" select="/.."/>
    <xsl:param name="DayCountConvention" select="/.."/>
    <xsl:param name="GenProdUnderlyer" select="/.."/>
    <xsl:param name="GenProdNotional" select="/.."/>
    <xsl:param name="ResetFrequency" select="/.."/>
    <xsl:param name="PaymentFrequency" select="/.."/>
    <xsl:param name="DayCountFraction" select="/.."/>
    <xsl:param name="AutoProcessing" select="/.."/>
    <xsl:param name="AnonymousTrade" select="/.."/>
    <xsl:param name="OTVConfirmation" select="/.."/>
    <xsl:param name="ClearingOutsideMW" select="/.."/>
    <xsl:param name="ClearingOutsideMWStatus" select="/.."/>
    <xsl:param name="PartyClearingDetails" select="/.."/>
    <xsl:param name="version" select="/.."/>
    <Trade>
      <xsl:if test="$version">
        <xsl:attribute name="version">
          <xsl:value-of select="$version"/>
        </xsl:attribute>
      </xsl:if>
      <SWBMLVersion>
        <xsl:value-of select="$SWBMLVersion"/>
      </SWBMLVersion>
      <BrokerSubmitted>
        <xsl:value-of select="$BrokerSubmitted"/>
      </BrokerSubmitted>
      <BrokerTradeId>
        <xsl:value-of select="$BrokerTradeId"/>
      </BrokerTradeId>
      <TotalLegs>
        <xsl:value-of select="$TotalLegs"/>
      </TotalLegs>
      <BrokerLegId>
        <xsl:value-of select="$BrokerLegId"/>
      </BrokerLegId>
      <StrategyType>
        <xsl:value-of select="$StrategyType"/>
      </StrategyType>
      <StrategyComment>
        <xsl:value-of select="$StrategyComment"/>
      </StrategyComment>
      <BrokerTradeVersionId>
        <xsl:value-of select="$BrokerTradeVersionId"/>
      </BrokerTradeVersionId>
      <LinkedTradeId>
        <xsl:value-of select="$LinkedTradeId"/>
      </LinkedTradeId>
      <TradeSource>
        <xsl:value-of select="$TradeSource"/>
      </TradeSource>
      <MessageText>
        <xsl:value-of select="$MessageText"/>
      </MessageText>
      <AllocatedTrade>
        <xsl:value-of select="$AllocatedTrade"/>
      </AllocatedTrade>
      <xsl:copy-of select="$Allocation"/>
      <EmptyBlockTrade>
        <xsl:value-of select="$EmptyBlockTrade"/>
      </EmptyBlockTrade>
      <PrimeBrokerTrade>
        <xsl:value-of select="$PrimeBrokerTrade"/>
      </PrimeBrokerTrade>
      <ReversePrimeBrokerLegalEntities>
        <xsl:value-of select="$ReversePrimeBrokerLegalEntities"/>
      </ReversePrimeBrokerLegalEntities>
      <xsl:copy-of select="$Recipient"/>
      <xsl:copy-of select="$PartyAId"/>
      <PartyAName>
        <xsl:value-of select="$PartyAName"/>
      </PartyAName>
      <xsl:copy-of select="$PartyBId"/>
      <PartyBName>
        <xsl:value-of select="$PartyBName"/>
      </PartyBName>
      <xsl:copy-of select="$PartyCId"/>
      <PartyCName>
        <xsl:value-of select="$PartyCName"/>
      </PartyCName>
      <xsl:copy-of select="$PartyDId"/>
      <PartyDName>
        <xsl:value-of select="$PartyDName"/>
      </PartyDName>
      <xsl:copy-of select="$PartyGId"/>
      <PartyGName>
        <xsl:value-of select="$PartyGName"/>
      </PartyGName>
      <NominalTerm>
        <xsl:value-of select="$NominalTerm"/>
      </NominalTerm>
      <FixedRatePayer>
        <xsl:value-of select="$FixedRatePayer"/>
      </FixedRatePayer>
      <FloatingRatePayer>
        <xsl:value-of select="$FloatingRatePayer"/>
      </FloatingRatePayer>
      <xsl:if test="$OptionBuyer">
        <OptionBuyer>
          <xsl:value-of select="$OptionBuyer"/>
        </OptionBuyer>
      </xsl:if>
      <TradeDate>
        <xsl:value-of select="$TradeDate"/>
      </TradeDate>
      <StartDate>
        <xsl:value-of select="$StartDate"/>
      </StartDate>
      <EndDate>
        <xsl:value-of select="$EndDate"/>
      </EndDate>
      <FixedPaymentFreq>
        <xsl:value-of select="$FixedPaymentFreq"/>
      </FixedPaymentFreq>
      <FloatPaymentFreq>
        <xsl:value-of select="$FloatPaymentFreq"/>
      </FloatPaymentFreq>
      <FloatPaymentFreq_2>
        <xsl:value-of select="$FloatPaymentFreq_2"/>
      </FloatPaymentFreq_2>
      <FloatRollFreq>
        <xsl:value-of select="$FloatRollFreq"/>
      </FloatRollFreq>
      <FloatRollFreq_2>
        <xsl:value-of select="$FloatRollFreq_2"/>
      </FloatRollFreq_2>
      <RollsType>
        <xsl:value-of select="$RollsType"/>
      </RollsType>
      <RollsMethod>
        <xsl:value-of select="$RollsMethod"/>
      </RollsMethod>
      <RollDay>
        <xsl:value-of select="$RollDay"/>
      </RollDay>
      <MonthEndRolls>
        <xsl:value-of select="$MonthEndRolls"/>
      </MonthEndRolls>
      <FirstPeriodStartDate>
        <xsl:value-of select="$FirstPeriodStartDate"/>
      </FirstPeriodStartDate>
      <FirstPaymentDate>
        <xsl:value-of select="$FirstPaymentDate"/>
      </FirstPaymentDate>
      <LastRegularPaymentDate>
        <xsl:value-of select="$LastRegularPaymentDate"/>
      </LastRegularPaymentDate>
      <FixedRate>
        <xsl:value-of select="$FixedRate"/>
      </FixedRate>
      <initialPoints>
        <xsl:value-of select="$initialPoints"/>
      </initialPoints>
      <quotationStyle>
        <xsl:value-of select="$quotationStyle"/>
      </quotationStyle>
      <RecoveryRate>
        <xsl:value-of select="$RecoveryRate"/>
      </RecoveryRate>
      <FixedSettlement>
        <xsl:value-of select="$FixedSettlement"/>
      </FixedSettlement>
      <Strike>
        <xsl:value-of select="$Strike"/>
      </Strike>
      <StrikePercentage>
        <xsl:value-of select="$StrikePercentage"/>
      </StrikePercentage>
      <StrikeDate>
        <xsl:value-of select="$StrikeDate"/>
      </StrikeDate>
      <Currency>
        <xsl:value-of select="$Currency"/>
      </Currency>
      <Currency_2>
        <xsl:value-of select="$Currency_2"/>
      </Currency_2>
      <Notional>
        <xsl:value-of select="$Notional"/>
      </Notional>
      <Notional_2>
        <xsl:value-of select="$Notional_2"/>
      </Notional_2>
      <InitialNotional>
        <xsl:value-of select="$InitialNotional"/>
      </InitialNotional>
      <FixedAmount>
        <xsl:value-of select="$FixedAmount"/>
      </FixedAmount>
      <FixedAmountCurrency>
        <xsl:value-of select="$FixedAmountCurrency"/>
      </FixedAmountCurrency>
      <FixedDayBasis>
        <xsl:value-of select="$FixedDayBasis"/>
      </FixedDayBasis>
      <FloatDayBasis>
        <xsl:value-of select="$FloatDayBasis"/>
      </FloatDayBasis>
      <FloatDayBasis_2>
        <xsl:value-of select="$FloatDayBasis_2"/>
      </FloatDayBasis_2>
      <FixedConvention>
        <xsl:value-of select="$FixedConvention"/>
      </FixedConvention>
      <FixedCalcPeriodDatesConvention>
        <xsl:value-of select="$FixedCalcPeriodDatesConvention"/>
      </FixedCalcPeriodDatesConvention>
      <FixedTerminationDateConvention>
        <xsl:value-of select="$FixedTerminationDateConvention"/>
      </FixedTerminationDateConvention>
      <FloatConvention>
        <xsl:value-of select="$FloatConvention"/>
      </FloatConvention>
      <FloatCalcPeriodDatesConvention>
        <xsl:value-of select="$FloatCalcPeriodDatesConvention"/>
      </FloatCalcPeriodDatesConvention>
      <FloatTerminationDateConvention>
        <xsl:value-of select="$FloatTerminationDateConvention"/>
      </FloatTerminationDateConvention>
      <FloatConvention_2>
        <xsl:value-of select="$FloatConvention_2"/>
      </FloatConvention_2>
      <FloatTerminationDateConvention_2>
        <xsl:value-of select="$FloatTerminationDateConvention_2"/>
      </FloatTerminationDateConvention_2>
      <FloatingRateIndex>
        <xsl:value-of select="$FloatingRateIndex"/>
      </FloatingRateIndex>
      <FloatingRateIndex_2>
        <xsl:value-of select="$FloatingRateIndex_2"/>
      </FloatingRateIndex_2>
      <InflationLag>
        <xsl:value-of select="$InflationLag"/>
      </InflationLag>
      <IndexSource>
        <xsl:value-of select="$IndexSource"/>
      </IndexSource>
      <InterpolationMethod>
        <xsl:value-of select="$InterpolationMethod"/>
      </InterpolationMethod>
      <InitialIndexLevel>
        <xsl:value-of select="$InitialIndexLevel"/>
      </InitialIndexLevel>
      <RelatedBond>
        <xsl:value-of select="$RelatedBond"/>
      </RelatedBond>
      <IndexTenor1>
        <xsl:value-of select="$IndexTenor1"/>
      </IndexTenor1>
      <xsl:if test="$IndexTenor1_2">
        <IndexTenor1_2>
          <xsl:value-of select="$IndexTenor1_2"/>
        </IndexTenor1_2>
      </xsl:if>
      <LinearInterpolation>
        <xsl:value-of select="$LinearInterpolation"/>
      </LinearInterpolation>
      <xsl:if test="$LinearInterpolation_2">
        <LinearInterpolation_2>
          <xsl:value-of select="$LinearInterpolation_2"/>
        </LinearInterpolation_2>
      </xsl:if>
      <NoStubLinearInterpolation>
        <xsl:value-of select="$NoStubLinearInterpolation"/>
      </NoStubLinearInterpolation>
      <NoStubLinearInterpolation2>
        <xsl:value-of select="$NoStubLinearInterpolation2"/>
      </NoStubLinearInterpolation2>
      <IndexTenor2>
        <xsl:value-of select="$IndexTenor2"/>
      </IndexTenor2>
      <xsl:if test="$IndexTenor2_2">
        <IndexTenor2_2>
          <xsl:value-of select="$IndexTenor2_2"/>
        </IndexTenor2_2>
      </xsl:if>
      <xsl:if test="$InitialInterpolationIndex">
        <InitialInterpolationIndex>
          <xsl:value-of select="$InitialInterpolationIndex"/>
        </InitialInterpolationIndex>
      </xsl:if>
      <xsl:if test="$InitialInterpolationIndex_2">
        <InitialInterpolationIndex_2>
          <xsl:value-of select="$InitialInterpolationIndex_2"/>
        </InitialInterpolationIndex_2>
      </xsl:if>
      <SpreadOverIndex>
        <xsl:value-of select="$SpreadOverIndex"/>
      </SpreadOverIndex>
      <SpreadOverIndex_2>
        <xsl:value-of select="$SpreadOverIndex_2"/>
      </SpreadOverIndex_2>
      <FirstFixingRate>
        <xsl:value-of select="$FirstFixingRate"/>
      </FirstFixingRate>
      <FirstFixingRate_2>
        <xsl:value-of select="$FirstFixingRate_2"/>
      </FirstFixingRate_2>
      <FixingDaysOffset>
        <xsl:value-of select="$FixingDaysOffset"/>
      </FixingDaysOffset>
      <FixingDaysOffset_2>
        <xsl:value-of select="$FixingDaysOffset_2"/>
      </FixingDaysOffset_2>
      <FixingHolidayCentres>
        <xsl:value-of select="$FixingHolidayCentres"/>
      </FixingHolidayCentres>
      <FixingHolidayCentres_2>
        <xsl:value-of select="$FixingHolidayCentres_2"/>
      </FixingHolidayCentres_2>
      <ResetInArrears>
        <xsl:value-of select="$ResetInArrears"/>
      </ResetInArrears>
      <ResetInArrears_2>
        <xsl:value-of select="$ResetInArrears_2"/>
      </ResetInArrears_2>
      <FirstFixingDifferent>
        <xsl:value-of select="$FirstFixingDifferent"/>
      </FirstFixingDifferent>
      <FirstFixingDifferent_2>
        <xsl:value-of select="$FirstFixingDifferent_2"/>
      </FirstFixingDifferent_2>
      <FirstFixingDaysOffset>
        <xsl:value-of select="$FirstFixingDaysOffset"/>
      </FirstFixingDaysOffset>
      <FirstFixingDaysOffset_2>
        <xsl:value-of select="$FirstFixingDaysOffset_2"/>
      </FirstFixingDaysOffset_2>
      <FirstFixingHolidayCentres>
        <xsl:value-of select="$FirstFixingHolidayCentres"/>
      </FirstFixingHolidayCentres>
      <FirstFixingHolidayCentres_2>
        <xsl:value-of select="$FirstFixingHolidayCentres_2"/>
      </FirstFixingHolidayCentres_2>
      <PaymentHolidayCentres>
        <xsl:value-of select="$PaymentHolidayCentres"/>
      </PaymentHolidayCentres>
      <PaymentHolidayCentres_2>
        <xsl:value-of select="$PaymentHolidayCentres_2"/>
      </PaymentHolidayCentres_2>
      <PaymentLag>
        <xsl:value-of select="$PaymentLag"/>
      </PaymentLag>
      <PaymentLag_2>
        <xsl:value-of select="$PaymentLag_2"/>
      </PaymentLag_2>
      <RollHolidayCentres>
        <xsl:value-of select="$RollHolidayCentres"/>
      </RollHolidayCentres>
      <RollHolidayCentres_2>
        <xsl:value-of select="$RollHolidayCentres_2"/>
      </RollHolidayCentres_2>
      <AdjustFixedStartDate>
        <xsl:value-of select="$AdjustFixedStartDate"/>
      </AdjustFixedStartDate>
      <AdjustFloatStartDate>
        <xsl:value-of select="$AdjustFloatStartDate"/>
      </AdjustFloatStartDate>
      <AdjustFloatStartDate_2>
        <xsl:value-of select="$AdjustFloatStartDate_2"/>
      </AdjustFloatStartDate_2>
      <AdjustRollEnd>
        <xsl:value-of select="$AdjustRollEnd"/>
      </AdjustRollEnd>
      <AdjustFloatRollEnd>
        <xsl:value-of select="$AdjustFloatRollEnd"/>
      </AdjustFloatRollEnd>
      <AdjustFloatRollEnd_2>
        <xsl:value-of select="$AdjustFloatRollEnd_2"/>
      </AdjustFloatRollEnd_2>
      <AdjustFixedFinalRollEnd>
        <xsl:value-of select="$AdjustFixedFinalRollEnd"/>
      </AdjustFixedFinalRollEnd>
      <AdjustFinalRollEnd>
        <xsl:value-of select="$AdjustFinalRollEnd"/>
      </AdjustFinalRollEnd>
      <AdjustFinalRollEnd_2>
        <xsl:value-of select="$AdjustFinalRollEnd_2"/>
      </AdjustFinalRollEnd_2>
      <CompoundingMethod>
        <xsl:value-of select="$CompoundingMethod"/>
      </CompoundingMethod>
      <CompoundingMethod_2>
        <xsl:value-of select="$CompoundingMethod_2"/>
      </CompoundingMethod_2>
      <AveragingMethod>
        <xsl:value-of select="$AveragingMethod"/>
      </AveragingMethod>
      <AveragingMethod_2>
        <xsl:value-of select="$AveragingMethod_2"/>
      </AveragingMethod_2>
      <FloatingRateMultiplier>
        <xsl:value-of select="$FloatingRateMultiplier"/>
      </FloatingRateMultiplier>
      <FloatingRateMultiplier_2>
        <xsl:value-of select="$FloatingRateMultiplier_2"/>
      </FloatingRateMultiplier_2>
      <DesignatedMaturity>
        <xsl:value-of select="$DesignatedMaturity"/>
      </DesignatedMaturity>
      <DesignatedMaturity_2>
        <xsl:value-of select="$DesignatedMaturity_2"/>
      </DesignatedMaturity_2>
      <ResetFreq>
        <xsl:value-of select="$ResetFreq"/>
      </ResetFreq>
      <ResetFreq_2>
        <xsl:value-of select="$ResetFreq_2"/>
      </ResetFreq_2>
      <WeeklyRollConvention>
        <xsl:value-of select="$WeeklyRollConvention"/>
      </WeeklyRollConvention>
      <WeeklyRollConvention_2>
        <xsl:value-of select="$WeeklyRollConvention_2"/>
      </WeeklyRollConvention_2>
      <RateCutOffDays>
        <xsl:value-of select="$RateCutOffDays"/>
      </RateCutOffDays>
      <RateCutOffDays_2>
        <xsl:value-of select="$RateCutOffDays_2"/>
      </RateCutOffDays_2>
      <InitialExchange>
        <xsl:value-of select="$InitialExchange"/>
      </InitialExchange>
      <FinalExchange>
        <xsl:value-of select="$FinalExchange"/>
      </FinalExchange>
      <MarkToMarket>
        <xsl:value-of select="$MarkToMarket"/>
      </MarkToMarket>
      <IntermediateExchange>
        <xsl:value-of select="$IntermediateExchange"/>
      </IntermediateExchange>
      <MTMRateSource>
        <xsl:value-of select="$MTMRateSource"/>
      </MTMRateSource>
      <MTMRateSourcePage>
        <xsl:value-of select="$MTMRateSourcePage"/>
      </MTMRateSourcePage>
      <MTMFixingDate>
        <xsl:value-of select="$MTMFixingDate"/>
      </MTMFixingDate>
      <MTMFixingHolidayCentres>
        <xsl:value-of select="$MTMFixingHolidayCentres"/>
      </MTMFixingHolidayCentres>
      <MTMFixingTime>
        <xsl:value-of select="$MTMFixingTime"/>
      </MTMFixingTime>
      <MTMLocation>
        <xsl:value-of select="$MTMLocation"/>
      </MTMLocation>
      <MTMCutoffTime>
        <xsl:value-of select="$MTMCutoffTime"/>
      </MTMCutoffTime>
      <CalculationPeriodDays>
        <xsl:value-of select="$CalculationPeriodDays"/>
      </CalculationPeriodDays>
      <FraDiscounting>
        <xsl:value-of select="$FraDiscounting"/>
      </FraDiscounting>
      <NoBreak>
        <xsl:value-of select="$NoBreak"/>
      </NoBreak>
      <HasBreak>
        <xsl:value-of select="$HasBreak"/>
      </HasBreak>
      <BreakType>
        <xsl:value-of select="$BreakType"/>
      </BreakType>
      <BreakFirstDate>
        <xsl:value-of select="$BreakFirstDate"/>
      </BreakFirstDate>
      <BreakFrequency>
        <xsl:value-of select="$BreakFrequency"/>
      </BreakFrequency>
      <ExchangeUnderlying>
        <xsl:value-of select="$ExchangeUnderlying"/>
      </ExchangeUnderlying>
      <SpreadCurrency>
        <xsl:value-of select="$SpreadCurrency"/>
      </SpreadCurrency>
      <SwapSpread>
        <xsl:value-of select="$SwapSpread"/>
      </SwapSpread>
      <BondId1>
        <xsl:value-of select="$BondId1"/>
      </BondId1>
      <BondName1>
        <xsl:value-of select="$BondName1"/>
      </BondName1>
      <BondAmount1>
        <xsl:value-of select="$BondAmount1"/>
      </BondAmount1>
      <BondPrice1>
        <xsl:value-of select="$BondPrice1"/>
      </BondPrice1>
      <BondId2>
        <xsl:value-of select="$BondId2"/>
      </BondId2>
      <BondName2>
        <xsl:value-of select="$BondName2"/>
      </BondName2>
      <BondAmount2>
        <xsl:value-of select="$BondAmount2"/>
      </BondAmount2>
      <BondPrice2>
        <xsl:value-of select="$BondPrice2"/>
      </BondPrice2>
      <StubAt>
        <xsl:value-of select="$StubAt"/>
      </StubAt>
      <FixedStub>
        <xsl:value-of select="$FixedStub"/>
      </FixedStub>
      <FloatStub>
        <xsl:value-of select="$FloatStub"/>
      </FloatStub>
      <FloatStub_2>
        <xsl:value-of select="$FloatStub_2"/>
      </FloatStub_2>
      <xsl:if test="$FrontAndBackStubs">
        <FrontAndBackStubs>
          <xsl:value-of select="$FrontAndBackStubs"/>
        </FrontAndBackStubs>
      </xsl:if>
      <xsl:if test="$FixedBackStub">
        <FixedBackStub>
          <xsl:value-of select="$FixedBackStub"/>
        </FixedBackStub>
      </xsl:if>
      <xsl:if test="$FloatBackStub">
        <FloatBackStub>
          <xsl:value-of select="$FloatBackStub"/>
        </FloatBackStub>
      </xsl:if>
      <xsl:if test="$BackStubIndexTenor1">
        <BackStubIndexTenor1>
          <xsl:value-of select="$BackStubIndexTenor1"/>
        </BackStubIndexTenor1>
      </xsl:if>
      <xsl:if test="$BackStubIndexTenor2">
        <BackStubIndexTenor2>
          <xsl:value-of select="$BackStubIndexTenor2"/>
        </BackStubIndexTenor2>
      </xsl:if>
      <xsl:if test="$BackStubLinearInterpolation">
        <BackStubLinearInterpolation>
          <xsl:value-of select="$BackStubLinearInterpolation"/>
        </BackStubLinearInterpolation>
      </xsl:if>
      <xsl:if test="$BackStubInitialInterpIndex">
        <BackStubInitialInterpIndex>
          <xsl:value-of select="$BackStubInitialInterpIndex"/>
        </BackStubInitialInterpIndex>
      </xsl:if>
      <xsl:if test="$NoBackStubLinearInterpolation">
        <NoBackStubLinearInterpolation>
          <xsl:value-of select="$NoBackStubLinearInterpolation"/>
        </NoBackStubLinearInterpolation>
      </xsl:if>
      <xsl:if test="$FirstFixedRegPdStartDate">
        <FirstFixedRegPdStartDate>
          <xsl:value-of select="$FirstFixedRegPdStartDate"/>
        </FirstFixedRegPdStartDate>
      </xsl:if>
      <xsl:if test="$FirstFloatRegPdStartDate">
        <FirstFloatRegPdStartDate>
          <xsl:value-of select="$FirstFloatRegPdStartDate"/>
        </FirstFloatRegPdStartDate>
      </xsl:if>
      <xsl:if test="$LastFixedRegPdEndDate">
        <LastFixedRegPdEndDate>
          <xsl:value-of select="$LastFixedRegPdEndDate"/>
        </LastFixedRegPdEndDate>
      </xsl:if>
      <xsl:if test="$LastFloatRegPdEndDate">
        <LastFloatRegPdEndDate>
          <xsl:value-of select="$LastFloatRegPdEndDate"/>
        </LastFloatRegPdEndDate>
      </xsl:if>
      <MasterAgreement>
        <xsl:value-of select="$MasterAgreement"/>
      </MasterAgreement>
      <xsl:if test="$MasterAgreementDate">
		  <MasterAgreementDate>
			<xsl:value-of select="$MasterAgreementDate"/>
		  </MasterAgreementDate>
      </xsl:if>
      <xsl:if test="$MasterAgreementVersion">
		  <MasterAgreementVersion>
			<xsl:value-of select="$MasterAgreementVersion"/>
		  </MasterAgreementVersion>
      </xsl:if>
      <ProductType>
        <xsl:value-of select="$ProductType"/>
      </ProductType>
      <OptionType>
        <xsl:value-of select="$OptionType"/>
      </OptionType>
      <OptionExpirationDate>
        <xsl:value-of select="$OptionExpirationDate"/>
      </OptionExpirationDate>
      <OptionHolidayCentres>
        <xsl:value-of select="$OptionHolidayCentres"/>
      </OptionHolidayCentres>
      <OptionEarliestTime>
        <xsl:value-of select="$OptionEarliestTime"/>
      </OptionEarliestTime>
      <OptionExpiryTime>
        <xsl:value-of select="$OptionExpiryTime"/>
      </OptionExpiryTime>
      <OptionSpecificExpiryTime>
        <xsl:value-of select="$OptionSpecificExpiryTime"/>
      </OptionSpecificExpiryTime>
      <OptionLocation>
        <xsl:value-of select="$OptionLocation"/>
      </OptionLocation>
      <OptionAutomaticExercise>
        <xsl:value-of select="$OptionAutomaticExercise"/>
      </OptionAutomaticExercise>
      <OptionThreshold>
        <xsl:value-of select="$OptionThreshold"/>
      </OptionThreshold>
      <ManualExercise>
        <xsl:value-of select="$ManualExercise"/>
      </ManualExercise>
      <OptionWrittenExerciseConf>
        <xsl:value-of select="$OptionWrittenExerciseConf"/>
      </OptionWrittenExerciseConf>
      <OptionSettlement>
        <xsl:value-of select="$OptionSettlement"/>
      </OptionSettlement>
      <OptionCashSettlementMethod>
        <xsl:value-of select="$OptionCashSettlementMethod"/>
      </OptionCashSettlementMethod>
      <OptionCashSettlementQuotationRate>
        <xsl:value-of select="$OptionCashSettlementQuotationRate"/>
      </OptionCashSettlementQuotationRate>
      <OptionCashSettlementRateSource>
        <xsl:value-of select="$OptionCashSettlementRateSource"/>
      </OptionCashSettlementRateSource>
      <OptionCashSettlementReferenceBanks>
        <xsl:value-of select="$OptionCashSettlementReferenceBanks"/>
      </OptionCashSettlementReferenceBanks>
      <ClearedPhysicalSettlement>
        <xsl:value-of select="$ClearedPhysicalSettlement"/>
      </ClearedPhysicalSettlement>
      <xsl:copy-of select="$Premium"/>
      <PremiumHolidayCentres>
        <xsl:value-of select="$PremiumHolidayCentres"/>
      </PremiumHolidayCentres>
      <xsl:copy-of select="$AssociatedFuture"/>
      <DocsType>
        <xsl:value-of select="$DocsType"/>
      </DocsType>
      <DocsSubType>
        <xsl:value-of select="$DocsSubType"/>
      </DocsSubType>
      <OptionsComponentSecurityIndexAnnex>
        <xsl:value-of select="$OptionsComponentSecurityIndexAnnex"/>
      </OptionsComponentSecurityIndexAnnex>
      <OptionHedgingDisruption>
        <xsl:value-of select="$OptionHedgingDisruption"/>
      </OptionHedgingDisruption>
      <OptionLossOfStockBorrow>
        <xsl:value-of select="$OptionLossOfStockBorrow"/>
      </OptionLossOfStockBorrow>
      <OptionMaximumStockLoanRate>
        <xsl:value-of select="$OptionMaximumStockLoanRate"/>
      </OptionMaximumStockLoanRate>
      <OptionIncreasedCostOfStockBorrow>
        <xsl:value-of select="$OptionIncreasedCostOfStockBorrow"/>
      </OptionIncreasedCostOfStockBorrow>
      <OptionInitialStockLoanRate>
        <xsl:value-of select="$OptionInitialStockLoanRate"/>
      </OptionInitialStockLoanRate>
      <OptionIncreasedCostOfHedging>
        <xsl:value-of select="$OptionIncreasedCostOfHedging"/>
      </OptionIncreasedCostOfHedging>
      <OptionForeignOwnershipEvent>
        <xsl:value-of select="$OptionForeignOwnershipEvent"/>
      </OptionForeignOwnershipEvent>
      <OptionEntitlement>
        <xsl:value-of select="$OptionEntitlement"/>
      </OptionEntitlement>
      <ContractualDefinitions>
        <xsl:value-of select="$ContractualDefinitions"/>
      </ContractualDefinitions>
      <xsl:for-each select="$ContractualSupplement">
        <ContractualSupplement>
          <xsl:value-of select="."/>
        </ContractualSupplement>
      </xsl:for-each>
      <RestructuringCreditEvent>
        <xsl:value-of select="$RestructuringCreditEvent"/>
      </RestructuringCreditEvent>
      <CalculationAgentCity>
        <xsl:value-of select="$CalculationAgentCity"/>
      </CalculationAgentCity>
      <RefEntName>
        <xsl:value-of select="$RefEntName"/>
      </RefEntName>
      <RefEntStdId>
        <xsl:value-of select="$RefEntStdId"/>
      </RefEntStdId>
      <REROPairStdId>
        <xsl:value-of select="$REROPairStdId"/>
      </REROPairStdId>
      <RefOblRERole>
        <xsl:value-of select="$RefOblRERole"/>
      </RefOblRERole>
      <RefOblSecurityIdType>
        <xsl:value-of select="$RefOblSecurityIdType"/>
      </RefOblSecurityIdType>
      <RefOblSecurityId>
        <xsl:value-of select="$RefOblSecurityId"/>
      </RefOblSecurityId>
      <BloombergID>
        <xsl:value-of select="$BloombergID"/>
      </BloombergID>
      <RefOblMaturity>
        <xsl:value-of select="$RefOblMaturity"/>
      </RefOblMaturity>
      <RefOblCoupon>
        <xsl:value-of select="$RefOblCoupon"/>
      </RefOblCoupon>
      <RefOblPrimaryObligor>
        <xsl:value-of select="$RefOblPrimaryObligor"/>
      </RefOblPrimaryObligor>
      <BorrowerNames>
        <xsl:value-of select="$BorrowerNames"/>
      </BorrowerNames>
      <FacilityType>
        <xsl:value-of select="$FacilityType"/>
      </FacilityType>
      <CreditAgreementDate>
        <xsl:value-of select="$CreditAgreementDate"/>
      </CreditAgreementDate>
      <IsSecuredList>
        <xsl:value-of select="$IsSecuredList"/>
      </IsSecuredList>
      <DesignatedPriority>
        <xsl:value-of select="$DesignatedPriority"/>
      </DesignatedPriority>
      <OptionalEarlyTermination>
        <xsl:value-of select="$OptionalEarlyTermination"/>
      </OptionalEarlyTermination>
      <ReferencePrice>
        <xsl:value-of select="$ReferencePrice"/>
      </ReferencePrice>
      <ReferencePolicy>
        <xsl:value-of select="$ReferencePolicy"/>
      </ReferencePolicy>
      <PaymentDelay>
        <xsl:value-of select="$PaymentDelay"/>
      </PaymentDelay>
      <StepUpProvision>
        <xsl:value-of select="$StepUpProvision"/>
      </StepUpProvision>
      <WACCapInterestProvision>
        <xsl:value-of select="$WACCapInterestProvision"/>
      </WACCapInterestProvision>
      <InterestShortfallCapIndicator>
        <xsl:value-of select="$InterestShortfallCapIndicator"/>
      </InterestShortfallCapIndicator>
      <InterestShortfallCompounding>
        <xsl:value-of select="$InterestShortfallCompounding"/>
      </InterestShortfallCompounding>
      <InterestShortfallCapBasis>
        <xsl:value-of select="$InterestShortfallCapBasis"/>
      </InterestShortfallCapBasis>
      <InterestShortfallRateSource>
        <xsl:value-of select="$InterestShortfallRateSource"/>
      </InterestShortfallRateSource>
      <MortgagePaymentFrequency>
        <xsl:value-of select="$MortgagePaymentFrequency"/>
      </MortgagePaymentFrequency>
      <MortgageFinalMaturity>
        <xsl:value-of select="$MortgageFinalMaturity"/>
      </MortgageFinalMaturity>
      <MortgageOriginalAmount>
        <xsl:value-of select="$MortgageOriginalAmount"/>
      </MortgageOriginalAmount>
      <MortgageInitialFactor>
        <xsl:value-of select="$MortgageInitialFactor"/>
      </MortgageInitialFactor>
      <MortgageSector>
        <xsl:value-of select="$MortgageSector"/>
      </MortgageSector>
      <IndexName>
        <xsl:value-of select="$IndexName"/>
      </IndexName>
      <IndexId>
        <xsl:value-of select="$IndexId"/>
      </IndexId>
      <IndexSeries>
        <xsl:value-of select="$IndexSeries"/>
      </IndexSeries>
      <IndexVersion>
        <xsl:value-of select="$IndexVersion"/>
      </IndexVersion>
      <IndexAnnexDate>
        <xsl:value-of select="$IndexAnnexDate"/>
      </IndexAnnexDate>
      <IndexTradedRate>
        <xsl:value-of select="$IndexTradedRate"/>
      </IndexTradedRate>
      <UpfrontFee>
        <xsl:value-of select="$UpfrontFee"/>
      </UpfrontFee>
      <UpfrontFeeAmount>
        <xsl:value-of select="$UpfrontFeeAmount"/>
      </UpfrontFeeAmount>
      <UpfrontFeeDate>
        <xsl:value-of select="$UpfrontFeeDate"/>
      </UpfrontFeeDate>
      <UpfrontFeePayer>
        <xsl:value-of select="$UpfrontFeePayer"/>
      </UpfrontFeePayer>
      <AttachmentPoint>
        <xsl:value-of select="$AttachmentPoint"/>
      </AttachmentPoint>
      <ExhaustionPoint>
        <xsl:value-of select="$ExhaustionPoint"/>
      </ExhaustionPoint>
      <xsl:copy-of select="$AdditionalPayment"/>
      <EquityRic>
        <xsl:value-of select="$EquityRic"/>
      </EquityRic>
      <OptionQuantity>
        <xsl:value-of select="$OptionQuantity"/>
      </OptionQuantity>
      <OptionExpiryMonth>
        <xsl:value-of select="$OptionExpiryMonth"/>
      </OptionExpiryMonth>
      <OptionExpiryYear>
        <xsl:value-of select="$OptionExpiryYear"/>
      </OptionExpiryYear>
      <Price>
        <xsl:value-of select="$Price"/>
      </Price>
      <OptionStyle>
        <xsl:value-of select="$OptionStyle"/>
      </OptionStyle>
      <ExchangeLookAlike>
        <xsl:value-of select="$ExchangeLookAlike"/>
      </ExchangeLookAlike>
      <AdjustmentMethod>
        <xsl:value-of select="$AdjustmentMethod"/>
      </AdjustmentMethod>
      <RelatedExchange>
        <xsl:value-of select="$RelatedExchange"/>
      </RelatedExchange>
      <MasterConfirmationDate>
        <xsl:value-of select="$MasterConfirmationDate"/>
      </MasterConfirmationDate>
      <Multiplier>
        <xsl:value-of select="$Multiplier"/>
      </Multiplier>
      <SettlementCurrency>
        <xsl:value-of select="$SettlementCurrency"/>
      </SettlementCurrency>
      <SettlementCurrency_2>
        <xsl:value-of select="$SettlementCurrency_2"/>
      </SettlementCurrency_2>
      <SettlementDateOffset>
        <xsl:value-of select="$SettlementDateOffset"/>
      </SettlementDateOffset>
      <SettlementType>
        <xsl:value-of select="$SettlementType"/>
      </SettlementType>
      <xsl:if test="$SettlementDate">
		  <SettlementDate>
			<xsl:value-of select="$SettlementDate"/>      
		  </SettlementDate>
	   </xsl:if>
      <FxDeterminationMethod>
        <xsl:value-of select="$FxDeterminationMethod"/>
      </FxDeterminationMethod>
      <ReferencePriceSource>
        <xsl:value-of select="$ReferencePriceSource"/>
      </ReferencePriceSource>
      <ReferencePricePage>
        <xsl:value-of select="$ReferencePricePage"/>
      </ReferencePricePage>
      <ReferencePriceTime>
        <xsl:value-of select="$ReferencePriceTime"/>
      </ReferencePriceTime>
      <ReferencePriceCity>
        <xsl:value-of select="$ReferencePriceCity"/>
      </ReferencePriceCity>
      <ReferenceCurrency>
        <xsl:value-of select="$ReferenceCurrency"/>
      </ReferenceCurrency>
      <ReferenceCurrency_2>
        <xsl:value-of select="$ReferenceCurrency_2"/>
      </ReferenceCurrency_2>
      <DcRequired>
        <xsl:value-of select="$DcRequired"/>
      </DcRequired>
      <DcEventTypeA>
        <xsl:value-of select="$DcEventTypeA"/>
      </DcEventTypeA>
      <DcRic>
        <xsl:value-of select="$DcRic"/>
      </DcRic>
      <DcDescription>
        <xsl:value-of select="$DcDescription"/>
      </DcDescription>
      <DcExpiryMonth>
        <xsl:value-of select="$DcExpiryMonth"/>
      </DcExpiryMonth>
      <DcExpiryYear>
        <xsl:value-of select="$DcExpiryYear"/>
      </DcExpiryYear>
      <DcQuantity>
        <xsl:value-of select="$DcQuantity"/>
      </DcQuantity>
      <DcPrice>
        <xsl:value-of select="$DcPrice"/>
      </DcPrice>
      <DcCurrency>
        <xsl:value-of select="$DcCurrency"/>
      </DcCurrency>
      <DcDelta>
        <xsl:value-of select="$DcDelta"/>
      </DcDelta>
      <DcExpiryDate>
        <xsl:value-of select="$DcExpiryDate"/>
      </DcExpiryDate>
      <DcFuturesCode>
        <xsl:value-of select="$DcFuturesCode"/>
      </DcFuturesCode>
      <DcOffshoreCross>
        <xsl:value-of select="$DcOffshoreCross"/>
      </DcOffshoreCross>
      <DcOffshoreCrossLocation>
        <xsl:value-of select="$DcOffshoreCrossLocation"/>
      </DcOffshoreCrossLocation>
      <DcExchangeID>
        <xsl:value-of select="$DcExchangeID"/>
      </DcExchangeID>
      <DcDeltaOptionQuantity>
        <xsl:value-of select="$DcDeltaOptionQuantity"/>
      </DcDeltaOptionQuantity>
      <AveragingInOut>
        <xsl:value-of select="$AveragingInOut"/>
      </AveragingInOut>
      <xsl:copy-of select="$AveragingDateTimes"/>
      <MarketDisruption>
        <xsl:value-of select="$MarketDisruption"/>
      </MarketDisruption>
      <AveragingFrequency>
        <xsl:value-of select="$AveragingFrequency"/>
      </AveragingFrequency>
      <AveragingStartDate>
        <xsl:value-of select="$AveragingStartDate"/>
      </AveragingStartDate>
      <AveragingEndDate>
        <xsl:value-of select="$AveragingEndDate"/>
      </AveragingEndDate>
      <ReferenceFXRate>
        <xsl:value-of select="$ReferenceFXRate"/>
      </ReferenceFXRate>
      <HedgeLevel>
        <xsl:value-of select="$HedgeLevel"/>
      </HedgeLevel>
      <Basis>
        <xsl:value-of select="$Basis"/>
      </Basis>
      <ImpliedLevel>
        <xsl:value-of select="$ImpliedLevel"/>
      </ImpliedLevel>
      <PremiumPercent>
        <xsl:value-of select="$PremiumPercent"/>
      </PremiumPercent>
      <StrikePercent>
        <xsl:value-of select="$StrikePercent"/>
      </StrikePercent>
      <BaseNotional>
        <xsl:value-of select="$BaseNotional"/>
      </BaseNotional>
      <BreakOutTrade>
        <xsl:value-of select="$BreakOutTrade"/>
      </BreakOutTrade>
      <SplitCollateral>
        <xsl:value-of select="$SplitCollateral"/>
      </SplitCollateral>
      <OpenUnits>
        <xsl:value-of select="$OpenUnits"/>
      </OpenUnits>
      <DeclaredCashDividendPercentage>
        <xsl:value-of select="$DeclaredCashDividendPercentage"/>
      </DeclaredCashDividendPercentage>
      <DeclaredCashEquivalentDividendPercentage>
        <xsl:value-of select="$DeclaredCashEquivalentDividendPercentage"/>
      </DeclaredCashEquivalentDividendPercentage>
      <DividendPayer>
        <xsl:value-of select="$DividendPayer"/>
      </DividendPayer>
      <DividendReceiver>
        <xsl:value-of select="$DividendReceiver"/>
      </DividendReceiver>
      <xsl:copy-of select="$DividendPeriods"/>
      <SpecialDividends>
        <xsl:value-of select="$SpecialDividends"/>
      </SpecialDividends>
      <MaterialDividend>
        <xsl:value-of select="$MaterialDividend"/>
      </MaterialDividend>
      <FixedPayer>
        <xsl:value-of select="$FixedPayer"/>
      </FixedPayer>
      <FixedReceiver>
        <xsl:value-of select="$FixedReceiver"/>
      </FixedReceiver>
      <xsl:copy-of select="$FixedPeriods"/>
      <VegaNotional>
        <xsl:value-of select="$VegaNotional"/>
      </VegaNotional>
      <ExpectedN>
        <xsl:value-of select="$ExpectedN"/>
      </ExpectedN>
      <ExpectedNOverride>
        <xsl:value-of select="$ExpectedNOverride"/>
      </ExpectedNOverride>
      <VarianceAmount>
        <xsl:value-of select="$VarianceAmount"/>
      </VarianceAmount>
      <VarianceStrikePrice>
        <xsl:value-of select="$VarianceStrikePrice"/>
      </VarianceStrikePrice>
      <VolatilityStrikePrice>
        <xsl:value-of select="$VolatilityStrikePrice"/>
      </VolatilityStrikePrice>
      <VarianceCapIndicator>
        <xsl:value-of select="$VarianceCapIndicator"/>
      </VarianceCapIndicator>
      <VarianceCapFactor>
        <xsl:value-of select="$VarianceCapFactor"/>
      </VarianceCapFactor>
      <ObservationStartDate>
        <xsl:value-of select="$ObservationStartDate"/>
      </ObservationStartDate>
      <ValuationDate>
        <xsl:value-of select="$ValuationDate"/>
      </ValuationDate>
      <InitialSharePriceOrIndexLevel>
        <xsl:value-of select="$InitialSharePriceOrIndexLevel"/>
      </InitialSharePriceOrIndexLevel>
      <ClosingSharePriceOrClosingIndexLevelIndicator>
        <xsl:value-of select="$ClosingSharePriceOrClosingIndexLevelIndicator"/>
      </ClosingSharePriceOrClosingIndexLevelIndicator>
      <FuturesPriceValuation>
        <xsl:value-of select="$FuturesPriceValuation"/>
      </FuturesPriceValuation>
      <AllDividends>
        <xsl:value-of select="$AllDividends"/>
      </AllDividends>
      <SettlementCurrencyVegaNotional>
        <xsl:value-of select="$SettlementCurrencyVegaNotional"/>
      </SettlementCurrencyVegaNotional>
      <VegaFxRate>
        <xsl:value-of select="$VegaFxRate"/>
      </VegaFxRate>
      <xsl:copy-of select="$IndependentAmount"/>
      <xsl:copy-of select="$Brokerage"/>
      <SettlementRateOption>
        <xsl:value-of select="$SettlementRateOption"/>
      </SettlementRateOption>
      <SettlementRateOption_2>
        <xsl:value-of select="$SettlementRateOption_2"/>
      </SettlementRateOption_2>
      <FxFixingAdjustableDate>
        <xsl:value-of select="$FxFixingAdjustableDate"/>
      </FxFixingAdjustableDate>
      <FxFixingPeriod>
        <xsl:value-of select="$FxFixingPeriod"/>
      </FxFixingPeriod>
      <FxFixingDayConvention>
        <xsl:value-of select="$FxFixingDayConvention"/>
      </FxFixingDayConvention>
      <FxFixingCentres>
        <xsl:value-of select="$FxFixingCentres"/>
      </FxFixingCentres>
      <FxFixingPeriod_2>
        <xsl:value-of select="$FxFixingPeriod_2"/>
      </FxFixingPeriod_2>
      <FxFixingDayConvention_2>
        <xsl:value-of select="$FxFixingDayConvention_2"/>
      </FxFixingDayConvention_2>
      <FxFixingCentres_2>
        <xsl:value-of select="$FxFixingCentres_2"/>
      </FxFixingCentres_2>
      <CalcAgentA>
        <xsl:value-of select="$CalcAgentA"/>
      </CalcAgentA>
      <DefaultSettlementMethod>
        <xsl:value-of select="$DefaultSettlementMethod"/>
      </DefaultSettlementMethod>
      <SettlementPriceDefaultElectionMethod>
        <xsl:value-of select="$SettlementPriceDefaultElectionMethod"/>
      </SettlementPriceDefaultElectionMethod>
      <SettlementMethodElectionDate>
        <xsl:value-of select="$SettlementMethodElectionDate"/>
      </SettlementMethodElectionDate>
      <SettlementMethodElectingParty>
        <xsl:value-of select="$SettlementMethodElectingParty"/>
      </SettlementMethodElectingParty>
      <NotionalFutureValue>
        <xsl:value-of select="$NotionalFutureValue"/>
      </NotionalFutureValue>
      <xsl:copy-of select="$DispLegs"/>
      <xsl:copy-of select="$DispLegsSW"/>
      <BalanceOfPeriod>
        <xsl:value-of select="$BalanceOfPeriod"/>
      </BalanceOfPeriod>
      <BulletIndicator>
        <xsl:value-of select="$BulletIndicator"/>
      </BulletIndicator>
      <BulletFirstContractMonth>
        <xsl:value-of select="$BulletFirstContractMonth"/>
      </BulletFirstContractMonth>
      <BulletLastContractMonth>
        <xsl:value-of select="$BulletLastContractMonth"/>
      </BulletLastContractMonth>
      <BulletContractYear>
        <xsl:value-of select="$BulletContractYear"/>
      </BulletContractYear>
      <BulletContractTradingDay>
        <xsl:value-of select="$BulletContractTradingDay"/>
      </BulletContractTradingDay>
      <ClearingVenue>
        <xsl:value-of select="$ClearingVenue"/>
      </ClearingVenue>
      <ClientClearing>
        <xsl:value-of select="$ClientClearing"/>
      </ClientClearing>
      <ExternalInteropabilityId>
        <xsl:value-of select="$ExternalInteropabilityId"/>
      </ExternalInteropabilityId>
      <InteropNettingString>
        <xsl:value-of select="$InteropNettingString"/>
      </InteropNettingString>
      <AutoSendForClearing>
        <xsl:value-of select="$AutoSendForClearing"/>
      </AutoSendForClearing>
      <JFSAMandatoryClearingIndicator>
        <xsl:value-of select="$JFSAMandatoryClearingIndicator"/>
      </JFSAMandatoryClearingIndicator>
      <CFTCMandatoryClearingIndicator>
        <xsl:value-of select="$CFTCMandatoryClearingIndicator"/>
      </CFTCMandatoryClearingIndicator>
      <CFTCClearingExemptIndicator1PartyId>
        <xsl:value-of select="$CFTCClearingExemptIndicator1PartyId"/>
      </CFTCClearingExemptIndicator1PartyId>
      <CFTCClearingExemptIndicator1Value>
        <xsl:value-of select="$CFTCClearingExemptIndicator1Value"/>
      </CFTCClearingExemptIndicator1Value>
      <CFTCClearingExemptIndicator2PartyId>
        <xsl:value-of select="$CFTCClearingExemptIndicator2PartyId"/>
      </CFTCClearingExemptIndicator2PartyId>
      <CFTCClearingExemptIndicator2Value>
        <xsl:value-of select="$CFTCClearingExemptIndicator2Value"/>
      </CFTCClearingExemptIndicator2Value>
      <xsl:if test="$CFTCInterAffiliateExemption">
        <CFTCInterAffiliateExemption>
          <xsl:value-of select="$CFTCInterAffiliateExemption"/>
        </CFTCInterAffiliateExemption>
      </xsl:if>
      <PBEBTradeCFTCMandatoryClearingIndicator>
        <xsl:value-of select="$PBEBTradeCFTCMandatoryClearingIndicator"/>
      </PBEBTradeCFTCMandatoryClearingIndicator>
      <xsl:if test="$PBEBTradeJFSAMandatoryClearingIndicator">
        <PBEBTradeJFSAMandatoryClearingIndicator>
          <xsl:value-of select="$PBEBTradeJFSAMandatoryClearingIndicator"/>
        </PBEBTradeJFSAMandatoryClearingIndicator>
      </xsl:if>
      <PBEBTradeCFTCClearingExemptIndicator1PartyId>
        <xsl:value-of select="$PBEBTradeCFTCClearingExemptIndicator1PartyId"/>
      </PBEBTradeCFTCClearingExemptIndicator1PartyId>
      <PBEBTradeCFTCClearingExemptIndicator1Value>
        <xsl:value-of select="$PBEBTradeCFTCClearingExemptIndicator1Value"/>
      </PBEBTradeCFTCClearingExemptIndicator1Value>
      <PBEBTradeCFTCClearingExemptIndicator2PartyId>
        <xsl:value-of select="$PBEBTradeCFTCClearingExemptIndicator2PartyId"/>
      </PBEBTradeCFTCClearingExemptIndicator2PartyId>
      <PBEBTradeCFTCClearingExemptIndicator2Value>
        <xsl:value-of select="$PBEBTradeCFTCClearingExemptIndicator2Value"/>
      </PBEBTradeCFTCClearingExemptIndicator2Value>
      <xsl:if test="$PBEBTradeCFTCInterAffiliateExemption">
        <PBEBTradeCFTCInterAffiliateExemption>
          <xsl:value-of select="$PBEBTradeCFTCInterAffiliateExemption"/>
        </PBEBTradeCFTCInterAffiliateExemption>
      </xsl:if>
      <PBClientTradeCFTCMandatoryClearingIndicator>
        <xsl:value-of select="$PBClientTradeCFTCMandatoryClearingIndicator"/>
      </PBClientTradeCFTCMandatoryClearingIndicator>
      <xsl:if test="$PBClientTradeJFSAMandatoryClearingIndicator">
        <PBClientTradeJFSAMandatoryClearingIndicator>
          <xsl:value-of select="$PBClientTradeJFSAMandatoryClearingIndicator"/>
        </PBClientTradeJFSAMandatoryClearingIndicator>
      </xsl:if>
      <PBClientTradeCFTCClearingExemptIndicator1PartyId>
        <xsl:value-of select="$PBClientTradeCFTCClearingExemptIndicator1PartyId"/>
      </PBClientTradeCFTCClearingExemptIndicator1PartyId>
      <PBClientTradeCFTCClearingExemptIndicator1Value>
        <xsl:value-of select="$PBClientTradeCFTCClearingExemptIndicator1Value"/>
      </PBClientTradeCFTCClearingExemptIndicator1Value>
      <PBClientTradeCFTCClearingExemptIndicator2PartyId>
        <xsl:value-of select="$PBClientTradeCFTCClearingExemptIndicator2PartyId"/>
      </PBClientTradeCFTCClearingExemptIndicator2PartyId>
      <PBClientTradeCFTCClearingExemptIndicator2Value>
        <xsl:value-of select="$PBClientTradeCFTCClearingExemptIndicator2Value"/>
      </PBClientTradeCFTCClearingExemptIndicator2Value>
      <xsl:if test="$PBClientTradeCFTCInterAffiliateExemption">
        <PBClientTradeCFTCInterAffiliateExemption>
          <xsl:value-of select="$PBClientTradeCFTCInterAffiliateExemption"/>
        </PBClientTradeCFTCInterAffiliateExemption>
      </xsl:if>
      <ClearingHouseId>
        <xsl:value-of select="$ClearingHouseId"/>
      </ClearingHouseId>
      <IntendedClearingHouse>
        <xsl:value-of select="$IntendedClearingHouse"/>
      </IntendedClearingHouse>
      <TraderId>
        <xsl:value-of select="$TraderId"/>
      </TraderId>
      <TraderId_2>
        <xsl:value-of select="$TraderId_2"/>
      </TraderId_2>
      <xsl:if test="$ClientClearingBroker">
        <ClientClearingBroker>
          <xsl:value-of select="$ClientClearingBroker"/>
        </ClientClearingBroker>
      </xsl:if>
      <xsl:if test="$EBClearingBroker">
        <EBClearingBroker>
          <xsl:value-of select="$EBClearingBroker"/>
        </EBClearingBroker>
      </xsl:if>
      <xsl:if test="$PartyAClearingBroker">
        <PartyAClearingBroker>
          <xsl:value-of select="$PartyAClearingBroker"/>
        </PartyAClearingBroker>
      </xsl:if>
      <xsl:if test="$PartyBClearingBroker">
        <PartyBClearingBroker>
          <xsl:value-of select="$PartyBClearingBroker"/>
        </PartyBClearingBroker>
      </xsl:if>
      <DisplayPartyLE_Party>
        <xsl:value-of select="$DisplayPartyLE_Party"/>
      </DisplayPartyLE_Party>
      <DisplayPartyLE_Value>
        <xsl:value-of select="$DisplayPartyLE_Value"/>
      </DisplayPartyLE_Value>
      <ClearingNettingParty>
        <xsl:value-of select="$ClearingNettingParty"/>
      </ClearingNettingParty>
      <ClearingNettingString>
        <xsl:value-of select="$ClearingNettingString"/>
      </ClearingNettingString>
      <ClearingNettingParty_2>
        <xsl:value-of select="$ClearingNettingParty_2"/>
      </ClearingNettingParty_2>
      <ClearingNettingString_2>
        <xsl:value-of select="$ClearingNettingString_2"/>
      </ClearingNettingString_2>
      <xsl:if test="$CreditAcceptanceParty">
        <CreditAcceptanceParty>
          <xsl:value-of select="$CreditAcceptanceParty"/>
        </CreditAcceptanceParty>
      </xsl:if>
      <xsl:if test="$CreditAcceptanceIssuer">
        <CreditAcceptanceIssuer>
          <xsl:value-of select="$CreditAcceptanceIssuer"/>
        </CreditAcceptanceIssuer>
      </xsl:if>
      <xsl:if test="$CreditAcceptanceToken">
        <CreditAcceptanceToken>
          <xsl:value-of select="$CreditAcceptanceToken"/>
        </CreditAcceptanceToken>
      </xsl:if>
      <xsl:if test="$CreditAcceptanceParty_2">
        <CreditAcceptanceParty_2>
          <xsl:value-of select="$CreditAcceptanceParty_2"/>
        </CreditAcceptanceParty_2>
      </xsl:if>
      <xsl:if test="$CreditAcceptanceIssuer_2">
        <CreditAcceptanceIssuer_2>
          <xsl:value-of select="$CreditAcceptanceIssuer_2"/>
        </CreditAcceptanceIssuer_2>
      </xsl:if>
      <xsl:if test="$CreditAcceptanceToken_2">
        <CreditAcceptanceToken_2>
          <xsl:value-of select="$CreditAcceptanceToken_2"/>
        </CreditAcceptanceToken_2>
      </xsl:if>
      <CommodityReferencePrice>
        <xsl:value-of select="$CommodityReferencePrice"/>
      </CommodityReferencePrice>
      <CommodityReferencePrice_2>
        <xsl:value-of select="$CommodityReferencePrice_2"/>
      </CommodityReferencePrice_2>
      <CommonPricing>
        <xsl:value-of select="$CommonPricing"/>
      </CommonPricing>
      <DeliveryDates>
        <xsl:value-of select="$DeliveryDates"/>
      </DeliveryDates>
      <DeliveryDates_2>
        <xsl:value-of select="$DeliveryDates_2"/>
      </DeliveryDates_2>
      <DeliveryLocation>
        <xsl:value-of select="$DeliveryLocation"/>
      </DeliveryLocation>
      <FloatCalculationFrequency>
        <xsl:value-of select="$FloatCalculationFrequency"/>
      </FloatCalculationFrequency>
      <FloatCalculationFrequency_2>
        <xsl:value-of select="$FloatCalculationFrequency_2"/>
      </FloatCalculationFrequency_2>
      <PhysicalCommodity>
        <xsl:value-of select="$PhysicalCommodity"/>
      </PhysicalCommodity>
      <PhysicalElectricityProduct>
        <xsl:value-of select="$PhysicalElectricityProduct"/>
      </PhysicalElectricityProduct>
      <PhysicalElectricityForceMajeure>
        <xsl:value-of select="$PhysicalElectricityForceMajeure"/>
      </PhysicalElectricityForceMajeure>
      <PhysicalGasDeliveryType>
        <xsl:value-of select="$PhysicalGasDeliveryType"/>
      </PhysicalGasDeliveryType>
      <ForwardUnderlyer>
        <xsl:value-of select="$ForwardUnderlyer"/>
      </ForwardUnderlyer>
      <FuturesRollConvention>
        <xsl:value-of select="$FuturesRollConvention"/>
      </FuturesRollConvention>
      <FuturesRollConvention_2>
        <xsl:value-of select="$FuturesRollConvention_2"/>
      </FuturesRollConvention_2>
      <LoadShape>
        <xsl:value-of select="$LoadShape"/>
      </LoadShape>
      <LoadShape_2>
        <xsl:value-of select="$LoadShape_2"/>
      </LoadShape_2>
      <NotionalLots>
        <xsl:value-of select="$NotionalLots"/>
      </NotionalLots>
      <NotionalQuantity>
        <xsl:value-of select="$NotionalQuantity"/>
      </NotionalQuantity>
      <NotionalQuantity_2>
        <xsl:value-of select="$NotionalQuantity_2"/>
      </NotionalQuantity_2>
      <PricingDayType>
        <xsl:value-of select="$PricingDayType"/>
      </PricingDayType>
      <PricingDayType_2>
        <xsl:value-of select="$PricingDayType_2"/>
      </PricingDayType_2>
      <PricingFrequency>
        <xsl:value-of select="$PricingFrequency"/>
      </PricingFrequency>
      <PricingFrequency_2>
        <xsl:value-of select="$PricingFrequency_2"/>
      </PricingFrequency_2>
      <PricingHolidayCentres>
        <xsl:value-of select="$PricingHolidayCentres"/>
      </PricingHolidayCentres>
      <PricingHolidayCentres_2>
        <xsl:value-of select="$PricingHolidayCentres_2"/>
      </PricingHolidayCentres_2>
      <PricingLagInterval>
        <xsl:value-of select="$PricingLagInterval"/>
      </PricingLagInterval>
      <PricingLagInterval_2>
        <xsl:value-of select="$PricingLagInterval_2"/>
      </PricingLagInterval_2>
      <PricingLagSkipInterval>
        <xsl:value-of select="$PricingLagSkipInterval"/>
      </PricingLagSkipInterval>
      <PricingLagSkipInterval_2>
        <xsl:value-of select="$PricingLagSkipInterval_2"/>
      </PricingLagSkipInterval_2>
      <PricingRange>
        <xsl:value-of select="$PricingRange"/>
      </PricingRange>
      <PricingRange_2>
        <xsl:value-of select="$PricingRange_2"/>
      </PricingRange_2>
      <SettlementDaysConvention>
        <xsl:value-of select="$SettlementDaysConvention"/>
      </SettlementDaysConvention>
      <SettlementDaysType>
        <xsl:value-of select="$SettlementDaysType"/>
      </SettlementDaysType>
      <SpecifiedPrice>
        <xsl:value-of select="$SpecifiedPrice"/>
      </SpecifiedPrice>
      <SpecifiedPrice_2>
        <xsl:value-of select="$SpecifiedPrice_2"/>
      </SpecifiedPrice_2>
      <UnitFrequency>
        <xsl:value-of select="$UnitFrequency"/>
      </UnitFrequency>
      <Units>
        <xsl:value-of select="$Units"/>
      </Units>
      <Units_2>
        <xsl:value-of select="$Units_2"/>
      </Units_2>
      <ValueDate>
        <xsl:value-of select="$ValueDate"/>
      </ValueDate>
      <ModifiedEquityDelivery>
        <xsl:value-of select="$ModifiedEquityDelivery"/>
      </ModifiedEquityDelivery>
      <SettledEntityMatrixSource>
        <xsl:value-of select="$SettledEntityMatrixSource"/>
      </SettledEntityMatrixSource>
      <SettledEntityMatrixDate>
        <xsl:value-of select="$SettledEntityMatrixDate"/>
      </SettledEntityMatrixDate>
      <AdditionalTerms>
        <xsl:value-of select="$AdditionalTerms"/>
      </AdditionalTerms>
      <Rule15A-6>
        <xsl:value-of select="$Rule15A-6"/>
      </Rule15A-6>
      <xsl:copy-of select="$DFData"/>
      <xsl:copy-of select="$JFSAData"/>
      <xsl:copy-of select="$ESMAData"/>
      <xsl:copy-of select="$HKMAData"/>
      <xsl:copy-of select="$UniqueTradeIdentifier"/>
      <xsl:if test="$MidMarketPriceType">
        <MidMarketPriceType>
          <xsl:value-of select="$MidMarketPriceType"/>
        </MidMarketPriceType>
      </xsl:if>
      <xsl:if test="$MidMarketPriceValue">
        <MidMarketPriceValue>
          <xsl:value-of select="$MidMarketPriceValue"/>
        </MidMarketPriceValue>
      </xsl:if>
      <xsl:if test="$MidMarketPriceCurrency">
        <MidMarketPriceCurrency>
          <xsl:value-of select="$MidMarketPriceCurrency"/>
        </MidMarketPriceCurrency>
      </xsl:if>
      <xsl:if test="$IntentToBlankMidMarketCurrency">
        <IntentToBlankMidMarketCurrency>
          <xsl:value-of select="$IntentToBlankMidMarketCurrency"/>
        </IntentToBlankMidMarketCurrency>
      </xsl:if>
      <xsl:if test="$IntentToBlankMidMarketPrice">
        <IntentToBlankMidMarketPrice>
          <xsl:value-of select="$IntentToBlankMidMarketPrice"/>
        </IntentToBlankMidMarketPrice>
      </xsl:if>
      <xsl:if test="$EffectiveDate">
        <EffectiveDate>
          <xsl:value-of select="$EffectiveDate"/>
        </EffectiveDate>
      </xsl:if>
      <xsl:if test="$TerminationDate">
        <TerminationDate>
          <xsl:value-of select="$TerminationDate"/>
        </TerminationDate>
      </xsl:if>
      <xsl:if test="$DFEmbeddedOptionType">
        <DFEmbeddedOptionType>
          <xsl:value-of select="$DFEmbeddedOptionType"/>
        </DFEmbeddedOptionType>
      </xsl:if>
      <xsl:if test="$GenProdPrimaryAssetClass">
        <GenProdPrimaryAssetClass>
          <xsl:value-of select="$GenProdPrimaryAssetClass"/>
        </GenProdPrimaryAssetClass>
      </xsl:if>
      <xsl:if test="$GenProdSecondaryAssetClass">
        <GenProdSecondaryAssetClass>
          <xsl:value-of select="$GenProdSecondaryAssetClass"/>
        </GenProdSecondaryAssetClass>
      </xsl:if>
      <xsl:if test="$ProductId">
        <ProductId>
          <xsl:value-of select="$ProductId"/>
        </ProductId>
      </xsl:if>
      <xsl:if test="$OptionDirectionA">
        <OptionDirectionA>
          <xsl:value-of select="$OptionDirectionA"/>
        </OptionDirectionA>
      </xsl:if>
      <xsl:if test="$OptionPremium">
        <OptionPremium>
          <xsl:value-of select="$OptionPremium"/>
        </OptionPremium>
      </xsl:if>
      <xsl:if test="$OptionPremiumCurrency">
        <OptionPremiumCurrency>
          <xsl:value-of select="$OptionPremiumCurrency"/>
        </OptionPremiumCurrency>
      </xsl:if>
      <xsl:if test="$OptionStrike">
        <OptionStrike>
          <xsl:value-of select="$OptionStrike"/>
        </OptionStrike>
      </xsl:if>
      <xsl:if test="$OptionStrikeType">
        <OptionStrikeType>
          <xsl:value-of select="$OptionStrikeType"/>
        </OptionStrikeType>
      </xsl:if>
      <xsl:if test="$OptionStrikeCurrency">
        <OptionStrikeCurrency>
          <xsl:value-of select="$OptionStrikeCurrency"/>
        </OptionStrikeCurrency>
      </xsl:if>
      <xsl:if test="$FirstExerciseDate">
        <FirstExerciseDate>
          <xsl:value-of select="$FirstExerciseDate"/>
        </FirstExerciseDate>
      </xsl:if>
      <xsl:if test="$FloatingDayCountConvention">
        <FloatingDayCountConvention>
          <xsl:value-of select="$FloatingDayCountConvention"/>
        </FloatingDayCountConvention>
      </xsl:if>
      <xsl:if test="$DayCountConvention">
        <DayCountConvention>
          <xsl:value-of select="$DayCountConvention"/>
        </DayCountConvention>
      </xsl:if>
      <xsl:copy-of select="$GenProdUnderlyer"/>
      <xsl:copy-of select="$GenProdNotional"/>
      <xsl:if test="$ResetFrequency">
        <ResetFrequency>
          <xsl:value-of select="$ResetFrequency"/>
        </ResetFrequency>
      </xsl:if>
      <xsl:if test="$PaymentFrequency">
        <PaymentFrequency>
          <xsl:value-of select="$PaymentFrequency"/>
        </PaymentFrequency>
      </xsl:if>
      <xsl:copy-of select="$DayCountFraction"/>
      <xsl:if test="$AutoProcessing">
        <AutoProcessing>
          <xsl:value-of select="$AutoProcessing"/>
        </AutoProcessing>
      </xsl:if>
      <xsl:if test="$AnonymousTrade">
        <AnonymousTrade>
          <xsl:value-of select="$AnonymousTrade"/>
        </AnonymousTrade>
      </xsl:if>
      <xsl:if test="$OTVConfirmation">
        <OTVConfirmation>
          <xsl:value-of select="$OTVConfirmation"/>
        </OTVConfirmation>
      </xsl:if>
      <xsl:if test="$ClearingOutsideMW">
        <ClearingOutsideMW>
          <xsl:value-of select="$ClearingOutsideMW"/>
        </ClearingOutsideMW>
      </xsl:if>
      <xsl:if test="$ClearingOutsideMWStatus">
        <ClearingOutsideMWStatus>
          <xsl:value-of select="$ClearingOutsideMWStatus"/>
        </ClearingOutsideMWStatus>
      </xsl:if>
      <xsl:copy-of select="$PartyClearingDetails"/>
    </Trade>
  </xsl:template>
  <xsl:template name="lcl:Trade.Allocation">
    <xsl:param name="Payer" select="/.."/>
    <xsl:param name="Receiver" select="/.."/>
    <xsl:param name="Buyer" select="/.."/>
    <xsl:param name="Seller" select="/.."/>
    <xsl:param name="swbStreamReference" select="/.."/>
    <xsl:param name="AllocatedNotional" select="/.."/>
    <xsl:param name="AllocatedNumberOfOptions" select="/.."/>
    <xsl:param name="AllocatedVegaNotional" select="/.."/>
    <xsl:param name="AllocatedVarianceAmount" select="/.."/>
    <xsl:param name="AllocatedUnits" select="/.."/>
    <xsl:param name="AllocationIndependentAmount" select="/.."/>
    <xsl:param name="swbBrokerTradeId" select="/.."/>
    <xsl:param name="AllocationOtherPartyPayment" select="/.."/>
    <xsl:param name="AllocationClearingBroker" select="/.."/>
    <xsl:param name="AllocationPartyAClearingBroker" select="/.."/>
    <xsl:param name="AllocationPartyBClearingBroker" select="/.."/>
    <xsl:param name="AllocationNettingParty" select="/.."/>
    <xsl:param name="AllocationNettingString" select="/.."/>
    <xsl:param name="AllocationNettingParty_2" select="/.."/>
    <xsl:param name="AllocationNettingString_2" select="/.."/>
    <xsl:param name="AllocationCreditAcceptanceParty" select="/.."/>
    <xsl:param name="AllocationCreditAcceptanceIssuer" select="/.."/>
    <xsl:param name="AllocationCreditAcceptanceToken" select="/.."/>
    <xsl:param name="AllocationCreditAcceptanceParty_2" select="/.."/>
    <xsl:param name="AllocationCreditAcceptanceIssuer_2" select="/.."/>
    <xsl:param name="AllocationCreditAcceptanceToken_2" select="/.."/>
    <xsl:param name="ReportingAllocationData" select="/.."/>
    <Allocation>
      <xsl:choose>
        <xsl:when test="false() or $Payer or $Receiver">
          <Payer>
            <xsl:value-of select="$Payer"/>
          </Payer>
          <Receiver>
            <xsl:value-of select="$Receiver"/>
          </Receiver>
        </xsl:when>
        <xsl:when test="false() or $Buyer or $Seller">
          <Buyer>
            <xsl:value-of select="$Buyer"/>
          </Buyer>
          <Seller>
            <xsl:value-of select="$Seller"/>
          </Seller>
        </xsl:when>
        <xsl:otherwise>
          <xsl:message terminate="yes">No element specified for choice.</xsl:message>
        </xsl:otherwise>
      </xsl:choose>
      <swbStreamReference>
        <xsl:value-of select="$swbStreamReference"/>
      </swbStreamReference>
      <xsl:copy-of select="$AllocatedNotional"/>
      <AllocatedNumberOfOptions>
        <xsl:value-of select="$AllocatedNumberOfOptions"/>
      </AllocatedNumberOfOptions>
      <AllocatedVegaNotional>
        <xsl:value-of select="$AllocatedVegaNotional"/>
      </AllocatedVegaNotional>
      <AllocatedVarianceAmount>
        <xsl:value-of select="$AllocatedVarianceAmount"/>
      </AllocatedVarianceAmount>
      <AllocatedUnits>
        <xsl:value-of select="$AllocatedUnits"/>
      </AllocatedUnits>
      <xsl:copy-of select="$AllocationIndependentAmount"/>
      <swbBrokerTradeId>
        <xsl:value-of select="$swbBrokerTradeId"/>
      </swbBrokerTradeId>
      <xsl:copy-of select="$AllocationOtherPartyPayment"/>
      <xsl:copy-of select="$AllocationClearingBroker"/>
      <xsl:if test="$AllocationPartyAClearingBroker">
        <AllocationPartyAClearingBroker>
          <xsl:value-of select="$AllocationPartyAClearingBroker"/>
        </AllocationPartyAClearingBroker>
      </xsl:if>
      <xsl:if test="$AllocationPartyBClearingBroker">
        <AllocationPartyBClearingBroker>
          <xsl:value-of select="$AllocationPartyBClearingBroker"/>
        </AllocationPartyBClearingBroker>
      </xsl:if>
      <xsl:if test="$AllocationNettingParty">
        <AllocationNettingParty>
          <xsl:value-of select="$AllocationNettingParty"/>
        </AllocationNettingParty>
      </xsl:if>
      <xsl:if test="$AllocationNettingString">
        <AllocationNettingString>
          <xsl:value-of select="$AllocationNettingString"/>
        </AllocationNettingString>
      </xsl:if>
      <xsl:if test="$AllocationNettingParty_2">
        <AllocationNettingParty_2>
          <xsl:value-of select="$AllocationNettingParty_2"/>
        </AllocationNettingParty_2>
      </xsl:if>
      <xsl:if test="$AllocationNettingString_2">
        <AllocationNettingString_2>
          <xsl:value-of select="$AllocationNettingString_2"/>
        </AllocationNettingString_2>
      </xsl:if>
      <xsl:if test="$AllocationCreditAcceptanceParty">
        <AllocationCreditAcceptanceParty>
          <xsl:value-of select="$AllocationCreditAcceptanceParty"/>
        </AllocationCreditAcceptanceParty>
      </xsl:if>
      <xsl:if test="$AllocationCreditAcceptanceIssuer">
        <AllocationCreditAcceptanceIssuer>
          <xsl:value-of select="$AllocationCreditAcceptanceIssuer"/>
        </AllocationCreditAcceptanceIssuer>
      </xsl:if>
      <xsl:if test="$AllocationCreditAcceptanceToken">
        <AllocationCreditAcceptanceToken>
          <xsl:value-of select="$AllocationCreditAcceptanceToken"/>
        </AllocationCreditAcceptanceToken>
      </xsl:if>
      <xsl:if test="$AllocationCreditAcceptanceParty_2">
        <AllocationCreditAcceptanceParty_2>
          <xsl:value-of select="$AllocationCreditAcceptanceParty_2"/>
        </AllocationCreditAcceptanceParty_2>
      </xsl:if>
      <xsl:if test="$AllocationCreditAcceptanceIssuer_2">
        <AllocationCreditAcceptanceIssuer_2>
          <xsl:value-of select="$AllocationCreditAcceptanceIssuer_2"/>
        </AllocationCreditAcceptanceIssuer_2>
      </xsl:if>
      <xsl:if test="$AllocationCreditAcceptanceToken_2">
        <AllocationCreditAcceptanceToken_2>
          <xsl:value-of select="$AllocationCreditAcceptanceToken_2"/>
        </AllocationCreditAcceptanceToken_2>
      </xsl:if>
      <xsl:copy-of select="$ReportingAllocationData"/>
    </Allocation>
  </xsl:template>
  <xsl:template name="lcl:Trade.Allocation.AllocatedNotional">
    <xsl:param name="Currency" select="/.."/>
    <xsl:param name="Amount" select="/.."/>
    <AllocatedNotional>
      <Currency>
        <xsl:value-of select="$Currency"/>
      </Currency>
      <Amount>
        <xsl:value-of select="$Amount"/>
      </Amount>
    </AllocatedNotional>
  </xsl:template>
  <xsl:template name="lcl:Trade.Allocation.AllocationIndependentAmount">
    <xsl:param name="Payer" select="/.."/>
    <xsl:param name="Currency" select="/.."/>
    <xsl:param name="Amount" select="/.."/>
    <AllocationIndependentAmount>
      <Payer>
        <xsl:value-of select="$Payer"/>
      </Payer>
      <Currency>
        <xsl:value-of select="$Currency"/>
      </Currency>
      <Amount>
        <xsl:value-of select="$Amount"/>
      </Amount>
    </AllocationIndependentAmount>
  </xsl:template>
  <xsl:template name="lcl:Trade.Allocation.AllocationOtherPartyPayment">
    <xsl:param name="Payer" select="/.."/>
    <xsl:param name="Receiver" select="/.."/>
    <xsl:param name="Currency" select="/.."/>
    <xsl:param name="Amount" select="/.."/>
    <AllocationOtherPartyPayment>
      <Payer>
        <xsl:value-of select="$Payer"/>
      </Payer>
      <Receiver>
        <xsl:value-of select="$Receiver"/>
      </Receiver>
      <Currency>
        <xsl:value-of select="$Currency"/>
      </Currency>
      <Amount>
        <xsl:value-of select="$Amount"/>
      </Amount>
    </AllocationOtherPartyPayment>
  </xsl:template>
  <xsl:template name="lcl:Trade.Allocation.AllocationClearingBroker">
    <xsl:param name="ClientClearingBroker" select="/.."/>
    <xsl:param name="EBClearingBroker" select="/.."/>
    <AllocationClearingBroker>
      <ClientClearingBroker>
        <xsl:value-of select="$ClientClearingBroker"/>
      </ClientClearingBroker>
      <EBClearingBroker>
        <xsl:value-of select="$EBClearingBroker"/>
      </EBClearingBroker>
    </AllocationClearingBroker>
  </xsl:template>
  <xsl:template name="lcl:ReportingAllocationData">
    <xsl:param name="DFDataPresent" select="/.."/>
    <xsl:param name="USINamespace" select="/.."/>
    <xsl:param name="IntentToBlankUSINamespace" select="/.."/>
    <xsl:param name="USINamespacePrefix" select="/.."/>
    <xsl:param name="USI" select="/.."/>
    <xsl:param name="IntentToBlankUSI" select="/.."/>
    <xsl:param name="ObligatoryReporting" select="/.."/>
    <xsl:param name="ReportingCounterparty" select="/.."/>
    <xsl:param name="Collateralized" select="/.."/>
    <xsl:if test="$DFDataPresent">
      <DFDataPresent>
        <xsl:value-of select="$DFDataPresent"/>
      </DFDataPresent>
    </xsl:if>
    <xsl:if test="$USINamespace">
      <USINamespace>
        <xsl:value-of select="$USINamespace"/>
      </USINamespace>
    </xsl:if>
    <xsl:if test="$IntentToBlankUSINamespace">
      <IntentToBlankUSINamespace>
        <xsl:value-of select="$IntentToBlankUSINamespace"/>
      </IntentToBlankUSINamespace>
    </xsl:if>
    <xsl:if test="$USINamespacePrefix">
      <USINamespacePrefix>
        <xsl:value-of select="$USINamespacePrefix"/>
      </USINamespacePrefix>
    </xsl:if>
    <xsl:if test="$USI">
      <USI>
        <xsl:value-of select="$USI"/>
      </USI>
    </xsl:if>
    <xsl:if test="$IntentToBlankUSI">
      <IntentToBlankUSI>
        <xsl:value-of select="$IntentToBlankUSI"/>
      </IntentToBlankUSI>
    </xsl:if>
    <xsl:if test="$ObligatoryReporting">
      <ObligatoryReporting>
        <xsl:value-of select="$ObligatoryReporting"/>
      </ObligatoryReporting>
    </xsl:if>
    <xsl:if test="$ReportingCounterparty">
      <ReportingCounterparty>
        <xsl:value-of select="$ReportingCounterparty"/>
      </ReportingCounterparty>
    </xsl:if>
    <xsl:if test="$Collateralized">
      <Collateralized>
        <xsl:value-of select="$Collateralized"/>
      </Collateralized>
    </xsl:if>
  </xsl:template>
  <xsl:template name="lcl:Trade.Recipient">
    <xsl:param name="Id" select="/.."/>
    <xsl:param name="Party" select="/.."/>
    <xsl:param name="UserName" select="/.."/>
    <xsl:param name="TradingBook" select="/.."/>
    <xsl:param name="ExecutionMode" select="/.."/>
    <Recipient>
      <Id>
        <xsl:value-of select="$Id"/>
      </Id>
      <Party>
        <xsl:value-of select="$Party"/>
      </Party>
      <UserName>
        <xsl:value-of select="$UserName"/>
      </UserName>
      <TradingBook>
        <xsl:value-of select="$TradingBook"/>
      </TradingBook>
      <ExecutionMode>
        <xsl:value-of select="$ExecutionMode"/>
      </ExecutionMode>
    </Recipient>
  </xsl:template>
  <xsl:template name="lcl:Trade.PartyAId">
    <xsl:param name="content"/>
    <xsl:param name="id" select="/.."/>
    <PartyAId>
      <xsl:if test="$id">
        <xsl:attribute name="id">
          <xsl:value-of select="$id"/>
        </xsl:attribute>
      </xsl:if>
      <xsl:value-of select="$content"/>
    </PartyAId>
  </xsl:template>
  <xsl:template name="lcl:Trade.PartyBId">
    <xsl:param name="content"/>
    <xsl:param name="id" select="/.."/>
    <PartyBId>
      <xsl:if test="$id">
        <xsl:attribute name="id">
          <xsl:value-of select="$id"/>
        </xsl:attribute>
      </xsl:if>
      <xsl:value-of select="$content"/>
    </PartyBId>
  </xsl:template>
  <xsl:template name="lcl:Trade.PartyCId">
    <xsl:param name="content"/>
    <xsl:param name="id" select="/.."/>
    <PartyCId>
      <xsl:if test="$id">
        <xsl:attribute name="id">
          <xsl:value-of select="$id"/>
        </xsl:attribute>
      </xsl:if>
      <xsl:value-of select="$content"/>
    </PartyCId>
  </xsl:template>
  <xsl:template name="lcl:Trade.PartyDId">
    <xsl:param name="content"/>
    <xsl:param name="id" select="/.."/>
    <PartyDId>
      <xsl:if test="$id">
        <xsl:attribute name="id">
          <xsl:value-of select="$id"/>
        </xsl:attribute>
      </xsl:if>
      <xsl:value-of select="$content"/>
    </PartyDId>
  </xsl:template>
  <xsl:template name="lcl:Trade.PartyGId">
    <xsl:param name="content"/>
    <xsl:param name="id" select="/.."/>
    <PartyGId>
      <xsl:if test="$id">
        <xsl:attribute name="id">
          <xsl:value-of select="$id"/>
        </xsl:attribute>
      </xsl:if>
      <xsl:value-of select="$content"/>
    </PartyGId>
  </xsl:template>
  <xsl:template name="lcl:Trade.Premium">
    <xsl:param name="Currency" select="/.."/>
    <xsl:param name="Amount" select="/.."/>
    <xsl:param name="Date" select="/.."/>
    <Premium>
      <xsl:if test="$Currency">
        <Currency>
          <xsl:value-of select="$Currency"/>
        </Currency>
      </xsl:if>
      <Amount>
        <xsl:value-of select="$Amount"/>
      </Amount>
      <Date>
        <xsl:value-of select="$Date"/>
      </Date>
    </Premium>
  </xsl:template>
  <xsl:template name="lcl:Trade.AssociatedFuture">
    <xsl:param name="Party" select="/.."/>
    <xsl:param name="AssociatedFutureName" select="/.."/>
    <xsl:param name="AssociatedFutureQuantity" select="/.."/>
    <xsl:param name="AssociatedFutureMaturity" select="/.."/>
    <xsl:param name="AssociatedFutureDescription" select="/.."/>
    <xsl:param name="AssociatedFuturePrice" select="/.."/>
    <AssociatedFuture>
      <Party>
        <xsl:value-of select="$Party"/>
      </Party>
      <AssociatedFutureName>
        <xsl:value-of select="$AssociatedFutureName"/>
      </AssociatedFutureName>
      <AssociatedFutureQuantity>
        <xsl:value-of select="$AssociatedFutureQuantity"/>
      </AssociatedFutureQuantity>
      <AssociatedFutureMaturity>
        <xsl:value-of select="$AssociatedFutureMaturity"/>
      </AssociatedFutureMaturity>
      <AssociatedFutureDescription>
        <xsl:value-of select="$AssociatedFutureDescription"/>
      </AssociatedFutureDescription>
      <AssociatedFuturePrice>
        <xsl:value-of select="$AssociatedFuturePrice"/>
      </AssociatedFuturePrice>
    </AssociatedFuture>
  </xsl:template>
  <xsl:template name="lcl:Trade.AdditionalPayment">
    <xsl:param name="Payer" select="/.."/>
    <xsl:param name="Reason" select="/.."/>
    <xsl:param name="Currency" select="/.."/>
    <xsl:param name="Amount" select="/.."/>
    <xsl:param name="Date" select="/.."/>
    <xsl:param name="Convention" select="/.."/>
    <xsl:param name="Holidays" select="/.."/>
    <AdditionalPayment>
      <Payer>
        <xsl:value-of select="$Payer"/>
      </Payer>
      <Reason>
        <xsl:value-of select="$Reason"/>
      </Reason>
      <Currency>
        <xsl:value-of select="$Currency"/>
      </Currency>
      <Amount>
        <xsl:value-of select="$Amount"/>
      </Amount>
      <Date>
        <xsl:value-of select="$Date"/>
      </Date>
      <Convention>
        <xsl:value-of select="$Convention"/>
      </Convention>
      <Holidays>
        <xsl:value-of select="$Holidays"/>
      </Holidays>
    </AdditionalPayment>
  </xsl:template>
  <xsl:template name="lcl:Trade.AveragingDateTimes">
    <xsl:param name="AveragingDate" select="/.."/>
    <AveragingDateTimes>
      <xsl:for-each select="$AveragingDate">
        <AveragingDate>
          <xsl:value-of select="."/>
        </AveragingDate>
      </xsl:for-each>
    </AveragingDateTimes>
  </xsl:template>
  <xsl:template name="lcl:Trade.DividendPeriods">
    <xsl:param name="DividendPeriod" select="/.."/>
    <DividendPeriods>
      <xsl:copy-of select="$DividendPeriod"/>
    </DividendPeriods>
  </xsl:template>
  <xsl:template name="lcl:Trade.DividendPeriods.DividendPeriod">
    <xsl:param name="DividendPeriodId" select="/.."/>
    <xsl:param name="UnadjustedStartDate" select="/.."/>
    <xsl:param name="UnadjustedEndDate" select="/.."/>
    <xsl:param name="PaymentDateReference" select="/.."/>
    <xsl:param name="FixedStrike" select="/.."/>
    <xsl:param name="DividendValuationDateReference" select="/.."/>
    <xsl:param name="DividendValuationDate" select="/.."/>
    <DividendPeriod>
      <DividendPeriodId>
        <xsl:value-of select="$DividendPeriodId"/>
      </DividendPeriodId>
      <UnadjustedStartDate>
        <xsl:value-of select="$UnadjustedStartDate"/>
      </UnadjustedStartDate>
      <UnadjustedEndDate>
        <xsl:value-of select="$UnadjustedEndDate"/>
      </UnadjustedEndDate>
      <PaymentDateReference>
        <xsl:value-of select="$PaymentDateReference"/>
      </PaymentDateReference>
      <FixedStrike>
        <xsl:value-of select="$FixedStrike"/>
      </FixedStrike>
      <DividendValuationDateReference>
        <xsl:value-of select="$DividendValuationDateReference"/>
      </DividendValuationDateReference>
      <DividendValuationDate>
        <xsl:value-of select="$DividendValuationDate"/>
      </DividendValuationDate>
    </DividendPeriod>
  </xsl:template>
  <xsl:template name="lcl:Trade.FixedPeriods">
    <xsl:param name="FixedPayment" select="/.."/>
    <FixedPeriods>
      <xsl:copy-of select="$FixedPayment"/>
    </FixedPeriods>
  </xsl:template>
  <xsl:template name="lcl:Trade.FixedPeriods.FixedPayment">
    <xsl:param name="DivSwapFixedAmount" select="/.."/>
    <xsl:param name="DivSwapFixedDateOffset" select="/.."/>
    <xsl:param name="DivSwapFixedDateRelativeTo" select="/.."/>
    <FixedPayment>
      <DivSwapFixedAmount>
        <xsl:value-of select="$DivSwapFixedAmount"/>
      </DivSwapFixedAmount>
      <DivSwapFixedDateOffset>
        <xsl:value-of select="$DivSwapFixedDateOffset"/>
      </DivSwapFixedDateOffset>
      <DivSwapFixedDateRelativeTo>
        <xsl:value-of select="$DivSwapFixedDateRelativeTo"/>
      </DivSwapFixedDateRelativeTo>
    </FixedPayment>
  </xsl:template>
  <xsl:template name="lcl:Trade.IndependentAmount">
    <xsl:param name="Payer" select="/.."/>
    <xsl:param name="Currency" select="/.."/>
    <xsl:param name="Amount" select="/.."/>
    <xsl:param name="IndependentAmountPercentage" select="/.."/>
    <xsl:param name="Date" select="/.."/>
    <xsl:param name="Convention" select="/.."/>
    <xsl:param name="Holidays" select="/.."/>
    <IndependentAmount>
      <Payer>
        <xsl:value-of select="$Payer"/>
      </Payer>
      <Currency>
        <xsl:value-of select="$Currency"/>
      </Currency>
      <Amount>
        <xsl:value-of select="$Amount"/>
      </Amount>
      <xsl:if test="$IndependentAmountPercentage">
        <IndependentAmountPercentage>
          <xsl:value-of select="$IndependentAmountPercentage"/>
        </IndependentAmountPercentage>
      </xsl:if>
      <xsl:if test="$Date">
        <Date>
          <xsl:value-of select="$Date"/>
        </Date>
      </xsl:if>
      <xsl:if test="$Convention">
        <Convention>
          <xsl:value-of select="$Convention"/>
        </Convention>
      </xsl:if>
      <xsl:if test="$Holidays">
        <Holidays>
          <xsl:value-of select="$Holidays"/>
        </Holidays>
      </xsl:if>
    </IndependentAmount>
  </xsl:template>
  <xsl:template name="lcl:Trade.Brokerage">
    <xsl:param name="Payer" select="/.."/>
    <xsl:param name="Currency" select="/.."/>
    <xsl:param name="Amount" select="/.."/>
    <xsl:param name="Broker" select="/.."/>
    <xsl:param name="BrokerTradeId" select="/.."/>
    <Brokerage>
      <Payer>
        <xsl:value-of select="$Payer"/>
      </Payer>
      <Currency>
        <xsl:value-of select="$Currency"/>
      </Currency>
      <Amount>
        <xsl:value-of select="$Amount"/>
      </Amount>
      <Broker>
        <xsl:value-of select="$Broker"/>
      </Broker>
      <BrokerTradeId>
        <xsl:value-of select="$BrokerTradeId"/>
      </BrokerTradeId>
    </Brokerage>
  </xsl:template>
  <xsl:template name="lcl:Trade.DispLegs">
    <xsl:param name="DispLeg" select="/.."/>
    <DispLegs>
      <xsl:copy-of select="$DispLeg"/>
    </DispLegs>
  </xsl:template>
  <xsl:template name="lcl:Trade.DispLegs.DispLeg">
    <xsl:param name="DispLegId" select="/.."/>
    <xsl:param name="DispLegVersionId" select="/.."/>
    <xsl:param name="DispLegPayer" select="/.."/>
    <xsl:param name="DispLegReceiver" select="/.."/>
    <xsl:param name="DispEquityRic" select="/.."/>
    <xsl:param name="DispEquityRelEx" select="/.."/>
    <xsl:param name="DispVegaNotional" select="/.."/>
    <xsl:param name="DispExpectedN" select="/.."/>
    <xsl:param name="DispSettlementDateOffset" select="/.."/>
    <xsl:param name="DispVarianceAmount" select="/.."/>
    <xsl:param name="DispShareVarCurrency" select="/.."/>
    <xsl:param name="DispVarianceStrikePrice" select="/.."/>
    <xsl:param name="DispVarianceCapIndicator" select="/.."/>
    <xsl:param name="DispVarianceCapFactor" select="/.."/>
    <xsl:param name="DispVegaNotionalAmount" select="/.."/>
    <xsl:param name="DispObservationStartDate" select="/.."/>
    <xsl:param name="DispValuationDate" select="/.."/>
    <xsl:param name="DispInitialLevel" select="/.."/>
    <xsl:param name="DispClosingLevelIndicator" select="/.."/>
    <xsl:param name="DispFuturesPriceValuation" select="/.."/>
    <xsl:param name="DispAllDividends" select="/.."/>
    <DispLeg>
      <DispLegId>
        <xsl:value-of select="$DispLegId"/>
      </DispLegId>
      <DispLegVersionId>
        <xsl:value-of select="$DispLegVersionId"/>
      </DispLegVersionId>
      <DispLegPayer>
        <xsl:value-of select="$DispLegPayer"/>
      </DispLegPayer>
      <DispLegReceiver>
        <xsl:value-of select="$DispLegReceiver"/>
      </DispLegReceiver>
      <DispEquityRic>
        <xsl:value-of select="$DispEquityRic"/>
      </DispEquityRic>
      <DispEquityRelEx>
        <xsl:value-of select="$DispEquityRelEx"/>
      </DispEquityRelEx>
      <DispVegaNotional>
        <xsl:value-of select="$DispVegaNotional"/>
      </DispVegaNotional>
      <DispExpectedN>
        <xsl:value-of select="$DispExpectedN"/>
      </DispExpectedN>
      <DispSettlementDateOffset>
        <xsl:value-of select="$DispSettlementDateOffset"/>
      </DispSettlementDateOffset>
      <DispVarianceAmount>
        <xsl:value-of select="$DispVarianceAmount"/>
      </DispVarianceAmount>
      <DispShareVarCurrency>
        <xsl:value-of select="$DispShareVarCurrency"/>
      </DispShareVarCurrency>
      <DispVarianceStrikePrice>
        <xsl:value-of select="$DispVarianceStrikePrice"/>
      </DispVarianceStrikePrice>
      <DispVarianceCapIndicator>
        <xsl:value-of select="$DispVarianceCapIndicator"/>
      </DispVarianceCapIndicator>
      <DispVarianceCapFactor>
        <xsl:value-of select="$DispVarianceCapFactor"/>
      </DispVarianceCapFactor>
      <DispVegaNotionalAmount>
        <xsl:value-of select="$DispVegaNotionalAmount"/>
      </DispVegaNotionalAmount>
      <DispObservationStartDate>
        <xsl:value-of select="$DispObservationStartDate"/>
      </DispObservationStartDate>
      <DispValuationDate>
        <xsl:value-of select="$DispValuationDate"/>
      </DispValuationDate>
      <DispInitialLevel>
        <xsl:value-of select="$DispInitialLevel"/>
      </DispInitialLevel>
      <DispClosingLevelIndicator>
        <xsl:value-of select="$DispClosingLevelIndicator"/>
      </DispClosingLevelIndicator>
      <DispFuturesPriceValuation>
        <xsl:value-of select="$DispFuturesPriceValuation"/>
      </DispFuturesPriceValuation>
      <DispAllDividends>
        <xsl:value-of select="$DispAllDividends"/>
      </DispAllDividends>
    </DispLeg>
  </xsl:template>
  <xsl:template name="lcl:Trade.DispLegsSW">
    <xsl:param name="DispLegSW" select="/.."/>
    <DispLegsSW>
      <xsl:copy-of select="$DispLegSW"/>
    </DispLegsSW>
  </xsl:template>
  <xsl:template name="lcl:Trade.DispLegsSW.DispLegSW">
    <xsl:param name="DispCorrespondingLeg" select="/.."/>
    <xsl:param name="DispVolatilityStrikePrice" select="/.."/>
    <xsl:param name="DispHolidayDates" select="/.."/>
    <xsl:param name="DispExpectedNOverride" select="/.."/>
    <xsl:param name="DispShareWeight" select="/.."/>
    <DispLegSW>
      <DispCorrespondingLeg>
        <xsl:value-of select="$DispCorrespondingLeg"/>
      </DispCorrespondingLeg>
      <DispVolatilityStrikePrice>
        <xsl:value-of select="$DispVolatilityStrikePrice"/>
      </DispVolatilityStrikePrice>
      <DispHolidayDates>
        <xsl:value-of select="$DispHolidayDates"/>
      </DispHolidayDates>
      <DispExpectedNOverride>
        <xsl:value-of select="$DispExpectedNOverride"/>
      </DispExpectedNOverride>
      <DispShareWeight>
        <xsl:value-of select="$DispShareWeight"/>
      </DispShareWeight>
    </DispLegSW>
  </xsl:template>
  <xsl:template name="lcl:DFData">
    <xsl:param name="ExecutionType" select="/.."/>
    <xsl:param name="PriceNotationType" select="/.."/>
    <xsl:param name="PriceNotationValue" select="/.."/>
    <xsl:param name="PriceNotation" select="/.."/>
    <xsl:param name="AdditionalPriceNotationType" select="/.."/>
    <xsl:param name="AdditionalPriceNotationValue" select="/.."/>
    <xsl:param name="AdditionalPriceNotation" select="/.."/>
    <xsl:param name="DFDataPresent" select="/.."/>
    <xsl:param name="DFRegulatorType" select="/.."/>
    <xsl:param name="Route1Destination" select="/.."/>
    <xsl:param name="Route1Intermediary" select="/.."/>
    <xsl:param name="USINamespace" select="/.."/>
    <xsl:param name="IntentToBlankUSINamespace" select="/.."/>
    <xsl:param name="USINamespacePrefix" select="/.."/>
    <xsl:param name="USI" select="/.."/>
    <xsl:param name="IntentToBlankUSI" select="/.."/>
    <xsl:param name="ObligatoryReporting" select="/.."/>
    <xsl:param name="SecondaryAssetClass" select="/.."/>
    <xsl:param name="ReportingCounterparty" select="/.."/>
    <xsl:param name="DFClearingMandatory" select="/.."/>
    <xsl:param name="DFLargeSizeTrade" select="/.."/>
    <xsl:param name="PartyADFLargeSizeTrade" select="/.."/>
    <xsl:param name="PartyBDFLargeSizeTrade" select="/.."/>
    <xsl:param name="BlockUSINamespace" select="/.."/>
    <xsl:param name="IntentToBlankBlockUSINamespace" select="/.."/>
    <xsl:param name="BlockUSI" select="/.."/>
    <xsl:param name="IntentToBlankBlockUSI" select="/.."/>
    <xsl:param name="ClearingException" select="/.."/>
    <xsl:param name="Collateralized" select="/.."/>
    <xsl:param name="ConfirmationTime" select="/.."/>
    <xsl:param name="EmbeddedOption" select="/.."/>
    <xsl:param name="ExecutionTime" select="/.."/>
    <xsl:param name="ExecutionVenue" select="/.."/>
    <xsl:param name="GTRBulkProcessingID" select="/.."/>
    <xsl:param name="NonStandardFlag" select="/.."/>
    <xsl:param name="OffPlatformConfirmationType" select="/.."/>
    <xsl:param name="OffPlatformVerificationType" select="/.."/>
    <xsl:param name="PriceFormingEvent" select="/.."/>
    <xsl:param name="PrimaryAssetClass" select="/.."/>
    <xsl:param name="PriorUSINamespace" select="/.."/>
    <xsl:param name="IntentToBlankPriorUSINamespace" select="/.."/>
    <xsl:param name="PriorUSI" select="/.."/>
    <xsl:param name="IntentToBlankPriorUSI" select="/.."/>
    <xsl:param name="ProductIDType" select="/.."/>
    <xsl:param name="ProductIDValue" select="/.."/>
    <xsl:param name="ReportRT" select="/.."/>
    <xsl:param name="ReportPET" select="/.."/>
    <xsl:param name="ReportCONF" select="/.."/>
    <xsl:param name="PartyABlockUSINamespace" select="/.."/>
    <xsl:param name="PartyAIntentToBlankBlockUSINamespace" select="/.."/>
    <xsl:param name="PartyABlockUSI" select="/.."/>
    <xsl:param name="PartyAIntentToBlankBlockUSI" select="/.."/>
    <xsl:param name="PartyAClearingException" select="/.."/>
    <xsl:param name="PartyACollateralized" select="/.."/>
    <xsl:param name="PartyAConfirmationTime" select="/.."/>
    <xsl:param name="PartyAEmbeddedOption" select="/.."/>
    <xsl:param name="PartyAExecutionTime" select="/.."/>
    <xsl:param name="PartyAExecutionVenue" select="/.."/>
    <xsl:param name="PartyAGTRBulkProcessingID" select="/.."/>
    <xsl:param name="PartyANonStandardFlag" select="/.."/>
    <xsl:param name="PartyAOffPlatformConfirmationType" select="/.."/>
    <xsl:param name="PartyAOffPlatformVerificationType" select="/.."/>
    <xsl:param name="PartyAPriceFormingEvent" select="/.."/>
    <xsl:param name="PartyAPrimaryAssetClass" select="/.."/>
    <xsl:param name="PartyAPriorUSINamespace" select="/.."/>
    <xsl:param name="PartyAIntentToBlankPriorUSINamespace" select="/.."/>
    <xsl:param name="PartyAPriorUSI" select="/.."/>
    <xsl:param name="PartyAIntentToBlankPriorUSI" select="/.."/>
    <xsl:param name="PartyAProductIDType" select="/.."/>
    <xsl:param name="PartyAProductIDValue" select="/.."/>
    <xsl:param name="PartyBBlockUSINamespace" select="/.."/>
    <xsl:param name="PartyBIntentToBlankBlockUSINamespace" select="/.."/>
    <xsl:param name="PartyBBlockUSI" select="/.."/>
    <xsl:param name="PartyBIntentToBlankBlockUSI" select="/.."/>
    <xsl:param name="PartyBClearingException" select="/.."/>
    <xsl:param name="PartyBCollateralized" select="/.."/>
    <xsl:param name="PartyBConfirmationTime" select="/.."/>
    <xsl:param name="PartyBEmbeddedOption" select="/.."/>
    <xsl:param name="PartyBExecutionTime" select="/.."/>
    <xsl:param name="PartyBExecutionVenue" select="/.."/>
    <xsl:param name="PartyBGTRBulkProcessingID" select="/.."/>
    <xsl:param name="PartyBNonStandardFlag" select="/.."/>
    <xsl:param name="PartyBOffPlatformConfirmationType" select="/.."/>
    <xsl:param name="PartyBOffPlatformVerificationType" select="/.."/>
    <xsl:param name="PartyBPriceFormingEvent" select="/.."/>
    <xsl:param name="PartyBPrimaryAssetClass" select="/.."/>
    <xsl:param name="PartyBPriorUSINamespace" select="/.."/>
    <xsl:param name="PartyBIntentToBlankPriorUSINamespace" select="/.."/>
    <xsl:param name="PartyBPriorUSI" select="/.."/>
    <xsl:param name="PartyBIntentToBlankPriorUSI" select="/.."/>
    <xsl:param name="PartyBProductIDType" select="/.."/>
    <xsl:param name="PartyBProductIDValue" select="/.."/>
    <xsl:param name="PBClientExecutionType" select="/.."/>
    <xsl:param name="PBClientPriceNotationType" select="/.."/>
    <xsl:param name="PBClientPriceNotationValue" select="/.."/>
    <xsl:param name="PBClientAdditionalPriceNotationType" select="/.."/>
    <xsl:param name="PBClientAdditionalPriceNotationValue" select="/.."/>
    <xsl:param name="PBClientDFDataPresent" select="/.."/>
    <xsl:param name="PBClientDFRegulatorType" select="/.."/>
    <xsl:param name="PBClientRoute1Destination" select="/.."/>
    <xsl:param name="PBClientRoute1Intermediary" select="/.."/>
    <xsl:param name="PBClientUSINamespace" select="/.."/>
    <xsl:param name="PBClientIntentToBlankUSINamespace" select="/.."/>
    <xsl:param name="PBClientUSINamespacePrefix" select="/.."/>
    <xsl:param name="PBClientUSI" select="/.."/>
    <xsl:param name="PBClientIntentToBlankUSI" select="/.."/>
    <xsl:param name="PBClientObligatoryReporting" select="/.."/>
    <xsl:param name="PBClientSecondaryAssetClass" select="/.."/>
    <xsl:param name="PBClientReportingCounterparty" select="/.."/>
    <xsl:param name="PBClientDFClearingMandatory" select="/.."/>
    <xsl:param name="PBClientDFLargeSizeTrade" select="/.."/>
    <xsl:param name="PartyAPBClientDFLargeSizeTrade" select="/.."/>
    <xsl:param name="PartyBPBClientDFLargeSizeTrade" select="/.."/>
    <xsl:param name="PBClientBrokerBlockUSINamespace" select="/.."/>
    <xsl:param name="PBClientBrokerIntentToBlankBlockUSINamespace" select="/.."/>
    <xsl:param name="PBClientBrokerBlockUSI" select="/.."/>
    <xsl:param name="PBClientBrokerIntentToBlankBlockUSI" select="/.."/>
    <xsl:param name="PBClientBrokerClearingException" select="/.."/>
    <xsl:param name="PBClientBrokerCollateralized" select="/.."/>
    <xsl:param name="PBClientBrokerConfirmationTime" select="/.."/>
    <xsl:param name="PBClientBrokerEmbeddedOption" select="/.."/>
    <xsl:param name="PBClientBrokerExecutionTime" select="/.."/>
    <xsl:param name="PBClientBrokerExecutionVenue" select="/.."/>
    <xsl:param name="PBClientBrokerGTRBulkProcessingID" select="/.."/>
    <xsl:param name="PBClientBrokerNonStandardFlag" select="/.."/>
    <xsl:param name="PBClientBrokerOffPlatformConfirmationType" select="/.."/>
    <xsl:param name="PBClientBrokerOffPlatformVerificationType" select="/.."/>
    <xsl:param name="PBClientBrokerPrimaryAssetClass" select="/.."/>
    <xsl:param name="PBClientBrokerPriorUSINamespace" select="/.."/>
    <xsl:param name="PBClientBrokerIntentToBlankPriorUSINamespace" select="/.."/>
    <xsl:param name="PBClientBrokerPriorUSI" select="/.."/>
    <xsl:param name="PBClientBrokerIntentToBlankPriorUSI" select="/.."/>
    <xsl:param name="PBClientBrokerProductIDType" select="/.."/>
    <xsl:param name="PBClientBrokerProductIDValue" select="/.."/>
    <xsl:param name="PBClientBrokerReportPET" select="/.."/>
    <xsl:param name="PBClientBrokerReportCONF" select="/.."/>
    <xsl:param name="PBBlockUSINamespace" select="/.."/>
    <xsl:param name="PBIntentToBlankBlockUSINamespace" select="/.."/>
    <xsl:param name="PBBlockUSI" select="/.."/>
    <xsl:param name="PBIntentToBlankBlockUSI" select="/.."/>
    <xsl:param name="PBClearingException" select="/.."/>
    <xsl:param name="PBCollateralized" select="/.."/>
    <xsl:param name="PBConfirmationTime" select="/.."/>
    <xsl:param name="PBEmbeddedOption" select="/.."/>
    <xsl:param name="PBExecutionTime" select="/.."/>
    <xsl:param name="PBExecutionVenue" select="/.."/>
    <xsl:param name="PBGTRBulkProcessingID" select="/.."/>
    <xsl:param name="PBNonStandardFlag" select="/.."/>
    <xsl:param name="PBOffPlatformConfirmationType" select="/.."/>
    <xsl:param name="PBOffPlatformVerificationType" select="/.."/>
    <xsl:param name="PBPrimaryAssetClass" select="/.."/>
    <xsl:param name="PBPriorUSINamespace" select="/.."/>
    <xsl:param name="PBIntentToBlankPriorUSINamespace" select="/.."/>
    <xsl:param name="PBPriorUSI" select="/.."/>
    <xsl:param name="PBIntentToBlankPriorUSI" select="/.."/>
    <xsl:param name="PBProductIDType" select="/.."/>
    <xsl:param name="PBProductIDValue" select="/.."/>
    <xsl:param name="ClientBlockUSINamespace" select="/.."/>
    <xsl:param name="ClientIntentToBlankBlockUSINamespace" select="/.."/>
    <xsl:param name="ClientBlockUSI" select="/.."/>
    <xsl:param name="ClientIntentToBlankBlockUSI" select="/.."/>
    <xsl:param name="ClientClearingException" select="/.."/>
    <xsl:param name="ClientCollateralized" select="/.."/>
    <xsl:param name="ClientConfirmationTime" select="/.."/>
    <xsl:param name="ClientEmbeddedOption" select="/.."/>
    <xsl:param name="ClientExecutionTime" select="/.."/>
    <xsl:param name="ClientExecutionVenue" select="/.."/>
    <xsl:param name="ClientGTRBulkProcessingID" select="/.."/>
    <xsl:param name="ClientNonStandardFlag" select="/.."/>
    <xsl:param name="ClientOffPlatformConfirmationType" select="/.."/>
    <xsl:param name="ClientOffPlatformVerificationType" select="/.."/>
    <xsl:param name="ClientPrimaryAssetClass" select="/.."/>
    <xsl:param name="ClientPriorUSINamespace" select="/.."/>
    <xsl:param name="ClientIntentToBlankPriorUSINamespace" select="/.."/>
    <xsl:param name="ClientPriorUSI" select="/.."/>
    <xsl:param name="ClientIntentToBlankPriorUSI" select="/.."/>
    <xsl:param name="ClientProductIDType" select="/.."/>
    <xsl:param name="ClientProductIDValue" select="/.."/>
    <xsl:if test="$ExecutionType">
      <ExecutionType>
        <xsl:value-of select="$ExecutionType"/>
      </ExecutionType>
    </xsl:if>
    <xsl:if test="$PriceNotationType">
      <PriceNotationType>
        <xsl:value-of select="$PriceNotationType"/>
      </PriceNotationType>
    </xsl:if>
    <xsl:if test="$PriceNotationValue">
      <PriceNotationValue>
        <xsl:value-of select="$PriceNotationValue"/>
      </PriceNotationValue>
    </xsl:if>
    <xsl:copy-of select="$PriceNotation"/>
    <xsl:if test="$AdditionalPriceNotationType">
      <AdditionalPriceNotationType>
        <xsl:value-of select="$AdditionalPriceNotationType"/>
      </AdditionalPriceNotationType>
    </xsl:if>
    <xsl:if test="$AdditionalPriceNotationValue">
      <AdditionalPriceNotationValue>
        <xsl:value-of select="$AdditionalPriceNotationValue"/>
      </AdditionalPriceNotationValue>
    </xsl:if>
    <xsl:copy-of select="$AdditionalPriceNotation"/>
    <xsl:if test="$DFDataPresent">
      <DFDataPresent>
        <xsl:value-of select="$DFDataPresent"/>
      </DFDataPresent>
    </xsl:if>
    <xsl:if test="$DFRegulatorType">
      <DFRegulatorType>
        <xsl:value-of select="$DFRegulatorType"/>
      </DFRegulatorType>
    </xsl:if>
    <xsl:if test="$Route1Destination">
      <Route1Destination>
        <xsl:value-of select="$Route1Destination"/>
      </Route1Destination>
    </xsl:if>
    <xsl:if test="$Route1Intermediary">
      <Route1Intermediary>
        <xsl:value-of select="$Route1Intermediary"/>
      </Route1Intermediary>
    </xsl:if>
    <xsl:if test="$USINamespace">
      <USINamespace>
        <xsl:value-of select="$USINamespace"/>
      </USINamespace>
    </xsl:if>
    <xsl:if test="$IntentToBlankUSINamespace">
      <IntentToBlankUSINamespace>
        <xsl:value-of select="$IntentToBlankUSINamespace"/>
      </IntentToBlankUSINamespace>
    </xsl:if>
    <xsl:if test="$USINamespacePrefix">
      <USINamespacePrefix>
        <xsl:value-of select="$USINamespacePrefix"/>
      </USINamespacePrefix>
    </xsl:if>
    <xsl:if test="$USI">
      <USI>
        <xsl:value-of select="$USI"/>
      </USI>
    </xsl:if>
    <xsl:if test="$IntentToBlankUSI">
      <IntentToBlankUSI>
        <xsl:value-of select="$IntentToBlankUSI"/>
      </IntentToBlankUSI>
    </xsl:if>
    <xsl:if test="$ObligatoryReporting">
      <ObligatoryReporting>
        <xsl:value-of select="$ObligatoryReporting"/>
      </ObligatoryReporting>
    </xsl:if>
    <xsl:if test="$SecondaryAssetClass">
      <SecondaryAssetClass>
        <xsl:value-of select="$SecondaryAssetClass"/>
      </SecondaryAssetClass>
    </xsl:if>
    <xsl:if test="$ReportingCounterparty">
      <ReportingCounterparty>
        <xsl:value-of select="$ReportingCounterparty"/>
      </ReportingCounterparty>
    </xsl:if>
    <xsl:if test="$DFClearingMandatory">
      <DFClearingMandatory>
        <xsl:value-of select="$DFClearingMandatory"/>
      </DFClearingMandatory>
    </xsl:if>
    <xsl:if test="$DFLargeSizeTrade">
      <DFLargeSizeTrade>
        <xsl:value-of select="$DFLargeSizeTrade"/>
      </DFLargeSizeTrade>
    </xsl:if>
    <xsl:if test="$PartyADFLargeSizeTrade">
      <PartyADFLargeSizeTrade>
        <xsl:value-of select="$PartyADFLargeSizeTrade"/>
      </PartyADFLargeSizeTrade>
    </xsl:if>
    <xsl:if test="$PartyBDFLargeSizeTrade">
      <PartyBDFLargeSizeTrade>
        <xsl:value-of select="$PartyBDFLargeSizeTrade"/>
      </PartyBDFLargeSizeTrade>
    </xsl:if>
    <xsl:if test="$BlockUSINamespace">
      <BlockUSINamespace>
        <xsl:value-of select="$BlockUSINamespace"/>
      </BlockUSINamespace>
    </xsl:if>
    <xsl:if test="$IntentToBlankBlockUSINamespace">
      <IntentToBlankBlockUSINamespace>
        <xsl:value-of select="$IntentToBlankBlockUSINamespace"/>
      </IntentToBlankBlockUSINamespace>
    </xsl:if>
    <xsl:if test="$BlockUSI">
      <BlockUSI>
        <xsl:value-of select="$BlockUSI"/>
      </BlockUSI>
    </xsl:if>
    <xsl:if test="$IntentToBlankBlockUSI">
      <IntentToBlankBlockUSI>
        <xsl:value-of select="$IntentToBlankBlockUSI"/>
      </IntentToBlankBlockUSI>
    </xsl:if>
    <xsl:if test="$ClearingException">
      <ClearingException>
        <xsl:value-of select="$ClearingException"/>
      </ClearingException>
    </xsl:if>
    <xsl:if test="$Collateralized">
      <Collateralized>
        <xsl:value-of select="$Collateralized"/>
      </Collateralized>
    </xsl:if>
    <xsl:if test="$ConfirmationTime">
      <ConfirmationTime>
        <xsl:value-of select="$ConfirmationTime"/>
      </ConfirmationTime>
    </xsl:if>
    <xsl:if test="$EmbeddedOption">
      <EmbeddedOption>
        <xsl:value-of select="$EmbeddedOption"/>
      </EmbeddedOption>
    </xsl:if>
    <xsl:if test="$ExecutionTime">
      <ExecutionTime>
        <xsl:value-of select="$ExecutionTime"/>
      </ExecutionTime>
    </xsl:if>
    <xsl:if test="$ExecutionVenue">
      <ExecutionVenue>
        <xsl:value-of select="$ExecutionVenue"/>
      </ExecutionVenue>
    </xsl:if>
    <xsl:if test="$GTRBulkProcessingID">
      <GTRBulkProcessingID>
        <xsl:value-of select="$GTRBulkProcessingID"/>
      </GTRBulkProcessingID>
    </xsl:if>
    <xsl:if test="$NonStandardFlag">
      <NonStandardFlag>
        <xsl:value-of select="$NonStandardFlag"/>
      </NonStandardFlag>
    </xsl:if>
    <xsl:if test="$OffPlatformConfirmationType">
      <OffPlatformConfirmationType>
        <xsl:value-of select="$OffPlatformConfirmationType"/>
      </OffPlatformConfirmationType>
    </xsl:if>
    <xsl:if test="$OffPlatformVerificationType">
      <OffPlatformVerificationType>
        <xsl:value-of select="$OffPlatformVerificationType"/>
      </OffPlatformVerificationType>
    </xsl:if>
    <xsl:if test="$PriceFormingEvent">
      <PriceFormingEvent>
        <xsl:value-of select="$PriceFormingEvent"/>
      </PriceFormingEvent>
    </xsl:if>
    <xsl:if test="$PrimaryAssetClass">
      <PrimaryAssetClass>
        <xsl:value-of select="$PrimaryAssetClass"/>
      </PrimaryAssetClass>
    </xsl:if>
    <xsl:if test="$PriorUSINamespace">
      <PriorUSINamespace>
        <xsl:value-of select="$PriorUSINamespace"/>
      </PriorUSINamespace>
    </xsl:if>
    <xsl:if test="$IntentToBlankPriorUSINamespace">
      <IntentToBlankPriorUSINamespace>
        <xsl:value-of select="$IntentToBlankPriorUSINamespace"/>
      </IntentToBlankPriorUSINamespace>
    </xsl:if>
    <xsl:if test="$PriorUSI">
      <PriorUSI>
        <xsl:value-of select="$PriorUSI"/>
      </PriorUSI>
    </xsl:if>
    <xsl:if test="$IntentToBlankPriorUSI">
      <IntentToBlankPriorUSI>
        <xsl:value-of select="$IntentToBlankPriorUSI"/>
      </IntentToBlankPriorUSI>
    </xsl:if>
    <xsl:if test="$ProductIDType">
      <ProductIDType>
        <xsl:value-of select="$ProductIDType"/>
      </ProductIDType>
    </xsl:if>
    <xsl:if test="$ProductIDValue">
      <ProductIDValue>
        <xsl:value-of select="$ProductIDValue"/>
      </ProductIDValue>
    </xsl:if>
    <xsl:if test="$ReportRT">
      <ReportRT>
        <xsl:value-of select="$ReportRT"/>
      </ReportRT>
    </xsl:if>
    <xsl:if test="$ReportPET">
      <ReportPET>
        <xsl:value-of select="$ReportPET"/>
      </ReportPET>
    </xsl:if>
    <xsl:if test="$ReportCONF">
      <ReportCONF>
        <xsl:value-of select="$ReportCONF"/>
      </ReportCONF>
    </xsl:if>
    <xsl:if test="$PartyABlockUSINamespace">
      <PartyABlockUSINamespace>
        <xsl:value-of select="$PartyABlockUSINamespace"/>
      </PartyABlockUSINamespace>
    </xsl:if>
    <xsl:if test="$PartyAIntentToBlankBlockUSINamespace">
      <PartyAIntentToBlankBlockUSINamespace>
        <xsl:value-of select="$PartyAIntentToBlankBlockUSINamespace"/>
      </PartyAIntentToBlankBlockUSINamespace>
    </xsl:if>
    <xsl:if test="$PartyABlockUSI">
      <PartyABlockUSI>
        <xsl:value-of select="$PartyABlockUSI"/>
      </PartyABlockUSI>
    </xsl:if>
    <xsl:if test="$PartyAIntentToBlankBlockUSI">
      <PartyAIntentToBlankBlockUSI>
        <xsl:value-of select="$PartyAIntentToBlankBlockUSI"/>
      </PartyAIntentToBlankBlockUSI>
    </xsl:if>
    <xsl:if test="$PartyAClearingException">
      <PartyAClearingException>
        <xsl:value-of select="$PartyAClearingException"/>
      </PartyAClearingException>
    </xsl:if>
    <xsl:if test="$PartyACollateralized">
      <PartyACollateralized>
        <xsl:value-of select="$PartyACollateralized"/>
      </PartyACollateralized>
    </xsl:if>
    <xsl:if test="$PartyAConfirmationTime">
      <PartyAConfirmationTime>
        <xsl:value-of select="$PartyAConfirmationTime"/>
      </PartyAConfirmationTime>
    </xsl:if>
    <xsl:if test="$PartyAEmbeddedOption">
      <PartyAEmbeddedOption>
        <xsl:value-of select="$PartyAEmbeddedOption"/>
      </PartyAEmbeddedOption>
    </xsl:if>
    <xsl:if test="$PartyAExecutionTime">
      <PartyAExecutionTime>
        <xsl:value-of select="$PartyAExecutionTime"/>
      </PartyAExecutionTime>
    </xsl:if>
    <xsl:if test="$PartyAExecutionVenue">
      <PartyAExecutionVenue>
        <xsl:value-of select="$PartyAExecutionVenue"/>
      </PartyAExecutionVenue>
    </xsl:if>
    <xsl:if test="$PartyAGTRBulkProcessingID">
      <PartyAGTRBulkProcessingID>
        <xsl:value-of select="$PartyAGTRBulkProcessingID"/>
      </PartyAGTRBulkProcessingID>
    </xsl:if>
    <xsl:if test="$PartyANonStandardFlag">
      <PartyANonStandardFlag>
        <xsl:value-of select="$PartyANonStandardFlag"/>
      </PartyANonStandardFlag>
    </xsl:if>
    <xsl:if test="$PartyAOffPlatformConfirmationType">
      <PartyAOffPlatformConfirmationType>
        <xsl:value-of select="$PartyAOffPlatformConfirmationType"/>
      </PartyAOffPlatformConfirmationType>
    </xsl:if>
    <xsl:if test="$PartyAOffPlatformVerificationType">
      <PartyAOffPlatformVerificationType>
        <xsl:value-of select="$PartyAOffPlatformVerificationType"/>
      </PartyAOffPlatformVerificationType>
    </xsl:if>
    <xsl:if test="$PartyAPriceFormingEvent">
      <PartyAPriceFormingEvent>
        <xsl:value-of select="$PartyAPriceFormingEvent"/>
      </PartyAPriceFormingEvent>
    </xsl:if>
    <xsl:if test="$PartyAPrimaryAssetClass">
      <PartyAPrimaryAssetClass>
        <xsl:value-of select="$PartyAPrimaryAssetClass"/>
      </PartyAPrimaryAssetClass>
    </xsl:if>
    <xsl:if test="$PartyAPriorUSINamespace">
      <PartyAPriorUSINamespace>
        <xsl:value-of select="$PartyAPriorUSINamespace"/>
      </PartyAPriorUSINamespace>
    </xsl:if>
    <xsl:if test="$PartyAIntentToBlankPriorUSINamespace">
      <PartyAIntentToBlankPriorUSINamespace>
        <xsl:value-of select="$PartyAIntentToBlankPriorUSINamespace"/>
      </PartyAIntentToBlankPriorUSINamespace>
    </xsl:if>
    <xsl:if test="$PartyAPriorUSI">
      <PartyAPriorUSI>
        <xsl:value-of select="$PartyAPriorUSI"/>
      </PartyAPriorUSI>
    </xsl:if>
    <xsl:if test="$PartyAIntentToBlankPriorUSI">
      <PartyAIntentToBlankPriorUSI>
        <xsl:value-of select="$PartyAIntentToBlankPriorUSI"/>
      </PartyAIntentToBlankPriorUSI>
    </xsl:if>
    <xsl:if test="$PartyAProductIDType">
      <PartyAProductIDType>
        <xsl:value-of select="$PartyAProductIDType"/>
      </PartyAProductIDType>
    </xsl:if>
    <xsl:if test="$PartyAProductIDValue">
      <PartyAProductIDValue>
        <xsl:value-of select="$PartyAProductIDValue"/>
      </PartyAProductIDValue>
    </xsl:if>
    <xsl:if test="$PartyBBlockUSINamespace">
      <PartyBBlockUSINamespace>
        <xsl:value-of select="$PartyBBlockUSINamespace"/>
      </PartyBBlockUSINamespace>
    </xsl:if>
    <xsl:if test="$PartyBIntentToBlankBlockUSINamespace">
      <PartyBIntentToBlankBlockUSINamespace>
        <xsl:value-of select="$PartyBIntentToBlankBlockUSINamespace"/>
      </PartyBIntentToBlankBlockUSINamespace>
    </xsl:if>
    <xsl:if test="$PartyBBlockUSI">
      <PartyBBlockUSI>
        <xsl:value-of select="$PartyBBlockUSI"/>
      </PartyBBlockUSI>
    </xsl:if>
    <xsl:if test="$PartyBIntentToBlankBlockUSI">
      <PartyBIntentToBlankBlockUSI>
        <xsl:value-of select="$PartyBIntentToBlankBlockUSI"/>
      </PartyBIntentToBlankBlockUSI>
    </xsl:if>
    <xsl:if test="$PartyBClearingException">
      <PartyBClearingException>
        <xsl:value-of select="$PartyBClearingException"/>
      </PartyBClearingException>
    </xsl:if>
    <xsl:if test="$PartyBCollateralized">
      <PartyBCollateralized>
        <xsl:value-of select="$PartyBCollateralized"/>
      </PartyBCollateralized>
    </xsl:if>
    <xsl:if test="$PartyBConfirmationTime">
      <PartyBConfirmationTime>
        <xsl:value-of select="$PartyBConfirmationTime"/>
      </PartyBConfirmationTime>
    </xsl:if>
    <xsl:if test="$PartyBEmbeddedOption">
      <PartyBEmbeddedOption>
        <xsl:value-of select="$PartyBEmbeddedOption"/>
      </PartyBEmbeddedOption>
    </xsl:if>
    <xsl:if test="$PartyBExecutionTime">
      <PartyBExecutionTime>
        <xsl:value-of select="$PartyBExecutionTime"/>
      </PartyBExecutionTime>
    </xsl:if>
    <xsl:if test="$PartyBExecutionVenue">
      <PartyBExecutionVenue>
        <xsl:value-of select="$PartyBExecutionVenue"/>
      </PartyBExecutionVenue>
    </xsl:if>
    <xsl:if test="$PartyBGTRBulkProcessingID">
      <PartyBGTRBulkProcessingID>
        <xsl:value-of select="$PartyBGTRBulkProcessingID"/>
      </PartyBGTRBulkProcessingID>
    </xsl:if>
    <xsl:if test="$PartyBNonStandardFlag">
      <PartyBNonStandardFlag>
        <xsl:value-of select="$PartyBNonStandardFlag"/>
      </PartyBNonStandardFlag>
    </xsl:if>
    <xsl:if test="$PartyBOffPlatformConfirmationType">
      <PartyBOffPlatformConfirmationType>
        <xsl:value-of select="$PartyBOffPlatformConfirmationType"/>
      </PartyBOffPlatformConfirmationType>
    </xsl:if>
    <xsl:if test="$PartyBOffPlatformVerificationType">
      <PartyBOffPlatformVerificationType>
        <xsl:value-of select="$PartyBOffPlatformVerificationType"/>
      </PartyBOffPlatformVerificationType>
    </xsl:if>
    <xsl:if test="$PartyBPriceFormingEvent">
      <PartyBPriceFormingEvent>
        <xsl:value-of select="$PartyBPriceFormingEvent"/>
      </PartyBPriceFormingEvent>
    </xsl:if>
    <xsl:if test="$PartyBPrimaryAssetClass">
      <PartyBPrimaryAssetClass>
        <xsl:value-of select="$PartyBPrimaryAssetClass"/>
      </PartyBPrimaryAssetClass>
    </xsl:if>
    <xsl:if test="$PartyBPriorUSINamespace">
      <PartyBPriorUSINamespace>
        <xsl:value-of select="$PartyBPriorUSINamespace"/>
      </PartyBPriorUSINamespace>
    </xsl:if>
    <xsl:if test="$PartyBIntentToBlankPriorUSINamespace">
      <PartyBIntentToBlankPriorUSINamespace>
        <xsl:value-of select="$PartyBIntentToBlankPriorUSINamespace"/>
      </PartyBIntentToBlankPriorUSINamespace>
    </xsl:if>
    <xsl:if test="$PartyBPriorUSI">
      <PartyBPriorUSI>
        <xsl:value-of select="$PartyBPriorUSI"/>
      </PartyBPriorUSI>
    </xsl:if>
    <xsl:if test="$PartyBIntentToBlankPriorUSI">
      <PartyBIntentToBlankPriorUSI>
        <xsl:value-of select="$PartyBIntentToBlankPriorUSI"/>
      </PartyBIntentToBlankPriorUSI>
    </xsl:if>
    <xsl:if test="$PartyBProductIDType">
      <PartyBProductIDType>
        <xsl:value-of select="$PartyBProductIDType"/>
      </PartyBProductIDType>
    </xsl:if>
    <xsl:if test="$PartyBProductIDValue">
      <PartyBProductIDValue>
        <xsl:value-of select="$PartyBProductIDValue"/>
      </PartyBProductIDValue>
    </xsl:if>
    <xsl:if test="$PBClientExecutionType">
      <PBClientExecutionType>
        <xsl:value-of select="$PBClientExecutionType"/>
      </PBClientExecutionType>
    </xsl:if>
    <xsl:if test="$PBClientPriceNotationType">
      <PBClientPriceNotationType>
        <xsl:value-of select="$PBClientPriceNotationType"/>
      </PBClientPriceNotationType>
    </xsl:if>
    <xsl:if test="$PBClientPriceNotationValue">
      <PBClientPriceNotationValue>
        <xsl:value-of select="$PBClientPriceNotationValue"/>
      </PBClientPriceNotationValue>
    </xsl:if>
    <xsl:if test="$PBClientAdditionalPriceNotationType">
      <PBClientAdditionalPriceNotationType>
        <xsl:value-of select="$PBClientAdditionalPriceNotationType"/>
      </PBClientAdditionalPriceNotationType>
    </xsl:if>
    <xsl:if test="$PBClientAdditionalPriceNotationValue">
      <PBClientAdditionalPriceNotationValue>
        <xsl:value-of select="$PBClientAdditionalPriceNotationValue"/>
      </PBClientAdditionalPriceNotationValue>
    </xsl:if>
    <xsl:if test="$PBClientDFDataPresent">
      <PBClientDFDataPresent>
        <xsl:value-of select="$PBClientDFDataPresent"/>
      </PBClientDFDataPresent>
    </xsl:if>
    <xsl:if test="$PBClientDFRegulatorType">
      <PBClientDFRegulatorType>
        <xsl:value-of select="$PBClientDFRegulatorType"/>
      </PBClientDFRegulatorType>
    </xsl:if>
    <xsl:if test="$PBClientRoute1Destination">
      <PBClientRoute1Destination>
        <xsl:value-of select="$PBClientRoute1Destination"/>
      </PBClientRoute1Destination>
    </xsl:if>
    <xsl:if test="$PBClientRoute1Intermediary">
      <PBClientRoute1Intermediary>
        <xsl:value-of select="$PBClientRoute1Intermediary"/>
      </PBClientRoute1Intermediary>
    </xsl:if>
    <xsl:if test="$PBClientUSINamespace">
      <PBClientUSINamespace>
        <xsl:value-of select="$PBClientUSINamespace"/>
      </PBClientUSINamespace>
    </xsl:if>
    <xsl:if test="$PBClientIntentToBlankUSINamespace">
      <PBClientIntentToBlankUSINamespace>
        <xsl:value-of select="$PBClientIntentToBlankUSINamespace"/>
      </PBClientIntentToBlankUSINamespace>
    </xsl:if>
    <xsl:if test="$PBClientUSINamespacePrefix">
      <PBClientUSINamespacePrefix>
        <xsl:value-of select="$PBClientUSINamespacePrefix"/>
      </PBClientUSINamespacePrefix>
    </xsl:if>
    <xsl:if test="$PBClientUSI">
      <PBClientUSI>
        <xsl:value-of select="$PBClientUSI"/>
      </PBClientUSI>
    </xsl:if>
    <xsl:if test="$PBClientIntentToBlankUSI">
      <PBClientIntentToBlankUSI>
        <xsl:value-of select="$PBClientIntentToBlankUSI"/>
      </PBClientIntentToBlankUSI>
    </xsl:if>
    <xsl:if test="$PBClientObligatoryReporting">
      <PBClientObligatoryReporting>
        <xsl:value-of select="$PBClientObligatoryReporting"/>
      </PBClientObligatoryReporting>
    </xsl:if>
    <xsl:if test="$PBClientSecondaryAssetClass">
      <PBClientSecondaryAssetClass>
        <xsl:value-of select="$PBClientSecondaryAssetClass"/>
      </PBClientSecondaryAssetClass>
    </xsl:if>
    <xsl:if test="$PBClientReportingCounterparty">
      <PBClientReportingCounterparty>
        <xsl:value-of select="$PBClientReportingCounterparty"/>
      </PBClientReportingCounterparty>
    </xsl:if>
    <xsl:if test="$PBClientDFClearingMandatory">
      <PBClientDFClearingMandatory>
        <xsl:value-of select="$PBClientDFClearingMandatory"/>
      </PBClientDFClearingMandatory>
    </xsl:if>
    <xsl:if test="$PBClientDFLargeSizeTrade">
      <PBClientDFLargeSizeTrade>
        <xsl:value-of select="$PBClientDFLargeSizeTrade"/>
      </PBClientDFLargeSizeTrade>
    </xsl:if>
    <xsl:if test="$PartyAPBClientDFLargeSizeTrade">
      <PartyAPBClientDFLargeSizeTrade>
        <xsl:value-of select="$PartyAPBClientDFLargeSizeTrade"/>
      </PartyAPBClientDFLargeSizeTrade>
    </xsl:if>
    <xsl:if test="$PartyBPBClientDFLargeSizeTrade">
      <PartyBPBClientDFLargeSizeTrade>
        <xsl:value-of select="$PartyBPBClientDFLargeSizeTrade"/>
      </PartyBPBClientDFLargeSizeTrade>
    </xsl:if>
    <xsl:if test="$PBClientBrokerBlockUSINamespace">
      <PBClientBrokerBlockUSINamespace>
        <xsl:value-of select="$PBClientBrokerBlockUSINamespace"/>
      </PBClientBrokerBlockUSINamespace>
    </xsl:if>
    <xsl:if test="$PBClientBrokerIntentToBlankBlockUSINamespace">
      <PBClientBrokerIntentToBlankBlockUSINamespace>
        <xsl:value-of select="$PBClientBrokerIntentToBlankBlockUSINamespace"/>
      </PBClientBrokerIntentToBlankBlockUSINamespace>
    </xsl:if>
    <xsl:if test="$PBClientBrokerBlockUSI">
      <PBClientBrokerBlockUSI>
        <xsl:value-of select="$PBClientBrokerBlockUSI"/>
      </PBClientBrokerBlockUSI>
    </xsl:if>
    <xsl:if test="$PBClientBrokerIntentToBlankBlockUSI">
      <PBClientBrokerIntentToBlankBlockUSI>
        <xsl:value-of select="$PBClientBrokerIntentToBlankBlockUSI"/>
      </PBClientBrokerIntentToBlankBlockUSI>
    </xsl:if>
    <xsl:if test="$PBClientBrokerClearingException">
      <PBClientBrokerClearingException>
        <xsl:value-of select="$PBClientBrokerClearingException"/>
      </PBClientBrokerClearingException>
    </xsl:if>
    <xsl:if test="$PBClientBrokerCollateralized">
      <PBClientBrokerCollateralized>
        <xsl:value-of select="$PBClientBrokerCollateralized"/>
      </PBClientBrokerCollateralized>
    </xsl:if>
    <xsl:if test="$PBClientBrokerConfirmationTime">
      <PBClientBrokerConfirmationTime>
        <xsl:value-of select="$PBClientBrokerConfirmationTime"/>
      </PBClientBrokerConfirmationTime>
    </xsl:if>
    <xsl:if test="$PBClientBrokerEmbeddedOption">
      <PBClientBrokerEmbeddedOption>
        <xsl:value-of select="$PBClientBrokerEmbeddedOption"/>
      </PBClientBrokerEmbeddedOption>
    </xsl:if>
    <xsl:if test="$PBClientBrokerExecutionTime">
      <PBClientBrokerExecutionTime>
        <xsl:value-of select="$PBClientBrokerExecutionTime"/>
      </PBClientBrokerExecutionTime>
    </xsl:if>
    <xsl:if test="$PBClientBrokerExecutionVenue">
      <PBClientBrokerExecutionVenue>
        <xsl:value-of select="$PBClientBrokerExecutionVenue"/>
      </PBClientBrokerExecutionVenue>
    </xsl:if>
    <xsl:if test="$PBClientBrokerGTRBulkProcessingID">
      <PBClientBrokerGTRBulkProcessingID>
        <xsl:value-of select="$PBClientBrokerGTRBulkProcessingID"/>
      </PBClientBrokerGTRBulkProcessingID>
    </xsl:if>
    <xsl:if test="$PBClientBrokerNonStandardFlag">
      <PBClientBrokerNonStandardFlag>
        <xsl:value-of select="$PBClientBrokerNonStandardFlag"/>
      </PBClientBrokerNonStandardFlag>
    </xsl:if>
    <xsl:if test="$PBClientBrokerOffPlatformConfirmationType">
      <PBClientBrokerOffPlatformConfirmationType>
        <xsl:value-of select="$PBClientBrokerOffPlatformConfirmationType"/>
      </PBClientBrokerOffPlatformConfirmationType>
    </xsl:if>
    <xsl:if test="$PBClientBrokerOffPlatformVerificationType">
      <PBClientBrokerOffPlatformVerificationType>
        <xsl:value-of select="$PBClientBrokerOffPlatformVerificationType"/>
      </PBClientBrokerOffPlatformVerificationType>
    </xsl:if>
    <xsl:if test="$PBClientBrokerPrimaryAssetClass">
      <PBClientBrokerPrimaryAssetClass>
        <xsl:value-of select="$PBClientBrokerPrimaryAssetClass"/>
      </PBClientBrokerPrimaryAssetClass>
    </xsl:if>
    <xsl:if test="$PBClientBrokerPriorUSINamespace">
      <PBClientBrokerPriorUSINamespace>
        <xsl:value-of select="$PBClientBrokerPriorUSINamespace"/>
      </PBClientBrokerPriorUSINamespace>
    </xsl:if>
    <xsl:if test="$PBClientBrokerIntentToBlankPriorUSINamespace">
      <PBClientBrokerIntentToBlankPriorUSINamespace>
        <xsl:value-of select="$PBClientBrokerIntentToBlankPriorUSINamespace"/>
      </PBClientBrokerIntentToBlankPriorUSINamespace>
    </xsl:if>
    <xsl:if test="$PBClientBrokerPriorUSI">
      <PBClientBrokerPriorUSI>
        <xsl:value-of select="$PBClientBrokerPriorUSI"/>
      </PBClientBrokerPriorUSI>
    </xsl:if>
    <xsl:if test="$PBClientBrokerIntentToBlankPriorUSI">
      <PBClientBrokerIntentToBlankPriorUSI>
        <xsl:value-of select="$PBClientBrokerIntentToBlankPriorUSI"/>
      </PBClientBrokerIntentToBlankPriorUSI>
    </xsl:if>
    <xsl:if test="$PBClientBrokerProductIDType">
      <PBClientBrokerProductIDType>
        <xsl:value-of select="$PBClientBrokerProductIDType"/>
      </PBClientBrokerProductIDType>
    </xsl:if>
    <xsl:if test="$PBClientBrokerProductIDValue">
      <PBClientBrokerProductIDValue>
        <xsl:value-of select="$PBClientBrokerProductIDValue"/>
      </PBClientBrokerProductIDValue>
    </xsl:if>
    <xsl:if test="$PBClientBrokerReportPET">
      <PBClientBrokerReportPET>
        <xsl:value-of select="$PBClientBrokerReportPET"/>
      </PBClientBrokerReportPET>
    </xsl:if>
    <xsl:if test="$PBClientBrokerReportCONF">
      <PBClientBrokerReportCONF>
        <xsl:value-of select="$PBClientBrokerReportCONF"/>
      </PBClientBrokerReportCONF>
    </xsl:if>
    <xsl:if test="$PBBlockUSINamespace">
      <PBBlockUSINamespace>
        <xsl:value-of select="$PBBlockUSINamespace"/>
      </PBBlockUSINamespace>
    </xsl:if>
    <xsl:if test="$PBIntentToBlankBlockUSINamespace">
      <PBIntentToBlankBlockUSINamespace>
        <xsl:value-of select="$PBIntentToBlankBlockUSINamespace"/>
      </PBIntentToBlankBlockUSINamespace>
    </xsl:if>
    <xsl:if test="$PBBlockUSI">
      <PBBlockUSI>
        <xsl:value-of select="$PBBlockUSI"/>
      </PBBlockUSI>
    </xsl:if>
    <xsl:if test="$PBIntentToBlankBlockUSI">
      <PBIntentToBlankBlockUSI>
        <xsl:value-of select="$PBIntentToBlankBlockUSI"/>
      </PBIntentToBlankBlockUSI>
    </xsl:if>
    <xsl:if test="$PBClearingException">
      <PBClearingException>
        <xsl:value-of select="$PBClearingException"/>
      </PBClearingException>
    </xsl:if>
    <xsl:if test="$PBCollateralized">
      <PBCollateralized>
        <xsl:value-of select="$PBCollateralized"/>
      </PBCollateralized>
    </xsl:if>
    <xsl:if test="$PBConfirmationTime">
      <PBConfirmationTime>
        <xsl:value-of select="$PBConfirmationTime"/>
      </PBConfirmationTime>
    </xsl:if>
    <xsl:if test="$PBEmbeddedOption">
      <PBEmbeddedOption>
        <xsl:value-of select="$PBEmbeddedOption"/>
      </PBEmbeddedOption>
    </xsl:if>
    <xsl:if test="$PBExecutionTime">
      <PBExecutionTime>
        <xsl:value-of select="$PBExecutionTime"/>
      </PBExecutionTime>
    </xsl:if>
    <xsl:if test="$PBExecutionVenue">
      <PBExecutionVenue>
        <xsl:value-of select="$PBExecutionVenue"/>
      </PBExecutionVenue>
    </xsl:if>
    <xsl:if test="$PBGTRBulkProcessingID">
      <PBGTRBulkProcessingID>
        <xsl:value-of select="$PBGTRBulkProcessingID"/>
      </PBGTRBulkProcessingID>
    </xsl:if>
    <xsl:if test="$PBNonStandardFlag">
      <PBNonStandardFlag>
        <xsl:value-of select="$PBNonStandardFlag"/>
      </PBNonStandardFlag>
    </xsl:if>
    <xsl:if test="$PBOffPlatformConfirmationType">
      <PBOffPlatformConfirmationType>
        <xsl:value-of select="$PBOffPlatformConfirmationType"/>
      </PBOffPlatformConfirmationType>
    </xsl:if>
    <xsl:if test="$PBOffPlatformVerificationType">
      <PBOffPlatformVerificationType>
        <xsl:value-of select="$PBOffPlatformVerificationType"/>
      </PBOffPlatformVerificationType>
    </xsl:if>
    <xsl:if test="$PBPrimaryAssetClass">
      <PBPrimaryAssetClass>
        <xsl:value-of select="$PBPrimaryAssetClass"/>
      </PBPrimaryAssetClass>
    </xsl:if>
    <xsl:if test="$PBPriorUSINamespace">
      <PBPriorUSINamespace>
        <xsl:value-of select="$PBPriorUSINamespace"/>
      </PBPriorUSINamespace>
    </xsl:if>
    <xsl:if test="$PBIntentToBlankPriorUSINamespace">
      <PBIntentToBlankPriorUSINamespace>
        <xsl:value-of select="$PBIntentToBlankPriorUSINamespace"/>
      </PBIntentToBlankPriorUSINamespace>
    </xsl:if>
    <xsl:if test="$PBPriorUSI">
      <PBPriorUSI>
        <xsl:value-of select="$PBPriorUSI"/>
      </PBPriorUSI>
    </xsl:if>
    <xsl:if test="$PBIntentToBlankPriorUSI">
      <PBIntentToBlankPriorUSI>
        <xsl:value-of select="$PBIntentToBlankPriorUSI"/>
      </PBIntentToBlankPriorUSI>
    </xsl:if>
    <xsl:if test="$PBProductIDType">
      <PBProductIDType>
        <xsl:value-of select="$PBProductIDType"/>
      </PBProductIDType>
    </xsl:if>
    <xsl:if test="$PBProductIDValue">
      <PBProductIDValue>
        <xsl:value-of select="$PBProductIDValue"/>
      </PBProductIDValue>
    </xsl:if>
    <xsl:if test="$ClientBlockUSINamespace">
      <ClientBlockUSINamespace>
        <xsl:value-of select="$ClientBlockUSINamespace"/>
      </ClientBlockUSINamespace>
    </xsl:if>
    <xsl:if test="$ClientIntentToBlankBlockUSINamespace">
      <ClientIntentToBlankBlockUSINamespace>
        <xsl:value-of select="$ClientIntentToBlankBlockUSINamespace"/>
      </ClientIntentToBlankBlockUSINamespace>
    </xsl:if>
    <xsl:if test="$ClientBlockUSI">
      <ClientBlockUSI>
        <xsl:value-of select="$ClientBlockUSI"/>
      </ClientBlockUSI>
    </xsl:if>
    <xsl:if test="$ClientIntentToBlankBlockUSI">
      <ClientIntentToBlankBlockUSI>
        <xsl:value-of select="$ClientIntentToBlankBlockUSI"/>
      </ClientIntentToBlankBlockUSI>
    </xsl:if>
    <xsl:if test="$ClientClearingException">
      <ClientClearingException>
        <xsl:value-of select="$ClientClearingException"/>
      </ClientClearingException>
    </xsl:if>
    <xsl:if test="$ClientCollateralized">
      <ClientCollateralized>
        <xsl:value-of select="$ClientCollateralized"/>
      </ClientCollateralized>
    </xsl:if>
    <xsl:if test="$ClientConfirmationTime">
      <ClientConfirmationTime>
        <xsl:value-of select="$ClientConfirmationTime"/>
      </ClientConfirmationTime>
    </xsl:if>
    <xsl:if test="$ClientEmbeddedOption">
      <ClientEmbeddedOption>
        <xsl:value-of select="$ClientEmbeddedOption"/>
      </ClientEmbeddedOption>
    </xsl:if>
    <xsl:if test="$ClientExecutionTime">
      <ClientExecutionTime>
        <xsl:value-of select="$ClientExecutionTime"/>
      </ClientExecutionTime>
    </xsl:if>
    <xsl:if test="$ClientExecutionVenue">
      <ClientExecutionVenue>
        <xsl:value-of select="$ClientExecutionVenue"/>
      </ClientExecutionVenue>
    </xsl:if>
    <xsl:if test="$ClientGTRBulkProcessingID">
      <ClientGTRBulkProcessingID>
        <xsl:value-of select="$ClientGTRBulkProcessingID"/>
      </ClientGTRBulkProcessingID>
    </xsl:if>
    <xsl:if test="$ClientNonStandardFlag">
      <ClientNonStandardFlag>
        <xsl:value-of select="$ClientNonStandardFlag"/>
      </ClientNonStandardFlag>
    </xsl:if>
    <xsl:if test="$ClientOffPlatformConfirmationType">
      <ClientOffPlatformConfirmationType>
        <xsl:value-of select="$ClientOffPlatformConfirmationType"/>
      </ClientOffPlatformConfirmationType>
    </xsl:if>
    <xsl:if test="$ClientOffPlatformVerificationType">
      <ClientOffPlatformVerificationType>
        <xsl:value-of select="$ClientOffPlatformVerificationType"/>
      </ClientOffPlatformVerificationType>
    </xsl:if>
    <xsl:if test="$ClientPrimaryAssetClass">
      <ClientPrimaryAssetClass>
        <xsl:value-of select="$ClientPrimaryAssetClass"/>
      </ClientPrimaryAssetClass>
    </xsl:if>
    <xsl:if test="$ClientPriorUSINamespace">
      <ClientPriorUSINamespace>
        <xsl:value-of select="$ClientPriorUSINamespace"/>
      </ClientPriorUSINamespace>
    </xsl:if>
    <xsl:if test="$ClientIntentToBlankPriorUSINamespace">
      <ClientIntentToBlankPriorUSINamespace>
        <xsl:value-of select="$ClientIntentToBlankPriorUSINamespace"/>
      </ClientIntentToBlankPriorUSINamespace>
    </xsl:if>
    <xsl:if test="$ClientPriorUSI">
      <ClientPriorUSI>
        <xsl:value-of select="$ClientPriorUSI"/>
      </ClientPriorUSI>
    </xsl:if>
    <xsl:if test="$ClientIntentToBlankPriorUSI">
      <ClientIntentToBlankPriorUSI>
        <xsl:value-of select="$ClientIntentToBlankPriorUSI"/>
      </ClientIntentToBlankPriorUSI>
    </xsl:if>
    <xsl:if test="$ClientProductIDType">
      <ClientProductIDType>
        <xsl:value-of select="$ClientProductIDType"/>
      </ClientProductIDType>
    </xsl:if>
    <xsl:if test="$ClientProductIDValue">
      <ClientProductIDValue>
        <xsl:value-of select="$ClientProductIDValue"/>
      </ClientProductIDValue>
    </xsl:if>
  </xsl:template>
  <xsl:template name="lcl:PriceNotation">
    <xsl:param name="PriceNotationType" select="/.."/>
    <xsl:param name="PriceNotationValue" select="/.."/>
    <xsl:param name="id" select="/.."/>
    <PriceNotation>
      <xsl:if test="$id">
        <xsl:attribute name="id">
          <xsl:value-of select="$id"/>
        </xsl:attribute>
      </xsl:if>
      <PriceNotationType>
        <xsl:value-of select="$PriceNotationType"/>
      </PriceNotationType>
      <PriceNotationValue>
        <xsl:value-of select="$PriceNotationValue"/>
      </PriceNotationValue>
    </PriceNotation>
  </xsl:template>
  <xsl:template name="lcl:AdditionalPriceNotation">
    <xsl:param name="AdditionalPriceNotationType" select="/.."/>
    <xsl:param name="AdditionalPriceNotationValue" select="/.."/>
    <xsl:param name="id" select="/.."/>
    <AdditionalPriceNotation>
      <xsl:if test="$id">
        <xsl:attribute name="id">
          <xsl:value-of select="$id"/>
        </xsl:attribute>
      </xsl:if>
      <AdditionalPriceNotationType>
        <xsl:value-of select="$AdditionalPriceNotationType"/>
      </AdditionalPriceNotationType>
      <AdditionalPriceNotationValue>
        <xsl:value-of select="$AdditionalPriceNotationValue"/>
      </AdditionalPriceNotationValue>
    </AdditionalPriceNotation>
  </xsl:template>
  <xsl:template name="lcl:JFSAData">
    <xsl:param name="JFSADataPresent" select="/.."/>
    <xsl:param name="JFSARegulatorType" select="/.."/>
    <xsl:param name="JFSARoute1Destination" select="/.."/>
    <xsl:param name="JFSARoute1Intermediary" select="/.."/>
    <xsl:param name="JFSAUTINamespace" select="/.."/>
    <xsl:param name="JFSAIntentToBlankUTINamespace" select="/.."/>
    <xsl:param name="JFSAUTINamespacePrefix" select="/.."/>
    <xsl:param name="JFSAUTI" select="/.."/>
    <xsl:param name="JFSAIntentToBlankUTI" select="/.."/>
    <xsl:param name="JFSABlockUTINamespace" select="/.."/>
    <xsl:param name="JFSAIntentToBlankBlockUTINamespace" select="/.."/>
    <xsl:param name="JFSABlockUTI" select="/.."/>
    <xsl:param name="JFSAIntentToBlankBlockUTI" select="/.."/>
    <xsl:param name="JFSAClearingException" select="/.."/>
    <xsl:param name="JFSAPriorUTINamespace" select="/.."/>
    <xsl:param name="JFSAIntentToBlankPriorUTINamespace" select="/.."/>
    <xsl:param name="JFSAPriorUTI" select="/.."/>
    <xsl:param name="JFSAIntentToBlankPriorUTI" select="/.."/>
    <xsl:param name="JFSAPartyABlockUTINamespace" select="/.."/>
    <xsl:param name="JFSAPartyAIntentToBlankBlockUTINamespace" select="/.."/>
    <xsl:param name="JFSAPartyABlockUTI" select="/.."/>
    <xsl:param name="JFSAPartyAIntentToBlankBlockUTI" select="/.."/>
    <xsl:param name="JFSAPartyAClearingException" select="/.."/>
    <xsl:param name="JFSAPartyAPriorUTINamespace" select="/.."/>
    <xsl:param name="JFSAPartyAIntentToBlankPriorUTINamespace" select="/.."/>
    <xsl:param name="JFSAPartyAPriorUTI" select="/.."/>
    <xsl:param name="JFSAPartyAIntentToBlankPriorUTI" select="/.."/>
    <xsl:param name="JFSAPartyBBlockUTINamespace" select="/.."/>
    <xsl:param name="JFSAPartyBIntentToBlankBlockUTINamespace" select="/.."/>
    <xsl:param name="JFSAPartyBBlockUTI" select="/.."/>
    <xsl:param name="JFSAPartyBIntentToBlankBlockUTI" select="/.."/>
    <xsl:param name="JFSAPartyBClearingException" select="/.."/>
    <xsl:param name="JFSAPartyBPriorUTINamespace" select="/.."/>
    <xsl:param name="JFSAPartyBIntentToBlankPriorUTINamespace" select="/.."/>
    <xsl:param name="JFSAPartyBPriorUTI" select="/.."/>
    <xsl:param name="JFSAPartyBIntentToBlankPriorUTI" select="/.."/>
    <xsl:param name="JFSAPBClientDataPresent" select="/.."/>
    <xsl:param name="JFSAPBClientRegulatorType" select="/.."/>
    <xsl:param name="JFSAPBClientRoute1Destination" select="/.."/>
    <xsl:param name="JFSAPBClientRoute1Intermediary" select="/.."/>
    <xsl:param name="JFSAPBClientUTINamespace" select="/.."/>
    <xsl:param name="JFSAPBClientIntentToBlankUTINamespace" select="/.."/>
    <xsl:param name="JFSAPBClientUTINamespacePrefix" select="/.."/>
    <xsl:param name="JFSAPBClientUTI" select="/.."/>
    <xsl:param name="JFSAPBClientIntentToBlankUTI" select="/.."/>
    <xsl:param name="JFSAPBClientBrokerBlockUTINamespace" select="/.."/>
    <xsl:param name="JFSAPBClientBrokerIntentToBlankBlockUTINamespace" select="/.."/>
    <xsl:param name="JFSAPBClientBrokerBlockUTI" select="/.."/>
    <xsl:param name="JFSAPBClientBrokerIntentToBlankBlockUTI" select="/.."/>
    <xsl:param name="JFSAPBClientBrokerPriorUTINamespace" select="/.."/>
    <xsl:param name="JFSAPBClientBrokerIntentToBlankPriorUTINamespace" select="/.."/>
    <xsl:param name="JFSAPBClientBrokerPriorUTI" select="/.."/>
    <xsl:param name="JFSAPBClientBrokerIntentToBlankPriorUTI" select="/.."/>
    <xsl:param name="JFSAPBBlockUTINamespace" select="/.."/>
    <xsl:param name="JFSAPBIntentToBlankBlockUTINamespace" select="/.."/>
    <xsl:param name="JFSAPBBlockUTI" select="/.."/>
    <xsl:param name="JFSAPBIntentToBlankBlockUTI" select="/.."/>
    <xsl:param name="JFSAPBPriorUTINamespace" select="/.."/>
    <xsl:param name="JFSAPBIntentToBlankPriorUTINamespace" select="/.."/>
    <xsl:param name="JFSAPBPriorUTI" select="/.."/>
    <xsl:param name="JFSAPBIntentToBlankPriorUTI" select="/.."/>
    <xsl:param name="JFSAClientBlockUTINamespace" select="/.."/>
    <xsl:param name="JFSAClientIntentToBlankBlockUTINamespace" select="/.."/>
    <xsl:param name="JFSAClientBlockUTI" select="/.."/>
    <xsl:param name="JFSAClientIntentToBlankBlockUTI" select="/.."/>
    <xsl:param name="JFSAClientPriorUTINamespace" select="/.."/>
    <xsl:param name="JFSAClientIntentToBlankPriorUTINamespace" select="/.."/>
    <xsl:param name="JFSAClientPriorUTI" select="/.."/>
    <xsl:param name="JFSAClientIntentToBlankPriorUTI" select="/.."/>
    <xsl:if test="$JFSADataPresent">
      <JFSADataPresent>
        <xsl:value-of select="$JFSADataPresent"/>
      </JFSADataPresent>
    </xsl:if>
    <xsl:if test="$JFSARegulatorType">
      <JFSARegulatorType>
        <xsl:value-of select="$JFSARegulatorType"/>
      </JFSARegulatorType>
    </xsl:if>
    <xsl:if test="$JFSARoute1Destination">
      <JFSARoute1Destination>
        <xsl:value-of select="$JFSARoute1Destination"/>
      </JFSARoute1Destination>
    </xsl:if>
    <xsl:if test="$JFSARoute1Intermediary">
      <JFSARoute1Intermediary>
        <xsl:value-of select="$JFSARoute1Intermediary"/>
      </JFSARoute1Intermediary>
    </xsl:if>
    <xsl:if test="$JFSAUTINamespace">
      <JFSAUTINamespace>
        <xsl:value-of select="$JFSAUTINamespace"/>
      </JFSAUTINamespace>
    </xsl:if>
    <xsl:if test="$JFSAIntentToBlankUTINamespace">
      <JFSAIntentToBlankUTINamespace>
        <xsl:value-of select="$JFSAIntentToBlankUTINamespace"/>
      </JFSAIntentToBlankUTINamespace>
    </xsl:if>
    <xsl:if test="$JFSAUTINamespacePrefix">
      <JFSAUTINamespacePrefix>
        <xsl:value-of select="$JFSAUTINamespacePrefix"/>
      </JFSAUTINamespacePrefix>
    </xsl:if>
    <xsl:if test="$JFSAUTI">
      <JFSAUTI>
        <xsl:value-of select="$JFSAUTI"/>
      </JFSAUTI>
    </xsl:if>
    <xsl:if test="$JFSAIntentToBlankUTI">
      <JFSAIntentToBlankUTI>
        <xsl:value-of select="$JFSAIntentToBlankUTI"/>
      </JFSAIntentToBlankUTI>
    </xsl:if>
    <xsl:if test="$JFSABlockUTINamespace">
      <JFSABlockUTINamespace>
        <xsl:value-of select="$JFSABlockUTINamespace"/>
      </JFSABlockUTINamespace>
    </xsl:if>
    <xsl:if test="$JFSAIntentToBlankBlockUTINamespace">
      <JFSAIntentToBlankBlockUTINamespace>
        <xsl:value-of select="$JFSAIntentToBlankBlockUTINamespace"/>
      </JFSAIntentToBlankBlockUTINamespace>
    </xsl:if>
    <xsl:if test="$JFSABlockUTI">
      <JFSABlockUTI>
        <xsl:value-of select="$JFSABlockUTI"/>
      </JFSABlockUTI>
    </xsl:if>
    <xsl:if test="$JFSAIntentToBlankBlockUTI">
      <JFSAIntentToBlankBlockUTI>
        <xsl:value-of select="$JFSAIntentToBlankBlockUTI"/>
      </JFSAIntentToBlankBlockUTI>
    </xsl:if>
    <xsl:if test="$JFSAClearingException">
      <JFSAClearingException>
        <xsl:value-of select="$JFSAClearingException"/>
      </JFSAClearingException>
    </xsl:if>
    <xsl:if test="$JFSAPriorUTINamespace">
      <JFSAPriorUTINamespace>
        <xsl:value-of select="$JFSAPriorUTINamespace"/>
      </JFSAPriorUTINamespace>
    </xsl:if>
    <xsl:if test="$JFSAIntentToBlankPriorUTINamespace">
      <JFSAIntentToBlankPriorUTINamespace>
        <xsl:value-of select="$JFSAIntentToBlankPriorUTINamespace"/>
      </JFSAIntentToBlankPriorUTINamespace>
    </xsl:if>
    <xsl:if test="$JFSAPriorUTI">
      <JFSAPriorUTI>
        <xsl:value-of select="$JFSAPriorUTI"/>
      </JFSAPriorUTI>
    </xsl:if>
    <xsl:if test="$JFSAIntentToBlankPriorUTI">
      <JFSAIntentToBlankPriorUTI>
        <xsl:value-of select="$JFSAIntentToBlankPriorUTI"/>
      </JFSAIntentToBlankPriorUTI>
    </xsl:if>
    <xsl:if test="$JFSAPartyABlockUTINamespace">
      <JFSAPartyABlockUTINamespace>
        <xsl:value-of select="$JFSAPartyABlockUTINamespace"/>
      </JFSAPartyABlockUTINamespace>
    </xsl:if>
    <xsl:if test="$JFSAPartyAIntentToBlankBlockUTINamespace">
      <JFSAPartyAIntentToBlankBlockUTINamespace>
        <xsl:value-of select="$JFSAPartyAIntentToBlankBlockUTINamespace"/>
      </JFSAPartyAIntentToBlankBlockUTINamespace>
    </xsl:if>
    <xsl:if test="$JFSAPartyABlockUTI">
      <JFSAPartyABlockUTI>
        <xsl:value-of select="$JFSAPartyABlockUTI"/>
      </JFSAPartyABlockUTI>
    </xsl:if>
    <xsl:if test="$JFSAPartyAIntentToBlankBlockUTI">
      <JFSAPartyAIntentToBlankBlockUTI>
        <xsl:value-of select="$JFSAPartyAIntentToBlankBlockUTI"/>
      </JFSAPartyAIntentToBlankBlockUTI>
    </xsl:if>
    <xsl:if test="$JFSAPartyAClearingException">
      <JFSAPartyAClearingException>
        <xsl:value-of select="$JFSAPartyAClearingException"/>
      </JFSAPartyAClearingException>
    </xsl:if>
    <xsl:if test="$JFSAPartyAPriorUTINamespace">
      <JFSAPartyAPriorUTINamespace>
        <xsl:value-of select="$JFSAPartyAPriorUTINamespace"/>
      </JFSAPartyAPriorUTINamespace>
    </xsl:if>
    <xsl:if test="$JFSAPartyAIntentToBlankPriorUTINamespace">
      <JFSAPartyAIntentToBlankPriorUTINamespace>
        <xsl:value-of select="$JFSAPartyAIntentToBlankPriorUTINamespace"/>
      </JFSAPartyAIntentToBlankPriorUTINamespace>
    </xsl:if>
    <xsl:if test="$JFSAPartyAPriorUTI">
      <JFSAPartyAPriorUTI>
        <xsl:value-of select="$JFSAPartyAPriorUTI"/>
      </JFSAPartyAPriorUTI>
    </xsl:if>
    <xsl:if test="$JFSAPartyAIntentToBlankPriorUTI">
      <JFSAPartyAIntentToBlankPriorUTI>
        <xsl:value-of select="$JFSAPartyAIntentToBlankPriorUTI"/>
      </JFSAPartyAIntentToBlankPriorUTI>
    </xsl:if>
    <xsl:if test="$JFSAPartyBBlockUTINamespace">
      <JFSAPartyBBlockUTINamespace>
        <xsl:value-of select="$JFSAPartyBBlockUTINamespace"/>
      </JFSAPartyBBlockUTINamespace>
    </xsl:if>
    <xsl:if test="$JFSAPartyBIntentToBlankBlockUTINamespace">
      <JFSAPartyBIntentToBlankBlockUTINamespace>
        <xsl:value-of select="$JFSAPartyBIntentToBlankBlockUTINamespace"/>
      </JFSAPartyBIntentToBlankBlockUTINamespace>
    </xsl:if>
    <xsl:if test="$JFSAPartyBBlockUTI">
      <JFSAPartyBBlockUTI>
        <xsl:value-of select="$JFSAPartyBBlockUTI"/>
      </JFSAPartyBBlockUTI>
    </xsl:if>
    <xsl:if test="$JFSAPartyBIntentToBlankBlockUTI">
      <JFSAPartyBIntentToBlankBlockUTI>
        <xsl:value-of select="$JFSAPartyBIntentToBlankBlockUTI"/>
      </JFSAPartyBIntentToBlankBlockUTI>
    </xsl:if>
    <xsl:if test="$JFSAPartyBClearingException">
      <JFSAPartyBClearingException>
        <xsl:value-of select="$JFSAPartyBClearingException"/>
      </JFSAPartyBClearingException>
    </xsl:if>
    <xsl:if test="$JFSAPartyBPriorUTINamespace">
      <JFSAPartyBPriorUTINamespace>
        <xsl:value-of select="$JFSAPartyBPriorUTINamespace"/>
      </JFSAPartyBPriorUTINamespace>
    </xsl:if>
    <xsl:if test="$JFSAPartyBIntentToBlankPriorUTINamespace">
      <JFSAPartyBIntentToBlankPriorUTINamespace>
        <xsl:value-of select="$JFSAPartyBIntentToBlankPriorUTINamespace"/>
      </JFSAPartyBIntentToBlankPriorUTINamespace>
    </xsl:if>
    <xsl:if test="$JFSAPartyBPriorUTI">
      <JFSAPartyBPriorUTI>
        <xsl:value-of select="$JFSAPartyBPriorUTI"/>
      </JFSAPartyBPriorUTI>
    </xsl:if>
    <xsl:if test="$JFSAPartyBIntentToBlankPriorUTI">
      <JFSAPartyBIntentToBlankPriorUTI>
        <xsl:value-of select="$JFSAPartyBIntentToBlankPriorUTI"/>
      </JFSAPartyBIntentToBlankPriorUTI>
    </xsl:if>
    <xsl:if test="$JFSAPBClientDataPresent">
      <JFSAPBClientDataPresent>
        <xsl:value-of select="$JFSAPBClientDataPresent"/>
      </JFSAPBClientDataPresent>
    </xsl:if>
    <xsl:if test="$JFSAPBClientRegulatorType">
      <JFSAPBClientRegulatorType>
        <xsl:value-of select="$JFSAPBClientRegulatorType"/>
      </JFSAPBClientRegulatorType>
    </xsl:if>
    <xsl:if test="$JFSAPBClientRoute1Destination">
      <JFSAPBClientRoute1Destination>
        <xsl:value-of select="$JFSAPBClientRoute1Destination"/>
      </JFSAPBClientRoute1Destination>
    </xsl:if>
    <xsl:if test="$JFSAPBClientRoute1Intermediary">
      <JFSAPBClientRoute1Intermediary>
        <xsl:value-of select="$JFSAPBClientRoute1Intermediary"/>
      </JFSAPBClientRoute1Intermediary>
    </xsl:if>
    <xsl:if test="$JFSAPBClientUTINamespace">
      <JFSAPBClientUTINamespace>
        <xsl:value-of select="$JFSAPBClientUTINamespace"/>
      </JFSAPBClientUTINamespace>
    </xsl:if>
    <xsl:if test="$JFSAPBClientIntentToBlankUTINamespace">
      <JFSAPBClientIntentToBlankUTINamespace>
        <xsl:value-of select="$JFSAPBClientIntentToBlankUTINamespace"/>
      </JFSAPBClientIntentToBlankUTINamespace>
    </xsl:if>
    <xsl:if test="$JFSAPBClientUTINamespacePrefix">
      <JFSAPBClientUTINamespacePrefix>
        <xsl:value-of select="$JFSAPBClientUTINamespacePrefix"/>
      </JFSAPBClientUTINamespacePrefix>
    </xsl:if>
    <xsl:if test="$JFSAPBClientUTI">
      <JFSAPBClientUTI>
        <xsl:value-of select="$JFSAPBClientUTI"/>
      </JFSAPBClientUTI>
    </xsl:if>
    <xsl:if test="$JFSAPBClientIntentToBlankUTI">
      <JFSAPBClientIntentToBlankUTI>
        <xsl:value-of select="$JFSAPBClientIntentToBlankUTI"/>
      </JFSAPBClientIntentToBlankUTI>
    </xsl:if>
    <xsl:if test="$JFSAPBClientBrokerBlockUTINamespace">
      <JFSAPBClientBrokerBlockUTINamespace>
        <xsl:value-of select="$JFSAPBClientBrokerBlockUTINamespace"/>
      </JFSAPBClientBrokerBlockUTINamespace>
    </xsl:if>
    <xsl:if test="$JFSAPBClientBrokerIntentToBlankBlockUTINamespace">
      <JFSAPBClientBrokerIntentToBlankBlockUTINamespace>
        <xsl:value-of select="$JFSAPBClientBrokerIntentToBlankBlockUTINamespace"/>
      </JFSAPBClientBrokerIntentToBlankBlockUTINamespace>
    </xsl:if>
    <xsl:if test="$JFSAPBClientBrokerBlockUTI">
      <JFSAPBClientBrokerBlockUTI>
        <xsl:value-of select="$JFSAPBClientBrokerBlockUTI"/>
      </JFSAPBClientBrokerBlockUTI>
    </xsl:if>
    <xsl:if test="$JFSAPBClientBrokerIntentToBlankBlockUTI">
      <JFSAPBClientBrokerIntentToBlankBlockUTI>
        <xsl:value-of select="$JFSAPBClientBrokerIntentToBlankBlockUTI"/>
      </JFSAPBClientBrokerIntentToBlankBlockUTI>
    </xsl:if>
    <xsl:if test="$JFSAPBClientBrokerPriorUTINamespace">
      <JFSAPBClientBrokerPriorUTINamespace>
        <xsl:value-of select="$JFSAPBClientBrokerPriorUTINamespace"/>
      </JFSAPBClientBrokerPriorUTINamespace>
    </xsl:if>
    <xsl:if test="$JFSAPBClientBrokerIntentToBlankPriorUTINamespace">
      <JFSAPBClientBrokerIntentToBlankPriorUTINamespace>
        <xsl:value-of select="$JFSAPBClientBrokerIntentToBlankPriorUTINamespace"/>
      </JFSAPBClientBrokerIntentToBlankPriorUTINamespace>
    </xsl:if>
    <xsl:if test="$JFSAPBClientBrokerPriorUTI">
      <JFSAPBClientBrokerPriorUTI>
        <xsl:value-of select="$JFSAPBClientBrokerPriorUTI"/>
      </JFSAPBClientBrokerPriorUTI>
    </xsl:if>
    <xsl:if test="$JFSAPBClientBrokerIntentToBlankPriorUTI">
      <JFSAPBClientBrokerIntentToBlankPriorUTI>
        <xsl:value-of select="$JFSAPBClientBrokerIntentToBlankPriorUTI"/>
      </JFSAPBClientBrokerIntentToBlankPriorUTI>
    </xsl:if>
    <xsl:if test="$JFSAPBBlockUTINamespace">
      <JFSAPBBlockUTINamespace>
        <xsl:value-of select="$JFSAPBBlockUTINamespace"/>
      </JFSAPBBlockUTINamespace>
    </xsl:if>
    <xsl:if test="$JFSAPBIntentToBlankBlockUTINamespace">
      <JFSAPBIntentToBlankBlockUTINamespace>
        <xsl:value-of select="$JFSAPBIntentToBlankBlockUTINamespace"/>
      </JFSAPBIntentToBlankBlockUTINamespace>
    </xsl:if>
    <xsl:if test="$JFSAPBBlockUTI">
      <JFSAPBBlockUTI>
        <xsl:value-of select="$JFSAPBBlockUTI"/>
      </JFSAPBBlockUTI>
    </xsl:if>
    <xsl:if test="$JFSAPBIntentToBlankBlockUTI">
      <JFSAPBIntentToBlankBlockUTI>
        <xsl:value-of select="$JFSAPBIntentToBlankBlockUTI"/>
      </JFSAPBIntentToBlankBlockUTI>
    </xsl:if>
    <xsl:if test="$JFSAPBPriorUTINamespace">
      <JFSAPBPriorUTINamespace>
        <xsl:value-of select="$JFSAPBPriorUTINamespace"/>
      </JFSAPBPriorUTINamespace>
    </xsl:if>
    <xsl:if test="$JFSAPBIntentToBlankPriorUTINamespace">
      <JFSAPBIntentToBlankPriorUTINamespace>
        <xsl:value-of select="$JFSAPBIntentToBlankPriorUTINamespace"/>
      </JFSAPBIntentToBlankPriorUTINamespace>
    </xsl:if>
    <xsl:if test="$JFSAPBPriorUTI">
      <JFSAPBPriorUTI>
        <xsl:value-of select="$JFSAPBPriorUTI"/>
      </JFSAPBPriorUTI>
    </xsl:if>
    <xsl:if test="$JFSAPBIntentToBlankPriorUTI">
      <JFSAPBIntentToBlankPriorUTI>
        <xsl:value-of select="$JFSAPBIntentToBlankPriorUTI"/>
      </JFSAPBIntentToBlankPriorUTI>
    </xsl:if>
    <xsl:if test="$JFSAClientBlockUTINamespace">
      <JFSAClientBlockUTINamespace>
        <xsl:value-of select="$JFSAClientBlockUTINamespace"/>
      </JFSAClientBlockUTINamespace>
    </xsl:if>
    <xsl:if test="$JFSAClientIntentToBlankBlockUTINamespace">
      <JFSAClientIntentToBlankBlockUTINamespace>
        <xsl:value-of select="$JFSAClientIntentToBlankBlockUTINamespace"/>
      </JFSAClientIntentToBlankBlockUTINamespace>
    </xsl:if>
    <xsl:if test="$JFSAClientBlockUTI">
      <JFSAClientBlockUTI>
        <xsl:value-of select="$JFSAClientBlockUTI"/>
      </JFSAClientBlockUTI>
    </xsl:if>
    <xsl:if test="$JFSAClientIntentToBlankBlockUTI">
      <JFSAClientIntentToBlankBlockUTI>
        <xsl:value-of select="$JFSAClientIntentToBlankBlockUTI"/>
      </JFSAClientIntentToBlankBlockUTI>
    </xsl:if>
    <xsl:if test="$JFSAClientPriorUTINamespace">
      <JFSAClientPriorUTINamespace>
        <xsl:value-of select="$JFSAClientPriorUTINamespace"/>
      </JFSAClientPriorUTINamespace>
    </xsl:if>
    <xsl:if test="$JFSAClientIntentToBlankPriorUTINamespace">
      <JFSAClientIntentToBlankPriorUTINamespace>
        <xsl:value-of select="$JFSAClientIntentToBlankPriorUTINamespace"/>
      </JFSAClientIntentToBlankPriorUTINamespace>
    </xsl:if>
    <xsl:if test="$JFSAClientPriorUTI">
      <JFSAClientPriorUTI>
        <xsl:value-of select="$JFSAClientPriorUTI"/>
      </JFSAClientPriorUTI>
    </xsl:if>
    <xsl:if test="$JFSAClientIntentToBlankPriorUTI">
      <JFSAClientIntentToBlankPriorUTI>
        <xsl:value-of select="$JFSAClientIntentToBlankPriorUTI"/>
      </JFSAClientIntentToBlankPriorUTI>
    </xsl:if>
  </xsl:template>
  <xsl:template name="lcl:ESMAData">
    <xsl:param name="ESMADataPresent" select="/.."/>
    <xsl:param name="ESMARegulatorType" select="/.."/>
    <xsl:param name="ESMARoute1Destination" select="/.."/>
    <xsl:param name="ESMARoute1Intermediary" select="/.."/>
    <xsl:param name="ESMAUTINamespace" select="/.."/>
    <xsl:param name="ESMAIntentToBlankUTINamespace" select="/.."/>
    <xsl:param name="ESMAUTINamespacePrefix" select="/.."/>
    <xsl:param name="ESMAUTI" select="/.."/>
    <xsl:param name="ESMAIntentToBlankUTI" select="/.."/>
    <xsl:param name="ESMABlockUTINamespace" select="/.."/>
    <xsl:param name="ESMAIntentToBlankBlockUTINamespace" select="/.."/>
    <xsl:param name="ESMABlockUTI" select="/.."/>
    <xsl:param name="ESMAIntentToBlankBlockUTI" select="/.."/>
    <xsl:param name="ESMAClearingException" select="/.."/>
    <xsl:param name="ESMAPriorUTINamespace" select="/.."/>
    <xsl:param name="ESMAIntentToBlankPriorUTINamespace" select="/.."/>
    <xsl:param name="ESMAPriorUTI" select="/.."/>
    <xsl:param name="ESMAIntentToBlankPriorUTI" select="/.."/>
    <xsl:param name="ESMAPartyABlockUTINamespace" select="/.."/>
    <xsl:param name="ESMAPartyAIntentToBlankBlockUTINamespace" select="/.."/>
    <xsl:param name="ESMAPartyABlockUTI" select="/.."/>
    <xsl:param name="ESMAPartyAIntentToBlankBlockUTI" select="/.."/>
    <xsl:param name="ESMAPartyAClearingException" select="/.."/>
    <xsl:param name="ESMAPartyAPriorUTINamespace" select="/.."/>
    <xsl:param name="ESMAPartyAIntentToBlankPriorUTINamespace" select="/.."/>
    <xsl:param name="ESMAPartyAPriorUTI" select="/.."/>
    <xsl:param name="ESMAPartyAIntentToBlankPriorUTI" select="/.."/>
    <xsl:param name="ESMAPartyBBlockUTINamespace" select="/.."/>
    <xsl:param name="ESMAPartyBIntentToBlankBlockUTINamespace" select="/.."/>
    <xsl:param name="ESMAPartyBBlockUTI" select="/.."/>
    <xsl:param name="ESMAPartyBIntentToBlankBlockUTI" select="/.."/>
    <xsl:param name="ESMAPartyBClearingException" select="/.."/>
    <xsl:param name="ESMAPartyBPriorUTINamespace" select="/.."/>
    <xsl:param name="ESMAPartyBIntentToBlankPriorUTINamespace" select="/.."/>
    <xsl:param name="ESMAPartyBPriorUTI" select="/.."/>
    <xsl:param name="ESMAPartyBIntentToBlankPriorUTI" select="/.."/>
    <xsl:param name="ESMAPBClientDataPresent" select="/.."/>
    <xsl:param name="ESMAPBClientRegulatorType" select="/.."/>
    <xsl:param name="ESMAPBClientRoute1Destination" select="/.."/>
    <xsl:param name="ESMAPBClientRoute1Intermediary" select="/.."/>
    <xsl:param name="ESMAPBClientUTINamespace" select="/.."/>
    <xsl:param name="ESMAPBClientIntentToBlankUTINamespace" select="/.."/>
    <xsl:param name="ESMAPBClientUTINamespacePrefix" select="/.."/>
    <xsl:param name="ESMAPBClientUTI" select="/.."/>
    <xsl:param name="ESMAPBClientIntentToBlankUTI" select="/.."/>
    <xsl:param name="ESMAPBClientBrokerBlockUTINamespace" select="/.."/>
    <xsl:param name="ESMAPBClientBrokerIntentToBlankBlockUTINamespace" select="/.."/>
    <xsl:param name="ESMAPBClientBrokerBlockUTI" select="/.."/>
    <xsl:param name="ESMAPBClientBrokerIntentToBlankBlockUTI" select="/.."/>
    <xsl:param name="ESMAPBClientBrokerPriorUTINamespace" select="/.."/>
    <xsl:param name="ESMAPBClientBrokerIntentToBlankPriorUTINamespace" select="/.."/>
    <xsl:param name="ESMAPBClientBrokerPriorUTI" select="/.."/>
    <xsl:param name="ESMAPBClientBrokerIntentToBlankPriorUTI" select="/.."/>
    <xsl:param name="ESMAPBBlockUTINamespace" select="/.."/>
    <xsl:param name="ESMAPBIntentToBlankBlockUTINamespace" select="/.."/>
    <xsl:param name="ESMAPBBlockUTI" select="/.."/>
    <xsl:param name="ESMAPBIntentToBlankBlockUTI" select="/.."/>
    <xsl:param name="ESMAPBPriorUTINamespace" select="/.."/>
    <xsl:param name="ESMAPBIntentToBlankPriorUTINamespace" select="/.."/>
    <xsl:param name="ESMAPBPriorUTI" select="/.."/>
    <xsl:param name="ESMAPBIntentToBlankPriorUTI" select="/.."/>
    <xsl:param name="ESMAClientBlockUTINamespace" select="/.."/>
    <xsl:param name="ESMAClientIntentToBlankBlockUTINamespace" select="/.."/>
    <xsl:param name="ESMAClientBlockUTI" select="/.."/>
    <xsl:param name="ESMAClientIntentToBlankBlockUTI" select="/.."/>
    <xsl:param name="ESMAClientPriorUTINamespace" select="/.."/>
    <xsl:param name="ESMAClientIntentToBlankPriorUTINamespace" select="/.."/>
    <xsl:param name="ESMAClientPriorUTI" select="/.."/>
    <xsl:param name="ESMAClientIntentToBlankPriorUTI" select="/.."/>
    <xsl:if test="$ESMADataPresent">
      <ESMADataPresent>
        <xsl:value-of select="$ESMADataPresent"/>
      </ESMADataPresent>
    </xsl:if>
    <xsl:if test="$ESMARegulatorType">
      <ESMARegulatorType>
        <xsl:value-of select="$ESMARegulatorType"/>
      </ESMARegulatorType>
    </xsl:if>
    <xsl:if test="$ESMARoute1Destination">
      <ESMARoute1Destination>
        <xsl:value-of select="$ESMARoute1Destination"/>
      </ESMARoute1Destination>
    </xsl:if>
    <xsl:if test="$ESMARoute1Intermediary">
      <ESMARoute1Intermediary>
        <xsl:value-of select="$ESMARoute1Intermediary"/>
      </ESMARoute1Intermediary>
    </xsl:if>
    <xsl:if test="$ESMAUTINamespace">
      <ESMAUTINamespace>
        <xsl:value-of select="$ESMAUTINamespace"/>
      </ESMAUTINamespace>
    </xsl:if>
    <xsl:if test="$ESMAIntentToBlankUTINamespace">
      <ESMAIntentToBlankUTINamespace>
        <xsl:value-of select="$ESMAIntentToBlankUTINamespace"/>
      </ESMAIntentToBlankUTINamespace>
    </xsl:if>
    <xsl:if test="$ESMAUTINamespacePrefix">
      <ESMAUTINamespacePrefix>
        <xsl:value-of select="$ESMAUTINamespacePrefix"/>
      </ESMAUTINamespacePrefix>
    </xsl:if>
    <xsl:if test="$ESMAUTI">
      <ESMAUTI>
        <xsl:value-of select="$ESMAUTI"/>
      </ESMAUTI>
    </xsl:if>
    <xsl:if test="$ESMAIntentToBlankUTI">
      <ESMAIntentToBlankUTI>
        <xsl:value-of select="$ESMAIntentToBlankUTI"/>
      </ESMAIntentToBlankUTI>
    </xsl:if>
    <xsl:if test="$ESMABlockUTINamespace">
      <ESMABlockUTINamespace>
        <xsl:value-of select="$ESMABlockUTINamespace"/>
      </ESMABlockUTINamespace>
    </xsl:if>
    <xsl:if test="$ESMAIntentToBlankBlockUTINamespace">
      <ESMAIntentToBlankBlockUTINamespace>
        <xsl:value-of select="$ESMAIntentToBlankBlockUTINamespace"/>
      </ESMAIntentToBlankBlockUTINamespace>
    </xsl:if>
    <xsl:if test="$ESMABlockUTI">
      <ESMABlockUTI>
        <xsl:value-of select="$ESMABlockUTI"/>
      </ESMABlockUTI>
    </xsl:if>
    <xsl:if test="$ESMAIntentToBlankBlockUTI">
      <ESMAIntentToBlankBlockUTI>
        <xsl:value-of select="$ESMAIntentToBlankBlockUTI"/>
      </ESMAIntentToBlankBlockUTI>
    </xsl:if>
    <xsl:if test="$ESMAClearingException">
      <ESMAClearingException>
        <xsl:value-of select="$ESMAClearingException"/>
      </ESMAClearingException>
    </xsl:if>
    <xsl:if test="$ESMAPriorUTINamespace">
      <ESMAPriorUTINamespace>
        <xsl:value-of select="$ESMAPriorUTINamespace"/>
      </ESMAPriorUTINamespace>
    </xsl:if>
    <xsl:if test="$ESMAIntentToBlankPriorUTINamespace">
      <ESMAIntentToBlankPriorUTINamespace>
        <xsl:value-of select="$ESMAIntentToBlankPriorUTINamespace"/>
      </ESMAIntentToBlankPriorUTINamespace>
    </xsl:if>
    <xsl:if test="$ESMAPriorUTI">
      <ESMAPriorUTI>
        <xsl:value-of select="$ESMAPriorUTI"/>
      </ESMAPriorUTI>
    </xsl:if>
    <xsl:if test="$ESMAIntentToBlankPriorUTI">
      <ESMAIntentToBlankPriorUTI>
        <xsl:value-of select="$ESMAIntentToBlankPriorUTI"/>
      </ESMAIntentToBlankPriorUTI>
    </xsl:if>
    <xsl:if test="$ESMAPartyABlockUTINamespace">
      <ESMAPartyABlockUTINamespace>
        <xsl:value-of select="$ESMAPartyABlockUTINamespace"/>
      </ESMAPartyABlockUTINamespace>
    </xsl:if>
    <xsl:if test="$ESMAPartyAIntentToBlankBlockUTINamespace">
      <ESMAPartyAIntentToBlankBlockUTINamespace>
        <xsl:value-of select="$ESMAPartyAIntentToBlankBlockUTINamespace"/>
      </ESMAPartyAIntentToBlankBlockUTINamespace>
    </xsl:if>
    <xsl:if test="$ESMAPartyABlockUTI">
      <ESMAPartyABlockUTI>
        <xsl:value-of select="$ESMAPartyABlockUTI"/>
      </ESMAPartyABlockUTI>
    </xsl:if>
    <xsl:if test="$ESMAPartyAIntentToBlankBlockUTI">
      <ESMAPartyAIntentToBlankBlockUTI>
        <xsl:value-of select="$ESMAPartyAIntentToBlankBlockUTI"/>
      </ESMAPartyAIntentToBlankBlockUTI>
    </xsl:if>
    <xsl:if test="$ESMAPartyAClearingException">
      <ESMAPartyAClearingException>
        <xsl:value-of select="$ESMAPartyAClearingException"/>
      </ESMAPartyAClearingException>
    </xsl:if>
    <xsl:if test="$ESMAPartyAPriorUTINamespace">
      <ESMAPartyAPriorUTINamespace>
        <xsl:value-of select="$ESMAPartyAPriorUTINamespace"/>
      </ESMAPartyAPriorUTINamespace>
    </xsl:if>
    <xsl:if test="$ESMAPartyAIntentToBlankPriorUTINamespace">
      <ESMAPartyAIntentToBlankPriorUTINamespace>
        <xsl:value-of select="$ESMAPartyAIntentToBlankPriorUTINamespace"/>
      </ESMAPartyAIntentToBlankPriorUTINamespace>
    </xsl:if>
    <xsl:if test="$ESMAPartyAPriorUTI">
      <ESMAPartyAPriorUTI>
        <xsl:value-of select="$ESMAPartyAPriorUTI"/>
      </ESMAPartyAPriorUTI>
    </xsl:if>
    <xsl:if test="$ESMAPartyAIntentToBlankPriorUTI">
      <ESMAPartyAIntentToBlankPriorUTI>
        <xsl:value-of select="$ESMAPartyAIntentToBlankPriorUTI"/>
      </ESMAPartyAIntentToBlankPriorUTI>
    </xsl:if>
    <xsl:if test="$ESMAPartyBBlockUTINamespace">
      <ESMAPartyBBlockUTINamespace>
        <xsl:value-of select="$ESMAPartyBBlockUTINamespace"/>
      </ESMAPartyBBlockUTINamespace>
    </xsl:if>
    <xsl:if test="$ESMAPartyBIntentToBlankBlockUTINamespace">
      <ESMAPartyBIntentToBlankBlockUTINamespace>
        <xsl:value-of select="$ESMAPartyBIntentToBlankBlockUTINamespace"/>
      </ESMAPartyBIntentToBlankBlockUTINamespace>
    </xsl:if>
    <xsl:if test="$ESMAPartyBBlockUTI">
      <ESMAPartyBBlockUTI>
        <xsl:value-of select="$ESMAPartyBBlockUTI"/>
      </ESMAPartyBBlockUTI>
    </xsl:if>
    <xsl:if test="$ESMAPartyBIntentToBlankBlockUTI">
      <ESMAPartyBIntentToBlankBlockUTI>
        <xsl:value-of select="$ESMAPartyBIntentToBlankBlockUTI"/>
      </ESMAPartyBIntentToBlankBlockUTI>
    </xsl:if>
    <xsl:if test="$ESMAPartyBClearingException">
      <ESMAPartyBClearingException>
        <xsl:value-of select="$ESMAPartyBClearingException"/>
      </ESMAPartyBClearingException>
    </xsl:if>
    <xsl:if test="$ESMAPartyBPriorUTINamespace">
      <ESMAPartyBPriorUTINamespace>
        <xsl:value-of select="$ESMAPartyBPriorUTINamespace"/>
      </ESMAPartyBPriorUTINamespace>
    </xsl:if>
    <xsl:if test="$ESMAPartyBIntentToBlankPriorUTINamespace">
      <ESMAPartyBIntentToBlankPriorUTINamespace>
        <xsl:value-of select="$ESMAPartyBIntentToBlankPriorUTINamespace"/>
      </ESMAPartyBIntentToBlankPriorUTINamespace>
    </xsl:if>
    <xsl:if test="$ESMAPartyBPriorUTI">
      <ESMAPartyBPriorUTI>
        <xsl:value-of select="$ESMAPartyBPriorUTI"/>
      </ESMAPartyBPriorUTI>
    </xsl:if>
    <xsl:if test="$ESMAPartyBIntentToBlankPriorUTI">
      <ESMAPartyBIntentToBlankPriorUTI>
        <xsl:value-of select="$ESMAPartyBIntentToBlankPriorUTI"/>
      </ESMAPartyBIntentToBlankPriorUTI>
    </xsl:if>
    <xsl:if test="$ESMAPBClientDataPresent">
      <ESMAPBClientDataPresent>
        <xsl:value-of select="$ESMAPBClientDataPresent"/>
      </ESMAPBClientDataPresent>
    </xsl:if>
    <xsl:if test="$ESMAPBClientRegulatorType">
      <ESMAPBClientRegulatorType>
        <xsl:value-of select="$ESMAPBClientRegulatorType"/>
      </ESMAPBClientRegulatorType>
    </xsl:if>
    <xsl:if test="$ESMAPBClientRoute1Destination">
      <ESMAPBClientRoute1Destination>
        <xsl:value-of select="$ESMAPBClientRoute1Destination"/>
      </ESMAPBClientRoute1Destination>
    </xsl:if>
    <xsl:if test="$ESMAPBClientRoute1Intermediary">
      <ESMAPBClientRoute1Intermediary>
        <xsl:value-of select="$ESMAPBClientRoute1Intermediary"/>
      </ESMAPBClientRoute1Intermediary>
    </xsl:if>
    <xsl:if test="$ESMAPBClientUTINamespace">
      <ESMAPBClientUTINamespace>
        <xsl:value-of select="$ESMAPBClientUTINamespace"/>
      </ESMAPBClientUTINamespace>
    </xsl:if>
    <xsl:if test="$ESMAPBClientIntentToBlankUTINamespace">
      <ESMAPBClientIntentToBlankUTINamespace>
        <xsl:value-of select="$ESMAPBClientIntentToBlankUTINamespace"/>
      </ESMAPBClientIntentToBlankUTINamespace>
    </xsl:if>
    <xsl:if test="$ESMAPBClientUTINamespacePrefix">
      <ESMAPBClientUTINamespacePrefix>
        <xsl:value-of select="$ESMAPBClientUTINamespacePrefix"/>
      </ESMAPBClientUTINamespacePrefix>
    </xsl:if>
    <xsl:if test="$ESMAPBClientUTI">
      <ESMAPBClientUTI>
        <xsl:value-of select="$ESMAPBClientUTI"/>
      </ESMAPBClientUTI>
    </xsl:if>
    <xsl:if test="$ESMAPBClientIntentToBlankUTI">
      <ESMAPBClientIntentToBlankUTI>
        <xsl:value-of select="$ESMAPBClientIntentToBlankUTI"/>
      </ESMAPBClientIntentToBlankUTI>
    </xsl:if>
    <xsl:if test="$ESMAPBClientBrokerBlockUTINamespace">
      <ESMAPBClientBrokerBlockUTINamespace>
        <xsl:value-of select="$ESMAPBClientBrokerBlockUTINamespace"/>
      </ESMAPBClientBrokerBlockUTINamespace>
    </xsl:if>
    <xsl:if test="$ESMAPBClientBrokerIntentToBlankBlockUTINamespace">
      <ESMAPBClientBrokerIntentToBlankBlockUTINamespace>
        <xsl:value-of select="$ESMAPBClientBrokerIntentToBlankBlockUTINamespace"/>
      </ESMAPBClientBrokerIntentToBlankBlockUTINamespace>
    </xsl:if>
    <xsl:if test="$ESMAPBClientBrokerBlockUTI">
      <ESMAPBClientBrokerBlockUTI>
        <xsl:value-of select="$ESMAPBClientBrokerBlockUTI"/>
      </ESMAPBClientBrokerBlockUTI>
    </xsl:if>
    <xsl:if test="$ESMAPBClientBrokerIntentToBlankBlockUTI">
      <ESMAPBClientBrokerIntentToBlankBlockUTI>
        <xsl:value-of select="$ESMAPBClientBrokerIntentToBlankBlockUTI"/>
      </ESMAPBClientBrokerIntentToBlankBlockUTI>
    </xsl:if>
    <xsl:if test="$ESMAPBClientBrokerPriorUTINamespace">
      <ESMAPBClientBrokerPriorUTINamespace>
        <xsl:value-of select="$ESMAPBClientBrokerPriorUTINamespace"/>
      </ESMAPBClientBrokerPriorUTINamespace>
    </xsl:if>
    <xsl:if test="$ESMAPBClientBrokerIntentToBlankPriorUTINamespace">
      <ESMAPBClientBrokerIntentToBlankPriorUTINamespace>
        <xsl:value-of select="$ESMAPBClientBrokerIntentToBlankPriorUTINamespace"/>
      </ESMAPBClientBrokerIntentToBlankPriorUTINamespace>
    </xsl:if>
    <xsl:if test="$ESMAPBClientBrokerPriorUTI">
      <ESMAPBClientBrokerPriorUTI>
        <xsl:value-of select="$ESMAPBClientBrokerPriorUTI"/>
      </ESMAPBClientBrokerPriorUTI>
    </xsl:if>
    <xsl:if test="$ESMAPBClientBrokerIntentToBlankPriorUTI">
      <ESMAPBClientBrokerIntentToBlankPriorUTI>
        <xsl:value-of select="$ESMAPBClientBrokerIntentToBlankPriorUTI"/>
      </ESMAPBClientBrokerIntentToBlankPriorUTI>
    </xsl:if>
    <xsl:if test="$ESMAPBBlockUTINamespace">
      <ESMAPBBlockUTINamespace>
        <xsl:value-of select="$ESMAPBBlockUTINamespace"/>
      </ESMAPBBlockUTINamespace>
    </xsl:if>
    <xsl:if test="$ESMAPBIntentToBlankBlockUTINamespace">
      <ESMAPBIntentToBlankBlockUTINamespace>
        <xsl:value-of select="$ESMAPBIntentToBlankBlockUTINamespace"/>
      </ESMAPBIntentToBlankBlockUTINamespace>
    </xsl:if>
    <xsl:if test="$ESMAPBBlockUTI">
      <ESMAPBBlockUTI>
        <xsl:value-of select="$ESMAPBBlockUTI"/>
      </ESMAPBBlockUTI>
    </xsl:if>
    <xsl:if test="$ESMAPBIntentToBlankBlockUTI">
      <ESMAPBIntentToBlankBlockUTI>
        <xsl:value-of select="$ESMAPBIntentToBlankBlockUTI"/>
      </ESMAPBIntentToBlankBlockUTI>
    </xsl:if>
    <xsl:if test="$ESMAPBPriorUTINamespace">
      <ESMAPBPriorUTINamespace>
        <xsl:value-of select="$ESMAPBPriorUTINamespace"/>
      </ESMAPBPriorUTINamespace>
    </xsl:if>
    <xsl:if test="$ESMAPBIntentToBlankPriorUTINamespace">
      <ESMAPBIntentToBlankPriorUTINamespace>
        <xsl:value-of select="$ESMAPBIntentToBlankPriorUTINamespace"/>
      </ESMAPBIntentToBlankPriorUTINamespace>
    </xsl:if>
    <xsl:if test="$ESMAPBPriorUTI">
      <ESMAPBPriorUTI>
        <xsl:value-of select="$ESMAPBPriorUTI"/>
      </ESMAPBPriorUTI>
    </xsl:if>
    <xsl:if test="$ESMAPBIntentToBlankPriorUTI">
      <ESMAPBIntentToBlankPriorUTI>
        <xsl:value-of select="$ESMAPBIntentToBlankPriorUTI"/>
      </ESMAPBIntentToBlankPriorUTI>
    </xsl:if>
    <xsl:if test="$ESMAClientBlockUTINamespace">
      <ESMAClientBlockUTINamespace>
        <xsl:value-of select="$ESMAClientBlockUTINamespace"/>
      </ESMAClientBlockUTINamespace>
    </xsl:if>
    <xsl:if test="$ESMAClientIntentToBlankBlockUTINamespace">
      <ESMAClientIntentToBlankBlockUTINamespace>
        <xsl:value-of select="$ESMAClientIntentToBlankBlockUTINamespace"/>
      </ESMAClientIntentToBlankBlockUTINamespace>
    </xsl:if>
    <xsl:if test="$ESMAClientBlockUTI">
      <ESMAClientBlockUTI>
        <xsl:value-of select="$ESMAClientBlockUTI"/>
      </ESMAClientBlockUTI>
    </xsl:if>
    <xsl:if test="$ESMAClientIntentToBlankBlockUTI">
      <ESMAClientIntentToBlankBlockUTI>
        <xsl:value-of select="$ESMAClientIntentToBlankBlockUTI"/>
      </ESMAClientIntentToBlankBlockUTI>
    </xsl:if>
    <xsl:if test="$ESMAClientPriorUTINamespace">
      <ESMAClientPriorUTINamespace>
        <xsl:value-of select="$ESMAClientPriorUTINamespace"/>
      </ESMAClientPriorUTINamespace>
    </xsl:if>
    <xsl:if test="$ESMAClientIntentToBlankPriorUTINamespace">
      <ESMAClientIntentToBlankPriorUTINamespace>
        <xsl:value-of select="$ESMAClientIntentToBlankPriorUTINamespace"/>
      </ESMAClientIntentToBlankPriorUTINamespace>
    </xsl:if>
    <xsl:if test="$ESMAClientPriorUTI">
      <ESMAClientPriorUTI>
        <xsl:value-of select="$ESMAClientPriorUTI"/>
      </ESMAClientPriorUTI>
    </xsl:if>
    <xsl:if test="$ESMAClientIntentToBlankPriorUTI">
      <ESMAClientIntentToBlankPriorUTI>
        <xsl:value-of select="$ESMAClientIntentToBlankPriorUTI"/>
      </ESMAClientIntentToBlankPriorUTI>
    </xsl:if>
  </xsl:template>
  <xsl:template name="lcl:HKMAData">
    <xsl:param name="HKMADataPresent" select="/.."/>
    <xsl:param name="HKMARegulatorType" select="/.."/>
    <xsl:param name="HKMARoute1Destination" select="/.."/>
    <xsl:param name="HKMARoute1Intermediary" select="/.."/>
    <xsl:param name="HKMAUTINamespace" select="/.."/>
    <xsl:param name="HKMAIntentToBlankUTINamespace" select="/.."/>
    <xsl:param name="HKMAUTINamespacePrefix" select="/.."/>
    <xsl:param name="HKMAUTI" select="/.."/>
    <xsl:param name="HKMAIntentToBlankUTI" select="/.."/>
    <xsl:param name="HKMABlockUTINamespace" select="/.."/>
    <xsl:param name="HKMAIntentToBlankBlockUTINamespace" select="/.."/>
    <xsl:param name="HKMABlockUTI" select="/.."/>
    <xsl:param name="HKMAIntentToBlankBlockUTI" select="/.."/>
    <xsl:param name="HKMAClearingException" select="/.."/>
    <xsl:param name="HKMAPriorUTINamespace" select="/.."/>
    <xsl:param name="HKMAIntentToBlankPriorUTINamespace" select="/.."/>
    <xsl:param name="HKMAPriorUTI" select="/.."/>
    <xsl:param name="HKMAIntentToBlankPriorUTI" select="/.."/>
    <xsl:param name="HKMAPartyABlockUTINamespace" select="/.."/>
    <xsl:param name="HKMAPartyAIntentToBlankBlockUTINamespace" select="/.."/>
    <xsl:param name="HKMAPartyABlockUTI" select="/.."/>
    <xsl:param name="HKMAPartyAIntentToBlankBlockUTI" select="/.."/>
    <xsl:param name="HKMAPartyAClearingException" select="/.."/>
    <xsl:param name="HKMAPartyAPriorUTINamespace" select="/.."/>
    <xsl:param name="HKMAPartyAIntentToBlankPriorUTINamespace" select="/.."/>
    <xsl:param name="HKMAPartyAPriorUTI" select="/.."/>
    <xsl:param name="HKMAPartyAIntentToBlankPriorUTI" select="/.."/>
    <xsl:param name="HKMAPartyBBlockUTINamespace" select="/.."/>
    <xsl:param name="HKMAPartyBIntentToBlankBlockUTINamespace" select="/.."/>
    <xsl:param name="HKMAPartyBBlockUTI" select="/.."/>
    <xsl:param name="HKMAPartyBIntentToBlankBlockUTI" select="/.."/>
    <xsl:param name="HKMAPartyBClearingException" select="/.."/>
    <xsl:param name="HKMAPartyBPriorUTINamespace" select="/.."/>
    <xsl:param name="HKMAPartyBIntentToBlankPriorUTINamespace" select="/.."/>
    <xsl:param name="HKMAPartyBPriorUTI" select="/.."/>
    <xsl:param name="HKMAPartyBIntentToBlankPriorUTI" select="/.."/>
    <xsl:param name="HKMAPBClientDataPresent" select="/.."/>
    <xsl:param name="HKMAPBClientRegulatorType" select="/.."/>
    <xsl:param name="HKMAPBClientRoute1Destination" select="/.."/>
    <xsl:param name="HKMAPBClientRoute1Intermediary" select="/.."/>
    <xsl:param name="HKMAPBClientUTINamespace" select="/.."/>
    <xsl:param name="HKMAPBClientIntentToBlankUTINamespace" select="/.."/>
    <xsl:param name="HKMAPBClientUTINamespacePrefix" select="/.."/>
    <xsl:param name="HKMAPBClientUTI" select="/.."/>
    <xsl:param name="HKMAPBClientIntentToBlankUTI" select="/.."/>
    <xsl:param name="HKMAPBClientBrokerBlockUTINamespace" select="/.."/>
    <xsl:param name="HKMAPBClientBrokerIntentToBlankBlockUTINamespace" select="/.."/>
    <xsl:param name="HKMAPBClientBrokerBlockUTI" select="/.."/>
    <xsl:param name="HKMAPBClientBrokerIntentToBlankBlockUTI" select="/.."/>
    <xsl:param name="HKMAPBClientBrokerPriorUTINamespace" select="/.."/>
    <xsl:param name="HKMAPBClientBrokerIntentToBlankPriorUTINamespace" select="/.."/>
    <xsl:param name="HKMAPBClientBrokerPriorUTI" select="/.."/>
    <xsl:param name="HKMAPBClientBrokerIntentToBlankPriorUTI" select="/.."/>
    <xsl:param name="HKMAPBBlockUTINamespace" select="/.."/>
    <xsl:param name="HKMAPBIntentToBlankBlockUTINamespace" select="/.."/>
    <xsl:param name="HKMAPBBlockUTI" select="/.."/>
    <xsl:param name="HKMAPBIntentToBlankBlockUTI" select="/.."/>
    <xsl:param name="HKMAPBPriorUTINamespace" select="/.."/>
    <xsl:param name="HKMAPBIntentToBlankPriorUTINamespace" select="/.."/>
    <xsl:param name="HKMAPBPriorUTI" select="/.."/>
    <xsl:param name="HKMAPBIntentToBlankPriorUTI" select="/.."/>
    <xsl:param name="HKMAClientBlockUTINamespace" select="/.."/>
    <xsl:param name="HKMAClientIntentToBlankBlockUTINamespace" select="/.."/>
    <xsl:param name="HKMAClientBlockUTI" select="/.."/>
    <xsl:param name="HKMAClientIntentToBlankBlockUTI" select="/.."/>
    <xsl:param name="HKMAClientPriorUTINamespace" select="/.."/>
    <xsl:param name="HKMAClientIntentToBlankPriorUTINamespace" select="/.."/>
    <xsl:param name="HKMAClientPriorUTI" select="/.."/>
    <xsl:param name="HKMAClientIntentToBlankPriorUTI" select="/.."/>
    <xsl:if test="$HKMADataPresent">
      <HKMADataPresent>
        <xsl:value-of select="$HKMADataPresent"/>
      </HKMADataPresent>
    </xsl:if>
    <xsl:if test="$HKMARegulatorType">
      <HKMARegulatorType>
        <xsl:value-of select="$HKMARegulatorType"/>
      </HKMARegulatorType>
    </xsl:if>
    <xsl:if test="$HKMARoute1Destination">
      <HKMARoute1Destination>
        <xsl:value-of select="$HKMARoute1Destination"/>
      </HKMARoute1Destination>
    </xsl:if>
    <xsl:if test="$HKMARoute1Intermediary">
      <HKMARoute1Intermediary>
        <xsl:value-of select="$HKMARoute1Intermediary"/>
      </HKMARoute1Intermediary>
    </xsl:if>
    <xsl:if test="$HKMAUTINamespace">
      <HKMAUTINamespace>
        <xsl:value-of select="$HKMAUTINamespace"/>
      </HKMAUTINamespace>
    </xsl:if>
    <xsl:if test="$HKMAIntentToBlankUTINamespace">
      <HKMAIntentToBlankUTINamespace>
        <xsl:value-of select="$HKMAIntentToBlankUTINamespace"/>
      </HKMAIntentToBlankUTINamespace>
    </xsl:if>
    <xsl:if test="$HKMAUTINamespacePrefix">
      <HKMAUTINamespacePrefix>
        <xsl:value-of select="$HKMAUTINamespacePrefix"/>
      </HKMAUTINamespacePrefix>
    </xsl:if>
    <xsl:if test="$HKMAUTI">
      <HKMAUTI>
        <xsl:value-of select="$HKMAUTI"/>
      </HKMAUTI>
    </xsl:if>
    <xsl:if test="$HKMAIntentToBlankUTI">
      <HKMAIntentToBlankUTI>
        <xsl:value-of select="$HKMAIntentToBlankUTI"/>
      </HKMAIntentToBlankUTI>
    </xsl:if>
    <xsl:if test="$HKMABlockUTINamespace">
      <HKMABlockUTINamespace>
        <xsl:value-of select="$HKMABlockUTINamespace"/>
      </HKMABlockUTINamespace>
    </xsl:if>
    <xsl:if test="$HKMAIntentToBlankBlockUTINamespace">
      <HKMAIntentToBlankBlockUTINamespace>
        <xsl:value-of select="$HKMAIntentToBlankBlockUTINamespace"/>
      </HKMAIntentToBlankBlockUTINamespace>
    </xsl:if>
    <xsl:if test="$HKMABlockUTI">
      <HKMABlockUTI>
        <xsl:value-of select="$HKMABlockUTI"/>
      </HKMABlockUTI>
    </xsl:if>
    <xsl:if test="$HKMAIntentToBlankBlockUTI">
      <HKMAIntentToBlankBlockUTI>
        <xsl:value-of select="$HKMAIntentToBlankBlockUTI"/>
      </HKMAIntentToBlankBlockUTI>
    </xsl:if>
    <xsl:if test="$HKMAClearingException">
      <HKMAClearingException>
        <xsl:value-of select="$HKMAClearingException"/>
      </HKMAClearingException>
    </xsl:if>
    <xsl:if test="$HKMAPriorUTINamespace">
      <HKMAPriorUTINamespace>
        <xsl:value-of select="$HKMAPriorUTINamespace"/>
      </HKMAPriorUTINamespace>
    </xsl:if>
    <xsl:if test="$HKMAIntentToBlankPriorUTINamespace">
      <HKMAIntentToBlankPriorUTINamespace>
        <xsl:value-of select="$HKMAIntentToBlankPriorUTINamespace"/>
      </HKMAIntentToBlankPriorUTINamespace>
    </xsl:if>
    <xsl:if test="$HKMAPriorUTI">
      <HKMAPriorUTI>
        <xsl:value-of select="$HKMAPriorUTI"/>
      </HKMAPriorUTI>
    </xsl:if>
    <xsl:if test="$HKMAIntentToBlankPriorUTI">
      <HKMAIntentToBlankPriorUTI>
        <xsl:value-of select="$HKMAIntentToBlankPriorUTI"/>
      </HKMAIntentToBlankPriorUTI>
    </xsl:if>
    <xsl:if test="$HKMAPartyABlockUTINamespace">
      <HKMAPartyABlockUTINamespace>
        <xsl:value-of select="$HKMAPartyABlockUTINamespace"/>
      </HKMAPartyABlockUTINamespace>
    </xsl:if>
    <xsl:if test="$HKMAPartyAIntentToBlankBlockUTINamespace">
      <HKMAPartyAIntentToBlankBlockUTINamespace>
        <xsl:value-of select="$HKMAPartyAIntentToBlankBlockUTINamespace"/>
      </HKMAPartyAIntentToBlankBlockUTINamespace>
    </xsl:if>
    <xsl:if test="$HKMAPartyABlockUTI">
      <HKMAPartyABlockUTI>
        <xsl:value-of select="$HKMAPartyABlockUTI"/>
      </HKMAPartyABlockUTI>
    </xsl:if>
    <xsl:if test="$HKMAPartyAIntentToBlankBlockUTI">
      <HKMAPartyAIntentToBlankBlockUTI>
        <xsl:value-of select="$HKMAPartyAIntentToBlankBlockUTI"/>
      </HKMAPartyAIntentToBlankBlockUTI>
    </xsl:if>
    <xsl:if test="$HKMAPartyAClearingException">
      <HKMAPartyAClearingException>
        <xsl:value-of select="$HKMAPartyAClearingException"/>
      </HKMAPartyAClearingException>
    </xsl:if>
    <xsl:if test="$HKMAPartyAPriorUTINamespace">
      <HKMAPartyAPriorUTINamespace>
        <xsl:value-of select="$HKMAPartyAPriorUTINamespace"/>
      </HKMAPartyAPriorUTINamespace>
    </xsl:if>
    <xsl:if test="$HKMAPartyAIntentToBlankPriorUTINamespace">
      <HKMAPartyAIntentToBlankPriorUTINamespace>
        <xsl:value-of select="$HKMAPartyAIntentToBlankPriorUTINamespace"/>
      </HKMAPartyAIntentToBlankPriorUTINamespace>
    </xsl:if>
    <xsl:if test="$HKMAPartyAPriorUTI">
      <HKMAPartyAPriorUTI>
        <xsl:value-of select="$HKMAPartyAPriorUTI"/>
      </HKMAPartyAPriorUTI>
    </xsl:if>
    <xsl:if test="$HKMAPartyAIntentToBlankPriorUTI">
      <HKMAPartyAIntentToBlankPriorUTI>
        <xsl:value-of select="$HKMAPartyAIntentToBlankPriorUTI"/>
      </HKMAPartyAIntentToBlankPriorUTI>
    </xsl:if>
    <xsl:if test="$HKMAPartyBBlockUTINamespace">
      <HKMAPartyBBlockUTINamespace>
        <xsl:value-of select="$HKMAPartyBBlockUTINamespace"/>
      </HKMAPartyBBlockUTINamespace>
    </xsl:if>
    <xsl:if test="$HKMAPartyBIntentToBlankBlockUTINamespace">
      <HKMAPartyBIntentToBlankBlockUTINamespace>
        <xsl:value-of select="$HKMAPartyBIntentToBlankBlockUTINamespace"/>
      </HKMAPartyBIntentToBlankBlockUTINamespace>
    </xsl:if>
    <xsl:if test="$HKMAPartyBBlockUTI">
      <HKMAPartyBBlockUTI>
        <xsl:value-of select="$HKMAPartyBBlockUTI"/>
      </HKMAPartyBBlockUTI>
    </xsl:if>
    <xsl:if test="$HKMAPartyBIntentToBlankBlockUTI">
      <HKMAPartyBIntentToBlankBlockUTI>
        <xsl:value-of select="$HKMAPartyBIntentToBlankBlockUTI"/>
      </HKMAPartyBIntentToBlankBlockUTI>
    </xsl:if>
    <xsl:if test="$HKMAPartyBClearingException">
      <HKMAPartyBClearingException>
        <xsl:value-of select="$HKMAPartyBClearingException"/>
      </HKMAPartyBClearingException>
    </xsl:if>
    <xsl:if test="$HKMAPartyBPriorUTINamespace">
      <HKMAPartyBPriorUTINamespace>
        <xsl:value-of select="$HKMAPartyBPriorUTINamespace"/>
      </HKMAPartyBPriorUTINamespace>
    </xsl:if>
    <xsl:if test="$HKMAPartyBIntentToBlankPriorUTINamespace">
      <HKMAPartyBIntentToBlankPriorUTINamespace>
        <xsl:value-of select="$HKMAPartyBIntentToBlankPriorUTINamespace"/>
      </HKMAPartyBIntentToBlankPriorUTINamespace>
    </xsl:if>
    <xsl:if test="$HKMAPartyBPriorUTI">
      <HKMAPartyBPriorUTI>
        <xsl:value-of select="$HKMAPartyBPriorUTI"/>
      </HKMAPartyBPriorUTI>
    </xsl:if>
    <xsl:if test="$HKMAPartyBIntentToBlankPriorUTI">
      <HKMAPartyBIntentToBlankPriorUTI>
        <xsl:value-of select="$HKMAPartyBIntentToBlankPriorUTI"/>
      </HKMAPartyBIntentToBlankPriorUTI>
    </xsl:if>
    <xsl:if test="$HKMAPBClientDataPresent">
      <HKMAPBClientDataPresent>
        <xsl:value-of select="$HKMAPBClientDataPresent"/>
      </HKMAPBClientDataPresent>
    </xsl:if>
    <xsl:if test="$HKMAPBClientRegulatorType">
      <HKMAPBClientRegulatorType>
        <xsl:value-of select="$HKMAPBClientRegulatorType"/>
      </HKMAPBClientRegulatorType>
    </xsl:if>
    <xsl:if test="$HKMAPBClientRoute1Destination">
      <HKMAPBClientRoute1Destination>
        <xsl:value-of select="$HKMAPBClientRoute1Destination"/>
      </HKMAPBClientRoute1Destination>
    </xsl:if>
    <xsl:if test="$HKMAPBClientRoute1Intermediary">
      <HKMAPBClientRoute1Intermediary>
        <xsl:value-of select="$HKMAPBClientRoute1Intermediary"/>
      </HKMAPBClientRoute1Intermediary>
    </xsl:if>
    <xsl:if test="$HKMAPBClientUTINamespace">
      <HKMAPBClientUTINamespace>
        <xsl:value-of select="$HKMAPBClientUTINamespace"/>
      </HKMAPBClientUTINamespace>
    </xsl:if>
    <xsl:if test="$HKMAPBClientIntentToBlankUTINamespace">
      <HKMAPBClientIntentToBlankUTINamespace>
        <xsl:value-of select="$HKMAPBClientIntentToBlankUTINamespace"/>
      </HKMAPBClientIntentToBlankUTINamespace>
    </xsl:if>
    <xsl:if test="$HKMAPBClientUTINamespacePrefix">
      <HKMAPBClientUTINamespacePrefix>
        <xsl:value-of select="$HKMAPBClientUTINamespacePrefix"/>
      </HKMAPBClientUTINamespacePrefix>
    </xsl:if>
    <xsl:if test="$HKMAPBClientUTI">
      <HKMAPBClientUTI>
        <xsl:value-of select="$HKMAPBClientUTI"/>
      </HKMAPBClientUTI>
    </xsl:if>
    <xsl:if test="$HKMAPBClientIntentToBlankUTI">
      <HKMAPBClientIntentToBlankUTI>
        <xsl:value-of select="$HKMAPBClientIntentToBlankUTI"/>
      </HKMAPBClientIntentToBlankUTI>
    </xsl:if>
    <xsl:if test="$HKMAPBClientBrokerBlockUTINamespace">
      <HKMAPBClientBrokerBlockUTINamespace>
        <xsl:value-of select="$HKMAPBClientBrokerBlockUTINamespace"/>
      </HKMAPBClientBrokerBlockUTINamespace>
    </xsl:if>
    <xsl:if test="$HKMAPBClientBrokerIntentToBlankBlockUTINamespace">
      <HKMAPBClientBrokerIntentToBlankBlockUTINamespace>
        <xsl:value-of select="$HKMAPBClientBrokerIntentToBlankBlockUTINamespace"/>
      </HKMAPBClientBrokerIntentToBlankBlockUTINamespace>
    </xsl:if>
    <xsl:if test="$HKMAPBClientBrokerBlockUTI">
      <HKMAPBClientBrokerBlockUTI>
        <xsl:value-of select="$HKMAPBClientBrokerBlockUTI"/>
      </HKMAPBClientBrokerBlockUTI>
    </xsl:if>
    <xsl:if test="$HKMAPBClientBrokerIntentToBlankBlockUTI">
      <HKMAPBClientBrokerIntentToBlankBlockUTI>
        <xsl:value-of select="$HKMAPBClientBrokerIntentToBlankBlockUTI"/>
      </HKMAPBClientBrokerIntentToBlankBlockUTI>
    </xsl:if>
    <xsl:if test="$HKMAPBClientBrokerPriorUTINamespace">
      <HKMAPBClientBrokerPriorUTINamespace>
        <xsl:value-of select="$HKMAPBClientBrokerPriorUTINamespace"/>
      </HKMAPBClientBrokerPriorUTINamespace>
    </xsl:if>
    <xsl:if test="$HKMAPBClientBrokerIntentToBlankPriorUTINamespace">
      <HKMAPBClientBrokerIntentToBlankPriorUTINamespace>
        <xsl:value-of select="$HKMAPBClientBrokerIntentToBlankPriorUTINamespace"/>
      </HKMAPBClientBrokerIntentToBlankPriorUTINamespace>
    </xsl:if>
    <xsl:if test="$HKMAPBClientBrokerPriorUTI">
      <HKMAPBClientBrokerPriorUTI>
        <xsl:value-of select="$HKMAPBClientBrokerPriorUTI"/>
      </HKMAPBClientBrokerPriorUTI>
    </xsl:if>
    <xsl:if test="$HKMAPBClientBrokerIntentToBlankPriorUTI">
      <HKMAPBClientBrokerIntentToBlankPriorUTI>
        <xsl:value-of select="$HKMAPBClientBrokerIntentToBlankPriorUTI"/>
      </HKMAPBClientBrokerIntentToBlankPriorUTI>
    </xsl:if>
    <xsl:if test="$HKMAPBBlockUTINamespace">
      <HKMAPBBlockUTINamespace>
        <xsl:value-of select="$HKMAPBBlockUTINamespace"/>
      </HKMAPBBlockUTINamespace>
    </xsl:if>
    <xsl:if test="$HKMAPBIntentToBlankBlockUTINamespace">
      <HKMAPBIntentToBlankBlockUTINamespace>
        <xsl:value-of select="$HKMAPBIntentToBlankBlockUTINamespace"/>
      </HKMAPBIntentToBlankBlockUTINamespace>
    </xsl:if>
    <xsl:if test="$HKMAPBBlockUTI">
      <HKMAPBBlockUTI>
        <xsl:value-of select="$HKMAPBBlockUTI"/>
      </HKMAPBBlockUTI>
    </xsl:if>
    <xsl:if test="$HKMAPBIntentToBlankBlockUTI">
      <HKMAPBIntentToBlankBlockUTI>
        <xsl:value-of select="$HKMAPBIntentToBlankBlockUTI"/>
      </HKMAPBIntentToBlankBlockUTI>
    </xsl:if>
    <xsl:if test="$HKMAPBPriorUTINamespace">
      <HKMAPBPriorUTINamespace>
        <xsl:value-of select="$HKMAPBPriorUTINamespace"/>
      </HKMAPBPriorUTINamespace>
    </xsl:if>
    <xsl:if test="$HKMAPBIntentToBlankPriorUTINamespace">
      <HKMAPBIntentToBlankPriorUTINamespace>
        <xsl:value-of select="$HKMAPBIntentToBlankPriorUTINamespace"/>
      </HKMAPBIntentToBlankPriorUTINamespace>
    </xsl:if>
    <xsl:if test="$HKMAPBPriorUTI">
      <HKMAPBPriorUTI>
        <xsl:value-of select="$HKMAPBPriorUTI"/>
      </HKMAPBPriorUTI>
    </xsl:if>
    <xsl:if test="$HKMAPBIntentToBlankPriorUTI">
      <HKMAPBIntentToBlankPriorUTI>
        <xsl:value-of select="$HKMAPBIntentToBlankPriorUTI"/>
      </HKMAPBIntentToBlankPriorUTI>
    </xsl:if>
    <xsl:if test="$HKMAClientBlockUTINamespace">
      <HKMAClientBlockUTINamespace>
        <xsl:value-of select="$HKMAClientBlockUTINamespace"/>
      </HKMAClientBlockUTINamespace>
    </xsl:if>
    <xsl:if test="$HKMAClientIntentToBlankBlockUTINamespace">
      <HKMAClientIntentToBlankBlockUTINamespace>
        <xsl:value-of select="$HKMAClientIntentToBlankBlockUTINamespace"/>
      </HKMAClientIntentToBlankBlockUTINamespace>
    </xsl:if>
    <xsl:if test="$HKMAClientBlockUTI">
      <HKMAClientBlockUTI>
        <xsl:value-of select="$HKMAClientBlockUTI"/>
      </HKMAClientBlockUTI>
    </xsl:if>
    <xsl:if test="$HKMAClientIntentToBlankBlockUTI">
      <HKMAClientIntentToBlankBlockUTI>
        <xsl:value-of select="$HKMAClientIntentToBlankBlockUTI"/>
      </HKMAClientIntentToBlankBlockUTI>
    </xsl:if>
    <xsl:if test="$HKMAClientPriorUTINamespace">
      <HKMAClientPriorUTINamespace>
        <xsl:value-of select="$HKMAClientPriorUTINamespace"/>
      </HKMAClientPriorUTINamespace>
    </xsl:if>
    <xsl:if test="$HKMAClientIntentToBlankPriorUTINamespace">
      <HKMAClientIntentToBlankPriorUTINamespace>
        <xsl:value-of select="$HKMAClientIntentToBlankPriorUTINamespace"/>
      </HKMAClientIntentToBlankPriorUTINamespace>
    </xsl:if>
    <xsl:if test="$HKMAClientPriorUTI">
      <HKMAClientPriorUTI>
        <xsl:value-of select="$HKMAClientPriorUTI"/>
      </HKMAClientPriorUTI>
    </xsl:if>
    <xsl:if test="$HKMAClientIntentToBlankPriorUTI">
      <HKMAClientIntentToBlankPriorUTI>
        <xsl:value-of select="$HKMAClientIntentToBlankPriorUTI"/>
      </HKMAClientIntentToBlankPriorUTI>
    </xsl:if>
  </xsl:template>
  <xsl:template name="lcl:Trade.UniqueTradeIdentifier">
    <xsl:param name="Party" select="/.."/>
    <xsl:param name="Jurisdiction" select="/.."/>
    <xsl:param name="Context" select="/.."/>
    <xsl:param name="RelationshipType" select="/.."/>
    <xsl:param name="UTINamespace" select="/.."/>
    <xsl:param name="UTI" select="/.."/>
    <xsl:param name="UTINamespacePrefix" select="/.."/>
    <xsl:param name="IntentToBlankUTINamespace" select="/.."/>
    <xsl:param name="IntentToBlankUTI" select="/.."/>
    <UniqueTradeIdentifier>
      <Party>
        <xsl:value-of select="$Party"/>
      </Party>
      <Jurisdiction>
        <xsl:value-of select="$Jurisdiction"/>
      </Jurisdiction>
      <Context>
        <xsl:value-of select="$Context"/>
      </Context>
      <RelationshipType>
        <xsl:value-of select="$RelationshipType"/>
      </RelationshipType>
      <UTINamespace>
        <xsl:value-of select="$UTINamespace"/>
      </UTINamespace>
      <UTI>
        <xsl:value-of select="$UTI"/>
      </UTI>
      <UTINamespacePrefix>
        <xsl:value-of select="$UTINamespacePrefix"/>
      </UTINamespacePrefix>
      <IntentToBlankUTINamespace>
        <xsl:value-of select="$IntentToBlankUTINamespace"/>
      </IntentToBlankUTINamespace>
      <IntentToBlankUTI>
        <xsl:value-of select="$IntentToBlankUTI"/>
      </IntentToBlankUTI>
    </UniqueTradeIdentifier>
  </xsl:template>
  <xsl:template name="lcl:Trade.GenProdUnderlyer">
    <xsl:param name="UnderlyerType" select="/.."/>
    <xsl:param name="UnderlyerDescription" select="/.."/>
    <xsl:param name="UnderlyerDirectionA" select="/.."/>
    <xsl:param name="UnderlyerFixedRate" select="/.."/>
    <xsl:param name="UnderlyerIDCode" select="/.."/>
    <xsl:param name="UnderlyerIDType" select="/.."/>
    <xsl:param name="UnderlyerReferenceCurrency" select="/.."/>
    <xsl:param name="UnderlyerFXCurrency" select="/.."/>
    <GenProdUnderlyer>
      <UnderlyerType>
        <xsl:value-of select="$UnderlyerType"/>
      </UnderlyerType>
      <UnderlyerDescription>
        <xsl:value-of select="$UnderlyerDescription"/>
      </UnderlyerDescription>
      <UnderlyerDirectionA>
        <xsl:value-of select="$UnderlyerDirectionA"/>
      </UnderlyerDirectionA>
      <UnderlyerFixedRate>
        <xsl:value-of select="$UnderlyerFixedRate"/>
      </UnderlyerFixedRate>
      <UnderlyerIDCode>
        <xsl:value-of select="$UnderlyerIDCode"/>
      </UnderlyerIDCode>
      <UnderlyerIDType>
        <xsl:value-of select="$UnderlyerIDType"/>
      </UnderlyerIDType>
      <UnderlyerReferenceCurrency>
        <xsl:value-of select="$UnderlyerReferenceCurrency"/>
      </UnderlyerReferenceCurrency>
      <UnderlyerFXCurrency>
        <xsl:value-of select="$UnderlyerFXCurrency"/>
      </UnderlyerFXCurrency>
    </GenProdUnderlyer>
  </xsl:template>
  <xsl:template name="lcl:Trade.GenProdNotional">
    <xsl:param name="NotionalCurrency" select="/.."/>
    <xsl:param name="NotionalUnit" select="/.."/>
    <xsl:param name="Notional" select="/.."/>
    <GenProdNotional>
      <NotionalCurrency>
        <xsl:value-of select="$NotionalCurrency"/>
      </NotionalCurrency>
      <NotionalUnit>
        <xsl:value-of select="$NotionalUnit"/>
      </NotionalUnit>
      <Notional>
        <xsl:value-of select="$Notional"/>
      </Notional>
    </GenProdNotional>
  </xsl:template>
  <xsl:template name="lcl:Trade.DayCountFraction">
    <xsl:param name="Schema" select="/.."/>
    <xsl:param name="Fraction" select="/.."/>
    <DayCountFraction>
      <Schema>
        <xsl:value-of select="$Schema"/>
      </Schema>
      <Fraction>
        <xsl:value-of select="$Fraction"/>
      </Fraction>
    </DayCountFraction>
  </xsl:template>
  <xsl:template name="lcl:Trade.PartyClearingDetails">
    <xsl:param name="Party" select="/.."/>
    <xsl:param name="ClearingStatus" select="/.."/>
    <xsl:param name="ClearingHouseTradeID" select="/.."/>
    <xsl:param name="ClearingHouseUpfrontFeeSettlementDate" select="/.."/>
    <xsl:param name="ClearingHousePreferredISIN" select="/.."/>
    <xsl:param name="ClearedTimestamp" select="/.."/>
    <xsl:param name="ClearedUSINamespace" select="/.."/>
    <xsl:param name="ClearedUSI" select="/.."/>
    <xsl:param name="ClearedUTINamespace" select="/.."/>
    <xsl:param name="ClearedUTI" select="/.."/>
    <PartyClearingDetails>
      <Party>
        <xsl:value-of select="$Party"/>
      </Party>
      <xsl:if test="$ClearingStatus">
        <ClearingStatus>
          <xsl:value-of select="$ClearingStatus"/>
        </ClearingStatus>
      </xsl:if>
      <xsl:if test="$ClearingHouseTradeID">
        <ClearingHouseTradeID>
          <xsl:value-of select="$ClearingHouseTradeID"/>
        </ClearingHouseTradeID>
      </xsl:if>
      <xsl:if test="$ClearingHouseUpfrontFeeSettlementDate">
        <ClearingHouseUpfrontFeeSettlementDate>
          <xsl:value-of select="$ClearingHouseUpfrontFeeSettlementDate"/>
        </ClearingHouseUpfrontFeeSettlementDate>
      </xsl:if>
      <xsl:if test="$ClearingHousePreferredISIN">
        <ClearingHousePreferredISIN>
          <xsl:value-of select="$ClearingHousePreferredISIN"/>
        </ClearingHousePreferredISIN>
      </xsl:if>
      <xsl:if test="$ClearedTimestamp">
        <ClearedTimestamp>
          <xsl:value-of select="$ClearedTimestamp"/>
        </ClearedTimestamp>
      </xsl:if>
      <xsl:if test="$ClearedUSINamespace">
        <ClearedUSINamespace>
          <xsl:value-of select="$ClearedUSINamespace"/>
        </ClearedUSINamespace>
      </xsl:if>
      <xsl:if test="$ClearedUSI">
        <ClearedUSI>
          <xsl:value-of select="$ClearedUSI"/>
        </ClearedUSI>
      </xsl:if>
      <xsl:if test="$ClearedUTINamespace">
        <ClearedUTINamespace>
          <xsl:value-of select="$ClearedUTINamespace"/>
        </ClearedUTINamespace>
      </xsl:if>
      <xsl:if test="$ClearedUTI">
        <ClearedUTI>
          <xsl:value-of select="$ClearedUTI"/>
        </ClearedUTI>
      </xsl:if>
    </PartyClearingDetails>
  </xsl:template>
</xsl:stylesheet>
