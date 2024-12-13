<?xml version="1.0"?>
<xsl:stylesheet xmlns:xsl="http://www.w3.org/1999/XSL/Transform" xmlns:fpml="http://www.fpml.org/2010/FpML-4-9" xmlns:common="http://exslt.org/common" exclude-result-prefixes="fpml common" version="1.0">
	<xsl:import href="swbml-extract-reporting.xsl"/>
	<!-- import new shared reporting stylesheet -->
	<xsl:output method="xml"/>
	<!-- Supports SWBML 4-9 (CDS, CDS Index and CDS Matrix) only -->
	<xsl:variable name="SWBML" select="//fpml:SWBML"/>
	<xsl:variable name="swbHeader" select="$SWBML/fpml:swbHeader"/>
	<!-- With the introduction of swbGiveUp, we cannot set partyA to be the buyer as well as set it to be the EB since the EB may not be the buyer-->
	<!-- The buyer ref will now be extracted into the <FixedRatePayer> tag-->
	<!--<xsl:variable name="partyA">
        <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:buyerPartyReference/@href"/>
	</xsl:variable>-->
	<!--<xsl:variable name="partyB">
        <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:sellerPartyReference/@href"/>
	</xsl:variable>-->
	<xsl:variable name="partyA">
		<!-- If PrimeBroker trade then set partyA variable to be the Executing Dealer else get partyA from within trade itself-->
		<!-- For bilateral client clearing workflow, set partyA variable to be the Excuting Broker -->
		<xsl:choose>
			<xsl:when test="/fpml:SWBML/fpml:swbGiveUp">
				<xsl:value-of select="/fpml:SWBML/fpml:swbGiveUp/fpml:swbInterDealerTransaction/fpml:swbExecutingDealer/@href"/>
			</xsl:when>
			<xsl:when test="fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbExecutingBroker">
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbExecutingBroker/@href"/>
			</xsl:when>
			<xsl:otherwise>partyA</xsl:otherwise>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="partyB">
		<!-- If PrimeBroker trade then set partyB variable to be the Client-->
		<!-- For bilateral client clearing workflow, set partyB variable to be the Client -->
		<xsl:choose>
			<xsl:when test="/fpml:SWBML/fpml:swbGiveUp">
				<xsl:value-of select="/fpml:SWBML/fpml:swbGiveUp/fpml:swbCustomerTransaction/fpml:swbCustomer/@href"/>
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
				<xsl:value-of select="/fpml:SWBML/fpml:swbGiveUp/fpml:swbInterDealerTransaction/fpml:swbPrimeBroker/@href"/>
			</xsl:when>
			<xsl:otherwise>partyC</xsl:otherwise>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="partyD">
		<!-- If PrimeBroker trade then set partyD variable to be the Customer PrimeBroker-->
		<xsl:choose>
			<xsl:when test="/fpml:SWBML/fpml:swbGiveUp">
				<xsl:value-of select="/fpml:SWBML/fpml:swbGiveUp/fpml:swbCustomerTransaction/fpml:swbPrimeBroker/@href"/>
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
			<xsl:with-param name="partyIdentifiers" select="common:node-set($partyIdentifiers.rtf)"/>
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
			<xsl:with-param name="partyIdentifiers" select="$partyIdentifiers.rtf"/>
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
		<xsl:param name="partyIdentifiers"/>
		<Trade version="4-9">
			<SWBMLVersion>
				<xsl:value-of select="@version"/>
			</SWBMLVersion>
			<xsl:variable name="productType" select="string(fpml:swbStructuredTradeDetails/fpml:swbProductType)"/>
			<BrokerSubmitted>true</BrokerSubmitted>
			<BrokerTradeId>
				<xsl:value-of select="fpml:swbHeader/fpml:swbBrokerTradeId"/>
			</BrokerTradeId>
			<TotalLegs/>
			<BrokerLegId>
				<xsl:value-of select="fpml:swbHeader/fpml:swbBrokerLegId"/>
			</BrokerLegId>
			<StrategyType/>
			<StrategyComment/>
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
			<AllocatedTrade>
				<xsl:value-of select="string(boolean(/fpml:SWBML/fpml:swbAllocations))"/>
			</AllocatedTrade>
			<xsl:if test="/fpml:SWBML/fpml:swbAllocations">
				<xsl:call-template name="fpml:swbAllocations"/>
			</xsl:if>
			<EmptyBlockTrade>
				<xsl:value-of select="string(boolean(/fpml:SWBML/fpml:swbBlockTrade))"/>
			</EmptyBlockTrade>
			<!-- DUMMY tags for Broker Allocation API development - Changes END HERE.-->
			<PrimeBrokerTrade>
				<xsl:value-of select="string(boolean(/fpml:SWBML/fpml:swbGiveUp))"/>
			</PrimeBrokerTrade>
			<ReversePrimeBrokerLegalEntities>
				<xsl:if test="/fpml:SWBML/fpml:swbGiveUp">
					<xsl:value-of select="string(boolean(string(/fpml:SWBML/fpml:swbGiveUp/fpml:swbCustomerTransaction/fpml:swbCustomer/@href)='partyA'))"/>
				</xsl:if>
			</ReversePrimeBrokerLegalEntities>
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
							<xsl:if test="   fpml:partyReference/@href=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbClearingClient/@href">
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
				<xsl:choose>
					<!-- if CDS Index product and the effectiveDate is not specified in the FpML then set NominalTerm to default value of 5Y -->
					<xsl:when test="$productType='CDS Index' and not(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:effectiveDate/fpml:unadjustedDate)">5Y</xsl:when>
					<xsl:when test="$productType='CDS Index' and fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:effectiveDate/fpml:unadjustedDate">
						<xsl:variable name="effDateYear" select="string(substring(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:effectiveDate/fpml:unadjustedDate,1,4))"/>
						<xsl:variable name="termDateYear" select="string(substring(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:scheduledTerminationDate/fpml:adjustableDate/fpml:unadjustedDate,1,4))"/>
						<xsl:variable name="effDateMonth" select="string(substring(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:effectiveDate/fpml:unadjustedDate,6,2))"/>
						<xsl:variable name="termDateMonth" select="string(substring(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:scheduledTerminationDate/fpml:adjustableDate/fpml:unadjustedDate,6,2))"/>
						<xsl:variable name="termInMonths" select="string(((number($termDateYear)-number($effDateYear))*12)+number($termDateMonth)-number($effDateMonth))"/>
						<!-- The standard CDX index terms are 1,2,3,4,5,7 and 10 years. Round down to the nearest term -->
						<xsl:choose>
							<xsl:when test="number($termInMonths)&gt;=120">10Y</xsl:when>
							<xsl:when test="number($termInMonths)&gt;=84">7Y</xsl:when>
							<xsl:when test="number($termInMonths)&gt;=60">5Y</xsl:when>
							<xsl:when test="number($termInMonths)&gt;=48">4Y</xsl:when>
							<xsl:when test="number($termInMonths)&gt;=36">3Y</xsl:when>
							<xsl:when test="number($termInMonths)&gt;=24">2Y</xsl:when>
							<xsl:otherwise>1Y</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:otherwise>
						<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbProductTerm/fpml:periodMultiplier"/>
						<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbProductTerm/fpml:period"/>
					</xsl:otherwise>
				</xsl:choose>
			</NominalTerm>
			<!-- Setting the buyer / fxied rate payer party -->
			<FixedRatePayer>
				<xsl:variable name="fixedPayer" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:buyerPartyReference/@href)"/>
				<xsl:choose>
					<xsl:when test="$fixedPayer='partyA'">A</xsl:when>
					<xsl:when test="$fixedPayer='partyB'">B</xsl:when>
					<xsl:otherwise>???</xsl:otherwise>
				</xsl:choose>
			</FixedRatePayer>
			<FloatingRatePayer/>
			<TradeDate>
				<xsl:call-template name="formatDate">
					<xsl:with-param name="date" select="string(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:tradeHeader/fpml:tradeDate)"/>
				</xsl:call-template>
			</TradeDate>
			<StartDate>
				<xsl:variable name="startDate">
					<xsl:choose>
						<!-- When product type is CDS Index, only call the "formatDate" template when an effective date has been supplied -->
						<xsl:when test="$productType='CDS Index'">
							<xsl:if test="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:effectiveDate/fpml:unadjustedDate">
								<xsl:call-template name="formatDate">
									<xsl:with-param name="date" select="string(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:effectiveDate/fpml:unadjustedDate)"/>
								</xsl:call-template>
							</xsl:if>
						</xsl:when>
						<xsl:when test="$productType='CDS' or $productType='CDS Matrix' or $productType='CDS Master'">
							<xsl:call-template name="formatDate">
								<xsl:with-param name="date" select="string(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:effectiveDate/fpml:unadjustedDate)"/>
							</xsl:call-template>
						</xsl:when>
					</xsl:choose>
				</xsl:variable>
				<xsl:value-of select="$startDate"/>
			</StartDate>
			<EndDate>
				<xsl:variable name="endDate">
					<xsl:call-template name="formatDate">
						<xsl:with-param name="date" select="string(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:scheduledTerminationDate/fpml:adjustableDate/fpml:unadjustedDate)"/>
					</xsl:call-template>
				</xsl:variable>
				<xsl:value-of select="$endDate"/>
			</EndDate>
			<xsl:variable name="termPeriodMultiplier" select="string(fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbProductTerm/fpml:periodMultiplier)"/>
			<xsl:variable name="termPeriod" select="string(fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbProductTerm/fpml:period)"/>
			<FixedPaymentFreq>
				<xsl:if test="$productType='CDS' or $productType='CDS Matrix' or $productType='CDS Master'">
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:feeLeg/fpml:periodicPayment/fpml:paymentFrequency/fpml:periodMultiplier"/>
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:feeLeg/fpml:periodicPayment/fpml:paymentFrequency/fpml:period"/>
				</xsl:if>
			</FixedPaymentFreq>
			<FloatPaymentFreq/>
			<FloatPaymentFreq_2/>
			<FloatRollFreq/>
			<FloatRollFreq_2/>
			<RollsType>
				<xsl:if test="$productType='CDS' or $productType='CDS Matrix' or $productType='CDS Master'">
					<xsl:variable name="rollConvention" select="string(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:feeLeg/fpml:periodicPayment/fpml:rollConvention)"/>
					<xsl:variable name="termDateMMDD" select="string(substring(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:scheduledTerminationDate/fpml:adjustableDate/fpml:unadjustedDate,6,5))"/>
					<xsl:choose>
						<xsl:when test="($rollConvention='20' and ($termDateMMDD='03-20' or $termDateMMDD='06-20' or $termDateMMDD='09-20' or $termDateMMDD='12-20') and not(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:feeLeg/fpml:periodicPayment/fpml:lastRegularPaymentDate)) or not(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:feeLeg/fpml:periodicPayment)">Standard</xsl:when>
						<xsl:otherwise>Custom</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</RollsType>
			<RollsMethod/>
			<RollDay>
				<xsl:if test="$productType='CDS' or $productType='CDS Matrix' or $productType='CDS Master'">
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:feeLeg/fpml:periodicPayment/fpml:rollConvention"/>
				</xsl:if>
			</RollDay>
			<MonthEndRolls>
				<xsl:if test="$productType='CDS' or $productType='CDS Matrix' or $productType='CDS Master'">
					<xsl:variable name="rollConvention" select="string(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:feeLeg/fpml:periodicPayment/fpml:rollConvention)"/>
					<xsl:value-of select="string(boolean($rollConvention='EOM'))"/>
				</xsl:if>
			</MonthEndRolls>
			<FirstPeriodStartDate>
				<xsl:if test="($productType='CDS Matrix' or $productType='CDS Master') and          fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:feeLeg/fpml:periodicPayment/fpml:firstPeriodStartDate">
					<xsl:call-template name="formatDate">
						<xsl:with-param name="date" select="string(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:feeLeg/fpml:periodicPayment/fpml:firstPeriodStartDate)"/>
					</xsl:call-template>
				</xsl:if>
			</FirstPeriodStartDate>
			<FirstPaymentDate>
				<xsl:if test="($productType='CDS' or $productType='CDS Matrix' or $productType='CDS Master') and          fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:feeLeg/fpml:periodicPayment/fpml:firstPaymentDate">
					<xsl:call-template name="formatDate">
						<xsl:with-param name="date" select="string(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:feeLeg/fpml:periodicPayment/fpml:firstPaymentDate)"/>
					</xsl:call-template>
				</xsl:if>
			</FirstPaymentDate>
			<LastRegularPaymentDate>
				<xsl:if test="($productType='CDS' or $productType='CDS Matrix' or $productType='CDS Master') and fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:feeLeg/fpml:periodicPayment/fpml:lastRegularPaymentDate">
					<xsl:call-template name="formatDate">
						<xsl:with-param name="date" select="string(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:feeLeg/fpml:periodicPayment/fpml:lastRegularPaymentDate)"/>
					</xsl:call-template>
				</xsl:if>
			</LastRegularPaymentDate>
			<FixedRate>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:feeLeg/fpml:periodicPayment/fpml:fixedAmountCalculation/fpml:fixedRate"/>
			</FixedRate>
			<initialPoints>
				<xsl:if test="$productType='CDS Matrix' or $productType='CDS Master'">
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:feeLeg/fpml:initialPoints"/>
				</xsl:if>
			</initialPoints>
			<quotationStyle>
				<xsl:if test="$productType='CDS Matrix' or $productType='CDS Master'">
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:feeLeg/fpml:quotationStyle"/>
				</xsl:if>
			</quotationStyle>
			<RecoveryRate>
				<xsl:if test="$productType='CDS Matrix'">
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:cashSettlementTerms/fpml:recoveryFactor"/>
				</xsl:if>
			</RecoveryRate>
			<FixedSettlement>
				<xsl:if test="$productType='CDS Matrix'">
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:cashSettlementTerms/fpml:fixedSettlement"/>
				</xsl:if>
			</FixedSettlement>
			<Strike/>
			<StrikePercentage/>
			<StrikeDate/>
			<Currency>
				<xsl:if test="$productType='CDS' or $productType='CDS Matrix' or $productType='CDS Index' or $productType='CDS Master'">
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:protectionTerms/fpml:calculationAmount/fpml:currency"/>
				</xsl:if>
			</Currency>
			<Currency_2/>
			<Notional>
				<xsl:if test="$productType='CDS' or $productType='CDS Matrix' or $productType='CDS Index' or $productType='CDS Master'">
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:protectionTerms/fpml:calculationAmount/fpml:amount"/>
				</xsl:if>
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
			<StubAt>
				<xsl:if test="$productType='CDS' or $productType='CDS Matrix' or $productType='CDS Master'">
					<xsl:choose>
						<xsl:when test="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:feeLeg/fpml:periodicPayment/fpml:lastRegularPaymentDate">End</xsl:when>
						<xsl:otherwise>Start</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</StubAt>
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
			<MasterAgreement>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:masterAgreement/fpml:masterAgreementType"/>
			</MasterAgreement>
			<ProductType>
				<xsl:value-of select="$productType"/>
			</ProductType>
			<OptionType/>
			<OptionExpirationDate/>
			<OptionHolidayCentres/>
			<OptionEarliestTime/>
			<OptionExpiryTime/>
			<OptionSpecificExpiryTime/>
			<OptionLocation/>
			<OptionAutomaticExercise/>
			<OptionThreshold/>
			<ManualExercise/>
			<OptionWrittenExerciseConf/>
			<OptionSettlement/>
			<OptionCashSettlementMethod/>
			<OptionCashSettlementQuotationRate/>
			<OptionCashSettlementRateSource/>
			<OptionCashSettlementReferenceBanks/>
			<ClearedPhysicalSettlement/>
			<Premium>
				<Currency/>
				<Amount/>
				<Date/>
			</Premium>
			<PremiumHolidayCentres/>
			<DocsType>
				<xsl:if test="$productType='CDS' or $productType='CDS Index'">
					<xsl:variable name="docsType">
						<xsl:choose>
							<xsl:when test="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:brokerConfirmation/fpml:brokerConfirmationType">
								<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:brokerConfirmation/fpml:brokerConfirmationType"/>
							</xsl:when>
							<xsl:when test="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:contractualTermsSupplement/fpml:type">
								<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:contractualTermsSupplement/fpml:type"/>
							</xsl:when>
							<xsl:otherwise>???</xsl:otherwise>
						</xsl:choose>
					</xsl:variable>
					<xsl:choose>
						<xsl:when test="$docsType='EuropeCorporate'">Europe Corp</xsl:when>
						<xsl:when test="$docsType='EuropeInsurerSubDebt'">Europe Insurer Sub Debt</xsl:when>
						<xsl:when test="$docsType='EuropeSovereign'">Europe Sov</xsl:when>
						<xsl:when test="$docsType='NorthAmericaCorporate'">US Corp</xsl:when>
						<xsl:when test="$docsType='NorthAmericaonolineInsurer'">US Mono</xsl:when>
						<xsl:when test="$docsType='EMEuropeCorporate'">EM Europe Corp</xsl:when>
						<xsl:when test="$docsType='EMEuropeSovereign'">EM Europe Sov</xsl:when>
						<xsl:when test="$docsType='EMLatinAmericaCorporate'">EM Latin America Corp</xsl:when>
						<xsl:when test="$docsType='EMLatinAmericaSovereign'">EM Latin America Sov</xsl:when>
						<xsl:when test="$docsType='JapanCorporate'">Japan Corp</xsl:when>
						<xsl:when test="$docsType='JapanSovereign'">Japan Sov</xsl:when>
						<xsl:when test="$docsType='AustraliaCorporate'">Australia Corp</xsl:when>
						<xsl:when test="$docsType='NewZealandCorporate'">New Zealand Corp</xsl:when>
						<xsl:when test="$docsType='AsiaCorporate'">Asia Corp</xsl:when>
						<xsl:when test="$docsType='AsiaSovereign'">Asia Sov</xsl:when>
						<xsl:when test="$docsType='SingaporeCorporate'">Singapore Corp</xsl:when>
						<xsl:otherwise>
							<xsl:value-of select="$docsType"/>
						</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
				<xsl:if test="$productType='CDS Matrix'">
					<xsl:variable name="docsType" select="string(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:brokerConfirmation/fpml:brokerConfirmationType)"/>
					<xsl:choose>
						<xsl:when test="$docsType='StandardNorthAmericanCorporate'">Standard North American Corporate</xsl:when>
						<xsl:when test="$docsType='NorthAmericanCorporate'">North American Corporate</xsl:when>
						<xsl:when test="$docsType='EuropeanCorporate'">European Corporate</xsl:when>
						<xsl:when test="$docsType='StandardEuropeanCorporate'">Standard European Corporate</xsl:when>
						<xsl:when test="$docsType='AustraliaCorporate'">Australia Corporate</xsl:when>
						<xsl:when test="$docsType='StandardAustraliaCorporate'">Standard Australia Corporate</xsl:when>
						<xsl:when test="$docsType='NewZealandCorporate'">New Zealand Corporate</xsl:when>
						<xsl:when test="$docsType='StandardNewZealandCorporate'">Standard New Zealand Corporate</xsl:when>
						<xsl:when test="$docsType='JapanCorporate'">Japan Corporate</xsl:when>
						<xsl:when test="$docsType='StandardJapanCorporate'">Standard Japan Corporate</xsl:when>
						<xsl:when test="$docsType='SingaporeCorporate'">Singapore Corporate</xsl:when>
						<xsl:when test="$docsType='StandardSingaporeCorporate'">Standard Singapore Corporate</xsl:when>
						<xsl:when test="$docsType='AsiaCorporate'">Asia Corporate</xsl:when>
						<xsl:when test="$docsType='StandardAsiaCorporate'">Standard Asia Corporate</xsl:when>
						<xsl:when test="$docsType='SubordinatedEuropeanInsuranceCorporate'">Subordinated European Insurance Corporate</xsl:when>
						<xsl:when test="$docsType='StandardSubordinatedEuropeanInsuranceCorporate'">Standard Subordinated European Insurance Corporate</xsl:when>
						<xsl:when test="$docsType='EmergingEuropeanCorporate'">Emerging European Corporate</xsl:when>
						<xsl:when test="$docsType='StandardEmergingEuropeanCorporate'">Standard Emerging European Corporate</xsl:when>
						<xsl:when test="$docsType='EmergingEuropeanCorporateLPN'">Emerging European Corporate LPN</xsl:when>
						<xsl:when test="$docsType='StandardEmergingEuropeanCorporateLPN'">Standard Emerging European Corporate LPN</xsl:when>
						<xsl:when test="$docsType='LatinAmericaCorporate'">Latin America Corporate</xsl:when>
						<xsl:when test="$docsType='LatinAmericaCorporateBond'">Latin America Corporate B</xsl:when>
						<xsl:when test="$docsType='StandardLatinAmericaCorporateBond'">Standard Latin America Corporate B</xsl:when>
						<xsl:when test="$docsType='LatinAmericaCorporateBondOrLoan'">Latin America Corporate BL</xsl:when>
						<xsl:when test="$docsType='StandardLatinAmericaCorporateBondOrLoan'">Standard Latin America Corporate BL</xsl:when>
						<xsl:when test="$docsType='AsiaSovereign'">Asia Sovereign</xsl:when>
						<xsl:when test="$docsType='StandardAsiaSovereign'">Standard Asia Sovereign</xsl:when>
						<xsl:when test="$docsType='EmergingEuropeanAndMiddleEasternSovereign'">Emerging European and Middle Eastern Sovereign</xsl:when>
						<xsl:when test="$docsType='StandardEmergingEuropeanAndMiddleEasternSovereign'">Standard Emerging European and Middle Eastern Sovereign</xsl:when>
						<xsl:when test="$docsType='JapanSovereign'">Japan Sovereign</xsl:when>
						<xsl:when test="$docsType='StandardJapanSovereign'">Standard Japan Sovereign</xsl:when>
						<xsl:when test="$docsType='AustraliaSovereign'">Australia Sovereign</xsl:when>
						<xsl:when test="$docsType='StandardAustraliaSovereign'">Standard Australia Sovereign</xsl:when>
						<xsl:when test="$docsType='NewZealandSovereign'">New Zealand Sovereign</xsl:when>
						<xsl:when test="$docsType='StandardNewZealandSovereign'">Standard New Zealand Sovereign</xsl:when>
						<xsl:when test="$docsType='SingaporeSovereign'">Singapore Sovereign</xsl:when>
						<xsl:when test="$docsType='StandardSingaporeSovereign'">Standard Singapore Sovereign</xsl:when>
						<xsl:when test="$docsType='LatinAmericaSovereign'">Latin America Sovereign</xsl:when>
						<xsl:when test="$docsType='StandardLatinAmericaSovereign'">Standard Latin America Sovereign</xsl:when>
						<xsl:when test="$docsType='WesternEuropeanSovereign'">Western European Sovereign</xsl:when>
						<xsl:when test="$docsType='StandardWesternEuropeanSovereign'">Standard Western European Sovereign</xsl:when>
						<xsl:when test="$docsType='StandardUSMunicipalFullFaithAndCredit'">Standard US Municipal Full Faith And Credit</xsl:when>
						<xsl:when test="$docsType='StandardUSMunicipalGeneralFund'">Standard US Municipal General Fund</xsl:when>
						<xsl:when test="$docsType='StandardUSMunicipalRevenue'">Standard US Municipal Revenue</xsl:when>
						<xsl:when test="$docsType='USMunicipalFullFaithAndCredit'">US Municipal Full Faith And Credit</xsl:when>
						<xsl:when test="$docsType='USMunicipalGeneralFund'">US Municipal General Fund</xsl:when>
						<xsl:when test="$docsType='USMunicipalRevenue'">US Municipal Revenue</xsl:when>
						<xsl:when test="$docsType='SukukCorporate'">Sukuk Corporate</xsl:when>
						<xsl:when test="$docsType='StandardSukukCorporate'">Standard Sukuk Corporate</xsl:when>
						<xsl:when test="$docsType='SukukSovereign'">Sukuk Sovereign</xsl:when>
						<xsl:when test="$docsType='StandardSukukSovereign'">Standard Sukuk Sovereign</xsl:when>
						<xsl:otherwise>
							<xsl:value-of select="$docsType"/>
						</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
				<xsl:if test="$productType='CDS Master'">
					<xsl:variable name="docsType" select="string(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:brokerConfirmation/fpml:brokerConfirmationType)"/>
					<xsl:choose>
						<xsl:when test="$docsType='StandardNorthAmericanCorporate'">Standard North American Corporate</xsl:when>
						<xsl:when test="$docsType='NorthAmericanCorporate'">North American Corporate</xsl:when>
						<xsl:when test="$docsType='EuropeanCorporate'">European Corporate</xsl:when>
						<xsl:when test="$docsType='StandardEuropeanCorporate'">Standard European Corporate</xsl:when>
						<xsl:when test="$docsType='AustraliaandNewZealandCorporate'">Australia and New Zealand Corporate</xsl:when>
						<xsl:when test="$docsType='StandardAustraliaandNewZealandCorporate'">Standard Australia and New Zealand Corporate</xsl:when>
						<xsl:when test="$docsType='JapanCorporate'">Japan Corporate</xsl:when>
						<xsl:when test="$docsType='StandardJapanCorporate'">Standard Japan Corporate</xsl:when>
						<xsl:when test="$docsType='SingaporeCorporate'">Singapore Corporate</xsl:when>
						<xsl:when test="$docsType='StandardSingaporeCorporate'">Standard Singapore Corporate</xsl:when>
						<xsl:when test="$docsType='AsiaCorporate'">Asia Corporate</xsl:when>
						<xsl:when test="$docsType='StandardAsiaCorporate'">Standard Asia Corporate</xsl:when>
						<xsl:when test="$docsType='AsiaSovereign'">Asia Sovereign</xsl:when>
						<xsl:when test="$docsType='StandardAsiaSovereign'">Standard Asia Sovereign</xsl:when>
						<xsl:when test="$docsType='EmergingEuropeanAndMiddleEasternSovereign'">Emerging European and Middle Eastern Sovereign</xsl:when>
						<xsl:when test="$docsType='StandardEmergingEuropeanAndMiddleEasternSovereign'">Standard Emerging European and Middle Eastern Sovereign</xsl:when>
						<xsl:when test="$docsType='JapanSovereign'">Japan Sovereign</xsl:when>
						<xsl:when test="$docsType='StandardJapanSovereign'">Standard Japan Sovereign</xsl:when>
						<xsl:when test="$docsType='LatinAmericaSovereign'">Latin America Sovereign</xsl:when>
						<xsl:when test="$docsType='StandardLatinAmericaSovereign'">Standard Latin America Sovereign</xsl:when>
						<xsl:when test="$docsType='WesternEuropeanSovereign'">Western European Sovereign</xsl:when>
						<xsl:when test="$docsType='StandardWesternEuropeanSovereign'">Standard Western European Sovereign</xsl:when>
						<xsl:when test="$docsType='StandardUSMunicipalFullFaithAndCredit'">Standard US Municipal Full Faith And Credit</xsl:when>
						<xsl:when test="$docsType='StandardUSMunicipalGeneralFund'">Standard US Municipal General Fund</xsl:when>
						<xsl:when test="$docsType='StandardUSMunicipalRevenue'">Standard US Municipal Revenue</xsl:when>
						<xsl:otherwise>
							<xsl:value-of select="$docsType"/>
						</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</DocsType>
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
				<xsl:if test="$productType='CDS'">
					<xsl:variable name="defs" select="string(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:contractualDefinitions)"/>
					<xsl:choose>
						<xsl:when test="$defs='ISDA2003Credit'">2003 ISDA Credit</xsl:when>
						<xsl:when test="$defs='ISDA1999Credit'">1999 ISDA Credit</xsl:when>
						<xsl:otherwise>???</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</ContractualDefinitions>
			<ContractualSupplement>
				<xsl:variable name="contrSupp" select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:documentation/fpml:contractualSupplement"/>
				<xsl:choose>
					<xsl:when test="count($contrSupp) = 0"/>
					<xsl:when test="count($contrSupp) = 1">
						<xsl:value-of select="$contrSupp"/>
					</xsl:when>
					<xsl:otherwise>
						<xsl:for-each select="$contrSupp">
							<xsl:value-of select="concat(., ';')"/>
						</xsl:for-each>
					</xsl:otherwise>
				</xsl:choose>
			</ContractualSupplement>
			<RestructuringCreditEvent>
				<xsl:if test="$productType='CDS'">
					<xsl:variable name="restructuringType" select="string(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:protectionTerms/fpml:creditEvents/fpml:restructuring/fpml:restructuringType)"/>
					<xsl:choose>
						<xsl:when test="$restructuringType='R'">Full</xsl:when>
						<xsl:when test="$restructuringType='ModR'">Mod</xsl:when>
						<xsl:when test="$restructuringType='ModModR'">Mod Mod</xsl:when>
						<xsl:otherwise>N/A</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
				<xsl:if test="$productType='CDS Matrix' or $productType='CDS Master'">
					<xsl:value-of select="string(boolean(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:protectionTerms/fpml:creditEvents/fpml:restructuring))"/>
				</xsl:if>
			</RestructuringCreditEvent>
			<CalculationAgentCity>
				<xsl:if test="$productType='CDS' or $productType='CDS Index'">
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:calculationAgentBusinessCenter"/>
				</xsl:if>
			</CalculationAgentCity>
			<RefEntName>
				<xsl:if test="$productType='CDS' or $productType='CDS Matrix' or $productType='CDS Master'">
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceEntity/fpml:entityName"/>
				</xsl:if>
			</RefEntName>
			<RefEntStdId>
				<xsl:if test="$productType='CDS' or $productType='CDS Matrix' or $productType='CDS Master'">
					<!-- Validation stylesheet tests for correct Scheme URI so we can assume it's a RED entity code in the entityId field -->
					<xsl:variable name="entityCLIP" select="string(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceEntity/fpml:entityId)"/>
					<xsl:value-of select="translate($entityCLIP,'abcdefghijklmnopqrstuvwxyz','ABCDEFGHIJKLMNOPQRSTUVWXYZ')"/>
				</xsl:if>
			</RefEntStdId>
			<REROPairStdId>
				<xsl:if test="$productType='CDS' or $productType='CDS Matrix' or $productType='CDS Master'">
					<xsl:variable name="pairCLIP" select="string(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:bond/fpml:instrumentId[@instrumentIdScheme='http://www.fpml.org/spec/2003/instrument-id-RED-pair-1-0'])"/>
					<xsl:value-of select="translate($pairCLIP,'abcdefghijklmnopqrstuvwxyz','ABCDEFGHIJKLMNOPQRSTUVWXYZ')"/>
				</xsl:if>
			</REROPairStdId>
			<RefOblRERole>
				<xsl:if test="$productType='CDS' or $productType='CDS Matrix' or $productType='CDS Master'">
					<xsl:choose>
						<xsl:when test="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:primaryObligorReference">I</xsl:when>
						<xsl:when test="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:guarantorReference">G</xsl:when>
						<xsl:otherwise/>
					</xsl:choose>
				</xsl:if>
			</RefOblRERole>
			<RefOblSecurityIdType>
				<xsl:if test="($productType='CDS' or $productType='CDS Matrix' or $productType='CDS Master') and fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation">
					<xsl:choose>
						<!-- select ISIN if present. If ISIN is not present select CUSIP -->
						<xsl:when test="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:bond/fpml:instrumentId[@instrumentIdScheme='http://www.fpml.org/spec/2002/instrument-id-ISIN-1-0'] or fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:loan/fpml:instrumentId[@instrumentIdScheme='http://www.fpml.org/spec/2002/instrument-id-ISIN-1-0'] or  fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:mortgage/fpml:instrumentId[@instrumentIdScheme='http://www.fpml.org/spec/2002/instrument-id-ISIN-1-0']">ISIN</xsl:when>
						<xsl:when test="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:bond/fpml:instrumentId[@instrumentIdScheme='http://www.fpml.org/spec/2002/instrument-id-CUSIP-1-0'] or fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:loan/fpml:instrumentId[@instrumentIdScheme='http://www.fpml.org/spec/2002/instrument-id-CUSIP-1-0'] or fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:mortgage/fpml:instrumentId[@instrumentIdScheme='http://www.fpml.org/spec/2002/instrument-id-CUSIP-1-0']">CUSIP</xsl:when>
						<xsl:otherwise>???</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</RefOblSecurityIdType>
			<RefOblSecurityId>
				<xsl:if test="($productType='CDS' or $productType='CDS Matrix' or $productType='CDS Master') and fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation">
					<xsl:choose>
						<!-- Capture the ISIN -->
						<xsl:when test="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:bond/fpml:instrumentId[@instrumentIdScheme='http://www.fpml.org/spec/2002/instrument-id-ISIN-1-0'] or fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:loan/fpml:instrumentId[@instrumentIdScheme='http://www.fpml.org/spec/2002/instrument-id-ISIN-1-0'] or fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:mortgage/fpml:instrumentId[@instrumentIdScheme='http://www.fpml.org/spec/2002/instrument-id-ISIN-1-0']">
							<xsl:variable name="isin">
								<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:bond/fpml:instrumentId[@instrumentIdScheme='http://www.fpml.org/spec/2002/instrument-id-ISIN-1-0']"/>
								<xsl:value-of select=" fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:loan/fpml:instrumentId[@instrumentIdScheme='http://www.fpml.org/spec/2002/instrument-id-ISIN-1-0']"/>
								<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:mortgage/fpml:instrumentId[@instrumentIdScheme='http://www.fpml.org/spec/2002/instrument-id-ISIN-1-0']"/>
							</xsl:variable>
							<xsl:value-of select="translate($isin,'abcdefghijklmnopqrstuvwxyz','ABCDEFGHIJKLMNOPQRSTUVWXYZ')"/>
						</xsl:when>
						<!-- Capture the CUSIP -->
						<xsl:when test="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:bond/fpml:instrumentId[@instrumentIdScheme='http://www.fpml.org/spec/2002/instrument-id-CUSIP-1-0'] or fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:loan/fpml:instrumentId[@instrumentIdScheme='http://www.fpml.org/spec/2002/instrument-id-CUSIP-1-0'] or fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:mortgage/fpml:instrumentId[@instrumentIdScheme='http://www.fpml.org/spec/2002/instrument-id-CUSIP-1-0']">
							<xsl:variable name="cusip">
								<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:bond/fpml:instrumentId[@instrumentIdScheme='http://www.fpml.org/spec/2002/instrument-id-CUSIP-1-0']"/>
								<xsl:value-of select=" fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:loan/fpml:instrumentId[@instrumentIdScheme='http://www.fpml.org/spec/2002/instrument-id-CUSIP-1-0']"/>
								<xsl:value-of select=" fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:mortgage/fpml:instrumentId[@instrumentIdScheme='http://www.fpml.org/spec/2002/instrument-id-CUSIP-1-0']"/>
							</xsl:variable>
							<xsl:value-of select="translate($cusip,'abcdefghijklmnopqrstuvwxyz','ABCDEFGHIJKLMNOPQRSTUVWXYZ')"/>
						</xsl:when>
						<xsl:otherwise>???</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</RefOblSecurityId>
			<BloombergID>
				<xsl:choose>
					<xsl:when test="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:loan/fpml:instrumentId[@instrumentIdScheme='http://www.fpml.org/spec/2002/instrument-id-Bloomberg']">
						<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:loan/fpml:instrumentId[@instrumentIdScheme='http://www.fpml.org/spec/2002/instrument-id-Bloomberg']"/>
					</xsl:when>
					<xsl:when test="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:bond/fpml:instrumentId[@instrumentIdScheme='http://www.fpml.org/spec/2002/instrument-id-Bloomberg']">
						<xsl:value-of select="fpml:swLongFormTrade/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:bond/fpml:instrumentId[@instrumentIdScheme='http://www.fpml.org/spec/2002/instrument-id-Bloomberg']"/>
					</xsl:when>
					<xsl:when test="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:mortgage/fpml:instrumentId[@instrumentIdScheme='http://www.fpml.org/spec/2002/instrument-id-Bloomberg']">
						<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:mortgage/fpml:instrumentId[@instrumentIdScheme='http://www.fpml.org/spec/2002/instrument-id-Bloomberg']"/>
					</xsl:when>
					<xsl:when test="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceEntity/fpml:entityId[@entityIdScheme='http://www.fpml.org/spec/2003/entity-id-Bloomberg']">
						<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceEntity/fpml:entityId[@entityIdScheme='http://www.fpml.org/spec/2003/entity-id-Bloomberg']"/>
					</xsl:when>
				</xsl:choose>
			</BloombergID>
			<RefOblMaturity>
				<xsl:if test="($productType='CDS' or $productType='CDS Matrix' or $productType='CDS Master') and fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation">
					<xsl:choose>
						<xsl:when test="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:bond/fpml:maturity">
							<xsl:call-template name="formatDate">
								<xsl:with-param name="date" select="string(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:bond/fpml:maturity)"/>
							</xsl:call-template>
						</xsl:when>
						<xsl:otherwise/>
					</xsl:choose>
				</xsl:if>
			</RefOblMaturity>
			<RefOblCoupon>
				<xsl:if test="($productType='CDS' or $productType='CDS Matrix' or $productType='CDS Master') and fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation">
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:bond/fpml:couponRate"/>
				</xsl:if>
			</RefOblCoupon>
			<RefOblPrimaryObligor>
				<xsl:if test="($productType='CDS' or $productType='CDS Matrix' or $productType='CDS Master') and fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation">
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:primaryObligor/fpml:entityName"/>
				</xsl:if>
			</RefOblPrimaryObligor>
			<BorrowerNames>
				<xsl:for-each select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:loan/fpml:borrower">
					<xsl:value-of select="fpml:entityName"/>
					<xsl:if test="position()!=count(../fpml:borrower)">; </xsl:if>
				</xsl:for-each>
			</BorrowerNames>
			<FacilityType>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:loan/fpml:facilityType"/>
			</FacilityType>
			<CreditAgreementDate>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:loan/fpml:creditAgreementDate"/>
			</CreditAgreementDate>
			<IsSecuredList>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:securedList"/>
			</IsSecuredList>
			<DesignatedPriority>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:protectionTerms/fpml:obligations/fpml:designatedPriority"/>
			</DesignatedPriority>
			<OptionalEarlyTermination>
				<xsl:variable name="additionalTerm" select="string(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:additionalTerm)"/>
				<xsl:value-of select="string(boolean($additionalTerm='OptionalEarlyTermination'))"/>
			</OptionalEarlyTermination>
			<ReferencePrice>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referencePrice"/>
			</ReferencePrice>
			<ReferencePolicy>
				<xsl:value-of select="string(boolean(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referencePolicy))"/>
			</ReferencePolicy>
			<PaymentDelay>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:feeLeg/fpml:paymentDelay"/>
			</PaymentDelay>
			<StepUpProvision>
				<xsl:value-of select="string(boolean(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:protectionTerms/fpml:floatingAmountEvents/fpml:floatingAmountProvisions/fpml:stepUpProvision))"/>
			</StepUpProvision>
			<WACCapInterestProvision>
				<xsl:value-of select="string(boolean(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:protectionTerms/fpml:floatingAmountEvents/fpml:floatingAmountProvisions/fpml:WACCapInterestProvision))"/>
			</WACCapInterestProvision>
			<InterestShortfallCapIndicator>
				<xsl:value-of select="string(boolean(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:protectionTerms/fpml:floatingAmountEvents/fpml:interestShortfall))"/>
			</InterestShortfallCapIndicator>
			<InterestShortfallCompounding>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:protectionTerms/fpml:floatingAmountEvents/fpml:interestShortfall/fpml:compounding"/>
			</InterestShortfallCompounding>
			<InterestShortfallCapBasis>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:protectionTerms/fpml:floatingAmountEvents/fpml:interestShortfall/fpml:interestShortfallCap"/>
			</InterestShortfallCapBasis>
			<InterestShortfallRateSource>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:protectionTerms/fpml:floatingAmountEvents/fpml:interestShortfall/fpml:rateSource"/>
			</InterestShortfallRateSource>
			<MortgagePaymentFrequency>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:mortgage/fpml:paymentFrequency/fpml:periodMultiplier"/>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:mortgage/fpml:paymentFrequency/fpml:period"/>
			</MortgagePaymentFrequency>
			<MortgageFinalMaturity>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:mortgage/fpml:maturity"/>
			</MortgageFinalMaturity>
			<MortgageOriginalAmount>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:mortgage/fpml:originalPrincipalAmount"/>
			</MortgageOriginalAmount>
			<MortgageInitialFactor>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:mortgage/fpml:pool/fpml:initialFactor"/>
			</MortgageInitialFactor>
			<MortgageSector>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceObligation/fpml:mortgage/fpml:sector"/>
			</MortgageSector>
			<IndexName>
				<xsl:if test="$productType='CDS Index'">
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:indexReferenceInformation/fpml:indexName"/>
				</xsl:if>
			</IndexName>
			<IndexId>
				<!-- Validation stylesheet tests for correct Scheme URI so we can assume it's a RED entity code in the indexId field -->
				<xsl:if test="$productType='CDS Index'">
					<xsl:variable name="indexCLIP" select="string(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:indexReferenceInformation/fpml:indexId)"/>
					<xsl:value-of select="translate($indexCLIP,'abcdefghijklmnopqrstuvwxyz','ABCDEFGHIJKLMNOPQRSTUVWXYZ')"/>
				</xsl:if>
			</IndexId>
			<IndexSeries>
				<xsl:if test="$productType='CDS Index'">
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:indexReferenceInformation/fpml:indexSeries"/>
				</xsl:if>
			</IndexSeries>
			<IndexVersion>
				<xsl:if test="$productType='CDS Index'">
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:indexReferenceInformation/fpml:indexAnnexVersion"/>
				</xsl:if>
			</IndexVersion>
			<IndexAnnexDate>
				<xsl:if test="$productType='CDS Index'">
					<xsl:if test="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:indexReferenceInformation/fpml:indexAnnexDate">
						<xsl:call-template name="formatDate">
							<xsl:with-param name="date" select="string(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:indexReferenceInformation/fpml:indexAnnexDate)"/>
						</xsl:call-template>
					</xsl:if>
				</xsl:if>
			</IndexAnnexDate>
			<!-- TODO: Rename to same as the field name, i.e marketFixedRate?-->
			<IndexTradedRate>
				<xsl:if test="$productType='CDS Index' or $productType='CDS Matrix' or $productType='CDS Master'">
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:feeLeg/fpml:marketFixedRate"/>
				</xsl:if>
			</IndexTradedRate>
			<UpfrontFee>
				<xsl:choose>
					<xsl:when test="$productType='CDS'">
						<xsl:value-of select="string(boolean(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:feeLeg/fpml:singlePayment))"/>
					</xsl:when>
					<xsl:when test="$productType='CDS Index' or $productType='CDS Master' or $productType='CDS Matrix'">
						<xsl:value-of select="string(boolean(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:feeLeg/fpml:initialPayment))"/>
					</xsl:when>
				</xsl:choose>
			</UpfrontFee>
			<UpfrontFeeAmount>
				<xsl:choose>
					<xsl:when test="($productType='CDS') and fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:feeLeg/fpml:singlePayment">
						<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:feeLeg/fpml:singlePayment/fpml:fixedAmount/fpml:amount"/>
					</xsl:when>
					<xsl:when test="($productType='CDS Index' or $productType='CDS Master' or $productType='CDS Matrix') and fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:feeLeg/fpml:initialPayment">
						<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:feeLeg/fpml:initialPayment/fpml:paymentAmount/fpml:amount"/>
					</xsl:when>
				</xsl:choose>
			</UpfrontFeeAmount>
			<UpfrontFeeDate>
				<xsl:if test="($productType='CDS') and fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:feeLeg/fpml:singlePayment">
					<xsl:call-template name="formatDate">
						<xsl:with-param name="date" select="string(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:feeLeg/fpml:singlePayment/fpml:adjustablePaymentDate)"/>
					</xsl:call-template>
				</xsl:if>
				<xsl:if test="($productType='CDS Master' or $productType='CDS Index' or $productType='CDS Matrix') and fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:feeLeg/fpml:initialPayment/fpml:adjustablePaymentDate">
					<xsl:call-template name="formatDate">
						<xsl:with-param name="date" select="string(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:feeLeg/fpml:initialPayment/fpml:adjustablePaymentDate)"/>
					</xsl:call-template>
				</xsl:if>
			</UpfrontFeeDate>
			<UpfrontFeePayer>
				<xsl:if test="($productType='CDS Index' or $productType='CDS Master' or $productType='CDS Matrix') and fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:feeLeg/fpml:initialPayment">
					<xsl:variable name="payer" select="string(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:feeLeg/fpml:initialPayment/fpml:payerPartyReference/@href)"/>
					<xsl:choose>
						<xsl:when test="$payer='partyA'">A</xsl:when>
						<xsl:when test="$payer='partyB'">B</xsl:when>
						<xsl:otherwise>???</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</UpfrontFeePayer>
			<AttachmentPoint>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:indexReferenceInformation/fpml:tranche/fpml:attachmentPoint"/>
			</AttachmentPoint>
			<ExhaustionPoint>
				<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:indexReferenceInformation/fpml:tranche/fpml:exhaustionPoint"/>
			</ExhaustionPoint>
			<!-- No Additional Payments -->
			<!--FIELDS NEWLY INTRODUCED FOR EQUITIES ARE HERE -->
			<!-- Main Tab -->
			<EquityRic/>
			<OptionQuantity/>
			<OptionExpiryMonth/>
			<OptionExpiryYear/>
			<Price/>
			<OptionStyle/>
			<ExchangeLookAlike/>
			<AdjustmentMethod/>
			<RelatedExchange/>
			<MasterConfirmationDate>
				<!--to be populated via lookup -->
			</MasterConfirmationDate>
			<Multiplier/>
			<!-- Settlement Tab -->
			<SettlementCurrency/>
			<SettlementCurrency_2/>
			<SettlementDateOffset/>
			<SettlementType/>
			<FxDeterminationMethod/>
			<ReferencePriceSource/>
			<ReferencePricePage/>
			<ReferencePriceTime/>
			<ReferencePriceCity/>
			<ReferenceCurrency/>
			<ReferenceCurrency_2/>
			<!--Delta Cross -->
			<DcRequired/>
			<!-- This element displays the party (A or B) that is the delta cross buyer -->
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
				<Payer>
					<xsl:variable name="payer" select="string(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:collateral/fpml:independentAmount/fpml:payerPartyReference/@href)"/>
					<xsl:choose>
						<xsl:when test="$payer='partyA'">A</xsl:when>
						<xsl:when test="$payer='partyB'">B</xsl:when>
					</xsl:choose>
				</Payer>
				<Currency>
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:collateral/fpml:independentAmount/fpml:paymentDetail/fpml:paymentAmount/fpml:currency"/>
				</Currency>
				<Amount>
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:collateral/fpml:independentAmount/fpml:paymentDetail/fpml:paymentAmount/fpml:amount"/>
				</Amount>
				<Date>
					<xsl:value-of select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:collateral/fpml:independentAmount/fpml:paymentDetail/fpml:adjustablePaymentDate/fpml:unadjustedDate"/>
				</Date>
				<Convention>
					<xsl:value-of select="substring(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:collateral/fpml:independentAmount/fpml:paymentDetail/fpml:adjustablePaymentDate/fpml:dateAdjustments/fpml:businessDayConvention,1,4)"/>
				</Convention>
				<Holidays>
					<xsl:apply-templates select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:collateral/fpml:independentAmount/fpml:paymentDetail/fpml:adjustablePaymentDate/fpml:dateAdjustments/fpml:businessCenters"/>
				</Holidays>
			</IndependentAmount>
			<!-- Brokerage -->
			<xsl:apply-templates select="fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:otherPartyPayment"/>
			<SettlementRateOption/>
			<SettlementRateOption_2/>
			<FxFixingAdjustableDate/>
			<FxFixingPeriod/>
			<FxFixingDayConvention/>
			<FxFixingCentres/>
			<FxFixingPeriod_2/>
			<FxFixingDayConvention_2/>
			<FxFixingCentres_2/>
			<xsl:variable name="calcAgentRef" select="string(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:calculationAgent/fpml:calculationAgentPartyReference/@href)"/>
			<xsl:variable name="buyerPartyRef" select="string(fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:buyerPartyReference/@href)"/>
			<CalcAgentA>
				<xsl:choose>
					<xsl:when test="$productType='CDS Matrix'">
						<xsl:choose>
							<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:calculationAgent/fpml:calculationAgentParty[.='AsSpecifiedInMasterAgreement']">As Specified in Master Agreement</xsl:when>
							<xsl:when test="$calcAgentRef=$buyerPartyRef">Buyer</xsl:when>
							<xsl:otherwise>Seller</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:when test="$productType='CDS Index'">
						<xsl:choose>
							<xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:calculationAgent/fpml:calculationAgentParty[.='AsSpecifiedInMasterAgreement']">As Specified in Master Agreement</xsl:when>
							<xsl:when test="$calcAgentRef=$buyerPartyRef">Buy</xsl:when>
							<xsl:otherwise>Sell</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
				</xsl:choose>
			</CalcAgentA>
			<DefaultSettlementMethod/>
			<SettlementPriceDefaultElectionMethod/>
			<SettlementMethodElectionDate/>
			<SettlementMethodElectingParty/>
			<NotionalFutureValue/>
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
			<JFSAMandatoryClearingIndicator/>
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
				<xsl:if test="$productType='CDS Index' or $productType='CDS Matrix'">
					<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbClearingHouse/fpml:partyId"/>
				</xsl:if>
			</IntendedClearingHouse>
			<TraderId>
				<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbPartyTraderId">
					<xsl:for-each select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbPartyTraderId">
						<xsl:choose>
							<xsl:when test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbExecutingBroker/@href">
								<xsl:value-of select="fpml:swbTraderId"/>
							</xsl:when>
							<xsl:when test="fpml:partyReference/@href = 'partyA'">
								<xsl:value-of select="fpml:swbTraderId"/>
							</xsl:when>
						</xsl:choose>
					</xsl:for-each>
				</xsl:if>
			</TraderId>
			<TraderId_2>
				<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbPartyTraderId">
					<xsl:for-each select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbPartyTraderId">
						<xsl:choose>
							<xsl:when test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbClearingClient/@href">
								<xsl:value-of select="fpml:swbTraderId"/>
							</xsl:when>
							<xsl:when test="fpml:partyReference/@href = 'partyB'">
								<xsl:value-of select="fpml:swbTraderId"/>
							</xsl:when>
						</xsl:choose>
					</xsl:for-each>
				</xsl:if>
			</TraderId_2>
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
				<xsl:with-param name="partyIdentifiers" select="$partyIdentifiers"/>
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
	<xsl:template name="fpml:swbAllocations">
		<xsl:apply-templates select="/fpml:SWBML/fpml:swbAllocations/fpml:swbAllocation"/>
	</xsl:template>
	<xsl:template match="fpml:swbAllocation">
		<xsl:variable name="reportingAllocationData.rtf">
			<xsl:apply-templates select="fpml:swbAllocationReportingDetails/node()" mode="mapReportingData"/>
		</xsl:variable>
		<Allocation>
			<xsl:choose>
				<xsl:when test="/fpml:SWBML/fpml:swbAllocations/fpml:swbAllocation/fpml:buyerPartyReference">
					<xsl:variable name="BuyerRef" select="string(fpml:buyerPartyReference/@href)"/>
					<xsl:variable name="SellerRef" select="string(fpml:sellerPartyReference/@href)"/>
					<xsl:variable name="BuyerBIC" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=$BuyerRef]/fpml:partyId)"/>
					<xsl:variable name="SellerBIC" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=$SellerRef]/fpml:partyId)"/>
					<Buyer>
						<xsl:value-of select="$BuyerBIC"/>
					</Buyer>
					<Seller>
						<xsl:value-of select="$SellerBIC"/>
					</Seller>
				</xsl:when>
				<xsl:otherwise>
					<xsl:variable name="BuyerRef" select="string(fpml:buyerPartyReference/@href)"/>
					<xsl:variable name="SellerRef" select="string(fpml:sellerPartyReference/@href)"/>
					<xsl:variable name="BuyerBIC" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=$BuyerRef]/fpml:partyId)"/>
					<xsl:variable name="SellerBIC" select="string(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=$SellerRef]/fpml:partyId)"/>
					<Buyer>
						<xsl:value-of select="$BuyerBIC"/>
					</Buyer>
					<Seller>
						<xsl:value-of select="$SellerBIC"/>
					</Seller>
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
						<xsl:if test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbAllocations/fpml:swbAllocation/fpml:buyerPartyReference/@href">
							<xsl:variable name="NettingParty" select="string(fpml:partyReference/@href)"/>
							<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML//fpml:party[@id=$NettingParty]/fpml:partyId"/>
						</xsl:if>
					</xsl:for-each>
				</xsl:if>
			</AllocationNettingParty>
			<AllocationNettingString>
				<xsl:if test="fpml:swbPartyNettingString">
					<xsl:for-each select="fpml:swbPartyNettingString">
						<xsl:if test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbAllocations/fpml:swbAllocation/fpml:buyerPartyReference/@href">
							<xsl:value-of select="fpml:swbNettingString"/>
						</xsl:if>
					</xsl:for-each>
				</xsl:if>
			</AllocationNettingString>
			<AllocationNettingParty_2>
				<xsl:if test="fpml:swbPartyNettingString">
					<xsl:for-each select="fpml:swbPartyNettingString">
						<xsl:if test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbAllocations/fpml:swbAllocation/fpml:sellerPartyReference/@href">
							<xsl:variable name="NettingParty2" select="string(fpml:partyReference/@href)"/>
							<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML//fpml:party[@id=$NettingParty2]/fpml:partyId"/>
						</xsl:if>
					</xsl:for-each>
				</xsl:if>
			</AllocationNettingParty_2>
			<AllocationNettingString_2>
				<xsl:if test="fpml:swbPartyNettingString">
					<xsl:for-each select="fpml:swbPartyNettingString">
						<xsl:if test="fpml:partyReference/@href = /fpml:SWBML/fpml:swbAllocations/fpml:swbAllocation/fpml:sellerPartyReference/@href">
							<xsl:value-of select="fpml:swbNettingString"/>
						</xsl:if>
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
	<xsl:template match="swbAllocation/otherPartyPayment">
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
	<xsl:template match="fpml:contractualSupplement">
		<ContractualSupplement>
			<xsl:value-of select="."/>
		</ContractualSupplement>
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
				<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:tradeHeader/fpml:partyTradeInformation[fpml:partyReference/@href=$party]/fpml:trader"/>
			</UserName>
			<TradingBook>
				<xsl:value-of select="fpml:swbTradingBookId"/>
			</TradingBook>
			<ExecutionMode>
				<xsl:value-of select="fpml:swbExecutionMode"/>
			</ExecutionMode>
		</Recipient>
	</xsl:template>
	<xsl:template name="premium"/>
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
				<xsl:value-of select="fpml:paymentAmount/fpml:currency"/>
			</Currency>
			<Amount>
				<xsl:value-of select="fpml:paymentAmount/fpml:amount"/>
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
			<xsl:when test="$time='13:00:00'">1pm</xsl:when>
			<xsl:when test="$time='14:00:00'">2pm</xsl:when>
			<xsl:when test="$time='16:00:00'">4pm</xsl:when>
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
