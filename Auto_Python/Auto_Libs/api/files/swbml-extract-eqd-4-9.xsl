<?xml version="1.0"?>
<xsl:stylesheet xmlns:xsl="http://www.w3.org/1999/XSL/Transform" xmlns:fpml="http://www.fpml.org/2010/FpML-4-9" xmlns:common="http://exslt.org/common" exclude-result-prefixes="fpml common" version="1.0">
	<xsl:import href="swbml-extract-reporting.xsl"/>
	<!-- import new shared reporting stylesheet -->
	<xsl:output method="xml"/>
	<!-- Supports SWBML 4-9 (Equity Options, Variance Swaps, Dividend Swaps and Dispersion Variance Swaps) only -->
	<xsl:variable name="SWBML" select="//fpml:SWBML"/>
	<xsl:variable name="swbHeader" select="$SWBML/fpml:swbHeader"/>
	<!-- partyA is set equal to the buyerPartyReference or fixed rate payer-->
	<xsl:variable name="partyA">
		<xsl:choose>
			<!-- Equity Option -->
			<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:buyerPartyReference">
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:buyerPartyReference/@href"/>
			</xsl:when>
			<!-- Variance Swap -->
			<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:buyerPartyReference">
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:buyerPartyReference/@href"/>
			</xsl:when>
			<!-- Dividend Swap -->
			<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:dividendSwapTransactionSupplement/fpml:dividendLeg/fpml:receiverPartyReference">
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:dividendSwapTransactionSupplement/fpml:dividendLeg/fpml:receiverPartyReference/@href"/>
			</xsl:when>
			<!-- Dispersion Variance Swap -->
			<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:varianceSwapTransactionSupplement/fpml:varianceLeg/fpml:legIdentifier/fpml:legId='0'">
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:varianceSwapTransactionSupplement/fpml:varianceLeg/fpml:receiverPartyReference/@href"/>
			</xsl:when>
			<xsl:when test="boolean($swbHeader/fpml:swbRecipient[1]/fpml:partyReference/@href)">
				<xsl:value-of select="$swbHeader/fpml:swbRecipient[1]/fpml:partyReference/@href"/>
			</xsl:when>
			<xsl:otherwise>partyA</xsl:otherwise>
		</xsl:choose>
	</xsl:variable>
	<!-- partyB is set equal to the sellerPartyReference or floating rate payer-->
	<xsl:variable name="partyB">
		<xsl:choose>
			<!-- Equity Option -->
			<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:sellerPartyReference">
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:sellerPartyReference/@href"/>
			</xsl:when>
			<!-- Variance Swap -->
			<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:sellerPartyReference">
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:sellerPartyReference/@href"/>
			</xsl:when>
			<!-- Dividend Swap -->
			<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:dividendSwapTransactionSupplement/fpml:dividendLeg/fpml:payerPartyReference">
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:dividendSwapTransactionSupplement/fpml:dividendLeg/fpml:payerPartyReference/@href"/>
			</xsl:when>
			<!-- Dispersion Variance Swap -->
			<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:varianceSwapTransactionSupplement/fpml:varianceLeg/fpml:legIdentifier/fpml:legId='0'">
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:varianceSwapTransactionSupplement/fpml:varianceLeg/fpml:payerPartyReference/@href"/>
			</xsl:when>
			<xsl:when test="boolean($swbHeader/fpml:swbRecipient[2]/fpml:partyReference/@href)">
				<xsl:value-of select="$swbHeader/fpml:swbRecipient[2]/fpml:partyReference/@href"/>
			</xsl:when>
			<xsl:otherwise>partyB</xsl:otherwise>
		</xsl:choose>
	</xsl:variable>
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
		<xsl:apply-templates select="/fpml:SWBML/fpml:swbTradeEventReportingDetails/node()" mode="mapReportingData"/>
	</xsl:variable>
	<xsl:variable name="brokerPrivateData.rtf">
		<xsl:choose>
			<xsl:when test="/fpml:SWBML/fpml:swbPrivatePartyTradeEventReportingDetails[fpml:swbPartyReference/@href='broker']">
				<xsl:apply-templates select="/fpml:SWBML/fpml:swbPrivatePartyTradeEventReportingDetails[fpml:swbPartyReference/@href='broker']/node()" mode="mapReportingData"/>
			</xsl:when>
			<xsl:otherwise>
				<xsl:apply-templates select="/fpml:SWBML/fpml:swbPrivatePartyTradeEventReportingDetails/node()" mode="mapReportingData"/>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="partyAPrivateData.rtf">
		<xsl:choose>
			<xsl:when test="/fpml:SWBML/fpml:swbPrivatePartyTradeEventReportingDetails[fpml:swbPartyReference/@href=$partyA]">
				<xsl:apply-templates select="/fpml:SWBML/fpml:swbPrivatePartyTradeEventReportingDetails[fpml:swbPartyReference/@href=$partyA]/node()" mode="mapReportingData"/>
			</xsl:when>
			<xsl:otherwise>
				<xsl:apply-templates select="/fpml:SWBML/fpml:swbPrivatePartyTradeEventReportingDetails/node()" mode="mapReportingData"/>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="partyBPrivateData.rtf">
		<xsl:choose>
			<xsl:when test="/fpml:SWBML/fpml:swbPrivatePartyTradeEventReportingDetails[fpml:swbPartyReference/@href=$partyB]">
				<xsl:apply-templates select="/fpml:SWBML/fpml:swbPrivatePartyTradeEventReportingDetails[fpml:swbPartyReference/@href=$partyB]/node()" mode="mapReportingData"/>
			</xsl:when>
			<xsl:otherwise>
				<xsl:apply-templates select="/fpml:SWBML/fpml:swbPrivatePartyTradeEventReportingDetails/node()" mode="mapReportingData"/>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="partyIdentifiers.rtf">
		<xsl:apply-templates select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/node()" mode="mapReportingData"/>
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
		<xsl:attribute name="{local-name()}"><xsl:value-of select="."/></xsl:attribute>
	</xsl:template>
	<xsl:template match="/">
		<xsl:apply-templates select="fpml:SWBML" mode="get-reporting-data"/>
	</xsl:template>
	<!-- this match is used by xsltproc and Xalan -->
	<xsl:template match="/fpml:SWBML[function-available('common:node-set')]" mode="get-reporting-data">
		<xsl:apply-templates select=".">
			<xsl:with-param name="reportingData" select="common:node-set($reportingData.rtf)"/>
			<xsl:with-param name="brokerPrivateData" select="common:node-set($brokerPrivateData.rtf)"/>
			<xsl:with-param name="partyAPrivateData" select="common:node-set($partyAPrivateData.rtf)"/>
			<xsl:with-param name="partyBPrivateData" select="common:node-set($partyBPrivateData.rtf)"/>
		</xsl:apply-templates>
	</xsl:template>
	<!-- this match is used by xmlspy -->
	<xsl:template match="/fpml:SWBML[not(function-available('common:node-set'))]" mode="get-reporting-data">
		<xsl:apply-templates select=".">
			<xsl:with-param name="reportingData" select="$reportingData.rtf"/>
			<xsl:with-param name="brokerPrivateData" select="$brokerPrivateData.rtf"/>
			<xsl:with-param name="partyAPrivateData" select="$partyAPrivateData.rtf"/>
			<xsl:with-param name="partyBPrivateData" select="$partyBPrivateData.rtf"/>
		</xsl:apply-templates>
	</xsl:template>
	<xsl:variable name="docsType" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:brokerConfirmation/fpml:brokerConfirmationType)"/>
	<xsl:template match="fpml:SWBML">
		<xsl:param name="reportingData"/>
		<xsl:param name="brokerPrivateData"/>
		<xsl:param name="partyAPrivateData"/>
		<xsl:param name="partyBPrivateData"/>
		<Trade version="4-9">
			<SWBMLVersion>
				<xsl:value-of select="@version"/>
			</SWBMLVersion>
			<xsl:variable name="productType" select="string(fpml:swbStructuredTradeDetails/fpml:swbProductType)"/>
			<xsl:variable name="universalType">
				<xsl:choose>
					<xsl:when test="($productType= 'Equity Share Option Universal' or $productType= 'Equity Index Option Universal')">Equity Option Universal</xsl:when>
					<xsl:otherwise>Non Universal</xsl:otherwise>
				</xsl:choose>
			</xsl:variable>
			<BrokerSubmitted>true</BrokerSubmitted>
			<BrokerTradeId>
				<xsl:value-of select="fpml:swbHeader/fpml:swbBrokerTradeId"/>
			</BrokerTradeId>
			<TotalLegs>
				<xsl:value-of select="fpml:swbHeader/fpml:swbTotalLegs"/>
			</TotalLegs>
			<BrokerLegId>
				<xsl:value-of select="fpml:swbHeader/fpml:swbBrokerLegId"/>
			</BrokerLegId>
			<StrategyType>
				<xsl:value-of select="fpml:swbHeader/fpml:swbStrategyType"/>
			</StrategyType>
			<StrategyComment>
				<xsl:value-of select="fpml:swbHeader/fpml:swbStrategyComment"/>
			</StrategyComment>
			<BrokerTradeVersionId>
				<xsl:value-of select="fpml:swbHeader/fpml:swbBrokerTradeVersionId"/>
			</BrokerTradeVersionId>
			<LinkedTradeId/>
			<TradeSource>
				<xsl:choose>
					<xsl:when test="fpml:swbHeader/fpml:swbTradeSource">
						<xsl:value-of select="fpml:swbHeader/fpml:swbTradeSource"/>
					</xsl:when>
					<xsl:otherwise>Voice</xsl:otherwise>
				</xsl:choose>
			</TradeSource>
			<MessageText>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbMessageText"/>
			</MessageText>
			<!-- Tags for Broker Allocation API development (Equities). Added by James-->
			<AllocatedTrade>
				<xsl:value-of select="string(boolean(/fpml:SWBML/fpml:swbAllocations))"/>
			</AllocatedTrade>
			<!-- Calls Allocations Templates if it is an Allocated Block Trade-->
			<xsl:if test="/fpml:SWBML/fpml:swbAllocations">
				<xsl:call-template name="fpml:swbAllocations"/>
			</xsl:if>
			<!-- Calls Allocations Templates if it is an Allocated Block Trade-->
			<EmptyBlockTrade>
				<xsl:value-of select="string(boolean(/fpml:SWBML/fpml:swbBlockTrade))"/>
			</EmptyBlockTrade>
			<!-- End of Equities Broker API tags - James -->
			<PrimeBrokerTrade/>
			<ReversePrimeBrokerLegalEntities/>
			<xsl:apply-templates select="fpml:swbHeader/fpml:swbRecipient"/>
			<xsl:variable name="partyAnode" select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=$partyA]"/>
			<PartyAId id="{$partyA}">
				<xsl:value-of select="$partyAnode/fpml:partyId"/>
			</PartyAId>
			<PartyAName>
				<xsl:value-of select="$partyAnode/fpml:partyName"/>
			</PartyAName>
			<xsl:variable name="partyBnode" select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=$partyB]"/>
			<PartyBId id="{$partyB}">
				<xsl:value-of select="$partyBnode/fpml:partyId"/>
			</PartyBId>
			<PartyBName>
				<xsl:value-of select="$partyBnode/fpml:partyName"/>
			</PartyBName>
			<PartyCId/>
			<PartyCName/>
			<PartyDId>
				<xsl:choose>
					<xsl:when test="/fpml:SWBML/fpml:swbGiveUp">
						<xsl:attribute name="id"><xsl:value-of select="$partyD"/></xsl:attribute>
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=$partyD]/fpml:partyId"/>
					</xsl:when>
					<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbPartyClearingBroker">
						<xsl:attribute name="id"><xsl:value-of select="$partyD"/></xsl:attribute>
						<xsl:for-each select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbPartyClearingBroker">
							<xsl:if test="fpml:partyReference/@href= /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbClearingClient/@href">
								<xsl:value-of select="fpml:swbClearingBroker/fpml:partyId"/>
							</xsl:if>
						</xsl:for-each>
					</xsl:when>
				</xsl:choose>
			</PartyDId>
			<PartyDName>
				<xsl:choose>
					<xsl:when test="/fpml:SWBML/fpml:swbGiveUp">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=$partyD]/fpml:partyName"/>
					</xsl:when>
					<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbPartyClearingBroker">
						<xsl:for-each select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbPartyClearingBroker">
							<xsl:if test="fpml:partyReference/@href= /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbClearingClient/@href">
								<xsl:value-of select="fpml:swbClearingBroker/fpml:partyName"/>
							</xsl:if>
						</xsl:for-each>
					</xsl:when>
				</xsl:choose>
			</PartyDName>
			<PartyGId/>
			<PartyGName/>
			<NominalTerm/>
			<!-- partyA variable is explicitly set equal to the buyer or fixed rate payer DO NOT REMOVE AS USED FOR PARTY LOGIC IN API FOR ALL PRODUCTS-->
			<FixedRatePayer>A</FixedRatePayer>
			<FloatingRatePayer/>
			<OptionBuyer>
				<xsl:choose>
					<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:buyerPartyReference/@href='partyA'">A</xsl:when>
					<xsl:otherwise>B</xsl:otherwise>
				</xsl:choose>
			</OptionBuyer>
			<TradeDate>
				<xsl:call-template name="formatDate">
					<xsl:with-param name="date" select="string(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:tradeHeader/fpml:tradeDate)"/>
				</xsl:call-template>
			</TradeDate>
			<StartDate/>
			<EndDate/>
			<FixedPaymentFreq/>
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
			<FixedRate/>
			<initialPoints/>
			<quotationStyle/>
			<RecoveryRate/>
			<FixedSettlement/>
			<Strike>
				<xsl:if test="$productType='Equity Share Option' or $productType='Equity Index Option'">
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:strike/fpml:strikePrice"/>
				</xsl:if>
			</Strike>
			<StrikePercentage>
				<xsl:if test="$productType='Equity Share Option' or $productType='Equity Index Option'">
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:strike/fpml:strikePercentage"/>
				</xsl:if>
			</StrikePercentage>
			<StrikeDate>
				<xsl:if test="$productType='Equity Share Option' or $productType='Equity Index Option'">
					<xsl:call-template name="formatDate">
						<xsl:with-param name="date" select="string(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:strike/fpml:strikeDeterminationDate/fpml:adjustableDate/fpml:unadjustedDate)"/>
					</xsl:call-template>
				</xsl:if>
			</StrikeDate>
			<Currency>
				<xsl:choose>
					<xsl:when test="$productType='Equity Share Option' or $productType='Equity Index Option'">
						<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:strike/fpml:currency"/>
					</xsl:when>
					<xsl:when test="$productType='Share Variance Swap' or $productType='Index Variance Swap'">
						<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:strike/fpml:currency"/>
						<!-- For now, no ccy to be submitted - the ccy of the underlying will be defaulted in. This will need to be revised if quanto var swaps come in -->
					</xsl:when>
				</xsl:choose>
			</Currency>
			<Currency_2/>
			<Notional/>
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
			<LinearInterpolation/>
			<NoStubLinearInterpolation/>
			<NoStubLinearInterpolation2/>
			<IndexTenor2/>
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
			<NoBreak/>
			<HasBreak/>
			<BreakType/>
			<BreakFirstDate/>
			<BreakFrequency/>
			<ExchangeUnderlying/>
			<SpreadCurrency/>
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
			<NoBackStubLinearInterpolation/>
			<FirstFixedRegPdStartDate/>
			<FirstFloatRegPdStartDate/>
			<LastFixedRegPdEndDate/>
			<LastFloatRegPdEndDate/>
			<MasterAgreement/>
			<ProductType>
				<xsl:choose>
					<xsl:when test="$productType='Index Variance Swap'">Equity Index Variance Swap</xsl:when>
					<xsl:when test="$productType='Share Variance Swap'">Equity Share Variance Swap</xsl:when>
					<xsl:when test="$productType='Index Dividend Swap'">Equity Index Dividend Swap</xsl:when>
					<xsl:when test="$productType='Share Dividend Swap'">Equity Share Dividend Swap</xsl:when>
					<xsl:when test="$productType='Dispersion Variance Swap'">Equity Dispersion Variance Swap</xsl:when>
					<xsl:otherwise>
						<xsl:value-of select="$productType"/>
					</xsl:otherwise>
				</xsl:choose>
			</ProductType>
			<OptionType>
				<xsl:if test="$productType='Equity Share Option' or $productType='Equity Index Option'">
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:optionType"/>
				</xsl:if>
			</OptionType>
			<OptionExpirationDate>
				<xsl:if test="$productType='Equity Share Option' or $productType='Equity Index Option'">
					<xsl:call-template name="formatDate">
						<xsl:with-param name="date">
							<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:equityExercise/fpml:equityAmericanExercise/fpml:expirationDate/fpml:adjustableDate/fpml:unadjustedDate"/>
							<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:equityExercise/fpml:equityEuropeanExercise/fpml:expirationDate/fpml:adjustableDate/fpml:unadjustedDate"/>
						</xsl:with-param>
					</xsl:call-template>
				</xsl:if>
			</OptionExpirationDate>
			<OptionHolidayCentres/>
			<OptionEarliestTime/>
			<OptionExpiryTime>
				<xsl:if test="$productType='Equity Share Option' or $productType='Equity Index Option'">
					<xsl:choose>
						<xsl:when test="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:equityExercise//fpml:equityExpirationTimeType = 'AsSpecifiedInMasterConfirmation' ">Per Master Confirm</xsl:when>
						<xsl:when test="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:equityExercise//fpml:equityExpirationTimeType = 'SpecificTime' ">Specific Time</xsl:when>
						<xsl:otherwise>
							<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:equityExercise//fpml:equityExpirationTimeType"/>
						</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</OptionExpiryTime>
			<OptionSpecificExpiryTime>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:equityExercise//fpml:equityExpirationTime/fpml:hourMinuteTime"/>
			</OptionSpecificExpiryTime>
			<OptionLocation/>
			<OptionAutomaticExercise/>
			<OptionThreshold/>
			<ManualExercise/>
			<OptionWrittenExerciseConf/>
			<OptionSettlement>
				<xsl:if test="$productType='Equity Share Option' or $productType='Equity Index Option'">
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:equityExercise/fpml:settlementType"/>
				</xsl:if>
			</OptionSettlement>
			<OptionCashSettlementMethod/>
			<OptionCashSettlementQuotationRate/>
			<OptionCashSettlementRateSource/>
			<OptionCashSettlementReferenceBanks/>
			<ClearedPhysicalSettlement/>
			<Premium>
				<Currency>
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:equityPremium/fpml:paymentAmount/fpml:currency"/>
				</Currency>
				<Amount>
					<xsl:if test="$productType='Equity Share Option' or $productType='Equity Index Option'">
						<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:equityPremium/fpml:paymentAmount/fpml:amount"/>
					</xsl:if>
				</Amount>
				<Date>
					<xsl:if test="$productType='Equity Share Option' or $productType='Equity Index Option'">
						<xsl:call-template name="formatDate">
							<xsl:with-param name="date" select="string(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:equityPremium/fpml:paymentDate/fpml:unadjustedDate)"/>
						</xsl:call-template>
					</xsl:if>
				</Date>
			</Premium>
			<PremiumHolidayCentres/>
			<DocsType>
				<xsl:if test="$productType='Equity Share Option' or $productType='Equity Index Option' or $productType='Equity Share Option Strategy' or $productType='Equity Index Option Strategy'">
					<xsl:choose>
						<xsl:when test="$docsType='2004EquityEuropeanInterdealer'">European Master</xsl:when>
						<xsl:when test="$docsType='ISDA2007EquityEuropean'">European Master</xsl:when>
						<xsl:when test="$docsType='EquityOptionEuropePrivate'">European Master</xsl:when>
						<xsl:when test="$docsType='Equity Options (Europe)'">European Master</xsl:when>
						<xsl:when test="$docsType='ISDA2005EquityJapaneseInterdealer'">Japanese Master</xsl:when>
						<xsl:when test="$docsType='ISDA2008EquityJapanese'">Japanese Master</xsl:when>
						<xsl:when test="$docsType='Equity Options (Japan)'">Japanese Master</xsl:when>
						<xsl:when test="$docsType='ISDA2005EquityAsiaExcludingJapanInterdealer'">AEJ Master</xsl:when>
						<xsl:when test="$docsType='ISDA2008EquityAsiaExcludingJapan'">AEJ Master</xsl:when>
						<xsl:when test="$docsType='Equity Options (AEJ)'">AEJ Master</xsl:when>
						<xsl:when test="$docsType='EquityOptionAEJPrivate'">AEJ Master</xsl:when>
						<xsl:when test="$docsType='ISDA2004EquityAmericasInterdealer'">Americas Master</xsl:when>
						<xsl:when test="$docsType='ISDA2008EquityAmericas'">Americas Master</xsl:when>
						<xsl:when test="$docsType='ISDA2009EquityAmericas'">Americas Master</xsl:when>
						<xsl:when test="$docsType='EquityOptionAmericasPrivate'">Americas Master</xsl:when>
						<xsl:when test="$docsType='Equity Options (Americas)'">Americas Master</xsl:when>
						<xsl:when test="$docsType='ISDA2010EquityEMEAInterdealer'">EMEA Master</xsl:when>
						<xsl:when test="$docsType='EquityOptionEMEAPrivate'">EMEA Master</xsl:when>
					</xsl:choose>
				</xsl:if>
				<xsl:if test="$productType='Share Dividend Swap' or $productType='Index Dividend Swap'">
					<xsl:choose>
						<xsl:when test="$docsType='2006DividendSwapEuropeanInterdealer' ">European Master</xsl:when>
						<xsl:when test="$docsType='DividendSwapAmericasPrivate' ">Americas Master</xsl:when>
						<xsl:when test="$docsType='ISDA2008DividendSwapJapan' ">Japanese Master</xsl:when>
						<xsl:when test="$docsType='ISDA2008DividendSwapJapaneseRev1' ">Japanese Master</xsl:when>
					</xsl:choose>
				</xsl:if>
				<xsl:if test="$productType='Dispersion Variance Swap'">
					<xsl:if test="$docsType='ISDA2007DispersionVarianceSwapEuropean'">European Master</xsl:if>
				</xsl:if>
				<xsl:if test="$productType='Share Variance Swap' or $productType='Index Variance Swap'">
					<xsl:variable name="docsType" select="string(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:brokerConfirmation/fpml:brokerConfirmationType)"/>
					<xsl:choose>
						<xsl:when test="$docsType='2005VarianceSwapEuropeanInterdealer'">European Master</xsl:when>
						<xsl:when test="$docsType='ISDA2006VarianceSwapJapaneseInterdealer'">Japanese Master</xsl:when>
						<xsl:when test="$docsType='ISDA2004EquityAmericasInterdealer'">Americas Master</xsl:when>
						<xsl:when test="$docsType='ISDA2008EquityAmericas'">Americas Master</xsl:when>
						<xsl:when test="$docsType='ISDA2007VarianceSwapAsiaExcludingJapan'">AEJ Master</xsl:when>
					</xsl:choose>
				</xsl:if>
			</DocsType>
			<DocsSubType>
				<xsl:if test="$productType='Equity Share Option' or $productType='Equity Index Option' or $productType='Equity Share Option Strategy' or $productType='Equity Index Option Strategy'">
					<xsl:choose>
						<xsl:when test="$docsType='2004EquityEuropeanInterdealer'">2004 Interdealer</xsl:when>
						<xsl:when test="$docsType='ISDA2007EquityEuropean'">2007 ISDA</xsl:when>
						<xsl:when test="$docsType='EquityOptionEuropePrivate'">Private</xsl:when>
						<xsl:when test="$docsType='ISDA2005EquityJapaneseInterdealer'">2005 ISDA</xsl:when>
						<xsl:when test="$docsType='ISDA2008EquityJapanese'">2008 ISDA</xsl:when>
						<xsl:when test="$docsType='ISDA2005EquityAsiaExcludingJapanInterdealer'">2006 ISDA</xsl:when>
						<xsl:when test="$docsType='ISDA2008EquityAsiaExcludingJapan'">2008 ISDA</xsl:when>
						<xsl:when test="$docsType='EquityOptionAEJPrivate'">Private</xsl:when>
						<xsl:when test="$docsType='ISDA2004EquityAmericasInterdealer'">2004 Interdealer</xsl:when>
						<xsl:when test="$docsType='ISDA2008EquityAmericas'">2008 ISDA</xsl:when>
						<xsl:when test="$docsType='ISDA2009EquityAmericas'">2009 ISDA</xsl:when>
						<xsl:when test="$docsType='EquityOptionAmericasPrivate'">Private</xsl:when>
						<xsl:when test="$docsType='ISDA2010EquityEMEAInterdealer'">2010 ISDA</xsl:when>
						<xsl:when test="$docsType='EquityOptionEMEAPrivate'">Private</xsl:when>
					</xsl:choose>
				</xsl:if>
				<xsl:if test="$productType='Share Variance Swap' or $productType='Index Variance Swap'">
					<xsl:choose>
						<xsl:when test="$docsType='2005VarianceSwapEuropeanInterdealer'">2005 Interdealer</xsl:when>
						<xsl:when test="$docsType='ISDA2007VarianceSwapEuropean'">2007 ISDA</xsl:when>
						<xsl:when test="$docsType='ISDA2006VarianceSwapJapaneseInterdealer'">2006 ISDA</xsl:when>
						<xsl:when test="$docsType='ISDA2004EquityAmericasInterdealer'">2004 Interdealer</xsl:when>
						<xsl:when test="$docsType='ISDA2008EquityAmericas'">2008 ISDA</xsl:when>
						<xsl:when test="$docsType='ISDA2007VarianceSwapAmericas'">2007 ISDA</xsl:when>
						<xsl:when test="$docsType='ISDA2007VarianceSwapAsiaExcludingJapan'">2007 ISDA</xsl:when>
					</xsl:choose>
				</xsl:if>
				<xsl:if test="$productType='Equity Share Swap' or $productType='Equity Index Swap'">
					<xsl:if test="$docsType='ISDA2007EquityFinanceSwapEuropean'">2007 ISDA</xsl:if>
				</xsl:if>
				<xsl:if test="$productType='Share Dividend Swap' or $productType='Index Dividend Swap'">
					<xsl:choose>
						<xsl:when test="$docsType='2006DividendSwapEuropeanInterdealer' ">2006 Interdealer</xsl:when>
						<xsl:when test="$docsType='DividendSwapAmericasPrivate' ">Private</xsl:when>
						<xsl:when test="$docsType='ISDA2008DividendSwapJapan' ">2008 ISDA</xsl:when>
						<xsl:when test="$docsType='ISDA2008DividendSwapJapaneseRev1' ">2008 ISDA (Rev 1)</xsl:when>
					</xsl:choose>
				</xsl:if>
				<xsl:if test="$productType='Dispersion Variance Swap'">
					<xsl:if test="$docsType='ISDA2007DispersionVarianceSwapEuropean'">2007 ISDA</xsl:if>
				</xsl:if>
			</DocsSubType>
			<OptionsComponentSecurityIndexAnnex>
				<xsl:value-of select="//fpml:equityOptionTransactionSupplement/fpml:componentSecurityIndexAnnexFallback"/>
			</OptionsComponentSecurityIndexAnnex>
			<OptionHedgingDisruption>
				<xsl:value-of select="//fpml:equityOptionTransactionSupplement/fpml:extraordinaryEvents/fpml:additionalDisruptionEvents/fpml:hedgingDisruption"/>
			</OptionHedgingDisruption>
			<OptionLossOfStockBorrow>
				<xsl:value-of select="//fpml:equityOptionTransactionSupplement/fpml:extraordinaryEvents/fpml:additionalDisruptionEvents/fpml:lossOfStockBorrow"/>
			</OptionLossOfStockBorrow>
			<OptionMaximumStockLoanRate>
				<xsl:value-of select="//fpml:equityOptionTransactionSupplement/fpml:extraordinaryEvents/fpml:additionalDisruptionEvents/fpml:maximumStockLoanRate"/>
			</OptionMaximumStockLoanRate>
			<OptionIncreasedCostOfStockBorrow>
				<xsl:value-of select="//fpml:equityOptionTransactionSupplement/fpml:extraordinaryEvents/fpml:additionalDisruptionEvents/fpml:increasedCostOfStockBorrow"/>
			</OptionIncreasedCostOfStockBorrow>
			<OptionInitialStockLoanRate>
				<xsl:value-of select="//fpml:equityOptionTransactionSupplement/fpml:extraordinaryEvents/fpml:additionalDisruptionEvents/fpml:initialStockLoanRate"/>
			</OptionInitialStockLoanRate>
			<OptionIncreasedCostOfHedging>
				<xsl:value-of select="//fpml:equityOptionTransactionSupplement/fpml:extraordinaryEvents/fpml:additionalDisruptionEvents/fpml:increasedCostOfHedging"/>
			</OptionIncreasedCostOfHedging>
			<OptionForeignOwnershipEvent>
				<xsl:value-of select="//fpml:equityOptionTransactionSupplement/fpml:extraordinaryEvents/fpml:additionalDisruptionEvents/fpml:foreignOwnershipEvent"/>
			</OptionForeignOwnershipEvent>
			<OptionEntitlement>
				<xsl:if test="$productType='Equity Share Option' or $productType='Equity Share Option Strategy' or $universalType = 'Equity Option Universal'">
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:optionEntitlement"/>
				</xsl:if>
			</OptionEntitlement>
			<ContractualDefinitions/>
			<RestructuringCreditEvent/>
			<CalculationAgentCity/>
			<RefEntName/>
			<RefEntStdId/>
			<REROPairStdId/>
			<RefOblRERole/>
			<RefOblSecurityIdType/>
			<RefOblSecurityId/>
			<BloombergID/>
			<RefOblMaturity/>
			<RefOblCoupon/>
			<RefOblPrimaryObligor/>
			<BorrowerNames/>
			<FacilityType/>
			<CreditAgreementDate/>
			<IsSecuredList/>
			<DesignatedPriority/>
			<OptionalEarlyTermination/>
			<ReferencePrice/>
			<ReferencePolicy/>
			<PaymentDelay/>
			<StepUpProvision/>
			<WACCapInterestProvision/>
			<InterestShortfallCapIndicator/>
			<InterestShortfallCompounding/>
			<InterestShortfallCapBasis/>
			<InterestShortfallRateSource/>
			<MortgagePaymentFrequency/>
			<MortgageFinalMaturity/>
			<MortgageOriginalAmount/>
			<MortgageInitialFactor/>
			<MortgageSector/>
			<IndexName/>
			<IndexId/>
			<IndexSeries/>
			<IndexVersion/>
			<IndexAnnexDate/>
			<IndexTradedRate/>
			<UpfrontFee/>
			<UpfrontFeeAmount/>
			<UpfrontFeeDate/>
			<UpfrontFeePayer/>
			<AttachmentPoint/>
			<ExhaustionPoint/>
			<!--FIELDS NEWLY INTRODUCED FOR EQUITIES ARE HERE. NOTE: SOME RE-USED FOR VARIANCE SWAPS AND DIVIDEND SWAPS-->
			<!-- Main Tab -->
			<EquityRic>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:underlyer/fpml:singleUnderlyer//fpml:instrumentId"/>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:varianceLeg/fpml:underlyer/fpml:singleUnderlyer//fpml:instrumentId"/>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:dividendSwapTransactionSupplement/fpml:dividendLeg/fpml:underlyer/fpml:singleUnderlyer//fpml:instrumentId"/>
			</EquityRic>
			<OptionQuantity>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:numberOfOptions"/>
			</OptionQuantity>
			<OptionExpiryMonth/>
			<OptionExpiryYear/>
			<Price>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:equityPremium/fpml:pricePerOption/fpml:amount"/>
			</Price>
			<OptionStyle>
				<xsl:if test="$productType='Equity Share Option' or $productType='Equity Index Option'">
					<xsl:choose>
						<xsl:when test="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:equityExercise/fpml:equityAmericanExercise">American</xsl:when>
						<xsl:otherwise>European</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</OptionStyle>
			<ExchangeLookAlike>
				<xsl:if test="$productType='Equity Share Option'">
					<xsl:value-of select="string(boolean(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:exchangeLookAlike='true'))"/>
				</xsl:if>
				<xsl:if test="$productType='Equity Index Option' and ($docsType='ISDA2010EquityEMEAInterdealer' or $docsType='EquityOptionEMEAPrivate' or $docsType='ISDA2008EquityAmericas' or $docsType='ISDA2009EquityAmericas' or $docsType='EquityOptionAmericasPrivate')">
					<xsl:value-of select="string(boolean(/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:exchangeTradedContractNearest='true'))"/>
				</xsl:if>
			</ExchangeLookAlike>
			<AdjustmentMethod>
				<xsl:variable name="adjustmentMethod" select="string(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:methodOfAdjustment)"/>
				<xsl:choose>
					<xsl:when test="$adjustmentMethod='CalculationAgent'">CAA</xsl:when>
					<xsl:when test="$adjustmentMethod='OptionsExchange'">OEA</xsl:when>
					<xsl:otherwise/>
				</xsl:choose>
			</AdjustmentMethod>
			<RelatedExchange>
				<xsl:if test="$productType='Equity Share Option' or $productType='Equity Index Option'">
					<xsl:choose>
						<xsl:when test="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:underlyer/fpml:singleUnderlyer//fpml:relatedExchangeId">
							<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:underlyer/fpml:singleUnderlyer//fpml:relatedExchangeId"/>
						</xsl:when>
						<xsl:otherwise/>
					</xsl:choose>
				</xsl:if>
				<xsl:if test="$productType='Share Variance Swap' or $productType='Index Variance Swap'">
					<xsl:choose>
						<xsl:when test="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:varianceLeg/fpml:underlyer/fpml:singleUnderlyer//fpml:relatedExchangeId">
							<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:varianceLeg/fpml:underlyer/fpml:singleUnderlyer//fpml:relatedExchangeId"/>
						</xsl:when>
						<xsl:otherwise/>
					</xsl:choose>
				</xsl:if>
				<xsl:if test="$productType='Share Dividend Swap' or $productType='Index Dividend Swap'">
					<xsl:choose>
						<xsl:when test="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:dividendSwapTransactionSupplement/fpml:dividendLeg/fpml:underlyer/fpml:singleUnderlyer//fpml:relatedExchangeId">
							<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:dividendSwapTransactionSupplement/fpml:dividendLeg/fpml:underlyer/fpml:singleUnderlyer//fpml:relatedExchangeId"/>
						</xsl:when>
						<xsl:otherwise/>
					</xsl:choose>
				</xsl:if>
				<xsl:if test="$productType='Dispersion Variance Swap'">
					<xsl:choose>
						<xsl:when test="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:varianceSwapTransactionSupplement/fpml:varianceLeg/fpml:underlyer/fpml:singleUnderlyer//fpml:relatedExchangeId">
							<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:varianceSwapTransactionSupplement/fpml:varianceLeg/fpml:underlyer/fpml:singleUnderlyer//fpml:relatedExchangeId"/>
						</xsl:when>
						<xsl:otherwise/>
					</xsl:choose>
				</xsl:if>
			</RelatedExchange>
			<MasterConfirmationDate>
				<!--to be populated via lookup -->
			</MasterConfirmationDate>
			<Multiplier>
				<xsl:if test="$productType ='Equity Index Option' or $productType='Equity Index Option Strategy'">
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:multiplier"/>
				</xsl:if>
			</Multiplier>
			<!-- Settlement Tab -->
			<SettlementCurrency>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:equityExercise/fpml:settlementCurrency"/>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:dividendSwapTransactionSupplement/fpml:dividendLeg/fpml:settlementCurrency"/>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:varianceLeg/fpml:equityAmount/fpml:paymentCurrency/fpml:currency"/>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:varianceSwapTransactionSupplement/fpml:varianceLeg/fpml:settlementCurrency"/>
			</SettlementCurrency>
			<SettlementCurrency_2/>
			<SettlementDateOffset>
				<xsl:if test="$productType='Equity Share Option' or $productType='Equity Index Option'">
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:equityExercise/fpml:settlementDate/fpml:relativeDate/fpml:periodMultiplier"/>
				</xsl:if>
				<xsl:if test="$productType='Share Variance Swap' or $productType='Index Variance Swap'">
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:varianceLeg/fpml:equityAmount/fpml:cashSettlementPaymentDate/fpml:relativeDate/fpml:periodMultiplier"/>
				</xsl:if>
				<xsl:if test="$productType='Share Dividend Swap' or $productType='Index Dividend Swap'">
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:dividendSwapTransactionSupplement/fpml:dividendLeg//fpml:paymentDate/fpml:relativeDate/fpml:periodMultiplier"/>
				</xsl:if>
			</SettlementDateOffset>
			<SettlementType>
				<xsl:if test="$productType='Equity Share Option' or $productType='Equity Index Option'">
					<xsl:choose>
						<xsl:when test="not(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:fxFeature)">Vanilla</xsl:when>
						<xsl:when test="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:fxFeature/fpml:composite">Composite</xsl:when>
						<xsl:when test="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:fxFeature/fpml:crossCurrency">Cross-Currency</xsl:when>
						<xsl:when test="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:fxFeature/fpml:quanto">Quanto</xsl:when>
					</xsl:choose>
				</xsl:if>
			</SettlementType>
			<FxDeterminationMethod>
				<xsl:value-of select="//fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEquityOptionDetails/fpml:swbFxDeterminationMethod"/>
				<xsl:value-of select="//fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbVarianceSwapDetails/fpml:swbFxDeterminationMethod"/>
			</FxDeterminationMethod>
			<ReferencePriceSource>
				<xsl:if test="$productType='Equity Share Option' or $productType='Equity Index Option' or $productType = 'Share Variance Swap' or $productType = 'Index Variance Swap'">
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:fxFeature//fpml:fxSpotRateSource/fpml:primaryRateSource/fpml:rateSource"/>
				</xsl:if>
			</ReferencePriceSource>
			<ReferencePricePage>
				<xsl:if test="$productType='Equity Share Option' or $productType='Equity Index Option' or $productType = 'Share Variance Swap' or $productType = 'Index Variance Swap'">
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:fxFeature//fpml:fxSpotRateSource/fpml:primaryRateSource/fpml:rateSourcePage"/>
				</xsl:if>
			</ReferencePricePage>
			<ReferencePriceTime>
				<xsl:if test="($productType='Equity Share Option' or $productType='Equity Index Option' or $productType = 'Share Variance Swap' or $productType = 'Index Variance Swap') and fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:fxFeature//fpml:fxSpotRateSource/fpml:fixingTime">
					<xsl:call-template name="formatTime">
						<xsl:with-param name="time" select="string(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:fxFeature//fpml:fxSpotRateSource/fpml:fixingTime/fpml:hourMinuteTime)"/>
					</xsl:call-template>
				</xsl:if>
			</ReferencePriceTime>
			<ReferencePriceCity>
				<xsl:if test="$productType='Equity Share Option' or $productType='Equity Index Option' or $productType = 'Share Variance Swap' or $productType = 'Index Variance Swap'">
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:fxFeature//fpml:fxSpotRateSource/fpml:fixingTime/fpml:businessCenter"/>
				</xsl:if>
			</ReferencePriceCity>
			<ReferenceCurrency>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:fxFeature/fpml:referenceCurrency"/>
			</ReferenceCurrency>
			<ReferenceCurrency_2/>
			<!--Delta Cross -->
			<DcRequired>
				<xsl:if test="$productType='Equity Share Option' or $productType='Equity Index Option'">
					<xsl:value-of select="string(boolean(fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbDeltaCross))"/>
				</xsl:if>
			</DcRequired>
			<!-- This element displays the party (A or B) that is the delta cross buyer -->
			<DcEventTypeA>
				<xsl:if test="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbDeltaCross">
					<xsl:variable name="buyer" select="string(fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbDeltaCross/fpml:buyerPartyReference/@href)"/>
					<xsl:choose>
						<xsl:when test="$buyer=$partyA">A</xsl:when>
						<xsl:otherwise>B</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</DcEventTypeA>
			<DcRic>
				<xsl:if test="$productType='Equity Share Option' or $productType='Equity Index Option'">
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbDeltaCross//fpml:instrumentId"/>
				</xsl:if>
			</DcRic>
			<DcDescription>
				<xsl:if test="$productType='Equity Index Option'">
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbDeltaCross/fpml:future/fpml:description"/>
				</xsl:if>
			</DcDescription>
			<DcExpiryMonth>
				<xsl:if test="$productType='Equity Index Option'">
					<!-- maturity only applicable for futures -->
					<xsl:value-of select="substring(fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbDeltaCross/fpml:future/fpml:maturity,6,2)"/>
				</xsl:if>
			</DcExpiryMonth>
			<DcExpiryYear>
				<xsl:if test="$productType='Equity Index Option'">
					<!-- maturity only applicable for futures -->
					<xsl:value-of select="substring(fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbDeltaCross/fpml:future/fpml:maturity,1,4)"/>
				</xsl:if>
			</DcExpiryYear>
			<DcQuantity>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbDeltaCross/fpml:swbQuantity"/>
			</DcQuantity>
			<DcPrice>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbDeltaCross/fpml:swbPrice/fpml:amount"/>
			</DcPrice>
			<DcCurrency>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbDeltaCross/fpml:swbPrice/fpml:currency"/>
			</DcCurrency>
			<DcDelta>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbDeltaCross/fpml:swbDelta"/>
			</DcDelta>
			<DcExpiryDate>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbDeltaCross/fpml:future/fpml:maturity"/>
			</DcExpiryDate>
			<DcFuturesCode>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbDeltaCross/fpml:future/fpml:instrumentId"/>
			</DcFuturesCode>
			<DcOffshoreCross>
				<xsl:if test="$productType='Equity Share Option' or $productType='Equity Index Option'">
					<xsl:value-of select="string(boolean(fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbDeltaCross/fpml:swbOffshoreCross))"/>
				</xsl:if>
			</DcOffshoreCross>
			<DcOffshoreCrossLocation>
				<xsl:if test="$productType='Equity Share Option' or $productType='Equity Index Option'">
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbDeltaCross/fpml:swbOffshoreCross/fpml:swbOffshoreCrossLocation"/>
				</xsl:if>
			</DcOffshoreCrossLocation>
			<DcExchangeID>
				<xsl:if test="$productType='Equity Share Option'">
					<xsl:choose>
						<xsl:when test="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbDeltaCross/fpml:swbCrossExchangeId">
							<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbDeltaCross/fpml:swbCrossExchangeId"/>
						</xsl:when>
						<xsl:otherwise/>
					</xsl:choose>
				</xsl:if>
			</DcExchangeID>
			<DcDeltaOptionQuantity>
				<xsl:if test="$productType='Equity Share Option' or $productType='Equity Index Option'">
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbDeltaCross/fpml:swbDeltaOptionQuantity"/>
				</xsl:if>
			</DcDeltaOptionQuantity>
			<!-- FIELDS INTRODUCED FOR US EQUITY OPTION AVERAGING INPUT ARE HERE -->
			<AveragingInOut>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:feature/fpml:asian/fpml:averagingInOut"/>
			</AveragingInOut>
			<AveragingDateTimes>
				<xsl:for-each select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:feature/fpml:asian/fpml:averagingPeriodOut/fpml:averagingDateTimes/fpml:dateTime">
					<AveragingDate>
						<xsl:call-template name="formatDate">
							<xsl:with-param name="date" select="string(.)"/>
						</xsl:call-template>
					</AveragingDate>
				</xsl:for-each>
			</AveragingDateTimes>
			<MarketDisruption>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:feature/fpml:asian/fpml:averagingPeriodOut/fpml:marketDisruption"/>
			</MarketDisruption>
			<AveragingFrequency>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEquityOptionDetails/fpml:swbAveragingDates/fpml:swbAveragingFrequency"/>
			</AveragingFrequency>
			<AveragingStartDate>
				<xsl:call-template name="formatDate">
					<xsl:with-param name="date" select="string(fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEquityOptionDetails/fpml:swbAveragingDates/fpml:swbAveragingStart)"/>
				</xsl:call-template>
			</AveragingStartDate>
			<AveragingEndDate>
				<xsl:call-template name="formatDate">
					<xsl:with-param name="date" select="string(fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEquityOptionDetails/fpml:swbAveragingDates/fpml:swbAveragingEnd)"/>
				</xsl:call-template>
			</AveragingEndDate>
			<!-- FIELDS INTRODUCED FOR EQUITY OPTION PERCENTAGE INPUT ARE HERE -->
			<ReferenceFXRate>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEquityOptionDetails/fpml:swbReferenceFXRate"/>
			</ReferenceFXRate>
			<HedgeLevel>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEquityOptionDetails/fpml:swbEquityOptionPercentInput/fpml:swbHedgeLevel"/>
			</HedgeLevel>
			<Basis>
				<xsl:if test="$productType='Equity Index Option'">
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEquityOptionDetails/fpml:swbEquityOptionPercentInput/fpml:swbBasis"/>
				</xsl:if>
			</Basis>
			<ImpliedLevel>
				<xsl:if test="$productType='Equity Index Option'">
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEquityOptionDetails/fpml:swbEquityOptionPercentInput/fpml:swbImpliedLevel"/>
				</xsl:if>
			</ImpliedLevel>
			<PremiumPercent>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEquityOptionDetails/fpml:swbEquityOptionPercentInput/fpml:swbPremiumPercentage"/>
			</PremiumPercent>
			<StrikePercent>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEquityOptionDetails/fpml:swbEquityOptionPercentInput/fpml:swbStrikePercentage"/>
			</StrikePercent>
			<BaseNotional>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEquityOptionDetails/fpml:swbEquityOptionPercentInput/fpml:swbNotional/fpml:amount"/>
			</BaseNotional>
			<!-- FIELDS INTRODUCED FOR DIVIDEND SWAPS ARE HERE -->
			<BreakOutTrade>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbDividendSwapDetails/fpml:swbBreakOutTrade"/>
			</BreakOutTrade>
			<SplitCollateral>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbDividendSwapDetails/fpml:swbSplitCollateral"/>
			</SplitCollateral>
			<OpenUnits>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:dividendSwapTransactionSupplement/fpml:dividendLeg/fpml:underlyer/fpml:singleUnderlyer/fpml:openUnits"/>
			</OpenUnits>
			<DeclaredCashDividendPercentage>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:dividendSwapTransactionSupplement/fpml:dividendLeg/fpml:declaredCashDividendPercentage"/>
			</DeclaredCashDividendPercentage>
			<DeclaredCashEquivalentDividendPercentage>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:dividendSwapTransactionSupplement/fpml:dividendLeg/fpml:declaredCashEquivalentDividendPercentage"/>
			</DeclaredCashEquivalentDividendPercentage>
			<DividendPayer>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:dividendSwapTransactionSupplement/fpml:dividendLeg/fpml:payerPartyReference/@href"/>
			</DividendPayer>
			<DividendReceiver>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:dividendSwapTransactionSupplement/fpml:dividendLeg/fpml:receiverPartyReference/@href"/>
			</DividendReceiver>
			<DividendPeriods>
				<xsl:for-each select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:dividendSwapTransactionSupplement/fpml:dividendLeg/fpml:dividendPeriod">
					<DividendPeriod>
						<DividendPeriodId>
							<xsl:for-each select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:dividendSwapTransactionSupplement/fpml:dividendLeg/fpml:dividendPeriod/@id"/>
							<xsl:value-of select="@id"/>
						</DividendPeriodId>
						<UnadjustedStartDate>
							<xsl:for-each select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:dividendSwapTransactionSupplement/fpml:dividendLeg//fpml:unadjustedStartDate"/>
							<xsl:call-template name="formatDate">
								<xsl:with-param name="date" select="string(fpml:unadjustedStartDate)"/>
							</xsl:call-template>
						</UnadjustedStartDate>
						<UnadjustedEndDate>
							<xsl:for-each select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:dividendSwapTransactionSupplement/fpml:dividendLeg//fpml:unadjustedEndDate"/>
							<xsl:call-template name="formatDate">
								<xsl:with-param name="date" select="string(fpml:unadjustedEndDate)"/>
							</xsl:call-template>
						</UnadjustedEndDate>
						<PaymentDateReference>
							<xsl:for-each select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:dividendSwapTransactionSupplement/fpml:dividendLeg/fpml:dividendPeriod/fpml:paymentDate/@id"/>
							<xsl:value-of select="fpml:paymentDate/@id"/>
						</PaymentDateReference>
						<FixedStrike>
							<xsl:for-each select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:dividendSwapTransactionSupplement/fpml:dividendLeg//fpml:fixedStrike"/>
							<xsl:value-of select="fpml:fixedStrike"/>
						</FixedStrike>
						<DividendValuationDateReference>
							<xsl:for-each select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:dividendSwapTransactionSupplement/fpml:dividendLeg/fpml:dividendPeriod/fpml:valuationDate/@id"/>
							<xsl:value-of select="fpml:valuationDate/@id"/>
						</DividendValuationDateReference>
						<DividendValuationDate>
							<xsl:for-each select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:dividendSwapTransactionSupplement/fpml:dividendLeg/fpml:dividendPeriod/fpml:valuationDate/fpml:adjustableDate/fpml:unadjustedDate"/>
							<xsl:call-template name="formatDate">
								<xsl:with-param name="date" select="string(fpml:valuationDate/fpml:adjustableDate/fpml:unadjustedDate)"/>
							</xsl:call-template>
						</DividendValuationDate>
					</DividendPeriod>
				</xsl:for-each>
			</DividendPeriods>
			<SpecialDividends>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:dividendSwapTransactionSupplement/fpml:dividendLeg/fpml:specialDividends"/>
			</SpecialDividends>
			<MaterialDividend>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:dividendSwapTransactionSupplement/fpml:dividendLeg/fpml:materialDividend"/>
			</MaterialDividend>
			<FixedPayer>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:dividendSwapTransactionSupplement/fpml:fixedLeg/fpml:payerPartyReference/@href"/>
			</FixedPayer>
			<FixedReceiver>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:dividendSwapTransactionSupplement/fpml:fixedLeg/fpml:receiverPartyReference/@href"/>
			</FixedReceiver>
			<FixedPeriods>
				<xsl:for-each select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:dividendSwapTransactionSupplement/fpml:fixedLeg/fpml:fixedPayment">
					<FixedPayment>
						<DivSwapFixedAmount>
							<xsl:for-each select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:dividendSwapTransactionSupplement/fpml:fixedLeg/fpml:fixedPayment/fpml:paymentAmount/fpml:amount"/>
							<xsl:value-of select="fpml:paymentAmount/fpml:amount"/>
						</DivSwapFixedAmount>
						<DivSwapFixedDateOffset>
							<xsl:for-each select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:dividendSwapTransactionSupplement/fpml:fixedLeg/fpml:fixedPayment/fpml:paymentDate/fpml:periodMultiplier"/>
							<xsl:value-of select="fpml:paymentDate/fpml:periodMultiplier"/>
						</DivSwapFixedDateOffset>
						<DivSwapFixedDateRelativeTo>
							<xsl:for-each select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:dividendSwapTransactionSupplement/fpml:fixedLeg/fpml:fixedPayment/fpml:paymentDate/fpml:dateRelativeTo/@href"/>
							<xsl:value-of select="fpml:paymentDate/fpml:dateRelativeTo/@href"/>
						</DivSwapFixedDateRelativeTo>
					</FixedPayment>
				</xsl:for-each>
			</FixedPeriods>
			<!-- FIELDS INTRODUCED FOR VARIANCE SWAPS ARE HERE -->
			<!-- Main Tab -->
			<VegaNotional>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:varianceLeg/fpml:equityAmount/fpml:variance/fpml:vegaNotionalAmount"/>
			</VegaNotional>
			<ExpectedN>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:varianceLeg/fpml:equityAmount/fpml:variance/fpml:expectedN"/>
			</ExpectedN>
			<ExpectedNOverride>
				<xsl:if test="$productType='Share Variance Swap' or $productType='Index Variance Swap'">
					<xsl:choose>
						<xsl:when test="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbVarianceSwapDetails/fpml:swbExpectedNOverride">
							<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbVarianceSwapDetails/fpml:swbExpectedNOverride"/>
						</xsl:when>
						<xsl:otherwise>false</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</ExpectedNOverride>
			<VarianceAmount>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:varianceLeg/fpml:equityAmount/fpml:variance/fpml:varianceAmount/fpml:amount"/>
			</VarianceAmount>
			<VarianceStrikePrice>
				<xsl:if test="$productType='Share Variance Swap' or $productType='Index Variance Swap'">
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:varianceLeg/fpml:equityAmount/fpml:variance/fpml:varianceStrikePrice"/>
				</xsl:if>
			</VarianceStrikePrice>
			<VolatilityStrikePrice>
				<xsl:if test="$productType='Share Variance Swap' or $productType='Index Variance Swap'">
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbVarianceSwapDetails/fpml:volatilityStrikePrice"/>
				</xsl:if>
			</VolatilityStrikePrice>
			<VarianceCapIndicator>
				<xsl:if test="$productType='Share Variance Swap' or $productType='Index Variance Swap'">
					<xsl:value-of select="string(boolean(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:varianceLeg/fpml:equityAmount/fpml:variance/fpml:varianceCap='true'))"/>
				</xsl:if>
			</VarianceCapIndicator>
			<VarianceCapFactor>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:varianceLeg/fpml:equityAmount/fpml:variance/fpml:unadjustedVarianceCap"/>
			</VarianceCapFactor>
			<ObservationStartDate>
				<xsl:if test="$productType = 'Share Variance Swap' or $productType='Index Variance Swap'">
					<xsl:call-template name="formatDate">
						<xsl:with-param name="date" select="string(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:varianceLeg/fpml:equityAmount/fpml:observationStartDate/fpml:adjustableDate/fpml:unadjustedDate)"/>
					</xsl:call-template>
				</xsl:if>
			</ObservationStartDate>
			<ValuationDate>
				<xsl:if test="$productType = 'Share Variance Swap' or $productType='Index Variance Swap'">
					<xsl:call-template name="formatDate">
						<xsl:with-param name="date" select="string(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:varianceLeg/fpml:equityValuation/fpml:valuationDate/fpml:adjustableDate/fpml:unadjustedDate)"/>
					</xsl:call-template>
				</xsl:if>
			</ValuationDate>
			<InitialSharePriceOrIndexLevel>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:varianceLeg/fpml:equityAmount/fpml:variance/fpml:initialLevel"/>
			</InitialSharePriceOrIndexLevel>
			<ClosingSharePriceOrClosingIndexLevelIndicator>
				<xsl:if test="$productType='Share Variance Swap' or $productType='Index Variance Swap'">
					<xsl:choose>
						<xsl:when test="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:varianceLeg/fpml:equityAmount/fpml:variance/fpml:closingLevel='true'">Closing</xsl:when>
						<xsl:when test="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:varianceLeg/fpml:equityAmount/fpml:variance/fpml:expiringLevel='true'">Expiring</xsl:when>
						<xsl:otherwise>Specified</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</ClosingSharePriceOrClosingIndexLevelIndicator>
			<FuturesPriceValuation>
				<xsl:choose>
					<xsl:when test="$productType = 'Share Variance Swap' or $productType='Index Variance Swap'">
						<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:varianceLeg/fpml:equityValuation/fpml:futuresPriceValuation"/>
					</xsl:when>
					<xsl:when test="$productType='Equity Index Option' and ($docsType='ISDA2005EquityAsiaExcludingJapanInterdealer' or $docsType= 'EquityOptionAEJPrivate' or $docsType='ISDA2008EquityAsiaExcludingJapan' or $docsType='Equity Options (AEJ)' or $docsType='ISDA2004EquityAmericasInterdealer' or $docsType='ISDA2008EquityAmericas' or $docsType='ISDA2009EquityAmericas' or $docsType='EquityOptionAmericasPrivate' or $docsType='Equity Options (Americas)' or $docsType='ISDA2010EquityEMEAInterdealer' or $docsType='EquityOptionEMEAPrivate' or $docsType='ISDA2005EquityJapaneseInterdealer' or $docsType='2004EquityEuropeanInterdealer' or $docsType='ISDA2007EquityEuropean' or $docsType='EquityOptionEuropePrivate')">
						<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:equityExercise/fpml:equityValuation/fpml:futuresPriceValuation"/>
					</xsl:when>
				</xsl:choose>
			</FuturesPriceValuation>
			<AllDividends>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:varianceLeg/fpml:equityAmount/fpml:allDividends"/>
			</AllDividends>
			<SettlementCurrencyVegaNotional>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbVarianceSwapDetails/fpml:swbSettlementCurrencyVegaNotionalAmount"/>
			</SettlementCurrencyVegaNotional>
			<VegaFxRate>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbVarianceSwapDetails/fpml:swbVegaFxSpotRate"/>
			</VegaFxRate>
			<IndependentAmount>
				<Payer>
					<xsl:variable name="payer">
						<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:collateral/fpml:independentAmount/fpml:payerPartyReference/@href"/>
						<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbIndependentAmountPercentage/fpml:payerPartyReference/@href"/>
					</xsl:variable>
					<xsl:choose>
						<xsl:when test="$payer=$partyA">A</xsl:when>
						<xsl:when test="$payer=$partyB">B</xsl:when>
					</xsl:choose>
				</Payer>
				<Currency>
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:collateral/fpml:independentAmount/fpml:paymentDetail/fpml:paymentAmount/fpml:currency"/>
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbIndependentAmountPercentage/fpml:currency"/>
				</Currency>
				<Amount>
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:collateral/fpml:independentAmount/fpml:paymentDetail/fpml:paymentAmount/fpml:amount"/>
				</Amount>
				<IndependentAmountPercentage>
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbIndependentAmountPercentage/fpml:swIAPercentage"/>
				</IndependentAmountPercentage>
			</IndependentAmount>
			<!-- Brokerage -->
			<xsl:apply-templates select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:otherPartyPayment"/>
			<!-- Non-deliverable IRS/OIS dummy tags -->
			<SettlementRateOption/>
			<SettlementRateOption_2/>
			<FxFixingAdjustableDate/>
			<FxFixingPeriod/>
			<FxFixingDayConvention/>
			<FxFixingCentres/>
			<FxFixingPeriod_2/>
			<FxFixingDayConvention_2/>
			<FxFixingCentres_2/>
			<CalcAgentA/>
			<DefaultSettlementMethod>
				<xsl:if test="$productType='Equity Share Option'">
					<xsl:variable name="settlementType" select="string(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:equityExercise/fpml:settlementType)"/>
					<xsl:if test="$settlementType='Election'">
						<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEquityOptionDetails/fpml:swbDefaultSettlementMethod"/>
					</xsl:if>
				</xsl:if>
			</DefaultSettlementMethod>
			<SettlementPriceDefaultElectionMethod>
				<xsl:if test="$productType='Equity Share Option' or $productType='Equity Share Option Strategy'">
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEquityOptionDetails/fpml:swbSettlementPriceDefaultElection"/>
				</xsl:if>
			</SettlementPriceDefaultElectionMethod>
			<SettlementMethodElectionDate>
				<xsl:if test="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:equityExercise/fpml:settlementMethodElectionDate/fpml:adjustableDate/fpml:unadjustedDate or fpml:swShortFormTrade/fpml:swEquityOptionParameters/fpml:swSettlementMethodElectionDate">
					<xsl:call-template name="formatDate">
						<xsl:with-param name="date" select="string(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:equityExercise/fpml:settlementMethodElectionDate/fpml:adjustableDate/fpml:unadjustedDate )"/>
					</xsl:call-template>
				</xsl:if>
			</SettlementMethodElectionDate>
			<SettlementMethodElectingParty>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:equityExercise/fpml:settlementMethodElectingPartyReference/@href"/>
			</SettlementMethodElectingParty>
			<NotionalFutureValue/>
			<!--DISPERSION TAGS-->
			<!-- FIELDS INTRODUCED FOR DISPERSION VARIANCE SWAPS ARE HERE - JC 03/09 -->
			<!-- FIELDS INTRODUCED FOR DISPERSION VARIANCE SWAPS ARE HERE - JC 03/09 -->
			<DispLegs>
				<xsl:for-each select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:varianceSwapTransactionSupplement/fpml:varianceLeg">
					<DispLeg>
						<DispLegId>
							<xsl:for-each select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:varianceSwapTransactionSupplement/fpml:varianceLeg//legId"/>
							<xsl:value-of select="fpml:legIdentifier/fpml:legId"/>
						</DispLegId>
						<DispLegVersionId>
							<xsl:for-each select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:varianceSwapTransactionSupplement/fpml:varianceLeg//version"/>
							<xsl:value-of select="fpml:legIdentifier/fpml:version"/>
						</DispLegVersionId>
						<DispLegPayer>
							<xsl:for-each select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:varianceSwapTransactionSupplement/fpml:varianceLeg"/>
							<xsl:value-of select="fpml:payerPartyReference/@href"/>
						</DispLegPayer>
						<DispLegReceiver>
							<xsl:for-each select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:varianceSwapTransactionSupplement/fpml:varianceLeg"/>
							<xsl:value-of select="fpml:receiverPartyReference/@href"/>
						</DispLegReceiver>
						<DispEquityRic>
							<xsl:for-each select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:varianceSwapTransactionSupplement/fpml:varianceLeg//fpml:instrumentId"/>
							<xsl:value-of select="fpml:underlyer/fpml:singleUnderlyer//fpml:instrumentId"/>
						</DispEquityRic>
						<DispEquityRelEx>
							<xsl:for-each select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:varianceSwapTransactionSupplement/fpml:varianceLeg//fpml:relatedExchangeId"/>
							<xsl:value-of select="fpml:underlyer/fpml:singleUnderlyer//fpml:relatedExchangeId"/>
						</DispEquityRelEx>
						<DispVegaNotional>
							<xsl:for-each select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:varianceSwapTransactionSupplement/fpml:varianceLeg//fpml:vegaNotionalAmount"/>
							<xsl:value-of select="fpml:amount/fpml:variance/fpml:vegaNotionalAmount"/>
						</DispVegaNotional>
						<DispExpectedN>
							<xsl:for-each select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:varianceSwapTransactionSupplement/fpml:varianceLeg//fpml:expectedN"/>
							<xsl:value-of select="fpml:amount/fpml:variance/fpml:expectedN"/>
						</DispExpectedN>
						<DispSettlementDateOffset>
							<xsl:for-each select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:varianceSwapTransactionSupplement/fpml:varianceLeg//fpml:periodMultiplier"/>
							<xsl:value-of select="fpml:settlementDate/fpml:relativeDate/fpml:periodMultiplier"/>
						</DispSettlementDateOffset>
						<DispVarianceAmount>
							<xsl:for-each select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:varianceSwapTransactionSupplement/fpml:varianceLeg/fpml:amount/fpml:variance/fpml:varianceAmount/fpml:amount"/>
							<xsl:value-of select="fpml:amount/fpml:variance/fpml:varianceAmount/fpml:amount"/>
						</DispVarianceAmount>
						<DispShareVarCurrency>
							<xsl:for-each select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:varianceSwapTransactionSupplement/fpml:varianceLeg/fpml:amount/fpml:variance/fpml:varianceAmount/fpml:currency"/>
							<xsl:value-of select="fpml:amount/fpml:variance/fpml:varianceAmount/fpml:currency"/>
						</DispShareVarCurrency>
						<DispVarianceStrikePrice>
							<xsl:for-each select="//fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:varianceSwapTransactionSupplement/fpml:varianceLeg//fpml:varianceStrikePrice"/>
							<xsl:value-of select="fpml:amount/fpml:variance/fpml:varianceStrikePrice"/>
						</DispVarianceStrikePrice>
						<DispVarianceCapIndicator>
							<xsl:value-of select="string(boolean(fpml:amount/fpml:variance/fpml:varianceCap='true'))"/>
						</DispVarianceCapIndicator>
						<DispVarianceCapFactor>
							<xsl:value-of select="fpml:amount/fpml:variance/fpml:unadjustedVarianceCap"/>
						</DispVarianceCapFactor>
						<DispVegaNotionalAmount>
							<xsl:for-each select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:varianceSwapTransactionSupplement/fpml:varianceLeg//fpml:vegaNotionalAmount"/>
							<xsl:value-of select="fpml:amount/fpml:variance/fpml:vegaNotionalAmount"/>
						</DispVegaNotionalAmount>
						<DispObservationStartDate>
							<xsl:for-each select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:varianceSwapTransactionSupplement/fpml:varianceLeg"/>
							<xsl:call-template name="formatDate">
								<xsl:with-param name="date" select="string(fpml:amount/fpml:observationStartDate/fpml:adjustableDate/fpml:unadjustedDate)"/>
							</xsl:call-template>
						</DispObservationStartDate>
						<DispValuationDate>
							<xsl:for-each select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:varianceSwapTransactionSupplement/fpml:varianceLeg"/>
							<xsl:call-template name="formatDate">
								<xsl:with-param name="date" select="string(fpml:valuation/fpml:valuationDate//fpml:adjustableDate/fpml:unadjustedDate)"/>
							</xsl:call-template>
						</DispValuationDate>
						<DispInitialLevel>
							<xsl:for-each select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:varianceSwapTransactionSupplement/fpml:varianceLeg/fpml:amount/fpml:variance//fpml:initialLevel"/>
							<xsl:value-of select="fpml:amount/fpml:variance/fpml:initialLevel"/>
						</DispInitialLevel>
						<DispClosingLevelIndicator>
							<xsl:choose>
								<xsl:when test="fpml:amount/fpml:variance/fpml:closingLevel='true'">Closing</xsl:when>
								<xsl:when test="fpml:amount/fpml:variance/fpml:expiringLevel='true'">Expiring</xsl:when>
								<xsl:otherwise>Specified</xsl:otherwise>
							</xsl:choose>
						</DispClosingLevelIndicator>
						<DispFuturesPriceValuation>
							<xsl:for-each select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:varianceSwapTransactionSupplement/fpml:varianceLeg//fpml:futuresPriceValuation"/>
							<xsl:value-of select="fpml:valuation/fpml:futuresPriceValuation"/>
						</DispFuturesPriceValuation>
						<DispAllDividends>
							<xsl:for-each select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:varianceSwapTransactionSupplement/fpml:varianceLeg//fpml:allDividends"/>
							<xsl:value-of select="fpml:amount/fpml:allDividends"/>
						</DispAllDividends>
					</DispLeg>
				</xsl:for-each>
			</DispLegs>
			<DispLegsSW>
				<xsl:for-each select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbDispersionVarianceSwapDetails/fpml:swbLegComponentDetails">
					<DispLegSW>
						<DispCorrespondingLeg>
							<xsl:for-each select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbDispersionVarianceSwapDetails/fpml:swbLegComponentDetails/@id"/>
							<xsl:value-of select="@id"/>
						</DispCorrespondingLeg>
						<DispVolatilityStrikePrice>
							<xsl:for-each select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbDispersionVarianceSwapDetails/fpml:swbLegComponentDetails/fpml:volatilityStrikePrice"/>
							<xsl:value-of select="fpml:volatilityStrikePrice"/>
						</DispVolatilityStrikePrice>
						<DispHolidayDates>
							<xsl:for-each select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbDispersionVarianceSwapDetails/fpml:swbLegComponentDetails"/>
							<xsl:for-each select="fpml:swbVarianceSwapHolidayDate">
								<HolidayDate>
									<xsl:call-template name="formatDate">
										<xsl:with-param name="date" select="string(.)"/>
									</xsl:call-template>
								</HolidayDate>
							</xsl:for-each>
						</DispHolidayDates>
						<DispExpectedNOverride>
							<xsl:for-each select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbDispersionVarianceSwapDetails/fpml:swbLegComponentDetails//fpml:swbExpectedNOverride"/>
							<xsl:value-of select="fpml:swbExpectedNOverride"/>
						</DispExpectedNOverride>
						<DispShareWeight>
							<xsl:for-each select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbDispersionVarianceSwapDetails/fpml:swbLegComponentDetails//fpml:swbComponentWeighting"/>
							<xsl:value-of select="fpml:swbComponentWeighting"/>
						</DispShareWeight>
					</DispLegSW>
				</xsl:for-each>
			</DispLegsSW>
			<!-- Commodity dummy tags -->
			<BalanceOfPeriod/>
			<BulletIndicator/>
			<BulletFirstContractMonth/>
			<BulletLastContractMonth/>
			<BulletContractYear/>
			<BulletContractTradingDay/>
			<ClearingVenue/>
			<ClientClearing>
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbClientClearing"/>
			</ClientClearing>
			<ExternalInteropabilityId>
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbExternalInteropabilityId"/>
			</ExternalInteropabilityId>
			<InteropNettingString>
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbInteropNettingString"/>
			</InteropNettingString>
			<AutoSendForClearing>
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbAutoSendForClearing"/>
			</AutoSendForClearing>
			<!-- mandatory clearing -->
			<JFSAMandatoryClearingIndicator>
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbMandatoryClearing[fpml:swbJurisdiction='JFSA']/fpml:swbMandatoryClearingIndicator"/>
			</JFSAMandatoryClearingIndicator>
			<CFTCMandatoryClearingIndicator>
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbMandatoryClearing[fpml:swbJurisdiction='DoddFrank']/fpml:swbMandatoryClearingIndicator"/>
			</CFTCMandatoryClearingIndicator>
			<CFTCClearingExemptIndicator1PartyId>
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbMandatoryClearing[fpml:swbJurisdiction='DoddFrank']/fpml:swbPartyExemption[1]/fpml:partyReference/@href]/fpml:partyId"/>
			</CFTCClearingExemptIndicator1PartyId>
			<CFTCClearingExemptIndicator1Value>
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbMandatoryClearing[fpml:swbJurisdiction='DoddFrank']/fpml:swbPartyExemption[1]/fpml:swbExemption"/>
			</CFTCClearingExemptIndicator1Value>
			<CFTCClearingExemptIndicator2PartyId>
				<xsl:value-of select="/fpml:SWBML//fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbMandatoryClearing[fpml:swbJurisdiction='DoddFrank']/fpml:swbPartyExemption[2]/fpml:partyReference/@href]/fpml:partyId"/>
			</CFTCClearingExemptIndicator2PartyId>
			<CFTCClearingExemptIndicator2Value>
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbMandatoryClearing[fpml:swbJurisdiction='DoddFrank']/fpml:swbPartyExemption[2]/fpml:swbExemption"/>
			</CFTCClearingExemptIndicator2Value>
			<CFTCInterAffiliateExemption>
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbMandatoryClearing[fpml:swbJurisdiction='DoddFrank']/fpml:swbInterAffiliateExemption"/>
			</CFTCInterAffiliateExemption>
			<PBEBTradeCFTCMandatoryClearingIndicator>
				<xsl:value-of select="/fpml:SWBML/fpml:swbGiveUp/fpml:swbInterDealerTransaction/fpml:swbMandatoryClearing[fpml:swbJurisdiction='DoddFrank']/fpml:swbMandatoryClearingIndicator"/>
			</PBEBTradeCFTCMandatoryClearingIndicator>
			<PBEBTradeCFTCClearingExemptIndicator1PartyId>
				<xsl:value-of select="
