<?xml version="1.0"?>
<xsl:stylesheet xmlns:xsl="http://www.w3.org/1999/XSL/Transform" xmlns:common="http://exslt.org/common" exclude-result-prefixes="common" version="1.0">
	<xsl:import href="swbml-extract-reporting.xsl"/>
	<!-- import new shared reporting stylesheet -->
	<!-- Supports SWBML 1-0, 2-0 and 3-0 only -->
	<xsl:variable name="SWBML" select="/SWBML"/>
	<xsl:variable name="swbHeader" select="$SWBML/swbHeader"/>
	<xsl:variable name="partyA">
		<xsl:choose>
			<!-- If PrimeBroker trade then set partyA variable to be the Executing Dealer else get partyA from within trade itself-->
			<xsl:when test="/SWBML/swbGiveUp">
				<xsl:if test="starts-with(/SWBML//swbInterDealerTransaction/swbExecutingDealer/@href,'#')">
					<xsl:value-of select="substring-after(/SWBML//swbInterDealerTransaction/swbExecutingDealer/@href,'#')"/>
				</xsl:if>
			</xsl:when>
			<xsl:otherwise>partyA</xsl:otherwise>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="partyB">
		<xsl:choose>
			<!-- If PrimeBroker trade then set partyB variable to be the Client else get partyB from within trade itself-->
			<xsl:when test="/SWBML/swbGiveUp">
				<xsl:if test="starts-with(/SWBML//swbCustomerTransaction/swbCustomer/@href,'#')">
					<xsl:value-of select="substring-after(/SWBML//swbCustomerTransaction/swbCustomer/@href,'#')"/>
				</xsl:if>
			</xsl:when>
			<xsl:otherwise>partyB</xsl:otherwise>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="partyC">
		<xsl:choose>
			<!-- If PrimeBroker trade then set partyC variable to be the Interdealer PrimeBroker-->
			<xsl:when test="/SWBML/swbGiveUp">
				<xsl:if test="starts-with(/SWBML//swbInterDealerTransaction/swbPrimeBroker/@href,'#')">
					<xsl:value-of select="substring-after(/SWBML//swbInterDealerTransaction/swbPrimeBroker/@href,'#')"/>
				</xsl:if>
			</xsl:when>
			<xsl:otherwise>partyC</xsl:otherwise>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="partyD">
		<xsl:choose>
			<!-- If PrimeBroker trade then set partyD variable to be the Customer PrimeBroker-->
			<xsl:when test="/SWBML/swbGiveUp">
				<xsl:if test="starts-with(/SWBML//swbCustomerTransaction/swbPrimeBroker/@href,'#')">
					<xsl:value-of select="substring-after(/SWBML//swbCustomerTransaction/swbPrimeBroker/@href,'#')"/>
				</xsl:if>
			</xsl:when>
			<xsl:otherwise>partyD</xsl:otherwise>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="partyG">
		<xsl:choose>
			<!-- If EB requires alternate LE when facing Client in trilateral trade, then ExecutingDealerCustomer variable to be the EB Alternate LE-->
			<xsl:when test="/SWBML/swbGiveUp">
				<xsl:if test="starts-with(/SWBML//swbExecutingDealerCustomerTransaction/swbExecutingDealer/@href,'#')">
					<xsl:value-of select="substring-after(/SWBML//swbExecutingDealerCustomerTransaction/swbExecutingDealer/@href,'#')"/>
				</xsl:if>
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
		<xsl:apply-templates select="/SWBML/swbTradeEventReportingDetails/node()" mode="mapReportingData"/>
	</xsl:variable>
	<xsl:variable name="brokerPrivateData.rtf">
		<xsl:choose>
			<xsl:when test="/SWBML/swbPrivatePartyTradeEventReportingDetails[swbPartyReference/@href='broker']">
				<xsl:apply-templates select="/SWBML/swbPrivatePartyTradeEventReportingDetails[swbPartyReference/@href='broker']/node()" mode="mapReportingData"/>
			</xsl:when>
			<xsl:otherwise>
				<xsl:apply-templates select="/SWBML/swbPrivatePartyTradeEventReportingDetails/node()" mode="mapReportingData"/>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="partyAPrivateData.rtf">
		<xsl:choose>
			<xsl:when test="/SWBML/swbPrivatePartyTradeEventReportingDetails[swbPartyReference/@href=$partyA]">
				<xsl:apply-templates select="/SWBML/swbPrivatePartyTradeEventReportingDetails[swbPartyReference/@href=$partyA]/node()" mode="mapReportingData"/>
			</xsl:when>
			<xsl:otherwise>
				<xsl:apply-templates select="/SWBML/swbPrivatePartyTradeEventReportingDetails/node()" mode="mapReportingData"/>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="partyBPrivateData.rtf">
		<xsl:choose>
			<xsl:when test="/SWBML/swbGiveUp">
				<xsl:choose>
					<xsl:when test="/SWBML/swbPrivatePartyTradeEventReportingDetails[swbPartyReference/@href=$partyC]">
						<xsl:apply-templates select="/SWBML/swbPrivatePartyTradeEventReportingDetails[swbPartyReference/@href=$partyC]/node()" mode="mapReportingData"/>
					</xsl:when>
					<xsl:otherwise>
						<xsl:apply-templates select="/SWBML/swbPrivatePartyTradeEventReportingDetails/node()" mode="mapReportingData"/>
					</xsl:otherwise>
				</xsl:choose>
			</xsl:when>
			<xsl:otherwise>
				<xsl:choose>
					<xsl:when test="/SWBML/swbPrivatePartyTradeEventReportingDetails[swbPartyReference/@href=$partyB]">
						<xsl:apply-templates select="/SWBML/swbPrivatePartyTradeEventReportingDetails[swbPartyReference/@href=$partyB]/node()" mode="mapReportingData"/>
					</xsl:when>
					<xsl:otherwise>
						<xsl:apply-templates select="/SWBML/swbPrivatePartyTradeEventReportingDetails/node()" mode="mapReportingData"/>
					</xsl:otherwise>
				</xsl:choose>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="brokerPBPrivateData.rtf">
		<xsl:choose>
			<xsl:when test="/SWBML/swbPrivatePartyTradeEventReportingDetails/swbPBClientTradePrivateReportingDetails[swbPartyReference/@href='broker']">
				<xsl:apply-templates select="/SWBML/swbPrivatePartyTradeEventReportingDetails/swbPBClientTradePrivateReportingDetails[swbPartyReference/@href='broker']/node()" mode="mapReportingData"/>
			</xsl:when>
			<xsl:otherwise>
				<xsl:apply-templates select="/SWBML/swbPrivatePartyTradeEventReportingDetails/swbPBClientTradePrivateReportingDetails/node()" mode="mapReportingData"/>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="pbPrivateData.rtf">
		<xsl:choose>
			<xsl:when test="/SWBML/swbPrivatePartyTradeEventReportingDetails/swbPBClientTradePrivateReportingDetails[swbPartyReference/@href=$partyC]">
				<xsl:apply-templates select="/SWBML/swbPrivatePartyTradeEventReportingDetails/swbPBClientTradePrivateReportingDetails[swbPartyReference/@href=$partyC]/node()" mode="mapReportingData"/>
			</xsl:when>
			<xsl:otherwise>
				<xsl:apply-templates select="/SWBML/swbPrivatePartyTradeEventReportingDetails/swbPBClientTradePrivateReportingDetails/node()" mode="mapReportingData"/>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="clientPrivateData.rtf">
		<xsl:choose>
			<xsl:when test="/SWBML/swbPrivatePartyTradeEventReportingDetails/swbPBClientTradePrivateReportingDetails[swbPartyReference/@href=$partyB]">
				<xsl:apply-templates select="/SWBML/swbPrivatePartyTradeEventReportingDetails/swbPBClientTradePrivateReportingDetails[swbPartyReference/@href=$partyB]/node()" mode="mapReportingData"/>
			</xsl:when>
			<xsl:otherwise>
				<xsl:apply-templates select="/SWBML/swbPrivatePartyTradeEventReportingDetails/swbPBClientTradePrivateReportingDetails/node()" mode="mapReportingData"/>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="partyIdentifiers.rtf">
		<xsl:apply-templates select="/SWBML/swbStructuredTradeDetails/FpML/node()" mode="mapReportingData"/>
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
		<xsl:apply-templates select="SWBML" mode="get-reporting-data"/>
	</xsl:template>
	<!-- this match is used by xsltproc and Xalan -->
	<xsl:template match="/SWBML[function-available('common:node-set')]" mode="get-reporting-data">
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
	<xsl:template match="/SWBML[not(function-available('common:node-set'))]" mode="get-reporting-data">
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
	<xsl:template match="SWBML">
		<xsl:param name="reportingData"/>
		<xsl:param name="brokerPrivateData"/>
		<xsl:param name="partyAPrivateData"/>
		<xsl:param name="partyBPrivateData"/>
		<xsl:param name="brokerPBPrivateData"/>
		<xsl:param name="pbPrivateData"/>
		<xsl:param name="clientPrivateData"/>
		<Trade version="3-0">
			<SWBMLVersion>
				<xsl:value-of select="/SWBML/@version"/>
			</SWBMLVersion>
			<xsl:variable name="productType" select="string(/SWBML/swbStructuredTradeDetails/swbProductType)"/>
			<xsl:variable name="floatingLeg">
				<xsl:choose>
					<xsl:when test="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[1]/resetDates">1</xsl:when>
					<xsl:otherwise>2</xsl:otherwise>
				</xsl:choose>
			</xsl:variable>
			<xsl:variable name="floatingLegId" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/@id)"/>
			<xsl:variable name="fixedLeg">
				<xsl:choose>
					<xsl:when test="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[1]/resetDates">2</xsl:when>
					<xsl:otherwise>1</xsl:otherwise>
				</xsl:choose>
			</xsl:variable>
			<xsl:variable name="fixedLegId" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$fixedLeg]/@id)"/>
			<xsl:variable name="currency">
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption'">
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/calculationPeriodAmount/calculation/notionalSchedule/notionalStepSchedule/currency"/>
					</xsl:when>
					<xsl:when test="$productType='FRA'">
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//fra/notional/currency"/>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodAmount/calculation/notionalSchedule/notionalStepSchedule/currency"/>
					</xsl:when>
				</xsl:choose>
			</xsl:variable>
			<xsl:variable name="referenceCurrency" select="string(/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbSettlementProvision/swbNonDeliverableSettlement/swbReferenceCurrency)"/>
			<BrokerSubmitted>true</BrokerSubmitted>
			<BrokerTradeId>
				<xsl:value-of select="/SWBML/swbHeader/swbBrokerTradeId"/>
			</BrokerTradeId>
			<TotalLegs/>
			<BrokerLegId>
				<xsl:value-of select="/SWBML/swbHeader/swbBrokerLegId"/>
			</BrokerLegId>
			<StrategyType/>
			<StrategyComment/>
			<BrokerTradeVersionId>
				<xsl:value-of select="/SWBML/swbHeader/swbBrokerTradeVersionId"/>
			</BrokerTradeVersionId>
			<LinkedTradeId/>
			<TradeSource>
				<xsl:choose>
					<xsl:when test="/SWBML/swbHeader/swbTradeSource">
						<xsl:value-of select="/SWBML/swbHeader/swbTradeSource"/>
					</xsl:when>
					<xsl:otherwise>Voice</xsl:otherwise>
				</xsl:choose>
			</TradeSource>
			<MessageText>
				<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbMessageText"/>
			</MessageText>
			<!-- DUMMY tags for Broker Allocation API development - Changes START HERE. Added by ANgelo 09/04/2009-->
			<!--AllocatedTrade/>
			<Allocation>
				<Payer/>
				<Receiver/>
				<swbStreamReference/>
				<AllocatedNotional>
					<Currency/>
					<Amount/>
				</AllocatedNotional>
				<AllocationIndependentAmount>
					<Payer/>
					<Currency/>
					<Amount/>
				</AllocationIndependentAmount>
				<swbBrokerTradeId/>
				<AllocationOtherPartyPayment>
					<Payer/>
					<Receiver/>
					<Currency/>
					<Amount/>
				</AllocationOtherPartyPayment>
			</Allocation>
			<EmptyBlockTrade/-->
			<AllocatedTrade>
				<xsl:value-of select="string(boolean(/SWBML/swbAllocations))"/>
			</AllocatedTrade>
			<!-- Calls Allocations Templates if it is an Allocated Block Trade-->
			<xsl:if test="/SWBML/swbAllocations">
				<xsl:call-template name="swbAllocations"/>
			</xsl:if>
			<!-- Calls Allocations Templates if it is an Allocated Block Trade-->
			<EmptyBlockTrade>
				<xsl:value-of select="string(boolean(/SWBML/swbBlockTrade))"/>
			</EmptyBlockTrade>
			<!-- DUMMY tags for Broker Allocation API development - Changes END HERE. Added by ANgelo 09/04/2009-->
			<PrimeBrokerTrade>
				<xsl:value-of select="string(boolean(/SWBML/swbGiveUp))"/>
			</PrimeBrokerTrade>
			<ReversePrimeBrokerLegalEntities>
				<xsl:if test="/SWBML/swbGiveUp">
					<xsl:if test="starts-with(/SWBML//swbCustomerTransaction/swbCustomer/@href,'#')">
						<xsl:value-of select="string(boolean(substring-after(/SWBML//swbCustomerTransaction/swbCustomer/@href,'#')='partyA'))"/>
					</xsl:if>
				</xsl:if>
			</ReversePrimeBrokerLegalEntities>
			<xsl:apply-templates select="/SWBML/swbHeader/swbRecipient"/>
			<PartyAId>
				<xsl:attribute name="id"><xsl:value-of select="$partyA"/></xsl:attribute>
				<xsl:choose>
					<xsl:when test="/SWBML/swbGiveUp">
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/party[@id=$partyA]/partyId"/>
					</xsl:when>
					<xsl:otherwise>
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/party[@id=$partyA]/partyId"/>
					</xsl:otherwise>
				</xsl:choose>
			</PartyAId>
			<PartyAName>
				<xsl:choose>
					<xsl:when test="/SWBML/swbGiveUp">
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/party[@id=$partyA]/partyName"/>
					</xsl:when>
					<xsl:otherwise>
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/party[@id=$partyA]/partyName"/>
					</xsl:otherwise>
				</xsl:choose>
			</PartyAName>
			<PartyBId>
				<xsl:attribute name="id"><xsl:value-of select="$partyB"/></xsl:attribute>
				<xsl:choose>
					<xsl:when test="/SWBML/swbGiveUp">
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/party[@id=$partyB]/partyId"/>
					</xsl:when>
					<xsl:otherwise>
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/party[@id=$partyB]/partyId"/>
					</xsl:otherwise>
				</xsl:choose>
			</PartyBId>
			<PartyBName>
				<xsl:choose>
					<xsl:when test="/SWBML/swbGiveUp">
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/party[@id=$partyB]/partyName"/>
					</xsl:when>
					<xsl:otherwise>
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/party[@id=$partyB]/partyName"/>
					</xsl:otherwise>
				</xsl:choose>
			</PartyBName>
			<PartyCId>
				<xsl:if test="/SWBML/swbGiveUp">
					<xsl:attribute name="id"><xsl:value-of select="$partyC"/></xsl:attribute>
					<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/party[@id=$partyC]/partyId"/>
				</xsl:if>
			</PartyCId>
			<PartyCName>
				<xsl:if test="/SWBML/swbGiveUp">
					<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/party[@id=$partyC]/partyName"/>
				</xsl:if>
			</PartyCName>
			<PartyDId>
				<xsl:if test="/SWBML/swbGiveUp">
					<xsl:attribute name="id"><xsl:value-of select="$partyD"/></xsl:attribute>
					<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/party[@id=$partyD]/partyId"/>
				</xsl:if>
			</PartyDId>
			<PartyDName>
				<xsl:if test="/SWBML/swbGiveUp">
					<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/party[@id=$partyD]/partyName"/>
				</xsl:if>
			</PartyDName>
			<PartyGId>
				<xsl:if test="/SWBML/swbGiveUp">
					<xsl:attribute name="id"><xsl:value-of select="$partyG"/></xsl:attribute>
					<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/party[@id=$partyG]/partyId"/>
				</xsl:if>
			</PartyGId>
			<PartyGName>
				<xsl:if test="/SWBML/swbGiveUp">
					<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/party[@id=$partyG]/partyName"/>
				</xsl:if>
			</PartyGName>
			<NominalTerm>
				<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbProductTerm/periodMultiplier"/>
				<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbProductTerm/period"/>
			</NominalTerm>
			<FixedRatePayer>
				<xsl:variable name="fixedPayer">
					<xsl:choose>
						<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS'">
							<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='fixedLeg']/payerPartyReference/@href"/>
						</xsl:when>
						<xsl:when test="$productType='FRA'">
							<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//fra/buyerPartyReference/@href"/>
						</xsl:when>
						<xsl:when test="$productType='CapFloor'">
							<!-- cap/floor floating stream receiver is fixed rate payer (option buyer) -->
							<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/receiverPartyReference/@href"/>
						</xsl:when>
						<xsl:when test="$productType='Swaption'">
							<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/swaption/buyerPartyReference/@href"/>
						</xsl:when>
					</xsl:choose>
				</xsl:variable>
				<xsl:choose>
					<xsl:when test="$fixedPayer='#partyA'">A</xsl:when>
					<xsl:when test="$fixedPayer='#partyB'">B</xsl:when>
					<xsl:otherwise>???</xsl:otherwise>
				</xsl:choose>
			</FixedRatePayer>
			<FloatingRatePayer/>
			<TradeDate>
				<xsl:call-template name="formatDate">
					<xsl:with-param name="date" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade/tradeHeader/tradeDate)"/>
				</xsl:call-template>
			</TradeDate>
			<StartDate>
				<xsl:variable name="startDate">
					<xsl:choose>
						<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption'">
							<xsl:call-template name="formatDate">
								<xsl:with-param name="date" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/calculationPeriodDates/effectiveDate/unadjustedDate)"/>
							</xsl:call-template>
						</xsl:when>
						<xsl:when test="$productType='FRA'">
							<xsl:call-template name="formatDate">
								<xsl:with-param name="date" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade//fra/adjustedEffectiveDate)"/>
							</xsl:call-template>
						</xsl:when>
						<xsl:when test="$productType='CapFloor'">
							<xsl:call-template name="formatDate">
								<xsl:with-param name="date" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodDates/effectiveDate/unadjustedDate)"/>
							</xsl:call-template>
						</xsl:when>
					</xsl:choose>
				</xsl:variable>
				<xsl:value-of select="$startDate"/>
			</StartDate>
			<EndDate>
				<xsl:variable name="endDate">
					<xsl:choose>
						<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption'">
							<xsl:call-template name="formatDate">
								<xsl:with-param name="date" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/calculationPeriodDates/terminationDate/unadjustedDate)"/>
							</xsl:call-template>
						</xsl:when>
						<xsl:when test="$productType='FRA'">
							<xsl:call-template name="formatDate">
								<xsl:with-param name="date" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade//fra/adjustedTerminationDate)"/>
							</xsl:call-template>
						</xsl:when>
						<xsl:when test="$productType='CapFloor'">
							<xsl:call-template name="formatDate">
								<xsl:with-param name="date" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodDates/terminationDate/unadjustedDate)"/>
							</xsl:call-template>
						</xsl:when>
					</xsl:choose>
				</xsl:variable>
				<xsl:value-of select="$endDate"/>
			</EndDate>
			<xsl:variable name="termPeriodMultiplier" select="string(/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbProductTerm/periodMultiplier)"/>
			<xsl:variable name="termPeriod" select="string(/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbProductTerm/period)"/>
			<xsl:variable name="fixPayFreqPeriod" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='fixedLeg']/paymentDates/paymentFrequency/period)"/>
			<xsl:variable name="start" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/calculationPeriodDates/effectiveDate/unadjustedDate)"/>
			<xsl:variable name="end" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/calculationPeriodDates/terminationDate/unadjustedDate)"/>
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
								<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='fixedLeg']/paymentDates/paymentFrequency/periodMultiplier"/>
								<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='fixedLeg']/paymentDates/paymentFrequency/period"/>
							</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:otherwise>
						<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='Swaption'">
							<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='fixedLeg']/paymentDates/paymentFrequency/periodMultiplier"/>
							<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='fixedLeg']/paymentDates/paymentFrequency/period"/>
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
								<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/paymentDates/paymentFrequency/periodMultiplier"/>
								<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/paymentDates/paymentFrequency/period"/>
							</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:otherwise>
						<xsl:choose>
							<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType = 'Swaption'">
								<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/paymentDates/paymentFrequency/periodMultiplier"/>
								<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/paymentDates/paymentFrequency/period"/>
							</xsl:when>
							<xsl:when test="$productType='CapFloor'">
								<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/paymentDates/paymentFrequency/periodMultiplier"/>
								<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/paymentDates/paymentFrequency/period"/>
							</xsl:when>
						</xsl:choose>
					</xsl:otherwise>
				</xsl:choose>
			</FloatPaymentFreq>
			<FloatPaymentFreq_2/>
			<FloatRollFreq>
				<xsl:choose>
					<xsl:when test="$productType='OIS'">
						<xsl:choose>
							<xsl:when test="$termPeriod = 'W' or ($isTermUnder1Y=1 and $fixPayFreqPeriod = 'Y')">1T</xsl:when>
							<xsl:otherwise>
								<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/calculationPeriodDates/calculationPeriodFrequency/periodMultiplier"/>
								<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/calculationPeriodDates/calculationPeriodFrequency/period"/>
							</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:otherwise>
						<xsl:choose>
							<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType = 'Swaption'">
								<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/calculationPeriodDates/calculationPeriodFrequency/periodMultiplier"/>
								<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/calculationPeriodDates/calculationPeriodFrequency/period"/>
							</xsl:when>
							<xsl:when test="$productType='CapFloor'">
								<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodDates/calculationPeriodFrequency/periodMultiplier"/>
								<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodDates/calculationPeriodFrequency/period"/>
							</xsl:when>
						</xsl:choose>
					</xsl:otherwise>
				</xsl:choose>
			</FloatRollFreq>
			<FloatRollFreq_2/>
			<RollsType>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption'">
						<xsl:variable name="rollConvention" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/calculationPeriodDates/calculationPeriodFrequency/rollConvention)"/>
						<xsl:choose>
							<xsl:when test="starts-with($rollConvention,'IMM')">IMM</xsl:when>
							<xsl:otherwise>Standard</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:variable name="rollConvention" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodDates/calculationPeriodFrequency/rollConvention)"/>
						<xsl:choose>
							<xsl:when test="starts-with($rollConvention,'IMM')">IMM</xsl:when>
							<xsl:otherwise>Standard</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
				</xsl:choose>
			</RollsType>
			<RollsMethod>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' and ($currency='AUD' or $currency='NZD')">
					<xsl:variable name="rollConvention" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/calculationPeriodDates/calculationPeriodFrequency/rollConvention)"/>
					<xsl:choose>
						<xsl:when test="starts-with($rollConvention,'IMM') and string-length($rollConvention)=6">
							<xsl:value-of select="substring($rollConvention,4,3)"/>
						</xsl:when>
						<xsl:when test="$rollConvention='IMM'">CME</xsl:when>
					</xsl:choose>
				</xsl:if>
			</RollsMethod>
			<RollDay>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='CapFloor'">
					<xsl:choose>
						<xsl:when test="$productType='OIS'">
							<xsl:variable name="fixPayFreq">
								<xsl:choose>
									<xsl:when test="$termPeriod = 'W' or ($isTermUnder1Y=1 and $fixPayFreqPeriod = 'Y')">1T</xsl:when>
									<xsl:otherwise>
										<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='fixedLeg']/paymentDates/paymentFrequency/periodMultiplier"/>
										<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='fixedLeg']/paymentDates/paymentFrequency/period"/>
									</xsl:otherwise>
								</xsl:choose>
							</xsl:variable>
							<xsl:choose>
								<xsl:when test="$fixPayFreq='1T'">NONE</xsl:when>
								<xsl:otherwise>
									<xsl:variable name="rollConvention" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/calculationPeriodDates/calculationPeriodFrequency/rollConvention)"/>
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
							<xsl:variable name="rollConvention" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodDates/calculationPeriodFrequency/rollConvention)"/>
							<xsl:choose>
								<xsl:when test="starts-with($rollConvention,'IMM')">IMM</xsl:when>
								<xsl:otherwise>
									<xsl:value-of select="$rollConvention"/>
								</xsl:otherwise>
							</xsl:choose>
						</xsl:when>
						<xsl:otherwise>
							<xsl:variable name="rollConvention" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/calculationPeriodDates/calculationPeriodFrequency/rollConvention)"/>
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
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='CapFloor'">
					<xsl:variable name="rollConvention">
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/calculationPeriodDates/calculationPeriodFrequency/rollConvention"/>
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodDates/calculationPeriodFrequency/rollConvention"/>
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
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption'">
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='fixedLeg']/calculationPeriodAmount/calculation/fixedRateSchedule/initialValue"/>
					</xsl:when>
					<xsl:when test="$productType='FRA'">
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//fra/fixedRate"/>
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
							<xsl:when test="/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodAmount/calculation/floatingRateCalculation/capRateSchedule">
								<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodAmount/calculation/floatingRateCalculation/capRateSchedule/initialValue"/>
							</xsl:when>
							<xsl:otherwise>
								<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodAmount/calculation/floatingRateCalculation/floorRateSchedule/initialValue"/>
							</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:when test="$productType='Swaption'">
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/swaption/swap/swapStream[@id='fixedLeg']/calculationPeriodAmount/calculation/fixedRateSchedule/initialValue"/>
					</xsl:when>
				</xsl:choose>
			</Strike>
			<StrikePercentage/>
			<StrikeDate/>
			<Currency>
				<xsl:value-of select="$currency"/>
			</Currency>
			<Currency_2/>
			<Notional>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption'">
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/calculationPeriodAmount/calculation/notionalSchedule/notionalStepSchedule/initialValue"/>
					</xsl:when>
					<xsl:when test="$productType='FRA'">
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//fra/notional/amount"/>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodAmount/calculation/notionalSchedule/notionalStepSchedule/initialValue"/>
					</xsl:when>
				</xsl:choose>
			</Notional>
			<Notional_2/>
			<InitialNotional/>
			<FixedAmount>
				<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='fixedLeg']/calculationPeriodAmount/knownAmountSchedule/initialValue"/>
			</FixedAmount>
			<FixedAmountCurrency>
				<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='fixedLeg']/calculationPeriodAmount/knownAmountSchedule/currency"/>
			</FixedAmountCurrency>
			<FixedDayBasis>
				<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='fixedLeg']/calculationPeriodAmount/calculation/dayCountFraction"/>
			</FixedDayBasis>
			<FloatDayBasis>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption'">
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/calculationPeriodAmount/calculation/dayCountFraction"/>
					</xsl:when>
					<xsl:when test="$productType='FRA'">
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//fra/dayCountFraction"/>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodAmount/calculation/dayCountFraction"/>
					</xsl:when>
				</xsl:choose>
			</FloatDayBasis>
			<FloatDayBasis_2/>
			<FixedConvention>
				<xsl:value-of select="substring(/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='fixedLeg']/paymentDates/paymentDatesAdjustments/businessDayConvention,1,4)"/>
			</FixedConvention>
			<FixedCalcPeriodDatesConvention>
				<xsl:if test="$productType='OIS' or $productType='SingleCurrencyInterestRateSwap'">
					<xsl:value-of select="substring(/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$fixedLeg]/calculationPeriodDates/ calculationPeriodDatesAdjustments/ businessDayConvention,1,4)"/>
				</xsl:if>
			</FixedCalcPeriodDatesConvention>
			<FixedTerminationDateConvention>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption'">
					<xsl:value-of select="substring(/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='fixedLeg']/calculationPeriodDates/terminationDate/dateAdjustments/businessDayConvention,1,4)"/>
				</xsl:if>
			</FixedTerminationDateConvention>
			<FloatConvention>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption'">
						<xsl:value-of select="substring(/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/paymentDates/paymentDatesAdjustments/businessDayConvention,1,4)"/>
					</xsl:when>
					<xsl:when test="$productType='FRA'">
						<xsl:value-of select="substring(/SWBML/swbStructuredTradeDetails/FpML/trade//fra/paymentDate/dateAdjustments/businessDayConvention,1,4)"/>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:value-of select="substring(/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/paymentDates/paymentDatesAdjustments/businessDayConvention,1,4)"/>
					</xsl:when>
				</xsl:choose>
			</FloatConvention>
			<FloatCalcPeriodDatesConvention>
				<xsl:if test="$productType='OIS' or $productType='SingleCurrencyInterestRateSwap'">
					<xsl:value-of select="substring(/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/ calculationPeriodDatesAdjustments/businessDayConvention,1,4)"/>
				</xsl:if>
			</FloatCalcPeriodDatesConvention>
			<FloatTerminationDateConvention>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption'">
					<xsl:value-of select=" substring(/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/calculationPeriodDates/terminationDate/dateAdjustments/businessDayConvention,1,4)"/>
				</xsl:if>
			</FloatTerminationDateConvention>
			<FloatConvention_2/>
			<FloatTerminationDateConvention_2/>
			<FloatingRateIndex>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption'">
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/calculationPeriodAmount/calculation/floatingRateCalculation/floatingRateIndex"/>
					</xsl:when>
					<xsl:when test="$productType='FRA'">
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//fra/floatingRateIndex"/>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodAmount/calculation/floatingRateCalculation/floatingRateIndex"/>
					</xsl:when>
					<xsl:when test="$productType='Inflation Swap'">
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/calculationPeriodAmount/calculation/inflationRateCalculation/floatingRateIndex"/>
					</xsl:when>
				</xsl:choose>
			</FloatingRateIndex>
			<FloatingRateIndex_2/>
			<InflationLag>
				<xsl:if test="$productType='Inflation Swap'">
					<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/calculationPeriodAmount/calculation/inflationRateCalculation/inflationLag/periodMultiplier"/>
					<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/calculationPeriodAmount/calculation/inflationRateCalculation/inflationLag/period"/>
				</xsl:if>
			</InflationLag>
			<IndexSource>
				<xsl:if test="$productType='Inflation Swap'">
					<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/calculationPeriodAmount/calculation/inflationRateCalculation/indexSource"/>
				</xsl:if>
			</IndexSource>
			<InterpolationMethod>
				<xsl:if test="$productType='Inflation Swap'">
					<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/calculationPeriodAmount/calculation/inflationRateCalculation/interpolationMethod"/>
				</xsl:if>
			</InterpolationMethod>
			<InitialIndexLevel>
				<xsl:if test="$productType='Inflation Swap'">
					<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/calculationPeriodAmount/calculation/inflationRateCalculation/initialIndexLevel"/>
				</xsl:if>
			</InitialIndexLevel>
			<RelatedBond/>
			<IndexTenor1>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' and /SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbFrontAndBackStubs">
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/initialStub/floatingRate[1]/indexTenor/periodMultiplier"/>
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/initialStub/floatingRate[1]/indexTenor/period"/>
					</xsl:when>
					<xsl:when test="$productType='FRA'">
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//fra/indexTenor[1]/periodMultiplier"/>
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//fra/indexTenor[1]/period"/>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
                        <xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/stubCalculationPeriodAmount/initialStub/floatingRate/indexTenor/periodMultiplier"/>
                        <xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/stubCalculationPeriodAmount/initialStub/floatingRate/indexTenor/period"/>
					</xsl:when>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='Swaption'">
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount//floatingRate[1]/indexTenor/periodMultiplier"/>
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount//floatingRate[1]/indexTenor/period"/>
					</xsl:when>
				</xsl:choose>
			</IndexTenor1>
			<IndexTenor1_2/>
			<LinearInterpolation>
				<xsl:choose>
					<xsl:when test="$productType='FRA'">
						<xsl:value-of select="string(boolean(/SWBML/swbStructuredTradeDetails/FpML/trade//fra/indexTenor[2]))"/>
					</xsl:when>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' and /SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbFrontAndBackStubs and /SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/initialStub/floatingRate[1]">
						<xsl:value-of select="string(boolean(/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/initialStub/floatingRate[2]))"/>
					</xsl:when>
					<xsl:when test="($productType='SingleCurrencyInterestRateSwap' or $productType='Swaption') and /SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount//floatingRate[1]">
						<xsl:value-of select="string(boolean(/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount//floatingRate[2]))"/>
					</xsl:when>
					<xsl:when test="$productType='CapFloor' and /SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/stubCalculationPeriodAmount//floatingRate[1]">
						<xsl:value-of select="string(boolean(/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/stubCalculationPeriodAmount//floatingRate[2]))"/>
					</xsl:when>
				</xsl:choose>
			</LinearInterpolation>
			<LinearInterpolation_2/>
			<NoStubLinearInterpolation>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='Swaption'">
						<!-- not applicable for OIS -->
						<xsl:value-of select="string(boolean(/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbNoStubLinearInterpolation[@href=concat('#',$floatingLegId)]))"/>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:variable name="capFloorFloatingLegId" select="/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/@id"/>
						<xsl:value-of select="string(boolean(/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbNoStubLinearInterpolation[@href=concat('#',$capFloorFloatingLegId)]))"/>
					</xsl:when>
				</xsl:choose>
			</NoStubLinearInterpolation>
			<NoStubLinearInterpolation2/>
			<IndexTenor2>
				<xsl:choose>
					<xsl:when test="$productType='FRA'">
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//fra/indexTenor[2]/periodMultiplier"/>
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//fra/indexTenor[2]/period"/>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//capFloor/capFloorStream/stubCalculationPeriodAmount//floatingRate[2]/indexTenor/periodMultiplier"/>
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//capFloor/capFloorStream/stubCalculationPeriodAmount//floatingRate[2]/indexTenor/period"/>
					</xsl:when>
				</xsl:choose>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' and /SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbFrontAndBackStubs">
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/initialStub/floatingRate[2]/indexTenor/periodMultiplier"/>
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/initialStub/floatingRate[2]/indexTenor/period"/>
					</xsl:when>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='Swaption'">
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount//floatingRate[2]/indexTenor/periodMultiplier"/>
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount//floatingRate[2]/indexTenor/period"/>
					</xsl:when>
				</xsl:choose>
			</IndexTenor2>
			<IndexTenor2_2/>
			<InitialInterpolationIndex>
				<xsl:choose>
					<xsl:when test="$productType = 'SingleCurrencyInterestRateSwap' and /SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbFrontAndBackStubs and count(/SWBML/swbStructuredTradeDetails/FpML/trade/swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/initialStub/floatingRate)=2 and /SWBML/swbStructuredTradeDetails/FpML/trade/swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/initialStub/floatingRate[1]/floatingRateIndex != /SWBML/swbStructuredTradeDetails/FpML/trade/swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/initialStub/floatingRate[2]/floatingRateIndex">
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/initialStub/floatingRate[1]/floatingRateIndex"/>
					</xsl:when>
					<xsl:when test="($productType = 'SingleCurrencyInterestRateSwap' or $productType = 'Swaption') and count(/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/initialStub/floatingRate)=2 and /SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/initialStub/floatingRate[1]/floatingRateIndex != /SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/initialStub/floatingRate[2]/floatingRateIndex">
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/initialStub/floatingRate[1]/floatingRateIndex"/>
					</xsl:when>
					<xsl:when test="count(/SWBML/swbStructuredTradeDetails/FpML/trade//capFloor/capFloorStream/stubCalculationPeriodAmount//floatingRate)=2 and /SWBML/swbStructuredTradeDetails/FpML/trade//capFloor/capFloorStream/stubCalculationPeriodAmount//floatingRate[1]/floatingRateIndex != /SWBML/swbStructuredTradeDetails/FpML/trade//capFloor/capFloorStream/stubCalculationPeriodAmount//floatingRate[2]/floatingRateIndex">
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//capFloor/capFloorStream/stubCalculationPeriodAmount//floatingRate[1]/floatingRateIndex"/>
					</xsl:when>
				</xsl:choose>
			</InitialInterpolationIndex>
			<InitialInterpolationIndex_2/>
			<SpreadOverIndex>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='CapFloor' or $productType='Swaption'">
					<!-- not applicable for OIS -->
					<xsl:choose>
						<xsl:when test="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/calculationPeriodAmount/calculation/floatingRateCalculation/spreadSchedule/initialValue">
							<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/calculationPeriodAmount/calculation/floatingRateCalculation/spreadSchedule/initialValue"/>
						</xsl:when>
						<xsl:when test="/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodAmount/calculation/floatingRateCalculation/spreadSchedule/initialValue">
							<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodAmount/calculation/floatingRateCalculation/spreadSchedule/initialValue"/>
						</xsl:when>
						<xsl:otherwise>0</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</SpreadOverIndex>
			<SpreadOverIndex_2/>
			<FirstFixingRate>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='Swaption'">
					<!-- not applicable for OIS -->
					<!-- stubRate if present takes precedence over initialRate -->
					<xsl:choose>
						<xsl:when test="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/stubCalculationPeriodAmount/initialStub/stubRate">
							<!-- Front stub initialRate --> 
                            <xsl:variable name="initialRate" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/stubCalculationPeriodAmount/initialStub/stubRate)"/>
                            <xsl:choose>
                                <!-- ignore an initialRate of 0.  Treat the same as if initialRate was not specified -->
                                <xsl:when test="number($initialRate) = 0"/>
                                <xsl:otherwise> <xsl:value-of select="$initialRate"/> </xsl:otherwise>
                            </xsl:choose>   					
						</xsl:when>
						<xsl:when test="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/calculationPeriodAmount/calculation/floatingRateCalculation/initialRate">
							<!-- index initialRate (no stubs) -->
                            <xsl:variable name="initialRate" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/calculationPeriodAmount/calculation/floatingRateCalculation/initialRate)"/>
                            <xsl:choose>
                                <!-- ignore an initialRate of 0.  Treat the same as if initialRate was not specified -->
                                <xsl:when test="number($initialRate) = 0"/>
                                <xsl:otherwise> <xsl:value-of select="$initialRate"/> </xsl:otherwise>
                            </xsl:choose>   
						</xsl:when>
					</xsl:choose>
				</xsl:if>
			</FirstFixingRate>
			<FirstFixingRate_2/>
			<FixingDaysOffset>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption'">
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/resetDates/fixingDates/periodMultiplier"/>
					</xsl:when>
					<xsl:when test="$productType='FRA'">
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//fra/fixingDateOffset/periodMultiplier"/>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/resetDates/fixingDates/periodMultiplier"/>
					</xsl:when>
				</xsl:choose>
			</FixingDaysOffset>
			<FixingDaysOffset_2/>
			<FixingHolidayCentres>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption'">
						<xsl:apply-templates select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/resetDates/fixingDates/businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:when>
					<xsl:when test="$productType='FRA'">
						<xsl:apply-templates select="/SWBML/swbStructuredTradeDetails/FpML/trade//fra/fixingDateOffset/businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:apply-templates select="/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/resetDates/fixingDates/businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:when>
				</xsl:choose>
			</FixingHolidayCentres>
			<FixingHolidayCentres_2/>
			<ResetInArrears>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='Swaption'">
						<xsl:value-of select="string(boolean(/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/resetDates[resetRelativeTo='CalculationPeriodEndDate']))"/>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:value-of select="string(boolean(/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/resetDates[resetRelativeTo='CalculationPeriodEndDate']))"/>
					</xsl:when>
				</xsl:choose>
			</ResetInArrears>
			<ResetInArrears_2/>
			<FirstFixingDifferent>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='Swaption'">
					<xsl:value-of select="string(boolean(/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/resetDates/initialFixingDate))"/>
				</xsl:if>
			</FirstFixingDifferent>
			<FirstFixingDifferent_2/>
			<FirstFixingDaysOffset>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='Swaption'">
					<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/resetDates/initialFixingDate/periodMultiplier"/>
				</xsl:if>
			</FirstFixingDaysOffset>
			<FirstFixingDaysOffset_2/>
			<FirstFixingHolidayCentres>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption'">
					<xsl:apply-templates select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/resetDates/initialFixingDate/businessCenters">
						<xsl:sort select="."/>
					</xsl:apply-templates>
				</xsl:if>
			</FirstFixingHolidayCentres>
			<FirstFixingHolidayCentres_2/>
			<PaymentHolidayCentres>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption'">
						<xsl:apply-templates select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/paymentDates/paymentDatesAdjustments/businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:when>
					<xsl:when test="$productType='FRA'">
						<xsl:apply-templates select="/SWBML/swbStructuredTradeDetails/FpML/trade//fra/paymentDate/dateAdjustments/businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:apply-templates select="/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/paymentDates/paymentDatesAdjustments/businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:when>
				</xsl:choose>
			</PaymentHolidayCentres>
			<PaymentHolidayCentres_2>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap'">
					<xsl:apply-templates select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='fixedLeg']/paymentDates/paymentDatesAdjustments/businessCenters">
						<xsl:sort select="."/>
					</xsl:apply-templates>
				</xsl:if>
			</PaymentHolidayCentres_2>
			<PaymentLag>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='CapFloor'">
					<xsl:choose>
						<xsl:when test="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/paymentDates/paymentDaysOffset">
							<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/paymentDates/paymentDaysOffset/periodMultiplier"/>
						</xsl:when>
						<xsl:when test="/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/paymentDates/paymentDaysOffset">
							<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/paymentDates/paymentDaysOffset/periodMultiplier"/>
						</xsl:when>
						<xsl:otherwise>0</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</PaymentLag>
			<PaymentLag_2/>
			<RollHolidayCentres>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption'">
						<xsl:choose>
							<xsl:when test="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/calculationPeriodDatesAdjustments/businessDayConvention != 'NONE'">
								<xsl:apply-templates select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/calculationPeriodDatesAdjustments/businessCenters">
									<xsl:sort select="."/>
								</xsl:apply-templates>
							</xsl:when>
							<xsl:when test="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/terminationDate/dateAdjustments/businessDayConvention != 'NONE'">
								<xsl:apply-templates select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/terminationDate/dateAdjustments/businessCenters">
									<xsl:sort select="."/>
								</xsl:apply-templates>
							</xsl:when>
							<xsl:otherwise>
								<xsl:apply-templates select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/effectiveDate/dateAdjustments/businessCenters">
									<xsl:sort select="."/>
								</xsl:apply-templates>
							</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:apply-templates select="/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodDates/calculationPeriodDatesAdjustments/businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:when>
				</xsl:choose>
			</RollHolidayCentres>
			<RollHolidayCentres_2>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap'">
					<xsl:apply-templates select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$fixedLeg]/calculationPeriodDates/calculationPeriodDatesAdjustments/businessCenters">
						<xsl:sort select="."/>
					</xsl:apply-templates>
				</xsl:if>
			</RollHolidayCentres_2>
			<AdjustFixedStartDate>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption'">
					<xsl:variable name="effDateBusDayConv" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$fixedLeg]/calculationPeriodDates/effectiveDate/dateAdjustments/businessDayConvention)"/>
					<xsl:choose>
						<xsl:when test="$effDateBusDayConv='NONE'">false</xsl:when>
						<xsl:otherwise>true</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</AdjustFixedStartDate>
			<AdjustFloatStartDate>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption'">
						<xsl:variable name="effDateBusDayConv" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/effectiveDate/dateAdjustments/businessDayConvention)"/>
						<xsl:choose>
							<xsl:when test="$effDateBusDayConv='NONE'">false</xsl:when>
							<xsl:otherwise>true</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:variable name="effDateBusDayConv" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodDates/effectiveDate/dateAdjustments/businessDayConvention)"/>
						<xsl:choose>
							<xsl:when test="$effDateBusDayConv='NONE'">false</xsl:when>
							<xsl:otherwise>true</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
				</xsl:choose>
			</AdjustFloatStartDate>
			<AdjustFloatStartDate_2/>
			<AdjustRollEnd>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='CapFloor'">
					<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption'">
						<xsl:variable name="fixedCalcPeriodBusDayConv" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='fixedLeg']/calculationPeriodDates/calculationPeriodDatesAdjustments/businessDayConvention)"/>
						<xsl:choose>
							<xsl:when test="$fixedCalcPeriodBusDayConv='NONE'">false</xsl:when>
							<xsl:otherwise>true</xsl:otherwise>
						</xsl:choose>
					</xsl:if>
				</xsl:if>
			</AdjustRollEnd>
			<AdjustFloatRollEnd>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption'">
						<xsl:choose>
							<xsl:when test="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/calculationPeriodDatesAdjustments/businessDayConvention = 'NONE'">false</xsl:when>
							<xsl:otherwise>true</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:choose>
							<xsl:when test="/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodDates/calculationPeriodDatesAdjustments/businessDayConvention = 'NONE'">false</xsl:when>
							<xsl:otherwise>true</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
				</xsl:choose>
			</AdjustFloatRollEnd>
			<AdjustFloatRollEnd_2/>
			<AdjustFixedFinalRollEnd>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption'">
					<xsl:variable name="termDateBusDayConv" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='fixedLeg']/calculationPeriodDates/terminationDate/dateAdjustments/businessDayConvention)"/>
					<xsl:choose>
						<xsl:when test="$termDateBusDayConv='NONE'">false</xsl:when>
						<xsl:otherwise>true</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</AdjustFixedFinalRollEnd>
			<AdjustFinalRollEnd>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption'">
						<xsl:variable name="termDateBusDayConv" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/calculationPeriodDates/terminationDate/dateAdjustments/businessDayConvention)"/>
						<xsl:choose>
							<xsl:when test="$termDateBusDayConv='NONE'">false</xsl:when>
							<xsl:otherwise>true</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:variable name="termDateBusDayConv" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodDates/terminationDate/dateAdjustments/businessDayConvention)"/>
						<xsl:choose>
							<xsl:when test="$termDateBusDayConv='NONE'">false</xsl:when>
							<xsl:otherwise>true</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
				</xsl:choose>
			</AdjustFinalRollEnd>
			<AdjustFinalRollEnd_2/>
			<CompoundingMethod>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='Swaption'">
						<!-- not applicable for OIS -->
						<xsl:variable name="compoundingMethod" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/calculationPeriodAmount/calculation/compoundingMethod)"/>
						<xsl:choose>
							<xsl:when test="$compoundingMethod='Flat'">F</xsl:when>
							<!-- Flat -->
							<xsl:when test="$compoundingMethod='Straight'">S</xsl:when>
							<!-- Straight -->
							<xsl:when test="$compoundingMethod='SpreadExclusive'">E</xsl:when>
							<!-- Spread Exclusive -->
							<xsl:otherwise>N</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:variable name="compoundingMethod" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodAmount/calculation/compoundingMethod)"/>
						<xsl:choose>
							<xsl:when test="$compoundingMethod='Flat'">F</xsl:when>
							<!-- Flat -->
							<xsl:when test="$compoundingMethod='Straight'">S</xsl:when>
							<!-- Straight -->
							<xsl:when test="$compoundingMethod='SpreadExclusive'">E</xsl:when>
							<!-- Spread Exclusive -->
							<xsl:otherwise>N</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
				</xsl:choose>
			</CompoundingMethod>
			<CompoundingMethod_2/>
			<AveragingMethod/>
			<AveragingMethod_2/>
			<FloatingRateMultiplier/>
			<FloatingRateMultiplier_2/>
			<DesignatedMaturity>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap'">
					<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/calculationPeriodAmount/calculation/floatingRateCalculation/indexTenor/periodMultiplier"/>
					<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='floatingLeg']/calculationPeriodAmount/calculation/floatingRateCalculation/indexTenor/period"/>
                </xsl:if>
                <xsl:if test="$productType='CapFloor'">
                    <xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodAmount/calculation/floatingRateCalculation/indexTenor/periodMultiplier"/>
                    <xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodAmount/calculation/floatingRateCalculation/indexTenor/period"/>
             </xsl:if>
			</DesignatedMaturity>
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
			<CalculationPeriodDays>
				<xsl:choose>
					<xsl:when test="$productType='FRA'">
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//fra/calculationPeriodNumberOfDays"/>
					</xsl:when>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' and $referenceCurrency='BRL'">
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbFutureValue/calculationPeriodNumberOfDays"/>
					</xsl:when>
				</xsl:choose>
			</CalculationPeriodDays>
			<FraDiscounting>
				<xsl:if test="$productType='FRA'">
					<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//fra/fraDiscounting"/>
				</xsl:if>
			</FraDiscounting>
			<NoBreak>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='Swaption' or $productType='CapFloor' or $productType='OIS'">
					<xsl:value-of select="string(boolean(/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbNoEarlyTerminationProvision))"/>
				</xsl:if>
			</NoBreak>
			<HasBreak>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='Swaption'or $productType='CapFloor' or $productType='OIS'">
					<xsl:value-of select="string(boolean(/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbEarlyTerminationProvision))"/>
				</xsl:if>
			</HasBreak>
			<!-- OM = Optional - Mutual; M = Mandatory -->
			<BreakType>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='Swaption'or $productType='CapFloor' or $productType='OIS'">
					<xsl:choose>
						<xsl:when test="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbEarlyTerminationProvision/swbOptionalEarlyTermination">OM</xsl:when>
						<xsl:when test="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbEarlyTerminationProvision/swbMandatoryEarlyTerminationDate">M</xsl:when>
					</xsl:choose>
				</xsl:if>
			</BreakType>
			<BreakFirstDate>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='Swaption'or $productType='CapFloor' or $productType='OIS'">
					<xsl:choose>
						<xsl:when test="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbEarlyTerminationProvision/swbOptionalEarlyTermination/swbOptionalEarlyTerminationDate">
							<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbEarlyTerminationProvision/swbOptionalEarlyTermination/swbOptionalEarlyTerminationDate/periodMultiplier"/>
							<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbEarlyTerminationProvision/swbOptionalEarlyTermination/swbOptionalEarlyTerminationDate/period"/>
						</xsl:when>
						<xsl:otherwise>
							<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbEarlyTerminationProvision/swbMandatoryEarlyTerminationDate/periodMultiplier"/>
							<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbEarlyTerminationProvision/swbMandatoryEarlyTerminationDate/period"/>
						</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</BreakFirstDate>
			<BreakFrequency>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='Swaption'or $productType='CapFloor' or $productType='OIS'">
					<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbEarlyTerminationProvision/swbOptionalEarlyTermination/swbOptionalEarlyTerminationFrequency/periodMultiplier"/>
					<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbEarlyTerminationProvision/swbOptionalEarlyTermination/swbOptionalEarlyTerminationFrequency/period"/>
				</xsl:if>
			</BreakFrequency>
			<ExchangeUnderlying>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap'">
					<xsl:value-of select="string(boolean(/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbAssociatedBonds))"/>
				</xsl:if>
			</ExchangeUnderlying>
			<SpreadCurrency/>
			<SwapSpread>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap'">
					<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbAssociatedBonds/swbNegotiatedSpreadRate"/>
				</xsl:if>
			</SwapSpread>
			<BondId1>
				<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbAssociatedBonds/swbBondDetails[position()=1]/swbBondId"/>
			</BondId1>
			<BondName1>
				<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbAssociatedBonds/swbBondDetails[position()=1]/swbBondName"/>
			</BondName1>
			<BondAmount1>
				<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbAssociatedBonds/swbBondDetails[position()=1]/swbBondFaceAmount"/>
			</BondAmount1>
			<BondPrice1>
				<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbAssociatedBonds/swbBondDetails[position()=1]/swbBondPrice"/>
			</BondPrice1>
			<BondId2>
				<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbAssociatedBonds/swbBondDetails[position()=2]/swbBondId"/>
			</BondId2>
			<BondName2>
				<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbAssociatedBonds/swbBondDetails[position()=2]/swbBondName"/>
			</BondName2>
			<BondAmount2>
				<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbAssociatedBonds/swbBondDetails[position()=2]/swbBondFaceAmount"/>
			</BondAmount2>
			<BondPrice2>
				<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbAssociatedBonds/swbBondDetails[position()=2]/swbBondPrice"/>
			</BondPrice2>
			<StubAt>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='CapFloor'">
					<xsl:choose>
						<xsl:when test="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbStubPosition">
							<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbStubPosition"/>
                        </xsl:when>
                        <xsl:when
                            test="SWBML/swbStructuredTradeDetails/FpML/trade/swaption/swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/finalStub">End</xsl:when>
                        <xsl:when test="/SWBML/swbStructuredTradeDetails/FpML/trade/swaption/swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/initialStub">Start</xsl:when>
						<xsl:otherwise>Start</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</StubAt>
			<FixedStub>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption'">
					<xsl:choose>
						<xsl:when test="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbStubLength [@href=concat('#',$fixedLegId)]">
							<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbStubLength [@href=concat('#',$fixedLegId)]"/>
						</xsl:when>
						<xsl:otherwise>Short</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</FixedStub>
			<FloatStub>
				<xsl:choose>
					<xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption'">
						<xsl:choose>
							<xsl:when test="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbStubLength [@href=concat('#',$floatingLegId)]">
								<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbStubLength [@href=concat('#',$floatingLegId)]"/>
							</xsl:when>
							<xsl:otherwise>Short</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:choose>
							<xsl:when test="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbStubLength">
								<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbStubLength"/>
							</xsl:when>
							<xsl:otherwise>Short</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
				</xsl:choose>
			</FloatStub>
			<FloatStub_2/>
			<FrontAndBackStubs>
				<xsl:if test="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbFrontAndBackStubs">true</xsl:if>
			</FrontAndBackStubs>
			<FixedBackStub>
				<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbFrontAndBackStubs/swbStubLength[@href=$fixedLegId]"/>
			</FixedBackStub>
			<FloatBackStub>
				<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbFrontAndBackStubs/swbStubLength[@href=$floatingLegId]"/>
			</FloatBackStub>
			<BackStubIndexTenor1>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' and /SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbFrontAndBackStubs">
					<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/finalStub/floatingRate[1]/indexTenor/periodMultiplier"/>
					<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/finalStub/floatingRate[1]/indexTenor/period"/>
				</xsl:if>
			</BackStubIndexTenor1>
			<BackStubIndexTenor2>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' and /SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbFrontAndBackStubs">
					<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/finalStub/floatingRate[2]/indexTenor/periodMultiplier"/>
					<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/finalStub/floatingRate[2]/indexTenor/period"/>
				</xsl:if>
			</BackStubIndexTenor2>
			<BackStubLinearInterpolation>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' and /SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbFrontAndBackStubs and /SWBML/swbStructuredTradeDetails/FpML/trade/swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/finalStub/floatingRate[1]">
					<xsl:value-of select="string(boolean(/SWBML/swbStructuredTradeDetails/FpML/trade/swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/finalStub/floatingRate[2]))"/>
				</xsl:if>
			</BackStubLinearInterpolation>
			<BackStubInitialInterpIndex>
				<xsl:if test="$productType = 'SingleCurrencyInterestRateSwap' and /SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbFrontAndBackStubs and count(/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/finalStub/floatingRate)=2 and /SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/finalStub/floatingRate[1]/floatingRateIndex != /SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/finalStub/floatingRate[2]/floatingRateIndex">
					<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/finalStub/floatingRate[1]/floatingRateIndex"/>
				</xsl:if>
			</BackStubInitialInterpIndex>
			<NoBackStubLinearInterpolation>
				<xsl:if test="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbFrontAndBackStubs/swbNoStubLinearInterpolation">true</xsl:if>
			</NoBackStubLinearInterpolation>
			<FirstFixedRegPdStartDate>
				<xsl:if test="/SWBML/swbStructuredTradeDetails/FpML/trade/swap/swapStream[position()=$fixedLeg]/calculationPeriodDates/firstRegularPeriodStartDate">
					<xsl:call-template name="formatDate">
						<xsl:with-param name="date" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade/swap/swapStream[position()=$fixedLeg]/calculationPeriodDates/firstRegularPeriodStartDate)"/>
					</xsl:call-template>
				</xsl:if>
			</FirstFixedRegPdStartDate>
			<FirstFloatRegPdStartDate>
				<xsl:if test="/SWBML/swbStructuredTradeDetails/FpML/trade/swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/firstRegularPeriodStartDate">
					<xsl:call-template name="formatDate">
						<xsl:with-param name="date" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade/swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/firstRegularPeriodStartDate)"/>
					</xsl:call-template>
				</xsl:if>
			</FirstFloatRegPdStartDate>
			<LastFixedRegPdEndDate>
				<xsl:if test="/SWBML/swbStructuredTradeDetails/FpML/trade/swap/swapStream[position()=$fixedLeg]/calculationPeriodDates/lastRegularPeriodEndDate">
					<xsl:call-template name="formatDate">
						<xsl:with-param name="date" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade/swap/swapStream[position()=$fixedLeg]/calculationPeriodDates/lastRegularPeriodEndDate)"/>
					</xsl:call-template>
				</xsl:if>
			</LastFixedRegPdEndDate>
			<LastFloatRegPdEndDate>
				<xsl:if test="/SWBML/swbStructuredTradeDetails/FpML/trade/swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/lastRegularPeriodEndDate">
					<xsl:call-template name="formatDate">
						<xsl:with-param name="date" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade/swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/lastRegularPeriodEndDate)"/>
					</xsl:call-template>
				</xsl:if>
			</LastFloatRegPdEndDate>
			<MasterAgreement>
				<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbMasterAgreementType"/>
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
							<xsl:when test="/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodAmount/calculation/floatingRateCalculation/capRateSchedule  and /SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodAmount/calculation/floatingRateCalculation/floorRateSchedule">Cap Floor Straddle</xsl:when>
							<xsl:when test="/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodAmount/calculation/floatingRateCalculation/capRateSchedule">Cap</xsl:when>
							<xsl:when test="/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodAmount/calculation/floatingRateCalculation/floorRateSchedule">Floor</xsl:when>
						</xsl:choose>
					</xsl:when>
					<xsl:when test="$productType='Swaption'">
						<xsl:variable name="straddle" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade/swaption/swaptionStraddle)"/>
						<xsl:variable name="swaptionBuyer" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade/swaption/buyerPartyReference/@href)"/>
						<xsl:variable name="swapFixedPayer" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade//swap/swapStream[@id='fixedLeg']/payerPartyReference/@href)"/>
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
						<xsl:with-param name="date" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade/swaption/europeanExercise/expirationDate/adjustableDate/unadjustedDate)"/>
					</xsl:call-template>
				</xsl:if>
			</OptionExpirationDate>
			<OptionHolidayCentres>
				<xsl:if test="$productType='Swaption'">
					<xsl:apply-templates select="/SWBML/swbStructuredTradeDetails/FpML/trade/swaption/europeanExercise/expirationDate/adjustableDate/dateAdjustments/businessCenters"/>
				</xsl:if>
			</OptionHolidayCentres>
			<OptionEarliestTime>
				<xsl:if test="$productType='Swaption'">
					<xsl:call-template name="formatTime">
						<xsl:with-param name="time" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade/swaption/europeanExercise/earliestExerciseTime/hourMinuteTime)"/>
					</xsl:call-template>
				</xsl:if>
			</OptionEarliestTime>
			<OptionExpiryTime>
				<xsl:if test="$productType='Swaption'">
					<xsl:call-template name="formatTime">
						<xsl:with-param name="time" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade/swaption/europeanExercise/expirationTime/hourMinuteTime)"/>
					</xsl:call-template>
				</xsl:if>
			</OptionExpiryTime>
			<OptionSpecificExpiryTime/>
			<OptionLocation>
				<xsl:if test="$productType='Swaption'">
					<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/swaption/europeanExercise/expirationTime/businessCenter"/>
				</xsl:if>
			</OptionLocation>
			<OptionAutomaticExercise>
				<xsl:if test="$productType='Swaption'">
					<xsl:value-of select="string(boolean(/SWBML/swbStructuredTradeDetails/FpML/trade/swaption/exerciseProcedure/automaticExercise))"/>
				</xsl:if>
			</OptionAutomaticExercise>
			<OptionThreshold>
				<xsl:if test="$productType='Swaption'">
					<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/swaption/exerciseProcedure/automaticExercise/thresholdRate"/>
				</xsl:if>
			</OptionThreshold>
			<ManualExercise>
				<xsl:if test="$productType='Swaption'">
					<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/swaption/exerciseProcedure/manualExercise/fallbackExercise"/>
				</xsl:if>
			</ManualExercise>
			<OptionWrittenExerciseConf>
				<xsl:if test="$productType='Swaption'">
					<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/swaption/exerciseProcedure/followUpConfirmation"/>
				</xsl:if>
			</OptionWrittenExerciseConf>
			<OptionSettlement>
				<xsl:if test="$productType='Swaption'">
					<xsl:choose>
						<xsl:when test="/SWBML/swbStructuredTradeDetails/FpML/trade/swaption/cashSettlement">Cash</xsl:when>
						<xsl:otherwise>Physical</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</OptionSettlement>
			<OptionCashSettlementMethod>
				<xsl:if test="$productType='Swaption'">
					<xsl:if test="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbCollateralizedCashPrice">Collateralized Cash Price</xsl:if>
				</xsl:if>
			</OptionCashSettlementMethod>
			<OptionCashSettlementQuotationRate>
				<xsl:if test="$productType='Swaption' and /SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbCollateralizedCashPrice">
					<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbCollateralizedCashPrice/quotationRateType"/>
				</xsl:if>
			</OptionCashSettlementQuotationRate>
			<OptionCashSettlementRateSource>
				<xsl:if test="$productType='Swaption'">
					<xsl:choose>
						<xsl:when test="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbCollateralizedCashPrice/settlementRateSource/informationSource/rateSourcePage">
							<xsl:variable name="pageString" select="' Page '"/>
							<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbCollateralizedCashPrice/settlementRateSource/informationSource/rateSource"/>
							<xsl:value-of select="$pageString"/>
							<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbCollateralizedCashPrice/settlementRateSource/informationSource/rateSourcePage"/>
						</xsl:when>
						<xsl:when test="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbCollateralizedCashPrice/settlementRateSource/informationSource/rateSource[.='ISDA']">ISDA Source</xsl:when>
						<xsl:when test="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbCollateralizedCashPrice">Reference Banks</xsl:when>
					</xsl:choose>
				</xsl:if>
			</OptionCashSettlementRateSource>
			<OptionCashSettlementReferenceBanks>
				<xsl:if test="$productType='Swaption'">
					<xsl:if test="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbCollateralizedCashPrice">Agreed on exercise</xsl:if>
				</xsl:if>
			</OptionCashSettlementReferenceBanks>
			<ClearedPhysicalSettlement>
				<xsl:if test="$productType='Swaption'">
					<xsl:value-of select="string(boolean(/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbTradeHeader/swbClearedPhysicalSettlement = 'true'))"/>
				</xsl:if>
			</ClearedPhysicalSettlement>
			<Premium>
				<Currency/>
				<Amount>
					<xsl:choose>
						<xsl:when test="$productType='CapFloor'">
							<xsl:choose>
								<xsl:when test="/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/additionalPayment[1]">
									<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/additionalPayment[1]/paymentAmount/amount"/>
								</xsl:when>
								<xsl:otherwise>0</xsl:otherwise>
							</xsl:choose>
						</xsl:when>
						<xsl:when test="$productType='Swaption'">
							<xsl:choose>
								<xsl:when test="/SWBML/swbStructuredTradeDetails/FpML/trade/swaption/premium">
									<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/swaption/premium/paymentAmount/amount"/>
								</xsl:when>
								<xsl:otherwise>0</xsl:otherwise>
							</xsl:choose>
						</xsl:when>
					</xsl:choose>
				</Amount>
				<Date>
					<xsl:choose>
						<xsl:when test="$productType='CapFloor'">
							<xsl:if test="/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/additionalPayment[1]">
								<xsl:call-template name="formatDate">
									<xsl:with-param name="date" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade/capFloor/additionalPayment[1]/paymentDate/unadjustedDate)"/>
								</xsl:call-template>
							</xsl:if>
						</xsl:when>
						<xsl:when test="$productType='Swaption'">
							<xsl:if test="/SWBML/swbStructuredTradeDetails/FpML/trade/swaption/premium">
								<xsl:call-template name="formatDate">
									<xsl:with-param name="date" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade/swaption/premium/paymentDate/unadjustedDate)"/>
								</xsl:call-template>
							</xsl:if>
						</xsl:when>
					</xsl:choose>
				</Date>
			</Premium>
			<PremiumHolidayCentres>
				<xsl:if test="$productType='Swaption'">
					<xsl:apply-templates select="/SWBML/swbStructuredTradeDetails/FpML/trade/swaption/premium/paymentDate/dateAdjustments/businessCenters">
						<xsl:sort select="."/>
					</xsl:apply-templates>
				</xsl:if>
			</PremiumHolidayCentres>
			<xsl:if test="$productType='SingleCurrencyInterestRateSwap'">
				<xsl:apply-templates select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbAssociatedFuture"/>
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
			<ContractualDefinitions>
				<!-- check trade type is OIS, IRS, Swaption, CapFloor or  FRA-->
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='CapFloor' or $productType='Swaption' or $productType='FRA'">
					<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbContractualDefinitions"/>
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
			<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='CapFloor'">
				<xsl:apply-templates select="/SWBML/swbStructuredTradeDetails/FpML/trade//additionalPayment"/>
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
			<!-- Non-deliverable tag - reusing existing equities tag -->
			<SettlementCurrency>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption'">
					<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbSettlementProvision/swbSettlementCurrency"/>
				</xsl:if>
			</SettlementCurrency>
			<SettlementCurrency_2/>
			<SettlementDateOffset/>
			<SettlementType/>
			<FxDeterminationMethod/>
			<ReferencePriceSource/>
			<ReferencePricePage/>
			<ReferencePriceTime/>
			<ReferencePriceCity/>
			<ReferenceCurrency>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption'">
					<xsl:value-of select="$referenceCurrency"/>
				</xsl:if>
			</ReferenceCurrency>
			<ReferenceCurrency_2/>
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
			<IndependentAmount>
				<Payer/>
				<Currency/>
				<Amount/>
			</IndependentAmount>
			<!-- Brokerage -->
			<xsl:apply-templates select="/SWBML/swbStructuredTradeDetails/FpML/trade/otherPartyPayment"/>
			<!--Non-deliverable-->
			<SettlementRateOption>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption'">
					<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbSettlementProvision/swbNonDeliverableSettlement/swbSettlementRateOption"/>
				</xsl:if>
			</SettlementRateOption>
			<SettlementRateOption_2/>
			<FxFixingAdjustableDate>
				<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbSettlementProvision/swbNonDeliverableSettlement/swbFxFixingSchedule/unadjustedDate"/>
			</FxFixingAdjustableDate>
			<FxFixingPeriod>
				<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbSettlementProvision/swbNonDeliverableSettlement/swbFxFixingDate/periodMultiplier"/>
			</FxFixingPeriod>
			<FxFixingDayConvention>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS'">
					<xsl:value-of select="substring(/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbSettlementProvision/swbNonDeliverableSettlement//businessDayConvention,1,4)"/>
				</xsl:if>
			</FxFixingDayConvention>
			<FxFixingCentres>
				<xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS'">
					<xsl:apply-templates select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbSettlementProvision/swbNonDeliverableSettlement//businessCenters">
						<xsl:sort select="."/>
					</xsl:apply-templates>
				</xsl:if>
			</FxFixingCentres>
			<FxFixingPeriod_2/>
			<FxFixingDayConvention_2/>
			<FxFixingCentres_2/>
			<CalcAgentA>
				<xsl:if test="$referenceCurrency='BRL'">
					<xsl:choose>
						<xsl:when test="/SWBML/swbStructuredTradeDetails/FpML/trade/calculationAgent/calculationAgentParty[.='AsSpecifiedInMasterAgreement']">As Specified in Master Agreement</xsl:when>
						<xsl:when test="count(/SWBML/swbStructuredTradeDetails/FpML/trade/calculationAgent/calculationAgentPartyReference)=2">Joint</xsl:when>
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
					<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbFutureValue/swbNotionalFutureValue/amount"/>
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
				<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbTradeHeader/swbClientClearing"/>
			</ClientClearing>
			<ExternalInteropabilityId>
				<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbTradeHeader/swbExternalInteropabilityId"/>
			</ExternalInteropabilityId>
			<InteropNettingString>
				<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbTradeHeader/swbInteropNettingString"/>
			</InteropNettingString>
			<AutoSendForClearing>
				<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbTradeHeader/swbAutoSendForClearing"/>
			</AutoSendForClearing>
			<JFSAMandatoryClearingIndicator>
				<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbTradeHeader/swbMandatoryClearing[swbJurisdiction='JFSA']/swbMandatoryClearingIndicator"/>
			</JFSAMandatoryClearingIndicator>
			<!-- mandatory clearing -->
			<CFTCMandatoryClearingIndicator>
				<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbTradeHeader/swbMandatoryClearing[swbJurisdiction='DoddFrank']/swbMandatoryClearingIndicator"/>
			</CFTCMandatoryClearingIndicator>
			<CFTCClearingExemptIndicator1PartyId>
				<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/party[@id=substring-after(/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbTradeHeader/swbMandatoryClearing[swbJurisdiction='DoddFrank']/swbPartyExemption[1]/partyReference/@href,'#')]/partyId"/>
			</CFTCClearingExemptIndicator1PartyId>
			<CFTCClearingExemptIndicator1Value>
				<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbTradeHeader/swbMandatoryClearing[swbJurisdiction='DoddFrank']/swbPartyExemption[1]/swbExemption"/>
			</CFTCClearingExemptIndicator1Value>
			<CFTCClearingExemptIndicator2PartyId>
				<xsl:value-of select="/SWBML//swbStructuredTradeDetails/FpML/trade/party[@id=substring-after(/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbTradeHeader/swbMandatoryClearing[swbJurisdiction='DoddFrank']/swbPartyExemption[2]/partyReference/@href,'#')]/partyId"/>
			</CFTCClearingExemptIndicator2PartyId>
			<CFTCClearingExemptIndicator2Value>
				<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbTradeHeader/swbMandatoryClearing[swbJurisdiction='DoddFrank']/swbPartyExemption[2]/swbExemption"/>
			</CFTCClearingExemptIndicator2Value>
			<CFTCInterAffiliateExemption>
				<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbTradeHeader/swbMandatoryClearing[swbJurisdiction='DoddFrank']/swbInterAffiliateExemption"/>
			</CFTCInterAffiliateExemption>
			<PBEBTradeCFTCMandatoryClearingIndicator>
				<xsl:value-of select="/SWBML/swbGiveUp/swbInterDealerTransaction/swbMandatoryClearing[swbJurisdiction='DoddFrank']/swbMandatoryClearingIndicator"/>
			</PBEBTradeCFTCMandatoryClearingIndicator>
			<PBEBTradeCFTCClearingExemptIndicator1PartyId>
				<xsl:value-of select="
