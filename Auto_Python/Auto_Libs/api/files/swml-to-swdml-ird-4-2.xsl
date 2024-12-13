<?xml version="1.0"?>
<xsl:stylesheet xmlns="http://www.fpml.org/2005/FpML-4-2" xmlns:dsig="http://www.w3.org/2000/09/xmldsig#" xmlns:xsl="http://www.w3.org/1999/XSL/Transform" xmlns:fpml="http://www.fpml.org/2005/FpML-4-2" exclude-result-prefixes="fpml" version="1.0">
	<xsl:output method="xml" encoding="iso-8859-1"/>
	<xsl:template match="fpml:SWML">
		<xsl:variable name="originator-href">
			<xsl:value-of select="fpml:swHeader/fpml:swOriginatorPartyReference/@href"/>
		</xsl:variable>
		<xsl:variable name="swdml-version">4-2</xsl:variable>
		<SWDML version="{$swdml-version}" xmlns="http://www.fpml.org/2005/FpML-4-2" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.fpml.org/2005/FpML-4-2 swdml-ird-main-4-2.xsd">
			<swLongFormTrade>
				<swOriginatorPartyReference href="{$originator-href}"/>
				<xsl:apply-templates select="fpml:swGiveUp"/>
				<xsl:apply-templates select="fpml:novation"/>
				<xsl:apply-templates select="fpml:swAllocations"/>
				<xsl:apply-templates select="fpml:swStructuredTradeDetails"/>
			</swLongFormTrade>
			<xsl:apply-templates select="fpml:swStructuredTradeDetails/fpml:swTradeEventReportingDetails"/>
		</SWDML>
	</xsl:template>
	<xsl:template match="fpml:swAllocations">
		<swAllocations>
			<xsl:apply-templates select="fpml:swAllocation"/>
		</swAllocations>
	</xsl:template>
	<xsl:template match="fpml:swAllocation">
		<swAllocation>
			<xsl:copy-of select="./@directionReversed"/>
			<xsl:copy-of select="fpml:tradeId"/>
			<xsl:copy-of select="fpml:swStreamReference"/>
			<xsl:copy-of select="fpml:payerPartyReference"/>
			<xsl:copy-of select="fpml:receiverPartyReference"/>
			<xsl:copy-of select="fpml:buyerPartyReference"/>
			<xsl:copy-of select="fpml:sellerPartyReference"/>
			<xsl:copy-of select="fpml:allocatedNotional"/>
			<!-- do not copy swAllocatedNotionalFutureValue -->
			<xsl:copy-of select="fpml:swAllocatedNumberOfOptions"/>
			<xsl:copy-of select="fpml:swAllocatedVegaNotional"/>
			<xsl:copy-of select="fpml:swAllocatedVarianceAmount"/>
			<xsl:copy-of select="fpml:swFixedAmount"/>
			<xsl:copy-of select="fpml:swIAExpected"/>
			<xsl:copy-of select="fpml:independentAmount"/>
			<xsl:copy-of select="fpml:additionalPayment"/>
			<xsl:copy-of select="fpml:swPrivateTradeId"/>
			<xsl:copy-of select="fpml:swSalesCredit"/>
			<xsl:copy-of select="fpml:swAdditionalField"/>
			<!--do not copy swPartiesEligible-->
			<xsl:copy-of select="fpml:swClearingBroker"/>
			<xsl:copy-of select="fpml:swNettingString"/>
			<xsl:copy-of select="fpml:swAllocationReportingDetails"/>
		</swAllocation>
	</xsl:template>
	<xsl:template match="fpml:swGiveUp">
		<swGiveUp>
			<xsl:copy-of select="fpml:swEligiblePrimeBrokerTrade"/>
			<xsl:apply-templates select="fpml:swCustomerTransaction"/>
			<xsl:apply-templates select="fpml:swInterDealerTransaction"/>
			<xsl:apply-templates select="fpml:swExecutingDealerCustomerTransaction"/>
		</swGiveUp>
	</xsl:template>
	<xsl:template match="fpml:swCustomerTransaction">
		<swCustomerTransaction>
			<xsl:copy-of select="fpml:swCustomer"/>
			<xsl:copy-of select="fpml:swPrimeBroker"/>
			<!-- Don't copy swEarlyTerminationProvision -->
		</swCustomerTransaction>
	</xsl:template>
	<xsl:template match="fpml:swInterDealerTransaction">
		<swInterDealerTransaction>
			<xsl:copy-of select="fpml:swExecutingDealer"/>
			<xsl:copy-of select="fpml:swPrimeBroker"/>
			<!-- Don't copy swEarlyTerminationProvision -->
		</swInterDealerTransaction>
	</xsl:template>
	<xsl:template match="fpml:swExecutingDealerCustomerTransaction">
		<swExecutingDealerCustomerTransaction>
			<xsl:copy-of select="fpml:swExecutingDealer"/>
		</swExecutingDealerCustomerTransaction>
	</xsl:template>
	<xsl:template match="fpml:novation">
		<novation>
			<!-- Don't copy oldTransactionReference -->
			<!-- Don't copy newTransactionReference -->
			<xsl:copy-of select="fpml:eventId"/>
			<xsl:copy-of select="fpml:transferor"/>
			<xsl:copy-of select="fpml:transferee"/>
			<xsl:copy-of select="fpml:remainingParty"/>
			<xsl:copy-of select="fpml:otherRemainingParty"/>
			<xsl:copy-of select="fpml:novationDate"/>
			<xsl:copy-of select="fpml:novationTradeDate"/>
			<xsl:copy-of select="fpml:novatedAmount"/>
			<xsl:copy-of select="fpml:swNovatedAmount"/>
			<xsl:copy-of select="fpml:novatedAmount/currency"/>
			<xsl:copy-of select="fpml:swNovatedAmount/currency"/>
			<xsl:copy-of select="fpml:swNovatedFV"/>
			<xsl:copy-of select="fpml:fullFirstCalculationPeriod"/>
			<!-- Don't copy firstPeriodStartDate -->
			<xsl:copy-of select="fpml:nonReliance"/>
			<xsl:copy-of select="fpml:swPreserveEarlyTerminationProvision"/>
			<xsl:copy-of select="fpml:swCopyPremiumToNewTrade"/>
			<xsl:copy-of select="fpml:swBilateralClearingHouse"/>
			<xsl:copy-of select="fpml:payment"/>
			<xsl:copy-of select="fpml:swBusinessConductDetails"/>
		</novation>
	</xsl:template>
	<xsl:template match="fpml:swStructuredTradeDetails">
		<swStructuredTradeDetails>
			<xsl:copy-of select="fpml:swProductType"/>
			<xsl:copy-of select="fpml:swParticipantSupplement"/>
			<xsl:copy-of select="fpml:FpML"/>
			<xsl:copy-of select="fpml:swOfflineTrade"/>
			<xsl:apply-templates select="fpml:swExtendedTradeDetails"/>
            <xsl:apply-templates select="fpml:swBusinessConductDetails"/>
		</swStructuredTradeDetails>
	</xsl:template>
	<xsl:template match="fpml:swExtendedTradeDetails">
		<swExtendedTradeDetails>
			<swTradeHeader>
				<xsl:copy-of select="fpml:swTradeHeader/fpml:swManualConfirmationRequired"/>
				<xsl:copy-of select="fpml:swTradeHeader/fpml:swNovationExecution"/>
				<xsl:copy-of select="fpml:swTradeHeader/fpml:swClearingNotRequired"/>
				<xsl:copy-of select="fpml:swTradeHeader/fpml:swStandardSettlementInstructions"/>
				<xsl:copy-of select="fpml:swTradeHeader/fpml:swInteroperable"/>
				<xsl:copy-of select="fpml:swTradeHeader/fpml:swExternalInteropabilityId"/>
				<xsl:copy-of select="fpml:swTradeHeader/fpml:swInteropNettingString"/>
				<xsl:copy-of select="fpml:swTradeHeader/fpml:swNormalised"/>
				<xsl:copy-of select="fpml:swTradeHeader/fpml:swAutoSendForClearing"/>
				<xsl:copy-of select="fpml:swTradeHeader/fpml:swCBClearedTimestamp"/>
				<xsl:copy-of select="fpml:swTradeHeader/fpml:swCBTradeType"/>
				<xsl:copy-of select="fpml:swTradeHeader/fpml:swMandatoryClearing"/>
				<!-- Don't copy swObligationToClear -->
				<xsl:copy-of select="fpml:swTradeHeader/fpml:swClientClearing"/>
				<xsl:copy-of select="fpml:swTradeHeader/fpml:swClearingHouse"/>
				<xsl:copy-of select="fpml:swTradeHeader/fpml:swClearingOutsideMW"/>
				<xsl:copy-of select="fpml:swTradeHeader/fpml:swClearingOutsideMWStatus"/>
				<xsl:copy-of select="fpml:swTradeHeader/fpml:swClearingBroker"/>
				<xsl:copy-of select="fpml:swTradeHeader/fpml:swPartyClearingBroker"/>
				<xsl:copy-of select="fpml:swTradeHeader/fpml:swExecutingBroker"/>
				<xsl:copy-of select="fpml:swTradeHeader/fpml:swClearingClient"/>
				<xsl:copy-of select="fpml:swTradeHeader/fpml:swClientFund"/>
				<xsl:copy-of select="fpml:swTradeHeader/fpml:swPartyNettingString"/>
				<xsl:copy-of select="fpml:swTradeHeader/fpml:swDataMigrationId"/>
				<xsl:copy-of select="fpml:swTradeHeader/fpml:swClearedPhysicalSettlement"/>
				<xsl:copy-of select="fpml:swTradeHeader/fpml:swClearingTakeup"/>
				<xsl:copy-of select="fpml:swTradeHeader/fpml:swBackLoadingFlag"/>
			</swTradeHeader>
			<xsl:variable name="allPaymentDateIds">
				<xsl:for-each select="//fpml:paymentDates/@id">
					<xsl:value-of select="."/>
				</xsl:for-each>
			</xsl:variable>
			<xsl:if test="(contains($allPaymentDateIds,'Short') or contains($allPaymentDateIds,'Long'))">
				<xsl:variable name="stub-position">
					<xsl:choose>
						<xsl:when test="//fpml:paymentDates/fpml:firstPaymentDate">Start</xsl:when>
						<xsl:otherwise>End</xsl:otherwise>
					</xsl:choose>
				</xsl:variable>
				<xsl:choose>
					<xsl:when test="//fpml:firstRegularPeriodStartDate and //fpml:lastRegularPeriodEndDate">
						<xsl:variable name="fixedStubLengths">
							<xsl:if test="(contains(//fpml:swapStream[@id='fixedLeg']/fpml:paymentDates/@id,'Long') or contains(//fpml:swapStream[@id='fixedLeg']/fpml:paymentDates/@id,'Short'))">
								<xsl:value-of select="substring-after(//fpml:swapStream[@id='fixedLeg']/fpml:paymentDates/@id,'fixedLeg')"/>
							</xsl:if>
						</xsl:variable>
						<xsl:variable name="floatStubLengths">
							<xsl:if test="(contains(//fpml:swapStream[@id='floatingLeg']/fpml:paymentDates/@id,'Long') or contains( //fpml:swapStream[@id='floatingLeg']/fpml:paymentDates/@id,'Short'))">
								<xsl:value-of select="substring-after(//fpml:swapStream[@id='floatingLeg']/fpml:paymentDates/@id,'floatingLeg')"/>
							</xsl:if>
						</xsl:variable>
						<swStub>
							<swStubPosition>Start</swStubPosition>
							<xsl:if test="(contains(//fpml:swapStream[@id='fixedLeg']/fpml:paymentDates/@id,'Long') or contains(//fpml:swapStream[@id='fixedLeg']/fpml:paymentDates/@id,'Short'))">
								<swStubLength href="fixedLeg">
									<xsl:choose>
										<xsl:when test="contains($fixedStubLengths,'_')">
											<xsl:value-of select="substring-before($fixedStubLengths,'_')"/>
										</xsl:when>
										<xsl:otherwise><xsl:value-of select="$fixedStubLengths"/></xsl:otherwise>
									</xsl:choose>
								</swStubLength>
							</xsl:if>
							<swStubLength href="floatingLeg">
								<xsl:choose>
									<xsl:when test="contains($floatStubLengths,'_')">
										<xsl:value-of select="substring-before($floatStubLengths,'_')"/>
									</xsl:when>
									<xsl:otherwise><xsl:value-of select="$floatStubLengths"/></xsl:otherwise>
								</xsl:choose>
							</swStubLength>
						</swStub>
						<swStub>
							<swStubPosition>End</swStubPosition>
							<xsl:if test="(contains(//fpml:swapStream[@id='fixedLeg']/fpml:paymentDates/@id,'Long') or contains(//fpml:swapStream[@id='fixedLeg']/fpml:paymentDates/@id,'Short'))">
								<swStubLength href="fixedLeg">
									<xsl:choose>
										<xsl:when test="contains($fixedStubLengths,'_')">
											<xsl:value-of select="substring-after($fixedStubLengths,'_')"/>
										</xsl:when>
										<xsl:otherwise><xsl:value-of select="$fixedStubLengths"/></xsl:otherwise>
									</xsl:choose>
								</swStubLength>
							</xsl:if>
							<swStubLength href="floatingLeg">
								<xsl:choose>
									<xsl:when test="contains($floatStubLengths,'_')">
										<xsl:value-of select="substring-after($floatStubLengths,'_')"/>
									</xsl:when>
									<xsl:otherwise><xsl:value-of select="$floatStubLengths"/></xsl:otherwise>
								</xsl:choose>
							</swStubLength>
						</swStub>
					</xsl:when>
					<xsl:otherwise>
						<swStub>
							<swStubPosition>
								<xsl:value-of select="$stub-position"/>
							</swStubPosition>
							<xsl:if test="(contains(//fpml:swapStream[@id='fixedLeg']/fpml:paymentDates/@id,'Long') or contains(//fpml:swapStream[@id='fixedLeg']/fpml:paymentDates/@id,'Short'))">
								<swStubLength href="fixedLeg">
									<xsl:value-of select="substring-after(//fpml:swapStream[@id='fixedLeg']/fpml:paymentDates/@id,'fixedLeg')"/>
								</swStubLength>
							</xsl:if>
							<xsl:if test="(contains( (//fpml:swapStream|//fpml:capFloorStream)[@id='floatingLeg']/fpml:paymentDates/@id,'Long') or contains( (//fpml:swapStream|//fpml:capFloorStream)[@id='floatingLeg']/fpml:paymentDates/@id,'Short'))">
								<swStubLength href="floatingLeg">
									<xsl:value-of select="substring-after((//fpml:swapStream|//fpml:capFloorStream)[@id='floatingLeg']/fpml:paymentDates/@id,'floatingLeg')"/>
								</swStubLength>
							</xsl:if>
							<xsl:if test="(contains(//fpml:swapStream[@id='floatingLeg2']/fpml:paymentDates/@id,'Long') or contains(//fpml:swapStream[@id='floatingLeg2']/fpml:paymentDates/@id,'Short'))">
								<swStubLength href="floatingLeg2">
									<xsl:value-of select="substring-after(//fpml:swapStream[@id='floatingLeg2']/fpml:paymentDates/@id,'floatingLeg2')"/>
								</swStubLength>
							</xsl:if>
						</swStub>
					</xsl:otherwise>
				</xsl:choose>
			</xsl:if>
			<xsl:copy-of select="fpml:swEarlyTerminationProvision"/>
			<xsl:copy-of select="fpml:swAssociatedBonds"/>
			<xsl:copy-of select="fpml:additionalPayment"/>
			<xsl:copy-of select="fpml:swExitReason"/>
			<xsl:copy-of select="fpml:swAmendmentType"/>
			<xsl:copy-of select="fpml:swCancellationType"/>
			<xsl:copy-of select="fpml:swSettlementProvision"/>
			<xsl:copy-of select="fpml:swInflationSwapDetails"/>
			<xsl:copy-of select="fpml:swFutureValue"/>
			<xsl:copy-of select="fpml:swModificationTradeDate"/>
			<xsl:copy-of select="fpml:swModificationEffectiveDate"/>
			<xsl:copy-of select="fpml:swOutsideNovation"/>
			<xsl:copy-of select="fpml:swFxCutoffTime"/>
			<xsl:copy-of select="fpml:swCrossCurrencyMethod"/>
			<xsl:copy-of select="fpml:swCollateralizedCashPrice"/>
		</swExtendedTradeDetails>
	</xsl:template>
	<xsl:template match="fpml:swTradeEventReportingDetails">
		<swTradeEventReportingDetails>
			<!--    <xsl:copy-of select="fpml:swTradeInformation"/> -->
			<xsl:apply-templates select="fpml:swReportingRegimeInformation"/>
			<!-- Credit only
    <xsl:copy-of select="fpml:swPriceNotation"/>
    <xsl:copy-of select="fpml:swAdditionalPriceNotation"/>
	-->
			<!-- equities, gt only 
    <xsl:apply-templates select="fpml:swReportableProduct"/>
