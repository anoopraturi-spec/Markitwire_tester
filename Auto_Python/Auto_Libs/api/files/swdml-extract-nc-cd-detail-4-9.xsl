<?xml version="1.0"?>
<xsl:stylesheet xmlns:xsl="http://www.w3.org/1999/XSL/Transform"
                xmlns:fpml="http://www.fpml.org/2010/FpML-4-9"
                xmlns:common="http://exslt.org/common"
                exclude-result-prefixes="fpml common" version="1.0">
  <xsl:import href="swdml-extract-reporting.xsl"/> <!-- import new shared reporting stylesheet -->
  <xsl:output method="xml"/>

  <!-- perform the extract but pass in the Dodd-Frank reporting data as a namespace-stripped parameter.
       we need to treat the DF reporting swml as a node-set so we can extract values and copy them into the extract.
       xsltproc and Xalan require us to cast from a silly degenerate type called rtf (result tree fragment)
       using an extension called node-set(.). This is because they comply with the 1.0 spec.
       xmlspy, on the other hand, has no support for the node-set(.) cast, but does not need it as it ignores the rtf limitations
       (which are dropped in xsl 2.0 for being rather silly).

       The use of function-available(.) below is needed to make sure that we:
       1) use the right approach for xsltproc / Xalan vs xmlspy and
       2) do not accidentally cast back into an rtf (which happens if the function-available(.)test occurs within the body of a variable rather than the match). This is because the cast to node-set is cast back to rtf if assigned to a variable inside its body rather than within its select.
       -->
       
  <xsl:variable name="reportingData.rtf">
    <xsl:apply-templates select="/fpml:SWDML/fpml:swTradeEventReportingDetails/node()" mode="mapReportingData"/>
	<productType><xsl:value-of select="string(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swProductType)"/></productType>
	<partyRoles>
		<transferor><xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:transferor/@href"/></transferor>
		<transferee><xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:transferee/@href"/></transferee>
		<remainingParty><xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:remainingParty/@href"/></remainingParty>
		<otherRemainingParty><xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:otherRemainingParty/@href"/></otherRemainingParty>
		<primeBrokerA><xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swGiveUp/fpml:swInterDealerTransaction/fpml:swPrimeBroker/@href"/></primeBrokerA>
        	<primeBrokerB><xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swGiveUp/fpml:swCustomerTransaction/fpml:swPrimeBroker/@href"/></primeBrokerB>
	</partyRoles>
	<novationExecutionUniqueTransactionId>
		<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:swNovationExecutionUniqueTransactionId/node()" mode="mapReportingData"/>
	</novationExecutionUniqueTransactionId>
  </xsl:variable>
  <xsl:template match="/|comment()|processing-instruction()" mode="mapReportingData">
    <xsl:copy>
      <xsl:apply-templates mode="mapReportingData"/>
    </xsl:copy>
  </xsl:template>

  <xsl:template match="*" mode="mapReportingData">
    <xsl:element name="{local-name()}">
      <xsl:apply-templates select="@*|node()" mode="mapReportingData"/>
    </xsl:element>
  </xsl:template>

  <xsl:template match="@*" mode="mapReportingData">
    <xsl:attribute name="{local-name()}">
      <xsl:value-of select="."/>
    </xsl:attribute>
  </xsl:template>

  <xsl:template match="/">
    <xsl:apply-templates select="fpml:SWDML" mode="get-reporting-data"/>
  </xsl:template>

  <!-- this match is used by xsltproc and Xalan -->
  <xsl:template match="/fpml:SWDML[function-available('common:node-set')]" mode="get-reporting-data">
    <xsl:apply-templates select="."><xsl:with-param name="reportingData" select="common:node-set($reportingData.rtf)"/></xsl:apply-templates>
  </xsl:template>

  <!-- this match is used by xmlspy -->
  <xsl:template match="/fpml:SWDML[not(function-available('common:node-set'))]" mode="get-reporting-data">
    <xsl:apply-templates select="."><xsl:with-param name="reportingData" select="$reportingData.rtf"/></xsl:apply-templates>
  </xsl:template>

  <!-- Supports SWDML 4-9 (CDS Index, Matrix and Master) only -->
  <!-- partyA is set equal to the originator party id-->
  <!-- For Novations assuming the Originator is the Outgoing party so ignore transferor -->
  <xsl:variable name="partyA" select="string(/fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:transferor/@href)"/>
  <xsl:variable name="partyB" select="string(/fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:transferee/@href)"/>
  <xsl:variable name="partyC" select="string(/fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:remainingParty/@href)"/>
  <!-- set partyD to the new remaining party if one exists -->
  <xsl:variable name="partyD" select="string(/fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:otherRemainingParty/@href)"/>
  <!-- Novation - set PartyE to the receiver party reference for the payment  -->
  <xsl:variable name="partyE">
    <xsl:if test="/fpml:SWDML//fpml:swLongFormTrade/fpml:novation/fpml:payment">
      <xsl:value-of select="/fpml:SWDML//fpml:novation/fpml:payment/fpml:receiverPartyReference/@href"/>
    </xsl:if>
  </xsl:variable>
  <!-- Novation - set PartyF to the payer party reference for the payment  -->
  <xsl:variable name="partyF">
    <xsl:if test="/fpml:SWDML//fpml:swLongFormTrade/fpml:novation/fpml:payment">
      <xsl:value-of select="/fpml:SWDML//fpml:novation/fpml:payment/fpml:payerPartyReference/@href"/>
    </xsl:if>
  </xsl:variable>
  <xsl:template match="fpml:SWDML">
    <xsl:param name="reportingData"/>
    <SWDMLTrade version="4-9">
      <SWDMLVersion>
        <xsl:value-of select="@version"/>
      </SWDMLVersion>
      <ShortFormInput>false</ShortFormInput>
      <xsl:variable name="productType" select="string(fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swProductType)"/>
      <ProductType>
        <xsl:value-of select="$productType"/>
      </ProductType>
      <ProductSubType>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swCreditProductType"/>
      </ProductSubType>
      <ParticipantSupplement/>
      <ConditionPrecedentBondId/>
      <ConditionPrecedentBondMaturity/>
      <AllocatedTrade>false</AllocatedTrade>
      <PrimeBrokerTrade>false</PrimeBrokerTrade>
      <ReversePrimeBrokerLegalEntities>false</ReversePrimeBrokerLegalEntities>
      <PartyAId>
        <xsl:if test="fpml:swLongFormTrade//fpml:novation">
          <xsl:attribute name="id">
            <xsl:value-of select="$partyA"/>
          </xsl:attribute>
        </xsl:if>
        <xsl:value-of select="fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:party[@id=$partyA]/fpml:partyId"/>
      </PartyAId>
      <PartyBId>
        <xsl:if test="fpml:swLongFormTrade//fpml:novation">
          <xsl:attribute name="id">
            <xsl:value-of select="$partyB"/>
          </xsl:attribute>
        </xsl:if>
        <xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:party[@id=$partyB]/fpml:partyId"/>
      </PartyBId>
      <PartyCId>
        <xsl:if test="fpml:swLongFormTrade//fpml:novation">
          <xsl:attribute name="id">
            <xsl:value-of select="$partyC"/>
          </xsl:attribute>
        </xsl:if>
        <xsl:value-of select="fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:party[@id=$partyC]/fpml:partyId"/>
      </PartyCId>
      <PartyDId>
        <xsl:if test="fpml:swLongFormTrade//fpml:novation">
          <xsl:if test="fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:party[@id=$partyD]/fpml:partyId !=''">
            <xsl:attribute name="id">
              <xsl:value-of select="$partyD"/>
            </xsl:attribute>
          </xsl:if>
          <xsl:value-of select="fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:party[@id=$partyD]/fpml:partyId"/>
        </xsl:if>
      </PartyDId>
      <PartyGId/>
      <Interoperable/>
      <ExternalInteropabilityId/>      
      <InteropNettingString/>      
      <DirectionA>
        <xsl:choose>
          <!-- If partyC is buyer, then the Outgoing(OR) (and therefore also the Incoming(EE) on the new trade) is seller-->
          <xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:buyerPartyReference/@href[.=string($partyC) or .=string($partyD)]">Sell</xsl:when>
          <xsl:otherwise>Buy</xsl:otherwise>
        </xsl:choose>
      </DirectionA>
      <TradeDate>
        <xsl:call-template name="formatDate">
          <xsl:with-param name="date" select="string(fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:tradeHeader/fpml:tradeDate)"/>
        </xsl:call-template>
      </TradeDate>
      <StartDateTenor/>
      <EndDateTenor/>
      <StartDateDay/>
      <Tenor/>
      <StartDate>
        <xsl:variable name="startDate">
          <xsl:call-template name="formatDate">
            <xsl:with-param name="date" select="string(fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:effectiveDate/fpml:unadjustedDate)"/>
          </xsl:call-template>
        </xsl:variable>
        <xsl:value-of select="$startDate"/>
      </StartDate>
      <FirstFixedPeriodStartDate>
        <xsl:variable name="firstFixedPeriodStartDate">
          <xsl:call-template name="formatDate">
            <xsl:with-param name="date" select="string(/fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:novationDate)"/>
          </xsl:call-template>
        </xsl:variable>
        <xsl:value-of select="$firstFixedPeriodStartDate"/>
      </FirstFixedPeriodStartDate>
      <FirstFloatPeriodStartDate/>
      <FirstFloatPeriodStartDate_2/>
      <EndDate>
        <xsl:variable name="endDate">
          <xsl:call-template name="formatDate">
            <xsl:with-param name="date" select="string(fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:scheduledTerminationDate/fpml:adjustableDate/fpml:unadjustedDate)"/>
          </xsl:call-template>
        </xsl:variable>
        <xsl:value-of select="$endDate"/>
      </EndDate>
      <FixedPaymentFreq/>
      <FixedPaymentFreq_2/>
      <FloatPaymentFreq/>
      <FloatPaymentFreq_2/>
      <FloatRollFreq/>
      <FloatRollFreq_2/>
      <RollsType/>
      <RollsMethod/>
      <RollDay/>
      <MonthEndRolls/>
      <FirstPeriodStartDate/>
      <FirstPaymentDate/>
      <LastRegularPaymentDate/>
      <FixedRate>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:feeLeg/fpml:periodicPayment/fpml:fixedAmountCalculation/fpml:fixedRate"/>
      </FixedRate>
      <FixedRate_2/>
      <initialPoints>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:feeLeg/fpml:initialPoints"/>
      </initialPoints>
      <quotationStyle/>
      <RecoveryRate/>
      <FixedSettlement/>
      <Currency>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:protectionTerms/fpml:calculationAmount/fpml:currency"/>
      </Currency>
      <Currency_2/>
      <xsl:variable name="novatedAmount" select="string(/fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:novatedAmount/fpml:amount)"/>
      <Notional>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:protectionTerms/fpml:calculationAmount/fpml:amount"/>
      </Notional>
      <Notional_2/>
      <InitialNotional/>
      <FixedAmount/>
      <FixedAmountCurrency/>
      <FixedDayBasis/>
      <FloatDayBasis/>
      <FloatDayBasis_2/>
      <FixedConvention/>
      <FixedCalcPeriodDatesConvention/>
      <FixedTerminationDateConvention/>
      <FloatConvention/>
      <FloatCalcPeriodDatesConvention/>
      <FloatTerminationDateConvention/>
      <FloatConvention_2/>
      <FloatTerminationDateConvention_2/>
      <FloatingRateIndex/>
      <FloatingRateIndex_2/>
      <InflationLag/>
      <IndexSource/>
      <InterpolationMethod/>
      <InitialIndexLevel/>
      <RelatedBond/>
      <IndexTenor1/>
      <IndexTenor1_2/>
      <LinearInterpolation/>
      <LinearInterpolation_2/>
      <IndexTenor2/>
      <IndexTenor2_2/>
      <InitialInterpolationIndex/>
      <InitialInterpolationIndex_2/>
      <SpreadOverIndex/>
      <SpreadOverIndex_2/>
      <FirstFixingRate/>
      <FirstFixingRate_2/>
      <FixingDaysOffset/>
      <FixingDaysOffset_2/>
      <FixingHolidayCentres/>
      <FixingHolidayCentres_2/>
      <ResetInArrears/>
      <ResetInArrears_2/>
      <FirstFixingDifferent/>
      <FirstFixingDifferent_2/>
      <FirstFixingDaysOffset/>
      <FirstFixingDaysOffset_2/>
      <FirstFixingHolidayCentres/>
      <FirstFixingHolidayCentres_2/>
      <PaymentHolidayCentres/>
      <PaymentHolidayCentres_2/>
      <PaymentLag/>
      <PaymentLag_2/>
      <RollHolidayCentres/>
      <RollHolidayCentres_2/>
      <AdjustFixedStartDate/>
      <AdjustFloatStartDate/>
      <AdjustFloatStartDate_2/>
      <AdjustRollEnd/>
      <AdjustFloatRollEnd/>
      <AdjustFloatRollEnd_2/>
      <AdjustFixedFinalRollEnd/>
      <AdjustFinalRollEnd/>
      <AdjustFinalRollEnd_2/>
      <CompoundingMethod/>
      <CompoundingMethod_2/>
      <AveragingMethod/>
      <AveragingMethod_2/>
      <FloatingRateMultiplier/>
      <FloatingRateMultiplier_2/>
      <DesignatedMaturity/>
      <DesignatedMaturity_2/>
      <ResetFreq/>
      <ResetFreq_2/>
      <WeeklyRollConvention/>
      <WeeklyRollConvention_2/>
      <RateCutOffDays/>
      <RateCutOffDays_2/>
      <InitialExchange/>
      <FinalExchange/>
      <MarkToMarket/>
      <IntermediateExchange/>
      <MTMRateSource/>
      <MTMRateSourcePage/>
      <MTMFixingDate/>
      <MTMFixingHolidayCentres/>
      <MTMFixingTime/>
      <MTMLocation/>
      <MTMCutoffTime/>
      <CalculationPeriodDays/>
      <FraDiscounting/>
      <HasBreak/>
      <BreakFromSwap/>
      <BreakOverride/>
      <BreakCalculationMethod/>
      <BreakFirstDateTenor/>
      <BreakFrequency/>
      <BreakOptionA/>
      <BreakDate/>
      <BreakExpirationDate/>
      <BreakEarliestTime/>
      <BreakLatestTime/>
      <BreakCalcAgentA/>
      <BreakExpiryTime/>
      <BreakCashSettleCcy/>
      <BreakLocation/>
      <BreakHolidayCentre/>
      <BreakSettlement/>
      <BreakValuationDate/>
      <BreakValuationTime/>
      <BreakSource/>
      <BreakReferenceBanks/>
      <BreakQuotation/>
      <ExchangeUnderlying/>
      <SwapSpread/>
      <BondId1/>
      <BondName1/>
      <BondAmount1/>
      <BondPrice1/>
      <BondId2/>
      <BondName2/>
      <BondAmount2/>
      <BondPrice2/>
      <StubAt/>
      <FixedStub/>
      <FloatStub/>
      <FloatStub_2/>
      <FrontAndBackStubs/>
      <FixedBackStub/>
      <FloatBackStub/>
      <BackStubIndexTenor1/>
      <BackStubIndexTenor2/>
      <BackStubLinearInterpolation/>
      <BackStubInitialInterpIndex/>
      <FirstFixedRegPdStartDate/>
      <FirstFloatRegPdStartDate/>
      <LastFixedRegPdEndDate/>
      <LastFloatRegPdEndDate/>
      <MasterAgreement>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:masterAgreement/fpml:masterAgreementType"/>
      </MasterAgreement>
      <ManualConfirm>true</ManualConfirm>
      <NovationExecution/>
      <ExclFromClearing>true</ExclFromClearing>
      <NonStdSettlInst/>
      <Normalised/>
      <DataMigrationId/>
      <NormalisedStubLength/>
      <ClientClearing/>
      <AutoSendForClearing/>
		<!-- mandatory clearing -->
		<JFSAMandatoryClearingIndicator/>
		<CFTCMandatoryClearingIndicator/>
		<CFTCClearingExemptIndicator1PartyId/>
		<CFTCClearingExemptIndicator1Value/>
		<CFTCClearingExemptIndicator2PartyId/>
		<CFTCClearingExemptIndicator2Value/>
		<CFTCInterAffiliateExemption/>
		<NewNovatedCFTCMandatoryClearingIndicator/>
		<NewNovatedCFTCClearingExemptIndicator1PartyId/>
		<NewNovatedCFTCClearingExemptIndicator1Value/>
		<NewNovatedCFTCClearingExemptIndicator2PartyId/>
		<NewNovatedCFTCClearingExemptIndicator2Value/>
		<NewNovatedCFTCInterAffiliateExemption/>
		<PBEBTradeCFTCMandatoryClearingIndicator/>
		<PBEBTradeCFTCClearingExemptIndicator1PartyId/>
		<PBEBTradeCFTCClearingExemptIndicator1Value/>
		<PBEBTradeCFTCClearingExemptIndicator2PartyId/>
		<PBEBTradeCFTCClearingExemptIndicator2Value/>
		<PBEBTradeCFTCInterAffiliateExemption/>
		<PBClientTradeCFTCMandatoryClearingIndicator/>
		<PBClientTradeCFTCClearingExemptIndicator1PartyId/>
		<PBClientTradeCFTCClearingExemptIndicator1Value/>
		<PBClientTradeCFTCClearingExemptIndicator2PartyId/>
		<PBClientTradeCFTCClearingExemptIndicator2Value/>
		<PBClientTradeCFTCInterAffiliateExemption/>
		<!-- mandatory clearing -->
      <ClearingHouseId/>
      <ClearingBrokerId/>
	  <BackLoadingFlag/>
      <Novation>
        <xsl:value-of select="string(boolean(fpml:swLongFormTrade//fpml:novation))"/>
      </Novation>
      <PartialNovation>
        <xsl:if test="fpml:swLongFormTrade//fpml:novation/fpml:swPartialNovationIndicator">
          <xsl:value-of select="string(boolean(fpml:swLongFormTrade/fpml:novation/fpml:swPartialNovationIndicator = 'true'))"/>
        </xsl:if>
      </PartialNovation>
      <FourWayNovation>
        <xsl:choose>
          <xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:novation">
            <xsl:value-of select="string(boolean(/fpml:SWDML/fpml:swLongFormTrade//fpml:novation/fpml:otherRemainingParty))"/>
          </xsl:when>
          <xsl:otherwise/>
        </xsl:choose>
      </FourWayNovation>
      <NovationTradeDate>
        <xsl:choose>
          <xsl:when test="fpml:swLongFormTrade//fpml:novation">
            <xsl:call-template name="formatDate">
              <xsl:with-param name="date" select="string(fpml:swLongFormTrade//fpml:novation/fpml:novationTradeDate)"/>
            </xsl:call-template>
          </xsl:when>
          <xsl:otherwise/>
        </xsl:choose>
      </NovationTradeDate>
      <NovationDate>
        <xsl:choose>
          <xsl:when test="fpml:swLongFormTrade//fpml:novation">
            <xsl:call-template name="formatDate">
              <xsl:with-param name="date" select="string(fpml:swLongFormTrade//fpml:novation/fpml:novationDate)"/>
            </xsl:call-template>
          </xsl:when>
          <xsl:otherwise/>
        </xsl:choose>
      </NovationDate>
      <NovatedAmount>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:novation/fpml:novatedAmount/fpml:amount"/>
      </NovatedAmount>
      <NovatedAmount_2/>
      <NovatedCurrency>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:novation/fpml:novatedAmount/fpml:currency"/>
      </NovatedCurrency>
      <NovatedCurrency_2/>
      <NovatedFV/>
      <FullFirstCalculationPeriod>
        <xsl:value-of select="fpml:swLongFormTrade//fpml:novation/fpml:fullFirstCalculationPeriod"/>
      </FullFirstCalculationPeriod>
      <NonReliance>
        <xsl:value-of select="string(boolean(fpml:swLongFormTrade/fpml:novation/fpml:nonReliance))"/>
      </NonReliance>
      <PreserveEarlyTerminationProvision/>
      <CopyPremiumToNewTrade/>
      <IntendedClearingHouse/>
      <xsl:if test="fpml:swLongFormTrade/fpml:novation/fpml:payment">
        <AdditionalPayment>
          <PaymentDirectionA>
            <xsl:variable name="payer" select="string(fpml:swLongFormTrade/fpml:novation/fpml:payment/fpml:payerPartyReference/@href)"/>
            <!-- Standard Additional Payment -->
            <!-- For Novations partyA is always the Outgoing Party (i.e. the Transferor) so this is still true -->
            <xsl:choose>
              <xsl:when test="string($payer)=string($partyA)">Pay</xsl:when>
              <xsl:otherwise>Rec</xsl:otherwise>
            </xsl:choose>
          </PaymentDirectionA>
          <Reason>Novation</Reason>
          <Currency>
            <xsl:value-of select="fpml:swLongFormTrade/fpml:novation/fpml:payment/fpml:paymentAmount/fpml:currency"/>
          </Currency>
          <Amount>
            <xsl:value-of select="fpml:swLongFormTrade/fpml:novation/fpml:payment/fpml:paymentAmount/fpml:amount"/>
          </Amount>
          <Date>
            <xsl:choose>
              <xsl:when test="fpml:swLongFormTrade/fpml:novation/fpml:payment/fpml:adjustedPaymentDate">
                <xsl:call-template name="formatDate">
                  <xsl:with-param name="date" select="string(fpml:swLongFormTrade/fpml:novation/fpml:payment/fpml:adjustedPaymentDate)"/>
                </xsl:call-template>
              </xsl:when>
              <xsl:when test="fpml:swLongFormTrade/fpml:novation/fpml:payment/fpml:paymentDate/fpml:unadjustedDate">
                <xsl:call-template name="formatDate">
                  <xsl:with-param name="date" select="string(fpml:swLongFormTrade/fpml:novation/fpml:payment/fpml:paymentDate/fpml:unadjustedDate)"/>
                </xsl:call-template>
              </xsl:when>
            </xsl:choose>
          </Date>
          <Convention/>
          <Holidays/>
          <LegalEntity>
            <xsl:choose>
              <xsl:when test="$partyE = $partyA">
                <xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML//fpml:party[@id=$partyF]/fpml:partyId"/>
              </xsl:when>
              <xsl:otherwise>
                <xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML//fpml:party[@id=$partyE]/fpml:partyId"/>
              </xsl:otherwise>
            </xsl:choose>
          </LegalEntity>
        </AdditionalPayment>
      </xsl:if>
      <OptionStyle/>
      <OptionType/>
      <OptionExpirationDate>
        <xsl:variable name="optionExpirationDate">
          <xsl:call-template name="formatDate">
            <xsl:with-param name="date" select="string(fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwapOption/fpml:europeanExercise/fpml:expirationDate/fpml:adjustableDate/fpml:unadjustedDate)"/>
          </xsl:call-template>
        </xsl:variable>
        <xsl:value-of select="$optionExpirationDate"/>
      </OptionExpirationDate>
      <OptionExpirationDateConvention>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwapOption/fpml:europeanExercise/fpml:expirationDate/fpml:adjustableDate/fpml:dateAdjustments/fpml:businessDayConvention"/>
      </OptionExpirationDateConvention>
      <OptionHolidayCenters/>
      <OptionEarliestTime>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwapOption/fpml:europeanExercise/fpml:earliestExerciseTime/fpml:hourMinuteTime"/>
      </OptionEarliestTime>
      <OptionEarliestTimeHolidayCentre>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwapOption/fpml:europeanExercise/fpml:earliestExerciseTime/fpml:businessCenter"/>
      </OptionEarliestTimeHolidayCentre>
      <OptionExpiryTime>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwapOption/fpml:europeanExercise/fpml:expirationTime/fpml:hourMinuteTime"/>
      </OptionExpiryTime>
      <OptionExpiryTimeHolidayCentre>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwapOption/fpml:europeanExercise/fpml:expirationTime/fpml:businessCenter"/>
      </OptionExpiryTimeHolidayCentre>
      <OptionSpecificExpiryTime/>
      <OptionLocation/>
      <OptionCalcAgent/>
      <OptionAutomaticExercise/>
      <OptionThreshold/>
      <ManualExercise/>
      <OptionWrittenExerciseConf>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwapOption/fpml:exerciseProcedure/fpml:followUpConfirmation"/>
      </OptionWrittenExerciseConf>
      <PremiumAmount/>
      <PremiumCurrency/>
      <PremiumPaymentDate/>
      <PremiumHolidayCentres/>
      <Strike>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwapOption/fpml:strike/fpml:price"/>
      </Strike>
      <StrikeCurrency/>
      <StrikePercentage>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwapOption/fpml:strike/fpml:spread"/>
      </StrikePercentage>
      <StrikeDate/>
      <OptionSettlement/>
      <OptionCashSettlementValuationTime/>
      <OptionSpecificValuationTime/>
      <OptionCashSettlementValuationDate/>
      <OptionCashSettlementPaymentDate/>
      <OptionCashSettlementMethod/>
      <OptionCashSettlementQuotationRate/>
      <OptionCashSettlementRateSource/>
      <OptionCashSettlementReferenceBanks/>
      <ClearedPhysicalSettlement/>
      <ClearingTakeupClientId/>
      <ClearingTakeupClientName/>
      <ClearingTakeupClientTradeId/>
      <ClearingTakeupExecSrcId/>
      <ClearingTakeupExecSrcName/>
      <ClearingTakeupExecSrcTradeId/>
      <ClearingTakeupCorrelationId/>
      <ClearingTakeupClearingHouseTradeId/>
      <ClearingTakeupOriginatingEvent/>
      <ClearingTakeupBlockTradeId/>
      <DocsType>
        <xsl:choose>
          <xsl:when test="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:masterConfirmation">
            <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:masterConfirmation/fpml:masterConfirmationType"/>
          </xsl:when>
          <xsl:when test="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:contractualMatrix">
            <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:contractualMatrix/fpml:matrixTerm"/>
          </xsl:when>
          <xsl:when test="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:contractualTermsSupplement">
            <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:contractualTermsSupplement/fpml:type[starts-with(@contractualSupplementScheme,'http://www.fpml.org/coding-scheme/contractual-supplement')]"/>
          </xsl:when>
          <xsl:otherwise/>
        </xsl:choose>
      </DocsType>
      <DocsSubType/>
      <ContractualDefinitions/>
      <ContractualSupplement>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:contractualSupplement"/>
      </ContractualSupplement>
      <CanadianSupplement/>
      <ExchangeTradedContractNearest/>
      <RestructuringCreditEvent>
        <xsl:value-of select="string(boolean(fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:protectionTerms/fpml:creditEvents/fpml:restructuring))"/>
      </RestructuringCreditEvent>
      <CalculationAgentCity/>
      <RefEntName>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceEntity/fpml:entityName"/>
      </RefEntName>
      <RefEntStdId>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceEntity/fpml:entityId"/>
      </RefEntStdId>
      <REROPairStdId>
        <xsl:choose>
          <xsl:when test="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:bond">
            <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:bond/fpml:instrumentId[starts-with(@instrumentIdScheme,'http://www.fpml.org/spec/2003/instrument-id-RED-pair')]"/>
          </xsl:when>
          <xsl:when test="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:loan">
            <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:loan/fpml:instrumentId[starts-with(@instrumentIdScheme,'http://www.fpml.org/spec/2003/instrument-id-RED-pair')]"/>
          </xsl:when>
          <xsl:when test="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:mortgage">
            <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:mortgage/fpml:instrumentId[starts-with(@instrumentIdScheme,'http://www.fpml.org/spec/2003/instrument-id-RED-pair')]"/>
          </xsl:when>
        </xsl:choose>
      </REROPairStdId>
      <RefOblRERole/>
      <RefOblSecurityIdType>
        <xsl:if test="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation">
          <xsl:choose>
            <!-- select ISIN if present. Otherwise, if CUSIP is present select CUSIP -->
            <xsl:when test="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:bond/fpml:instrumentId[starts-with(@instrumentIdScheme,'http://www.fpml.org/spec/2002/instrument-id-ISIN')] or fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:loan/fpml:instrumentId[starts-with(@instrumentIdScheme,'http://www.fpml.org/spec/2002/instrument-id-ISIN')] or  fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:mortgage/fpml:instrumentId[starts-with(@instrumentIdScheme,'http://www.fpml.org/spec/2002/instrument-id-ISIN')]">ISIN</xsl:when>
            <xsl:when test="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:bond/fpml:instrumentId[starts-with(@instrumentIdScheme,'http://www.fpml.org/spec/2002/instrument-id-CUSIP')] or fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:loan/fpml:instrumentId[starts-with(@instrumentIdScheme,'http://www.fpml.org/spec/2002/instrument-id-CUSIP')] or fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:mortgage/fpml:instrumentId[starts-with(@instrumentIdScheme,'http://www.fpml.org/spec/2002/instrument-id-CUSIP')]">CUSIP</xsl:when>
            <xsl:otherwise>ISIN</xsl:otherwise>
          </xsl:choose>
        </xsl:if>
      </RefOblSecurityIdType>
      <RefOblSecurityId>
        <xsl:if test="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation">
          <xsl:choose>
            <!-- Capture the ISIN -->
            <xsl:when test="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:bond/fpml:instrumentId[starts-with(@instrumentIdScheme,'http://www.fpml.org/spec/2002/instrument-id-ISIN')] or fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:loan/fpml:instrumentId[starts-with(@instrumentIdScheme,'http://www.fpml.org/spec/2002/instrument-id-ISIN')] or fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:mortgage/fpml:instrumentId[starts-with(@instrumentIdScheme,'http://www.fpml.org/spec/2002/instrument-id-ISIN')]">
              <xsl:variable name="isin">
                <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:bond/fpml:instrumentId[starts-with(@instrumentIdScheme,'http://www.fpml.org/spec/2002/instrument-id-ISIN')]"/>
                <xsl:value-of select=" fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:loan/fpml:instrumentId[starts-with(@instrumentIdScheme,'http://www.fpml.org/spec/2002/instrument-id-ISIN')]"/>
                <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:mortgage/fpml:instrumentId[starts-with(@instrumentIdScheme,'http://www.fpml.org/spec/2002/instrument-id-ISIN')]"/>
              </xsl:variable>
              <xsl:value-of select="translate($isin,'abcdefghijklmnopqrstuvwxyz','ABCDEFGHIJKLMNOPQRSTUVWXYZ')"/>
            </xsl:when>
            <!-- Capture the CUSIP -->
            <xsl:when test="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:bond/fpml:instrumentId[starts-with(@instrumentIdScheme,'http://www.fpml.org/spec/2002/instrument-id-CUSIP')] or fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:loan/fpml:instrumentId[starts-with(@instrumentIdScheme,'http://www.fpml.org/spec/2002/instrument-id-CUSIP')] or fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:mortgage/fpml:instrumentId[starts-with(@instrumentIdScheme,'http://www.fpml.org/spec/2002/instrument-id-CUSIP')]">
              <xsl:variable name="cusip">
                <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:bond/fpml:instrumentId[starts-with(@instrumentIdScheme,'http://www.fpml.org/spec/2002/instrument-id-CUSIP')]"/>
                <xsl:value-of select=" fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:loan/fpml:instrumentId[starts-with(@instrumentIdScheme,'http://www.fpml.org/spec/2002/instrument-id-CUSIP')]"/>
                <xsl:value-of select=" fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:mortgage/fpml:instrumentId[starts-with(@instrumentIdScheme,'http://www.fpml.org/spec/2002/instrument-id-CUSIP')]"/>
              </xsl:variable>
              <xsl:value-of select="translate($cusip,'abcdefghijklmnopqrstuvwxyz','ABCDEFGHIJKLMNOPQRSTUVWXYZ')"/>
            </xsl:when>
            <xsl:otherwise/>
          </xsl:choose>
        </xsl:if>
      </RefOblSecurityId>
      <BloombergID>
        <xsl:choose>
          <xsl:when test="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:loan/fpml:instrumentId[starts-with(@instrumentIdScheme,'http://www.fpml.org/spec/2002/instrument-id-Bloomberg')]">
            <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:loan/fpml:instrumentId[starts-with(@instrumentIdScheme,'http://www.fpml.org/spec/2002/instrument-id-Bloomberg')]"/>
          </xsl:when>
          <xsl:when test="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:bond/fpml:instrumentId[starts-with(@instrumentIdScheme,'http://www.fpml.org/spec/2002/instrument-id-Bloomberg')]">
            <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:bond/fpml:instrumentId[starts-with(@instrumentIdScheme,'http://www.fpml.org/spec/2002/instrument-id-Bloomberg')]"/>
          </xsl:when>
          <xsl:when test="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:mortgage/fpml:instrumentId[starts-with(@instrumentIdScheme,'http://www.fpml.org/spec/2002/instrument-id-Bloomberg')]">
            <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:mortgage/fpml:instrumentId[starts-with(@instrumentIdScheme,'http://www.fpml.org/spec/2002/instrument-id-Bloomberg')]"/>
          </xsl:when>
          <xsl:when test="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceEntity/fpml:entityId[starts-with(@entityIdScheme,'http://www.fpml.org/spec/2003/entity-id-Bloomberg')]">
            <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceEntity/fpml:entityId[starts-with(@entityIdScheme,'http://www.fpml.org/spec/2003/entity-id-Bloomberg')]"/>
          </xsl:when>
        </xsl:choose>
      </BloombergID>
      <RefOblMaturity/>
      <RefOblCoupon/>
      <RefOblPrimaryObligor/>
      <BorrowerNames>
        <xsl:for-each select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:loan/fpml:borrower">
          <xsl:value-of select="fpml:entityName"/>
          <xsl:if test="position()!=count(../fpml:borrower)">; </xsl:if>
        </xsl:for-each>
      </BorrowerNames>
      <FacilityType>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:loan/fpml:facilityType"/>
      </FacilityType>
      <CreditAgreementDate>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:loan/fpml:creditAgreementDate"/>
      </CreditAgreementDate>
      <IsSecuredList>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:securedList"/>
      </IsSecuredList>
      <ObligationCategory>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:protectionTerms/fpml:obligations/fpml:category"/>
      </ObligationCategory>
      <DesignatedPriority>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:protectionTerms/fpml:obligations/fpml:designatedPriority"/>
      </DesignatedPriority>
      <CreditDateAdjustments>
        <Convention>
          <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:dateAdjustments/fpml:businessDayConvention"/>
        </Convention>
        <Holidays>
          <xsl:apply-templates select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:dateAdjustments/fpml:businessCenters"/>
        </Holidays>
      </CreditDateAdjustments>
      <OptionalEarlyTermination>
        <xsl:variable name="additionalTerm" select="string(fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:additionalTerm)"/>
        <xsl:value-of select="string(boolean($additionalTerm='OptionalEarlyTermination'))"/>
      </OptionalEarlyTermination>
      <ReferencePrice>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referencePrice"/>
      </ReferencePrice>
      <ReferencePolicy>
        <xsl:value-of select="string(boolean(fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referencePolicy))"/>
      </ReferencePolicy>
      <PaymentDelay>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:feeLeg/fpml:paymentDelay"/>
      </PaymentDelay>
      <StepUpProvision>
        <xsl:value-of select="string(boolean(fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:protectionTerms/fpml:floatingAmountEvents/fpml:floatingAmountProvisions/fpml:stepUpProvision))"/>
      </StepUpProvision>
      <WACCapInterestProvision>
        <xsl:value-of select="string(boolean(fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:protectionTerms/fpml:floatingAmountEvents/fpml:floatingAmountProvisions/fpml:WACCapInterestProvision))"/>
      </WACCapInterestProvision>
      <InterestShortfallCapIndicator>
        <xsl:value-of select="string(boolean(fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:protectionTerms/fpml:floatingAmountEvents/fpml:interestShortfall))"/>
      </InterestShortfallCapIndicator>
      <InterestShortfallCompounding>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:protectionTerms/fpml:floatingAmountEvents/fpml:interestShortfall/fpml:compounding"/>
      </InterestShortfallCompounding>
      <InterestShortfallCapBasis>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:protectionTerms/fpml:floatingAmountEvents/fpml:interestShortfall/fpml:interestShortfallCap"/>
      </InterestShortfallCapBasis>
      <InterestShortfallRateSource>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:protectionTerms/fpml:floatingAmountEvents/fpml:interestShortfall/fpml:rateSource"/>
      </InterestShortfallRateSource>
      <MortgagePaymentFrequency>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:mortgage/fpml:paymentFrequency/fpml:periodMultiplier"/>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:mortgage/fpml:paymentFrequency/fpml:period"/>
      </MortgagePaymentFrequency>
      <MortgageFinalMaturity>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:mortgage/fpml:maturity"/>
      </MortgageFinalMaturity>
      <MortgageOriginalAmount>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:mortgage/fpml:originalPrincipalAmount"/>
      </MortgageOriginalAmount>
      <MortgageInitialFactor>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:mortgage/fpml:pool/fpml:initialFactor"/>
      </MortgageInitialFactor>
      <MortgageSector>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:mortgage/fpml:sector"/>
      </MortgageSector>
      <MortgageInsurer>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:mortgage/fpml:insurer/fpml:entityName"/>
      </MortgageInsurer>
      <IndexName>
        <xsl:value-of select="fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:indexReferenceInformation/fpml:indexName"/>
      </IndexName>
      <IndexId>
        <xsl:value-of select="fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:indexReferenceInformation/fpml:indexId"/>
      </IndexId>
      <IndexAnnexDate/>
      <IndexTradedRate>
        <xsl:value-of select="fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:feeLeg/fpml:periodicPayment/fpml:fixedAmountCalculation/fpml:fixedRate"/>
      </IndexTradedRate>
      <UpfrontFee/>
      <UpfrontFeeAmount>
        <xsl:value-of select="fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:feeLeg/fpml:initialPayment/fpml:paymentAmount/fpml:amount"/>
      </UpfrontFeeAmount>
      <UpfrontFeeDate>
        <xsl:if test="fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:feeLeg/fpml:initialPayment/fpml:adjustablePaymentDate">
          <xsl:call-template name="formatDate">
            <xsl:with-param name="date" select="string(fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:feeLeg/fpml:initialPayment/fpml:adjustablePaymentDate)"/>
          </xsl:call-template>
        </xsl:if>
      </UpfrontFeeDate>
      <UpfrontFeePayer>
        <xsl:value-of select="substring-after(fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:feeLeg/fpml:initialPayment/fpml:payerPartyReference/@href,'party')"/>
      </UpfrontFeePayer>
      <AttachmentPoint>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:indexReferenceInformation/fpml:tranche/fpml:attachmentPoint"/>
      </AttachmentPoint>
      <ExhaustionPoint>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:indexReferenceInformation/fpml:tranche/fpml:exhaustionPoint"/>
      </ExhaustionPoint>
      <PublicationDate/>
      <MasterAgreementDate>
        <xsl:value-of select="fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:documentation/fpml:masterAgreement/fpml:masterAgreementDate"/>
      </MasterAgreementDate>
      <MasterAgreementVersion/>
      <AmendmentTradeDate/>
      <SettlementCurrency/>
      <ReferenceCurrency/>
      <SettlementRateOption/>
      <NonDeliverable/>
      <FxFixingDate>
        <FxFixingAdjustableDate/>
        <FxFixingPeriod/>
        <FxFixingDayConvention/>
        <FxFixingCentres/>
      </FxFixingDate>
      <SettlementCurrency_2/>
      <ReferenceCurrency_2/>
      <SettlementRateOption_2/>
      <FxFixingDate_2>
        <FxFixingPeriod_2/>
        <FxFixingDayConvention_2/>
        <FxFixingCentres_2/>
      </FxFixingDate_2>
      <OutsideNovationTradeDate/>
      <OutsideNovationNovationDate/>
      <OutsideNovationOutgoingParty/>
      <OutsideNovationIncomingParty/>
      <OutsideNovationRemainingParty/>
      <OutsideNovationFullFirstCalculationPeriod/>
      <CalcAgentA>
        <xsl:variable name="calcAgentRef" select="string(fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:calculationAgent/fpml:calculationAgentPartyReference/@href)"/>
        <xsl:variable name="buyerPartyRef" select="string(fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:buyerPartyReference/@href)"/>
        <xsl:variable name="sellerPartyRef" select="string(fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:sellerPartyReference/@href)"/>
        <xsl:choose>
          <xsl:when test="$calcAgentRef=$buyerPartyRef">Buy</xsl:when>
          <xsl:when test="$calcAgentRef=$sellerPartyRef">Sell</xsl:when>
          <xsl:otherwise>
            <xsl:value-of select="fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:calculationAgent/fpml:calculationAgentParty"/>
          </xsl:otherwise>
        </xsl:choose>
      </CalcAgentA>
      <AmendmentType/>
      <CancellationType/>
      <OfflineLeg1/>
      <OfflineLeg2/>
      <OfflineSpread/>
      <OfflineSpreadLeg/>
      <OfflineSpreadParty/>
      <OfflineSpreadDirection/>
      <OfflineAdditionalDetails/>
      <OfflineOrigRef/>
      <OfflineOrigRef_2/>
      <OfflineTradeDesk/>
      <OfflineTradeDesk_2/>
      <OfflineProductType/>
      <OfflineExpirationDate/>
      <OfflineOptionType/>
      <!-- dummy equity tags-->
      <EquityRic/>
      <OptionQuantity/>
      <OptionNumberOfShares/>
      <Price/>
      <PricePerOptionCurrency/>
      <ExchangeLookAlike/>
      <AdjustmentMethod/>
      <MasterConfirmationDate>
        <xsl:choose>
          <xsl:when test="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:masterConfirmation/fpml:masterConfirmationDate">
            <!-- MCA type: used for CDS Index and CDS Single Name with Master Confirmation -->
            <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:masterConfirmation/fpml:masterConfirmationDate"/>
          </xsl:when>
          <xsl:when test="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:contractualMatrix/fpml:publicationDate">
            <!-- Matrix type: used for CDS Single Name with Matrix Confirmation -->
            <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:contractualMatrix/fpml:publicationDate"/>
          </xsl:when>
          <xsl:when test="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:contractualTermsSupplement/fpml:type[starts-with(@contractualSupplementScheme,'http://www.fpml.org/coding-scheme/contractual-supplement')]">
            <xsl:if test="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:contractualTermsSupplement/fpml:publicationDate">
              <!-- STS type: used for CDS Index, ABS and LCDS -->
              <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:contractualTermsSupplement/fpml:publicationDate"/>
            </xsl:if>
          </xsl:when>
        </xsl:choose>
      </MasterConfirmationDate>
      <Multiplier/>
      <OptionExchange/>
      <RelatedExchange/>
      <DefaultSettlementMethod/>
      <SettlementPriceDefaultElectionMethod/>
      <DesignatedContract/>
      <FxDeterminationMethod/>
      <SWFXRateSource/>
      <SWFXRateSourcePage/>
      <SWFXHourMinuteTime/>
      <SWFXBusinessCenter/>
      <SettlementMethodElectionDate/>
      <SettlementMethodElectingParty/>
      <SettlementDateOffset/>
      <SettlementType/>
      <MultipleExchangeIndexAnnex/>
      <ComponentSecurityIndexAnnex/>
      <LocalJurisdiction/>
      <OptionHedgingDisruption/>
      <OptionLossOfStockBorrow/>
      <OptionMaximumStockLoanRate/>
      <OptionIncreasedCostOfStockBorrow/>
      <OptionInitialStockLoanRate/>
      <OptionIncreasedCostOfHedging/>
      <OptionForeignOwnershipEvent/>
      <OptionEntitlement/>
      <ReferencePriceSource/>
      <ReferencePricePage/>
      <ReferencePriceTime/>
      <ReferencePriceCity/>
      <MinimumNumberOfOptions/>
      <IntegralMultiple/>
      <MaximumNumberOfOptions/>
      <ExerciseCommencementDate/>
      <BermudaExerciseDates>
        <BermudaExerciseDate/>
      </BermudaExerciseDates>
      <BermudaFrequency/>
      <BermudaFirstDate/>
      <BermudaFinalDate/>
      <LatestExerciseTimeMethod/>
      <LatestExerciseSpecificTime/>
      <DcCurrency/>
      <DcDelta/>
      <DcEventTypeA/>
      <DcExchange/>
      <DcExpiryDate/>
      <DcFuturesCode/>
      <DcOffshoreCross/>
      <DcOffshoreCrossLocation/>
      <DcPrice/>
      <DcQuantity/>
      <DcRequired/>
      <DcRic/>
      <DcDescription/>
      <AveragingInOut/>
      <AveragingDateTimes/>
      <MarketDisruption/>
      <AveragingFrequency/>
      <AveragingStartDate/>
      <AveragingEndDate/>
      <AveragingBusinessDayConvention/>
      <ReferenceFXRate/>
      <HedgeLevel/>
      <Basis/>
      <ImpliedLevel/>
      <PremiumPercent/>
      <StrikePercent/>
      <BaseNotional/>
      <BaseNotionalCurrency/>
      <!-- DIVIDEND SWAP dummy tags-->
      <BreakOutTrade/>
      <SplitCollateral/>
      <OpenUnits/>
      <DeclaredCashDividendPercentage/>
      <DeclaredCashEquivalentDividendPercentage/>
      <DividendPayer/>
      <DividendReceiver/>
      <DividendPeriods>
        <DividendPeriod>
          <DividendPeriodId/>
          <UnadjustedStartDate/>
          <UnadjustedEndDate/>
          <PaymentDateReference/>
          <FixedStrike/>
          <DividendValuationDateReference/>
          <DividendValuationDate/>
        </DividendPeriod>
      </DividendPeriods>
      <SpecialDividends/>
      <MaterialDividend/>
      <FixedPayer/>
      <FixedReceiver/>
      <FixedPeriods/>
      <!-- FIELDS INTRODUCED FOR EQUITY CLIQUET OPTIONS BEGIN HERE -->
      <!-- FIELDS INTRODUCED FOR EQUITY SPREAD OPTIONS BEGIN HERE -->
      <EquityAveragingObservations>
        <EquityAveragingObservation>
          <EquityAveragingDate/>
          <EquityAveragingWeight/>
        </EquityAveragingObservation>
      </EquityAveragingObservations>
      <EquityInitialSpot/>
      <EquityCap/>
      <EquityCapPercentage/>
      <EquityFloor/>
      <EquityFloorPercentage/>
      <!-- FIELDS INTRODUCED FOR EQUITY SPREAD OPTIONS END HERE -->
      <EquityNotional/>
      <EquityNotionalCurrency/>
      <EquityFrequency/>
      <EquityValuationMethod/>
      <EquityFrequencyConvention/>
      <EquityFreqFirstDate/>
      <EquityFreqFinalDate/>
      <EquityFreqRoll/>
      <EquityListedValuationDates>
        <EquityListedValuationDate/>
      </EquityListedValuationDates>
      <EquityListedDatesConvention/>
      <!-- FIELDS INTRODUCED FOR EQUITY CLIQUET OPTIONS END HERE -->
      <!-- STRATEGIES dummy tags-->
      <StrategyType/>
      <StrategyDeltaLeg/>
      <StrategyDeltaQuantity/>
      <StrategyComments/>
      <StrategyLegs>
        <StrategyLeg>
          <SlDirectionA/>
          <SlLegId/>
          <SlExpirationDate/>
          <SlNumberOfOptions/>
          <SlOptionType/>
          <SlPayAmount/>
          <SlPricePerOptionAmount/>
          <SlStrikePrice/>
          <SlFwdStrikePercentage/>
          <SlFwdStrikeDate/>
          <SlPremiumPercent/>
          <SlStrikePercent/>
          <SlBaseNotional/>
        </StrategyLeg>
      </StrategyLegs>
      <VegaNotional/>
      <ExpectedN/>
      <ExpectedNOverride/>
      <VarianceAmount/>
      <VarianceStrikePrice/>
      <VolatilityStrikePrice/>
      <VarianceCapIndicator/>
      <VarianceCapFactor/>
      <TotalVarianceCap/>
      <TotalVolatilityCap/>
      <ObservationStartDate/>
      <ValuationDate/>
      <InitialSharePriceOrIndexLevel/>
      <ClosingSharePriceOrClosingIndexLevelIndicator/>
      <FuturesPriceValuation/>
      <AllDividends/>
      <SettlementCurrencyVegaNotional/>
      <VegaFxRate/>
      <HolidayDates/>
      <!--DISPERSION DUMMY TAGS-->
      <DispLegs>
        <DispLeg>
          <DispLegId/>
          <DispLegVersionId/>
          <DispLegPayer/>
          <DispLegReceiver/>
          <DispEquityRic/>
          <DispEquityRelEx/>
          <DispVegaNotional/>
          <DispExpectedN/>
          <DispSettlementDateOffset/>
          <DispVarianceAmount/>
          <DispShareVarCurrency/>
          <DispVarianceStrikePrice/>
          <DispVarianceCapIndicator/>
          <DispVarianceCapFactor/>
          <DispVegaNotionalAmount/>
          <DispObservationStartDate/>
          <DispValuationDate/>
          <DispInitialLevel/>
          <DispClosingLevelIndicator/>
          <DispFuturesPriceValuation/>
          <DispAllDividends/>
        </DispLeg>
      </DispLegs>
      <DispLegsSW>
        <DispLegSW>
          <DispCorrespondingLeg/>
          <DispVolatilityStrikePrice/>
          <DispHolidayDates/>
          <DispExpectedNOverride/>
          <DispShareWeight/>
        </DispLegSW>
      </DispLegsSW>
      <!-- BEGIN: FIELDS INTRODUCED FOR EQUITY SWAP -->
      <BulletIndicator/>
      <DocsSelection>
        <xsl:choose>
          <xsl:when test="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:masterConfirmation">MCA</xsl:when>
          <xsl:when test="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:contractualTermsSupplement">STS</xsl:when>
          <xsl:otherwise/>
        </xsl:choose>
      </DocsSelection>
      <NovationReporting>
        <Novated/>
        <NewNovated/>
      </NovationReporting>
      <InterestLegDrivenIndicator/>
      <EquityFrontStub/>
      <EquityEndStub/>
      <InterestFrontStub/>
      <InterestEndStub/>
      <FixedRateIndicator/>
      <EswFixingDateOffset/>
      <DividendPaymentDates/>
      <DividendPaymentOffset/>
      <DividendPercentage/>
      <DividendReinvestment/>
      <EswDeclaredCashDividendPercentage/>
      <EswDeclaredCashEquivalentDividendPercentage/>
      <EswDividendSettlementCurrency/>
      <EswNonCashDividendTreatment/>
      <EswDividendComposition/>
      <EswSpecialDividends/>
      <EswDividendValuationOffset/>
      <EswDividendValuationFrequency/>
      <EswDividendInitialValuation/>
      <EswDividendFinalValuation/>
      <EswDividendValuationDay/>
      <EswDividendValuationCustomDatesInterim>
        <EswDividendValuationCustomDateInterim/>
      </EswDividendValuationCustomDatesInterim>
      <EswDividendValuationCustomDateFinal/>
      <ExitReason/>
      <TransactionDate/>
      <EffectiveDate/>
      <EquityHolidayCentres/>
      <OtherValuationBusinessCenters/>
      <EswFuturesPriceValuation/>
      <EswFpvFinalPriceElectionFallback/>
      <EswDesignatedMaturity/>
      <EswEquityValConvention/>
      <EswInterestFloatConvention/>
      <EswInterestFloatDayBasis/>
      <EswInterestFloatingRateIndex/>
      <EswInterestFixedRate/>
      <EswInterestSpreadOverIndex/>
      <EswLocalJurisdiction/>
      <EswReferencePriceSource/>
      <EswReferencePricePage/>
      <EswReferencePriceTime/>
      <EswReferencePriceCity/>
      <EswNotionalAmount/>
      <EswNotionalCurrency/>
      <EswOpenUnits/>
      <FeeIn/>
      <FeeInOutIndicator/>
      <FeeOut/>
      <FinalPriceDefaultElection/>
      <FinalValuationDate/>
      <FullyFundedAmount/>
      <FullyFundedIndicator/>
      <InitialPrice/>
      <InitialPriceElection/>
      <EquityNotionalReset/>
      <EswReferenceInitialPrice/>
      <EswReferenceFXRate/>
      <PaymentDateOffset/>
      <PaymentFrequency>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:feeLeg/fpml:periodicPayment/fpml:paymentFrequency/fpml:periodMultiplier"/>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:feeLeg/fpml:periodicPayment/fpml:paymentFrequency/fpml:period"/>
      </PaymentFrequency>
      <EswFixingHolidayCentres/>
      <EswPaymentHolidayCentres/>
      <ReturnType/>
      <Synthetic/>
      <TerminationDate/>
      <ValuationDay/>
      <PaymentDay/>
      <ValuationFrequency/>
      <ValuationStartDate/>
      <EswSchedulingMethod/>
      <EswValuationDates/>
      <EswFixingDates/>
      <EswInterestLegPaymentDates/>
      <EswEquityLegPaymentDates/>
      <EswCompoundingDates/>
      <EswCompoundingMethod/>
      <EswCompoundingFrequency/>
      <EswInterpolationMethod/>
      <EswInterpolationPeriod/>
      <EswAveragingDatesIndicator/>
      <EswADTVIndicator/>
      <EswLimitationPercentage/>
      <EswLimitationPeriod/>
      <EswStockLoanRateIndicator/>
      <EswMaximumStockLoanRate/>
      <EswInitialStockLoanRate/>
      <EswOptionalEarlyTermination/>
      <EswBreakFundingRecovery/>
      <EswBreakFeeElection/>
      <EswBreakFeeRate/>
      <EswFinalPriceFee/>
      <EswEarlyFinalValuationDateElection/>
      <EswEarlyTerminationElectingParty/>
      <EswInsolvencyFiling/>
      <EswLossOfStockBorrow/>
      <EswIncreasedCostOfStockBorrow/>
      <EswBulletCompoundingSpread/>
      <EswSpecifiedExchange/>
      <!-- END: FIELDS INTRODUCED FOR EQUITY SWAP -->
      <!-- BEGIN: FIELDS INTRODUCED FOR CREDIT C=C -->
      <NCCreditProductType>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swCreditProductType"/>
      </NCCreditProductType>
      <xsl:apply-templates select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swIndividualTradeSummary"/>
      <NCNovationBlockID>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swInternalTradeDetails/fpml:swNovationBlockId"/>
      </NCNovationBlockID>
      <NCNCMID>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swInternalTradeDetails/fpml:tradeId[@tradeIdScheme='NovationConsentId']"/>
      </NCNCMID>
      <NCRPOldTRN>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:novation/fpml:oldTransactionReference/fpml:partyTradeIdentifier/fpml:tradeId[@tradeIdScheme='TradeRefNbr']"/>
      </NCRPOldTRN>
      <NCCEqualsCEligible>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swInternalTradeDetails/fpml:swConsentConfirmationEligible"/>
      </NCCEqualsCEligible>
      <NCSummaryLinkID>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swInternalTradeDetails/fpml:swSummaryLinkId"/>
      </NCSummaryLinkID>
      <MandatoryClearingIndicator>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swCreditNovationClearing/fpml:swMandatoryClearingIndicator"/>
      </MandatoryClearingIndicator>
      <MandatoryClearingHouseId>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swCreditNovationClearing/fpml:swClearingHouseId"/>
      </MandatoryClearingHouseId>
      <MandatoryClearingHouseIdForUnderlyingSwap>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swCCPforUnderlyingSwap"/>
      </MandatoryClearingHouseIdForUnderlyingSwap>
      <NCORFundId>
        <xsl:if test="fpml:swLongFormTrade//fpml:novation">
          <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:party[@id=$partyA]/fpml:account/fpml:accountId"/>
        </xsl:if>
      </NCORFundId>
      <NCORFundName>
        <xsl:if test="fpml:swLongFormTrade//fpml:novation">
          <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:party[@id=$partyA]/fpml:account/fpml:accountName"/>
        </xsl:if>
      </NCORFundName>
      <NCRPFundId>
        <xsl:if test="fpml:swLongFormTrade//fpml:novation">
          <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:party[@id=$partyC]/fpml:account/fpml:accountId"/>
        </xsl:if>
      </NCRPFundId>
      <NCRPFundName>
        <xsl:if test="fpml:swLongFormTrade//fpml:novation">
          <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:party[@id=$partyC]/fpml:account/fpml:accountName"/>
        </xsl:if>
      </NCRPFundName>
      <NCEEFundId>
        <xsl:if test="fpml:swLongFormTrade//fpml:novation">
          <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:party[@id=$partyB]/fpml:account/fpml:accountId"/>
        </xsl:if>
      </NCEEFundId>
      <NCEEFundName>
        <xsl:if test="fpml:swLongFormTrade//fpml:novation">
          <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:party[@id=$partyB]/fpml:account/fpml:accountName"/>
        </xsl:if>
      </NCEEFundName>
      <NCRecoveryFactor>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:cashSettlementTerms/fpml:recoveryFactor"/>
      </NCRecoveryFactor>
      <NCFixedSettlement>
        <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:cashSettlementTerms/fpml:fixedSettlement"/>
      </NCFixedSettlement>
      <NCSwaptionDocsType>
        <xsl:if test="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swCreditProductType='CDS Index Swaption' or fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swCreditProductType='CDS Single Name Swaption'">
          <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:contractualTermsSupplement/fpml:type[starts-with(@contractualSupplementScheme,'http://www.fpml.org/ext/swaption-supplement')]"/>
        </xsl:if>
      </NCSwaptionDocsType>
      <!-- <NCAdditionalMatrixProvision> -->
      <xsl:choose>
        <xsl:when test="(fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swCreditProductType='CDS Single Name' or fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swCreditProductType='CDS Single Name Recovery Lock' or fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swCreditProductType='CDS Single Name Swaption') and fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:contractualTermsSupplement/fpml:type[starts-with(@contractualSupplementScheme,'http://www.fpml.org/coding-scheme/contractual-supplement')]">
          <!-- Output separate <NCAdditionalmatrixProvision> tags for each appearance of a contractual terms supplement type -->
          <xsl:for-each select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:contractualTermsSupplement/fpml:type[starts-with(@contractualSupplementScheme,'http://www.fpml.org/coding-scheme/contractual-supplement')]">
            <NCAdditionalMatrixProvision>
              <xsl:value-of select="."/>
            </NCAdditionalMatrixProvision>
          </xsl:for-each>
        </xsl:when>
        <xsl:otherwise>
          <NCAdditionalMatrixProvision/>
        </xsl:otherwise>
      </xsl:choose>
      <!-- </NCAdditionalMatrixProvision> -->
      <NCSwaptionPublicationDate>
        <xsl:for-each select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:contractualTermsSupplement">
          <xsl:if test="fpml:type[starts-with(@contractualSupplementScheme,'http://www.fpml.org/ext/swaption-supplement')]">
            <xsl:value-of select="fpml:publicationDate"/>
          </xsl:if>
        </xsl:for-each>
      </NCSwaptionPublicationDate>
      <NCOptionDirectionA>
        <xsl:choose>
          <!-- test buy/sell direction for CDS Swaptions (Index and Single Name). If $partyC (RP) is buyer, then the OR (and therefore also the EE on the new trade) is seller -->
          <xsl:when test="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwapOption/fpml:buyerPartyReference/@href[.=string($partyC) or .=string($partyD)]">Sell</xsl:when>
          <xsl:otherwise>Buy</xsl:otherwise>
        </xsl:choose>
      </NCOptionDirectionA>
      <!-- END: FIELDS INTRODUCED FOR CREDIT C=C -->
      <EquityBackLoadingFlag/>
      <MigrationReferences>
        <MigrationReference>
          <MigrationIDParty/>
          <MigrationID/>
        </MigrationReference>
      </MigrationReferences>
      <Rule15A-6/>
      <HedgingParty>
        <HedgingPartyOccurrence/>
      </HedgingParty>
      <DeterminingParty>
        <DeterminingPartyOccurrence/>
      </DeterminingParty>
      <CalculationAgent>
        <CalculationAgentOccurrence/>
      </CalculationAgent>
      <IndependentAmount2>
        <Payer>
          <xsl:variable name="payer" select="string(fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:collateral/fpml:independentAmount/fpml:payerPartyReference/@href)"/>
          <xsl:choose>
            <xsl:when test="$payer='partyA'">A</xsl:when>
            <xsl:when test="$payer='partyB'">B</xsl:when>
          </xsl:choose>
        </Payer>
        <Currency>
          <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:collateral/fpml:independentAmount/fpml:paymentDetail/fpml:paymentAmount/fpml:currency"/>
        </Currency>
        <Amount>
          <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:collateral/fpml:independentAmount/fpml:paymentDetail/fpml:paymentAmount/fpml:amount"/>
        </Amount>
        <PercentagePaymentRule>
          <PaymentPercent>
            <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:collateral/fpml:independentAmount/fpml:paymentDetail/fpml:paymentRule/fpml:paymentPercent"/>
          </PaymentPercent>
          <NotionalAmountReference>
            <!-- Not currently needed, because when the collateral (independent amount) is passed as a percentage, it is assumed to be always a percentage of the Notional. -->
            <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:collateral/fpml:independentAmount/fpml:paymentDetail/fpml:paymentRule/fpml:notionalAmountReference/@href"/>
          </NotionalAmountReference>
        </PercentagePaymentRule>
        <Date>
          <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:collateral/fpml:independentAmount/fpml:paymentDetail/fpml:adjustablePaymentDate/fpml:unadjustedDate"/>
        </Date>
        <Convention>
          <xsl:value-of select="substring(fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:collateral/fpml:independentAmount/fpml:paymentDetail/fpml:adjustablePaymentDate/fpml:dateAdjustments/fpml:businessDayConvention,1,4)"/>
        </Convention>
        <Holidays>
          <xsl:apply-templates select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:collateral/fpml:independentAmount/fpml:paymentDetail/fpml:adjustablePaymentDate/fpml:dateAdjustments/fpml:businessCenters"/>
        </Holidays>
      </IndependentAmount2>
      <NotionalFutureValue/>
      <NotionalSchedule/>
      <SendForPublishing/>
      <SubscriberId/>
      <ModifiedEquityDelivery/>
      <SettledEntityMatrixSource/>
      <SettledEntityMatrixDate/>
      <AdditionalTerms/>
      <NovationInitiatedBy/>
      <ReportingData>
        <PriorUSI>
          <xsl:value-of select="fpml:swLongFormTrade/fpml:novation/fpml:oldTransactionReference/fpml:partyTradeIdentifier/fpml:tradeId[@tradeIdScheme='DTCCTradeId']"/>
        </PriorUSI>
        <UPI>
          <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:swProductId[starts-with(@productIdScheme,'http://www.markitserv.com/2012/credit-product-id')]"/>
        </UPI>
      </ReportingData>
      <!-- Start DF Fields -->
      <!-- New call-template (template is in included .xsl) -->
      <xsl:call-template name="outputCommonReportingFields">
            <xsl:with-param name="reportingData" select="$reportingData"/>
      </xsl:call-template>
      <!-- End DF Fields -->
  <!-- Mid Market Price Fields -->
      <!-- if the mid market price has no children then we are blanking it all -->
      <xsl:for-each select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swBusinessConductDetails/fpml:swMidMarketPrice">
        <xsl:choose>
          <xsl:when test="fpml:swUnit | fpml:swAmount | fpml:swCurrency">
            <!-- Got children - use values. -->
            <NovationFeeMidMarketPriceType>
              <xsl:value-of select="fpml:swUnit"/>
            </NovationFeeMidMarketPriceType>
            <NovationFeeMidMarketPriceValue>
              <xsl:value-of select="fpml:swAmount"/>
            </NovationFeeMidMarketPriceValue>
            <xsl:choose>
              <xsl:when test="fpml:swUnit='Price'">
                <NovationFeeMidMarketPriceCurrency>
                  <xsl:value-of select="fpml:swCurrency"/>
                </NovationFeeMidMarketPriceCurrency>
              </xsl:when>
              <xsl:otherwise>
                <NovationFeeIntentToBlankMidMarketCurrency>true</NovationFeeIntentToBlankMidMarketCurrency>
              </xsl:otherwise>
            </xsl:choose>
          </xsl:when>
          <xsl:otherwise>
            <NovationFeeIntentToBlankMidMarketPrice>true</NovationFeeIntentToBlankMidMarketPrice>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:for-each>
      <!-- mid market -->
      <!-- End Mid Market Price Fields -->
      <!-- Novation Fee MMP -->
      <!-- mid market -->
      <!-- End Mid Market Price Fields -->
     <!--- GENERIC PRODUCTS -->
      <DFEmbeddedOptionType/>
      <GenProdPrimaryAssetClass/>
      <GenProdSecondaryAssetClass/>
      <ProductId/>
      <OptionDirectionA/>
      <OptionPremium/>
      <OptionPremiumCurrency/>
      <OptionStrike/>
      <OptionStrikeType/>
      <FirstExerciseDate/>
      <FloatingDayCountConvention/>
      <DayCountConvention/>
      <GenProdUnderlyer>
          <UnderlyerType/>
          <UnderlyerDescription/>
          <UnderlyerDirectionA/>
          <UnderlyerFixedRate/>
          <UnderlyerIDCode/>
          <UnderlyerIDType/>
          <UnderlyerReferenceCurrency/>
          <UnderlyerFXCurrency/>
      </GenProdUnderlyer>
      <GenProdNotional>
          <NotionalCurrency/>
          <NotionalUnit/>
          <Notional/>
      </GenProdNotional>
      <ResetFrequency/>
      <DayCountFraction>
	<Schema/>
	<Fraction/>
      </DayCountFraction>
      <!--- END GENERIC PRODUCTS -->
  
  </SWDMLTrade>
  </xsl:template>
  <xsl:template match="fpml:documentation">
    <xsl:for-each select="fpml:contractualDefinitions">
      <xsl:apply-templates select="."/>
      <xsl:if test="../fpml:contractualDefinitions[last()]!=.">; </xsl:if>
    </xsl:for-each>
  </xsl:template>
  <xsl:template match="fpml:swIndividualTradeSummary">
    <NCIndivTradeSummary>
      <NCIndivNCMId/>
      <NCIndivMWId/>
      <NCIndivORFundId/>
      <NCIndivORFund/>
      <NCIndivRPFundId/>
      <NCIndivRPFund/>
      <NCIndivEEFundId/>
      <NCIndivEEFund/>
      <NCIndivNotionalAmount/>
      <NCIndivNotionalCurrency/>
      <NCIndivFeeAmount/>
      <NCIndivFeeCurrency/>
      <NCIndivStatus/>
    </NCIndivTradeSummary>
  </xsl:template>
  <xsl:template name="formatDate"><xsl:param name="date"/><xsl:variable name="month" select="string(substring($date,6,2))"/><xsl:value-of select="substring($date,9,2)"/>-<xsl:choose><xsl:when test="$month='01'">Jan</xsl:when><xsl:when test="$month='02'">Feb</xsl:when><xsl:when test="$month='03'">Mar</xsl:when><xsl:when test="$month='04'">Apr</xsl:when><xsl:when test="$month='05'">May</xsl:when><xsl:when test="$month='06'">Jun</xsl:when><xsl:when test="$month='07'">Jul</xsl:when><xsl:when test="$month='08'">Aug</xsl:when><xsl:when test="$month='09'">Sep</xsl:when><xsl:when test="$month='10'">Oct</xsl:when><xsl:when test="$month='11'">Nov</xsl:when><xsl:when test="$month='12'">Dec</xsl:when><xsl:otherwise>???</xsl:otherwise></xsl:choose>-<xsl:value-of select="substring($date,1,4)"/></xsl:template>
  <xsl:template match="fpml:swPrivateTradeId">
    <InternalTradeId>
      <xsl:variable name="value" select="string(.)"/>
      <xsl:value-of select="$value"/>
    </InternalTradeId>
  </xsl:template>
  <xsl:template match="fpml:swSalesCredit">
    <SalesCredit>
      <xsl:variable name="amount" select="string(.)"/>
      <xsl:value-of select="$amount"/>
    </SalesCredit>
  </xsl:template>
  <xsl:template match="fpml:swAdditionalField">
    <AdditionalField>
      <xsl:variable name="name" select="string(@fieldName)"/>
      <xsl:variable name="sequence" select="string(@sequence)"/>
      <xsl:variable name="value" select="string(.)"/>
      <Name>
        <xsl:value-of select="$name"/>
      </Name>
      <Sequence>
        <xsl:value-of select="$sequence"/>
      </Sequence>
      <Value>
        <xsl:value-of select="$value"/>
      </Value>
    </AdditionalField>
  </xsl:template>
  <xsl:template match="fpml:businessCenters">
    <xsl:for-each select="fpml:businessCenter">
      <xsl:value-of select="."/>
      <xsl:if test="../fpml:businessCenter[last()]!=.">; </xsl:if>
    </xsl:for-each>
  </xsl:template>
</xsl:stylesheet>