/SWBML/swbStructuredTradeDetails/FpML/trade/party[@id=substring-after(/SWBML/swbGiveUp/swbInterDealerTransaction/swbMandatoryClearing[swbJurisdiction='DoddFrank']/swbPartyExemption[1]/partyReference/@href,'#')]/partyId"/>
			</PBEBTradeCFTCClearingExemptIndicator1PartyId>
			<PBEBTradeCFTCClearingExemptIndicator1Value>
				<xsl:value-of select="/SWBML/swbGiveUp/swbInterDealerTransaction/swbMandatoryClearing[swbJurisdiction='DoddFrank']/swbPartyExemption[1]/swbExemption"/>
			</PBEBTradeCFTCClearingExemptIndicator1Value>
			<PBEBTradeCFTCClearingExemptIndicator2PartyId>
				<xsl:value-of select="
/SWBML/swbStructuredTradeDetails/FpML/trade/party[@id=substring-after(/SWBML/swbGiveUp/swbInterDealerTransaction/swbMandatoryClearing[swbJurisdiction='DoddFrank']/swbPartyExemption[2]/partyReference/@href,'#')]/partyId"/>
			</PBEBTradeCFTCClearingExemptIndicator2PartyId>
			<PBEBTradeCFTCClearingExemptIndicator2Value>
				<xsl:value-of select="/SWBML/swbGiveUp/swbInterDealerTransaction/swbMandatoryClearing[swbJurisdiction='DoddFrank']/swbPartyExemption[2]/swbExemption"/>
			</PBEBTradeCFTCClearingExemptIndicator2Value>
			<PBEBTradeCFTCInterAffiliateExemption>
				<xsl:value-of select="/SWBML/swbGiveUp/swbInterDealerTransaction/swbMandatoryClearing[swbJurisdiction='DoddFrank']/swbInterAffiliateExemption"/>
			</PBEBTradeCFTCInterAffiliateExemption>
			<PBClientTradeCFTCMandatoryClearingIndicator>
				<xsl:value-of select="/SWBML/swbGiveUp/swbCustomerTransaction/swbMandatoryClearing[swbJurisdiction='DoddFrank']/swbMandatoryClearingIndicator"/>
			</PBClientTradeCFTCMandatoryClearingIndicator>
			<PBClientTradeCFTCClearingExemptIndicator1PartyId>
				<xsl:value-of select="