-->
			<!--Populate Novation fee elements if present-->
			<xsl:if test="fpml:swNovationFeeTradeReportingDetails">
				<swNovationFeeTradeReportingDetails>
					<xsl:apply-templates select="fpml:swNovationFeeTradeReportingDetails/fpml:swReportingRegimeInformation"/>
				</swNovationFeeTradeReportingDetails>
			</xsl:if>
		</swTradeEventReportingDetails>
	</xsl:template>
	<xsl:template match="fpml:swReportingRegimeInformation">
		<swReportingRegimeInformation>
			<xsl:copy-of select="fpml:swJurisdiction"/>
			<!-- equities, gt only -->
			<!--
    <xsl:copy-of select="fpml:swSupervisoryBodyCategory"/>
-->
			<xsl:copy-of select="fpml:swUniqueTransactionId"/>
			<xsl:copy-of select="fpml:swObligatoryReporting"/>
			<xsl:copy-of select="fpml:swReportingCounterpartyReference"/>
			<xsl:copy-of select="fpml:swReportTo[not(fpml:swPartyReference/@href='broker')]"/>
			<xsl:copy-of select="fpml:swMandatoryClearingIndicator"/>
		</swReportingRegimeInformation>
	</xsl:template>
    <!-- MWDEV-39995 Remove ASIC and MAS blocks from SWDML -->
    <xsl:template match="fpml:swReportingRegimeInformation[fpml:swJurisdiction = 'MAS' or fpml:swJurisdiction = 'ASIC']"/> 
	<!-- equities, gt only
<xsl:template match="fpml:swReportableProduct">
  <swReportableProduct>
    <xsl:copy-of select="fpml:swSecondaryAssetClass"/>
  </swReportableProduct>
</xsl:template>
-->
	<xsl:template match="@*|node()">
		<xsl:copy>
			<xsl:apply-templates select="@*|node()"/>
		</xsl:copy>
	</xsl:template>
</xsl:stylesheet>
