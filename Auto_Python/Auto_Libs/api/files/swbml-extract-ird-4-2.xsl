<?xml version="1.0"?>
<xsl:stylesheet xmlns:xsl="http://www.w3.org/1999/XSL/Transform" xmlns:fpml="http://www.fpml.org/2005/FpML-4-2" xmlns:common="http://exslt.org/common" exclude-result-prefixes="fpml common" version="1.0">
	<xsl:import href="swbml-extract-reporting.xsl"/>
	<!-- import new shared reporting stylesheet -->
	<xsl:output method="xml"/>
	<!-- Supports SWBML 4-2 for interest rate products only -->
	<xsl:variable name="SWBML" select="//fpml:SWBML"/>
	<xsl:variable name="swbHeader" select="$SWBML/fpml:swbHeader"/>
	<xsl:variable name="partyA">
		<!-- If PrimeBroker trade then set partyA variable to be the Executing Dealer else get partyA from within trade itself-->
		<!-- For bilateral client clearing workflow, set partyA variable to be the Executing Broker -->
		<xsl:choose>
			<xsl:when test="/fpml:SWBML/fpml:swbGiveUp">
				<xsl:value-of select="/fpml:SWBML//fpml:swbInterDealerTransaction/fpml:swbExecutingDealer/@href"/>
			</xsl:when>
			<xsl:when test="fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbExecutingBroker">
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbExecutingBroker/@href"/>
			</xsl:when>
			<xsl:otherwise>partyA</xsl:otherwise>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="partyB">
		<!-- If PrimeBroker trade then set partyB variable to be the Client -->
		<!-- For bilateral client clearing workflow, set partyB variable to be the Client -->
		<xsl:choose>
			<xsl:when test="/fpml:SWBML/fpml:swbGiveUp">
				<xsl:value-of select="/fpml:SWBML//fpml:swbCustomerTransaction/fpml:swbCustomer/@href"/>
			</xsl:when>
			<xsl:when test="fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbClearingClient">
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbClearingClient/@href"/>
			</xsl:when>
			<xsl:otherwise>partyB</xsl:otherwise>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="partyC">
		<!-- If PrimeBroker trade then set partyC variable to be the Interdealer PrimeBroker-->
		<xsl:choose>
			<xsl:when test="/fpml:SWBML/fpml:swbGiveUp">
				<xsl:value-of select="/fpml:SWBML//fpml:swbInterDealerTransaction/fpml:swbPrimeBroker/@href"/>
			</xsl:when>
			<xsl:otherwise>partyC</xsl:otherwise>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="partyD">
		<!-- If PrimeBroker trade then set partyD variable to be the Customer PrimeBroker-->
		<xsl:choose>
			<xsl:when test="/fpml:SWBML/fpml:swbGiveUp">
				<xsl:value-of select="/fpml:SWBML//fpml:swbCustomerTransaction/fpml:swbPrimeBroker/@href"/>
			</xsl:when>
			<xsl:otherwise>partyD</xsl:otherwise>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="partyG">
		<!-- If EB requires alternate LE when facing Client in trilateral trade, then ExecutingDealerCustomer variable to be the EB Alternate LE-->
		<xsl:choose>
			<xsl:when test="/fpml:SWBML/fpml:swbGiveUp">
				<xsl:value-of select="/fpml:SWBML//fpml:swbExecutingDealerCustomerTransaction/fpml:swbExecutingDealer/@href"/>
			</xsl:when>
			<xsl:otherwise>partyG</xsl:otherwise>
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
			<xsl:when test="/fpml:SWBML/fpml:swbGiveUp">
				<xsl:choose>
					<xsl:when test="/fpml:SWBML/fpml:swbPrivatePartyTradeEventReportingDetails[fpml:swbPartyReference/@href=$partyC]">
						<xsl:apply-templates select="/fpml:SWBML/fpml:swbPrivatePartyTradeEventReportingDetails[fpml:swbPartyReference/@href=$partyC]/node()" mode="mapReportingData"/>
					</xsl:when>
					<xsl:otherwise>
						<xsl:apply-templates select="/fpml:SWBML/fpml:swbPrivatePartyTradeEventReportingDetails/node()" mode="mapReportingData"/>
					</xsl:otherwise>
				</xsl:choose>
			</xsl:when>
			<xsl:otherwise>
				<xsl:choose>
					<xsl:when test="/fpml:SWBML/fpml:swbPrivatePartyTradeEventReportingDetails[fpml:swbPartyReference/@href=$partyB]">
						<xsl:apply-templates select="/fpml:SWBML/fpml:swbPrivatePartyTradeEventReportingDetails[fpml:swbPartyReference/@href=$partyB]/node()" mode="mapReportingData"/>
					</xsl:when>
					<xsl:otherwise>
						<xsl:apply-templates select="/fpml:SWBML/fpml:swbPrivatePartyTradeEventReportingDetails/node()" mode="mapReportingData"/>
					</xsl:otherwise>
				</xsl:choose>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="brokerPBPrivateData.rtf">
		<xsl:choose>
			<xsl:when test="/fpml:SWBML/fpml:swbPrivatePartyTradeEventReportingDetails/fpml:swbPBClientTradePrivateReportingDetails[fpml:swbPartyReference/@href='broker']">
				<xsl:apply-templates select="/fpml:SWBML/fpml:swbPrivatePartyTradeEventReportingDetails/fpml:swbPBClientTradePrivateReportingDetails[fpml:swbPartyReference/@href='broker']/node()" mode="mapReportingData"/>
			</xsl:when>
			<xsl:otherwise>
				<xsl:apply-templates select="/fpml:SWBML/fpml:swbPrivatePartyTradeEventReportingDetails/fpml:swbPBClientTradePrivateReportingDetails/node()" mode="mapReportingData"/>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="pbPrivateData.rtf">
		<xsl:choose>
			<xsl:when test="/fpml:SWBML/fpml:swbPrivatePartyTradeEventReportingDetails/fpml:swbPBClientTradePrivateReportingDetails[fpml:swbPartyReference/@href=$partyC]">
				<xsl:apply-templates select="/fpml:SWBML/fpml:swbPrivatePartyTradeEventReportingDetails/fpml:swbPBClientTradePrivateReportingDetails[fpml:swbPartyReference/@href=$partyC]/node()" mode="mapReportingData"/>
			</xsl:when>
			<xsl:otherwise>
				<xsl:apply-templates select="/fpml:SWBML/fpml:swbPrivatePartyTradeEventReportingDetails/fpml:swbPBClientTradePrivateReportingDetails/node()" mode="mapReportingData"/>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="clientPrivateData.rtf">
		<xsl:choose>
			<xsl:when test="/fpml:SWBML/fpml:swbPrivatePartyTradeEventReportingDetails/fpml:swbPBClientTradePrivateReportingDetails[fpml:swbPartyReference/@href=$partyB]">
				<xsl:apply-templates select="/fpml:SWBML/fpml:swbPrivatePartyTradeEventReportingDetails/fpml:swbPBClientTradePrivateReportingDetails[fpml:swbPartyReference/@href=$partyB]/node()" mode="mapReportingData"/>
			</xsl:when>
			<xsl:otherwise>
				<xsl:apply-templates select="/fpml:SWBML/fpml:swbPrivatePartyTradeEventReportingDetails/fpml:swbPBClientTradePrivateReportingDetails/node()" mode="mapReportingData"/>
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
			<xsl:with-param name="brokerPBPrivateData" select="common:node-set($brokerPBPrivateData.rtf)"/>
			<xsl:with-param name="pbPrivateData" select="common:node-set($pbPrivateData.rtf)"/>
			<xsl:with-param name="clientPrivateData" select="common:node-set($clientPrivateData.rtf)"/>
		</xsl:apply-templates>
	</xsl:template>
	<!-- this match is used by xmlspy -->
	<xsl:template match="/fpml:SWBML[not(function-available('common:node-set'))]" mode="get-reporting-data">
		<xsl:apply-templates select=".">
			<xsl:with-param name="reportingData" select="$reportingData.rtf"/>
			<xsl:with-param name="brokerPrivateData" select="$brokerPrivateData.rtf"/>
			<xsl:with-param name="partyAPrivateData" select="$partyAPrivateData.rtf"/>
			<xsl:with-param name="partyBPrivateData" select="$partyBPrivateData.rtf"/>
			<xsl:with-param name="brokerPBPrivateData" select="$brokerPBPrivateData.rtf"/>
			<xsl:with-param name="pbPrivateData" select="$pbPrivateData.rtf"/>
			<xsl:with-param name="clientPrivateData" select="$clientPrivateData.rtf"/>
		</xsl:apply-templates>
	</xsl:template>
	<xsl:template match="fpml:SWBML">
		<xsl:param name="reportingData"/>
		<xsl:param name="brokerPrivateData"/>
		<xsl:param name="partyAPrivateData"/>
		<xsl:param name="partyBPrivateData"/>
		<xsl:param name="brokerPBPrivateData"/>
		<xsl:param name="pbPrivateData"/>
		<xsl:param name="clientPrivateData"/>
		<Trade version="4-2">
			<SWBMLVersion>
				<xsl:value-of select="/fpml:SWBML/@version"/>
			</SWBMLVersion>
			<xsl:variable name="productType" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbProductType)"/>
			<xsl:variable name="floatingLeg">
				<xsl:choose>
					<!-- Occurs in IRS, Swaption, Single Currency Basis Swap and Cross Currency Basis Swap products -->
					<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[1][@id='floatingLeg']">1</xsl:when>
					<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[1]/fpml:calculationPeriodAmount/fpml:calculation/fpml:inflationRateCalculation/fpml:inflationLag">1</xsl:when>
					<xsl:otherwise>2</xsl:otherwise>
				</xsl:choose>
			</xsl:variable>
			<xsl:variable name="fixedLeg">
				<xsl:choose>
					<!-- Occurs on both IRS and Swaption products -->
					<xsl:when test="$productType = 'Single Currency Basis Swap' or $productType = 'Cross Currency Basis Swap'"/>
					<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[1]/fpml:resetDates">2</xsl:when>
					<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[1]/fpml:calculationPeriodAmount/fpml:calculation/fpml:inflationRateCalculation/fpml:inflationLag">2</xsl:when>
					<xsl:otherwise>1</xsl:otherwise>
				</xsl:choose>
			</xsl:variable>
			<xsl:variable name="floatingLeg2">
				<xsl:choose>
					<!-- Occurs in Single Currency Basis Swap and Cross Currency Basis Swap products -->
					<xsl:when test="$productType != 'Single Currency Basis Swap' and $productType != 'Cross Currency Basis Swap'"/>
					<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[1][@id='floatingLeg2']">1</xsl:when>
					<xsl:otherwise>2</xsl:otherwise>
				</xsl:choose>
				<xsl:if test="$productType='Cross Currency IRS'">
					<xsl:value-of select="$floatingLeg"/>
				</xsl:if>
			</xsl:variable>
			<xsl:variable name="floatingLegId" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/@id)"/>
			<xsl:variable name="fixedLegId" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/@id)"/>
			<xsl:variable name="floatingLegId2" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/@id)"/>
			<xsl:variable name="currency">
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='ZC Inflation Swap' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:currency"/>
					</xsl:when>
					<xsl:when test="$productType='FRA'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:fra/fpml:notional/fpml:currency"/>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:currency"/>
					</xsl:when>
					<xsl:when test="$productType='Cross Currency IRS'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:currency"/>
					</xsl:when>
				</xsl:choose>
			</xsl:variable>
			<xsl:variable name="referenceCurrency">
				<xsl:choose>
					<xsl:when test="$productType='Cross Currency Basis Swap'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:referenceCurrency"/>
					</xsl:when>
					<xsl:when test="$productType='Cross Currency IRS'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:referenceCurrency"/>
					</xsl:when>
					<xsl:otherwise>
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:referenceCurrency"/>
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbSettlementProvision/fpml:swbNonDeliverableSettlement/fpml:swbReferenceCurrency"/>
					</xsl:otherwise>
				</xsl:choose>
			</xsl:variable>
			<BrokerSubmitted>true</BrokerSubmitted>
			<BrokerTradeId>
				<xsl:value-of select="/fpml:SWBML/fpml:swbHeader/fpml:swbBrokerTradeId"/>
			</BrokerTradeId>
			<TotalLegs/>
			<BrokerLegId>
				<xsl:value-of select="/fpml:SWBML/fpml:swbHeader/fpml:swbBrokerLegId"/>
			</BrokerLegId>
			<StrategyType/>
			<StrategyComment/>
			<BrokerTradeVersionId>
				<xsl:value-of select="/fpml:SWBML/fpml:swbHeader/fpml:swbBrokerTradeVersionId"/>
			</BrokerTradeVersionId>
			<LinkedTradeId/>
			<TradeSource>
				<xsl:choose>
					<xsl:when test="/fpml:SWBML/fpml:swbHeader/fpml:swbTradeSource">
						<xsl:value-of select="/fpml:SWBML/fpml:swbHeader/fpml:swbTradeSource"/>
					</xsl:when>
					<xsl:otherwise>Voice</xsl:otherwise>
				</xsl:choose>
			</TradeSource>
			<MessageText>
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbMessageText"/>
			</MessageText>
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
			<PrimeBrokerTrade>
				<xsl:value-of select="string(boolean(/fpml:SWBML/fpml:swbGiveUp))"/>
			</PrimeBrokerTrade>
			<ReversePrimeBrokerLegalEntities>
				<xsl:if test="/fpml:SWBML/fpml:swbGiveUp">
					<xsl:value-of select="string(boolean(string(/fpml:SWBML//fpml:swbCustomerTransaction/fpml:swbCustomer/@href)='partyA'))"/>
				</xsl:if>
			</ReversePrimeBrokerLegalEntities>
			<xsl:apply-templates select="/fpml:SWBML/fpml:swbHeader/fpml:swbRecipient"/>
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
			<!-- If its a regular broker deal, then assumption here is that is no need for parties C and D which is only applicable for a PB deal-->
			<PartyCId>
				<xsl:choose>
					<xsl:when test="/fpml:SWBML/fpml:swbGiveUp">
						<xsl:attribute name="id"><xsl:value-of select="$partyC"/></xsl:attribute>
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=$partyC]/fpml:partyId"/>
					</xsl:when>
					<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbClientFund">
						<xsl:attribute name="id"><xsl:value-of select="$partyC"/></xsl:attribute>
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbClientFund/fpml:partyId"/>
					</xsl:when>
				</xsl:choose>
			</PartyCId>
			<PartyCName>
				<xsl:choose>
					<xsl:when test="/fpml:SWBML/fpml:swbGiveUp">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=$partyC]/fpml:partyName"/>
					</xsl:when>
					<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbClientFund">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbClientFund/fpml:partyName"/>
					</xsl:when>
				</xsl:choose>
			</PartyCName>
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
			<PartyGId>
				<xsl:if test="/fpml:SWBML/fpml:swbGiveUp">
					<xsl:attribute name="id"><xsl:value-of select="$partyG"/></xsl:attribute>
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=$partyG]/fpml:partyId"/>
				</xsl:if>
			</PartyGId>
			<PartyGName>
				<xsl:if test="/fpml:SWBML/fpml:swbGiveUp">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=$partyG]/fpml:partyName"/>
				</xsl:if>
			</PartyGName>
			<NominalTerm>
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbProductTerm/fpml:periodMultiplier"/>
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbProductTerm/fpml:period"/>
			</NominalTerm>
			<FixedRatePayer>
				<xsl:variable name="fixedPayer">
					<xsl:choose>
						<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='ZC Inflation Swap' or $productType='Cross Currency IRS'">
							<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:payerPartyReference/@href"/>
						</xsl:when>
						<xsl:when test="$productType='FRA'">
							<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:fra/fpml:buyerPartyReference/@href"/>
						</xsl:when>
						<xsl:when test="$productType='CapFloor'">
							<!-- cap/floor floating stream receiver is fixed rate payer (option buyer) -->
							<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:receiverPartyReference/@href"/>
						</xsl:when>
						<xsl:when test="$productType='Swaption'">
							<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swaption/fpml:buyerPartyReference/@href"/>
						</xsl:when>
					</xsl:choose>
				</xsl:variable>
				<xsl:choose>
					<xsl:when test="$fixedPayer='partyA'">A</xsl:when>
					<xsl:when test="$fixedPayer='partyB'">B</xsl:when>
					<xsl:otherwise>???</xsl:otherwise>
				</xsl:choose>
			</FixedRatePayer>
			<!--this has been added for Basis swaps as there is no fixed leg so we need another reference, this will refer to floatingLeg rather than floatingLeg2-->
			<FloatingRatePayer>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
					<xsl:variable name="floatingPayer" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:payerPartyReference/@href)"/>
					<xsl:choose>
						<xsl:when test="$floatingPayer='partyA'">A</xsl:when>
						<xsl:when test="$floatingPayer='partyB'">B</xsl:when>
						<xsl:otherwise>???</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</FloatingRatePayer>
			<TradeDate>
				<xsl:call-template name="formatDate">
					<xsl:with-param name="date" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:tradeHeader/fpml:tradeDate)"/>
				</xsl:call-template>
			</TradeDate>
			<StartDate>
				<xsl:variable name="startDate">
					<xsl:choose>
						<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption'  or $productType='ZC Inflation Swap' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
							<xsl:call-template name="formatDate">
								<xsl:with-param name="date" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:unadjustedDate)"/>
							</xsl:call-template>
						</xsl:when>
						<xsl:when test="$productType='FRA'">
							<xsl:call-template name="formatDate">
								<xsl:with-param name="date" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:fra/fpml:adjustedEffectiveDate)"/>
							</xsl:call-template>
						</xsl:when>
						<xsl:when test="$productType='CapFloor'">
							<xsl:call-template name="formatDate">
								<xsl:with-param name="date" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:unadjustedDate)"/>
							</xsl:call-template>
						</xsl:when>
					</xsl:choose>
				</xsl:variable>
				<xsl:value-of select="$startDate"/>
			</StartDate>
			<EndDate>
				<xsl:variable name="endDate">
					<xsl:choose>
						<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='ZC Inflation Swap' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
							<xsl:call-template name="formatDate">
								<xsl:with-param name="date" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:terminationDate/fpml:unadjustedDate)"/>
							</xsl:call-template>
						</xsl:when>
						<xsl:when test="$productType='FRA'">
							<xsl:call-template name="formatDate">
								<xsl:with-param name="date" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:fra/fpml:adjustedTerminationDate)"/>
							</xsl:call-template>
						</xsl:when>
						<xsl:when test="$productType='CapFloor'">
							<xsl:call-template name="formatDate">
								<xsl:with-param name="date" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodDates/fpml:terminationDate/fpml:unadjustedDate)"/>
							</xsl:call-template>
						</xsl:when>
					</xsl:choose>
				</xsl:variable>
				<xsl:value-of select="$endDate"/>
			</EndDate>
			<xsl:variable name="termPeriodMultiplier" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbProductTerm/fpml:periodMultiplier)"/>
			<xsl:variable name="termPeriod" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbProductTerm/fpml:period)"/>
			<xsl:variable name="fixPayFreqPeriod" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:paymentDates/fpml:paymentFrequency/fpml:period)"/>
			<xsl:variable name="start" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:unadjustedDate)"/>
			<xsl:variable name="end" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:terminationDate/fpml:unadjustedDate)"/>
			<xsl:variable name="isTermUnder1Y">
				<xsl:choose>
					<xsl:when test="((number(substring($end,1,4)))=(number(substring($start,1,4))))">
						<xsl:choose>
							<xsl:when test="(number(substring($start,6,2))&lt;number(substring($end,6,2)))">1</xsl:when>
							<xsl:when test="(number(substring($start,6,2))=number(substring($end,6,2))) and (number(substring($start,9,2)) &lt; number(substring($end,9,2)))">1</xsl:when>
							<xsl:otherwise>0</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:otherwise>
						<xsl:if test="((number(substring($end,1,4)) - number(substring($start,1,4)))=1)">
							<xsl:choose>
								<xsl:when test="(number(substring($end,6,2))&lt;number(substring($start,6,2)))">1</xsl:when>
								<xsl:when test="(number(substring($end,6,2))=number(substring($start,6,2))) and (number(substring($end,9,2)) &lt; number(substring($start,9,2)))">1</xsl:when>
								<xsl:otherwise>0</xsl:otherwise>
							</xsl:choose>
						</xsl:if>
					</xsl:otherwise>
				</xsl:choose>
			</xsl:variable>
			<FixedPaymentFreq>
				<xsl:choose>
					<xsl:when test="$productType='OIS'">
						<xsl:choose>
							<xsl:when test="$termPeriod = 'W' or ($isTermUnder1Y=1 and $fixPayFreqPeriod = 'Y')">1T</xsl:when>
							<xsl:otherwise>
								<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:paymentDates/fpml:paymentFrequency/fpml:periodMultiplier"/>
								<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:paymentDates/fpml:paymentFrequency/fpml:period"/>
							</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:otherwise>
						<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='Swaption' or $productType='ZC Inflation Swap' or $productType='Cross Currency IRS'">
							<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:paymentDates/fpml:paymentFrequency/fpml:periodMultiplier"/>
							<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:paymentDates/fpml:paymentFrequency/fpml:period"/>
						</xsl:if>
					</xsl:otherwise>
				</xsl:choose>
			</FixedPaymentFreq>
			<FloatPaymentFreq>
				<xsl:choose>
					<xsl:when test="$productType='OIS'">
						<xsl:choose>
							<xsl:when test="$termPeriod = 'W' or ($isTermUnder1Y=1 and $fixPayFreqPeriod = 'Y')">1T</xsl:when>
							<xsl:otherwise>
								<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:paymentDates/fpml:paymentFrequency/fpml:periodMultiplier"/>
								<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:paymentDates/fpml:paymentFrequency/fpml:period"/>
							</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:otherwise>
						<xsl:choose>
							<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType = 'Swaption' or $productType='ZC Inflation Swap' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
								<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:paymentDates/fpml:paymentFrequency/fpml:periodMultiplier"/>
								<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:paymentDates/fpml:paymentFrequency/fpml:period"/>
							</xsl:when>
							<xsl:when test="$productType='CapFloor'">
								<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:paymentDates/fpml:paymentFrequency/fpml:periodMultiplier"/>
								<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:paymentDates/fpml:paymentFrequency/fpml:period"/>
							</xsl:when>
						</xsl:choose>
					</xsl:otherwise>
				</xsl:choose>
			</FloatPaymentFreq>
			<FloatPaymentFreq_2>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:paymentDates/fpml:paymentFrequency/fpml:periodMultiplier"/>
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:paymentDates/fpml:paymentFrequency/fpml:period"/>
				</xsl:if>
			</FloatPaymentFreq_2>
			<FloatRollFreq>
				<xsl:choose>
					<xsl:when test="$productType='OIS'">
						<xsl:choose>
							<xsl:when test="$termPeriod = 'W' or ($isTermUnder1Y=1 and $fixPayFreqPeriod = 'Y')">1T</xsl:when>
							<xsl:otherwise>
								<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:periodMultiplier"/>
								<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:period"/>
							</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:otherwise>
						<xsl:choose>
							<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType = 'Swaption' or $productType='ZC Inflation Swap' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
								<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:periodMultiplier"/>
								<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:period"/>
							</xsl:when>
							<xsl:when test="$productType='CapFloor'">
								<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:periodMultiplier"/>
								<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:period"/>
							</xsl:when>
						</xsl:choose>
					</xsl:otherwise>
				</xsl:choose>
			</FloatRollFreq>
			<FloatRollFreq_2>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:periodMultiplier"/>
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:period"/>
				</xsl:if>
			</FloatRollFreq_2>
			<RollsType>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='ZC Inflation Swap' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
						<xsl:variable name="rollConvention" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:rollConvention)"/>
						<xsl:choose>
							<xsl:when test="starts-with($rollConvention,'IMM')">IMM</xsl:when>
							<xsl:otherwise>Standard</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:variable name="rollConvention" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:rollConvention)"/>
						<xsl:choose>
							<xsl:when test="starts-with($rollConvention,'IMM')">IMM</xsl:when>
							<xsl:otherwise>Standard</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
				</xsl:choose>
			</RollsType>
			<RollsMethod>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' and ($currency='AUD' or $currency='NZD')">
					<xsl:variable name="rollConvention" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:rollConvention)"/>
					<xsl:choose>
						<xsl:when test="starts-with($rollConvention,'IMM') and string-length($rollConvention)=6">
							<xsl:value-of select="substring($rollConvention,4,3)"/>
						</xsl:when>
						<xsl:when test="$rollConvention='IMM'">CME</xsl:when>
					</xsl:choose>
				</xsl:if>
			</RollsMethod>
			<RollDay>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='CapFloor' or $productType='ZC Inflation Swap' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:choose>
						<xsl:when test="$productType='OIS'">
							<xsl:variable name="fixPayFreq">
								<xsl:choose>
									<xsl:when test="$termPeriod = 'W' or ($isTermUnder1Y=1 and $fixPayFreqPeriod = 'Y')">1T</xsl:when>
									<xsl:otherwise>
										<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:paymentDates/fpml:paymentFrequency/fpml:periodMultiplier"/>
										<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:paymentDates/fpml:paymentFrequency/fpml:period"/>
									</xsl:otherwise>
								</xsl:choose>
							</xsl:variable>
							<xsl:choose>
								<xsl:when test="$fixPayFreq='1T'">NONE</xsl:when>
								<xsl:otherwise>
									<xsl:variable name="rollConvention" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:rollConvention)"/>
									<xsl:choose>
										<xsl:when test="starts-with($rollConvention,'IMM')">IMM</xsl:when>
										<xsl:otherwise>
											<xsl:value-of select="$rollConvention"/>
										</xsl:otherwise>
									</xsl:choose>
								</xsl:otherwise>
							</xsl:choose>
						</xsl:when>
						<xsl:when test="$productType='CapFloor'">
							<xsl:variable name="rollConvention" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:rollConvention)"/>
							<xsl:choose>
								<xsl:when test="starts-with($rollConvention,'IMM')">IMM</xsl:when>
								<xsl:otherwise>
									<xsl:value-of select="$rollConvention"/>
								</xsl:otherwise>
							</xsl:choose>
						</xsl:when>
						<xsl:otherwise>
							<xsl:variable name="rollConvention" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:rollConvention)"/>
							<xsl:choose>
								<xsl:when test="starts-with($rollConvention,'IMM')">IMM</xsl:when>
								<xsl:otherwise>
									<xsl:value-of select="$rollConvention"/>
								</xsl:otherwise>
							</xsl:choose>
						</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</RollDay>
			<MonthEndRolls>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='CapFloor' or $productType='ZC Inflation Swap' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:variable name="rollConvention">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:rollConvention"/>
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:rollConvention"/>
					</xsl:variable>
					<xsl:value-of select="string(boolean($rollConvention='EOM'))"/>
				</xsl:if>
			</MonthEndRolls>
			<!-- CDS elements begin -->
			<FirstPeriodStartDate/>
			<FirstPaymentDate/>
			<LastRegularPaymentDate/>
			<!-- CDS elements end -->
			<FixedRate>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='ZC Inflation Swap' or $productType='Cross Currency IRS'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:fixedRateSchedule/fpml:initialValue"/>
					</xsl:when>
					<xsl:when test="$productType='FRA'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:fra/fpml:fixedRate"/>
					</xsl:when>
				</xsl:choose>
			</FixedRate>
			<initialPoints/>
			<quotationStyle/>
			<RecoveryRate/>
			<FixedSettlement/>
			<Strike>
				<xsl:choose>
					<xsl:when test="$productType='CapFloor'">
						<xsl:choose>
							<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:capRateSchedule">
								<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:capRateSchedule/fpml:initialValue"/>
							</xsl:when>
							<xsl:otherwise>
								<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:floorRateSchedule/fpml:initialValue"/>
							</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:when test="$productType='Swaption'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swaption/fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:fixedRateSchedule/fpml:initialValue"/>
					</xsl:when>
				</xsl:choose>
			</Strike>
			<StrikePercentage/>
			<StrikeDate/>
			<Currency>
				<xsl:value-of select="$currency"/>
			</Currency>
			<Currency_2>
				<xsl:if test="$productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:choose>
						<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule">
							<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:currency"/>
						</xsl:when>
						<xsl:otherwise>
							<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:fxLinkedNotionalSchedule/fpml:varyingNotionalCurrency"/>
						</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</Currency_2>
			<Notional>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='ZC Inflation Swap' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:initialValue"/>
					</xsl:when>
					<xsl:when test="$productType='FRA'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:fra/fpml:notional/fpml:amount"/>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:initialValue"/>
					</xsl:when>
					<xsl:when test="$productType='Cross Currency IRS'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:initialValue"/>
					</xsl:when>
				</xsl:choose>
			</Notional>
			<Notional_2>
				<xsl:if test="$productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:initialValue"/>
				</xsl:if>
			</Notional_2>
			<InitialNotional>
				<xsl:if test="$productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:fxLinkedNotionalSchedule//fpml:initialValue"/>
				</xsl:if>
			</InitialNotional>
			<FixedAmount>
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodAmount/fpml:knownAmountSchedule/fpml:initialValue"/>
			</FixedAmount>
			<FixedAmountCurrency>
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodAmount/fpml:knownAmountSchedule/fpml:currency"/>
			</FixedAmountCurrency>
			<FixedDayBasis>
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:dayCountFraction"/>
			</FixedDayBasis>
			<FloatDayBasis>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='ZC Inflation Swap' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:dayCountFraction"/>
					</xsl:when>
					<xsl:when test="$productType='FRA'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:fra/fpml:dayCountFraction"/>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:dayCountFraction"/>
					</xsl:when>
				</xsl:choose>
			</FloatDayBasis>
			<FloatDayBasis_2>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:dayCountFraction"/>
				</xsl:if>
			</FloatDayBasis_2>
			<FixedConvention>
				<xsl:value-of select="substring(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:paymentDates/fpml:paymentDatesAdjustments/fpml:businessDayConvention,1,4)"/>
			</FixedConvention>
			<FixedCalcPeriodDatesConvention>
				<xsl:if test="$productType='OIS' or $productType='SingleCurrencyInterestRateSwap'">
					<xsl:value-of select="substring(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodDates/ fpml:calculationPeriodDatesAdjustments/fpml:businessDayConvention,1,4)"/>
				</xsl:if>
			</FixedCalcPeriodDatesConvention>
			<FixedTerminationDateConvention>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='Cross Currency IRS'">
					<xsl:value-of select=" substring(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodDates/fpml:terminationDate/fpml:dateAdjustments/fpml:businessDayConvention,1,4)"/>
				</xsl:if>
			</FixedTerminationDateConvention>
			<FloatConvention>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='ZC Inflation Swap' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
						<xsl:value-of select="substring(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:paymentDates/fpml:paymentDatesAdjustments/fpml:businessDayConvention,1,4)"/>
					</xsl:when>
					<xsl:when test="$productType='FRA'">
						<xsl:value-of select="substring(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:fra/fpml:paymentDate/fpml:dateAdjustments/fpml:businessDayConvention,1,4)"/>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:value-of select="substring(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:paymentDates/fpml:paymentDatesAdjustments/fpml:businessDayConvention,1,4)"/>
					</xsl:when>
				</xsl:choose>
			</FloatConvention>
			<FloatCalcPeriodDatesConvention>
				<xsl:if test="$productType='OIS' or $productType='SingleCurrencyInterestRateSwap'">
					<xsl:value-of select="substring(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/ fpml:calculationPeriodDatesAdjustments/fpml:businessDayConvention,1,4)"/>
				</xsl:if>
			</FloatCalcPeriodDatesConvention>
			<FloatTerminationDateConvention>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
					<xsl:value-of select=" substring(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:terminationDate/fpml:dateAdjustments/fpml:businessDayConvention,1,4)"/>
				</xsl:if>
			</FloatTerminationDateConvention>
			<FloatConvention_2>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:value-of select="substring(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:paymentDates/fpml:paymentDatesAdjustments/fpml:businessDayConvention,1,4)"/>
				</xsl:if>
			</FloatConvention_2>
			<FloatTerminationDateConvention_2>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:value-of select=" substring(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodDates/fpml:terminationDate/fpml:dateAdjustments/fpml:businessDayConvention,1,4)"/>
				</xsl:if>
			</FloatTerminationDateConvention_2>
			<FloatingRateIndex>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:floatingRateIndex"/>
					</xsl:when>
					<xsl:when test="$productType='FRA'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:fra/fpml:floatingRateIndex"/>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:floatingRateIndex"/>
					</xsl:when>
					<xsl:when test="$productType='ZC Inflation Swap'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:inflationRateCalculation/fpml:floatingRateIndex"/>
					</xsl:when>
				</xsl:choose>
			</FloatingRateIndex>
			<FloatingRateIndex_2>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:floatingRateIndex"/>
				</xsl:if>
			</FloatingRateIndex_2>
			<InflationLag>
				<xsl:if test="$productType='ZC Inflation Swap'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:inflationRateCalculation/fpml:inflationLag/fpml:periodMultiplier"/>
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:inflationRateCalculation/fpml:inflationLag/fpml:period"/>
				</xsl:if>
			</InflationLag>
			<IndexSource>
				<xsl:if test="$productType='ZC Inflation Swap'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:inflationRateCalculation/fpml:indexSource"/>
				</xsl:if>
			</IndexSource>
			<InterpolationMethod>
				<xsl:if test="$productType='ZC Inflation Swap'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:inflationRateCalculation/fpml:interpolationMethod"/>
				</xsl:if>
			</InterpolationMethod>
			<InitialIndexLevel>
				<xsl:if test="$productType='ZC Inflation Swap'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:inflationRateCalculation/fpml:initialIndexLevel"/>
				</xsl:if>
			</InitialIndexLevel>
			<RelatedBond>
				<xsl:if test="$productType='ZC Inflation Swap'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:additionalTerms/fpml:bondReference/fpml:bond/fpml:instrumentId"/>
				</xsl:if>
			</RelatedBond>
			<IndexTenor1>
				<xsl:choose>
					<xsl:when test="$productType='FRA'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:fra/fpml:indexTenor[1]/fpml:periodMultiplier"/>
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:fra/fpml:indexTenor[1]/fpml:period"/>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:stubCalculationPeriodAmount//fpml:floatingRate/fpml:indexTenor/fpml:periodMultiplier"/>
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:stubCalculationPeriodAmount//fpml:floatingRate/fpml:indexTenor/fpml:period"/>
					</xsl:when>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' and /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbFrontAndBackStubs">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:initialStub/fpml:floatingRate[1]/fpml:indexTenor/fpml:periodMultiplier"/>
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:initialStub/fpml:floatingRate[1]/fpml:indexTenor/fpml:period"/>
					</xsl:when>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[1]/fpml:indexTenor/fpml:periodMultiplier"/>
												<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[1]/fpml:indexTenor/fpml:period"/>
					</xsl:when>
				</xsl:choose>
			</IndexTenor1>
			<IndexTenor1_2>
				<xsl:if test="$productType = 'Single Currency Basis Swap' or $productType = 'Cross Currency Basis Swap' or $productType = 'Cross Currency IRS'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[1]/fpml:indexTenor/fpml:periodMultiplier"/>
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[1]/fpml:indexTenor/fpml:period"/>
				</xsl:if>
			</IndexTenor1_2>
			<LinearInterpolation>
				<xsl:choose>
					<xsl:when test="$productType='FRA'">
						<xsl:value-of select="string(boolean(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:fra/fpml:indexTenor[2]))"/>					
					</xsl:when>
					<xsl:when test="$productType='CapFloor' and /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:stubCalculationPeriodAmount//fpml:floatingRate[1]">
						<xsl:value-of select="string(boolean(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:stubCalculationPeriodAmount//fpml:floatingRate[2]))"/>
					</xsl:when>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' and /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbFrontAndBackStubs and /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:initialStub/fpml:floatingRate[1]">
						<xsl:value-of select="string(boolean(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:initialStub/fpml:floatingRate[2]))"/>
					</xsl:when>
					<xsl:when test="($productType='SingleCurrencyInterestRateSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap') and /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[1]">
						<xsl:value-of select="string(boolean(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[2]))"/>
					</xsl:when>
				</xsl:choose>
			</LinearInterpolation>
			<LinearInterpolation_2>
			<xsl:choose>
					<xsl:when test="($productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS') and /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[1]">
					<xsl:value-of select="string(boolean(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[2]))"/>
				</xsl:when>
				</xsl:choose>
			</LinearInterpolation_2>
			<NoStubLinearInterpolation>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
						<!-- not applicable for OIS -->
						<xsl:value-of select="string(boolean(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbNoStubLinearInterpolation[@href=$floatingLegId]))"/>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<!-- not applicable for OIS -->
						<xsl:variable name="capFloorFloatingLegId" select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/@id"/>
						<xsl:value-of select="string(boolean(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbNoStubLinearInterpolation[@href=$capFloorFloatingLegId]))"/>
					</xsl:when>
				</xsl:choose>
			</NoStubLinearInterpolation>
			<NoStubLinearInterpolation2>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<!-- not applicable for OIS -->
					<xsl:value-of select="string(boolean(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbNoStubLinearInterpolation[@href=$floatingLegId2]))"/>
				</xsl:if>
			</NoStubLinearInterpolation2>
			<IndexTenor2>
				<xsl:choose>
					<xsl:when test="$productType='FRA'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:fra/fpml:indexTenor[2]/fpml:periodMultiplier"/>
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:fra/fpml:indexTenor[2]/fpml:period"/>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:capFloor/fpml:capFloorStream/fpml:stubCalculationPeriodAmount//fpml:floatingRate[2]/fpml:indexTenor/fpml:periodMultiplier"/>
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:capFloor/fpml:capFloorStream/fpml:stubCalculationPeriodAmount//fpml:floatingRate[2]/fpml:indexTenor/fpml:period"/>
					</xsl:when>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' and /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbFrontAndBackStubs">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:initialStub/fpml:floatingRate[2]/fpml:indexTenor/fpml:periodMultiplier"/>
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:initialStub/fpml:floatingRate[2]/fpml:indexTenor/fpml:period"/>
					</xsl:when>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[2]/fpml:indexTenor/fpml:periodMultiplier"/>
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[2]/fpml:indexTenor/fpml:period"/>
					</xsl:when>
				</xsl:choose>
			</IndexTenor2>
			<IndexTenor2_2>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[2]/fpml:indexTenor/fpml:periodMultiplier"/>
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[2]/fpml:indexTenor/fpml:period"/>
				</xsl:if>
			</IndexTenor2_2>
			<InitialInterpolationIndex>
				<xsl:choose>
					<xsl:when test="$productType='CapFloor' and count(/fpml:SWBML//fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:capFloor/fpml:capFloorStream/fpml:stubCalculationPeriodAmount//fpml:floatingRate)=2 and /fpml:SWBML//fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:capFloor/fpml:capFloorStream/fpml:stubCalculationPeriodAmount//fpml:floatingRate != /fpml:SWBML//fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:capFloor/fpml:capFloorStream/fpml:stubCalculationPeriodAmount//fpml:floatingRate[2]/fpml:floatingRateIndex">
						<xsl:value-of select="/fpml:SWBML//fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:capFloor/fpml:capFloorStream/fpml:stubCalculationPeriodAmount//fpml:floatingRate[1]/fpml:floatingRateIndex"/>
					</xsl:when>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' and /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbFrontAndBackStubs and count(/fpml:SWBML//fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:initialStub/fpml:floatingRate)=2 and /fpml:SWBML//fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:initialStub/fpml:floatingRate[1]/fpml:floatingRateIndex != /fpml:SWBML//fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:initialStub/fpml:floatingRate[2]/fpml:floatingRateIndex">
						<xsl:value-of select="/fpml:SWBML//fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:initialStub/fpml:floatingRate[1]/fpml:floatingRateIndex"/>
					</xsl:when>
					<xsl:when test="($productType='SingleCurrencyInterestRateSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap') and count(/fpml:SWBML//fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount//fpml:floatingRate)=2 and /fpml:SWBML//fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[1]/fpml:floatingRateIndex != /fpml:SWBML//fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[2]/fpml:floatingRateIndex">
						<xsl:value-of select="/fpml:SWBML//fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[1]/fpml:floatingRateIndex"/>
					</xsl:when>
				</xsl:choose>
			</InitialInterpolationIndex>
			<InitialInterpolationIndex_2>
				<xsl:if test="($productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS') and count(/fpml:SWBML//fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:stubCalculationPeriodAmount//fpml:floatingRate)=2 and /fpml:SWBML//fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[1]/fpml:floatingRateIndex != /fpml:SWBML//fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[2]/fpml:floatingRateIndex">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[1]/fpml:floatingRateIndex"/>
				</xsl:if>
			</InitialInterpolationIndex_2>
			<SpreadOverIndex>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='CapFloor' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
					<!-- not applicable for OIS -->
					<xsl:choose>
						<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:spreadSchedule/fpml:initialValue">
							<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:spreadSchedule/fpml:initialValue"/>
						</xsl:when>
						<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:spreadSchedule/fpml:initialValue">
							<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:spreadSchedule/fpml:initialValue"/>
						</xsl:when>
						<xsl:otherwise>0</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</SpreadOverIndex>
			<SpreadOverIndex_2>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:choose>
						<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:spreadSchedule/fpml:initialValue">
							<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:spreadSchedule/fpml:initialValue"/>
						</xsl:when>
						<xsl:otherwise>0</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
            </SpreadOverIndex_2>
            <FirstFixingRate>
                <xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
                    <!-- not applicable for OIS -->
                    <!-- stubRate if present takes precedence over initialRate -->
                    <xsl:choose>
                        <xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:initialStub/fpml:stubRate">
                            <!-- Front stub initialRate --> 
                            <xsl:variable name="initialRate" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:initialStub/fpml:stubRate)"/>
                            <xsl:choose>
                                <!-- ignore an initialRate of 0.  Treat the same as if initialRate was not specified -->
                                <xsl:when test="number($initialRate) = 0"/>
                                <xsl:otherwise> <xsl:value-of select="$initialRate"/> </xsl:otherwise>
                            </xsl:choose>                       
                        </xsl:when>
                        <xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:initialRate">
                            <!-- index initialRate (no stubs) -->
                            <xsl:variable name="initialRate" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:initialRate)"/>
                            <xsl:choose>
                                <!-- ignore an initialRate of 0.  Treat the same as if initialRate was not specified -->
                                <xsl:when test="number($initialRate) = 0"/>
                                <xsl:otherwise> <xsl:value-of select="$initialRate"/> </xsl:otherwise>
                            </xsl:choose>                       
                        </xsl:when>
                    </xsl:choose>
                </xsl:if>
            </FirstFixingRate>
            <FirstFixingRate_2>
                <xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
                    <xsl:choose>
                        <xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:stubCalculationPeriodAmount/fpml:initialStub/fpml:stubRate">
                            <!-- Front stub initialRate -->
                            <xsl:variable name="initialRate" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:stubCalculationPeriodAmount/fpml:initialStub/fpml:stubRate)"/>
                            <xsl:choose>
                                <!-- ignore an initialRate of 0.  Treat the same as if initialRate was not specified -->
                                <xsl:when test="number($initialRate) = 0"/>
                                <xsl:otherwise> <xsl:value-of select="$initialRate"/> </xsl:otherwise>
                            </xsl:choose>                       
                        </xsl:when>
                        <xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:initialRate">
                            <!-- index initialRate (no stubs) -->
                            <xsl:variable name="initialRate" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:initialRate)"/>
                            <xsl:choose>
                                <!-- ignore an initialRate of 0.  Treat the same as if initialRate was not specified -->
                                <xsl:when test="number($initialRate) = 0"/>
                                <xsl:otherwise> <xsl:value-of select="$initialRate"/> </xsl:otherwise>
                            </xsl:choose>                       
                        </xsl:when>
                    </xsl:choose>
                </xsl:if>
            </FirstFixingRate_2>
            <FixingDaysOffset>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='ZC Inflation Swap' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:resetDates/fpml:fixingDates/fpml:periodMultiplier"/>
					</xsl:when>
					<xsl:when test="$productType='FRA'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:fra/fpml:fixingDateOffset/fpml:periodMultiplier"/>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:resetDates/fpml:fixingDates/fpml:periodMultiplier"/>
					</xsl:when>
				</xsl:choose>
			</FixingDaysOffset>
			<FixingDaysOffset_2>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:resetDates/fpml:fixingDates/fpml:periodMultiplier"/>
				</xsl:if>
			</FixingDaysOffset_2>
			<FixingHolidayCentres>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
						<xsl:apply-templates select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:resetDates/fpml:fixingDates/fpml:businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:when>
					<xsl:when test="$productType='FRA'">
						<xsl:apply-templates select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:fra/fpml:fixingDateOffset/fpml:businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:apply-templates select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:resetDates/fpml:fixingDates/fpml:businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:when>
				</xsl:choose>
			</FixingHolidayCentres>
			<FixingHolidayCentres_2>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:apply-templates select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:resetDates/fpml:fixingDates/fpml:businessCenters">
						<xsl:sort select="."/>
					</xsl:apply-templates>
				</xsl:if>
			</FixingHolidayCentres_2>
			<ResetInArrears>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
						<xsl:value-of select="string(boolean(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:resetDates[fpml:resetRelativeTo='CalculationPeriodEndDate']))"/>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:value-of select="string(boolean(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:resetDates[fpml:resetRelativeTo='CalculationPeriodEndDate']))"/>
					</xsl:when>
				</xsl:choose>
			</ResetInArrears>
			<ResetInArrears_2>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:value-of select="string(boolean(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:resetDates[fpml:resetRelativeTo='CalculationPeriodEndDate']))"/>
				</xsl:if>
			</ResetInArrears_2>
			<FirstFixingDifferent>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='Swaption' or $productType='ZC Inflation Swap' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
					<xsl:value-of select="string(boolean(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:resetDates/fpml:initialFixingDate))"/>
				</xsl:if>
			</FirstFixingDifferent>
			<FirstFixingDifferent_2>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:value-of select="string(boolean(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:resetDates/fpml:initialFixingDate))"/>
				</xsl:if>
			</FirstFixingDifferent_2>
			<FirstFixingDaysOffset>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='Swaption' or $productType='ZC Inflation Swap' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:resetDates/fpml:initialFixingDate/fpml:periodMultiplier"/>
				</xsl:if>
			</FirstFixingDaysOffset>
			<FirstFixingDaysOffset_2>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:resetDates/fpml:initialFixingDate/fpml:periodMultiplier"/>
				</xsl:if>
			</FirstFixingDaysOffset_2>
			<FirstFixingHolidayCentres>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='ZC Inflation Swap' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
					<xsl:apply-templates select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:resetDates/fpml:initialFixingDate/fpml:businessCenters">
						<xsl:sort select="."/>
					</xsl:apply-templates>
				</xsl:if>
			</FirstFixingHolidayCentres>
			<FirstFixingHolidayCentres_2>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:apply-templates select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:resetDates/fpml:initialFixingDate/fpml:businessCenters">
						<xsl:sort select="."/>
					</xsl:apply-templates>
				</xsl:if>
			</FirstFixingHolidayCentres_2>
			<PaymentHolidayCentres>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='ZC Inflation Swap' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
						<xsl:apply-templates select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:paymentDates/fpml:paymentDatesAdjustments/fpml:businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:when>
					<xsl:when test="$productType='FRA'">
						<xsl:apply-templates select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:fra/fpml:paymentDate/fpml:dateAdjustments/fpml:businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:apply-templates select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:paymentDates/fpml:paymentDatesAdjustments/fpml:businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:when>
					<xsl:when test="$productType='Cross Currency IRS'">
						<xsl:apply-templates select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:paymentDates/fpml:paymentDatesAdjustments/fpml:businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:when>
				</xsl:choose>
			</PaymentHolidayCentres>
			<PaymentHolidayCentres_2>
				<xsl:choose>
					<xsl:when test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
						<xsl:apply-templates select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:paymentDates/fpml:paymentDatesAdjustments/fpml:businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:when>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap'">
						<xsl:apply-templates select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:paymentDates/fpml:paymentDatesAdjustments/fpml:businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:when>
				</xsl:choose>
			</PaymentHolidayCentres_2>
			<PaymentLag>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='CapFloor' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
						<xsl:choose>
							<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:paymentDates/fpml:paymentDaysOffset">
								<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:paymentDates/fpml:paymentDaysOffset/fpml:periodMultiplier"/>
							</xsl:when>
							<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:paymentDates/fpml:paymentDaysOffset">
								<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:paymentDates/fpml:paymentDaysOffset/fpml:periodMultiplier"/>
							</xsl:when>
							<xsl:otherwise>0</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:when test="$productType='Cross Currency IRS'">
						<xsl:choose>
							<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[@id='fixedLeg']/fpml:paymentDates/fpml:paymentDaysOffset">
								<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[@id='fixedLeg']/fpml:paymentDates/fpml:paymentDaysOffset/fpml:periodMultiplier"/>
							</xsl:when>
							<xsl:otherwise>0</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
				</xsl:choose>
			</PaymentLag>
			<PaymentLag_2>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:choose>
						<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:paymentDates/fpml:paymentDaysOffset">
							<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:paymentDates/fpml:paymentDaysOffset/fpml:periodMultiplier"/>
						</xsl:when>
						<xsl:otherwise>0</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</PaymentLag_2>
			<RollHolidayCentres>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='ZC Inflation Swap' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
						<xsl:choose>
							<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:calculationPeriodDatesAdjustments/fpml:businessDayConvention != 'NONE'">
								<xsl:apply-templates select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:calculationPeriodDatesAdjustments/fpml:businessCenters">
									<xsl:sort select="."/>
								</xsl:apply-templates>
							</xsl:when>
							<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:terminationDate/fpml:dateAdjustments/fpml:businessDayConvention != 'NONE'">
								<xsl:apply-templates select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:terminationDate/fpml:dateAdjustments/fpml:businessCenters">
									<xsl:sort select="."/>
								</xsl:apply-templates>
							</xsl:when>
							<xsl:otherwise>
								<xsl:apply-templates select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:dateAdjustments/fpml:businessCenters">
									<xsl:sort select="."/>
								</xsl:apply-templates>
							</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:apply-templates select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodDates/fpml:calculationPeriodDatesAdjustments/fpml:businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:when>
					<xsl:when test="$productType='Cross Currency IRS'">
						<xsl:apply-templates select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[@id='fixedLeg']/fpml:calculationPeriodDates/fpml:calculationPeriodDatesAdjustments/fpml:businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:when>
				</xsl:choose>
			</RollHolidayCentres>
			<RollHolidayCentres_2>
				<xsl:choose>
					<xsl:when test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
						<xsl:choose>
							<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodDates/fpml:calculationPeriodDatesAdjustments/fpml:businessDayConvention != 'NONE'">
								<xsl:apply-templates select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodDates/fpml:calculationPeriodDatesAdjustments/fpml:businessCenters">
									<xsl:sort select="."/>
								</xsl:apply-templates>
							</xsl:when>
							<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodDates/fpml:terminationDate/fpml:dateAdjustments/fpml:businessDayConvention != 'NONE'">
								<xsl:apply-templates select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodDates/fpml:terminationDate/fpml:dateAdjustments/fpml:businessCenters">
									<xsl:sort select="."/>
								</xsl:apply-templates>
							</xsl:when>
							<xsl:otherwise>
								<xsl:apply-templates select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:dateAdjustments/fpml:businessCenters">
									<xsl:sort select="."/>
								</xsl:apply-templates>
							</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap'">
						<xsl:apply-templates select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodDates/fpml:calculationPeriodDatesAdjustments/fpml:businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:when>
				</xsl:choose>
			</RollHolidayCentres_2>
			<AdjustFixedStartDate>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='ZC Inflation Swap' or $productType='OIS' or $productType='Swaption' or $productType='Cross Currency IRS'">
					<xsl:variable name="effDateBusDayConv" select="string(/fpml:SWBML//fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:dateAdjustments/fpml:businessDayConvention)"/>
					<xsl:choose>
						<xsl:when test="$effDateBusDayConv='NONE'">false</xsl:when>
						<xsl:otherwise>true</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</AdjustFixedStartDate>
			<AdjustFloatStartDate>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='ZC Inflation Swap' or $productType='OIS' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
						<xsl:variable name="effDateBusDayConv" select="string(/fpml:SWBML//fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:dateAdjustments/fpml:businessDayConvention)"/>
						<xsl:choose>
							<xsl:when test="$effDateBusDayConv='NONE'">false</xsl:when>
							<xsl:otherwise>true</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:variable name="effDateBusDayConv" select="string(/fpml:SWBML//fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:dateAdjustments/fpml:businessDayConvention)"/>
						<xsl:choose>
							<xsl:when test="$effDateBusDayConv='NONE'">false</xsl:when>
							<xsl:otherwise>true</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
				</xsl:choose>
			</AdjustFloatStartDate>
			<AdjustFloatStartDate_2>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:variable name="effDateBusDayConv2" select="string(/fpml:SWBML//fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:dateAdjustments/fpml:businessDayConvention)"/>
					<xsl:choose>
						<xsl:when test="$effDateBusDayConv2='NONE'">false</xsl:when>
						<xsl:otherwise>true</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</AdjustFloatStartDate_2>
			<AdjustRollEnd>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='CapFloor' or $productType='ZC Inflation Swap' or $productType='Cross Currency IRS'">
					<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='ZC Inflation Swap' or $productType='Cross Currency IRS'">
						<xsl:variable name="fixedCalcPeriodBusDayConv" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodDates/fpml:calculationPeriodDatesAdjustments/fpml:businessDayConvention)"/>
						<xsl:choose>
							<xsl:when test="$fixedCalcPeriodBusDayConv='NONE'">false</xsl:when>
							<xsl:otherwise>true</xsl:otherwise>
						</xsl:choose>
					</xsl:if>
				</xsl:if>
			</AdjustRollEnd>
			<AdjustFloatRollEnd>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency IRS' or $productType='Cross Currency Basis Swap'">
						<xsl:choose>
							<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:calculationPeriodDatesAdjustments/fpml:businessDayConvention = 'NONE'">false</xsl:when>
							<xsl:otherwise>true</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:choose>
							<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodDates/fpml:calculationPeriodDatesAdjustments/fpml:businessDayConvention = 'NONE'">false</xsl:when>
							<xsl:otherwise>true</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
				</xsl:choose>
			</AdjustFloatRollEnd>
			<AdjustFloatRollEnd_2>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:choose>
						<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodDates/fpml:calculationPeriodDatesAdjustments/fpml:businessDayConvention = 'NONE'">false</xsl:when>
						<xsl:otherwise>true</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</AdjustFloatRollEnd_2>
			<AdjustFixedFinalRollEnd>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='ZC Inflation Swap' or $productType='Cross Currency IRS'">
					<xsl:variable name="termDateBusDayConv" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodDates/fpml:terminationDate/fpml:dateAdjustments/fpml:businessDayConvention)"/>
					<xsl:choose>
						<xsl:when test="$termDateBusDayConv='NONE'">false</xsl:when>
						<xsl:otherwise>true</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</AdjustFixedFinalRollEnd>
			<AdjustFinalRollEnd>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='ZC Inflation Swap' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
						<xsl:variable name="termDateBusDayConv" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:terminationDate/fpml:dateAdjustments/fpml:businessDayConvention)"/>
						<xsl:choose>
							<xsl:when test="$termDateBusDayConv='NONE'">false</xsl:when>
							<xsl:otherwise>true</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:variable name="termDateBusDayConv" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodDates/fpml:terminationDate/fpml:dateAdjustments/fpml:businessDayConvention)"/>
						<xsl:choose>
							<xsl:when test="$termDateBusDayConv='NONE'">false</xsl:when>
							<xsl:otherwise>true</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
				</xsl:choose>
			</AdjustFinalRollEnd>
			<AdjustFinalRollEnd_2>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:variable name="termDateBusDayConv2" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodDates/fpml:terminationDate/fpml:dateAdjustments/fpml:businessDayConvention)"/>
					<xsl:choose>
						<xsl:when test="$termDateBusDayConv2='NONE'">false</xsl:when>
						<xsl:otherwise>true</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</AdjustFinalRollEnd_2>
			<CompoundingMethod>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
						<!-- not applicable for OIS -->
						<xsl:variable name="compoundingMethod" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:compoundingMethod)"/>
						<xsl:choose>
							<xsl:when test="$compoundingMethod='Flat'">F</xsl:when>
							<!-- Flat -->
							<xsl:when test="$compoundingMethod='Straight'">S</xsl:when>
							<!-- Straight-->
							<xsl:when test="$compoundingMethod='SpreadExclusive'">E</xsl:when>
							<!-- SpreadExclusive-->
							<xsl:otherwise>N</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:variable name="compoundingMethod" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:compoundingMethod)"/>
						<xsl:choose>
							<xsl:when test="$compoundingMethod='Flat'">F</xsl:when>
							<!-- Flat -->
							<xsl:when test="$compoundingMethod='Straight'">S</xsl:when>
							<!-- Straight-->
							<xsl:when test="$compoundingMethod='SpreadExclusive'">E</xsl:when>
							<!-- SpreadExclusive-->
							<xsl:otherwise>N</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
				</xsl:choose>
			</CompoundingMethod>
			<CompoundingMethod_2>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:variable name="compoundingMethod2" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:compoundingMethod)"/>
					<xsl:choose>
						<xsl:when test="$compoundingMethod2='Flat'">F</xsl:when>
						<!-- Flat  -->
						<xsl:when test="$compoundingMethod2='Straight'">S</xsl:when>
						<!-- Straight -->
						<xsl:when test="$compoundingMethod2='SpreadExclusive'">E</xsl:when>
						<!-- SpreadExclusive-->
						<xsl:otherwise>N</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</CompoundingMethod_2>
			<AveragingMethod>
				<xsl:if test="$productType='Single Currency Basis Swap'">
					<xsl:variable name="averagingMethod" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:averagingMethod)"/>
					<xsl:choose>
						<xsl:when test="$averagingMethod='Unweighted'">U</xsl:when>
						<xsl:when test="$averagingMethod='Weighted'">W</xsl:when>
						<xsl:otherwise>N</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</AveragingMethod>
			<AveragingMethod_2>
				<xsl:if test="$productType='Single Currency Basis Swap'">
					<xsl:variable name="averagingMethod2" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:averagingMethod)"/>
					<xsl:choose>
						<xsl:when test="$averagingMethod2='Unweighted'">U</xsl:when>
						<xsl:when test="$averagingMethod2='Weighted'">W</xsl:when>
						<xsl:otherwise>N</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</AveragingMethod_2>
			<FloatingRateMultiplier>
				<xsl:if test="$productType='Single Currency Basis Swap'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:floatingRateMultiplierSchedule/fpml:initialValue"/>
				</xsl:if>
			</FloatingRateMultiplier>
			<FloatingRateMultiplier_2>
				<xsl:if test="$productType='Single Currency Basis Swap'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:floatingRateMultiplierSchedule/fpml:initialValue"/>
				</xsl:if>
			</FloatingRateMultiplier_2>
			<DesignatedMaturity>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:indexTenor/fpml:periodMultiplier"/>
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:indexTenor/fpml:period"/>
				</xsl:if>
				<xsl:if test="$productType='CapFloor'">
                    <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:indexTenor/fpml:periodMultiplier"/>
                <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:indexTenor/fpml:period"/>
                </xsl:if>
			</DesignatedMaturity>
			<DesignatedMaturity_2>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:indexTenor/fpml:periodMultiplier"/>
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:indexTenor/fpml:period"/>
				</xsl:if>
			</DesignatedMaturity_2>
			<ResetFreq>
				<xsl:if test="$productType='Single Currency Basis Swap'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:resetDates/fpml:resetFrequency/fpml:periodMultiplier"/>
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:resetDates/fpml:resetFrequency/fpml:period"/>
				</xsl:if>
			</ResetFreq>
			<ResetFreq_2>
				<xsl:if test="$productType='Single Currency Basis Swap'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:resetDates/fpml:resetFrequency/fpml:periodMultiplier"/>
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:resetDates/fpml:resetFrequency/fpml:period"/>
				</xsl:if>
			</ResetFreq_2>
			<WeeklyRollConvention>
				<xsl:if test="$productType='Single Currency Basis Swap'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:resetDates/fpml:resetFrequency/fpml:weeklyRollConvention"/>
				</xsl:if>
			</WeeklyRollConvention>
			<WeeklyRollConvention_2>
				<xsl:if test="$productType='Single Currency Basis Swap'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:resetDates/fpml:resetFrequency/fpml:weeklyRollConvention"/>
				</xsl:if>
			</WeeklyRollConvention_2>
			<RateCutOffDays>
				<xsl:if test="$productType='Single Currency Basis Swap'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:resetDates/fpml:rateCutOffDaysOffset/fpml:periodMultiplier"/>
				</xsl:if>
			</RateCutOffDays>
			<RateCutOffDays_2>
				<xsl:if test="$productType='Single Currency Basis Swap'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:resetDates/fpml:rateCutOffDaysOffset/fpml:periodMultiplier"/>
				</xsl:if>
			</RateCutOffDays_2>
			<InitialExchange>
				<xsl:if test="$productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:value-of select="string(boolean(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:principalExchanges/fpml:initialExchange='true'))"/>
				</xsl:if>
			</InitialExchange>
			<FinalExchange>
				<xsl:if test="$productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:choose>
						<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:principalExchanges/fpml:finalExchange='true'">true </xsl:when>
						<xsl:otherwise>false</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</FinalExchange>
			<MarkToMarket>
				<xsl:if test="$productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:value-of select="string(boolean(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:fxLinkedNotionalSchedule))"/>
				</xsl:if>
			</MarkToMarket>
			<IntermediateExchange>
			        <xsl:if test="$productType='Cross Currency IRS'">		                
                                        <xsl:value-of select="string(boolean(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:principalExchanges/fpml:intermediateExchange='true'))"/>
                                </xsl:if>
				<xsl:if test="$productType='Cross Currency Basis Swap'">
				        <xsl:choose>
                                              <xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:principalExchanges/fpml:intermediateExchange">
                                                <xsl:value-of select="string(boolean(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:principalExchanges/fpml:intermediateExchange='true'))"/>
                                              </xsl:when>
                                              <xsl:otherwise>
                                                <xsl:value-of select="string(boolean(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:fxLinkedNotionalSchedule))"/>
                                              </xsl:otherwise>
                                        </xsl:choose>
				</xsl:if>
			</IntermediateExchange>
			<MTMRateSource>
				<xsl:if test="$productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:fxLinkedNotionalSchedule/fpml:fxSpotRateSource/fpml:primaryRateSource/fpml:rateSource"/>
				</xsl:if>
			</MTMRateSource>
			<MTMRateSourcePage>
				<xsl:if test="$productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:fxLinkedNotionalSchedule/fpml:fxSpotRateSource/fpml:primaryRateSource/fpml:rateSourcePage"/>
				</xsl:if>
			</MTMRateSourcePage>
			<MTMFixingDate>
				<xsl:if test="$productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:fxLinkedNotionalSchedule/fpml:varyingNotionalFixingDates/fpml:periodMultiplier"/>
				</xsl:if>
			</MTMFixingDate>
			<MTMFixingHolidayCentres>
				<xsl:if test="$productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:fxLinkedNotionalSchedule">
						<xsl:apply-templates select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:fxLinkedNotionalSchedule/fpml:varyingNotionalFixingDates/fpml:businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:if>
				</xsl:if>
			</MTMFixingHolidayCentres>
			<MTMFixingTime>
				<xsl:if test="$productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:fxLinkedNotionalSchedule">
						<xsl:call-template name="formatTime">
							<xsl:with-param name="time" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:fxLinkedNotionalSchedule/fpml:fxSpotRateSource/fpml:fixingTime/fpml:hourMinuteTime)"/>
						</xsl:call-template>
					</xsl:if>
				</xsl:if>
			</MTMFixingTime>
			<MTMLocation>
				<xsl:if test="$productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:fxLinkedNotionalSchedule/fpml:fxSpotRateSource/fpml:fixingTime/fpml:businessCenter"/>
				</xsl:if>
			</MTMLocation>
			<MTMCutoffTime>
				<xsl:if test="$productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbFxCutoffTime">
						<xsl:call-template name="formatTime">
							<xsl:with-param name="time" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbFxCutoffTime/fpml:hourMinuteTime)"/>
						</xsl:call-template>
					</xsl:if>
				</xsl:if>
			</MTMCutoffTime>
			<CalculationPeriodDays>
				<xsl:choose>
					<xsl:when test="$productType='FRA'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:fra/fpml:calculationPeriodNumberOfDays"/>
					</xsl:when>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' and $referenceCurrency='BRL'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbFutureValue/fpml:calculationPeriodNumberOfDays"/>
					</xsl:when>
				</xsl:choose>
			</CalculationPeriodDays>
			<FraDiscounting>
				<xsl:if test="$productType='FRA'">
					<xsl:value-of select="string(boolean(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:fra/fpml:fraDiscounting='ISDA'))"/>
				</xsl:if>
			</FraDiscounting>
			<NoBreak>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='Swaption' or $productType='ZC Inflation Swap' or $productType='CapFloor' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='OIS' or $productType='Cross Currency IRS'">
					<xsl:value-of select="string(boolean(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbNoEarlyTerminationProvision))"/>
				</xsl:if>
			</NoBreak>
			<HasBreak>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='Swaption' or $productType='ZC Inflation Swap' or $productType='CapFloor' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='OIS' or $productType='Cross Currency IRS'">
					<xsl:value-of select="string(boolean(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEarlyTerminationProvision))"/>
				</xsl:if>
			</HasBreak>
			<!-- OM = Optional - Mutual; M = Mandatory -->
			<BreakType>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='Swaption' or $productType='ZC Inflation Swap' or $productType='CapFloor' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='OIS' or $productType='Cross Currency IRS'">
					<xsl:choose>
						<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEarlyTerminationProvision/fpml:swbOptionalEarlyTermination">OM</xsl:when>
						<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEarlyTerminationProvision/fpml:swbMandatoryEarlyTerminationDate">M</xsl:when>
					</xsl:choose>
				</xsl:if>
			</BreakType>
			<BreakFirstDate>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='Swaption' or $productType='ZC Inflation Swap' or $productType='CapFloor' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='OIS' or $productType='Cross Currency IRS'">
					<xsl:choose>
						<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEarlyTerminationProvision/fpml:swbOptionalEarlyTermination/fpml:swbOptionalEarlyTerminationDate">
							<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEarlyTerminationProvision/fpml:swbOptionalEarlyTermination/fpml:swbOptionalEarlyTerminationDate/fpml:periodMultiplier"/>
							<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEarlyTerminationProvision/fpml:swbOptionalEarlyTermination/fpml:swbOptionalEarlyTerminationDate/fpml:period"/>
						</xsl:when>
						<xsl:otherwise>
							<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEarlyTerminationProvision/fpml:swbMandatoryEarlyTerminationDate/fpml:periodMultiplier"/>
							<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEarlyTerminationProvision/fpml:swbMandatoryEarlyTerminationDate/fpml:period"/>
						</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</BreakFirstDate>
			<BreakFrequency>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='Swaption' or $productType='ZC Inflation Swap' or $productType='CapFloor' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='OIS' or $productType='Cross Currency IRS'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEarlyTerminationProvision/fpml:swbOptionalEarlyTermination/fpml:swbOptionalEarlyTerminationFrequency/fpml:periodMultiplier"/>
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEarlyTerminationProvision/fpml:swbOptionalEarlyTermination/fpml:swbOptionalEarlyTerminationFrequency/fpml:period"/>
				</xsl:if>
			</BreakFrequency>
			<ExchangeUnderlying>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap'">
					<xsl:value-of select="string(boolean(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbAssociatedBonds))"/>
				</xsl:if>
			</ExchangeUnderlying>
			<SpreadCurrency/>
			<SwapSpread>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbAssociatedBonds/fpml:swbNegotiatedSpreadRate"/>
				</xsl:if>
			</SwapSpread>
			<BondId1>
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbAssociatedBonds/fpml:swbBondDetails[position()=1]/fpml:swbBondId"/>
			</BondId1>
			<BondName1>
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbAssociatedBonds/fpml:swbBondDetails[position()=1]/fpml:swbBondName"/>
			</BondName1>
			<BondAmount1>
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbAssociatedBonds/fpml:swbBondDetails[position()=1]/fpml:swbBondFaceAmount"/>
			</BondAmount1>
			<BondPrice1>
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbAssociatedBonds/fpml:swbBondDetails[position()=1]/fpml:swbBondPrice"/>
			</BondPrice1>
			<BondId2>
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbAssociatedBonds/fpml:swbBondDetails[position()=2]/fpml:swbBondId"/>
			</BondId2>
			<BondName2>
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbAssociatedBonds/fpml:swbBondDetails[position()=2]/fpml:swbBondName"/>
			</BondName2>
			<BondAmount2>
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbAssociatedBonds/fpml:swbBondDetails[position()=2]/fpml:swbBondFaceAmount"/>
			</BondAmount2>
			<BondPrice2>
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbAssociatedBonds/fpml:swbBondDetails[position()=2]/fpml:swbBondPrice"/>
			</BondPrice2>
			<StubAt>
				<xsl:choose>
				<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
				<xsl:choose>
					<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbStubPosition">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbStubPosition"/>					
					</xsl:when>
					<!-- Front & Back stub check - if finalStub and initialStub are there then we default to Start -->
					<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:finalStub and /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:initialStub">Start</xsl:when>
					<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:finalStub">End</xsl:when>
					<xsl:otherwise>Start</xsl:otherwise>
				</xsl:choose>
				</xsl:when>
                <xsl:when test="$productType=$productType='CapFloor'">
                    <xsl:choose>
                        <xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:stubCalculationPeriodAmount/fpml:finalStub">End</xsl:when>
                        <xsl:otherwise>Start</xsl:otherwise>
                    </xsl:choose>
                </xsl:when>
                <xsl:otherwise>Start</xsl:otherwise>
				</xsl:choose>
			</StubAt>
			<FixedStub>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='Cross Currency IRS'">
					<xsl:choose>
						<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbStubLength[@href=$fixedLegId]">
							<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbStubLength[@href=$fixedLegId]"/>
						</xsl:when>
						<xsl:otherwise>Short</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</FixedStub>
			<FloatStub>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
						<xsl:choose>
							<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbStubLength [@href=$floatingLegId]">
								<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbStubLength [@href=$floatingLegId]"/>
							</xsl:when>
							<xsl:otherwise>Short</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:choose>
							<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbStubLength">
								<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbStubLength"/>
							</xsl:when>
							<xsl:otherwise>Short</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
				</xsl:choose>
			</FloatStub>
			<FloatStub_2>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:choose>
						<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbStubLength [@href=$floatingLegId2]">
							<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbStubLength [@href=$floatingLegId2]"/>
						</xsl:when>
						<xsl:otherwise>Short</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</FloatStub_2>
			<FrontAndBackStubs>
				<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbFrontAndBackStubs">true</xsl:if>
			</FrontAndBackStubs>
			<FixedBackStub>
				<xsl:choose>
					<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbFrontAndBackStubs/fpml:swbStubLength[@href=$fixedLegId]">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbFrontAndBackStubs/fpml:swbStubLength[@href=$fixedLegId]"/>
					</xsl:when>
					<xsl:otherwise>Short</xsl:otherwise>
				</xsl:choose>
			</FixedBackStub>
			<FloatBackStub>
				<xsl:choose>
					<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbFrontAndBackStubs/fpml:swbStubLength[@href=$floatingLegId]">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbFrontAndBackStubs/fpml:swbStubLength[@href=$floatingLegId]"/>
					</xsl:when>
					<xsl:otherwise>Short</xsl:otherwise>
				</xsl:choose>
			</FloatBackStub>
			<BackStubIndexTenor1>
				<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbFrontAndBackStubs">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:finalStub/fpml:floatingRate[1]/fpml:indexTenor/fpml:periodMultiplier"/>
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:finalStub/fpml:floatingRate[1]/fpml:indexTenor/fpml:period"/>
				</xsl:if>
			</BackStubIndexTenor1>
			<BackStubIndexTenor2>
				<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbFrontAndBackStubs">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:finalStub/fpml:floatingRate[2]/fpml:indexTenor/fpml:periodMultiplier"/>
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:finalStub/fpml:floatingRate[2]/fpml:indexTenor/fpml:period"/>
				</xsl:if>
			</BackStubIndexTenor2>
			<BackStubLinearInterpolation>
				<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbFrontAndBackStubs and /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:finalStub/fpml:floatingRate[1]">
					<xsl:value-of select="string(boolean(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:finalStub/fpml:floatingRate[2]))"/>
				</xsl:if>
			</BackStubLinearInterpolation>
			<BackStubInitialInterpIndex>
				<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbFrontAndBackStubs and count(/fpml:SWBML//fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:finalStub/fpml:floatingRate)=2 and /fpml:SWBML//fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:finalStub/fpml:floatingRate[1]/fpml:floatingRateIndex != /fpml:SWBML//fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:finalStub/fpml:floatingRate[2]/fpml:floatingRateIndex">
					<xsl:value-of select="/fpml:SWBML//fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:finalStub/fpml:floatingRate[1]/fpml:floatingRateIndex"/>
				</xsl:if>
			</BackStubInitialInterpIndex>
			<NoBackStubLinearInterpolation>
				<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbFrontAndBackStubs/fpml:swbNoStubLinearInterpolation">true</xsl:if>
			</NoBackStubLinearInterpolation>
			<FirstFixedRegPdStartDate>
				<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodDates/fpml:firstRegularPeriodStartDate">
					<xsl:call-template name="formatDate">
						<xsl:with-param name="date" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodDates/fpml:firstRegularPeriodStartDate)"/>
					</xsl:call-template>
				</xsl:if>
			</FirstFixedRegPdStartDate>
			<FirstFloatRegPdStartDate>
				<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:firstRegularPeriodStartDate">
					<xsl:call-template name="formatDate">
						<xsl:with-param name="date" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:firstRegularPeriodStartDate)"/>
					</xsl:call-template>
				</xsl:if>
			</FirstFloatRegPdStartDate>
			<LastFixedRegPdEndDate>
				<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodDates/fpml:lastRegularPeriodEndDate">
					<xsl:call-template name="formatDate">
						<xsl:with-param name="date" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodDates/fpml:lastRegularPeriodEndDate)"/>
					</xsl:call-template>
				</xsl:if>
			</LastFixedRegPdEndDate>
			<LastFloatRegPdEndDate>
				<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:lastRegularPeriodEndDate">
					<xsl:call-template name="formatDate">
						<xsl:with-param name="date" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:lastRegularPeriodEndDate)"/>
					</xsl:call-template>
				</xsl:if>
			</LastFloatRegPdEndDate>
			<MasterAgreement>
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:masterAgreement/fpml:masterAgreementType"/>
			</MasterAgreement>
			<ProductType>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap'">Single Currency Interest Rate Swap</xsl:when>
					<xsl:otherwise>
						<xsl:value-of select="$productType"/>
					</xsl:otherwise>
				</xsl:choose>
			</ProductType>
			<OptionType>
				<xsl:choose>
					<xsl:when test="$productType='CapFloor'">
						<xsl:choose>
							<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:capRateSchedule  and /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:floorRateSchedule">Cap Floor Straddle</xsl:when>
							<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:capRateSchedule">Cap</xsl:when>
							<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:floorRateSchedule">Floor</xsl:when>
						</xsl:choose>
					</xsl:when>
					<xsl:when test="$productType='Swaption'">
						<xsl:variable name="straddle" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swaption/fpml:swaptionStraddle)"/>
						<xsl:variable name="swaptionBuyer" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swaption/fpml:buyerPartyReference/@href)"/>
						<xsl:variable name="swapFixedPayer" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:payerPartyReference/@href)"/>
						<xsl:choose>
							<xsl:when test="$straddle='true'">Straddle</xsl:when>
							<xsl:when test="$swaptionBuyer=$swapFixedPayer">Payers</xsl:when>
							<xsl:otherwise>Receivers</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
				</xsl:choose>
			</OptionType>
			<OptionExpirationDate>
				<xsl:if test="$productType='Swaption'">
					<xsl:call-template name="formatDate">
						<xsl:with-param name="date" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swaption/fpml:europeanExercise/fpml:expirationDate/fpml:adjustableDate/fpml:unadjustedDate)"/>
					</xsl:call-template>
				</xsl:if>
			</OptionExpirationDate>
			<OptionHolidayCentres>
				<xsl:if test="$productType='Swaption'">
					<xsl:apply-templates select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swaption/fpml:europeanExercise/fpml:expirationDate/fpml:adjustableDate/fpml:dateAdjustments/fpml:businessCenters"/>
				</xsl:if>
			</OptionHolidayCentres>
			<OptionEarliestTime>
				<xsl:if test="$productType='Swaption'">
					<xsl:call-template name="formatTime">
						<xsl:with-param name="time" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swaption/fpml:europeanExercise/fpml:earliestExerciseTime/fpml:hourMinuteTime)"/>
					</xsl:call-template>
				</xsl:if>
			</OptionEarliestTime>
			<OptionExpiryTime>
				<xsl:if test="$productType='Swaption'">
					<xsl:call-template name="formatTime">
						<xsl:with-param name="time" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swaption/fpml:europeanExercise/fpml:expirationTime/fpml:hourMinuteTime)"/>
					</xsl:call-template>
				</xsl:if>
			</OptionExpiryTime>
			<OptionSpecificExpiryTime/>
			<OptionLocation>
				<xsl:if test="$productType='Swaption'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swaption/fpml:europeanExercise/fpml:expirationTime/fpml:businessCenter"/>
				</xsl:if>
			</OptionLocation>
			<OptionAutomaticExercise>
				<xsl:if test="$productType='Swaption'">
					<xsl:value-of select="string(boolean(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swaption/fpml:exerciseProcedure/fpml:automaticExercise))"/>
				</xsl:if>
			</OptionAutomaticExercise>
			<OptionThreshold>
				<xsl:if test="$productType='Swaption'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swaption/fpml:exerciseProcedure/fpml:automaticExercise/fpml:thresholdRate"/>
				</xsl:if>
			</OptionThreshold>
			<ManualExercise>
				<xsl:if test="$productType='Swaption'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swaption/fpml:exerciseProcedure/fpml:manualExercise/fpml:fallbackExercise"/>
				</xsl:if>
			</ManualExercise>
			<OptionWrittenExerciseConf>
				<xsl:if test="$productType='Swaption'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swaption/fpml:exerciseProcedure/fpml:followUpConfirmation"/>
				</xsl:if>
			</OptionWrittenExerciseConf>
			<OptionSettlement>
				<xsl:if test="$productType='Swaption'">
					<xsl:choose>
						<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swaption/fpml:cashSettlement">Cash</xsl:when>
						<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbCollateralizedCashPrice">Cash</xsl:when>
						<xsl:otherwise>Physical</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</OptionSettlement>
			<OptionCashSettlementMethod>
				<xsl:if test="$productType='Swaption'">
					<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbCollateralizedCashPrice">Collateralized Cash Price</xsl:if>
				</xsl:if>
			</OptionCashSettlementMethod>
			<OptionCashSettlementQuotationRate>
				<xsl:if test="$productType='Swaption' and /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbCollateralizedCashPrice">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbCollateralizedCashPrice/fpml:quotationRateType"/>
				</xsl:if>
			</OptionCashSettlementQuotationRate>
			<OptionCashSettlementRateSource>
				<xsl:if test="$productType='Swaption'">
					<xsl:choose>
						<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbCollateralizedCashPrice/fpml:settlementRateSource/fpml:informationSource/fpml:rateSourcePage">
							<xsl:variable name="pageString" select="' Page '"/>
							<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbCollateralizedCashPrice/fpml:settlementRateSource/fpml:informationSource/fpml:rateSource"/>
							<xsl:value-of select="$pageString"/>
							<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbCollateralizedCashPrice/fpml:settlementRateSource/fpml:informationSource/fpml:rateSourcePage"/>
						</xsl:when>
						<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbCollateralizedCashPrice/fpml:settlementRateSource/fpml:informationSource/fpml:rateSource[.='ISDA']">ISDA Source</xsl:when>
						<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbCollateralizedCashPrice">Reference Banks</xsl:when>
					</xsl:choose>
				</xsl:if>
			</OptionCashSettlementRateSource>
			<OptionCashSettlementReferenceBanks>
				<xsl:if test="$productType='Swaption'">
					<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbCollateralizedCashPrice">Agreed on exercise</xsl:if>
				</xsl:if>
			</OptionCashSettlementReferenceBanks>
			<ClearedPhysicalSettlement>
				<xsl:if test="$productType='Swaption'">
					<xsl:value-of select="string(boolean(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbClearedPhysicalSettlement = 'true'))"/>
				</xsl:if>
			</ClearedPhysicalSettlement>
			<Premium>
				<Currency/>
				<Amount>
					<xsl:choose>
						<xsl:when test="$productType='CapFloor'">
							<xsl:choose>
								<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:premium">
									<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:premium/fpml:paymentAmount/fpml:amount"/>
								</xsl:when>
								<xsl:otherwise>0</xsl:otherwise>
							</xsl:choose>
						</xsl:when>
						<xsl:when test="$productType='Swaption'">
							<xsl:choose>
								<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swaption/fpml:premium">
									<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swaption/fpml:premium/fpml:paymentAmount/fpml:amount"/>
								</xsl:when>
								<xsl:otherwise>0</xsl:otherwise>
							</xsl:choose>
						</xsl:when>
					</xsl:choose>
				</Amount>
				<Date>
					<xsl:choose>
						<xsl:when test="$productType='CapFloor'">
							<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:premium/fpml:paymentDate/fpml:unadjustedDate">
								<xsl:call-template name="formatDate">
									<xsl:with-param name="date" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:premium/fpml:paymentDate/fpml:unadjustedDate)"/>
								</xsl:call-template>
							</xsl:if>
						</xsl:when>
						<xsl:when test="$productType='Swaption'">
							<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swaption/fpml:premium">
								<xsl:call-template name="formatDate">
									<xsl:with-param name="date" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swaption/fpml:premium/fpml:paymentDate/fpml:unadjustedDate)"/>
								</xsl:call-template>
							</xsl:if>
						</xsl:when>
					</xsl:choose>
				</Date>
			</Premium>
			<PremiumHolidayCentres>
				<xsl:if test="$productType='Swaption'">
					<xsl:apply-templates select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swaption/fpml:premium/fpml:paymentDate/fpml:dateAdjustments/fpml:businessCenters">
						<xsl:sort select="."/>
					</xsl:apply-templates>
				</xsl:if>
			</PremiumHolidayCentres>
			<xsl:if test="$productType='SingleCurrencyInterestRateSwap'">
				<xsl:apply-templates select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbAssociatedFuture"/>
			</xsl:if>
			<!-- CDS elements begin -->
			<DocsType/>
			<DocsSubType/>
			<OptionsComponentSecurityIndexAnnex/>
			<OptionHedgingDisruption/>
			<OptionLossOfStockBorrow/>
			<OptionMaximumStockLoanRate/>
			<OptionIncreasedCostOfStockBorrow/>
			<OptionInitialStockLoanRate/>
			<OptionIncreasedCostOfHedging/>
			<OptionForeignOwnershipEvent/>
			<OptionEntitlement/>
			<!-- also for IRS products (post ISDA2006) -->
			<ContractualDefinitions>
				<!-- check trade type is OIS, IRS, Swaption, CapFloor, FRA or ZC Inflation Swap-->
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='CapFloor' or $productType='Swaption' or $productType='ZC Inflation Swap' or $productType='FRA' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:apply-templates select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation"/>
				</xsl:if>
			</ContractualDefinitions>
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
			<!-- CDS elements end -->
			<!-- Additional Payments -->
			<!--JAH-->
			<!--xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='ZC Inflation Swap' or $productType='Cross Currency IRS'"-->
			<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='ZC Inflation Swap' or $productType='Cross Currency IRS' or $productType='Swaption' or $productType='CapFloor'">
				<!--JAH-->
				<xsl:apply-templates select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:additionalPayment"/>
			</xsl:if>
			<!-- Equities dummy tags -->
			<EquityRic/>
			<OptionQuantity/>
			<OptionExpiryMonth/>
			<OptionExpiryYear/>
			<Price/>
			<OptionStyle/>
			<ExchangeLookAlike/>
			<AdjustmentMethod/>
			<RelatedExchange/>
			<MasterConfirmationDate/>
			<Multiplier/>
			<SettlementCurrency>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='Cross Currency IRS'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:settlementProvision/fpml:settlementCurrency"/>
						<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbSettlementProvision/fpml:swbSettlementCurrency and $referenceCurrency='BRL'">
							<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbSettlementProvision/fpml:swbSettlementCurrency"/>
						</xsl:if>
					</xsl:when>
					<xsl:when test="$productType='Cross Currency Basis Swap'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:settlementProvision/fpml:settlementCurrency"/>
					</xsl:when>
				</xsl:choose>
			</SettlementCurrency>
			<SettlementCurrency_2>
				<xsl:choose>
					<xsl:when test="$productType='Cross Currency IRS'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:settlementProvision/fpml:settlementCurrency"/>
					</xsl:when>
					<xsl:when test="$productType='Cross Currency Basis Swap'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:settlementProvision/fpml:settlementCurrency"/>
					</xsl:when>
				</xsl:choose>
			</SettlementCurrency_2>
			<SettlementDateOffset/>
			<SettlementType/>
			<FxDeterminationMethod/>
			<ReferencePriceSource/>
			<ReferencePricePage/>
			<ReferencePriceTime/>
			<ReferencePriceCity/>
			<ReferenceCurrency>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Cross Currency Basis Swap' or $productType='Swaption' or $productType='Cross Currency IRS'">
					<xsl:value-of select="$referenceCurrency"/>
				</xsl:if>
			</ReferenceCurrency>
			<ReferenceCurrency_2>
				<xsl:choose>
					<xsl:when test="$productType='Cross Currency Basis Swap'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:referenceCurrency"/>
					</xsl:when>
					<xsl:when test="$productType='Cross Currency IRS'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:referenceCurrency"/>
					</xsl:when>
				</xsl:choose>
			</ReferenceCurrency_2>
			<DcRequired/>
			<DcEventTypeA/>
			<DcRic/>
			<DcDescription/>
			<DcExpiryMonth/>
			<DcExpiryYear/>
			<DcQuantity/>
			<DcPrice/>
			<DcCurrency/>
			<DcDelta/>
			<DcExpiryDate/>
			<DcFuturesCode/>
			<DcOffshoreCross/>
			<DcOffshoreCrossLocation/>
			<DcExchangeID/>
			<DcDeltaOptionQuantity/>
			<!--Averaging for US options dummy tags-->
			<AveragingInOut/>
			<AveragingDateTimes>
				<AveragingDate/>
			</AveragingDateTimes>
			<MarketDisruption/>
			<AveragingFrequency/>
			<AveragingStartDate/>
			<AveragingEndDate/>
			<!-- EQUITY OPTION PERCENTAGE INPUT dummy tags-->
			<ReferenceFXRate/>
			<HedgeLevel/>
			<Basis/>
			<ImpliedLevel/>
			<PremiumPercent/>
			<StrikePercent/>
			<BaseNotional/>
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
			<FixedPeriods>
				<FixedPayment>
					<DivSwapFixedAmount/>
					<DivSwapFixedDateOffset/>
					<DivSwapFixedDateRelativeTo/>
				</FixedPayment>
			</FixedPeriods>
			<!-- Variance Swaps dummy tags -->
			<VegaNotional/>
			<ExpectedN/>
			<ExpectedNOverride/>
			<VarianceAmount/>
			<VarianceStrikePrice/>
			<VolatilityStrikePrice/>
			<VarianceCapIndicator/>
			<VarianceCapFactor/>
			<ObservationStartDate/>
			<ValuationDate/>
			<InitialSharePriceOrIndexLevel/>
			<ClosingSharePriceOrClosingIndexLevelIndicator/>
			<FuturesPriceValuation/>
			<AllDividends/>
			<SettlementCurrencyVegaNotional/>
			<VegaFxRate/>
			<!-- Independent Amount -->
			<IndependentAmount>
				<Payer>
					<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:collateral/fpml:independentAmount/fpml:payerPartyReference/@href">
						<xsl:variable name="payer" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:collateral/fpml:independentAmount/fpml:payerPartyReference/@href)"/>
						<xsl:choose>
							<xsl:when test="$payer='partyA'">A</xsl:when>
							<xsl:when test="$payer='partyB'">B</xsl:when>
							<xsl:otherwise/>
						</xsl:choose>
					</xsl:if>
				</Payer>
				<Currency>
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:collateral/fpml:independentAmount/fpml:paymentDetail/fpml:paymentAmount/fpml:currency"/>
				</Currency>
				<Amount>
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:collateral/fpml:independentAmount/fpml:paymentDetail/fpml:paymentAmount/fpml:amount"/>
				</Amount>
			</IndependentAmount>
			<!-- Brokerage -->
			<xsl:apply-templates select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:otherPartyPayment"/>
			<SettlementRateOption>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='Cross Currency IRS'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:settlementRateOption"/>
						<xsl:if test=" $referenceCurrency='BRL'">
							<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbSettlementProvision/fpml:swbNonDeliverableSettlement/fpml:swbSettlementRateOption"/>
						</xsl:if>
					</xsl:when>
					<xsl:when test="$productType='Cross Currency Basis Swap'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:settlementRateOption"/>
					</xsl:when>
				</xsl:choose>
			</SettlementRateOption>
			<SettlementRateOption_2>
				<xsl:choose>
					<xsl:when test="$productType='Cross Currency IRS'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:settlementRateOption"/>
					</xsl:when>
					<xsl:when test="$productType='Cross Currency Basis Swap'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:settlementRateOption"/>
					</xsl:when>
				</xsl:choose>
			</SettlementRateOption_2>
			<!-- JE updates for 4-2 non-deliverable here -->
			<FxFixingAdjustableDate>
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbSettlementProvision/fpml:swbNonDeliverableSettlement/fpml:swbFxFixingSchedule/fpml:unadjustedDate"/>
			</FxFixingAdjustableDate>
			<FxFixingPeriod>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='Cross Currency IRS'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:fxFixingDate/fpml:periodMultiplier"/>
					</xsl:when>
					<xsl:when test="$productType='Cross Currency Basis Swap'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:fxFixingDate/fpml:periodMultiplier"/>
					</xsl:when>
				</xsl:choose>
			</FxFixingPeriod>
			<FxFixingDayConvention>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='Cross Currency IRS'">
						<xsl:value-of select="substring(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:fxFixingDate/fpml:businessDayConvention,1,4)"/>
					</xsl:when>
					<xsl:when test="$productType='Cross Currency Basis Swap'">
						<xsl:value-of select="substring(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:fxFixingDate/fpml:businessDayConvention,1,4)"/>
					</xsl:when>
				</xsl:choose>
			</FxFixingDayConvention>
			<FxFixingCentres>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='Cross Currency IRS'">
						<xsl:apply-templates select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:fxFixingDate/fpml:businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:when>
					<xsl:when test="$productType='Cross Currency Basis Swap'">
						<xsl:apply-templates select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:fxFixingDate/fpml:businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:when>
				</xsl:choose>
			</FxFixingCentres>
			<!-- JE end of updates -->
			<!--non-delieverable leg2  elements-->
			<FxFixingPeriod_2>
				<xsl:choose>
					<xsl:when test="$productType='Cross Currency IRS'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:fxFixingDate/fpml:periodMultiplier"/>
					</xsl:when>
					<xsl:when test="$productType='Cross Currency Basis Swap'">
						<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:fxFixingDate/fpml:periodMultiplier"/>
					</xsl:when>
				</xsl:choose>
			</FxFixingPeriod_2>
			<FxFixingDayConvention_2>
				<xsl:choose>
					<xsl:when test="$productType='Cross Currency IRS'">
						<xsl:value-of select="substring(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:fxFixingDate/fpml:businessDayConvention,1,4)"/>
					</xsl:when>
					<xsl:when test="$productType='Cross Currency Basis Swap'">
						<xsl:value-of select="substring(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:fxFixingDate/fpml:businessDayConvention,1,4)"/>
					</xsl:when>
				</xsl:choose>
			</FxFixingDayConvention_2>
			<FxFixingCentres_2>
				<xsl:choose>
					<xsl:when test="$productType='Cross Currency IRS'">
						<xsl:apply-templates select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:fxFixingDate/fpml:businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:when>
					<xsl:when test="$productType='Cross Currency Basis Swap'">
						<xsl:apply-templates select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:fxFixingDate/fpml:businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:when>
				</xsl:choose>
			</FxFixingCentres_2>
			<!--End of non-delieverable leg2  elements-->
			<CalcAgentA>
				<xsl:if test="$referenceCurrency='BRL'">
					<xsl:choose>
						<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:calculationAgent/fpml:calculationAgentParty[.='AsSpecifiedInMasterAgreement']">As Specified in Master Agreement</xsl:when>
						<xsl:when test="count(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:calculationAgent/fpml:calculationAgentPartyReference)=2">Joint</xsl:when>
						<xsl:otherwise/>
					</xsl:choose>
				</xsl:if>
			</CalcAgentA>
			<DefaultSettlementMethod/>
			<SettlementPriceDefaultElectionMethod/>
			<SettlementMethodElectionDate/>
			<SettlementMethodElectingParty/>
			<NotionalFutureValue>
				<xsl:if test="$referenceCurrency='BRL'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbFutureValue/fpml:swbNotionalFutureValue/fpml:amount"/>
				</xsl:if>
			</NotionalFutureValue>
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
			<IntendedClearingHouse>
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbClearingHouse/fpml:partyId"/>
			</IntendedClearingHouse>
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
			<Rule15A-6/>
			<!-- Start DF Fields -->
			<!-- New call-template (template is in included .xsl) -->
			<xsl:call-template name="outputCommonReportingFields">
				<xsl:with-param name="reportingData" select="$reportingData"/>
				<xsl:with-param name="brokerPrivateData" select="$brokerPrivateData"/>
				<xsl:with-param name="partyAPrivateData" select="$partyAPrivateData"/>
				<xsl:with-param name="partyBPrivateData" select="$partyBPrivateData"/>
				<xsl:with-param name="brokerPBPrivateData" select="$brokerPBPrivateData"/>
				<xsl:with-param name="pbPrivateData" select="$pbPrivateData"/>
				<xsl:with-param name="clientPrivateData" select="$clientPrivateData"/>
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
				<xsl:call-template name="fpml:premium"/>
			</xsl:when>
			<xsl:otherwise>
				<xsl:apply-templates select="."/>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:template>
	<xsl:template match="fpml:businessCenters">
		<xsl:for-each select="fpml:businessCenter">
			<xsl:apply-templates select="."/>
			<xsl:if test="../fpml:businessCenter[last()]!=.">; </xsl:if>
		</xsl:for-each>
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
					<xsl:when test="$party='partyA'">A</xsl:when>
					<xsl:when test="$party='partyB'">B</xsl:when>
					<xsl:when test="$party='partyC'">C</xsl:when>
					<xsl:when test="$party='partyD'">D</xsl:when>
					<xsl:otherwise>???</xsl:otherwise>
				</xsl:choose>
			</Party>
			<UserName>
				<xsl:value-of select="fpml:swbUserName"/>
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
					<xsl:when test="$payer='partyA'">A</xsl:when>
					<xsl:when test="$payer='partyB'">B</xsl:when>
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
				<xsl:if test="fpml:paymentDate/fpml:unadjustedDate">
					<xsl:call-template name="formatDate">
						<xsl:with-param name="date" select="string(fpml:paymentDate/fpml:unadjustedDate)"/>
					</xsl:call-template>
				</xsl:if>
			</Date>
			<Convention>
				<xsl:value-of select="substring(fpml:paymentDate/fpml:dateAdjustments/fpml:businessDayConvention,1,4)"/>
			</Convention>
			<Holidays>
				<xsl:apply-templates select="fpml:paymentDate/fpml:dateAdjustments/fpml:businessCenters"/>
			</Holidays>
		</AdditionalPayment>
	</xsl:template>
	<xsl:template name="fpml:premium"/>
	<xsl:template match="fpml:otherPartyPayment">
		<Brokerage>
			<Payer>
				<xsl:variable name="payer" select="string(fpml:payerPartyReference/@href)"/>
				<xsl:choose>
					<xsl:when test="$payer='partyA'">A</xsl:when>
					<xsl:when test="$payer='partyB'">B</xsl:when>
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
	<xsl:template match="fpml:swbAssociatedFuture">
		<AssociatedFuture>
			<Party>
				<xsl:variable name="party" select="string(@href)"/>
				<xsl:choose>
					<xsl:when test="$party='partyA'">A</xsl:when>
					<xsl:when test="$party='partyB'">B</xsl:when>
					<xsl:otherwise>???</xsl:otherwise>
				</xsl:choose>
			</Party>
			<AssociatedFutureName>
				<xsl:value-of select="fpml:swbFutureName"/>
			</AssociatedFutureName>
			<AssociatedFutureQuantity>
				<xsl:value-of select="fpml:swbQuantity"/>
			</AssociatedFutureQuantity>
			<AssociatedFutureMaturity>
				<xsl:if test="fpml:swbMaturity">
					<xsl:call-template name="formatDate">
						<xsl:with-param name="date" select="string(fpml:swbMaturity)"/>
					</xsl:call-template>
				</xsl:if>
			</AssociatedFutureMaturity>
			<AssociatedFutureDescription>
				<xsl:value-of select="fpml:swbDescription"/>
			</AssociatedFutureDescription>
			<AssociatedFuturePrice>
				<xsl:value-of select="fpml:swbPrice"/>
			</AssociatedFuturePrice>
		</AssociatedFuture>
	</xsl:template>
	<!-- **************allocatedNotional TEMPLATE**************(Allocations for brokerload API change - by ANgelo 31/03/09)-->
	<xsl:template match="fpml:allocatedNotional">
		<AllocatedNotional>
			<Currency>
				<xsl:value-of select="fpml:currency"/>
			</Currency>
			<Amount>
				<xsl:value-of select="fpml:amount"/>
			</Amount>
		</AllocatedNotional>
		<AllocatedNumberOfOptions/>
		<AllocatedVegaNotional/>
		<AllocatedVarianceAmount/>
		<AllocatedUnits/>
	</xsl:template>
	<!-- **************independentAmount TEMPLATE**************(Allocations for brokerload API change - by ANgelo 31/03/09) -->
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
	<!-- **************otherPartyPayment TEMPLATE**************(Allocations for brokerload API change - by ANgelo 31/03/09)-->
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
	<!-- **************swbAllocation - MAIN TEMPLATE**************(Allocations for brokerload API change - by ANgelo 31/03/09)-->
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
						<xsl:if test="fpml:partyReference/@href= /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbClearingClient/@href">
							<xsl:value-of select="fpml:swbClearingBroker/fpml:partyId"/>
						</xsl:if>
					</xsl:for-each>
				</ClientClearingBroker>
				<EBClearingBroker>
					<xsl:for-each select="fpml:swbPartyClearingBroker">
						<xsl:if test="fpml:partyReference/@href= /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbExecutingBroker/@href">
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
						<xsl:choose>
							<xsl:when test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbAllocations/fpml:swbAllocation/fpml:buyerPartyReference/@href">
								<xsl:variable name="CreditAcceptanceParty" select="string(fpml:partyReference/@href)"/>
								<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML//fpml:party[@id=$CreditAcceptanceParty]/fpml:partyId"/>
							</xsl:when>
							<xsl:when test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbAllocations/fpml:swbAllocation/fpml:payerPartyReference/@href">
								<xsl:variable name="CreditAcceptanceParty" select="string(fpml:partyReference/@href)"/>
								<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML//fpml:party[@id=$CreditAcceptanceParty]/fpml:partyId"/>
							</xsl:when>
						</xsl:choose>
					</xsl:for-each>
				</xsl:if>
			</AllocationCreditAcceptanceParty>
			<AllocationCreditAcceptanceIssuer>
				<xsl:if test="fpml:swbPartyCreditAcceptanceToken">
					<xsl:for-each select="fpml:swbPartyCreditAcceptanceToken">
						<xsl:choose>
							<xsl:when test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbAllocations/fpml:swbAllocation/fpml:buyerPartyReference/@href">
								<xsl:value-of select="fpml:swbCreditIssuer"/>
							</xsl:when>
							<xsl:when test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbAllocations/fpml:swbAllocation/fpml:payerPartyReference/@href">
								<xsl:value-of select="fpml:swbCreditIssuer"/>
							</xsl:when>
						</xsl:choose>
					</xsl:for-each>
				</xsl:if>
			</AllocationCreditAcceptanceIssuer>
			<AllocationCreditAcceptanceToken>
				<xsl:if test="fpml:swbPartyCreditAcceptanceToken">
					<xsl:for-each select="fpml:swbPartyCreditAcceptanceToken">
						<xsl:choose>
							<xsl:when test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbAllocations/fpml:swbAllocation/fpml:buyerPartyReference/@href">
								<xsl:value-of select="fpml:swbToken"/>
							</xsl:when>
							<xsl:when test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbAllocations/fpml:swbAllocation/fpml:payerPartyReference/@href">
								<xsl:value-of select="fpml:swbToken"/>
							</xsl:when>
						</xsl:choose>
					</xsl:for-each>
				</xsl:if>
			</AllocationCreditAcceptanceToken>
			<AllocationCreditAcceptanceParty_2>
				<xsl:if test="fpml:swbPartyCreditAcceptanceToken">
					<xsl:for-each select="fpml:swbPartyCreditAcceptanceToken">
						<xsl:choose>
							<xsl:when test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbAllocations/fpml:swbAllocation/fpml:sellerPartyReference/@href">
								<xsl:variable name="CreditAcceptanceParty2" select="string(fpml:partyReference/@href)"/>
								<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML//fpml:party[@id=$CreditAcceptanceParty2]/fpml:partyId"/>
							</xsl:when>
							<xsl:when test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbAllocations/fpml:swbAllocation/fpml:receiverPartyReference/@href">
								<xsl:variable name="CreditAcceptanceParty2" select="string(fpml:partyReference/@href)"/>
								<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML//fpml:party[@id=$CreditAcceptanceParty2]/fpml:partyId"/>
							</xsl:when>
						</xsl:choose>
					</xsl:for-each>
				</xsl:if>
			</AllocationCreditAcceptanceParty_2>
			<AllocationCreditAcceptanceIssuer_2>
				<xsl:if test="fpml:swbPartyCreditAcceptanceToken">
					<xsl:for-each select="fpml:swbPartyCreditAcceptanceToken">
						<xsl:choose>
							<xsl:when test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbAllocations/fpml:swbAllocation/fpml:sellerPartyReference/@href">
								<xsl:value-of select="fpml:swbCreditIssuer"/>
							</xsl:when>
							<xsl:when test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbAllocations/fpml:swbAllocation/fpml:receiverPartyReference/@href">
								<xsl:value-of select="fpml:swbCreditIssuer"/>
							</xsl:when>
						</xsl:choose>
					</xsl:for-each>
				</xsl:if>
			</AllocationCreditAcceptanceIssuer_2>
			<AllocationCreditAcceptanceToken_2>
				<xsl:if test="fpml:swbPartyCreditAcceptanceToken">
					<xsl:for-each select="fpml:swbPartyCreditAcceptanceToken">
						<xsl:choose>
							<xsl:when test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbAllocations/fpml:swbAllocation/fpml:sellerPartyReference/@href">
								<xsl:value-of select="fpml:swbToken"/>
							</xsl:when>
							<xsl:when test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbAllocations/fpml:swbAllocation/fpml:receiverPartyReference/@href">
								<xsl:value-of select="fpml:swbToken"/>
							</xsl:when>
						</xsl:choose>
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
			<xsl:when test="$time='00:00:00'">12midnight</xsl:when>
			<xsl:when test="$time='01:00:00'">1am</xsl:when>
			<xsl:when test="$time='02:00:00'">2am</xsl:when>
			<xsl:when test="$time='03:00:00'">3am</xsl:when>
			<xsl:when test="$time='04:00:00'">4am</xsl:when>
			<xsl:when test="$time='05:00:00'">5am</xsl:when>
			<xsl:when test="$time='06:00:00'">6am</xsl:when>
			<xsl:when test="$time='07:00:00'">7am</xsl:when>
			<xsl:when test="$time='08:00:00'">8am</xsl:when>
			<xsl:when test="$time='09:00:00'">9am</xsl:when>
			<xsl:when test="$time='09:30:00'">9:30am</xsl:when>
			<xsl:when test="$time='09:55:00'">9:55am</xsl:when>
			<xsl:when test="$time='10:00:00'">10am</xsl:when>
			<xsl:when test="$time='10:30:00'">10:30am</xsl:when>
			<xsl:when test="$time='11:00:00'">11am</xsl:when>
			<xsl:when test="$time='11:10:00'">11:10am</xsl:when>
			<xsl:when test="$time='11:15:00'">11:15am</xsl:when>
			<xsl:when test="$time='11:30:00'">11:30am</xsl:when>
			<xsl:when test="$time='11:40:00'">11:40am</xsl:when>
			<xsl:when test="$time='12:00:00'">12noon</xsl:when>
			<xsl:when test="$time='12:10:00'">12:10pm</xsl:when>
			<xsl:when test="$time='12:15:00'">12:15pm</xsl:when>
			<xsl:when test="$time='12:30:00'">12:30pm</xsl:when>
			<xsl:when test="$time='12:40:00'">12:40pm</xsl:when>
			<xsl:when test="$time='13:00:00'">1pm</xsl:when>
			<xsl:when test="$time='13:15:00'">1:15pm</xsl:when>
			<xsl:when test="$time='13:30:00'">1:30pm</xsl:when>
			<xsl:when test="$time='14:00:00'">2pm</xsl:when>
			<xsl:when test="$time='14:15:00'">2:15pm</xsl:when>
			<xsl:when test="$time='14:30:00'">2:30pm</xsl:when>
			<xsl:when test="$time='15:00:00'">3pm</xsl:when>
			<xsl:when test="$time='15:15:00'">3:15pm</xsl:when>
			<xsl:when test="$time='15:30:00'">3:30pm</xsl:when>
			<xsl:when test="$time='16:00:00'">4pm</xsl:when>
			<xsl:when test="$time='16:30:00'">4:30pm</xsl:when>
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
	<xsl:template match="fpml:documentation">
		<xsl:for-each select="fpml:contractualDefinitions">
			<xsl:apply-templates select="."/>
			<xsl:if test="../fpml:contractualDefinitions[last()]!=.">; </xsl:if>
		</xsl:for-each>
	</xsl:template>
</xsl:stylesheet>