/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=/fpml:SWBML/fpml:swbGiveUp/fpml:swbInterDealerTransaction/fpml:swbMandatoryClearing[fpml:swbJurisdiction='DoddFrank']/fpml:swbPartyExemption[1]/fpml:partyReference/@href]/fpml:partyId"/>
			</PBEBTradeCFTCClearingExemptIndicator1PartyId>
			<PBEBTradeCFTCClearingExemptIndicator1Value>
				<xsl:value-of select="/fpml:SWBML/fpml:swbGiveUp/fpml:swbInterDealerTransaction/fpml:swbMandatoryClearing[fpml:swbJurisdiction='DoddFrank']/fpml:swbPartyExemption[1]/fpml:swbExemption"/>
			</PBEBTradeCFTCClearingExemptIndicator1Value>
			<PBEBTradeCFTCClearingExemptIndicator2PartyId>
				<xsl:value-of select="
/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=/fpml:SWBML/fpml:swbGiveUp/fpml:swbInterDealerTransaction/fpml:swbMandatoryClearing[fpml:swbJurisdiction='DoddFrank']/fpml:swbPartyExemption[2]/fpml:partyReference/@href]/fpml:partyId"/>
			</PBEBTradeCFTCClearingExemptIndicator2PartyId>
			<PBEBTradeCFTCClearingExemptIndicator2Value>
				<xsl:value-of select="/fpml:SWBML/fpml:swbGiveUp/fpml:swbInterDealerTransaction/fpml:swbMandatoryClearing[fpml:swbJurisdiction='DoddFrank']/fpml:swbPartyExemption[2]/fpml:swbExemption"/>
			</PBEBTradeCFTCClearingExemptIndicator2Value>
			<PBEBTradeCFTCInterAffiliateExemption>
				<xsl:value-of select="/fpml:SWBML/fpml:swbGiveUp/fpml:swbInterDealerTransaction/fpml:swbMandatoryClearing[fpml:swbJurisdiction='DoddFrank']/fpml:swbInterAffiliateExemption"/>
			</PBEBTradeCFTCInterAffiliateExemption>
			<PBClientTradeCFTCMandatoryClearingIndicator>
				<xsl:value-of select="/fpml:SWBML/fpml:swbGiveUp/fpml:swbCustomerTransaction/fpml:swbMandatoryClearing[fpml:swbJurisdiction='DoddFrank']/fpml:swbMandatoryClearingIndicator"/>
			</PBClientTradeCFTCMandatoryClearingIndicator>
			<PBClientTradeCFTCClearingExemptIndicator1PartyId>
				<xsl:value-of select="
