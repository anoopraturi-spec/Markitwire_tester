<?xml version="1.0"?>
<xsl:stylesheet xmlns:xsl="http://www.w3.org/1999/XSL/Transform" xmlns:lcl="http://www.markitserv.com/detail/SWDMLTrade.xsl" version="1.0" exclude-result-prefixes="lcl">
  <!--
This file was generated from SWDMLTrade.xsd using the
stylesheet tools/xsl/xsd2xsl.xsl. It should be regenerated whenever
the XSD changes.

Usage:

In the extract stylesheet:

    <xsl:import href="SWDMLTrade.xsl"/>
    <xsl:template match="/">
        <xsl:call-template name="SWDMLTrade">
            <xsl:with-param name="..."/>
        </xsl:call-template>
    </xsl:template>

   Defintions for trade XML element content...
-->
  <xsl:template name="lcl:SWDMLTrade">
    <xsl:param name="SWDMLVersion" select="/.."/>
    <xsl:param name="ShortFormInput" select="/.."/>
    <xsl:param name="ProductType" select="/.."/>
    <xsl:param name="ProductSubType" select="/.."/>
    <xsl:param name="ParticipantSupplement" select="/.."/>
    <xsl:param name="ConditionPrecedentBondId" select="/.."/>
    <xsl:param name="ConditionPrecedentBondMaturity" select="/.."/>
    <xsl:param name="AllocatedTrade" select="/.."/>
    <xsl:param name="Allocation" select="/.."/>
    <xsl:param name="PrimeBrokerTrade" select="/.."/>
    <xsl:param name="ReversePrimeBrokerLegalEntities" select="/.."/>
    <xsl:param name="PartyAId">
      <xsl:call-template name="lcl:SWDMLTrade.PartyAId"/>
    </xsl:param>
    <xsl:param name="PartyBId">
      <xsl:call-template name="lcl:SWDMLTrade.PartyBId"/>
    </xsl:param>
    <xsl:param name="PartyCId">
      <xsl:call-template name="lcl:SWDMLTrade.PartyCId"/>
    </xsl:param>
    <xsl:param name="PartyDId">
      <xsl:call-template name="lcl:SWDMLTrade.PartyDId"/>
    </xsl:param>
    <xsl:param name="PartyGId">
      <xsl:call-template name="lcl:SWDMLTrade.PartyGId"/>
    </xsl:param>
    <xsl:param name="Interoperable" select="/.."/>
    <xsl:param name="ExternalInteropabilityId" select="/.."/>
    <xsl:param name="InteropNettingString" select="/.."/>
    <xsl:param name="DirectionA" select="/.."/>
    <xsl:param name="TradeDate" select="/.."/>
    <xsl:param name="StartDateTenor" select="/.."/>
    <xsl:param name="EndDateTenor" select="/.."/>
    <xsl:param name="StartDateDay" select="/.."/>
    <xsl:param name="Tenor" select="/.."/>
    <xsl:param name="StartDate" select="/.."/>
    <xsl:param name="FirstFixedPeriodStartDate" select="/.."/>
    <xsl:param name="FirstFloatPeriodStartDate" select="/.."/>
    <xsl:param name="FirstFloatPeriodStartDate_2" select="/.."/>
    <xsl:param name="EndDate" select="/.."/>
    <xsl:param name="FixedPaymentFreq" select="/.."/>
    <xsl:param name="FixedPaymentFreq_2" select="/.."/>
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
    <xsl:param name="FixedRate_2" select="/.."/>
    <xsl:param name="initialPoints" select="/.."/>
    <xsl:param name="quotationStyle" select="/.."/>
    <xsl:param name="RecoveryRate" select="/.."/>
    <xsl:param name="FixedSettlement" select="/.."/>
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
    <xsl:param name="HasBreak" select="/.."/>
    <xsl:param name="BreakFromSwap" select="/.."/>
    <xsl:param name="BreakOverride" select="/.."/>
    <xsl:param name="BreakCalculationMethod" select="/.."/>
    <xsl:param name="BreakFirstDateTenor" select="/.."/>
    <xsl:param name="BreakFrequency" select="/.."/>
    <xsl:param name="BreakOptionA" select="/.."/>
    <xsl:param name="BreakDate" select="/.."/>
    <xsl:param name="BreakExpirationDate" select="/.."/>
    <xsl:param name="BreakEarliestTime" select="/.."/>
    <xsl:param name="BreakLatestTime" select="/.."/>
    <xsl:param name="BreakCalcAgentA" select="/.."/>
    <xsl:param name="BreakExpiryTime" select="/.."/>
    <xsl:param name="BreakCashSettleCcy" select="/.."/>
    <xsl:param name="BreakLocation" select="/.."/>
    <xsl:param name="BreakHolidayCentre" select="/.."/>
    <xsl:param name="BreakSettlement" select="/.."/>
    <xsl:param name="BreakValuationDate" select="/.."/>
    <xsl:param name="BreakValuationTime" select="/.."/>
    <xsl:param name="BreakSource" select="/.."/>
    <xsl:param name="BreakReferenceBanks" select="/.."/>
    <xsl:param name="BreakQuotation" select="/.."/>
    <xsl:param name="ExchangeUnderlying" select="/.."/>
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
    <xsl:param name="FirstFixedRegPdStartDate" select="/.."/>
    <xsl:param name="FirstFloatRegPdStartDate" select="/.."/>
    <xsl:param name="LastFixedRegPdEndDate" select="/.."/>
    <xsl:param name="LastFloatRegPdEndDate" select="/.."/>
    <xsl:param name="MasterAgreement" select="/.."/>
    <xsl:param name="ManualConfirm" select="/.."/>
    <xsl:param name="NovationExecution" select="/.."/>
    <xsl:param name="ExclFromClearing" select="/.."/>
    <xsl:param name="NonStdSettlInst" select="/.."/>
    <xsl:param name="Normalised" select="/.."/>
    <xsl:param name="DataMigrationId" select="/.."/>
    <xsl:param name="NormalisedStubLength" select="/.."/>
    <xsl:param name="ClientClearing" select="/.."/>
    <xsl:param name="AutoSendForClearing" select="/.."/>
    <xsl:param name="CBClearedTimestamp" select="/.."/>
    <xsl:param name="CBTradeType" select="/.."/>
    <xsl:param name="JFSAMandatoryClearingIndicator" select="/.."/>
    <xsl:param name="CFTCMandatoryClearingIndicator" select="/.."/>
    <xsl:param name="CFTCClearingExemptIndicator1PartyId" select="/.."/>
    <xsl:param name="CFTCClearingExemptIndicator1Value" select="/.."/>
    <xsl:param name="CFTCClearingExemptIndicator2PartyId" select="/.."/>
    <xsl:param name="CFTCClearingExemptIndicator2Value" select="/.."/>
    <xsl:param name="CFTCInterAffiliateExemption" select="/.."/>
    <xsl:param name="NewNovatedCFTCMandatoryClearingIndicator" select="/.."/>
    <xsl:param name="NewNovatedCFTCClearingExemptIndicator1PartyId" select="/.."/>
    <xsl:param name="NewNovatedCFTCClearingExemptIndicator1Value" select="/.."/>
    <xsl:param name="NewNovatedCFTCClearingExemptIndicator2PartyId" select="/.."/>
    <xsl:param name="NewNovatedCFTCClearingExemptIndicator2Value" select="/.."/>
    <xsl:param name="NewNovatedCFTCInterAffiliateExemption" select="/.."/>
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
    <xsl:param name="ClearingBrokerId" select="/.."/>
    <xsl:param name="OriginatingEvent" select="/.."/>
    <xsl:param name="OriginatingTradeId" select="/.."/>
    <xsl:param name="BackLoadingFlag" select="/.."/>
    <xsl:param name="Novation" select="/.."/>
    <xsl:param name="PartialNovation" select="/.."/>
    <xsl:param name="FourWayNovation" select="/.."/>
    <xsl:param name="NovationTradeDate" select="/.."/>
    <xsl:param name="NovationDate" select="/.."/>
    <xsl:param name="NovatedAmount" select="/.."/>
    <xsl:param name="NovatedAmount_2" select="/.."/>
    <xsl:param name="NovatedCurrency" select="/.."/>
    <xsl:param name="NovatedCurrency_2" select="/.."/>
    <xsl:param name="NovatedFV" select="/.."/>
    <xsl:param name="FullFirstCalculationPeriod" select="/.."/>
    <xsl:param name="NonReliance" select="/.."/>
    <xsl:param name="PreserveEarlyTerminationProvision" select="/.."/>
    <xsl:param name="CopyPremiumToNewTrade" select="/.."/>
    <xsl:param name="IntendedClearingHouse" select="/.."/>
    <xsl:param name="AdditionalPayment" select="/.."/>
    <xsl:param name="OptionStyle" select="/.."/>
    <xsl:param name="OptionType" select="/.."/>
    <xsl:param name="OptionExpirationDate" select="/.."/>
    <xsl:param name="OptionExpirationDateConvention" select="/.."/>
    <xsl:param name="OptionHolidayCenters" select="/.."/>
    <xsl:param name="OptionEarliestTime" select="/.."/>
    <xsl:param name="OptionEarliestTimeHolidayCentre" select="/.."/>
    <xsl:param name="OptionExpiryTime" select="/.."/>
    <xsl:param name="OptionExpiryTimeHolidayCentre" select="/.."/>
    <xsl:param name="OptionSpecificExpiryTime" select="/.."/>
    <xsl:param name="OptionLocation" select="/.."/>
    <xsl:param name="OptionCalcAgent" select="/.."/>
    <xsl:param name="OptionAutomaticExercise" select="/.."/>
    <xsl:param name="OptionThreshold" select="/.."/>
    <xsl:param name="ManualExercise" select="/.."/>
    <xsl:param name="OptionWrittenExerciseConf" select="/.."/>
    <xsl:param name="PremiumAmount" select="/.."/>
    <xsl:param name="PremiumCurrency" select="/.."/>
    <xsl:param name="PremiumPaymentDate" select="/.."/>
    <xsl:param name="PremiumHolidayCentres" select="/.."/>
    <xsl:param name="Strike" select="/.."/>
    <xsl:param name="StrikeCurrency" select="/.."/>
    <xsl:param name="StrikePercentage" select="/.."/>
    <xsl:param name="StrikeDate" select="/.."/>
    <xsl:param name="OptionSettlement" select="/.."/>
    <xsl:param name="OptionCashSettlementValuationTime" select="/.."/>
    <xsl:param name="OptionSpecificValuationTime" select="/.."/>
    <xsl:param name="OptionCashSettlementValuationDate" select="/.."/>
    <xsl:param name="OptionCashSettlementPaymentDate" select="/.."/>
    <xsl:param name="OptionCashSettlementMethod" select="/.."/>
    <xsl:param name="OptionCashSettlementQuotationRate" select="/.."/>
    <xsl:param name="OptionCashSettlementRateSource" select="/.."/>
    <xsl:param name="OptionCashSettlementReferenceBanks" select="/.."/>
    <xsl:param name="ClearedPhysicalSettlement" select="/.."/>
    <xsl:param name="ClearingTakeupClientId" select="/.."/>
    <xsl:param name="ClearingTakeupClientName" select="/.."/>
    <xsl:param name="ClearingTakeupClientTradeId" select="/.."/>
    <xsl:param name="ClearingTakeupExecSrcId" select="/.."/>
    <xsl:param name="ClearingTakeupExecSrcName" select="/.."/>
    <xsl:param name="ClearingTakeupExecSrcTradeId" select="/.."/>
    <xsl:param name="ClearingTakeupCorrelationId" select="/.."/>
    <xsl:param name="ClearingTakeupClearingHouseTradeId" select="/.."/>
    <xsl:param name="ClearingTakeupOriginatingEvent" select="/.."/>
    <xsl:param name="ClearingTakeupBlockTradeId" select="/.."/>
    <xsl:param name="AssociatedTrade" select="/.."/>
    <xsl:param name="DocsType" select="/.."/>
    <xsl:param name="DocsSubType" select="/.."/>
    <xsl:param name="ContractualDefinitions" select="/.."/>
    <xsl:param name="ContractualSupplement" select="/.."/>
    <xsl:param name="CanadianSupplement" select="/.."/>
    <xsl:param name="ExchangeTradedContractNearest" select="/.."/>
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
    <xsl:param name="ObligationCategory" select="/.."/>
    <xsl:param name="DesignatedPriority" select="/.."/>
    <xsl:param name="CreditDateAdjustments">
      <xsl:call-template name="lcl:SWDMLTrade.CreditDateAdjustments"/>
    </xsl:param>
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
    <xsl:param name="MortgageInsurer" select="/.."/>
    <xsl:param name="IndexName" select="/.."/>
    <xsl:param name="IndexId" select="/.."/>
    <xsl:param name="IndexAnnexDate" select="/.."/>
    <xsl:param name="IndexTradedRate" select="/.."/>
    <xsl:param name="UpfrontFee" select="/.."/>
    <xsl:param name="UpfrontFeeAmount" select="/.."/>
    <xsl:param name="UpfrontFeeDate" select="/.."/>
    <xsl:param name="UpfrontFeePayer" select="/.."/>
    <xsl:param name="AttachmentPoint" select="/.."/>
    <xsl:param name="ExhaustionPoint" select="/.."/>
    <xsl:param name="PublicationDate" select="/.."/>
    <xsl:param name="MasterAgreementDate" select="/.."/>
    <xsl:param name="MasterAgreementVersion" select="/.."/>
    <xsl:param name="AmendmentTradeDate" select="/.."/>
    <xsl:param name="SettlementCurrency" select="/.."/>
    <xsl:param name="ReferenceCurrency" select="/.."/>
    <xsl:param name="SettlementRateOption" select="/.."/>
    <xsl:param name="NonDeliverable" select="/.."/>
    <xsl:param name="FxFixingDate">
      <xsl:call-template name="lcl:SWDMLTrade.FxFixingDate"/>
    </xsl:param>
    <xsl:param name="SettlementCurrency_2" select="/.."/>
    <xsl:param name="ReferenceCurrency_2" select="/.."/>
    <xsl:param name="SettlementRateOption_2" select="/.."/>
    <xsl:param name="FxFixingDate_2">
      <xsl:call-template name="lcl:SWDMLTrade.FxFixingDate_2"/>
    </xsl:param>
    <xsl:param name="OutsideNovationTradeDate" select="/.."/>
    <xsl:param name="OutsideNovationNovationDate" select="/.."/>
    <xsl:param name="OutsideNovationOutgoingParty" select="/.."/>
    <xsl:param name="OutsideNovationIncomingParty" select="/.."/>
    <xsl:param name="OutsideNovationRemainingParty" select="/.."/>
    <xsl:param name="OutsideNovationFullFirstCalculationPeriod" select="/.."/>
    <xsl:param name="CalcAgentA" select="/.."/>
    <xsl:param name="AmendmentType" select="/.."/>
    <xsl:param name="CancellationType" select="/.."/>
    <xsl:param name="OfflineLeg1" select="/.."/>
    <xsl:param name="OfflineLeg2" select="/.."/>
    <xsl:param name="OfflineSpread" select="/.."/>
    <xsl:param name="OfflineSpreadLeg" select="/.."/>
    <xsl:param name="OfflineSpreadParty" select="/.."/>
    <xsl:param name="OfflineSpreadDirection" select="/.."/>
    <xsl:param name="OfflineAdditionalDetails" select="/.."/>
    <xsl:param name="OfflineOrigRef" select="/.."/>
    <xsl:param name="OfflineOrigRef_2" select="/.."/>
    <xsl:param name="OfflineTradeDesk" select="/.."/>
    <xsl:param name="OfflineTradeDesk_2" select="/.."/>
    <xsl:param name="OfflineProductType" select="/.."/>
    <xsl:param name="OfflineExpirationDate" select="/.."/>
    <xsl:param name="OfflineOptionType" select="/.."/>
    <xsl:param name="EquityRic" select="/.."/>
    <xsl:param name="OptionQuantity" select="/.."/>
    <xsl:param name="OptionNumberOfShares" select="/.."/>
    <xsl:param name="Price" select="/.."/>
    <xsl:param name="PricePerOptionCurrency" select="/.."/>
    <xsl:param name="ExchangeLookAlike" select="/.."/>
    <xsl:param name="AdjustmentMethod" select="/.."/>
    <xsl:param name="MasterConfirmationDate" select="/.."/>
    <xsl:param name="Multiplier" select="/.."/>
    <xsl:param name="OptionExchange" select="/.."/>
    <xsl:param name="RelatedExchange" select="/.."/>
    <xsl:param name="DefaultSettlementMethod" select="/.."/>
    <xsl:param name="SettlementPriceDefaultElectionMethod" select="/.."/>
    <xsl:param name="DesignatedContract" select="/.."/>
    <xsl:param name="FxDeterminationMethod" select="/.."/>
    <xsl:param name="SWFXRateSource" select="/.."/>
    <xsl:param name="SWFXRateSourcePage" select="/.."/>
    <xsl:param name="SWFXHourMinuteTime" select="/.."/>
    <xsl:param name="SWFXBusinessCenter" select="/.."/>
    <xsl:param name="SettlementMethodElectionDate" select="/.."/>
    <xsl:param name="SettlementMethodElectingParty" select="/.."/>
    <xsl:param name="SettlementDateOffset" select="/.."/>
    <xsl:param name="SettlementType" select="/.."/>
    <xsl:param name="SettlementDate" select="/.."/>
    <xsl:param name="MultipleExchangeIndexAnnex" select="/.."/>
    <xsl:param name="ComponentSecurityIndexAnnex" select="/.."/>
    <xsl:param name="LocalJurisdiction" select="/.."/>
    <xsl:param name="OptionHedgingDisruption" select="/.."/>
    <xsl:param name="OptionLossOfStockBorrow" select="/.."/>
    <xsl:param name="OptionMaximumStockLoanRate" select="/.."/>
    <xsl:param name="OptionIncreasedCostOfStockBorrow" select="/.."/>
    <xsl:param name="OptionInitialStockLoanRate" select="/.."/>
    <xsl:param name="OptionIncreasedCostOfHedging" select="/.."/>
    <xsl:param name="OptionForeignOwnershipEvent" select="/.."/>
    <xsl:param name="OptionEntitlement" select="/.."/>
    <xsl:param name="ReferencePriceSource" select="/.."/>
    <xsl:param name="ReferencePricePage" select="/.."/>
    <xsl:param name="ReferencePriceTime" select="/.."/>
    <xsl:param name="ReferencePriceCity" select="/.."/>
    <xsl:param name="MinimumNumberOfOptions" select="/.."/>
    <xsl:param name="IntegralMultiple" select="/.."/>
    <xsl:param name="MaximumNumberOfOptions" select="/.."/>
    <xsl:param name="ExerciseCommencementDate" select="/.."/>
    <xsl:param name="BermudaExerciseDates">
      <xsl:call-template name="lcl:SWDMLTrade.BermudaExerciseDates"/>
    </xsl:param>
    <xsl:param name="BermudaFrequency" select="/.."/>
    <xsl:param name="BermudaFirstDate" select="/.."/>
    <xsl:param name="BermudaFinalDate" select="/.."/>
    <xsl:param name="LatestExerciseTimeMethod" select="/.."/>
    <xsl:param name="LatestExerciseSpecificTime" select="/.."/>
    <xsl:param name="DcCurrency" select="/.."/>
    <xsl:param name="DcDelta" select="/.."/>
    <xsl:param name="DcEventTypeA" select="/.."/>
    <xsl:param name="DcExchange" select="/.."/>
    <xsl:param name="DcExpiryDate" select="/.."/>
    <xsl:param name="DcFuturesCode" select="/.."/>
    <xsl:param name="DcOffshoreCross" select="/.."/>
    <xsl:param name="DcOffshoreCrossLocation" select="/.."/>
    <xsl:param name="DcPrice" select="/.."/>
    <xsl:param name="DcQuantity" select="/.."/>
    <xsl:param name="DcRequired" select="/.."/>
    <xsl:param name="DcRic" select="/.."/>
    <xsl:param name="DcDescription" select="/.."/>
    <xsl:param name="AveragingInOut" select="/.."/>
    <xsl:param name="AveragingDateTimes">
      <xsl:call-template name="lcl:SWDMLTrade.AveragingDateTimes"/>
    </xsl:param>
    <xsl:param name="MarketDisruption" select="/.."/>
    <xsl:param name="AveragingFrequency" select="/.."/>
    <xsl:param name="AveragingStartDate" select="/.."/>
    <xsl:param name="AveragingEndDate" select="/.."/>
    <xsl:param name="AveragingBusinessDayConvention" select="/.."/>
    <xsl:param name="ReferenceFXRate" select="/.."/>
    <xsl:param name="HedgeLevel" select="/.."/>
    <xsl:param name="Basis" select="/.."/>
    <xsl:param name="ImpliedLevel" select="/.."/>
    <xsl:param name="PremiumPercent" select="/.."/>
    <xsl:param name="StrikePercent" select="/.."/>
    <xsl:param name="BaseNotional" select="/.."/>
    <xsl:param name="BaseNotionalCurrency" select="/.."/>
    <xsl:param name="BreakOutTrade" select="/.."/>
    <xsl:param name="SplitCollateral" select="/.."/>
    <xsl:param name="OpenUnits" select="/.."/>
    <xsl:param name="DeclaredCashDividendPercentage" select="/.."/>
    <xsl:param name="DeclaredCashEquivalentDividendPercentage" select="/.."/>
    <xsl:param name="DividendPayer" select="/.."/>
    <xsl:param name="DividendReceiver" select="/.."/>
    <xsl:param name="DividendPeriods">
      <xsl:call-template name="lcl:SWDMLTrade.DividendPeriods"/>
    </xsl:param>
    <xsl:param name="SpecialDividends" select="/.."/>
    <xsl:param name="MaterialDividend" select="/.."/>
    <xsl:param name="FixedPayer" select="/.."/>
    <xsl:param name="FixedReceiver" select="/.."/>
    <xsl:param name="FixedPeriods">
      <xsl:call-template name="lcl:SWDMLTrade.FixedPeriods"/>
    </xsl:param>
    <xsl:param name="EquityAveragingObservations">
      <xsl:call-template name="lcl:SWDMLTrade.EquityAveragingObservations"/>
    </xsl:param>
    <xsl:param name="EquityInitialSpot" select="/.."/>
    <xsl:param name="EquityCap" select="/.."/>
    <xsl:param name="EquityCapPercentage" select="/.."/>
    <xsl:param name="EquityFloor" select="/.."/>
    <xsl:param name="EquityFloorPercentage" select="/.."/>
    <xsl:param name="EquityNotional" select="/.."/>
    <xsl:param name="EquityNotionalCurrency" select="/.."/>
    <xsl:param name="EquityFrequency" select="/.."/>
    <xsl:param name="EquityValuationMethod" select="/.."/>
    <xsl:param name="EquityFrequencyConvention" select="/.."/>
    <xsl:param name="EquityFreqFirstDate" select="/.."/>
    <xsl:param name="EquityFreqFinalDate" select="/.."/>
    <xsl:param name="EquityFreqRoll" select="/.."/>
    <xsl:param name="EquityListedValuationDates">
      <xsl:call-template name="lcl:SWDMLTrade.EquityListedValuationDates"/>
    </xsl:param>
    <xsl:param name="EquityListedDatesConvention" select="/.."/>
    <xsl:param name="StrategyType" select="/.."/>
    <xsl:param name="StrategyDeltaLeg" select="/.."/>
    <xsl:param name="StrategyDeltaQuantity" select="/.."/>
    <xsl:param name="StrategyComments" select="/.."/>
    <xsl:param name="StrategyLegs">
      <xsl:call-template name="lcl:SWDMLTrade.StrategyLegs"/>
    </xsl:param>
    <xsl:param name="VegaNotional" select="/.."/>
    <xsl:param name="ExpectedN" select="/.."/>
    <xsl:param name="ExpectedNOverride" select="/.."/>
    <xsl:param name="VarianceAmount" select="/.."/>
    <xsl:param name="VarianceStrikePrice" select="/.."/>
    <xsl:param name="VolatilityStrikePrice" select="/.."/>
    <xsl:param name="VarianceCapIndicator" select="/.."/>
    <xsl:param name="VarianceCapFactor" select="/.."/>
    <xsl:param name="TotalVarianceCap" select="/.."/>
    <xsl:param name="TotalVolatilityCap" select="/.."/>
    <xsl:param name="ObservationStartDate" select="/.."/>
    <xsl:param name="ValuationDate" select="/.."/>
    <xsl:param name="InitialSharePriceOrIndexLevel" select="/.."/>
    <xsl:param name="ClosingSharePriceOrClosingIndexLevelIndicator" select="/.."/>
    <xsl:param name="FuturesPriceValuation" select="/.."/>
    <xsl:param name="AllDividends" select="/.."/>
    <xsl:param name="SettlementCurrencyVegaNotional" select="/.."/>
    <xsl:param name="VegaFxRate" select="/.."/>
    <xsl:param name="HolidayDates">
      <xsl:call-template name="lcl:SWDMLTrade.HolidayDates"/>
    </xsl:param>
    <xsl:param name="DispLegs">
      <xsl:call-template name="lcl:SWDMLTrade.DispLegs"/>
    </xsl:param>
    <xsl:param name="DispLegsSW">
      <xsl:call-template name="lcl:SWDMLTrade.DispLegsSW"/>
    </xsl:param>
    <xsl:param name="BulletIndicator" select="/.."/>
    <xsl:param name="DocsSelection" select="/.."/>
    <xsl:param name="NovationReporting">
      <xsl:call-template name="lcl:SWDMLTrade.NovationReporting"/>
    </xsl:param>
    <xsl:param name="InterestLegDrivenIndicator" select="/.."/>
    <xsl:param name="EquityFrontStub" select="/.."/>
    <xsl:param name="EquityEndStub" select="/.."/>
    <xsl:param name="InterestFrontStub" select="/.."/>
    <xsl:param name="InterestEndStub" select="/.."/>
    <xsl:param name="FixedRateIndicator" select="/.."/>
    <xsl:param name="EswFixingDateOffset" select="/.."/>
    <xsl:param name="DividendPaymentDates" select="/.."/>
    <xsl:param name="DividendPaymentOffset" select="/.."/>
    <xsl:param name="DividendPercentage" select="/.."/>
    <xsl:param name="DividendReinvestment" select="/.."/>
    <xsl:param name="EswDeclaredCashDividendPercentage" select="/.."/>
    <xsl:param name="EswDeclaredCashEquivalentDividendPercentage" select="/.."/>
    <xsl:param name="EswDividendSettlementCurrency" select="/.."/>
    <xsl:param name="EswNonCashDividendTreatment" select="/.."/>
    <xsl:param name="EswDividendComposition" select="/.."/>
    <xsl:param name="EswSpecialDividends" select="/.."/>
    <xsl:param name="EswDividendValuationOffset" select="/.."/>
    <xsl:param name="EswDividendValuationFrequency" select="/.."/>
    <xsl:param name="EswDividendInitialValuation" select="/.."/>
    <xsl:param name="EswDividendFinalValuation" select="/.."/>
    <xsl:param name="EswDividendValuationDay" select="/.."/>
    <xsl:param name="EswDividendValuationCustomDatesInterim">
      <xsl:call-template name="lcl:SWDMLTrade.EswDividendValuationCustomDatesInterim"/>
    </xsl:param>
    <xsl:param name="EswDividendValuationCustomDateFinal" select="/.."/>
    <xsl:param name="ExitReason" select="/.."/>
    <xsl:param name="TransactionDate" select="/.."/>
    <xsl:param name="EffectiveDate" select="/.."/>
    <xsl:param name="EquityHolidayCentres" select="/.."/>
    <xsl:param name="OtherValuationBusinessCenters" select="/.."/>
    <xsl:param name="EswFuturesPriceValuation" select="/.."/>
    <xsl:param name="EswFpvFinalPriceElectionFallback" select="/.."/>
    <xsl:param name="EswDesignatedMaturity" select="/.."/>
    <xsl:param name="EswEquityValConvention" select="/.."/>
    <xsl:param name="EswInterestFloatConvention" select="/.."/>
    <xsl:param name="EswInterestFloatDayBasis" select="/.."/>
    <xsl:param name="EswInterestFloatingRateIndex" select="/.."/>
    <xsl:param name="EswInterestFixedRate" select="/.."/>
    <xsl:param name="EswInterestSpreadOverIndex" select="/.."/>
    <xsl:param name="EswLocalJurisdiction" select="/.."/>
    <xsl:param name="EswReferencePriceSource" select="/.."/>
    <xsl:param name="EswReferencePricePage" select="/.."/>
    <xsl:param name="EswReferencePriceTime" select="/.."/>
    <xsl:param name="EswReferencePriceCity" select="/.."/>
    <xsl:param name="EswNotionalAmount" select="/.."/>
    <xsl:param name="EswNotionalCurrency" select="/.."/>
    <xsl:param name="EswOpenUnits" select="/.."/>
    <xsl:param name="FeeIn" select="/.."/>
    <xsl:param name="FeeInOutIndicator" select="/.."/>
    <xsl:param name="FeeOut" select="/.."/>
    <xsl:param name="FinalPriceDefaultElection" select="/.."/>
    <xsl:param name="FinalValuationDate" select="/.."/>
    <xsl:param name="FullyFundedAmount" select="/.."/>
    <xsl:param name="FullyFundedIndicator" select="/.."/>
    <xsl:param name="FullyFundedFixedRate" select="/.."/>
    <xsl:param name="FullyFundedDayCountFract" select="/.."/>
    <xsl:param name="InitialPrice" select="/.."/>
    <xsl:param name="InitialPriceElection" select="/.."/>
    <xsl:param name="EquityNotionalReset" select="/.."/>
    <xsl:param name="EswReferenceInitialPrice" select="/.."/>
    <xsl:param name="EswReferenceFXRate" select="/.."/>
    <xsl:param name="PaymentDateOffset" select="/.."/>
    <xsl:param name="PaymentFrequency" select="/.."/>
    <xsl:param name="EswFixingHolidayCentres" select="/.."/>
    <xsl:param name="EswPaymentHolidayCentres" select="/.."/>
    <xsl:param name="ReturnType" select="/.."/>
    <xsl:param name="Synthetic" select="/.."/>
    <xsl:param name="TerminationDate" select="/.."/>
    <xsl:param name="ValuationDay" select="/.."/>
    <xsl:param name="PaymentDay" select="/.."/>
    <xsl:param name="ValuationFrequency" select="/.."/>
    <xsl:param name="ValuationStartDate" select="/.."/>
    <xsl:param name="EswSchedulingMethod" select="/.."/>
    <xsl:param name="EswValuationDates">
      <xsl:call-template name="lcl:SWDMLTrade.EswValuationDates"/>
    </xsl:param>
    <xsl:param name="EswFixingDates">
      <xsl:call-template name="lcl:SWDMLTrade.EswFixingDates"/>
    </xsl:param>
    <xsl:param name="EswInterestLegPaymentDates">
      <xsl:call-template name="lcl:SWDMLTrade.EswInterestLegPaymentDates"/>
    </xsl:param>
    <xsl:param name="EswEquityLegPaymentDates">
      <xsl:call-template name="lcl:SWDMLTrade.EswEquityLegPaymentDates"/>
    </xsl:param>
    <xsl:param name="EswCompoundingDates">
      <xsl:call-template name="lcl:SWDMLTrade.EswCompoundingDates"/>
    </xsl:param>
    <xsl:param name="EswCompoundingMethod" select="/.."/>
    <xsl:param name="EswCompoundingFrequency" select="/.."/>
    <xsl:param name="EswInterpolationMethod" select="/.."/>
    <xsl:param name="EswInterpolationPeriod" select="/.."/>
    <xsl:param name="EswAveragingDatesIndicator" select="/.."/>
    <xsl:param name="EswADTVIndicator" select="/.."/>
    <xsl:param name="EswLimitationPercentage" select="/.."/>
    <xsl:param name="EswLimitationPeriod" select="/.."/>
    <xsl:param name="EswStockLoanRateIndicator" select="/.."/>
    <xsl:param name="EswMaximumStockLoanRate" select="/.."/>
    <xsl:param name="EswInitialStockLoanRate" select="/.."/>
    <xsl:param name="EswOptionalEarlyTermination" select="/.."/>
    <xsl:param name="EswBreakFundingRecovery" select="/.."/>
    <xsl:param name="EswBreakFeeElection" select="/.."/>
    <xsl:param name="EswBreakFeeRate" select="/.."/>
    <xsl:param name="EswFinalPriceFee" select="/.."/>
    <xsl:param name="EswFinalPriceFeeAmount" select="/.."/>
    <xsl:param name="EswFinalPriceFeeCurrency" select="/.."/>
    <xsl:param name="EswRightToIncrease" select="/.."/>
    <xsl:param name="EswGrossPrice" select="/.."/>
    <xsl:param name="EswApplicableRegion" select="/.."/>
    <xsl:param name="EswDividendComponent" select="/.."/>
    <xsl:param name="EswEarlyFinalValuationDateElection" select="/.."/>
    <xsl:param name="EswEarlyTerminationElectingParty">
      <xsl:call-template name="lcl:SWDMLTrade.EswEarlyTerminationElectingParty"/>
    </xsl:param>
    <xsl:param name="NoticePeriodPtyA" select="/.."/>
    <xsl:param name="NoticePeriodPtyB" select="/.."/>
    <xsl:param name="EswInsolvencyFiling" select="/.."/>
    <xsl:param name="EswLossOfStockBorrow" select="/.."/>
    <xsl:param name="EswIncreasedCostOfStockBorrow" select="/.."/>
    <xsl:param name="EswBulletCompoundingSpread" select="/.."/>
    <xsl:param name="EswSpecifiedExchange" select="/.."/>
    <xsl:param name="NCCreditProductType" select="/.."/>
    <xsl:param name="NCIndivTradeSummary" select="/.."/>
    <xsl:param name="NCNovationBlockID" select="/.."/>
    <xsl:param name="NCNCMID" select="/.."/>
    <xsl:param name="NCRPOldTRN" select="/.."/>
    <xsl:param name="NCCEqualsCEligible" select="/.."/>
    <xsl:param name="NCSummaryLinkID" select="/.."/>
    <xsl:param name="MandatoryClearingIndicator" select="/.."/>
    <xsl:param name="MandatoryClearingHouseId" select="/.."/>
    <xsl:param name="MandatoryClearingHouseIdForUnderlyingSwap" select="/.."/>
    <xsl:param name="NCORFundId" select="/.."/>
    <xsl:param name="NCORFundName" select="/.."/>
    <xsl:param name="NCRPFundId" select="/.."/>
    <xsl:param name="NCRPFundName" select="/.."/>
    <xsl:param name="NCEEFundId" select="/.."/>
    <xsl:param name="NCEEFundName" select="/.."/>
    <xsl:param name="NCRecoveryFactor" select="/.."/>
    <xsl:param name="NCFixedSettlement" select="/.."/>
    <xsl:param name="NCSwaptionDocsType" select="/.."/>
    <xsl:param name="NCAdditionalMatrixProvision" select="/.."/>
    <xsl:param name="NCSwaptionPublicationDate" select="/.."/>
    <xsl:param name="NCOptionDirectionA" select="/.."/>
    <xsl:param name="EquityBackLoadingFlag" select="/.."/>
    <xsl:param name="MigrationReferences">
      <xsl:call-template name="lcl:SWDMLTrade.MigrationReferences"/>
    </xsl:param>
    <xsl:param name="Rule15A-6" select="/.."/>
    <xsl:param name="HedgingParty">
      <xsl:call-template name="lcl:SWDMLTrade.HedgingParty"/>
    </xsl:param>
    <xsl:param name="DeterminingParty">
      <xsl:call-template name="lcl:SWDMLTrade.DeterminingParty"/>
    </xsl:param>
    <xsl:param name="CalculationAgent">
      <xsl:call-template name="lcl:SWDMLTrade.CalculationAgent"/>
    </xsl:param>
    <xsl:param name="IndependentAmount2">
      <xsl:call-template name="lcl:SWDMLTrade.IndependentAmount2"/>
    </xsl:param>
    <xsl:param name="NotionalFutureValue" select="/.."/>
    <xsl:param name="NotionalSchedule">
      <xsl:call-template name="lcl:SWDMLTrade.NotionalSchedule"/>
    </xsl:param>
    <xsl:param name="SendForPublishing" select="/.."/>
    <xsl:param name="SubscriberId" select="/.."/>
    <xsl:param name="ModifiedEquityDelivery" select="/.."/>
    <xsl:param name="SettledEntityMatrixSource" select="/.."/>
    <xsl:param name="SettledEntityMatrixDate" select="/.."/>
    <xsl:param name="AdditionalTerms" select="/.."/>
    <xsl:param name="NovationInitiatedBy" select="/.."/>
    <xsl:param name="ReportingData" select="/.."/>
    <xsl:param name="DFData" select="/.."/>
    <xsl:param name="JFSAData" select="/.."/>
    <xsl:param name="ESMAData" select="/.."/>
    <xsl:param name="HKMAData" select="/.."/>
    <xsl:param name="MidMarketPriceType" select="/.."/>
    <xsl:param name="MidMarketPriceValue" select="/.."/>
    <xsl:param name="MidMarketPriceCurrency" select="/.."/>
    <xsl:param name="IntentToBlankMidMarketCurrency" select="/.."/>
    <xsl:param name="IntentToBlankMidMarketPrice" select="/.."/>
    <xsl:param name="NovationFeeMidMarketPriceType" select="/.."/>
    <xsl:param name="NovationFeeMidMarketPriceValue" select="/.."/>
    <xsl:param name="NovationFeeMidMarketPriceCurrency" select="/.."/>
    <xsl:param name="NovationFeeIntentToBlankMidMarketCurrency" select="/.."/>
    <xsl:param name="NovationFeeIntentToBlankMidMarketPrice" select="/.."/>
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
    <xsl:param name="DayCountFraction" select="/.."/>
    <xsl:param name="ClearingOutsideMW" select="/.."/>
    <xsl:param name="ClearingOutsideMWStatus" select="/.."/>
    <xsl:param name="ClearingDetails" select="/.."/>
    <xsl:param name="version" select="/.."/>
    <SWDMLTrade>
      <xsl:if test="$version">
        <xsl:attribute name="version">
          <xsl:value-of select="$version"/>
        </xsl:attribute>
      </xsl:if>
      <SWDMLVersion>
        <xsl:value-of select="$SWDMLVersion"/>
      </SWDMLVersion>
      <ShortFormInput>
        <xsl:value-of select="$ShortFormInput"/>
      </ShortFormInput>
      <ProductType>
        <xsl:value-of select="$ProductType"/>
      </ProductType>
      <ProductSubType>
        <xsl:value-of select="$ProductSubType"/>
      </ProductSubType>
      <ParticipantSupplement>
        <xsl:value-of select="$ParticipantSupplement"/>
      </ParticipantSupplement>
      <ConditionPrecedentBondId>
        <xsl:value-of select="$ConditionPrecedentBondId"/>
      </ConditionPrecedentBondId>
      <ConditionPrecedentBondMaturity>
        <xsl:value-of select="$ConditionPrecedentBondMaturity"/>
      </ConditionPrecedentBondMaturity>
      <AllocatedTrade>
        <xsl:value-of select="$AllocatedTrade"/>
      </AllocatedTrade>
      <xsl:copy-of select="$Allocation"/>
      <PrimeBrokerTrade>
        <xsl:value-of select="$PrimeBrokerTrade"/>
      </PrimeBrokerTrade>
      <ReversePrimeBrokerLegalEntities>
        <xsl:value-of select="$ReversePrimeBrokerLegalEntities"/>
      </ReversePrimeBrokerLegalEntities>
      <xsl:copy-of select="$PartyAId"/>
      <xsl:copy-of select="$PartyBId"/>
      <xsl:copy-of select="$PartyCId"/>
      <xsl:copy-of select="$PartyDId"/>
      <xsl:copy-of select="$PartyGId"/>
      <Interoperable>
        <xsl:value-of select="$Interoperable"/>
      </Interoperable>
      <ExternalInteropabilityId>
        <xsl:value-of select="$ExternalInteropabilityId"/>
      </ExternalInteropabilityId>
      <InteropNettingString>
        <xsl:value-of select="$InteropNettingString"/>
      </InteropNettingString>
      <DirectionA>
        <xsl:value-of select="$DirectionA"/>
      </DirectionA>
      <TradeDate>
        <xsl:value-of select="$TradeDate"/>
      </TradeDate>
      <StartDateTenor>
        <xsl:value-of select="$StartDateTenor"/>
      </StartDateTenor>
      <EndDateTenor>
        <xsl:value-of select="$EndDateTenor"/>
      </EndDateTenor>
      <StartDateDay>
        <xsl:value-of select="$StartDateDay"/>
      </StartDateDay>
      <Tenor>
        <xsl:value-of select="$Tenor"/>
      </Tenor>
      <StartDate>
        <xsl:value-of select="$StartDate"/>
      </StartDate>
      <FirstFixedPeriodStartDate>
        <xsl:value-of select="$FirstFixedPeriodStartDate"/>
      </FirstFixedPeriodStartDate>
      <FirstFloatPeriodStartDate>
        <xsl:value-of select="$FirstFloatPeriodStartDate"/>
      </FirstFloatPeriodStartDate>
      <FirstFloatPeriodStartDate_2>
        <xsl:value-of select="$FirstFloatPeriodStartDate_2"/>
      </FirstFloatPeriodStartDate_2>
      <EndDate>
        <xsl:value-of select="$EndDate"/>
      </EndDate>
      <FixedPaymentFreq>
        <xsl:value-of select="$FixedPaymentFreq"/>
      </FixedPaymentFreq>
      <FixedPaymentFreq_2>
        <xsl:value-of select="$FixedPaymentFreq_2"/>
      </FixedPaymentFreq_2>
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
      <FixedRate_2>
        <xsl:value-of select="$FixedRate_2"/>
      </FixedRate_2>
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
      <IndexTenor1_2>
        <xsl:value-of select="$IndexTenor1_2"/>
      </IndexTenor1_2>
      <LinearInterpolation>
        <xsl:value-of select="$LinearInterpolation"/>
      </LinearInterpolation>
      <LinearInterpolation_2>
        <xsl:value-of select="$LinearInterpolation_2"/>
      </LinearInterpolation_2>
      <IndexTenor2>
        <xsl:value-of select="$IndexTenor2"/>
      </IndexTenor2>
      <IndexTenor2_2>
        <xsl:value-of select="$IndexTenor2_2"/>
      </IndexTenor2_2>
      <InitialInterpolationIndex>
        <xsl:value-of select="$InitialInterpolationIndex"/>
      </InitialInterpolationIndex>
      <InitialInterpolationIndex_2>
        <xsl:value-of select="$InitialInterpolationIndex_2"/>
      </InitialInterpolationIndex_2>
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
      <HasBreak>
        <xsl:value-of select="$HasBreak"/>
      </HasBreak>
      <BreakFromSwap>
        <xsl:value-of select="$BreakFromSwap"/>
      </BreakFromSwap>
      <BreakOverride>
        <xsl:value-of select="$BreakOverride"/>
      </BreakOverride>
      <BreakCalculationMethod>
        <xsl:value-of select="$BreakCalculationMethod"/>
      </BreakCalculationMethod>
      <BreakFirstDateTenor>
        <xsl:value-of select="$BreakFirstDateTenor"/>
      </BreakFirstDateTenor>
      <BreakFrequency>
        <xsl:value-of select="$BreakFrequency"/>
      </BreakFrequency>
      <BreakOptionA>
        <xsl:value-of select="$BreakOptionA"/>
      </BreakOptionA>
      <BreakDate>
        <xsl:value-of select="$BreakDate"/>
      </BreakDate>
      <BreakExpirationDate>
        <xsl:value-of select="$BreakExpirationDate"/>
      </BreakExpirationDate>
      <BreakEarliestTime>
        <xsl:value-of select="$BreakEarliestTime"/>
      </BreakEarliestTime>
      <BreakLatestTime>
        <xsl:value-of select="$BreakLatestTime"/>
      </BreakLatestTime>
      <BreakCalcAgentA>
        <xsl:value-of select="$BreakCalcAgentA"/>
      </BreakCalcAgentA>
      <BreakExpiryTime>
        <xsl:value-of select="$BreakExpiryTime"/>
      </BreakExpiryTime>
      <BreakCashSettleCcy>
        <xsl:value-of select="$BreakCashSettleCcy"/>
      </BreakCashSettleCcy>
      <BreakLocation>
        <xsl:value-of select="$BreakLocation"/>
      </BreakLocation>
      <BreakHolidayCentre>
        <xsl:value-of select="$BreakHolidayCentre"/>
      </BreakHolidayCentre>
      <BreakSettlement>
        <xsl:value-of select="$BreakSettlement"/>
      </BreakSettlement>
      <BreakValuationDate>
        <xsl:value-of select="$BreakValuationDate"/>
      </BreakValuationDate>
      <BreakValuationTime>
        <xsl:value-of select="$BreakValuationTime"/>
      </BreakValuationTime>
      <BreakSource>
        <xsl:value-of select="$BreakSource"/>
      </BreakSource>
      <BreakReferenceBanks>
        <xsl:value-of select="$BreakReferenceBanks"/>
      </BreakReferenceBanks>
      <BreakQuotation>
        <xsl:value-of select="$BreakQuotation"/>
      </BreakQuotation>
      <ExchangeUnderlying>
        <xsl:value-of select="$ExchangeUnderlying"/>
      </ExchangeUnderlying>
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
      <ManualConfirm>
        <xsl:value-of select="$ManualConfirm"/>
      </ManualConfirm>
      <xsl:if test="$NovationExecution">
        <NovationExecution>
          <xsl:value-of select="$NovationExecution"/>
        </NovationExecution>
      </xsl:if>
      <ExclFromClearing>
        <xsl:value-of select="$ExclFromClearing"/>
      </ExclFromClearing>
      <NonStdSettlInst>
        <xsl:value-of select="$NonStdSettlInst"/>
      </NonStdSettlInst>
      <Normalised>
        <xsl:value-of select="$Normalised"/>
      </Normalised>
      <DataMigrationId>
        <xsl:value-of select="$DataMigrationId"/>
      </DataMigrationId>
      <NormalisedStubLength>
        <xsl:value-of select="$NormalisedStubLength"/>
      </NormalisedStubLength>
      <ClientClearing>
        <xsl:value-of select="$ClientClearing"/>
      </ClientClearing>
      <AutoSendForClearing>
        <xsl:value-of select="$AutoSendForClearing"/>
      </AutoSendForClearing>
      <xsl:if test="$CBClearedTimestamp">
        <CBClearedTimestamp>
          <xsl:value-of select="$CBClearedTimestamp"/>
        </CBClearedTimestamp>
      </xsl:if>
      <xsl:if test="$CBTradeType">
        <CBTradeType>
          <xsl:value-of select="$CBTradeType"/>
        </CBTradeType>
      </xsl:if>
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
      <NewNovatedCFTCMandatoryClearingIndicator>
        <xsl:value-of select="$NewNovatedCFTCMandatoryClearingIndicator"/>
      </NewNovatedCFTCMandatoryClearingIndicator>
      <NewNovatedCFTCClearingExemptIndicator1PartyId>
        <xsl:value-of select="$NewNovatedCFTCClearingExemptIndicator1PartyId"/>
      </NewNovatedCFTCClearingExemptIndicator1PartyId>
      <NewNovatedCFTCClearingExemptIndicator1Value>
        <xsl:value-of select="$NewNovatedCFTCClearingExemptIndicator1Value"/>
      </NewNovatedCFTCClearingExemptIndicator1Value>
      <NewNovatedCFTCClearingExemptIndicator2PartyId>
        <xsl:value-of select="$NewNovatedCFTCClearingExemptIndicator2PartyId"/>
      </NewNovatedCFTCClearingExemptIndicator2PartyId>
      <NewNovatedCFTCClearingExemptIndicator2Value>
        <xsl:value-of select="$NewNovatedCFTCClearingExemptIndicator2Value"/>
      </NewNovatedCFTCClearingExemptIndicator2Value>
      <xsl:if test="$NewNovatedCFTCInterAffiliateExemption">
        <NewNovatedCFTCInterAffiliateExemption>
          <xsl:value-of select="$NewNovatedCFTCInterAffiliateExemption"/>
        </NewNovatedCFTCInterAffiliateExemption>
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
      <ClearingBrokerId>
        <xsl:value-of select="$ClearingBrokerId"/>
      </ClearingBrokerId>
      <xsl:if test="$OriginatingEvent">
        <OriginatingEvent>
          <xsl:value-of select="$OriginatingEvent"/>
        </OriginatingEvent>
      </xsl:if>
      <xsl:if test="$OriginatingTradeId">
        <OriginatingTradeId>
          <xsl:value-of select="$OriginatingTradeId"/>
        </OriginatingTradeId>
      </xsl:if>
      <xsl:if test="$BackLoadingFlag">
        <BackLoadingFlag>
          <xsl:value-of select="$BackLoadingFlag"/>
        </BackLoadingFlag>
      </xsl:if>
      <Novation>
        <xsl:value-of select="$Novation"/>
      </Novation>
      <PartialNovation>
        <xsl:value-of select="$PartialNovation"/>
      </PartialNovation>
      <FourWayNovation>
        <xsl:value-of select="$FourWayNovation"/>
      </FourWayNovation>
      <NovationTradeDate>
        <xsl:value-of select="$NovationTradeDate"/>
      </NovationTradeDate>
      <NovationDate>
        <xsl:value-of select="$NovationDate"/>
      </NovationDate>
      <NovatedAmount>
        <xsl:value-of select="$NovatedAmount"/>
      </NovatedAmount>
      <NovatedAmount_2>
        <xsl:value-of select="$NovatedAmount_2"/>
      </NovatedAmount_2>
      <NovatedCurrency>
        <xsl:value-of select="$NovatedCurrency"/>
      </NovatedCurrency>
      <NovatedCurrency_2>
        <xsl:value-of select="$NovatedCurrency_2"/>
      </NovatedCurrency_2>
      <NovatedFV>
        <xsl:value-of select="$NovatedFV"/>
      </NovatedFV>
      <FullFirstCalculationPeriod>
        <xsl:value-of select="$FullFirstCalculationPeriod"/>
      </FullFirstCalculationPeriod>
      <NonReliance>
        <xsl:value-of select="$NonReliance"/>
      </NonReliance>
      <PreserveEarlyTerminationProvision>
        <xsl:value-of select="$PreserveEarlyTerminationProvision"/>
      </PreserveEarlyTerminationProvision>
      <CopyPremiumToNewTrade>
        <xsl:value-of select="$CopyPremiumToNewTrade"/>
      </CopyPremiumToNewTrade>
      <IntendedClearingHouse>
        <xsl:value-of select="$IntendedClearingHouse"/>
      </IntendedClearingHouse>
      <xsl:copy-of select="$AdditionalPayment"/>
      <OptionStyle>
        <xsl:value-of select="$OptionStyle"/>
      </OptionStyle>
      <OptionType>
        <xsl:value-of select="$OptionType"/>
      </OptionType>
      <OptionExpirationDate>
        <xsl:value-of select="$OptionExpirationDate"/>
      </OptionExpirationDate>
      <OptionExpirationDateConvention>
        <xsl:value-of select="$OptionExpirationDateConvention"/>
      </OptionExpirationDateConvention>
      <OptionHolidayCenters>
        <xsl:value-of select="$OptionHolidayCenters"/>
      </OptionHolidayCenters>
      <OptionEarliestTime>
        <xsl:value-of select="$OptionEarliestTime"/>
      </OptionEarliestTime>
      <OptionEarliestTimeHolidayCentre>
        <xsl:value-of select="$OptionEarliestTimeHolidayCentre"/>
      </OptionEarliestTimeHolidayCentre>
      <OptionExpiryTime>
        <xsl:value-of select="$OptionExpiryTime"/>
      </OptionExpiryTime>
      <OptionExpiryTimeHolidayCentre>
        <xsl:value-of select="$OptionExpiryTimeHolidayCentre"/>
      </OptionExpiryTimeHolidayCentre>
      <OptionSpecificExpiryTime>
        <xsl:value-of select="$OptionSpecificExpiryTime"/>
      </OptionSpecificExpiryTime>
      <OptionLocation>
        <xsl:value-of select="$OptionLocation"/>
      </OptionLocation>
      <OptionCalcAgent>
        <xsl:value-of select="$OptionCalcAgent"/>
      </OptionCalcAgent>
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
      <PremiumAmount>
        <xsl:value-of select="$PremiumAmount"/>
      </PremiumAmount>
      <PremiumCurrency>
        <xsl:value-of select="$PremiumCurrency"/>
      </PremiumCurrency>
      <PremiumPaymentDate>
        <xsl:value-of select="$PremiumPaymentDate"/>
      </PremiumPaymentDate>
      <PremiumHolidayCentres>
        <xsl:value-of select="$PremiumHolidayCentres"/>
      </PremiumHolidayCentres>
      <Strike>
        <xsl:value-of select="$Strike"/>
      </Strike>
      <StrikeCurrency>
        <xsl:value-of select="$StrikeCurrency"/>
      </StrikeCurrency>
      <StrikePercentage>
        <xsl:value-of select="$StrikePercentage"/>
      </StrikePercentage>
      <StrikeDate>
        <xsl:value-of select="$StrikeDate"/>
      </StrikeDate>
      <OptionSettlement>
        <xsl:value-of select="$OptionSettlement"/>
      </OptionSettlement>
      <OptionCashSettlementValuationTime>
        <xsl:value-of select="$OptionCashSettlementValuationTime"/>
      </OptionCashSettlementValuationTime>
      <OptionSpecificValuationTime>
        <xsl:value-of select="$OptionSpecificValuationTime"/>
      </OptionSpecificValuationTime>
      <OptionCashSettlementValuationDate>
        <xsl:value-of select="$OptionCashSettlementValuationDate"/>
      </OptionCashSettlementValuationDate>
      <OptionCashSettlementPaymentDate>
        <xsl:value-of select="$OptionCashSettlementPaymentDate"/>
      </OptionCashSettlementPaymentDate>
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
      <ClearingTakeupClientId>
        <xsl:value-of select="$ClearingTakeupClientId"/>
      </ClearingTakeupClientId>
      <ClearingTakeupClientName>
        <xsl:value-of select="$ClearingTakeupClientName"/>
      </ClearingTakeupClientName>
      <ClearingTakeupClientTradeId>
        <xsl:value-of select="$ClearingTakeupClientTradeId"/>
      </ClearingTakeupClientTradeId>
      <ClearingTakeupExecSrcId>
        <xsl:value-of select="$ClearingTakeupExecSrcId"/>
      </ClearingTakeupExecSrcId>
      <ClearingTakeupExecSrcName>
        <xsl:value-of select="$ClearingTakeupExecSrcName"/>
      </ClearingTakeupExecSrcName>
      <ClearingTakeupExecSrcTradeId>
        <xsl:value-of select="$ClearingTakeupExecSrcTradeId"/>
      </ClearingTakeupExecSrcTradeId>
      <ClearingTakeupCorrelationId>
        <xsl:value-of select="$ClearingTakeupCorrelationId"/>
      </ClearingTakeupCorrelationId>
      <ClearingTakeupClearingHouseTradeId>
        <xsl:value-of select="$ClearingTakeupClearingHouseTradeId"/>
      </ClearingTakeupClearingHouseTradeId>
      <ClearingTakeupOriginatingEvent>
        <xsl:value-of select="$ClearingTakeupOriginatingEvent"/>
      </ClearingTakeupOriginatingEvent>
      <ClearingTakeupBlockTradeId>
        <xsl:value-of select="$ClearingTakeupBlockTradeId"/>
      </ClearingTakeupBlockTradeId>
      <xsl:copy-of select="$AssociatedTrade"/>
      <DocsType>
        <xsl:value-of select="$DocsType"/>
      </DocsType>
      <DocsSubType>
        <xsl:value-of select="$DocsSubType"/>
      </DocsSubType>
      <ContractualDefinitions>
        <xsl:value-of select="$ContractualDefinitions"/>
      </ContractualDefinitions>
      <ContractualSupplement>
        <xsl:value-of select="$ContractualSupplement"/>
      </ContractualSupplement>
      <CanadianSupplement>
        <xsl:value-of select="$CanadianSupplement"/>
      </CanadianSupplement>
      <ExchangeTradedContractNearest>
        <xsl:value-of select="$ExchangeTradedContractNearest"/>
      </ExchangeTradedContractNearest>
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
      <ObligationCategory>
        <xsl:value-of select="$ObligationCategory"/>
      </ObligationCategory>
      <DesignatedPriority>
        <xsl:value-of select="$DesignatedPriority"/>
      </DesignatedPriority>
      <xsl:copy-of select="$CreditDateAdjustments"/>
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
      <MortgageInsurer>
        <xsl:value-of select="$MortgageInsurer"/>
      </MortgageInsurer>
      <IndexName>
        <xsl:value-of select="$IndexName"/>
      </IndexName>
      <IndexId>
        <xsl:value-of select="$IndexId"/>
      </IndexId>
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
      <PublicationDate>
        <xsl:value-of select="$PublicationDate"/>
      </PublicationDate>
      <MasterAgreementDate>
        <xsl:value-of select="$MasterAgreementDate"/>
      </MasterAgreementDate>
      <xsl:if test="$MasterAgreementVersion">
        <MasterAgreementVersion>
          <xsl:value-of select="$MasterAgreementVersion"/>
        </MasterAgreementVersion>
      </xsl:if>
      <AmendmentTradeDate>
        <xsl:value-of select="$AmendmentTradeDate"/>
      </AmendmentTradeDate>
      <SettlementCurrency>
        <xsl:value-of select="$SettlementCurrency"/>
      </SettlementCurrency>
      <ReferenceCurrency>
        <xsl:value-of select="$ReferenceCurrency"/>
      </ReferenceCurrency>
      <SettlementRateOption>
        <xsl:value-of select="$SettlementRateOption"/>
      </SettlementRateOption>
      <NonDeliverable>
        <xsl:value-of select="$NonDeliverable"/>
      </NonDeliverable>
      <xsl:copy-of select="$FxFixingDate"/>
      <SettlementCurrency_2>
        <xsl:value-of select="$SettlementCurrency_2"/>
      </SettlementCurrency_2>
      <ReferenceCurrency_2>
        <xsl:value-of select="$ReferenceCurrency_2"/>
      </ReferenceCurrency_2>
      <SettlementRateOption_2>
        <xsl:value-of select="$SettlementRateOption_2"/>
      </SettlementRateOption_2>
      <xsl:copy-of select="$FxFixingDate_2"/>
      <OutsideNovationTradeDate>
        <xsl:value-of select="$OutsideNovationTradeDate"/>
      </OutsideNovationTradeDate>
      <OutsideNovationNovationDate>
        <xsl:value-of select="$OutsideNovationNovationDate"/>
      </OutsideNovationNovationDate>
      <OutsideNovationOutgoingParty>
        <xsl:value-of select="$OutsideNovationOutgoingParty"/>
      </OutsideNovationOutgoingParty>
      <OutsideNovationIncomingParty>
        <xsl:value-of select="$OutsideNovationIncomingParty"/>
      </OutsideNovationIncomingParty>
      <OutsideNovationRemainingParty>
        <xsl:value-of select="$OutsideNovationRemainingParty"/>
      </OutsideNovationRemainingParty>
      <OutsideNovationFullFirstCalculationPeriod>
        <xsl:value-of select="$OutsideNovationFullFirstCalculationPeriod"/>
      </OutsideNovationFullFirstCalculationPeriod>
      <CalcAgentA>
        <xsl:value-of select="$CalcAgentA"/>
      </CalcAgentA>
      <AmendmentType>
        <xsl:value-of select="$AmendmentType"/>
      </AmendmentType>
      <CancellationType>
        <xsl:value-of select="$CancellationType"/>
      </CancellationType>
      <OfflineLeg1>
        <xsl:value-of select="$OfflineLeg1"/>
      </OfflineLeg1>
      <OfflineLeg2>
        <xsl:value-of select="$OfflineLeg2"/>
      </OfflineLeg2>
      <OfflineSpread>
        <xsl:value-of select="$OfflineSpread"/>
      </OfflineSpread>
      <OfflineSpreadLeg>
        <xsl:value-of select="$OfflineSpreadLeg"/>
      </OfflineSpreadLeg>
      <OfflineSpreadParty>
        <xsl:value-of select="$OfflineSpreadParty"/>
      </OfflineSpreadParty>
      <OfflineSpreadDirection>
        <xsl:value-of select="$OfflineSpreadDirection"/>
      </OfflineSpreadDirection>
      <OfflineAdditionalDetails>
        <xsl:value-of select="$OfflineAdditionalDetails"/>
      </OfflineAdditionalDetails>
      <OfflineOrigRef>
        <xsl:value-of select="$OfflineOrigRef"/>
      </OfflineOrigRef>
      <OfflineOrigRef_2>
        <xsl:value-of select="$OfflineOrigRef_2"/>
      </OfflineOrigRef_2>
      <OfflineTradeDesk>
        <xsl:value-of select="$OfflineTradeDesk"/>
      </OfflineTradeDesk>
      <OfflineTradeDesk_2>
        <xsl:value-of select="$OfflineTradeDesk_2"/>
      </OfflineTradeDesk_2>
      <OfflineProductType>
        <xsl:value-of select="$OfflineProductType"/>
      </OfflineProductType>
      <OfflineExpirationDate>
        <xsl:value-of select="$OfflineExpirationDate"/>
      </OfflineExpirationDate>
      <OfflineOptionType>
        <xsl:value-of select="$OfflineOptionType"/>
      </OfflineOptionType>
      <EquityRic>
        <xsl:value-of select="$EquityRic"/>
      </EquityRic>
      <OptionQuantity>
        <xsl:value-of select="$OptionQuantity"/>
      </OptionQuantity>
      <OptionNumberOfShares>
        <xsl:value-of select="$OptionNumberOfShares"/>
      </OptionNumberOfShares>
      <Price>
        <xsl:value-of select="$Price"/>
      </Price>
      <PricePerOptionCurrency>
        <xsl:value-of select="$PricePerOptionCurrency"/>
      </PricePerOptionCurrency>
      <ExchangeLookAlike>
        <xsl:value-of select="$ExchangeLookAlike"/>
      </ExchangeLookAlike>
      <AdjustmentMethod>
        <xsl:value-of select="$AdjustmentMethod"/>
      </AdjustmentMethod>
      <MasterConfirmationDate>
        <xsl:value-of select="$MasterConfirmationDate"/>
      </MasterConfirmationDate>
      <Multiplier>
        <xsl:value-of select="$Multiplier"/>
      </Multiplier>
      <OptionExchange>
        <xsl:value-of select="$OptionExchange"/>
      </OptionExchange>
      <RelatedExchange>
        <xsl:value-of select="$RelatedExchange"/>
      </RelatedExchange>
      <DefaultSettlementMethod>
        <xsl:value-of select="$DefaultSettlementMethod"/>
      </DefaultSettlementMethod>
      <SettlementPriceDefaultElectionMethod>
        <xsl:value-of select="$SettlementPriceDefaultElectionMethod"/>
      </SettlementPriceDefaultElectionMethod>
      <DesignatedContract>
        <xsl:value-of select="$DesignatedContract"/>
      </DesignatedContract>
      <FxDeterminationMethod>
        <xsl:value-of select="$FxDeterminationMethod"/>
      </FxDeterminationMethod>
      <SWFXRateSource>
        <xsl:value-of select="$SWFXRateSource"/>
      </SWFXRateSource>
      <SWFXRateSourcePage>
        <xsl:value-of select="$SWFXRateSourcePage"/>
      </SWFXRateSourcePage>
      <SWFXHourMinuteTime>
        <xsl:value-of select="$SWFXHourMinuteTime"/>
      </SWFXHourMinuteTime>
      <SWFXBusinessCenter>
        <xsl:value-of select="$SWFXBusinessCenter"/>
      </SWFXBusinessCenter>
      <SettlementMethodElectionDate>
        <xsl:value-of select="$SettlementMethodElectionDate"/>
      </SettlementMethodElectionDate>
      <SettlementMethodElectingParty>
        <xsl:value-of select="$SettlementMethodElectingParty"/>
      </SettlementMethodElectingParty>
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
      <MultipleExchangeIndexAnnex>
        <xsl:value-of select="$MultipleExchangeIndexAnnex"/>
      </MultipleExchangeIndexAnnex>
      <ComponentSecurityIndexAnnex>
        <xsl:value-of select="$ComponentSecurityIndexAnnex"/>
      </ComponentSecurityIndexAnnex>
      <LocalJurisdiction>
        <xsl:value-of select="$LocalJurisdiction"/>
      </LocalJurisdiction>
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
      <MinimumNumberOfOptions>
        <xsl:value-of select="$MinimumNumberOfOptions"/>
      </MinimumNumberOfOptions>
      <IntegralMultiple>
        <xsl:value-of select="$IntegralMultiple"/>
      </IntegralMultiple>
      <MaximumNumberOfOptions>
        <xsl:value-of select="$MaximumNumberOfOptions"/>
      </MaximumNumberOfOptions>
      <ExerciseCommencementDate>
        <xsl:value-of select="$ExerciseCommencementDate"/>
      </ExerciseCommencementDate>
      <xsl:copy-of select="$BermudaExerciseDates"/>
      <BermudaFrequency>
        <xsl:value-of select="$BermudaFrequency"/>
      </BermudaFrequency>
      <BermudaFirstDate>
        <xsl:value-of select="$BermudaFirstDate"/>
      </BermudaFirstDate>
      <BermudaFinalDate>
        <xsl:value-of select="$BermudaFinalDate"/>
      </BermudaFinalDate>
      <LatestExerciseTimeMethod>
        <xsl:value-of select="$LatestExerciseTimeMethod"/>
      </LatestExerciseTimeMethod>
      <LatestExerciseSpecificTime>
        <xsl:value-of select="$LatestExerciseSpecificTime"/>
      </LatestExerciseSpecificTime>
      <DcCurrency>
        <xsl:value-of select="$DcCurrency"/>
      </DcCurrency>
      <DcDelta>
        <xsl:value-of select="$DcDelta"/>
      </DcDelta>
      <DcEventTypeA>
        <xsl:value-of select="$DcEventTypeA"/>
      </DcEventTypeA>
      <DcExchange>
        <xsl:value-of select="$DcExchange"/>
      </DcExchange>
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
      <DcPrice>
        <xsl:value-of select="$DcPrice"/>
      </DcPrice>
      <DcQuantity>
        <xsl:value-of select="$DcQuantity"/>
      </DcQuantity>
      <DcRequired>
        <xsl:value-of select="$DcRequired"/>
      </DcRequired>
      <DcRic>
        <xsl:value-of select="$DcRic"/>
      </DcRic>
      <DcDescription>
        <xsl:value-of select="$DcDescription"/>
      </DcDescription>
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
      <AveragingBusinessDayConvention>
        <xsl:value-of select="$AveragingBusinessDayConvention"/>
      </AveragingBusinessDayConvention>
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
      <BaseNotionalCurrency>
        <xsl:value-of select="$BaseNotionalCurrency"/>
      </BaseNotionalCurrency>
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
      <xsl:copy-of select="$EquityAveragingObservations"/>
      <EquityInitialSpot>
        <xsl:value-of select="$EquityInitialSpot"/>
      </EquityInitialSpot>
      <EquityCap>
        <xsl:value-of select="$EquityCap"/>
      </EquityCap>
      <EquityCapPercentage>
        <xsl:value-of select="$EquityCapPercentage"/>
      </EquityCapPercentage>
      <EquityFloor>
        <xsl:value-of select="$EquityFloor"/>
      </EquityFloor>
      <EquityFloorPercentage>
        <xsl:value-of select="$EquityFloorPercentage"/>
      </EquityFloorPercentage>
      <EquityNotional>
        <xsl:value-of select="$EquityNotional"/>
      </EquityNotional>
      <EquityNotionalCurrency>
        <xsl:value-of select="$EquityNotionalCurrency"/>
      </EquityNotionalCurrency>
      <EquityFrequency>
        <xsl:value-of select="$EquityFrequency"/>
      </EquityFrequency>
      <EquityValuationMethod>
        <xsl:value-of select="$EquityValuationMethod"/>
      </EquityValuationMethod>
      <EquityFrequencyConvention>
        <xsl:value-of select="$EquityFrequencyConvention"/>
      </EquityFrequencyConvention>
      <EquityFreqFirstDate>
        <xsl:value-of select="$EquityFreqFirstDate"/>
      </EquityFreqFirstDate>
      <EquityFreqFinalDate>
        <xsl:value-of select="$EquityFreqFinalDate"/>
      </EquityFreqFinalDate>
      <EquityFreqRoll>
        <xsl:value-of select="$EquityFreqRoll"/>
      </EquityFreqRoll>
      <xsl:copy-of select="$EquityListedValuationDates"/>
      <EquityListedDatesConvention>
        <xsl:value-of select="$EquityListedDatesConvention"/>
      </EquityListedDatesConvention>
      <StrategyType>
        <xsl:value-of select="$StrategyType"/>
      </StrategyType>
      <StrategyDeltaLeg>
        <xsl:value-of select="$StrategyDeltaLeg"/>
      </StrategyDeltaLeg>
      <StrategyDeltaQuantity>
        <xsl:value-of select="$StrategyDeltaQuantity"/>
      </StrategyDeltaQuantity>
      <StrategyComments>
        <xsl:value-of select="$StrategyComments"/>
      </StrategyComments>
      <xsl:copy-of select="$StrategyLegs"/>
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
      <TotalVarianceCap>
        <xsl:value-of select="$TotalVarianceCap"/>
      </TotalVarianceCap>
      <TotalVolatilityCap>
        <xsl:value-of select="$TotalVolatilityCap"/>
      </TotalVolatilityCap>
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
      <xsl:copy-of select="$HolidayDates"/>
      <xsl:copy-of select="$DispLegs"/>
      <xsl:copy-of select="$DispLegsSW"/>
      <BulletIndicator>
        <xsl:value-of select="$BulletIndicator"/>
      </BulletIndicator>
      <DocsSelection>
        <xsl:value-of select="$DocsSelection"/>
      </DocsSelection>
      <xsl:copy-of select="$NovationReporting"/>
      <InterestLegDrivenIndicator>
        <xsl:value-of select="$InterestLegDrivenIndicator"/>
      </InterestLegDrivenIndicator>
      <EquityFrontStub>
        <xsl:value-of select="$EquityFrontStub"/>
      </EquityFrontStub>
      <EquityEndStub>
        <xsl:value-of select="$EquityEndStub"/>
      </EquityEndStub>
      <InterestFrontStub>
        <xsl:value-of select="$InterestFrontStub"/>
      </InterestFrontStub>
      <InterestEndStub>
        <xsl:value-of select="$InterestEndStub"/>
      </InterestEndStub>
      <FixedRateIndicator>
        <xsl:value-of select="$FixedRateIndicator"/>
      </FixedRateIndicator>
      <EswFixingDateOffset>
        <xsl:value-of select="$EswFixingDateOffset"/>
      </EswFixingDateOffset>
      <DividendPaymentDates>
        <xsl:value-of select="$DividendPaymentDates"/>
      </DividendPaymentDates>
      <DividendPaymentOffset>
        <xsl:value-of select="$DividendPaymentOffset"/>
      </DividendPaymentOffset>
      <DividendPercentage>
        <xsl:value-of select="$DividendPercentage"/>
      </DividendPercentage>
      <DividendReinvestment>
        <xsl:value-of select="$DividendReinvestment"/>
      </DividendReinvestment>
      <EswDeclaredCashDividendPercentage>
        <xsl:value-of select="$EswDeclaredCashDividendPercentage"/>
      </EswDeclaredCashDividendPercentage>
      <EswDeclaredCashEquivalentDividendPercentage>
        <xsl:value-of select="$EswDeclaredCashEquivalentDividendPercentage"/>
      </EswDeclaredCashEquivalentDividendPercentage>
      <EswDividendSettlementCurrency>
        <xsl:value-of select="$EswDividendSettlementCurrency"/>
      </EswDividendSettlementCurrency>
      <EswNonCashDividendTreatment>
        <xsl:value-of select="$EswNonCashDividendTreatment"/>
      </EswNonCashDividendTreatment>
      <EswDividendComposition>
        <xsl:value-of select="$EswDividendComposition"/>
      </EswDividendComposition>
      <EswSpecialDividends>
        <xsl:value-of select="$EswSpecialDividends"/>
      </EswSpecialDividends>
      <EswDividendValuationOffset>
        <xsl:value-of select="$EswDividendValuationOffset"/>
      </EswDividendValuationOffset>
      <EswDividendValuationFrequency>
        <xsl:value-of select="$EswDividendValuationFrequency"/>
      </EswDividendValuationFrequency>
      <EswDividendInitialValuation>
        <xsl:value-of select="$EswDividendInitialValuation"/>
      </EswDividendInitialValuation>
      <EswDividendFinalValuation>
        <xsl:value-of select="$EswDividendFinalValuation"/>
      </EswDividendFinalValuation>
      <EswDividendValuationDay>
        <xsl:value-of select="$EswDividendValuationDay"/>
      </EswDividendValuationDay>
      <xsl:copy-of select="$EswDividendValuationCustomDatesInterim"/>
      <EswDividendValuationCustomDateFinal>
        <xsl:value-of select="$EswDividendValuationCustomDateFinal"/>
      </EswDividendValuationCustomDateFinal>
      <ExitReason>
        <xsl:value-of select="$ExitReason"/>
      </ExitReason>
      <TransactionDate>
        <xsl:value-of select="$TransactionDate"/>
      </TransactionDate>
      <EffectiveDate>
        <xsl:value-of select="$EffectiveDate"/>
      </EffectiveDate>
      <EquityHolidayCentres>
        <xsl:value-of select="$EquityHolidayCentres"/>
      </EquityHolidayCentres>
      <OtherValuationBusinessCenters>
        <xsl:value-of select="$OtherValuationBusinessCenters"/>
      </OtherValuationBusinessCenters>
      <EswFuturesPriceValuation>
        <xsl:value-of select="$EswFuturesPriceValuation"/>
      </EswFuturesPriceValuation>
      <EswFpvFinalPriceElectionFallback>
        <xsl:value-of select="$EswFpvFinalPriceElectionFallback"/>
      </EswFpvFinalPriceElectionFallback>
      <EswDesignatedMaturity>
        <xsl:value-of select="$EswDesignatedMaturity"/>
      </EswDesignatedMaturity>
      <EswEquityValConvention>
        <xsl:value-of select="$EswEquityValConvention"/>
      </EswEquityValConvention>
      <EswInterestFloatConvention>
        <xsl:value-of select="$EswInterestFloatConvention"/>
      </EswInterestFloatConvention>
      <EswInterestFloatDayBasis>
        <xsl:value-of select="$EswInterestFloatDayBasis"/>
      </EswInterestFloatDayBasis>
      <EswInterestFloatingRateIndex>
        <xsl:value-of select="$EswInterestFloatingRateIndex"/>
      </EswInterestFloatingRateIndex>
      <EswInterestFixedRate>
        <xsl:value-of select="$EswInterestFixedRate"/>
      </EswInterestFixedRate>
      <EswInterestSpreadOverIndex>
        <xsl:value-of select="$EswInterestSpreadOverIndex"/>
      </EswInterestSpreadOverIndex>
      <EswLocalJurisdiction>
        <xsl:value-of select="$EswLocalJurisdiction"/>
      </EswLocalJurisdiction>
      <EswReferencePriceSource>
        <xsl:value-of select="$EswReferencePriceSource"/>
      </EswReferencePriceSource>
      <EswReferencePricePage>
        <xsl:value-of select="$EswReferencePricePage"/>
      </EswReferencePricePage>
      <EswReferencePriceTime>
        <xsl:value-of select="$EswReferencePriceTime"/>
      </EswReferencePriceTime>
      <EswReferencePriceCity>
        <xsl:value-of select="$EswReferencePriceCity"/>
      </EswReferencePriceCity>
      <EswNotionalAmount>
        <xsl:value-of select="$EswNotionalAmount"/>
      </EswNotionalAmount>
      <EswNotionalCurrency>
        <xsl:value-of select="$EswNotionalCurrency"/>
      </EswNotionalCurrency>
      <EswOpenUnits>
        <xsl:value-of select="$EswOpenUnits"/>
      </EswOpenUnits>
      <FeeIn>
        <xsl:value-of select="$FeeIn"/>
      </FeeIn>
      <FeeInOutIndicator>
        <xsl:value-of select="$FeeInOutIndicator"/>
      </FeeInOutIndicator>
      <FeeOut>
        <xsl:value-of select="$FeeOut"/>
      </FeeOut>
      <FinalPriceDefaultElection>
        <xsl:value-of select="$FinalPriceDefaultElection"/>
      </FinalPriceDefaultElection>
      <FinalValuationDate>
        <xsl:value-of select="$FinalValuationDate"/>
      </FinalValuationDate>
      <FullyFundedAmount>
        <xsl:value-of select="$FullyFundedAmount"/>
      </FullyFundedAmount>
      <FullyFundedIndicator>
        <xsl:value-of select="$FullyFundedIndicator"/>
      </FullyFundedIndicator>
      <xsl:if test="$FullyFundedFixedRate">
        <FullyFundedFixedRate>
          <xsl:value-of select="$FullyFundedFixedRate"/>
        </FullyFundedFixedRate>
      </xsl:if>
      <xsl:if test="$FullyFundedDayCountFract">
        <FullyFundedDayCountFract>
          <xsl:value-of select="$FullyFundedDayCountFract"/>
        </FullyFundedDayCountFract>
      </xsl:if>
      <InitialPrice>
        <xsl:value-of select="$InitialPrice"/>
      </InitialPrice>
      <InitialPriceElection>
        <xsl:value-of select="$InitialPriceElection"/>
      </InitialPriceElection>
      <EquityNotionalReset>
        <xsl:value-of select="$EquityNotionalReset"/>
      </EquityNotionalReset>
      <EswReferenceInitialPrice>
        <xsl:value-of select="$EswReferenceInitialPrice"/>
      </EswReferenceInitialPrice>
      <EswReferenceFXRate>
        <xsl:value-of select="$EswReferenceFXRate"/>
      </EswReferenceFXRate>
      <PaymentDateOffset>
        <xsl:value-of select="$PaymentDateOffset"/>
      </PaymentDateOffset>
      <PaymentFrequency>
        <xsl:value-of select="$PaymentFrequency"/>
      </PaymentFrequency>
      <EswFixingHolidayCentres>
        <xsl:value-of select="$EswFixingHolidayCentres"/>
      </EswFixingHolidayCentres>
      <EswPaymentHolidayCentres>
        <xsl:value-of select="$EswPaymentHolidayCentres"/>
      </EswPaymentHolidayCentres>
      <ReturnType>
        <xsl:value-of select="$ReturnType"/>
      </ReturnType>
      <Synthetic>
        <xsl:value-of select="$Synthetic"/>
      </Synthetic>
      <TerminationDate>
        <xsl:value-of select="$TerminationDate"/>
      </TerminationDate>
      <ValuationDay>
        <xsl:value-of select="$ValuationDay"/>
      </ValuationDay>
      <PaymentDay>
        <xsl:value-of select="$PaymentDay"/>
      </PaymentDay>
      <ValuationFrequency>
        <xsl:value-of select="$ValuationFrequency"/>
      </ValuationFrequency>
      <ValuationStartDate>
        <xsl:value-of select="$ValuationStartDate"/>
      </ValuationStartDate>
      <EswSchedulingMethod>
        <xsl:value-of select="$EswSchedulingMethod"/>
      </EswSchedulingMethod>
      <xsl:copy-of select="$EswValuationDates"/>
      <xsl:copy-of select="$EswFixingDates"/>
      <xsl:copy-of select="$EswInterestLegPaymentDates"/>
      <xsl:copy-of select="$EswEquityLegPaymentDates"/>
      <xsl:copy-of select="$EswCompoundingDates"/>
      <EswCompoundingMethod>
        <xsl:value-of select="$EswCompoundingMethod"/>
      </EswCompoundingMethod>
      <EswCompoundingFrequency>
        <xsl:value-of select="$EswCompoundingFrequency"/>
      </EswCompoundingFrequency>
      <EswInterpolationMethod>
        <xsl:value-of select="$EswInterpolationMethod"/>
      </EswInterpolationMethod>
      <EswInterpolationPeriod>
        <xsl:value-of select="$EswInterpolationPeriod"/>
      </EswInterpolationPeriod>
      <EswAveragingDatesIndicator>
        <xsl:value-of select="$EswAveragingDatesIndicator"/>
      </EswAveragingDatesIndicator>
      <EswADTVIndicator>
        <xsl:value-of select="$EswADTVIndicator"/>
      </EswADTVIndicator>
      <EswLimitationPercentage>
        <xsl:value-of select="$EswLimitationPercentage"/>
      </EswLimitationPercentage>
      <EswLimitationPeriod>
        <xsl:value-of select="$EswLimitationPeriod"/>
      </EswLimitationPeriod>
      <EswStockLoanRateIndicator>
        <xsl:value-of select="$EswStockLoanRateIndicator"/>
      </EswStockLoanRateIndicator>
      <EswMaximumStockLoanRate>
        <xsl:value-of select="$EswMaximumStockLoanRate"/>
      </EswMaximumStockLoanRate>
      <EswInitialStockLoanRate>
        <xsl:value-of select="$EswInitialStockLoanRate"/>
      </EswInitialStockLoanRate>
      <EswOptionalEarlyTermination>
        <xsl:value-of select="$EswOptionalEarlyTermination"/>
      </EswOptionalEarlyTermination>
      <EswBreakFundingRecovery>
        <xsl:value-of select="$EswBreakFundingRecovery"/>
      </EswBreakFundingRecovery>
      <EswBreakFeeElection>
        <xsl:value-of select="$EswBreakFeeElection"/>
      </EswBreakFeeElection>
      <EswBreakFeeRate>
        <xsl:value-of select="$EswBreakFeeRate"/>
      </EswBreakFeeRate>
      <EswFinalPriceFee>
        <xsl:value-of select="$EswFinalPriceFee"/>
      </EswFinalPriceFee>
      <xsl:if test="$EswFinalPriceFeeAmount">
        <EswFinalPriceFeeAmount>
          <xsl:value-of select="$EswFinalPriceFeeAmount"/>
        </EswFinalPriceFeeAmount>
      </xsl:if>
      <xsl:if test="$EswFinalPriceFeeCurrency">
        <EswFinalPriceFeeCurrency>
          <xsl:value-of select="$EswFinalPriceFeeCurrency"/>
        </EswFinalPriceFeeCurrency>
      </xsl:if>
      <xsl:if test="$EswRightToIncrease">
        <EswRightToIncrease>
          <xsl:value-of select="$EswRightToIncrease"/>
        </EswRightToIncrease>
      </xsl:if>
      <xsl:if test="$EswGrossPrice">
        <EswGrossPrice>
          <xsl:value-of select="$EswGrossPrice"/>
        </EswGrossPrice>
      </xsl:if>
      <xsl:if test="$EswApplicableRegion">
        <EswApplicableRegion>
          <xsl:value-of select="$EswApplicableRegion"/>
        </EswApplicableRegion>
      </xsl:if>
      <xsl:copy-of select="$EswDividendComponent"/>
      <EswEarlyFinalValuationDateElection>
        <xsl:value-of select="$EswEarlyFinalValuationDateElection"/>
      </EswEarlyFinalValuationDateElection>
      <xsl:copy-of select="$EswEarlyTerminationElectingParty"/>
      <xsl:if test="$NoticePeriodPtyA">
        <NoticePeriodPtyA>
          <xsl:value-of select="$NoticePeriodPtyA"/>
        </NoticePeriodPtyA>
      </xsl:if>
      <xsl:if test="$NoticePeriodPtyB">
        <NoticePeriodPtyB>
          <xsl:value-of select="$NoticePeriodPtyB"/>
        </NoticePeriodPtyB>
      </xsl:if>
      <EswInsolvencyFiling>
        <xsl:value-of select="$EswInsolvencyFiling"/>
      </EswInsolvencyFiling>
      <EswLossOfStockBorrow>
        <xsl:value-of select="$EswLossOfStockBorrow"/>
      </EswLossOfStockBorrow>
      <EswIncreasedCostOfStockBorrow>
        <xsl:value-of select="$EswIncreasedCostOfStockBorrow"/>
      </EswIncreasedCostOfStockBorrow>
      <EswBulletCompoundingSpread>
        <xsl:value-of select="$EswBulletCompoundingSpread"/>
      </EswBulletCompoundingSpread>
      <EswSpecifiedExchange>
        <xsl:value-of select="$EswSpecifiedExchange"/>
      </EswSpecifiedExchange>
      <NCCreditProductType>
        <xsl:value-of select="$NCCreditProductType"/>
      </NCCreditProductType>
      <xsl:copy-of select="$NCIndivTradeSummary"/>
      <NCNovationBlockID>
        <xsl:value-of select="$NCNovationBlockID"/>
      </NCNovationBlockID>
      <NCNCMID>
        <xsl:value-of select="$NCNCMID"/>
      </NCNCMID>
      <NCRPOldTRN>
        <xsl:value-of select="$NCRPOldTRN"/>
      </NCRPOldTRN>
      <NCCEqualsCEligible>
        <xsl:value-of select="$NCCEqualsCEligible"/>
      </NCCEqualsCEligible>
      <NCSummaryLinkID>
        <xsl:value-of select="$NCSummaryLinkID"/>
      </NCSummaryLinkID>
      <xsl:if test="$MandatoryClearingIndicator">
        <MandatoryClearingIndicator>
          <xsl:value-of select="$MandatoryClearingIndicator"/>
        </MandatoryClearingIndicator>
      </xsl:if>
      <xsl:if test="$MandatoryClearingHouseId">
        <MandatoryClearingHouseId>
          <xsl:value-of select="$MandatoryClearingHouseId"/>
        </MandatoryClearingHouseId>
      </xsl:if>
      <xsl:if test="$MandatoryClearingHouseIdForUnderlyingSwap">
        <MandatoryClearingHouseIdForUnderlyingSwap>
          <xsl:value-of select="$MandatoryClearingHouseIdForUnderlyingSwap"/>
        </MandatoryClearingHouseIdForUnderlyingSwap>
      </xsl:if>
      <NCORFundId>
        <xsl:value-of select="$NCORFundId"/>
      </NCORFundId>
      <NCORFundName>
        <xsl:value-of select="$NCORFundName"/>
      </NCORFundName>
      <NCRPFundId>
        <xsl:value-of select="$NCRPFundId"/>
      </NCRPFundId>
      <NCRPFundName>
        <xsl:value-of select="$NCRPFundName"/>
      </NCRPFundName>
      <NCEEFundId>
        <xsl:value-of select="$NCEEFundId"/>
      </NCEEFundId>
      <NCEEFundName>
        <xsl:value-of select="$NCEEFundName"/>
      </NCEEFundName>
      <NCRecoveryFactor>
        <xsl:value-of select="$NCRecoveryFactor"/>
      </NCRecoveryFactor>
      <NCFixedSettlement>
        <xsl:value-of select="$NCFixedSettlement"/>
      </NCFixedSettlement>
      <NCSwaptionDocsType>
        <xsl:value-of select="$NCSwaptionDocsType"/>
      </NCSwaptionDocsType>
      <xsl:for-each select="$NCAdditionalMatrixProvision">
        <NCAdditionalMatrixProvision>
          <xsl:value-of select="."/>
        </NCAdditionalMatrixProvision>
      </xsl:for-each>
      <NCSwaptionPublicationDate>
        <xsl:value-of select="$NCSwaptionPublicationDate"/>
      </NCSwaptionPublicationDate>
      <NCOptionDirectionA>
        <xsl:value-of select="$NCOptionDirectionA"/>
      </NCOptionDirectionA>
      <EquityBackLoadingFlag>
        <xsl:value-of select="$EquityBackLoadingFlag"/>
      </EquityBackLoadingFlag>
      <xsl:copy-of select="$MigrationReferences"/>
      <Rule15A-6>
        <xsl:value-of select="$Rule15A-6"/>
      </Rule15A-6>
      <xsl:copy-of select="$HedgingParty"/>
      <xsl:copy-of select="$DeterminingParty"/>
      <xsl:copy-of select="$CalculationAgent"/>
      <xsl:copy-of select="$IndependentAmount2"/>
      <NotionalFutureValue>
        <xsl:value-of select="$NotionalFutureValue"/>
      </NotionalFutureValue>
      <xsl:copy-of select="$NotionalSchedule"/>
      <SendForPublishing>
        <xsl:value-of select="$SendForPublishing"/>
      </SendForPublishing>
      <SubscriberId>
        <xsl:value-of select="$SubscriberId"/>
      </SubscriberId>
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
      <xsl:if test="$NovationInitiatedBy">
        <NovationInitiatedBy>
          <xsl:value-of select="$NovationInitiatedBy"/>
        </NovationInitiatedBy>
      </xsl:if>
      <xsl:copy-of select="$ReportingData"/>
      <xsl:copy-of select="$DFData"/>
      <xsl:copy-of select="$JFSAData"/>
      <xsl:copy-of select="$ESMAData"/>
      <xsl:copy-of select="$HKMAData"/>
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
      <xsl:if test="$NovationFeeMidMarketPriceType">
        <NovationFeeMidMarketPriceType>
          <xsl:value-of select="$NovationFeeMidMarketPriceType"/>
        </NovationFeeMidMarketPriceType>
      </xsl:if>
      <xsl:if test="$NovationFeeMidMarketPriceValue">
        <NovationFeeMidMarketPriceValue>
          <xsl:value-of select="$NovationFeeMidMarketPriceValue"/>
        </NovationFeeMidMarketPriceValue>
      </xsl:if>
      <xsl:if test="$NovationFeeMidMarketPriceCurrency">
        <NovationFeeMidMarketPriceCurrency>
          <xsl:value-of select="$NovationFeeMidMarketPriceCurrency"/>
        </NovationFeeMidMarketPriceCurrency>
      </xsl:if>
      <xsl:if test="$NovationFeeIntentToBlankMidMarketCurrency">
        <NovationFeeIntentToBlankMidMarketCurrency>
          <xsl:value-of select="$NovationFeeIntentToBlankMidMarketCurrency"/>
        </NovationFeeIntentToBlankMidMarketCurrency>
      </xsl:if>
      <xsl:if test="$NovationFeeIntentToBlankMidMarketPrice">
        <NovationFeeIntentToBlankMidMarketPrice>
          <xsl:value-of select="$NovationFeeIntentToBlankMidMarketPrice"/>
        </NovationFeeIntentToBlankMidMarketPrice>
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
      <xsl:copy-of select="$DayCountFraction"/>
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
      <xsl:copy-of select="$ClearingDetails"/>
    </SWDMLTrade>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.Allocation">
    <xsl:param name="DirectionReversed" select="/.."/>
    <xsl:param name="Payer" select="/.."/>
    <xsl:param name="Receiver" select="/.."/>
    <xsl:param name="Buyer" select="/.."/>
    <xsl:param name="Seller" select="/.."/>
    <xsl:param name="Amount" select="/.."/>
    <xsl:param name="Currency" select="/.."/>
    <xsl:param name="AllocatedVarianceAmount" select="/.."/>
    <xsl:param name="IAExpected" select="/.."/>
    <xsl:param name="IndependentAmount" select="/.."/>
    <xsl:param name="AllocationIndependentAmountPercentage" select="/.."/>
    <xsl:param name="AllocAdditionalPayment" select="/.."/>
    <xsl:param name="InternalTradeId" select="/.."/>
    <xsl:param name="SalesCredit" select="/.."/>
    <xsl:param name="AdditionalField" select="/.."/>
    <xsl:param name="ClearingBrokerId" select="/.."/>
    <xsl:param name="NettingString" select="/.."/>
    <xsl:param name="ObligatoryReporting" select="/.."/>
    <xsl:param name="ReportingCounterparty" select="/.."/>
    <xsl:param name="USINamespace" select="/.."/>
    <xsl:param name="USI" select="/.."/>
    <xsl:param name="ESMAUTINamespace" select="/.."/>
    <xsl:param name="ESMAIntentToBlankUTINamespace" select="/.."/>
    <xsl:param name="ESMAUTI" select="/.."/>
    <xsl:param name="ESMAIntentToBlankUTI" select="/.."/>
    <xsl:param name="JFSAUTINamespace" select="/.."/>
    <xsl:param name="JFSAIntentToBlankUTINamespace" select="/.."/>
    <xsl:param name="JFSAUTI" select="/.."/>
    <xsl:param name="JFSAIntentToBlankUTI" select="/.."/>
    <xsl:param name="HKMAUTINamespace" select="/.."/>
    <xsl:param name="HKMAIntentToBlankUTINamespace" select="/.."/>
    <xsl:param name="HKMAUTI" select="/.."/>
    <xsl:param name="HKMAIntentToBlankUTI" select="/.."/>
    <xsl:param name="ClearingDetails" select="/.."/>
    <Allocation>
      <DirectionReversed>
        <xsl:value-of select="$DirectionReversed"/>
      </DirectionReversed>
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
      <Amount>
        <xsl:value-of select="$Amount"/>
      </Amount>
      <xsl:if test="$Currency">
        <Currency>
          <xsl:value-of select="$Currency"/>
        </Currency>
      </xsl:if>
      <xsl:if test="$AllocatedVarianceAmount">
        <AllocatedVarianceAmount>
          <xsl:value-of select="$AllocatedVarianceAmount"/>
        </AllocatedVarianceAmount>
      </xsl:if>
      <xsl:if test="$IAExpected">
        <IAExpected>
          <xsl:value-of select="$IAExpected"/>
        </IAExpected>
      </xsl:if>
      <xsl:copy-of select="$IndependentAmount"/>
      <xsl:copy-of select="$AllocationIndependentAmountPercentage"/>
      <xsl:copy-of select="$AllocAdditionalPayment"/>
      <xsl:if test="$InternalTradeId">
        <InternalTradeId>
          <xsl:value-of select="$InternalTradeId"/>
        </InternalTradeId>
      </xsl:if>
      <xsl:if test="$SalesCredit">
        <SalesCredit>
          <xsl:value-of select="$SalesCredit"/>
        </SalesCredit>
      </xsl:if>
      <xsl:copy-of select="$AdditionalField"/>
      <xsl:if test="$ClearingBrokerId">
        <ClearingBrokerId>
          <xsl:value-of select="$ClearingBrokerId"/>
        </ClearingBrokerId>
      </xsl:if>
      <xsl:if test="$NettingString">
        <NettingString>
          <xsl:value-of select="$NettingString"/>
        </NettingString>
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
      <xsl:if test="$USINamespace">
        <USINamespace>
          <xsl:value-of select="$USINamespace"/>
        </USINamespace>
      </xsl:if>
      <xsl:if test="$USI">
        <USI>
          <xsl:value-of select="$USI"/>
        </USI>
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
      <xsl:copy-of select="$ClearingDetails"/>
    </Allocation>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.Allocation.IndependentAmount">
    <xsl:param name="Amount" select="/.."/>
    <IndependentAmount>
      <Amount>
        <xsl:value-of select="$Amount"/>
      </Amount>
    </IndependentAmount>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.Allocation.AllocationIndependentAmountPercentage">
    <xsl:param name="Payer" select="/.."/>
    <xsl:param name="Receiver" select="/.."/>
    <xsl:param name="Currency" select="/.."/>
    <xsl:param name="Percentage" select="/.."/>
    <AllocationIndependentAmountPercentage>
      <Payer>
        <xsl:value-of select="$Payer"/>
      </Payer>
      <Receiver>
        <xsl:value-of select="$Receiver"/>
      </Receiver>
      <Currency>
        <xsl:value-of select="$Currency"/>
      </Currency>
      <Percentage>
        <xsl:value-of select="$Percentage"/>
      </Percentage>
    </AllocationIndependentAmountPercentage>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.Allocation.AllocAdditionalPayment">
    <xsl:param name="AddPaySequence" select="/.."/>
    <xsl:param name="DirectionReversed" select="/.."/>
    <xsl:param name="Amount" select="/.."/>
    <AllocAdditionalPayment>
      <AddPaySequence>
        <xsl:value-of select="$AddPaySequence"/>
      </AddPaySequence>
      <DirectionReversed>
        <xsl:value-of select="$DirectionReversed"/>
      </DirectionReversed>
      <Amount>
        <xsl:value-of select="$Amount"/>
      </Amount>
    </AllocAdditionalPayment>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.Allocation.AdditionalField">
    <xsl:param name="Name" select="/.."/>
    <xsl:param name="Sequence" select="/.."/>
    <xsl:param name="Value" select="/.."/>
    <AdditionalField>
      <Name>
        <xsl:value-of select="$Name"/>
      </Name>
      <Sequence>
        <xsl:value-of select="$Sequence"/>
      </Sequence>
      <Value>
        <xsl:value-of select="$Value"/>
      </Value>
    </AdditionalField>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.Allocation.ClearingDetails">
    <xsl:param name="ClearingStatus" select="/.."/>
    <xsl:param name="ClearingHouseTradeID" select="/.."/>
    <xsl:param name="ClearedTimestamp" select="/.."/>
    <xsl:param name="ClearedUSINamespace" select="/.."/>
    <xsl:param name="ClearedUSI" select="/.."/>
    <xsl:param name="ClearedUTINamespace" select="/.."/>
    <xsl:param name="ClearedUTI" select="/.."/>
    <ClearingDetails>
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
    </ClearingDetails>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.PartyAId">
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
  <xsl:template name="lcl:SWDMLTrade.PartyBId">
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
  <xsl:template name="lcl:SWDMLTrade.PartyCId">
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
  <xsl:template name="lcl:SWDMLTrade.PartyDId">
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
  <xsl:template name="lcl:SWDMLTrade.PartyGId">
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
  <xsl:template name="lcl:SWDMLTrade.AdditionalPayment">
    <xsl:param name="PaymentDirectionA" select="/.."/>
    <xsl:param name="Reason" select="/.."/>
    <xsl:param name="Currency" select="/.."/>
    <xsl:param name="Amount" select="/.."/>
    <xsl:param name="Date" select="/.."/>
    <xsl:param name="Convention" select="/.."/>
    <xsl:param name="Holidays" select="/.."/>
    <xsl:param name="LegalEntity" select="/.."/>
    <AdditionalPayment>
      <PaymentDirectionA>
        <xsl:value-of select="$PaymentDirectionA"/>
      </PaymentDirectionA>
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
      <xsl:if test="$LegalEntity">
        <LegalEntity>
          <xsl:value-of select="$LegalEntity"/>
        </LegalEntity>
      </xsl:if>
    </AdditionalPayment>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.AssociatedTrade">
    <xsl:param name="AssociatedTradeId" select="/.."/>
    <xsl:param name="RelationshipType" select="/.."/>
    <AssociatedTrade>
      <AssociatedTradeId>
        <xsl:value-of select="$AssociatedTradeId"/>
      </AssociatedTradeId>
      <RelationshipType>
        <xsl:value-of select="$RelationshipType"/>
      </RelationshipType>
    </AssociatedTrade>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.CreditDateAdjustments">
    <xsl:param name="Convention" select="/.."/>
    <xsl:param name="Holidays" select="/.."/>
    <CreditDateAdjustments>
      <xsl:if test="$Convention">
        <Convention>
          <xsl:value-of select="$Convention"/>
        </Convention>
      </xsl:if>
      <Holidays>
        <xsl:value-of select="$Holidays"/>
      </Holidays>
    </CreditDateAdjustments>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.FxFixingDate">
    <xsl:param name="FxFixingAdjustableDate" select="/.."/>
    <xsl:param name="FxFixingPeriod" select="/.."/>
    <xsl:param name="FxFixingDayConvention" select="/.."/>
    <xsl:param name="FxFixingCentres" select="/.."/>
    <FxFixingDate>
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
    </FxFixingDate>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.FxFixingDate_2">
    <xsl:param name="FxFixingPeriod_2" select="/.."/>
    <xsl:param name="FxFixingDayConvention_2" select="/.."/>
    <xsl:param name="FxFixingCentres_2" select="/.."/>
    <FxFixingDate_2>
      <FxFixingPeriod_2>
        <xsl:value-of select="$FxFixingPeriod_2"/>
      </FxFixingPeriod_2>
      <FxFixingDayConvention_2>
        <xsl:value-of select="$FxFixingDayConvention_2"/>
      </FxFixingDayConvention_2>
      <FxFixingCentres_2>
        <xsl:value-of select="$FxFixingCentres_2"/>
      </FxFixingCentres_2>
    </FxFixingDate_2>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.BermudaExerciseDates">
    <xsl:param name="BermudaExerciseDate" select="/.."/>
    <BermudaExerciseDates>
      <xsl:for-each select="$BermudaExerciseDate">
        <BermudaExerciseDate>
          <xsl:value-of select="."/>
        </BermudaExerciseDate>
      </xsl:for-each>
    </BermudaExerciseDates>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.AveragingDateTimes">
    <xsl:param name="AveragingDate" select="/.."/>
    <AveragingDateTimes>
      <xsl:for-each select="$AveragingDate">
        <AveragingDate>
          <xsl:value-of select="."/>
        </AveragingDate>
      </xsl:for-each>
    </AveragingDateTimes>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.DividendPeriods">
    <xsl:param name="DividendPeriod" select="/.."/>
    <DividendPeriods>
      <xsl:copy-of select="$DividendPeriod"/>
    </DividendPeriods>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.DividendPeriods.DividendPeriod">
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
  <xsl:template name="lcl:SWDMLTrade.FixedPeriods">
    <xsl:param name="FixedPayment" select="/.."/>
    <FixedPeriods>
      <xsl:copy-of select="$FixedPayment"/>
    </FixedPeriods>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.FixedPeriods.FixedPayment">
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
  <xsl:template name="lcl:SWDMLTrade.EquityAveragingObservations">
    <xsl:param name="EquityAveragingObservation" select="/.."/>
    <EquityAveragingObservations>
      <xsl:copy-of select="$EquityAveragingObservation"/>
    </EquityAveragingObservations>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.EquityAveragingObservations.EquityAveragingObservation">
    <xsl:param name="EquityAveragingDate" select="/.."/>
    <xsl:param name="EquityAveragingWeight" select="/.."/>
    <EquityAveragingObservation>
      <xsl:for-each select="$EquityAveragingDate">
        <EquityAveragingDate>
          <xsl:value-of select="."/>
        </EquityAveragingDate>
      </xsl:for-each>
      <xsl:for-each select="$EquityAveragingWeight">
        <EquityAveragingWeight>
          <xsl:value-of select="."/>
        </EquityAveragingWeight>
      </xsl:for-each>
    </EquityAveragingObservation>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.EquityListedValuationDates">
    <xsl:param name="EquityListedValuationDate" select="/.."/>
    <EquityListedValuationDates>
      <xsl:for-each select="$EquityListedValuationDate">
        <EquityListedValuationDate>
          <xsl:value-of select="."/>
        </EquityListedValuationDate>
      </xsl:for-each>
    </EquityListedValuationDates>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.StrategyLegs">
    <xsl:param name="StrategyLeg" select="/.."/>
    <StrategyLegs>
      <xsl:copy-of select="$StrategyLeg"/>
    </StrategyLegs>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.StrategyLegs.StrategyLeg">
    <xsl:param name="SlDirectionA" select="/.."/>
    <xsl:param name="SlLegId" select="/.."/>
    <xsl:param name="SlExpirationDate" select="/.."/>
    <xsl:param name="SlNumberOfOptions" select="/.."/>
    <xsl:param name="SlOptionType" select="/.."/>
    <xsl:param name="SlPayAmount" select="/.."/>
    <xsl:param name="SlPricePerOptionAmount" select="/.."/>
    <xsl:param name="SlStrikePrice" select="/.."/>
    <xsl:param name="SlFwdStrikePercentage" select="/.."/>
    <xsl:param name="SlFwdStrikeDate" select="/.."/>
    <xsl:param name="SlPremiumPercent" select="/.."/>
    <xsl:param name="SlStrikePercent" select="/.."/>
    <xsl:param name="SlBaseNotional" select="/.."/>
    <StrategyLeg>
      <SlDirectionA>
        <xsl:value-of select="$SlDirectionA"/>
      </SlDirectionA>
      <SlLegId>
        <xsl:value-of select="$SlLegId"/>
      </SlLegId>
      <SlExpirationDate>
        <xsl:value-of select="$SlExpirationDate"/>
      </SlExpirationDate>
      <SlNumberOfOptions>
        <xsl:value-of select="$SlNumberOfOptions"/>
      </SlNumberOfOptions>
      <SlOptionType>
        <xsl:value-of select="$SlOptionType"/>
      </SlOptionType>
      <SlPayAmount>
        <xsl:value-of select="$SlPayAmount"/>
      </SlPayAmount>
      <SlPricePerOptionAmount>
        <xsl:value-of select="$SlPricePerOptionAmount"/>
      </SlPricePerOptionAmount>
      <SlStrikePrice>
        <xsl:value-of select="$SlStrikePrice"/>
      </SlStrikePrice>
      <SlFwdStrikePercentage>
        <xsl:value-of select="$SlFwdStrikePercentage"/>
      </SlFwdStrikePercentage>
      <SlFwdStrikeDate>
        <xsl:value-of select="$SlFwdStrikeDate"/>
      </SlFwdStrikeDate>
      <SlPremiumPercent>
        <xsl:value-of select="$SlPremiumPercent"/>
      </SlPremiumPercent>
      <SlStrikePercent>
        <xsl:value-of select="$SlStrikePercent"/>
      </SlStrikePercent>
      <SlBaseNotional>
        <xsl:value-of select="$SlBaseNotional"/>
      </SlBaseNotional>
    </StrategyLeg>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.HolidayDates">
    <xsl:param name="HolidayDate" select="/.."/>
    <HolidayDates>
      <xsl:for-each select="$HolidayDate">
        <HolidayDate>
          <xsl:value-of select="."/>
        </HolidayDate>
      </xsl:for-each>
    </HolidayDates>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.DispLegs">
    <xsl:param name="DispLeg" select="/.."/>
    <DispLegs>
      <xsl:copy-of select="$DispLeg"/>
    </DispLegs>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.DispLegs.DispLeg">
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
  <xsl:template name="lcl:SWDMLTrade.DispLegsSW">
    <xsl:param name="DispLegSW" select="/.."/>
    <DispLegsSW>
      <xsl:copy-of select="$DispLegSW"/>
    </DispLegsSW>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.DispLegsSW.DispLegSW">
    <xsl:param name="DispCorrespondingLeg" select="/.."/>
    <xsl:param name="DispVolatilityStrikePrice" select="/.."/>
    <xsl:param name="DispHolidayDates">
      <xsl:call-template name="lcl:SWDMLTrade.DispLegsSW.DispLegSW.DispHolidayDates"/>
    </xsl:param>
    <xsl:param name="DispExpectedNOverride" select="/.."/>
    <xsl:param name="DispShareWeight" select="/.."/>
    <DispLegSW>
      <DispCorrespondingLeg>
        <xsl:value-of select="$DispCorrespondingLeg"/>
      </DispCorrespondingLeg>
      <DispVolatilityStrikePrice>
        <xsl:value-of select="$DispVolatilityStrikePrice"/>
      </DispVolatilityStrikePrice>
      <xsl:copy-of select="$DispHolidayDates"/>
      <DispExpectedNOverride>
        <xsl:value-of select="$DispExpectedNOverride"/>
      </DispExpectedNOverride>
      <DispShareWeight>
        <xsl:value-of select="$DispShareWeight"/>
      </DispShareWeight>
    </DispLegSW>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.DispLegsSW.DispLegSW.DispHolidayDates">
    <xsl:param name="HolidayDate" select="/.."/>
    <DispHolidayDates>
      <xsl:for-each select="$HolidayDate">
        <HolidayDate>
          <xsl:value-of select="."/>
        </HolidayDate>
      </xsl:for-each>
    </DispHolidayDates>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.NovationReporting">
    <xsl:param name="Novated" select="/.."/>
    <xsl:param name="NewNovated" select="/.."/>
    <NovationReporting>
      <xsl:for-each select="$Novated">
        <Novated>
          <xsl:value-of select="."/>
        </Novated>
      </xsl:for-each>
      <xsl:for-each select="$NewNovated">
        <NewNovated>
          <xsl:value-of select="."/>
        </NewNovated>
      </xsl:for-each>
    </NovationReporting>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.EswDividendValuationCustomDatesInterim">
    <xsl:param name="EswDividendValuationCustomDateInterim" select="/.."/>
    <EswDividendValuationCustomDatesInterim>
      <xsl:for-each select="$EswDividendValuationCustomDateInterim">
        <EswDividendValuationCustomDateInterim>
          <xsl:value-of select="."/>
        </EswDividendValuationCustomDateInterim>
      </xsl:for-each>
    </EswDividendValuationCustomDatesInterim>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.EswValuationDates">
    <xsl:param name="EswUnadjustedDate" select="/.."/>
    <EswValuationDates>
      <xsl:for-each select="$EswUnadjustedDate">
        <EswUnadjustedDate>
          <xsl:value-of select="."/>
        </EswUnadjustedDate>
      </xsl:for-each>
    </EswValuationDates>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.EswFixingDates">
    <xsl:param name="EswUnadjustedDate" select="/.."/>
    <EswFixingDates>
      <xsl:for-each select="$EswUnadjustedDate">
        <EswUnadjustedDate>
          <xsl:value-of select="."/>
        </EswUnadjustedDate>
      </xsl:for-each>
    </EswFixingDates>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.EswInterestLegPaymentDates">
    <xsl:param name="EswUnadjustedDate" select="/.."/>
    <EswInterestLegPaymentDates>
      <xsl:for-each select="$EswUnadjustedDate">
        <EswUnadjustedDate>
          <xsl:value-of select="."/>
        </EswUnadjustedDate>
      </xsl:for-each>
    </EswInterestLegPaymentDates>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.EswEquityLegPaymentDates">
    <xsl:param name="EswUnadjustedDate" select="/.."/>
    <EswEquityLegPaymentDates>
      <xsl:for-each select="$EswUnadjustedDate">
        <EswUnadjustedDate>
          <xsl:value-of select="."/>
        </EswUnadjustedDate>
      </xsl:for-each>
    </EswEquityLegPaymentDates>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.EswCompoundingDates">
    <xsl:param name="EswUnadjustedDate" select="/.."/>
    <EswCompoundingDates>
      <xsl:for-each select="$EswUnadjustedDate">
        <EswUnadjustedDate>
          <xsl:value-of select="."/>
        </EswUnadjustedDate>
      </xsl:for-each>
    </EswCompoundingDates>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.EswDividendComponent">
    <xsl:param name="DividendPercentageComponentShare" select="/.."/>
    <xsl:param name="DividendPercentageComponent" select="/.."/>
    <EswDividendComponent>
      <DividendPercentageComponentShare>
        <xsl:value-of select="$DividendPercentageComponentShare"/>
      </DividendPercentageComponentShare>
      <DividendPercentageComponent>
        <xsl:value-of select="$DividendPercentageComponent"/>
      </DividendPercentageComponent>
    </EswDividendComponent>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.EswEarlyTerminationElectingParty">
    <xsl:param name="PartyOccurrence" select="/.."/>
    <EswEarlyTerminationElectingParty>
      <xsl:for-each select="$PartyOccurrence">
        <PartyOccurrence>
          <xsl:value-of select="."/>
        </PartyOccurrence>
      </xsl:for-each>
    </EswEarlyTerminationElectingParty>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.NCIndivTradeSummary">
    <xsl:param name="NCIndivNCMId" select="/.."/>
    <xsl:param name="NCIndivMWId" select="/.."/>
    <xsl:param name="NCIndivORFundId" select="/.."/>
    <xsl:param name="NCIndivORFund" select="/.."/>
    <xsl:param name="NCIndivRPFundId" select="/.."/>
    <xsl:param name="NCIndivRPFund" select="/.."/>
    <xsl:param name="NCIndivEEFundId" select="/.."/>
    <xsl:param name="NCIndivEEFund" select="/.."/>
    <xsl:param name="NCIndivNotionalAmount" select="/.."/>
    <xsl:param name="NCIndivNotionalCurrency" select="/.."/>
    <xsl:param name="NCIndivFeeAmount" select="/.."/>
    <xsl:param name="NCIndivFeeCurrency" select="/.."/>
    <xsl:param name="NCIndivStatus" select="/.."/>
    <NCIndivTradeSummary>
      <NCIndivNCMId>
        <xsl:value-of select="$NCIndivNCMId"/>
      </NCIndivNCMId>
      <NCIndivMWId>
        <xsl:value-of select="$NCIndivMWId"/>
      </NCIndivMWId>
      <NCIndivORFundId>
        <xsl:value-of select="$NCIndivORFundId"/>
      </NCIndivORFundId>
      <NCIndivORFund>
        <xsl:value-of select="$NCIndivORFund"/>
      </NCIndivORFund>
      <NCIndivRPFundId>
        <xsl:value-of select="$NCIndivRPFundId"/>
      </NCIndivRPFundId>
      <NCIndivRPFund>
        <xsl:value-of select="$NCIndivRPFund"/>
      </NCIndivRPFund>
      <NCIndivEEFundId>
        <xsl:value-of select="$NCIndivEEFundId"/>
      </NCIndivEEFundId>
      <NCIndivEEFund>
        <xsl:value-of select="$NCIndivEEFund"/>
      </NCIndivEEFund>
      <NCIndivNotionalAmount>
        <xsl:value-of select="$NCIndivNotionalAmount"/>
      </NCIndivNotionalAmount>
      <NCIndivNotionalCurrency>
        <xsl:value-of select="$NCIndivNotionalCurrency"/>
      </NCIndivNotionalCurrency>
      <NCIndivFeeAmount>
        <xsl:value-of select="$NCIndivFeeAmount"/>
      </NCIndivFeeAmount>
      <NCIndivFeeCurrency>
        <xsl:value-of select="$NCIndivFeeCurrency"/>
      </NCIndivFeeCurrency>
      <NCIndivStatus>
        <xsl:value-of select="$NCIndivStatus"/>
      </NCIndivStatus>
    </NCIndivTradeSummary>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.MigrationReferences">
    <xsl:param name="MigrationReference" select="/.."/>
    <MigrationReferences>
      <xsl:copy-of select="$MigrationReference"/>
    </MigrationReferences>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.MigrationReferences.MigrationReference">
    <xsl:param name="MigrationIDParty" select="/.."/>
    <xsl:param name="MigrationID" select="/.."/>
    <MigrationReference>
      <MigrationIDParty>
        <xsl:value-of select="$MigrationIDParty"/>
      </MigrationIDParty>
      <MigrationID>
        <xsl:value-of select="$MigrationID"/>
      </MigrationID>
    </MigrationReference>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.HedgingParty">
    <xsl:param name="HedgingPartyOccurrence" select="/.."/>
    <HedgingParty>
      <xsl:for-each select="$HedgingPartyOccurrence">
        <HedgingPartyOccurrence>
          <xsl:value-of select="."/>
        </HedgingPartyOccurrence>
      </xsl:for-each>
    </HedgingParty>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.DeterminingParty">
    <xsl:param name="DeterminingPartyOccurrence" select="/.."/>
    <DeterminingParty>
      <xsl:for-each select="$DeterminingPartyOccurrence">
        <DeterminingPartyOccurrence>
          <xsl:value-of select="."/>
        </DeterminingPartyOccurrence>
      </xsl:for-each>
    </DeterminingParty>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.CalculationAgent">
    <xsl:param name="CalculationAgentOccurrence" select="/.."/>
    <CalculationAgent>
      <xsl:for-each select="$CalculationAgentOccurrence">
        <CalculationAgentOccurrence>
          <xsl:value-of select="."/>
        </CalculationAgentOccurrence>
      </xsl:for-each>
    </CalculationAgent>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.IndependentAmount2">
    <xsl:param name="Payer" select="/.."/>
    <xsl:param name="Currency" select="/.."/>
    <xsl:param name="Amount" select="/.."/>
    <xsl:param name="IndependentAmountPercentage" select="/.."/>
    <xsl:param name="PercentagePaymentRule" select="/.."/>
    <xsl:param name="Date" select="/.."/>
    <xsl:param name="Convention" select="/.."/>
    <xsl:param name="Holidays" select="/.."/>
    <IndependentAmount2>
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
      <xsl:copy-of select="$PercentagePaymentRule"/>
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
    </IndependentAmount2>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.IndependentAmount2.PercentagePaymentRule">
    <xsl:param name="PaymentPercent" select="/.."/>
    <xsl:param name="NotionalAmountReference" select="/.."/>
    <PercentagePaymentRule>
      <PaymentPercent>
        <xsl:value-of select="$PaymentPercent"/>
      </PaymentPercent>
      <xsl:if test="$NotionalAmountReference">
        <NotionalAmountReference>
          <xsl:value-of select="$NotionalAmountReference"/>
        </NotionalAmountReference>
      </xsl:if>
    </PercentagePaymentRule>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.NotionalSchedule">
    <xsl:param name="FixedLegNotionalStep" select="/.."/>
    <xsl:param name="FloatLegNotionalStep" select="/.."/>
    <xsl:param name="FloatLegNotionalStep2" select="/.."/>
    <NotionalSchedule>
      <xsl:copy-of select="$FixedLegNotionalStep"/>
      <xsl:copy-of select="$FloatLegNotionalStep"/>
      <xsl:copy-of select="$FloatLegNotionalStep2"/>
    </NotionalSchedule>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.NotionalSchedule.FixedLegNotionalStep">
    <xsl:param name="FixedPaymentDates" select="/.."/>
    <xsl:param name="FixedNotionals" select="/.."/>
    <xsl:param name="FixedRates" select="/.."/>
    <FixedLegNotionalStep>
      <FixedPaymentDates>
        <xsl:value-of select="$FixedPaymentDates"/>
      </FixedPaymentDates>
      <FixedNotionals>
        <xsl:value-of select="$FixedNotionals"/>
      </FixedNotionals>
      <FixedRates>
        <xsl:value-of select="$FixedRates"/>
      </FixedRates>
    </FixedLegNotionalStep>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.NotionalSchedule.FloatLegNotionalStep">
    <xsl:param name="FloatRollDates" select="/.."/>
    <xsl:param name="FloatNotionals" select="/.."/>
    <xsl:param name="FloatSpreads" select="/.."/>
    <FloatLegNotionalStep>
      <FloatRollDates>
        <xsl:value-of select="$FloatRollDates"/>
      </FloatRollDates>
      <FloatNotionals>
        <xsl:value-of select="$FloatNotionals"/>
      </FloatNotionals>
      <FloatSpreads>
        <xsl:value-of select="$FloatSpreads"/>
      </FloatSpreads>
    </FloatLegNotionalStep>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.NotionalSchedule.FloatLegNotionalStep2">
    <xsl:param name="FloatRollDates2" select="/.."/>
    <xsl:param name="FloatNotionals2" select="/.."/>
    <xsl:param name="FloatSpreads2" select="/.."/>
    <FloatLegNotionalStep2>
      <FloatRollDates2>
        <xsl:value-of select="$FloatRollDates2"/>
      </FloatRollDates2>
      <FloatNotionals2>
        <xsl:value-of select="$FloatNotionals2"/>
      </FloatNotionals2>
      <FloatSpreads2>
        <xsl:value-of select="$FloatSpreads2"/>
      </FloatSpreads2>
    </FloatLegNotionalStep2>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.ReportingData">
    <xsl:param name="PriorUSI" select="/.."/>
    <xsl:param name="UPI" select="/.."/>
    <ReportingData>
      <PriorUSI>
        <xsl:value-of select="$PriorUSI"/>
      </PriorUSI>
      <UPI>
        <xsl:value-of select="$UPI"/>
      </UPI>
    </ReportingData>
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
    <xsl:param name="NewNovatedPriceNotationType" select="/.."/>
    <xsl:param name="NewNovatedPriceNotationValue" select="/.."/>
    <xsl:param name="NewNovatedAdditionalPriceNotationType" select="/.."/>
    <xsl:param name="NewNovatedAdditionalPriceNotationValue" select="/.."/>
    <xsl:param name="NewNovatedDFDataPresent" select="/.."/>
    <xsl:param name="NewNovatedDFRegulatorType" select="/.."/>
    <xsl:param name="NewNovatedRoute1Destination" select="/.."/>
    <xsl:param name="NewNovatedRoute1Intermediary" select="/.."/>
    <xsl:param name="NewNovatedUSINamespace" select="/.."/>
    <xsl:param name="NewNovatedUSINamespacePrefix" select="/.."/>
    <xsl:param name="NewNovatedUSI" select="/.."/>
    <xsl:param name="NewNovatedObligatoryReporting" select="/.."/>
    <xsl:param name="NewNovatedReportingCounterparty" select="/.."/>
    <xsl:param name="NewNovatedDFClearingMandatory" select="/.."/>
    <xsl:param name="NovatedPriceNotationType" select="/.."/>
    <xsl:param name="NovatedPriceNotationValue" select="/.."/>
    <xsl:param name="NovatedAdditionalPriceNotationType" select="/.."/>
    <xsl:param name="NovatedAdditionalPriceNotationValue" select="/.."/>
    <xsl:param name="NovatedDFDataPresent" select="/.."/>
    <xsl:param name="NovatedDFRegulatorType" select="/.."/>
    <xsl:param name="NovatedRoute1Destination" select="/.."/>
    <xsl:param name="NovatedRoute1Intermediary" select="/.."/>
    <xsl:param name="NovatedUSINamespace" select="/.."/>
    <xsl:param name="NovatedUSINamespacePrefix" select="/.."/>
    <xsl:param name="NovatedUSI" select="/.."/>
    <xsl:param name="NovatedObligatoryReporting" select="/.."/>
    <xsl:param name="NovatedReportingCounterparty" select="/.."/>
    <xsl:param name="NovatedDFClearingMandatory" select="/.."/>
    <xsl:param name="NovationFeePriceNotationType" select="/.."/>
    <xsl:param name="NovationFeePriceNotationValue" select="/.."/>
    <xsl:param name="NovationFeeAdditionalPriceNotationType" select="/.."/>
    <xsl:param name="NovationFeeAdditionalPriceNotationValue" select="/.."/>
    <xsl:param name="NovationFeeDFDataPresent" select="/.."/>
    <xsl:param name="NovationFeeDFRegulatorType" select="/.."/>
    <xsl:param name="NovationFeeRoute1Destination" select="/.."/>
    <xsl:param name="NovationFeeRoute1Intermediary" select="/.."/>
    <xsl:param name="NovationFeeUSINamespace" select="/.."/>
    <xsl:param name="NovationFeeUSINamespacePrefix" select="/.."/>
    <xsl:param name="NovationFeeUSI" select="/.."/>
    <xsl:param name="NovationFeeObligatoryReporting" select="/.."/>
    <xsl:param name="NovationFeeReportingCounterparty" select="/.."/>
    <xsl:param name="NovationFeeDFClearingMandatory" select="/.."/>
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
    <xsl:if test="$NewNovatedPriceNotationType">
      <NewNovatedPriceNotationType>
        <xsl:value-of select="$NewNovatedPriceNotationType"/>
      </NewNovatedPriceNotationType>
    </xsl:if>
    <xsl:if test="$NewNovatedPriceNotationValue">
      <NewNovatedPriceNotationValue>
        <xsl:value-of select="$NewNovatedPriceNotationValue"/>
      </NewNovatedPriceNotationValue>
    </xsl:if>
    <xsl:if test="$NewNovatedAdditionalPriceNotationType">
      <NewNovatedAdditionalPriceNotationType>
        <xsl:value-of select="$NewNovatedAdditionalPriceNotationType"/>
      </NewNovatedAdditionalPriceNotationType>
    </xsl:if>
    <xsl:if test="$NewNovatedAdditionalPriceNotationValue">
      <NewNovatedAdditionalPriceNotationValue>
        <xsl:value-of select="$NewNovatedAdditionalPriceNotationValue"/>
      </NewNovatedAdditionalPriceNotationValue>
    </xsl:if>
    <xsl:if test="$NewNovatedDFDataPresent">
      <NewNovatedDFDataPresent>
        <xsl:value-of select="$NewNovatedDFDataPresent"/>
      </NewNovatedDFDataPresent>
    </xsl:if>
    <xsl:if test="$NewNovatedDFRegulatorType">
      <NewNovatedDFRegulatorType>
        <xsl:value-of select="$NewNovatedDFRegulatorType"/>
      </NewNovatedDFRegulatorType>
    </xsl:if>
    <xsl:if test="$NewNovatedRoute1Destination">
      <NewNovatedRoute1Destination>
        <xsl:value-of select="$NewNovatedRoute1Destination"/>
      </NewNovatedRoute1Destination>
    </xsl:if>
    <xsl:if test="$NewNovatedRoute1Intermediary">
      <NewNovatedRoute1Intermediary>
        <xsl:value-of select="$NewNovatedRoute1Intermediary"/>
      </NewNovatedRoute1Intermediary>
    </xsl:if>
    <xsl:if test="$NewNovatedUSINamespace">
      <NewNovatedUSINamespace>
        <xsl:value-of select="$NewNovatedUSINamespace"/>
      </NewNovatedUSINamespace>
    </xsl:if>
    <xsl:if test="$NewNovatedUSINamespacePrefix">
      <NewNovatedUSINamespacePrefix>
        <xsl:value-of select="$NewNovatedUSINamespacePrefix"/>
      </NewNovatedUSINamespacePrefix>
    </xsl:if>
    <xsl:if test="$NewNovatedUSI">
      <NewNovatedUSI>
        <xsl:value-of select="$NewNovatedUSI"/>
      </NewNovatedUSI>
    </xsl:if>
    <xsl:if test="$NewNovatedObligatoryReporting">
      <NewNovatedObligatoryReporting>
        <xsl:value-of select="$NewNovatedObligatoryReporting"/>
      </NewNovatedObligatoryReporting>
    </xsl:if>
    <xsl:if test="$NewNovatedReportingCounterparty">
      <NewNovatedReportingCounterparty>
        <xsl:value-of select="$NewNovatedReportingCounterparty"/>
      </NewNovatedReportingCounterparty>
    </xsl:if>
    <xsl:if test="$NewNovatedDFClearingMandatory">
      <NewNovatedDFClearingMandatory>
        <xsl:value-of select="$NewNovatedDFClearingMandatory"/>
      </NewNovatedDFClearingMandatory>
    </xsl:if>
    <xsl:if test="$NovatedPriceNotationType">
      <NovatedPriceNotationType>
        <xsl:value-of select="$NovatedPriceNotationType"/>
      </NovatedPriceNotationType>
    </xsl:if>
    <xsl:if test="$NovatedPriceNotationValue">
      <NovatedPriceNotationValue>
        <xsl:value-of select="$NovatedPriceNotationValue"/>
      </NovatedPriceNotationValue>
    </xsl:if>
    <xsl:if test="$NovatedAdditionalPriceNotationType">
      <NovatedAdditionalPriceNotationType>
        <xsl:value-of select="$NovatedAdditionalPriceNotationType"/>
      </NovatedAdditionalPriceNotationType>
    </xsl:if>
    <xsl:if test="$NovatedAdditionalPriceNotationValue">
      <NovatedAdditionalPriceNotationValue>
        <xsl:value-of select="$NovatedAdditionalPriceNotationValue"/>
      </NovatedAdditionalPriceNotationValue>
    </xsl:if>
    <xsl:if test="$NovatedDFDataPresent">
      <NovatedDFDataPresent>
        <xsl:value-of select="$NovatedDFDataPresent"/>
      </NovatedDFDataPresent>
    </xsl:if>
    <xsl:if test="$NovatedDFRegulatorType">
      <NovatedDFRegulatorType>
        <xsl:value-of select="$NovatedDFRegulatorType"/>
      </NovatedDFRegulatorType>
    </xsl:if>
    <xsl:if test="$NovatedRoute1Destination">
      <NovatedRoute1Destination>
        <xsl:value-of select="$NovatedRoute1Destination"/>
      </NovatedRoute1Destination>
    </xsl:if>
    <xsl:if test="$NovatedRoute1Intermediary">
      <NovatedRoute1Intermediary>
        <xsl:value-of select="$NovatedRoute1Intermediary"/>
      </NovatedRoute1Intermediary>
    </xsl:if>
    <xsl:if test="$NovatedUSINamespace">
      <NovatedUSINamespace>
        <xsl:value-of select="$NovatedUSINamespace"/>
      </NovatedUSINamespace>
    </xsl:if>
    <xsl:if test="$NovatedUSINamespacePrefix">
      <NovatedUSINamespacePrefix>
        <xsl:value-of select="$NovatedUSINamespacePrefix"/>
      </NovatedUSINamespacePrefix>
    </xsl:if>
    <xsl:if test="$NovatedUSI">
      <NovatedUSI>
        <xsl:value-of select="$NovatedUSI"/>
      </NovatedUSI>
    </xsl:if>
    <xsl:if test="$NovatedObligatoryReporting">
      <NovatedObligatoryReporting>
        <xsl:value-of select="$NovatedObligatoryReporting"/>
      </NovatedObligatoryReporting>
    </xsl:if>
    <xsl:if test="$NovatedReportingCounterparty">
      <NovatedReportingCounterparty>
        <xsl:value-of select="$NovatedReportingCounterparty"/>
      </NovatedReportingCounterparty>
    </xsl:if>
    <xsl:if test="$NovatedDFClearingMandatory">
      <NovatedDFClearingMandatory>
        <xsl:value-of select="$NovatedDFClearingMandatory"/>
      </NovatedDFClearingMandatory>
    </xsl:if>
    <xsl:if test="$NovationFeePriceNotationType">
      <NovationFeePriceNotationType>
        <xsl:value-of select="$NovationFeePriceNotationType"/>
      </NovationFeePriceNotationType>
    </xsl:if>
    <xsl:if test="$NovationFeePriceNotationValue">
      <NovationFeePriceNotationValue>
        <xsl:value-of select="$NovationFeePriceNotationValue"/>
      </NovationFeePriceNotationValue>
    </xsl:if>
    <xsl:if test="$NovationFeeAdditionalPriceNotationType">
      <NovationFeeAdditionalPriceNotationType>
        <xsl:value-of select="$NovationFeeAdditionalPriceNotationType"/>
      </NovationFeeAdditionalPriceNotationType>
    </xsl:if>
    <xsl:if test="$NovationFeeAdditionalPriceNotationValue">
      <NovationFeeAdditionalPriceNotationValue>
        <xsl:value-of select="$NovationFeeAdditionalPriceNotationValue"/>
      </NovationFeeAdditionalPriceNotationValue>
    </xsl:if>
    <xsl:if test="$NovationFeeDFDataPresent">
      <NovationFeeDFDataPresent>
        <xsl:value-of select="$NovationFeeDFDataPresent"/>
      </NovationFeeDFDataPresent>
    </xsl:if>
    <xsl:if test="$NovationFeeDFRegulatorType">
      <NovationFeeDFRegulatorType>
        <xsl:value-of select="$NovationFeeDFRegulatorType"/>
      </NovationFeeDFRegulatorType>
    </xsl:if>
    <xsl:if test="$NovationFeeRoute1Destination">
      <NovationFeeRoute1Destination>
        <xsl:value-of select="$NovationFeeRoute1Destination"/>
      </NovationFeeRoute1Destination>
    </xsl:if>
    <xsl:if test="$NovationFeeRoute1Intermediary">
      <NovationFeeRoute1Intermediary>
        <xsl:value-of select="$NovationFeeRoute1Intermediary"/>
      </NovationFeeRoute1Intermediary>
    </xsl:if>
    <xsl:if test="$NovationFeeUSINamespace">
      <NovationFeeUSINamespace>
        <xsl:value-of select="$NovationFeeUSINamespace"/>
      </NovationFeeUSINamespace>
    </xsl:if>
    <xsl:if test="$NovationFeeUSINamespacePrefix">
      <NovationFeeUSINamespacePrefix>
        <xsl:value-of select="$NovationFeeUSINamespacePrefix"/>
      </NovationFeeUSINamespacePrefix>
    </xsl:if>
    <xsl:if test="$NovationFeeUSI">
      <NovationFeeUSI>
        <xsl:value-of select="$NovationFeeUSI"/>
      </NovationFeeUSI>
    </xsl:if>
    <xsl:if test="$NovationFeeObligatoryReporting">
      <NovationFeeObligatoryReporting>
        <xsl:value-of select="$NovationFeeObligatoryReporting"/>
      </NovationFeeObligatoryReporting>
    </xsl:if>
    <xsl:if test="$NovationFeeReportingCounterparty">
      <NovationFeeReportingCounterparty>
        <xsl:value-of select="$NovationFeeReportingCounterparty"/>
      </NovationFeeReportingCounterparty>
    </xsl:if>
    <xsl:if test="$NovationFeeDFClearingMandatory">
      <NovationFeeDFClearingMandatory>
        <xsl:value-of select="$NovationFeeDFClearingMandatory"/>
      </NovationFeeDFClearingMandatory>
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
    <xsl:param name="JFSANewNovatedDataPresent" select="/.."/>
    <xsl:param name="JFSANovatedDataPresent" select="/.."/>
    <xsl:param name="JFSAUTINamespace" select="/.."/>
    <xsl:param name="JFSAUTINamespacePrefix" select="/.."/>
    <xsl:param name="JFSAUTI" select="/.."/>
    <xsl:param name="JFSAIntentToBlankUTINamespace" select="/.."/>
    <xsl:param name="JFSAIntentToBlankUTI" select="/.."/>
    <xsl:param name="JFSANewNovatedUTINamespace" select="/.."/>
    <xsl:param name="JFSANewNovatedUTINamespacePrefix" select="/.."/>
    <xsl:param name="JFSANewNovatedUTI" select="/.."/>
    <xsl:param name="JFSANovatedUTINamespace" select="/.."/>
    <xsl:param name="JFSANovatedUTINamespacePrefix" select="/.."/>
    <xsl:param name="JFSANovatedUTI" select="/.."/>
    <xsl:if test="$JFSADataPresent">
      <JFSADataPresent>
        <xsl:value-of select="$JFSADataPresent"/>
      </JFSADataPresent>
    </xsl:if>
    <xsl:if test="$JFSANewNovatedDataPresent">
      <JFSANewNovatedDataPresent>
        <xsl:value-of select="$JFSANewNovatedDataPresent"/>
      </JFSANewNovatedDataPresent>
    </xsl:if>
    <xsl:if test="$JFSANovatedDataPresent">
      <JFSANovatedDataPresent>
        <xsl:value-of select="$JFSANovatedDataPresent"/>
      </JFSANovatedDataPresent>
    </xsl:if>
    <xsl:if test="$JFSAUTINamespace">
      <JFSAUTINamespace>
        <xsl:value-of select="$JFSAUTINamespace"/>
      </JFSAUTINamespace>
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
    <xsl:if test="$JFSAIntentToBlankUTINamespace">
      <JFSAIntentToBlankUTINamespace>
        <xsl:value-of select="$JFSAIntentToBlankUTINamespace"/>
      </JFSAIntentToBlankUTINamespace>
    </xsl:if>
    <xsl:if test="$JFSAIntentToBlankUTI">
      <JFSAIntentToBlankUTI>
        <xsl:value-of select="$JFSAIntentToBlankUTI"/>
      </JFSAIntentToBlankUTI>
    </xsl:if>
    <xsl:if test="$JFSANewNovatedUTINamespace">
      <JFSANewNovatedUTINamespace>
        <xsl:value-of select="$JFSANewNovatedUTINamespace"/>
      </JFSANewNovatedUTINamespace>
    </xsl:if>
    <xsl:if test="$JFSANewNovatedUTINamespacePrefix">
      <JFSANewNovatedUTINamespacePrefix>
        <xsl:value-of select="$JFSANewNovatedUTINamespacePrefix"/>
      </JFSANewNovatedUTINamespacePrefix>
    </xsl:if>
    <xsl:if test="$JFSANewNovatedUTI">
      <JFSANewNovatedUTI>
        <xsl:value-of select="$JFSANewNovatedUTI"/>
      </JFSANewNovatedUTI>
    </xsl:if>
    <xsl:if test="$JFSANovatedUTINamespace">
      <JFSANovatedUTINamespace>
        <xsl:value-of select="$JFSANovatedUTINamespace"/>
      </JFSANovatedUTINamespace>
    </xsl:if>
    <xsl:if test="$JFSANovatedUTINamespacePrefix">
      <JFSANovatedUTINamespacePrefix>
        <xsl:value-of select="$JFSANovatedUTINamespacePrefix"/>
      </JFSANovatedUTINamespacePrefix>
    </xsl:if>
    <xsl:if test="$JFSANovatedUTI">
      <JFSANovatedUTI>
        <xsl:value-of select="$JFSANovatedUTI"/>
      </JFSANovatedUTI>
    </xsl:if>
  </xsl:template>
  <xsl:template name="lcl:ESMAData">
    <xsl:param name="ESMADataPresent" select="/.."/>
    <xsl:param name="ESMANewNovatedDataPresent" select="/.."/>
    <xsl:param name="ESMANovatedDataPresent" select="/.."/>
    <xsl:param name="ESMAUTINamespace" select="/.."/>
    <xsl:param name="ESMAUTINamespacePrefix" select="/.."/>
    <xsl:param name="ESMAUTI" select="/.."/>
    <xsl:param name="ESMAIntentToBlankUTINamespace" select="/.."/>
    <xsl:param name="ESMAIntentToBlankUTI" select="/.."/>
    <xsl:param name="ESMANewNovatedUTINamespace" select="/.."/>
    <xsl:param name="ESMANewNovatedUTINamespacePrefix" select="/.."/>
    <xsl:param name="ESMANewNovatedUTI" select="/.."/>
    <xsl:param name="ESMANovatedUTINamespace" select="/.."/>
    <xsl:param name="ESMANovatedUTINamespacePrefix" select="/.."/>
    <xsl:param name="ESMANovatedUTI" select="/.."/>
    <xsl:if test="$ESMADataPresent">
      <ESMADataPresent>
        <xsl:value-of select="$ESMADataPresent"/>
      </ESMADataPresent>
    </xsl:if>
    <xsl:if test="$ESMANewNovatedDataPresent">
      <ESMANewNovatedDataPresent>
        <xsl:value-of select="$ESMANewNovatedDataPresent"/>
      </ESMANewNovatedDataPresent>
    </xsl:if>
    <xsl:if test="$ESMANovatedDataPresent">
      <ESMANovatedDataPresent>
        <xsl:value-of select="$ESMANovatedDataPresent"/>
      </ESMANovatedDataPresent>
    </xsl:if>
    <xsl:if test="$ESMAUTINamespace">
      <ESMAUTINamespace>
        <xsl:value-of select="$ESMAUTINamespace"/>
      </ESMAUTINamespace>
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
    <xsl:if test="$ESMAIntentToBlankUTINamespace">
      <ESMAIntentToBlankUTINamespace>
        <xsl:value-of select="$ESMAIntentToBlankUTINamespace"/>
      </ESMAIntentToBlankUTINamespace>
    </xsl:if>
    <xsl:if test="$ESMAIntentToBlankUTI">
      <ESMAIntentToBlankUTI>
        <xsl:value-of select="$ESMAIntentToBlankUTI"/>
      </ESMAIntentToBlankUTI>
    </xsl:if>
    <xsl:if test="$ESMANewNovatedUTINamespace">
      <ESMANewNovatedUTINamespace>
        <xsl:value-of select="$ESMANewNovatedUTINamespace"/>
      </ESMANewNovatedUTINamespace>
    </xsl:if>
    <xsl:if test="$ESMANewNovatedUTINamespacePrefix">
      <ESMANewNovatedUTINamespacePrefix>
        <xsl:value-of select="$ESMANewNovatedUTINamespacePrefix"/>
      </ESMANewNovatedUTINamespacePrefix>
    </xsl:if>
    <xsl:if test="$ESMANewNovatedUTI">
      <ESMANewNovatedUTI>
        <xsl:value-of select="$ESMANewNovatedUTI"/>
      </ESMANewNovatedUTI>
    </xsl:if>
    <xsl:if test="$ESMANovatedUTINamespace">
      <ESMANovatedUTINamespace>
        <xsl:value-of select="$ESMANovatedUTINamespace"/>
      </ESMANovatedUTINamespace>
    </xsl:if>
    <xsl:if test="$ESMANovatedUTINamespacePrefix">
      <ESMANovatedUTINamespacePrefix>
        <xsl:value-of select="$ESMANovatedUTINamespacePrefix"/>
      </ESMANovatedUTINamespacePrefix>
    </xsl:if>
    <xsl:if test="$ESMANovatedUTI">
      <ESMANovatedUTI>
        <xsl:value-of select="$ESMANovatedUTI"/>
      </ESMANovatedUTI>
    </xsl:if>
  </xsl:template>
  <xsl:template name="lcl:HKMAData">
    <xsl:param name="HKMADataPresent" select="/.."/>
    <xsl:param name="HKMANewNovatedDataPresent" select="/.."/>
    <xsl:param name="HKMANovatedDataPresent" select="/.."/>
    <xsl:param name="HKMAUTINamespace" select="/.."/>
    <xsl:param name="HKMAUTINamespacePrefix" select="/.."/>
    <xsl:param name="HKMAUTI" select="/.."/>
    <xsl:param name="HKMAIntentToBlankUTINamespace" select="/.."/>
    <xsl:param name="HKMAIntentToBlankUTI" select="/.."/>
    <xsl:param name="HKMANewNovatedUTINamespace" select="/.."/>
    <xsl:param name="HKMANewNovatedUTINamespacePrefix" select="/.."/>
    <xsl:param name="HKMANewNovatedUTI" select="/.."/>
    <xsl:param name="HKMANovatedUTINamespace" select="/.."/>
    <xsl:param name="HKMANovatedUTINamespacePrefix" select="/.."/>
    <xsl:param name="HKMANovatedUTI" select="/.."/>
    <xsl:if test="$HKMADataPresent">
      <HKMADataPresent>
        <xsl:value-of select="$HKMADataPresent"/>
      </HKMADataPresent>
    </xsl:if>
    <xsl:if test="$HKMANewNovatedDataPresent">
      <HKMANewNovatedDataPresent>
        <xsl:value-of select="$HKMANewNovatedDataPresent"/>
      </HKMANewNovatedDataPresent>
    </xsl:if>
    <xsl:if test="$HKMANovatedDataPresent">
      <HKMANovatedDataPresent>
        <xsl:value-of select="$HKMANovatedDataPresent"/>
      </HKMANovatedDataPresent>
    </xsl:if>
    <xsl:if test="$HKMAUTINamespace">
      <HKMAUTINamespace>
        <xsl:value-of select="$HKMAUTINamespace"/>
      </HKMAUTINamespace>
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
    <xsl:if test="$HKMAIntentToBlankUTINamespace">
      <HKMAIntentToBlankUTINamespace>
        <xsl:value-of select="$HKMAIntentToBlankUTINamespace"/>
      </HKMAIntentToBlankUTINamespace>
    </xsl:if>
    <xsl:if test="$HKMAIntentToBlankUTI">
      <HKMAIntentToBlankUTI>
        <xsl:value-of select="$HKMAIntentToBlankUTI"/>
      </HKMAIntentToBlankUTI>
    </xsl:if>
    <xsl:if test="$HKMANewNovatedUTINamespace">
      <HKMANewNovatedUTINamespace>
        <xsl:value-of select="$HKMANewNovatedUTINamespace"/>
      </HKMANewNovatedUTINamespace>
    </xsl:if>
    <xsl:if test="$HKMANewNovatedUTINamespacePrefix">
      <HKMANewNovatedUTINamespacePrefix>
        <xsl:value-of select="$HKMANewNovatedUTINamespacePrefix"/>
      </HKMANewNovatedUTINamespacePrefix>
    </xsl:if>
    <xsl:if test="$HKMANewNovatedUTI">
      <HKMANewNovatedUTI>
        <xsl:value-of select="$HKMANewNovatedUTI"/>
      </HKMANewNovatedUTI>
    </xsl:if>
    <xsl:if test="$HKMANovatedUTINamespace">
      <HKMANovatedUTINamespace>
        <xsl:value-of select="$HKMANovatedUTINamespace"/>
      </HKMANovatedUTINamespace>
    </xsl:if>
    <xsl:if test="$HKMANovatedUTINamespacePrefix">
      <HKMANovatedUTINamespacePrefix>
        <xsl:value-of select="$HKMANovatedUTINamespacePrefix"/>
      </HKMANovatedUTINamespacePrefix>
    </xsl:if>
    <xsl:if test="$HKMANovatedUTI">
      <HKMANovatedUTI>
        <xsl:value-of select="$HKMANovatedUTI"/>
      </HKMANovatedUTI>
    </xsl:if>
  </xsl:template>
  <xsl:template name="lcl:SWDMLTrade.GenProdUnderlyer">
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
  <xsl:template name="lcl:SWDMLTrade.GenProdNotional">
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
  <xsl:template name="lcl:SWDMLTrade.DayCountFraction">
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
  <xsl:template name="lcl:SWDMLTrade.ClearingDetails">
    <xsl:param name="ClearingStatus" select="/.."/>
    <xsl:param name="ClearingHouseTradeID" select="/.."/>
    <xsl:param name="ClearingHouseUpfrontFeeSettlementDate" select="/.."/>
    <xsl:param name="ClearingHousePreferredISIN" select="/.."/>
    <xsl:param name="ClearedTimestamp" select="/.."/>
    <xsl:param name="ClearedUSINamespace" select="/.."/>
    <xsl:param name="ClearedUSI" select="/.."/>
    <xsl:param name="ClearedUTINamespace" select="/.."/>
    <xsl:param name="ClearedUTI" select="/.."/>
    <ClearingDetails>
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
    </ClearingDetails>
  </xsl:template>
</xsl:stylesheet>