/SWBML/swbStructuredTradeDetails/FpML/trade/party[@id=substring-after(/SWBML/swbGiveUp/swbCustomerTransaction/swbMandatoryClearing[swbJurisdiction='DoddFrank']/swbPartyExemption[1]/partyReference/@href,'#')]/partyId"/>
			</PBClientTradeCFTCClearingExemptIndicator1PartyId>
			<PBClientTradeCFTCClearingExemptIndicator1Value>
				<xsl:value-of select="/SWBML/swbGiveUp/swbCustomerTransaction/swbMandatoryClearing[swbJurisdiction='DoddFrank']/swbPartyExemption[1]/swbExemption"/>
			</PBClientTradeCFTCClearingExemptIndicator1Value>
			<PBClientTradeCFTCClearingExemptIndicator2PartyId>
				<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/party[@id=substring-after(/SWBML/swbGiveUp/swbCustomerTransaction/swbMandatoryClearing[swbJurisdiction='DoddFrank']/swbPartyExemption[2]/partyReference/@href,'#')]/partyId"/>
			</PBClientTradeCFTCClearingExemptIndicator2PartyId>
			<PBClientTradeCFTCClearingExemptIndicator2Value>
				<xsl:value-of select="/SWBML/swbGiveUp/swbCustomerTransaction/swbMandatoryClearing[swbJurisdiction='DoddFrank']/swbPartyExemption[2]/swbExemption"/>
			</PBClientTradeCFTCClearingExemptIndicator2Value>
			<PBClientTradeCFTCInterAffiliateExemption>
				<xsl:value-of select="/SWBML/swbGiveUp/swbCustomerTransaction/swbMandatoryClearing[swbJurisdiction='DoddFrank']/swbInterAffiliateExemption"/>
			</PBClientTradeCFTCInterAffiliateExemption>
			<!-- mandatory clearing -->
			<ClearingHouseId>
				<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbTradeHeader/swbClearingHouse/partyId"/>
			</ClearingHouseId>
			<IntendedClearingHouse>
				<xsl:value-of select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbTradeHeader/swbClearingHouse/partyId"/>
			</IntendedClearingHouse>
			<TraderId/>
			<TraderId_2/>
			<ClientClearingBroker/>
			<PartyAClearingBroker/>
			<PartyBClearingBroker/>
			<DisplayPartyLE_Party/>
			<DisplayPartyLE_Value/>
			<ClearingNettingParty/>
			<ClearingNettingString/>
			<ClearingNettingParty_2/>
			<ClearingNettingString_2/>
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
            <xsl:for-each select="/SWBML/swbStructuredTradeDetails/swbBusinessConductDetails/swbMidMarketPrice">
              <xsl:choose>
                <xsl:when test="swbUnit | swbAmount | swbCurrency">
                  <!-- Got children - use values. -->
                  <MidMarketPriceType>
                    <xsl:value-of select="swbUnit"/>
                  </MidMarketPriceType>
                  <MidMarketPriceValue>
                    <xsl:value-of select="swbAmount"/>
                  </MidMarketPriceValue>
                  <xsl:choose>
                    <xsl:when test="swbUnit='Price'">
                      <MidMarketPriceCurrency>
                        <xsl:value-of select="swbCurrency"/>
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
                        <xsl:variable name="swbTradeHeader" select="/SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbTradeHeader"/>
                        <AutoProcessing>
                            <xsl:value-of select="$swbTradeHeader/swbAutoProcessing"/>
                        </AutoProcessing>
                        <AnonymousTrade>
                             <xsl:value-of select="$swbTradeHeader/swbAnonymousTrade"/>
                        </AnonymousTrade>
                        <OTVConfirmation>
							<xsl:value-of select="$swbTradeHeader/swbOTVConfirmation"/>
						</OTVConfirmation>
		</Trade>
	</xsl:template>
	<xsl:template match="additionalPayment">
		<xsl:variable name="paymentType" select="string(paymentType)"/>
		<xsl:choose>
			<xsl:when test="$paymentType='Premium'">
				<xsl:call-template name="premium"/>
			</xsl:when>
			<xsl:otherwise>
				<xsl:call-template name="additionalPayment"/>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:template>
	<xsl:template match="businessCenters">
		<xsl:for-each select="businessCenter">
			<xsl:apply-templates select="."/>
			<xsl:if test="../businessCenter[last()]!=.">; </xsl:if>
		</xsl:for-each>
	</xsl:template>
	<xsl:template match="swbRecipient">
		<Recipient>
			<Id>
				<xsl:value-of select="./@id"/>
			</Id>
			<xsl:variable name="party" select="string(partyReference/@href)"/>
			<Party>
				<xsl:choose>
					<xsl:when test="$party='#partyA'">A</xsl:when>
					<xsl:when test="$party='#partyB'">B</xsl:when>
					<xsl:when test="$party='#partyC'">C</xsl:when>
					<xsl:when test="$party='#partyD'">D</xsl:when>
					<xsl:otherwise>???</xsl:otherwise>
				</xsl:choose>
			</Party>
			<UserName>
				<xsl:value-of select="swbUserName"/>
			</UserName>
			<TradingBook>
				<xsl:value-of select="swbTradingBookId"/>
			</TradingBook>
			<ExecutionMode/>
		</Recipient>
	</xsl:template>
	<xsl:template name="additionalPayment">
		<AdditionalPayment>
			<Payer>
				<xsl:variable name="payer" select="string(payerPartyReference/@href)"/>
				<xsl:choose>
					<xsl:when test="$payer='#partyA'">A</xsl:when>
					<xsl:when test="$payer='#partyB'">B</xsl:when>
					<xsl:otherwise>???</xsl:otherwise>
				</xsl:choose>
			</Payer>
			<Reason>
				<xsl:value-of select="paymentType"/>
			</Reason>
			<Currency>
				<xsl:value-of select="paymentAmount/currency"/>
			</Currency>
			<Amount>
				<xsl:value-of select="paymentAmount/amount"/>
			</Amount>
			<Date>
				<xsl:if test="paymentDate/unadjustedDate">
					<xsl:call-template name="formatDate">
						<xsl:with-param name="date" select="string(paymentDate/unadjustedDate)"/>
					</xsl:call-template>
				</xsl:if>
			</Date>
			<Convention>
				<xsl:value-of select="substring(paymentDate/dateAdjustments/businessDayConvention,1,4)"/>
			</Convention>
			<Holidays>
				<xsl:apply-templates select="paymentDate/dateAdjustments/businessCenters"/>
			</Holidays>
		</AdditionalPayment>
	</xsl:template>
	<xsl:template name="premium"/>
	<xsl:template match="otherPartyPayment">
		<Brokerage>
			<Payer>
				<xsl:variable name="payer" select="string(payerPartyReference/@href)"/>
				<xsl:choose>
					<xsl:when test="$payer='#partyA'">A</xsl:when>
					<xsl:when test="$payer='#partyB'">B</xsl:when>
					<xsl:otherwise>???</xsl:otherwise>
				</xsl:choose>
			</Payer>
			<Currency>
			   <xsl:choose>
				<xsl:when test="paymentAmount/currency='XXX' and paymentAmount/amount='0'"/>
				<xsl:otherwise>
				   <xsl:value-of select="paymentAmount/currency"/>
				</xsl:otherwise>
			  </xsl:choose>
			</Currency>
			<Amount>
			<xsl:choose>
				<xsl:when test="paymentAmount/currency='XXX' and paymentAmount/amount='0'"/>
				<xsl:otherwise>
				<xsl:value-of select="paymentAmount/amount"/>
				</xsl:otherwise>
			  </xsl:choose>
			</Amount>
			<Broker>
				<xsl:variable name="version" select="string(/SWBML/@version)"/>
				<xsl:if test="$version='2-0' or $version='3-0'">
					<xsl:variable name="broker" select="string(receiverPartyReference/@href)"/>
					<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/party[@id=substring($broker,2)]/partyId"/>
				</xsl:if>
			</Broker>
			<BrokerTradeId>
				<xsl:variable name="version" select="string(/SWBML/@version)"/>
				<xsl:choose>
					<xsl:when test="$version='2-0' or $version='3-0'">
						<xsl:variable name="party" select="string(payerPartyReference/@href)"/>
						<xsl:value-of select="/SWBML/swbStructuredTradeDetails/FpML/trade/tradeHeader/partyTradeIdentifier/partyReference[@href=$party]/../tradeId"/>
					</xsl:when>
					<xsl:otherwise>
						<xsl:value-of select="/SWBML/swbHeader/swbBrokerTradeId"/>
					</xsl:otherwise>
				</xsl:choose>
			</BrokerTradeId>
		</Brokerage>
	</xsl:template>
	<xsl:template match="swbAssociatedFuture">
		<AssociatedFuture>
			<Party>
				<xsl:variable name="party" select="string(@href)"/>
				<xsl:choose>
					<xsl:when test="$party='#partyA'">A</xsl:when>
					<xsl:when test="$party='#partyB'">B</xsl:when>
					<xsl:otherwise>???</xsl:otherwise>
				</xsl:choose>
			</Party>
			<AssociatedFutureName>
				<xsl:value-of select="swbFutureName"/>
			</AssociatedFutureName>
			<AssociatedFutureQuantity>
				<xsl:value-of select="swbQuantity"/>
			</AssociatedFutureQuantity>
			<AssociatedFutureMaturity>
				<xsl:if test="swbMaturity">
					<xsl:call-template name="formatDate">
						<xsl:with-param name="date" select="string(swbMaturity)"/>
					</xsl:call-template>
				</xsl:if>
			</AssociatedFutureMaturity>
			<AssociatedFutureDescription>
				<xsl:value-of select="swbDescription"/>
			</AssociatedFutureDescription>
			<AssociatedFuturePrice>
				<xsl:value-of select="swbPrice"/>
			</AssociatedFuturePrice>
		</AssociatedFuture>
	</xsl:template>
	<!-- **************allocatedNotional TEMPLATE**************(Allocations for brokerload API change - by ANgelo 31/03/09)-->
	<xsl:template match="allocatedNotional">
		<AllocatedNotional>
			<Currency>
				<xsl:value-of select="currency"/>
			</Currency>
			<Amount>
				<xsl:value-of select="amount"/>
			</Amount>
		</AllocatedNotional>
		<AllocatedNumberOfOptions/>
		<AllocatedVegaNotional/>
		<AllocatedVarianceAmount/>
		<AllocatedUnits/>
	</xsl:template>
	<!-- **************independentAmount TEMPLATE**************(Allocations for brokerload API change - by ANgelo 31/03/09) -->
	<xsl:template match="independentAmount">
		<AllocationIndependentAmount>
			<Payer>
				<xsl:value-of select="payerPartyReference/@href"/>
			</Payer>
			<Currency>
				<xsl:value-of select="paymentDetail/paymentAmount/currency"/>
			</Currency>
			<Amount>
				<xsl:value-of select="paymentDetail/paymentAmount/amount"/>
			</Amount>
		</AllocationIndependentAmount>
	</xsl:template>
	<!-- **************otherPartyPayment TEMPLATE**************(Allocations for brokerload API change - by ANgelo 31/03/09)-->
	<xsl:template match="swbAllocation/otherPartyPayment">
		<AllocationOtherPartyPayment>
			<Payer>
				<xsl:value-of select="payerPartyReference/@href"/>
			</Payer>
			<Receiver>
				<xsl:value-of select="receiverPartyReference/@href"/>
			</Receiver>
			<Currency>
			   <xsl:choose>
				<xsl:when test="paymentAmount/currency='XXX' and paymentAmount/amount='0'"/>
				<xsl:otherwise>
				   <xsl:value-of select="paymentAmount/currency"/>
				</xsl:otherwise>
			  </xsl:choose>
			</Currency>
			<Amount>
			<xsl:choose>
				<xsl:when test="paymentAmount/currency='XXX' and paymentAmount/amount='0'"/>
				<xsl:otherwise>
				<xsl:value-of select="paymentAmount/amount"/>
				</xsl:otherwise>
			  </xsl:choose>
			</Amount>
		</AllocationOtherPartyPayment>
	</xsl:template>
	<xsl:template name="swbAllocations">
		<xsl:apply-templates select="/SWBML/swbAllocations/swbAllocation"/>
	</xsl:template>
	<!-- **************swbAllocation - MAIN TEMPLATE**************(Allocations for brokerload API change - by ANgelo 31/03/09)-->
	<xsl:template match="swbAllocation">
		<xsl:variable name="reportingAllocationData.rtf">
			<xsl:apply-templates select="swbAllocationReportingDetails/node()" mode="mapReportingData"/>
		</xsl:variable>
		<Allocation>
			<xsl:choose>
				<!--This determines party reference types. If it is OIS/IRS, then Payer/Receiver, or if any other product, then Buyer/seller-->
				<xsl:when test="/SWBML/swbAllocations/swbAllocation/payerPartyReference">
					<xsl:variable name="PayerRef" select="string(payerPartyReference/@href)"/>
					<xsl:variable name="ReceiverRef" select="string(receiverPartyReference/@href)"/>
					<xsl:variable name="PayerBIC" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade/party[@id=substring-after($PayerRef,'#')]/partyId)"/>
					<xsl:variable name="ReceiverBIC" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade/party[@id=substring-after($ReceiverRef,'#')]/partyId)"/>
					<Payer>
						<xsl:value-of select="$PayerBIC"/>
					</Payer>
					<Receiver>
						<xsl:value-of select="$ReceiverBIC"/>
					</Receiver>
				</xsl:when>
				<xsl:otherwise>
					<xsl:variable name="BuyerRef" select="string(buyerPartyReference/@href)"/>
					<xsl:variable name="SellerRef" select="string(sellerPartyReference/@href)"/>
					<xsl:variable name="BuyerBIC" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade/party[@id=substring-after($BuyerRef,'#')]/partyId)"/>
					<xsl:variable name="SellerBIC" select="string(/SWBML/swbStructuredTradeDetails/FpML/trade/party[@id=substring-after($SellerRef,'#')]/partyId)"/>
					<Buyer>
						<xsl:value-of select="$BuyerBIC"/>
					</Buyer>
					<Seller>
						<xsl:value-of select="$SellerBIC"/>
					</Seller>
				</xsl:otherwise>
			</xsl:choose>
			<swbStreamReference>
				<xsl:value-of select="swbStreamReference/@href"/>
			</swbStreamReference>
			<!--Create Allocation - Allocated Notional  tags -->
			<xsl:apply-templates select="allocatedNotional"/>
			<!--Create Allocation - Independent Amount tags -->
			<xsl:apply-templates select="independentAmount"/>
			<!--Create Allocation - Broken Trade ID tag -->
			<swbBrokerTradeId>
				<xsl:value-of select="swbBrokerTradeId"/>
			</swbBrokerTradeId>
			<!-- Create Allocation - Other Party Payment tags-->
			<xsl:apply-templates select="otherPartyPayment"/>
			<AllocationClearingBroker>
				<ClientClearingBroker/>
				<EBClearingBroker/>
			</AllocationClearingBroker>
			<AllocationPartyAClearingBroker/>
			<AllocationPartyBClearingBroker/>
			<AllocationNettingParty/>
			<AllocationNettingString/>
			<AllocationNettingParty_2/>
			<AllocationNettingString_2/>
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
			<xsl:when test="$time='09:30:00'">9:30am</xsl:when>
			<xsl:when test="$time='11:00:00'">11am</xsl:when>
			<xsl:when test="$time='11:30:00'">11:30am</xsl:when>
			<xsl:when test="$time='12:00:00'">12noon</xsl:when>
			<xsl:when test="$time='15:00:00'">3pm</xsl:when>
			<xsl:when test="$time='15:30:00'">3:30pm</xsl:when>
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
			<xsl:when test="$time='10:30:00'">10:30am</xsl:when>
			<xsl:when test="$time='12:30:00'">12:30pm</xsl:when>
			<xsl:when test="$time='13:00:00'">1pm</xsl:when>
			<xsl:when test="$time='13:30:00'">1:30pm</xsl:when>
			<xsl:when test="$time='14:00:00'">2pm</xsl:when>
			<xsl:when test="$time='14:30:00'">2:30pm</xsl:when>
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
</xsl:stylesheet>