/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=/fpml:SWBML/fpml:swbGiveUp/fpml:swbCustomerTransaction/fpml:swbMandatoryClearing[fpml:swbJurisdiction='DoddFrank']/fpml:swbPartyExemption[1]/fpml:partyReference/@href]/fpml:partyId"/>
			</PBClientTradeCFTCClearingExemptIndicator1PartyId>
			<PBClientTradeCFTCClearingExemptIndicator1Value>
				<xsl:value-of select="/fpml:SWBML/fpml:swbGiveUp/fpml:swbCustomerTransaction/fpml:swbMandatoryClearing[fpml:swbJurisdiction='DoddFrank']/fpml:swbPartyExemption[1]/fpml:swbExemption"/>
			</PBClientTradeCFTCClearingExemptIndicator1Value>
			<PBClientTradeCFTCClearingExemptIndicator2PartyId>
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=/fpml:SWBML/fpml:swbGiveUp/fpml:swbCustomerTransaction/fpml:swbMandatoryClearing[fpml:swbJurisdiction='DoddFrank']/fpml:swbPartyExemption[2]/fpml:partyReference/@href]/fpml:partyId"/>
			</PBClientTradeCFTCClearingExemptIndicator2PartyId>
			<PBClientTradeCFTCClearingExemptIndicator2Value>
				<xsl:value-of select="/fpml:SWBML/fpml:swbGiveUp/fpml:swbCustomerTransaction/fpml:swbMandatoryClearing[fpml:swbJurisdiction='DoddFrank']/fpml:swbPartyExemption[2]/fpml:swbExemption"/>
			</PBClientTradeCFTCClearingExemptIndicator2Value>
			<PBClientTradeCFTCInterAffiliateExemption>
				<xsl:value-of select="/fpml:SWBML/fpml:swbGiveUp/fpml:swbCustomerTransaction/fpml:swbMandatoryClearing[fpml:swbJurisdiction='DoddFrank']/fpml:swbInterAffiliateExemption"/>
			</PBClientTradeCFTCInterAffiliateExemption>
			<!-- mandatory clearing -->
			<ClearingHouseId>
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbClearingHouse/fpml:partyId"/>
			</ClearingHouseId>
			<IntendedClearingHouse/>
			<TraderId/>
			<TraderId_2/>
			<xsl:for-each select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbPartyClearingBroker">
				<xsl:if test="fpml:partyReference/@href= /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbClearingClient/@href">
					<ClientClearingBroker>
						<xsl:value-of select="fpml:swbClearingBroker/fpml:partyId"/>
					</ClientClearingBroker>
				</xsl:if>
			</xsl:for-each>
			<xsl:for-each select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbPartyClearingBroker">
				<xsl:if test="fpml:partyReference/@href= /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbExecutingBroker/@href">
					<EBClearingBroker>
						<xsl:value-of select="fpml:swbClearingBroker/fpml:partyId"/>
					</EBClearingBroker>
				</xsl:if>
			</xsl:for-each>
			<xsl:for-each select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbPartyClearingBroker">
				<xsl:choose>
					<xsl:when test="fpml:partyReference/@href = 'partyA'">
						<PartyAClearingBroker>
							<xsl:value-of select="fpml:swbClearingBroker/fpml:partyId"/>
						</PartyAClearingBroker>
					</xsl:when>
				</xsl:choose>
			</xsl:for-each>
			<xsl:for-each select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbPartyClearingBroker">
				<xsl:choose>
					<xsl:when test="fpml:partyReference/@href = 'partyB'">
						<PartyBClearingBroker>
							<xsl:value-of select="fpml:swbClearingBroker/fpml:partyId"/>
						</PartyBClearingBroker>
					</xsl:when>
				</xsl:choose>
			</xsl:for-each>
			<DisplayPartyLE_Party>
				<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbDisplayPartyLegalEntity">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbDisplayPartyLegalEntity/fpml:partyReference/@href"/>
				</xsl:if>
			</DisplayPartyLE_Party>
			<DisplayPartyLE_Value>
				<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbDisplayPartyLegalEntity">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbDisplayPartyLegalEntity/fpml:swbDisplayLE/fpml:partyId"/>
				</xsl:if>
			</DisplayPartyLE_Value>
			<ClearingNettingParty>
				<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbPartyNettingString">
					<xsl:for-each select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbPartyNettingString">
						<xsl:choose>
							<xsl:when test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbExecutingBroker/@href">
								<xsl:value-of select="fpml:partyReference/@href"/>
							</xsl:when>
							<xsl:when test="fpml:partyReference/@href = 'partyA'">
								<xsl:value-of select="fpml:partyReference/@href"/>
							</xsl:when>
						</xsl:choose>
					</xsl:for-each>
				</xsl:if>
			</ClearingNettingParty>
			<ClearingNettingString>
				<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbPartyNettingString">
					<xsl:for-each select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbPartyNettingString">
						<xsl:choose>
							<xsl:when test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbExecutingBroker/@href">
								<xsl:value-of select="fpml:swbNettingString"/>
							</xsl:when>
							<xsl:when test="fpml:partyReference/@href = 'partyA'">
								<xsl:value-of select="fpml:swbNettingString"/>
							</xsl:when>
						</xsl:choose>
					</xsl:for-each>
				</xsl:if>
			</ClearingNettingString>
			<ClearingNettingParty_2>
				<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbPartyNettingString">
					<xsl:for-each select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbPartyNettingString">
						<xsl:choose>
							<xsl:when test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbClearingClient/@href">
								<xsl:value-of select="fpml:partyReference/@href"/>
							</xsl:when>
							<xsl:when test="fpml:partyReference/@href = 'partyB'">
								<xsl:value-of select="fpml:partyReference/@href"/>
							</xsl:when>
						</xsl:choose>
					</xsl:for-each>
				</xsl:if>
			</ClearingNettingParty_2>
			<ClearingNettingString_2>
				<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbPartyNettingString">
					<xsl:for-each select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbPartyNettingString">
						<xsl:choose>
							<xsl:when test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbClearingClient/@href">
								<xsl:value-of select="fpml:swbNettingString"/>
							</xsl:when>
							<xsl:when test="fpml:partyReference/@href = 'partyB'">
								<xsl:value-of select="fpml:swbNettingString"/>
							</xsl:when>
						</xsl:choose>
					</xsl:for-each>
				</xsl:if>
			</ClearingNettingString_2>
			<CreditAcceptanceParty>
				<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbPartyCreditAcceptanceToken">
					<xsl:for-each select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbPartyCreditAcceptanceToken">
						<xsl:choose>
							<xsl:when test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbExecutingBroker/@href">
								<xsl:value-of select="fpml:partyReference/@href"/>
							</xsl:when>
							<xsl:when test="fpml:partyReference/@href = 'partyA'">
								<xsl:value-of select="fpml:partyReference/@href"/>
							</xsl:when>
						</xsl:choose>
					</xsl:for-each>
				</xsl:if>
			</CreditAcceptanceParty>
			<CreditAcceptanceIssuer>
				<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbPartyCreditAcceptanceToken">
					<xsl:for-each select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbPartyCreditAcceptanceToken">
						<xsl:choose>
							<xsl:when test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbExecutingBroker/@href">
								<xsl:value-of select="fpml:swbCreditIssuer"/>
							</xsl:when>
							<xsl:when test="fpml:partyReference/@href = 'partyA'">
								<xsl:value-of select="fpml:swbCreditIssuer"/>
							</xsl:when>
						</xsl:choose>
					</xsl:for-each>
				</xsl:if>
			</CreditAcceptanceIssuer>
			<CreditAcceptanceToken>
				<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbPartyCreditAcceptanceToken">
					<xsl:for-each select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbPartyCreditAcceptanceToken">
						<xsl:choose>
							<xsl:when test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbExecutingBroker/@href">
								<xsl:value-of select="fpml:swbToken"/>
							</xsl:when>
							<xsl:when test="fpml:partyReference/@href = 'partyA'">
								<xsl:value-of select="fpml:swbToken"/>
							</xsl:when>
						</xsl:choose>
					</xsl:for-each>
				</xsl:if>
			</CreditAcceptanceToken>
			<CreditAcceptanceParty_2>
				<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbPartyCreditAcceptanceToken">
					<xsl:for-each select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbPartyCreditAcceptanceToken">
						<xsl:choose>
							<xsl:when test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbClearingClient/@href">
								<xsl:value-of select="fpml:partyReference/@href"/>
							</xsl:when>
							<xsl:when test="fpml:partyReference/@href = 'partyB'">
								<xsl:value-of select="fpml:partyReference/@href"/>
							</xsl:when>
						</xsl:choose>
					</xsl:for-each>
				</xsl:if>
			</CreditAcceptanceParty_2>
			<CreditAcceptanceIssuer_2>
				<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbPartyCreditAcceptanceToken">
					<xsl:for-each select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbPartyCreditAcceptanceToken">
						<xsl:choose>
							<xsl:when test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbClearingClient/@href">
								<xsl:value-of select="fpml:swbCreditIssuer"/>
							</xsl:when>
							<xsl:when test="fpml:partyReference/@href = 'partyB'">
								<xsl:value-of select="fpml:swbCreditIssuer"/>
							</xsl:when>
						</xsl:choose>
					</xsl:for-each>
				</xsl:if>
			</CreditAcceptanceIssuer_2>
			<CreditAcceptanceToken_2>
				<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbPartyCreditAcceptanceToken">
					<xsl:for-each select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbPartyCreditAcceptanceToken">
						<xsl:choose>
							<xsl:when test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbClearingClient/@href">
								<xsl:value-of select="fpml:swbToken"/>
							</xsl:when>
							<xsl:when test="fpml:partyReference/@href = 'partyB'">
								<xsl:value-of select="fpml:swbToken"/>
							</xsl:when>
						</xsl:choose>
					</xsl:for-each>
				</xsl:if>
			</CreditAcceptanceToken_2>
			<CommodityReferencePrice/>
			<CommodityReferencePrice_2/>
			<CommonPricing/>
			<DeliveryDates/>
			<DeliveryDates_2/>
			<DeliveryLocation/>
			<FloatCalculationFrequency/>
			<FloatCalculationFrequency_2/>
			<PhysicalCommodity/>
			<PhysicalElectricityProduct/>
			<PhysicalElectricityForceMajeure/>
			<PhysicalGasDeliveryType/>
			<ForwardUnderlyer/>
			<FuturesRollConvention/>
			<FuturesRollConvention_2/>
			<LoadShape/>
			<LoadShape_2/>
			<NotionalLots/>
			<NotionalQuantity/>
			<NotionalQuantity_2/>
			<PricingDayType/>
			<PricingDayType_2/>
			<PricingFrequency/>
			<PricingFrequency_2/>
			<PricingHolidayCentres/>
			<PricingHolidayCentres_2/>
			<PricingLagInterval/>
			<PricingLagInterval_2/>
			<PricingLagSkipInterval/>
			<PricingLagSkipInterval_2/>
			<PricingRange/>
			<PricingRange_2/>
			<SettlementDaysConvention/>
			<SettlementDaysType/>
			<SpecifiedPrice/>
			<SpecifiedPrice_2/>
			<UnitFrequency/>
			<Units/>
			<Units_2/>
			<ValueDate/>
			<ModifiedEquityDelivery/>
			<SettledEntityMatrixSource/>
			<SettledEntityMatrixDate/>
			<AdditionalTerms/>
			<Rule15A-6>
				<xsl:value-of select="fpml:swbComplianceElection/fpml:rule15A-6"/>
			</Rule15A-6>
			<!-- Start DF Fields -->
			<!-- New call-template (template is in included .xsl) -->
			<xsl:call-template name="outputCommonReportingFields">
				<xsl:with-param name="reportingData" select="$reportingData"/>
				<xsl:with-param name="brokerPrivateData" select="$brokerPrivateData"/>
				<xsl:with-param name="partyAPrivateData" select="$partyAPrivateData"/>
				<xsl:with-param name="partyBPrivateData" select="$partyBPrivateData"/>
			</xsl:call-template>
			<!-- End DF Fields -->
			<!-- Mid Market Price Fields -->
			<!-- if the mid market price has no children then we are blanking it all -->
			<xsl:for-each select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbBusinessConductDetails/fpml:swbMidMarketPrice">
				<xsl:choose>
					<xsl:when test="fpml:swbUnit | fpml:swbAmount | fpml:swbCurrency">
						<!-- Got children - use values. -->
						<MidMarketPriceType>
							<xsl:value-of select="fpml:swbUnit"/>
						</MidMarketPriceType>
						<MidMarketPriceValue>
							<xsl:value-of select="fpml:swbAmount"/>
						</MidMarketPriceValue>
						<xsl:choose>
							<xsl:when test="fpml:swbUnit='Price'">
								<MidMarketPriceCurrency>
									<xsl:value-of select="fpml:swbCurrency"/>
								</MidMarketPriceCurrency>
							</xsl:when>
							<xsl:otherwise>
								<IntentToBlankMidMarketCurrency>true</IntentToBlankMidMarketCurrency>
							</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:otherwise>
						<IntentToBlankMidMarketPrice>true</IntentToBlankMidMarketPrice>
					</xsl:otherwise>
				</xsl:choose>
			</xsl:for-each>
			<!-- mid market -->
			<!-- End Mid Market Price Fields -->
			<xsl:variable name="swbTradeHeader" select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader"/>
			<AutoProcessing>
				<xsl:value-of select="$swbTradeHeader/fpml:swbAutoProcessing"/>
			</AutoProcessing>
			<AnonymousTrade>
                <xsl:value-of select="$swbTradeHeader/fpml:swbAnonymousTrade"/>
            </AnonymousTrade>
			<OTVConfirmation>
				<xsl:value-of select="$swbTradeHeader/fpml:swbOTVConfirmation"/>
			</OTVConfirmation>
			<ClearingOutsideMW>
				<xsl:value-of select="$swbTradeHeader/fpml:swbClearingOutsideMW"/>
			</ClearingOutsideMW>
			<ClearingOutsideMWStatus>
				<xsl:value-of select="$swbTradeHeader/fpml:swbClearingOutsideMWStatus"/>
			</ClearingOutsideMWStatus>
			<xsl:apply-templates select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbPartyClearingDetails"/>         
		</Trade>
	</xsl:template>
	<xsl:template match="additionalPayment">
		<xsl:variable name="paymentType" select="string(fpml:paymentType)"/>
		<xsl:choose>
			<xsl:when test="$paymentType='Premium'">
				<xsl:call-template name="premium"/>
			</xsl:when>
			<xsl:otherwise>
				<xsl:apply-templates select="."/>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:template>
	<xsl:template match="fpml:swbPartyClearingDetails">
		<PartyClearingDetails>
			<Party>
				<xsl:variable name="party" select="string(fpml:partyReference/@href)"/>
				<xsl:choose>
					<xsl:when test="$party='partyA'">A</xsl:when>
					<xsl:when test="$party='partyB'">B</xsl:when>
					<xsl:otherwise>???</xsl:otherwise>
				</xsl:choose>
			</Party>
			<ClearingStatus>
				<xsl:value-of select="fpml:swbClearingStatus"/>
			</ClearingStatus>
			<ClearingHouseTradeID>
				<xsl:value-of select="fpml:swbClearingHouseTradeID"/>
			</ClearingHouseTradeID>
			<ClearingHouseUpfrontFeeSettlementDate>
				<xsl:value-of select="fpml:swbClearingHouseUpfrontFeeSettlementDate"/>
			</ClearingHouseUpfrontFeeSettlementDate>
			<ClearingHousePreferredISIN>
				<xsl:value-of select="fpml:swbClearingHousePreferredISIN"/>
			</ClearingHousePreferredISIN>
			<ClearedTimestamp>
				<xsl:value-of select="fpml:swbClearedTimestamp"/>
			</ClearedTimestamp>
			<ClearedUSINamespace>
				<xsl:value-of select="fpml:swbClearedUSI/fpml:swbIssuer"/>
			</ClearedUSINamespace>
			<ClearedUSI>
				<xsl:value-of select="fpml:swbClearedUSI/fpml:swbTradeId"/>
			</ClearedUSI>
			<ClearedUTINamespace>
				<xsl:value-of select="fpml:swbClearedUTI/fpml:swbIssuer"/>
			</ClearedUTINamespace>
			<ClearedUTI>
				<xsl:value-of select="fpml:swbClearedUTI/fpml:swbTradeId"/>
			</ClearedUTI>
		</PartyClearingDetails>
	</xsl:template>
	<xsl:template match="fpml:swbRecipient">
		<Recipient>
			<Id>
				<xsl:value-of select="./@id"/>
			</Id>
			<xsl:variable name="party" select="string(fpml:partyReference/@href)"/>
			<Party>
				<xsl:choose>
					<xsl:when test="$party=$partyA">A</xsl:when>
					<xsl:when test="$party=$partyB">B</xsl:when>
					<xsl:otherwise>???</xsl:otherwise>
				</xsl:choose>
			</Party>
			<UserName>
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:tradeHeader/fpml:partyTradeInformation[fpml:partyReference/@href=$party]/fpml:trader"/>
			</UserName>
			<TradingBook>
				<xsl:value-of select="fpml:swbTradingBookId"/>
			</TradingBook>
			<ExecutionMode/>
		</Recipient>
	</xsl:template>
	<xsl:template match="fpml:additionalPayment">
		<AdditionalPayment>
			<Payer>
				<xsl:variable name="payer" select="string(fpml:payerPartyReference/@href)"/>
				<xsl:choose>
					<xsl:when test="$payer=$partyA">A</xsl:when>
					<xsl:when test="$payer=$partyB">B</xsl:when>
					<xsl:otherwise>???</xsl:otherwise>
				</xsl:choose>
			</Payer>
			<Reason>
				<xsl:value-of select="fpml:paymentType"/>
			</Reason>
			<Currency>
				<xsl:value-of select="fpml:paymentAmount/fpml:currency"/>
			</Currency>
			<Amount>
				<xsl:value-of select="fpml:paymentAmount/fpml:amount"/>
			</Amount>
			<Date>
				<xsl:call-template name="formatDate">
					<xsl:with-param name="date" select="string(fpml:paymentDate/fpml:unadjustedDate)"/>
				</xsl:call-template>
			</Date>
			<Convention>
				<xsl:value-of select="substring(fpml:paymentDate/fpml:dateAdjustments/fpml:businessDayConvention,1,4)"/>
			</Convention>
			<Holidays>
				<xsl:apply-templates select="fpml:paymentDate/fpml:dateAdjustments/fpml:businessCenters"/>
			</Holidays>
		</AdditionalPayment>
	</xsl:template>
	<xsl:template name="premium"/>
	<xsl:template match="fpml:otherPartyPayment">
		<Brokerage>
			<Payer>
				<xsl:variable name="payer" select="string(fpml:payerPartyReference/@href)"/>
				<xsl:choose>
					<xsl:when test="$payer=$partyA">A</xsl:when>
					<xsl:when test="$payer=$partyB">B</xsl:when>
					<xsl:otherwise>???</xsl:otherwise>
				</xsl:choose>
			</Payer>
			<Currency>
			   <xsl:choose>
				<xsl:when test="fpml:paymentAmount/fpml:currency='XXX' and fpml:paymentAmount/fpml:amount='0'"/>
				<xsl:otherwise>
				   <xsl:value-of select="fpml:paymentAmount/fpml:currency"/>
				</xsl:otherwise>
			  </xsl:choose>
			</Currency>
			<Amount>
			<xsl:choose>
				<xsl:when test="fpml:paymentAmount/fpml:currency='XXX' and fpml:paymentAmount/fpml:amount='0'"/>
				<xsl:otherwise>
				<xsl:value-of select="fpml:paymentAmount/fpml:amount"/>
				</xsl:otherwise>
			  </xsl:choose>
			</Amount>
			<Broker>
				<xsl:variable name="version" select="string(/fpml:SWBML/@version)"/>
				<xsl:variable name="broker" select="string(fpml:receiverPartyReference/@href)"/>
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=$broker]/fpml:partyId"/>
			</Broker>
			<BrokerTradeId>
				<xsl:variable name="version" select="string(/fpml:SWBML/@version)"/>
				<xsl:variable name="party" select="string(fpml:payerPartyReference/@href)"/>
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:tradeHeader/fpml:partyTradeIdentifier/fpml:partyReference[@href=$party]/../fpml:tradeId"/>
			</BrokerTradeId>
		</Brokerage>
	</xsl:template>
	<!-- **************allocatedNotional TEMPLATE**************(Equity Allocations for brokerload API change - James)-->
	<xsl:template match="fpml:allocatedNotional">
		<AllocatedNotional>
			<Currency>
				<xsl:value-of select="fpml:currency"/>
			</Currency>
			<Amount>
				<xsl:value-of select="fpml:amount"/>
			</Amount>
		</AllocatedNotional>
	</xsl:template>
	<!-- **************independentAmount TEMPLATE**************(Equity Allocations for brokerload API change - James) -->
	<xsl:template match="fpml:independentAmount">
		<AllocationIndependentAmount>
			<Payer>
				<xsl:value-of select="fpml:payerPartyReference/@href"/>
			</Payer>
			<Currency>
				<xsl:value-of select="fpml:paymentDetail/fpml:paymentAmount/fpml:currency"/>
			</Currency>
			<Amount>
				<xsl:value-of select="fpml:paymentDetail/fpml:paymentAmount/fpml:amount"/>
			</Amount>
		</AllocationIndependentAmount>
	</xsl:template>
	<!-- **************otherPartyPayment TEMPLATE**************(Equity Allocations for brokerload API change - James)-->
	<xsl:template match="fpml:swbAllocation/fpml:otherPartyPayment">
		<AllocationOtherPartyPayment>
			<Payer>
				<xsl:value-of select="fpml:payerPartyReference/@href"/>
			</Payer>
			<Receiver>
				<xsl:value-of select="fpml:receiverPartyReference/@href"/>
			</Receiver>
			<Currency>
			   <xsl:choose>
				<xsl:when test="fpml:paymentAmount/fpml:currency='XXX' and fpml:paymentAmount/fpml:amount='0'"/>
				<xsl:otherwise>
				   <xsl:value-of select="fpml:paymentAmount/fpml:currency"/>
				</xsl:otherwise>
			  </xsl:choose>
			</Currency>
			<Amount>
			<xsl:choose>
				<xsl:when test="fpml:paymentAmount/fpml:currency='XXX' and fpml:paymentAmount/fpml:amount='0'"/>
				<xsl:otherwise>
				<xsl:value-of select="fpml:paymentAmount/fpml:amount"/>
				</xsl:otherwise>
			  </xsl:choose>
			</Amount>
		</AllocationOtherPartyPayment>
	</xsl:template>
	<xsl:template name="fpml:swbAllocations">
		<xsl:apply-templates select="/fpml:SWBML/fpml:swbAllocations/fpml:swbAllocation"/>
	</xsl:template>
	<!-- **************swbAllocation - MAIN TEMPLATE**************(Equity Allocations for brokerload API change - James)-->
	<xsl:template match="fpml:swbAllocation">
		<xsl:variable name="reportingAllocationData.rtf">
			<xsl:apply-templates select="fpml:swbAllocationReportingDetails/node()" mode="mapReportingData"/>
		</xsl:variable>
		<Allocation>
			<xsl:choose>
				<!--This determines party reference types. If it is OIS/IRS, then Payer/Receiver, or if any other product, then Buyer/seller-->
				<xsl:when test="/fpml:SWBML/fpml:swbAllocations/fpml:swbAllocation/fpml:payerPartyReference">
					<xsl:variable name="PayerRef" select="string(fpml:payerPartyReference/@href)"/>
					<xsl:variable name="ReceiverRef" select="string(fpml:receiverPartyReference/@href)"/>
					<xsl:variable name="PayerBIC" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=$PayerRef]/fpml:partyId)"/>
					<xsl:variable name="ReceiverBIC" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=$ReceiverRef]/fpml:partyId)"/>
					<Payer>
						<xsl:value-of select="$PayerBIC"/>
					</Payer>
					<Receiver>
						<xsl:value-of select="$ReceiverBIC"/>
					</Receiver>
				</xsl:when>
				<xsl:otherwise>
					<xsl:variable name="BuyerRef" select="string(fpml:buyerPartyReference/@href)"/>
					<xsl:variable name="SellerRef" select="string(fpml:sellerPartyReference/@href)"/>
					<xsl:variable name="BuyerBIC" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=$BuyerRef]/fpml:partyId)"/>
					<xsl:variable name="SellerBIC" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=$SellerRef]/fpml:partyId)"/>
					<Payer>
						<xsl:value-of select="$BuyerBIC"/>
					</Payer>
					<Receiver>
						<xsl:value-of select="$SellerBIC"/>
					</Receiver>
				</xsl:otherwise>
			</xsl:choose>
			<swbStreamReference>
				<xsl:value-of select="fpml:swbStreamReference/@href"/>
			</swbStreamReference>
			<!--Create Allocation - Allocated Notional  tags -->
			<xsl:apply-templates select="fpml:allocatedNotional"/>
			<AllocatedNumberOfOptions>
				<xsl:value-of select="fpml:swbAllocatedNumberOfOptions"/>
			</AllocatedNumberOfOptions>
			<AllocatedVegaNotional>
				<xsl:value-of select="fpml:swbAllocatedVegaNotional"/>
			</AllocatedVegaNotional>
			<AllocatedVarianceAmount>
				<xsl:value-of select="fpml:swbAllocatedVarianceAmount"/>
			</AllocatedVarianceAmount>
			<AllocatedUnits>
				<xsl:value-of select="fpml:swbAllocatedUnits"/>
			</AllocatedUnits>
			<!--Create Allocation - Independent Amount tags -->
			<xsl:apply-templates select="fpml:independentAmount"/>
			<!--Create Allocation - Broken Trade ID tag -->
			<swbBrokerTradeId>
				<xsl:value-of select="fpml:swbBrokerTradeId"/>
			</swbBrokerTradeId>
			<!-- Create Allocation - Other Party Payment tags-->
			<xsl:apply-templates select="fpml:otherPartyPayment"/>
			<AllocationClearingBroker>
				<ClientClearingBroker>
					<xsl:for-each select="fpml:swbPartyClearingBroker">
						<xsl:if test="fpml:PartyReference/@href= /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbClearingClient/@href">
							<xsl:value-of select="fpml:swbClearingBroker/fpml:partyId"/>
						</xsl:if>
					</xsl:for-each>
				</ClientClearingBroker>
				<EBClearingBroker>
					<xsl:for-each select="fpml:swbPartyClearingBroker">
						<xsl:if test="fpml:PartyReference/@href= /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbExecutingBroker/@href">
							<xsl:value-of select="fpml:swbClearingBroker/fpml:partyId"/>
						</xsl:if>
					</xsl:for-each>
				</EBClearingBroker>
			</AllocationClearingBroker>
			<AllocationPartyAClearingBroker>
				<xsl:if test="fpml:swbPartyClearingBroker">
					<xsl:for-each select="fpml:swbPartyClearingBroker">
						<xsl:choose>
							<xsl:when test="fpml:partyReference/@href = 'partyA'">
								<xsl:value-of select="fpml:swbClearingBroker/fpml:partyId"/>
							</xsl:when>
						</xsl:choose>
					</xsl:for-each>
				</xsl:if>
			</AllocationPartyAClearingBroker>
			<AllocationPartyBClearingBroker>
				<xsl:if test="fpml:swbPartyClearingBroker">
					<xsl:for-each select="fpml:swbPartyClearingBroker">
						<xsl:choose>
							<xsl:when test="fpml:partyReference/@href = 'partyB'">
								<xsl:value-of select="fpml:swbClearingBroker/fpml:partyId"/>
							</xsl:when>
						</xsl:choose>
					</xsl:for-each>
				</xsl:if>
			</AllocationPartyBClearingBroker>
			<AllocationNettingParty>
				<xsl:if test="fpml:swbPartyNettingString">
					<xsl:for-each select="fpml:swbPartyNettingString">
						<xsl:choose>
							<xsl:when test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbAllocations/fpml:swbAllocation/fpml:buyerPartyReference/@href">
								<xsl:variable name="NettingParty" select="string(fpml:partyReference/@href)"/>
								<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML//fpml:party[@id=$NettingParty]/fpml:partyId"/>
							</xsl:when>
							<xsl:when test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbAllocations/fpml:swbAllocation/fpml:payerPartyReference/@href">
								<xsl:variable name="NettingParty" select="string(fpml:partyReference/@href)"/>
								<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML//fpml:party[@id=$NettingParty]/fpml:partyId"/>
							</xsl:when>
						</xsl:choose>
					</xsl:for-each>
				</xsl:if>
			</AllocationNettingParty>
			<AllocationNettingString>
				<xsl:if test="fpml:swbPartyNettingString">
					<xsl:for-each select="fpml:swbPartyNettingString">
						<xsl:choose>
							<xsl:when test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbAllocations/fpml:swbAllocation/fpml:buyerPartyReference/@href">
								<xsl:value-of select="fpml:swbNettingString"/>
							</xsl:when>
							<xsl:when test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbAllocations/fpml:swbAllocation/fpml:payerPartyReference/@href">
								<xsl:value-of select="fpml:swbNettingString"/>
							</xsl:when>
						</xsl:choose>
					</xsl:for-each>
				</xsl:if>
			</AllocationNettingString>
			<AllocationNettingParty_2>
				<xsl:if test="fpml:swbPartyNettingString">
					<xsl:for-each select="fpml:swbPartyNettingString">
						<xsl:choose>
							<xsl:when test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbAllocations/fpml:swbAllocation/fpml:sellerPartyReference/@href">
								<xsl:variable name="NettingParty2" select="string(fpml:partyReference/@href)"/>
								<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML//fpml:party[@id=$NettingParty2]/fpml:partyId"/>
							</xsl:when>
							<xsl:when test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbAllocations/fpml:swbAllocation/fpml:receiverPartyReference/@href">
								<xsl:variable name="NettingParty2" select="string(fpml:partyReference/@href)"/>
								<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML//fpml:party[@id=$NettingParty2]/fpml:partyId"/>
							</xsl:when>
						</xsl:choose>
					</xsl:for-each>
				</xsl:if>
			</AllocationNettingParty_2>
			<AllocationNettingString_2>
				<xsl:if test="fpml:swbPartyNettingString">
					<xsl:for-each select="fpml:swbPartyNettingString">
						<xsl:choose>
							<xsl:when test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbAllocations/fpml:swbAllocation/fpml:sellerPartyReference/@href">
								<xsl:value-of select="fpml:swbNettingString"/>
							</xsl:when>
							<xsl:when test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbAllocations/fpml:swbAllocation/fpml:receiverPartyReference/@href">
								<xsl:value-of select="fpml:swbNettingString"/>
							</xsl:when>
						</xsl:choose>
					</xsl:for-each>
				</xsl:if>
			</AllocationNettingString_2>
			<AllocationCreditAcceptanceParty>
				<xsl:if test="fpml:swbPartyCreditAcceptanceToken">
					<xsl:for-each select="fpml:swbPartyCreditAcceptanceToken">
						<xsl:if test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbAllocations/fpml:swbAllocation/fpml:buyerPartyReference/@href">
							<xsl:variable name="CreditAcceptanceParty" select="string(fpml:partyReference/@href)"/>
							<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML//fpml:party[@id=$CreditAcceptanceParty]/fpml:partyId"/>
						</xsl:if>
					</xsl:for-each>
				</xsl:if>
			</AllocationCreditAcceptanceParty>
			<AllocationCreditAcceptanceIssuer>
				<xsl:if test="fpml:swbPartyCreditAcceptanceToken">
					<xsl:for-each select="fpml:swbPartyCreditAcceptanceToken">
						<xsl:if test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbAllocations/fpml:swbAllocation/fpml:buyerPartyReference/@href">
							<xsl:value-of select="fpml:swbCreditIssuer"/>
						</xsl:if>
					</xsl:for-each>
				</xsl:if>
			</AllocationCreditAcceptanceIssuer>
			<AllocationCreditAcceptanceToken>
				<xsl:if test="fpml:swbPartyCreditAcceptanceToken">
					<xsl:for-each select="fpml:swbPartyCreditAcceptanceToken">
						<xsl:if test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbAllocations/fpml:swbAllocation/fpml:buyerPartyReference/@href">
							<xsl:value-of select="fpml:swbToken"/>
						</xsl:if>
					</xsl:for-each>
				</xsl:if>
			</AllocationCreditAcceptanceToken>
			
			<AllocationCreditAcceptanceParty_2>
				<xsl:if test="fpml:swbPartyCreditAcceptanceToken">
					<xsl:for-each select="fpml:swbPartyCreditAcceptanceToken">
						<xsl:if test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbAllocations/fpml:swbAllocation/fpml:sellerPartyReference/@href">
							<xsl:variable name="CreditAcceptanceParty2" select="string(fpml:partyReference/@href)"/>
							<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML//fpml:party[@id=$CreditAcceptanceParty2]/fpml:partyId"/>
						</xsl:if>
					</xsl:for-each>
				</xsl:if>
			</AllocationCreditAcceptanceParty_2>
			<AllocationCreditAcceptanceIssuer_2>
				<xsl:if test="fpml:swbPartyCreditAcceptanceToken">
					<xsl:for-each select="fpml:swbPartyCreditAcceptanceToken">
						<xsl:if test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbAllocations/fpml:swbAllocation/fpml:sellerPartyReference/@href">
							<xsl:value-of select="fpml:swbCreditIssuer"/>
						</xsl:if>
					</xsl:for-each>
				</xsl:if>
			</AllocationCreditAcceptanceIssuer_2>
			<AllocationCreditAcceptanceToken_2>
				<xsl:if test="fpml:swbPartyCreditAcceptanceToken">
					<xsl:for-each select="fpml:swbPartyCreditAcceptanceToken">
						<xsl:if test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbAllocations/fpml:swbAllocation/fpml:sellerPartyReference/@href">
							<xsl:value-of select="fpml:swbToken"/>
						</xsl:if>
					</xsl:for-each>
				</xsl:if>
			</AllocationCreditAcceptanceToken_2>
			<xsl:apply-templates select="/fpml:SWBML/fpml:swbAllocations/fpml:swbAllocation/fpml:swbPartyClearingDetails"/>
			<!-- Start DF Fields -->
			<!-- New call-template (template is in included .xsl) -->
			<xsl:choose>
				<xsl:when test="function-available('common:node-set')">
					<xsl:call-template name="outputAllocationReportingFields">
						<xsl:with-param name="reportingAllocationData" select="common:node-set($reportingAllocationData.rtf)"/>
						<xsl:with-param name="partyIdentifiers" select="common:node-set($partyIdentifiers.rtf)"/>
					</xsl:call-template>
				</xsl:when>
				<xsl:otherwise>
					<xsl:call-template name="outputAllocationReportingFields">
						<xsl:with-param name="reportingAllocationData" select="$reportingAllocationData.rtf"/>
						<xsl:with-param name="partyIdentifiers" select="$partyIdentifiers.rtf"/>
					</xsl:call-template>
				</xsl:otherwise>
			</xsl:choose>
			<!-- End DF Fields -->
		</Allocation>
	</xsl:template>
	<xsl:template name="formatDate">
		<xsl:param name="date"/>
		<xsl:variable name="month" select="string(substring($date,6,2))"/>
		<xsl:value-of select="substring($date,9,2)"/>-<xsl:choose>
			<xsl:when test="$month='01'">Jan</xsl:when>
			<xsl:when test="$month='02'">Feb</xsl:when>
			<xsl:when test="$month='03'">Mar</xsl:when>
			<xsl:when test="$month='04'">Apr</xsl:when>
			<xsl:when test="$month='05'">May</xsl:when>
			<xsl:when test="$month='06'">Jun</xsl:when>
			<xsl:when test="$month='07'">Jul</xsl:when>
			<xsl:when test="$month='08'">Aug</xsl:when>
			<xsl:when test="$month='09'">Sep</xsl:when>
			<xsl:when test="$month='10'">Oct</xsl:when>
			<xsl:when test="$month='11'">Nov</xsl:when>
			<xsl:when test="$month='12'">Dec</xsl:when>
			<xsl:otherwise>???</xsl:otherwise>
		</xsl:choose>-<xsl:value-of select="substring($date,1,4)"/>
	</xsl:template>
	<xsl:template name="formatTime">
		<xsl:param name="time"/>
		<xsl:choose>
			<xsl:when test="$time='09:00:00'">9am</xsl:when>
			<xsl:when test="$time='11:00:00'">11am</xsl:when>
			<xsl:when test="$time='12:00:00'">12noon</xsl:when>
			<xsl:when test="$time='12:30:00'">12.30pm</xsl:when>
			<xsl:when test="$time='15:00:00'">3pm</xsl:when>
			<xsl:when test="$time='00:00:00'">12midnight</xsl:when>
			<xsl:when test="$time='01:00:00'">1am</xsl:when>
			<xsl:when test="$time='02:00:00'">2am</xsl:when>
			<xsl:when test="$time='03:00:00'">3am</xsl:when>
			<xsl:when test="$time='04:00:00'">4am</xsl:when>
			<xsl:when test="$time='05:00:00'">5am</xsl:when>
			<xsl:when test="$time='06:00:00'">6am</xsl:when>
			<xsl:when test="$time='07:00:00'">7am</xsl:when>
			<xsl:when test="$time='08:00:00'">8am</xsl:when>
			<xsl:when test="$time='10:00:00'">10am</xsl:when>
			<xsl:when test="$time='11:30:00'">11.30am</xsl:when>
			<xsl:when test="$time='13:00:00'">1pm</xsl:when>
			<xsl:when test="$time='14:00:00'">2pm</xsl:when>
			<xsl:when test="$time='14:10:00'">2.10pm</xsl:when>
			<xsl:when test="$time='14:15:00'">2.15pm</xsl:when>
			<xsl:when test="$time='14:30:00'">2.30pm</xsl:when>
			<xsl:when test="$time='14:45:00'">2.45pm</xsl:when>
			<xsl:when test="$time='15:15:00'">3.15pm</xsl:when>
			<xsl:when test="$time='16:00:00'">4pm</xsl:when>
			<xsl:when test="$time='16:30:00'">4.30pm</xsl:when>
			<xsl:when test="$time='17:00:00'">5pm</xsl:when>
			<xsl:when test="$time='18:00:00'">6pm</xsl:when>
			<xsl:when test="$time='19:00:00'">7pm</xsl:when>
			<xsl:when test="$time='20:00:00'">8pm</xsl:when>
			<xsl:when test="$time='21:00:00'">9pm</xsl:when>
			<xsl:when test="$time='22:00:00'">10pm</xsl:when>
			<xsl:when test="$time='23:00:00'">11pm</xsl:when>
			<xsl:otherwise>???</xsl:otherwise>
		</xsl:choose>
	</xsl:template>
</xsl:stylesheet>
