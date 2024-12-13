<?xml version="1.0"?>
<xsl:stylesheet xmlns:xsl="http://www.w3.org/1999/XSL/Transform" xmlns:fpml="http://www.fpml.org/2010/FpML-4-9" exclude-result-prefixes="fpml common" version="1.0" xmlns:common="http://exslt.org/common">
	<xsl:import href="CrossAssetValidation.xsl"/>
	<xsl:import href="swbml-validation-reporting.xsl"/>
	<!-- Supports SWBML 4-9 (Equity Share Option, Equity Index Option, Share Variance Swap, Index Variance Swap, Share Dividend Swap, Index Dividend Swap, Dispersion Variance Swap) only -->
	<xsl:variable name="version">
		<xsl:value-of select="/fpml:SWBML/@version"/>
	</xsl:variable>
	<xsl:variable name="assetClass">Equities</xsl:variable>
	<xsl:variable name="productType">
		<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbProductType"/>
	</xsl:variable>
	<xsl:variable name="FpMLVersion">
		<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/@version"/>
	</xsl:variable>
	<xsl:variable name="docsType">
		<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:brokerConfirmation/fpml:brokerConfirmationType"/>
	</xsl:variable>
	<xsl:variable name="isEMEAOption">
		<xsl:choose>
			<xsl:when test="$docsType='Equity Options (EMEA)'">true</xsl:when>
			<xsl:when test="$docsType='ISDA2010EquityEMEAInterdealer' and ($productType = 'Equity Share Option' or $productType = 'Equity Index Option' or $productType = 'Equity Share Option Strategy' or $productType = 'Equity Index Option Strategy')">true</xsl:when>
			<xsl:when test="$docsType='EquityOptionEMEAPrivate' and ($productType = 'Equity Share Option' or $productType = 'Equity Index Option' or $productType = 'Equity Share Option Strategy' or $productType = 'Equity Index Option Strategy')">true</xsl:when>
			<xsl:otherwise>false</xsl:otherwise>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="isEuropeOption">
		<xsl:choose>
			<xsl:when test="$docsType='Equity Options (Europe)'and ($productType = 'Equity Share Option' or $productType = 'Equity Index Option' or $productType = 'Equity Share Option Strategy' or $productType = 'Equity Index Option Strategy')">true</xsl:when>
			<xsl:when test="$docsType='2004EquityEuropeanInterdealer'and ($productType = 'Equity Share Option' or $productType = 'Equity Index Option' or $productType = 'Equity Share Option Strategy' or $productType = 'Equity Index Option Strategy')">true</xsl:when>
			<xsl:when test="$docsType='ISDA2007EquityEuropean'and ($productType = 'Equity Share Option' or $productType = 'Equity Index Option' or $productType = 'Equity Share Option Strategy' or $productType = 'Equity Index Option Strategy')">true</xsl:when>
			<xsl:when test="$docsType='EquityOptionEuropePrivate'and ($productType = 'Equity Share Option' or $productType = 'Equity Index Option' or $productType = 'Equity Share Option Strategy' or $productType = 'Equity Index Option Strategy')">true</xsl:when>
			<xsl:otherwise>false</xsl:otherwise>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="isPrimeBrokerTrade">
		<xsl:choose>
			<xsl:when test="/fpml:SWBML/fpml:swbGiveUp">1</xsl:when>
			<xsl:otherwise>0</xsl:otherwise>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="reportingData.rtf">
		<xsl:apply-templates select="/fpml:SWBML/fpml:swbTradeEventReportingDetails/node()" mode="mapReportingData"/>
		<xsl:apply-templates select="/fpml:SWBML/fpml:swbPrivatePartyTradeEventReportingDetails/node()" mode="mapReportingData"/>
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
		</xsl:apply-templates>
	</xsl:template>
	<!-- this match is used by xmlspy -->
	<xsl:template match="/fpml:SWBML[not(function-available('common:node-set'))]" mode="get-reporting-data">
		<xsl:apply-templates select=".">
			<xsl:with-param name="reportingData" select="$reportingData.rtf"/>
		</xsl:apply-templates>
	</xsl:template>
	<xsl:template match="fpml:SWBML">
		<xsl:param name="reportingData"/>
		<xsl:variable name="newContext">In <xsl:value-of select="local-name()"/>
		</xsl:variable>
		<results version="1.0">
			<!--Test for invalid version attribute-->
			<xsl:if test="not($version='4-9')">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Invalid version attribute. Value = '<xsl:value-of select="$version"/>'.</text>
				</error>
			</xsl:if>
			<xsl:apply-templates select="fpml:swbHeader">
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:apply-templates>
			<xsl:apply-templates select="fpml:swbAllocations">
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:apply-templates>
			<!--Test that, Rule15A-6 is only present for Equity Option Products-->
			<xsl:if test="fpml:swbComplianceElection/fpml:rule15A-6 and not($productType = 'Equity Share Option' or $productType = 'Equity Index Option' or $productType = 'Equity Share Option Universal' or $productType = 'Equity Index Option Universal')">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** rule15A-6 must not be present when the product is not an Equity Option.</text>
				</error>
			</xsl:if>
			<xsl:if test="fpml:swbPrivatePartyTradeEventReportingDetails/fpml:swbPartyReportingRegimeInformation/fpml:swbLargeSizeTrade">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** swbLargeSizeTrade must not be present for equities products.</text>
				</error>
			</xsl:if>
			<xsl:apply-templates select="fpml:swbStructuredTradeDetails">
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:apply-templates>
			<!-- Adding Validations call for Regulatory Reporting by JH-->
			<xsl:call-template name="swbTradeEventReportingDetails">
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
				<xsl:with-param name="reportingData" select="$reportingData"/>
			</xsl:call-template>
		</results>
	</xsl:template>
	<xsl:template match="fpml:swbHeader">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!--Test that there are two swbRecipient child elements-->
		<xsl:if test="count(fpml:swbRecipient) != 2">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected number of swbRecipient child elements encountered. Exactly 2 expected (<xsl:value-of select="count(fpml:swbRecipient)"/> found).</text>
			</error>
		</xsl:if>
		<!--Test that swbRecipient/partyReference/@href values are not the same-->
		<xsl:variable name="href1">
			<xsl:value-of select="fpml:swbRecipient[1]/fpml:partyReference/@href"/>
		</xsl:variable>
		<xsl:variable name="href2">
			<xsl:value-of select="fpml:swbRecipient[2]/fpml:partyReference/@href"/>
		</xsl:variable>
		<xsl:if test="$href1=$href2">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** swbRecipient[1]/partyReference/@href and swbRecipient[2]/partyReference/@href values are the same.</text>
			</error>
		</xsl:if>
		<!--Test for empty swbBrokerTradeId-->
		<xsl:variable name="swbBrokerTradeId">
			<xsl:value-of select="fpml:swbBrokerTradeId"/>
		</xsl:variable>
		<xsl:if test="$swbBrokerTradeId=''">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Empty swbBrokerTradeId element.</text>
			</error>
		</xsl:if>
		<!--Test that swbBrokerTradeId string length does not exceed 40 characters-->
		<xsl:if test="string-length($swbBrokerTradeId) &gt; 40">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Invalid swbBrokerTradeId element value length. Exceeded max length of 40 characters.</text>
			</error>
		</xsl:if>
		<xsl:if test="fpml:swbTotalLegs">
			<!--Test for empty swbTotalLegs-->
			<xsl:variable name="swbTotalLegs">
				<xsl:value-of select="fpml:swbTotalLegs"/>
			</xsl:variable>
			<xsl:if test="$swbTotalLegs=''">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Empty swbTotalLegs element, required if a strategy trade.</text>
				</error>
			</xsl:if>
		</xsl:if>
		<xsl:if test="fpml:swbBrokerLegId">
			<!--Test for empty swbBrokerLegId-->
			<xsl:variable name="swbBrokerLegId">
				<xsl:value-of select="fpml:swbBrokerLegId"/>
			</xsl:variable>
			<xsl:if test="$swbBrokerLegId=''">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Empty swbBrokerLegId element.</text>
				</error>
			</xsl:if>
			<!--Test that swbBrokerLegId string length does not exceed 20 characters-->
			<xsl:if test="string-length($swbBrokerLegId) &gt; 20">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Invalid swbBrokerLegId element value length. Exceeded max length of 20 characters.</text>
				</error>
			</xsl:if>
		</xsl:if>
		<xsl:if test="fpml:swbStrategyType">
			<!--Test that value of swbStrategyType element is valid.-->
			<xsl:call-template name="isValidStrategyType">
				<xsl:with-param name="elementName">swbStrategyType</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:swbStrategyType"/>
				</xsl:with-param>
				<xsl:with-param name="testNumber"/>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<xsl:if test="fpml:swbStrategyType">
			<!--Test for empty swbBrokerLegId-->
			<xsl:variable name="swbBrokerLegId">
				<xsl:value-of select="fpml:swbBrokerLegId"/>
			</xsl:variable>
			<xsl:if test="$swbBrokerLegId=''">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Empty swbBrokerLegId element, required if a strategy trade.</text>
				</error>
			</xsl:if>
			<xsl:if test="fpml:swbStrategyType">
				<!--Test that, when a strategy the swbTotalLegs total is valid for that strategy type-->
				<xsl:if test="fpml:swbStrategyType = 'Butterfly' or fpml:swbStrategyType = 'Option with Synthetic Fwd'">
					<xsl:call-template name="isValidNumber">
						<xsl:with-param name="elementName">swbTotalLegs</xsl:with-param>
						<xsl:with-param name="elementValue">
							<xsl:value-of select="fpml:swbTotalLegs"/>
						</xsl:with-param>
						<xsl:with-param name="minIncl">1</xsl:with-param>
						<xsl:with-param name="maxIncl">3</xsl:with-param>
						<xsl:with-param name="maxDecs">0</xsl:with-param>
						<xsl:with-param name="context">
							<xsl:value-of select="$newContext"/>
						</xsl:with-param>
					</xsl:call-template>
				</xsl:if>
				<xsl:if test="fpml:swbStrategyType = 'Calendar Spread' or fpml:swbStrategyType = 'Risk Reversal' or fpml:swbStrategyType = 'Ratio Spread' or fpml:swbStrategyType = 'Spread' or fpml:swbStrategyType = 'Straddle' or fpml:swbStrategyType = 'Strangle' or fpml:swbStrategyType = 'Synthetic Underlying'">
					<xsl:call-template name="isValidNumber">
						<xsl:with-param name="elementName">swbTotalLegs</xsl:with-param>
						<xsl:with-param name="elementValue">
							<xsl:value-of select="fpml:swbTotalLegs"/>
						</xsl:with-param>
						<xsl:with-param name="minIncl">1</xsl:with-param>
						<xsl:with-param name="maxIncl">2</xsl:with-param>
						<xsl:with-param name="maxDecs">0</xsl:with-param>
						<xsl:with-param name="context">
							<xsl:value-of select="$newContext"/>
						</xsl:with-param>
					</xsl:call-template>
				</xsl:if>
				<xsl:if test="fpml:swbStrategyType = 'Custom' or fpml:swbStrategyType = 'Synthetic Roll'">
					<xsl:call-template name="isValidNumber">
						<xsl:with-param name="elementName">swbTotalLegs</xsl:with-param>
						<xsl:with-param name="elementValue">
							<xsl:value-of select="fpml:swbTotalLegs"/>
						</xsl:with-param>
						<xsl:with-param name="minIncl">1</xsl:with-param>
						<xsl:with-param name="maxIncl">4</xsl:with-param>
						<xsl:with-param name="maxDecs">0</xsl:with-param>
						<xsl:with-param name="context">
							<xsl:value-of select="$newContext"/>
						</xsl:with-param>
					</xsl:call-template>
				</xsl:if>
			</xsl:if>
			<xsl:if test="fpml:swbStrategyType">
				<!--Test that, when a strategy the brokerLegID is less than or equal to the total number of legs on the strategy.-->
				<xsl:variable name="LegTotal">
					<xsl:value-of select="fpml:swbTotalLegs"/>
				</xsl:variable>
				<xsl:variable name="LegId">
					<xsl:value-of select="fpml:swbBrokerLegId"/>
				</xsl:variable>
				<xsl:if test="number($LegId) &gt; number($LegTotal)">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Leg ID is too great for this strategy type.</text>
					</error>
				</xsl:if>
			</xsl:if>
			<!--Test that swbStrategyComment string length does not exceed 2000 characters-->
			<xsl:variable name="swbStrategyComment">
				<xsl:value-of select="fpml:swbStrategyComment"/>
			</xsl:variable>
			<xsl:if test="string-length($swbStrategyComment) &gt; 2000">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Invalid swbStrategyComment element value length. Exceeded max length of 2000 characters.</text>
				</error>
			</xsl:if>
			<!--Test that swbStrategyComment string only appears on Leg 1 of a strategy trade-->
			<xsl:variable name="LegId">
				<xsl:value-of select="fpml:swbBrokerLegId"/>
			</xsl:variable>
			<xsl:if test="number($LegId) &gt; 1 and fpml:swbStrategyComment">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Invalid swbStrategyComment element. Comments can only be submitted on Leg One of a Strategy Trade.</text>
				</error>
			</xsl:if>
			<!--Test that independent amount only appears on Leg 1 of a strategy trade-->
			<xsl:if test="number($LegId) &gt; 1 and //fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:collateral">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Unexpected collateral element.  Independent Amount can only be submitted on Leg One of a Strategy Trade.</text>
				</error>
			</xsl:if>
			<xsl:if test="fpml:swbStrategyType">
				<!--Test that swbMessageText string only appears on Leg 1 of a strategy trade-->
				<xsl:if test="number($LegId) &gt; 1 and //fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbMessageText">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Invalid swbMessageText element. Messages can only be submitted on Leg One of a Strategy Trade.</text>
					</error>
				</xsl:if>
			</xsl:if>
			<!--Test that forward starting option fields are not present -->
			<xsl:if test="//fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:strike/fpml:strikeDeterminationDate">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Unexpected forward starting elements encountered in this context. Forward Starting options are not supported for strategies in this release.</text>
				</error>
			</xsl:if>
			<!--Test that averaging fields are not present -->
			<xsl:if test="//fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:feature/fpml:asian">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Unexpected averaging elements encountered in this context. Averaging options are not supported for strategies in this release.</text>
				</error>
			</xsl:if>
			<!--Test that swbBrokerage is zero on legs greater than '1' on a strategy trade-->
			<xsl:variable name="OtherPartyAmount">
				<xsl:value-of select="//fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:otherPartyPayment/fpml:paymentAmount/fpml:amount"/>
			</xsl:variable>
			<xsl:if test="number($LegId) &gt; 1 and number($OtherPartyAmount) &gt; 1">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Invalid otherPartyPayment/paymentAmount/amount element. Brokerage with a value greater than zero can only be submitted on Leg One of a Strategy Trade.</text>
				</error>
			</xsl:if>
		</xsl:if>
		<!--Test for empty swbBrokerTradeVersionId-->
		<xsl:variable name="swbBrokerTradeVersionId">
			<xsl:value-of select="fpml:swbBrokerTradeVersionId"/>
		</xsl:variable>
		<xsl:if test="$swbBrokerTradeVersionId=''">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Empty swbBrokerTradeVersionId element.</text>
			</error>
		</xsl:if>
		<!--Test for empty swbTradeSource-->
		<xsl:variable name="swbTradeSource">
			<xsl:value-of select="fpml:swbTradeSource"/>
		</xsl:variable>
		<xsl:if test="$swbTradeSource=''">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Empty swbTradeSource element.</text>
			</error>
		</xsl:if>
		<xsl:apply-templates select="fpml:swbRecipient">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
	</xsl:template>
	<xsl:template match="fpml:swbRecipient">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>]</xsl:variable>
		<!--Test for empty swbRecipient/@id value-->
		<xsl:variable name="id">
			<xsl:value-of select="./@id"/>
		</xsl:variable>
		<xsl:choose>
			<xsl:when test="$id != ''"/>
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Empty swbRecipient/@id attribute.</text>
				</error>
			</xsl:otherwise>
		</xsl:choose>
		<!--Test that swbRecipient/@id does not contain space characters-->
		<xsl:if test="contains($id,' ')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Invalid swbRecipient/@id value. Space characters are not allowed. Value = '<xsl:value-of select="$id"/>'.</text>
			</error>
		</xsl:if>
		<!--Test that swbRecipient/@id string length does not exceed 40 characters-->
		<xsl:if test="string-length($id) &gt; 40">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Invalid swbRecipient/@id attribute value length. Exceeded max length of 40 characters.</text>
			</error>
		</xsl:if>
		<!--Test that partyReference/@href is equal to //FpML/trade/equityOptionTransactionSupplement/buyerPartyReference/@href or //FpML/trade/equityOptionTransactionSupplement/sellerPartyReference/@href if product type is 'Equity Share Option' or 'Equity Index Option'-->
		<xsl:if test="$productType = 'Equity Share Option' or $productType = 'Equity Index Option'">
			<xsl:choose>
				<xsl:when test="fpml:partyReference/@href=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:buyerPartyReference/@href"/>
				<xsl:when test="fpml:partyReference/@href=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:sellerPartyReference/@href"/>
				<xsl:otherwise>
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Invalid partyReference/@href attribute value. Value = '<xsl:value-of select="fpml:partyReference/@href"/>'.</text>
					</error>
				</xsl:otherwise>
			</xsl:choose>
		</xsl:if>
		<!--Test that partyReference/@href is equal to //FpML/trade/equitySwapTransactionSupplement/buyerPartyReference/@href or //FpML/trade/equitySwapTransactionSupplement/sellerPartyReference/@href if product type is 'Share Variance Swap' or 'Index Variance Swap'-->
		<xsl:if test="$productType = 'Share Variance Swap' or $productType = 'Index Variance Swap'">
			<xsl:choose>
				<xsl:when test="fpml:partyReference/@href=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:buyerPartyReference/@href"/>
				<xsl:when test="fpml:partyReference/@href=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:sellerPartyReference/@href"/>
				<xsl:otherwise>
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Invalid partyReference/@href attribute value. Value = '<xsl:value-of select="fpml:partyReference/@href"/>'.</text>
					</error>
				</xsl:otherwise>
			</xsl:choose>
		</xsl:if>
	</xsl:template>
	<xsl:template match="fpml:swbStructuredTradeDetails">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!--Test for empty or invalid swbProductType-->
		<xsl:call-template name="isValidProductType">
			<xsl:with-param name="elementName">swbProductType</xsl:with-param>
			<xsl:with-param name="elementValue">
				<xsl:value-of select="fpml:swbProductType"/>
			</xsl:with-param>
			<xsl:with-param name="testNumber"/>
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:call-template>
		<!-- Test that swbVarianceSwapDetails is present if product type is 'Share Variance Swap' or 'Index Variance Swap'-->
		<xsl:if test="not(fpml:swbExtendedTradeDetails/fpml:swbVarianceSwapDetails) and ($productType='Share Variance Swap' or $productType='Index Variance Swap')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Missing swbVarianceSwapDetails element encountered in this context. Element must be present if product type is 'Share Variance Swap' or 'Index Variance Swap'.</text>
			</error>
		</xsl:if>
		<!-- Test that swbDispersionVarianceSwapDetails is present if product type is 'Dispersion Variance Swap'-->
		<xsl:if test="not(fpml:swbExtendedTradeDetails/fpml:swbDispersionVarianceSwapDetails) and ($productType='Dispersion Variance Swap')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Missing swbDispersionVarianceSwapDetails element encountered in this context. Element must be present if product type is 'Dispersion Variance Swap'.</text>
			</error>
		</xsl:if>
		<xsl:apply-templates select="fpml:FpML">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<xsl:apply-templates select="fpml:swbExtendedTradeDetails">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<!-- Template for validating Business Conduct Details-->
		<xsl:apply-templates select="fpml:swbBusinessConductDetails">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
	</xsl:template>
	<xsl:template match="fpml:FpML">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!--Test for invalid version attribute-->
		<xsl:if test="not($FpMLVersion='4-9')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Invalid version attribute. Value = '<xsl:value-of select="$FpMLVersion"/>'.</text>
			</error>
		</xsl:if>
		<!--Test that trade element is present-->
		<xsl:if test="not(fpml:trade)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Missing trade element.</text>
			</error>
		</xsl:if>
		<!-- Test to validate that Allocation CB and Block CB are not present at the same time on same trade.-->
		<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbPartyClearingBroker and /fpml:SWBML/fpml:swbAllocations/fpml:swbAllocation/fpml:swbPartyClearingBroker">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Both Allocated CB and Block CB should not be present at the same time***.</text>
			</error>
		</xsl:if>
		<!--Test that there are three or four party child elements-->
		<xsl:if test="not(count(fpml:party)=3 or count(fpml:party)=4)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected number of party child elements encountered. 3 or 4 expected (<xsl:value-of select="count(fpml:party)"/> found).</text>
			</error>
		</xsl:if>
		<!--Test that validation element is not present-->
		<xsl:if test="fpml:validation">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected validation element encountered in this context.</text>
			</error>
		</xsl:if>
		<xsl:apply-templates select="fpml:trade">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<!--Test that portfolio element is not present-->
		<xsl:if test="fpml:portfolio">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected portfolio element encountered in this context.</text>
			</error>
		</xsl:if>
		<xsl:apply-templates select="fpml:party">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
	</xsl:template>
	<xsl:template match="fpml:trade">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!--Test that there are zero, one or two otherPartyPayment child elements-->
		<xsl:if test="count(otherPartyPayment) &gt; 2">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected number of otherPartyPayment child elements encountered. 0 to 2 expected.</text>
			</error>
		</xsl:if>
		<!--Test that when two otherPartyPayment child elements are present payerPartyReference is different on each-->
		<xsl:if test="fpml:otherPartyPayment[2]">
			<xsl:variable name="href1">
				<xsl:value-of select="fpml:otherPartyPayment[1]/fpml:payerPartyReference/@href"/>
			</xsl:variable>
			<xsl:variable name="href2">
				<xsl:value-of select="fpml:otherPartyPayment[2]/fpml:payerPartyReference/@href"/>
			</xsl:variable>
			<xsl:if test="$href1=$href2">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** otherPartyPayment[1]/payerPartyReference/@href and otherPartyPayment[2]/payerPartyReference/@href must not be the same.</text>
				</error>
			</xsl:if>
		</xsl:if>
		<xsl:apply-templates select="fpml:tradeHeader">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<!--Test that equityOptionTransactionSupplement element is present if product type is 'Equity Share Option' or 'Equity Index Option'-->
		<xsl:if test="$productType='Equity Share Option' or $productType='Equity Index Option'">
			<xsl:if test="not(fpml:equityOptionTransactionSupplement)">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Missing equityOptionTransactionSupplement element. Element must be present if product type is 'Equity Share Option' or 'Equity Index Option'.</text>
				</error>
			</xsl:if>
		</xsl:if>
		<!--Test that equitySwapTransactionSupplement element is present if product type is 'Share Variance Swap' or 'Index Variance Swap'-->
		<xsl:if test="$productType='Share Variance Swap' or $productType='Index Variance Swap'">
			<xsl:if test="not(fpml:equitySwapTransactionSupplement)">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Missing equitySwapTransactionSupplement element. Element must be present if product type is 'Share Variance Swap' or 'Index Variance Swap'.</text>
				</error>
			</xsl:if>
		</xsl:if>
		<!--Test that varianceSwapTransactionSupplement element is present if product type is 'Dispersion Variance Swap'-->
		<xsl:if test="$productType='Dispersion Variance Swap'">
			<xsl:if test="not(fpml:varianceSwapTransactionSupplement)">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Missing varianceSwapTransactionSupplement element. Element must be present if product type is 'Dispersion Variance Swap'.</text>
				</error>
			</xsl:if>
		</xsl:if>
		<xsl:apply-templates select="fpml:equityOptionTransactionSupplement|fpml:equitySwapTransactionSupplement|fpml:dividendSwapTransactionSupplement|fpml:varianceSwapTransactionSupplement">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<xsl:apply-templates select="fpml:otherPartyPayment">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<!--Test that brokerPartyReference element is present-->
		<xsl:if test="not(fpml:brokerPartyReference)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Missing brokerPartyReference element.</text>
			</error>
		</xsl:if>
		<xsl:apply-templates select="fpml:brokerPartyReference">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<!--Test that calculationAgent element is not present-->
		<xsl:if test="fpml:calculationAgent">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected calculationAgent element encountered in this context.</text>
			</error>
		</xsl:if>
		<!--Test that calculationAgentBusinessCenter element is not present -->
		<xsl:if test="fpml:calculationAgentBusinessCenter">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected calculationAgentBusinessCenter element encountered in this context.</text>
			</error>
		</xsl:if>
		<xsl:apply-templates select="fpml:collateral">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<!--Test that documentation element is present-->
		<xsl:if test="not(fpml:documentation)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Missing documentation element.</text>
			</error>
		</xsl:if>
		<xsl:apply-templates select="fpml:documentation">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<!--Test that governingLaw element is not present-->
		<xsl:if test="fpml:governingLaw">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected governingLaw element encountered in this context.</text>
			</error>
		</xsl:if>
	</xsl:template>
	<xsl:template match="fpml:brokerPartyReference">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>]</xsl:variable>
		<!--Test that brokerPartyReference/@href value has a corresponding //FpML/party/@id value-->
		<xsl:variable name="broker">
			<xsl:value-of select="@href"/>
		</xsl:variable>
		<xsl:if test="not(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=$broker])">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** The brokerPartyReference/@href value does not match an //FpML/party/@id value for any party. Value = '<xsl:value-of select="$broker"/>'.</text>
			</error>
		</xsl:if>
		<!--Test that brokerPartyReference/@href is not equal to //FpML/trade/equityOptionTransactionSupplement/buyerPartyReference/@href or //FpML/trade/equityOptionTransactionSupplement/sellerPartyReference/@href if product type is 'Equity Share Option' or 'Equity Index Option'-->
		<xsl:if test="$productType='Equity Share Option' or $productType='Equity Index Option'">
			<xsl:choose>
				<xsl:when test="$broker=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:buyerPartyReference/@href">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Invalid brokerPartyReference/@href attribute value. Value = '<xsl:value-of select="$broker"/>'.</text>
					</error>
				</xsl:when>
				<xsl:when test="$broker=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:sellerPartyReference/@href">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Invalid brokerPartyReference/@href attribute value. Value = '<xsl:value-of select="$broker"/>'.</text>
					</error>
				</xsl:when>
				<xsl:otherwise/>
			</xsl:choose>
		</xsl:if>
		<!--Test that brokerPartyReference/@href is not equal to //FpML/trade/equitySwapTransactionSupplement/buyerPartyReference/@href or //FpML/trade/equitySwapTransactionSupplement/sellerPartyReference/@href if product type is 'Share Variance Swap' or 'Index Variance Swap'-->
		<xsl:if test="$productType='Share Variance Swap' or $productType='Index Variance Swap'">
			<xsl:choose>
				<xsl:when test="$broker=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:buyerPartyReference/@href">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Invalid brokerPartyReference/@href attribute value. Value = '<xsl:value-of select="$broker"/>'.</text>
					</error>
				</xsl:when>
				<xsl:when test="$broker=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:sellerPartyReference/@href">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Invalid brokerPartyReference/@href attribute value. Value = '<xsl:value-of select="$broker"/>'.</text>
					</error>
				</xsl:when>
				<xsl:otherwise/>
			</xsl:choose>
		</xsl:if>
	</xsl:template>
	<xsl:template match="fpml:collateral">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<xsl:apply-templates select="fpml:independentAmount">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
	</xsl:template>
	<xsl:template match="fpml:independentAmount">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!--Test for payerPartyReference/@href value of 'partyA' or 'partyB'-->
		<xsl:variable name="payer">
			<xsl:value-of select="fpml:payerPartyReference/@href"/>
		</xsl:variable>
		<xsl:choose>
			<xsl:when test="$payer='partyA'"/>
			<xsl:when test="$payer='partyB'"/>
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Missing or invalid payerPartyReference/@href value. Value = '<xsl:value-of select="$payer"/>'.</text>
				</error>
			</xsl:otherwise>
		</xsl:choose>
		<!--Test for receiverPartyReference/@href value of 'partyA' or 'partyB'-->
		<xsl:variable name="receiver">
			<xsl:value-of select="fpml:receiverPartyReference/@href"/>
		</xsl:variable>
		<xsl:choose>
			<xsl:when test="$receiver='partyA'"/>
			<xsl:when test="$receiver='partyB'"/>
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Missing or invalid receiverPartyReference/@href value. Value = '<xsl:value-of select="$receiver"/>'.</text>
				</error>
			</xsl:otherwise>
		</xsl:choose>
		<!--Test that payerPartyReference and receiverPartyReference are not the same-->
		<xsl:if test="$payer=$receiver">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** payerPartyReference/@href and receiverPartyReference/@href values are the same.</text>
			</error>
		</xsl:if>
		<xsl:apply-templates select="fpml:paymentDetail">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
	</xsl:template>
	<xsl:template match="fpml:paymentDetail">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!--Test that adjustablePaymentDate element is not present -->
		<xsl:if test="fpml:adjustablePaymentDate">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected adjustablePaymentDate element in this context.</text>
			</error>
		</xsl:if>
		<!--Test that adjustedPaymentDate element is not present -->
		<xsl:if test="fpml:adjustedPaymentDate">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected adjustedPaymentDate element in this context.</text>
			</error>
		</xsl:if>
		<xsl:apply-templates select="fpml:paymentAmount">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<!--Test that paymentRule element is not present -->
		<xsl:if test="fpml:paymentRule">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected paymentRule element in this context.</text>
			</error>
		</xsl:if>
	</xsl:template>
	<xsl:template match="fpml:documentation">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!--Test that masterAgreement element is not present -->
		<xsl:if test="fpml:masterAgreement">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected masterAgreement element in this context.</text>
			</error>
		</xsl:if>
		<!--Test that brokerConfirmation element is present-->
		<xsl:if test="not(fpml:brokerConfirmation)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Missing brokerConfirmation element.</text>
			</error>
		</xsl:if>
		<!--Test that contractualDefinitions element is not present -->
		<xsl:if test="fpml:contractualDefinitions">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected contractualDefinitions element in this context.</text>
			</error>
		</xsl:if>
		<!--Test that masterConfirmation element is not present-->
		<xsl:if test="fpml:masterConfirmation">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected masterConfirmation element encountered in this context.</text>
			</error>
		</xsl:if>
		<!--Test that contractualSupplement element is not present -->
		<xsl:if test="fpml:contractualSupplement">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected contractualSupplement element in this context.</text>
			</error>
		</xsl:if>
		<!--Test that contractualMatrix element is not present-->
		<xsl:if test="fpml:contractualMatrix">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected contractualMatrix element encountered in this context.</text>
			</error>
		</xsl:if>
		<!--Test that creditSupportDocument element is not present-->
		<xsl:if test="fpml:creditSupportDocument">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected creditSupportDocument element encountered in this context.</text>
			</error>
		</xsl:if>
		<xsl:apply-templates select="fpml:brokerConfirmation">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
	</xsl:template>
	<xsl:template match="fpml:brokerConfirmation">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!--Test for missing or unrecognised brokerConfirmationTypeScheme attribute value-->
		<xsl:variable name="brokerConfirmationTypeScheme">
			<xsl:value-of select="fpml:brokerConfirmationType/@brokerConfirmationTypeScheme"/>
		</xsl:variable>
		<xsl:if test="$brokerConfirmationTypeScheme != 'http://www.swapswire.com/spec/2004/broker-confirmation-type-1-0'">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Missing or unrecognised brokerConfirmationType/@brokerConfirmationTypeScheme attribute value. Value = '<xsl:value-of select="$brokerConfirmationTypeScheme"/>'.</text>
			</error>
		</xsl:if>
		<!--Test for empty or invalid brokerConfirmationType if product type is 'Equity Share Option' or 'Equity Index Option'-->
		<xsl:if test="$productType = 'Equity Share Option' or $productType = 'Equity Index Option'">
			<xsl:call-template name="isValidEquityConfirmationType">
				<xsl:with-param name="elementName">brokerConfirmationType</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:brokerConfirmationType"/>
				</xsl:with-param>
				<xsl:with-param name="testNumber"/>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<!--Test for empty or invalid brokerConfirmationType if product type is 'Share Variance Swap' or 'Index Variance Swap'-->
		<xsl:if test="$productType = 'Share Variance Swap' or $productType = 'Index Variance Swap'">
			<xsl:call-template name="isValidVarianceSwapConfirmationType">
				<xsl:with-param name="elementName">brokerConfirmationType</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:brokerConfirmationType"/>
				</xsl:with-param>
				<xsl:with-param name="testNumber"/>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<!--Test for empty or invalid brokerConfirmationType if product type is 'Dispersion Variance Swap'-->
		<xsl:if test="$productType = 'Dispersion Variance Swap'">
			<xsl:call-template name="isValidDispersionVarianceSwapConfirmationType">
				<xsl:with-param name="elementName">brokerConfirmationType</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:brokerConfirmationType"/>
				</xsl:with-param>
				<xsl:with-param name="testNumber"/>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<!--Test for empty or invalid brokerConfirmationType if product type is 'Share Dividend Swap' or 'Index Dividend Swap'-->
		<xsl:if test="$productType = 'Share Dividend Swap' or $productType = 'Index Dividend Swap'">
			<xsl:call-template name="isValidDividendSwapConfirmationType">
				<xsl:with-param name="elementName">brokerConfirmationType</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:brokerConfirmationType"/>
				</xsl:with-param>
				<xsl:with-param name="testNumber"/>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
	</xsl:template>
	<xsl:template match="fpml:swbExtendedTradeDetails">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!-- If its a bilateral client clearing deal then ensure the EB and Client party hrefs are submitted-->
		<xsl:if test="fpml:swbTradeHeader/fpml:swbClientClearing='true' and $isPrimeBrokerTrade='0'">
			<xsl:if test="not(fpml:swbTradeHeader//fpml:swbExecutingBroker)">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Missing Executing Broker href element for a bilateral client clearing deal.</text>
				</error>
			</xsl:if>
			<xsl:if test="not(fpml:swbTradeHeader/fpml:swbClearingClient)">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Missing Clearing Client href element for a bilateral client clearing deal.</text>
				</error>
			</xsl:if>
		</xsl:if>
		<!--If Netting Strings are submitted, test that partyReference/@href references a //fpml:FpML/fpml:party/@id-->
		<xsl:if test="fpml:swbTradeHeader/fpml:swbPartyNettingString">
			<xsl:variable name="NettingParty">
				<xsl:value-of select="fpml:swbTradeHeader/fpml:swbPartyNettingString/fpml:partyReference/@href"/>
			</xsl:variable>
			<xsl:if test="not(//fpml:FpML/fpml:party[@id=$NettingParty])">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** partyReference/@href for nettng String does not reference a valid FpML/party/@id.</text>
				</error>
			</xsl:if>
		</xsl:if>
		<xsl:if test="fpml:swbTradeHeader/fpml:swbPartyCreditAcceptanceToken">
			<xsl:variable name="CreditAcceptanceParty">
				<xsl:value-of select="fpml:swbTradeHeader/fpml:swbPartyCreditAcceptanceToken/fpml:partyReference/@href"/>
			</xsl:variable>
			<xsl:if test="not(//fpml:FpML/fpml:party[@id=$CreditAcceptanceParty])">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** partyReference/@href for credit acceptance token does not reference a valid FpML//party/@id.</text>
				</error>
			</xsl:if>
		</xsl:if>
		<!--If Display LE is specified only for one party on the trade-->
		<xsl:if test="fpml:swbTradeHeader/fpml:swbDisplayPartyLegalEntity">
			<xsl:if test="not(count(fpml:swbTradeHeader/fpml:swbDisplayPartyLegalEntity)=0 or  count(fpml:swbTradeHeader/fpml:swbDisplayPartyLegalEntity)=1)">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>Clearing anonymity can be specified for only one side on the trade.</text>
				</error>
			</xsl:if>
		</xsl:if>
		<!--Test that swbProductTerm element is not present -->
		<xsl:if test="fpml:swbProductTerm">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected swbProductTerm element in this context.</text>
			</error>
		</xsl:if>
		<!--Test for empty swbMessageText element if present-->
		<xsl:if test="fpml:swbMessageText">
			<xsl:if test="fpml:swbMessageText=''">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Empty swbMessageText element.</text>
				</error>
			</xsl:if>
		</xsl:if>
		<!--Test that swbMessageText string length does not exceed 200 characters-->
		<xsl:variable name="messageText">
			<xsl:value-of select="fpml:swbMessageText"/>
		</xsl:variable>
		<xsl:if test="string-length($messageText) &gt; 200">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Invalid swbMessageText string length. Exceeded max length of 200 characters.</text>
			</error>
		</xsl:if>
		<xsl:if test="fpml:SWBML/fpml:swbHeader/fpml:swbStrategyType">
			<!--Test that swbMessageText string only appears on Leg 1 of a strategy trade-->
			<xsl:variable name="LegId">
				<xsl:value-of select="fpml:SWBML/fpml:swbHeader/fpml:swbBrokerLegId"/>
			</xsl:variable>
			<xsl:if test="number($LegId) &gt; 1 and fpml:swbMessageText">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Invalid swbMessageText element. Messages can only be submitted on Leg One of a Strategy Trade.</text>
				</error>
			</xsl:if>
		</xsl:if>
		<!-- Test that swbDeltaCross is not present if product type is 'Share Variance Swap' or 'Index Variance Swap'-->
		<xsl:if test="fpml:swbDeltaCross and ($productType='Share Variance Swap' or $productType='Index Variance Swap')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected swbDeltaCross element encountered in this context. Element must not be present if product type is 'Share Variance Swap' or 'Index Variance Swap'.</text>
			</error>
		</xsl:if>
		<!-- Test that swbDeltaCross is not present if product type is 'Dispersion Variance Swap'-->
		<xsl:if test="fpml:swbDeltaCross and ($productType='Dispersion Variance Swap')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected swbDeltaCross element encountered in this context. Element must not be present if product type is 'Dispersion Variance Swap'.</text>
			</error>
		</xsl:if>
		<!--Test that Independent amount and percentage are exclusive-->
		<xsl:if test="fpml:swbIndependentAmountPercentage and /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:collateral">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** FpML/trade/collateral and swbIndependentAmountPercentage cannot be both present.</text>
			</error>
		</xsl:if>
		<!-- Test that swbVarianceSwapDetails is not present if product type is 'Equity Share Option' or 'Equity Index Option'-->
		<xsl:if test="fpml:swbVarianceSwapDetails and ($productType='Equity Share Option' or $productType='Equity Index Option')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected swbVarianceSwapDetails element encountered in this context. Element must not be present if product type is 'Equity Share Option' or 'Equity Index Option'.</text>
			</error>
		</xsl:if>
		<!-- Test that swbVarianceSwapDetails is not present if product type is 'Dispersion Variance Swap'-->
		<xsl:if test="fpml:swbVarianceSwapDetails and ($productType='Dispersion Variance Swap')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected swbVarianceSwapDetails element encountered in this context. Element must not be present if product type is 'Dispersion Variance Swap'.</text>
			</error>
		</xsl:if>
		<!-- Test that swbDeltaCross is not present if product type is 'Share Dividend Swap' or 'Index Dividend Swap'-->
		<!-- Test that swbDeltaCross is not present for product type 'Equity Dividend Swaps' and brokerConfirmationType 'ISDA2004EquityAmericasInterdealer' -->
		<xsl:choose>
			<xsl:when test="fpml:swbDeltaCross and ($productType='Share Dividend Swap' or $productType='Index Dividend Swap')">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Unexpected swbDeltaCross element encountered in this context. Element must not be present if product type is 'Share Dividend Swap' or 'Index Dividend Swap'.</text>
				</error>
			</xsl:when>
		</xsl:choose>
		<!-- Test that swbVarianceSwapDetails is not present if product type is 'Share Dividend Swap' or 'Index Dividend Swap'-->
		<xsl:if test="fpml:swbVarianceSwapDetails and ($productType='Index Dividend Swap' or $productType='Share Dividend Swap')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected swbVarianceSwapDetails element encountered in this context. Element must not be present if product type is 'Index Dividend Swap' or 'Share Dividend Swap'.</text>
			</error>
		</xsl:if>
		<!-- Test that swbEquityOptionDetails is not present if product type is 'Share Dividend Swap' or 'Index Dividend Swap'-->
		<xsl:if test="fpml:swbEquityOptionDetails and ($productType='Index Dividend Swap' or $productType='Share Dividend Swap')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected swbEquityOptionDetails element encountered in this context. Element must not be present if product type is 'Index Dividend Swap' or 'Share Dividend Swap'.</text>
			</error>
		</xsl:if>
		<!-- Test that swbEquityOptionDetails is not present if product type is 'Dispersion Variance Swap'-->
		<xsl:if test="fpml:swbEquityOptionDetails and ($productType='Dispersion Variance Swap')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected swbEquityOptionDetails element encountered in this context. Element must not be present if product type is 'Dispersion Variance Swap' </text>
			</error>
		</xsl:if>
		<xsl:apply-templates select="fpml:swbVarianceSwapDetails">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<xsl:apply-templates select="fpml:swbDeltaCross">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<xsl:apply-templates select="fpml:swbEquityOptionDetails">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<xsl:apply-templates select="fpml:swbDividendSwapDetails">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<xsl:apply-templates select="fpml:swbDispersionVarianceSwapDetails">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
	</xsl:template>
	<xsl:template match="fpml:swbDispersionVarianceSwapDetails">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!--Test that there are as many swbLegComponentDetails as varianceSwapTransactionSupplement Elements-->
		<xsl:if test="count(fpml:swbLegComponentDetails) != count(//fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:varianceSwapTransactionSupplement/fpml:varianceLeg)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected number of  elements encountered. There must be as many instances of swbLegComponentDetails as there are varianceLegs (<xsl:value-of select="count(fpml:swbLegComponentDetails)"/> found) vs.(<xsl:value-of select="count(//fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:varianceSwapTransactionSupplement/fpml:varianceLeg)"/> found)</text>
			</error>
		</xsl:if>
		<xsl:for-each select="fpml:swbLegComponentDetails">
			<!--Test for empty @id value-->
			<xsl:variable name="varid">
				<xsl:value-of select="@id"/>
			</xsl:variable>
			<xsl:choose>
				<xsl:when test="$varid != ''"/>
				<xsl:otherwise>
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Empty swbLegComponentDetails/@id attribute.</text>
					</error>
				</xsl:otherwise>
			</xsl:choose>
			<!-- Test for missing volatilityStrikePrice -->
			<xsl:if test="not(fpml:volatilityStrikePrice)">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Missing volatilityStrikePrice element in this context.</text>
				</error>
			</xsl:if>
			<!-- Test that volatilityStrikePrice is a valid number and in the range 0.001 to 300.000-->
			<xsl:if test="fpml:volatilityStrikePrice ">
				<xsl:call-template name="isValidNumber">
					<xsl:with-param name="elementName">volatilityStrikePrice</xsl:with-param>
					<xsl:with-param name="elementValue">
						<xsl:value-of select="fpml:volatilityStrikePrice"/>
					</xsl:with-param>
					<xsl:with-param name="minIncl">0.001</xsl:with-param>
					<xsl:with-param name="maxIncl">300.000</xsl:with-param>
					<xsl:with-param name="maxDecs">3</xsl:with-param>
					<xsl:with-param name="context">
						<xsl:value-of select="$newContext"/>
					</xsl:with-param>
				</xsl:call-template>
			</xsl:if>
			<!-- Test that swbExpectedNOverride is a valid boolean element -->
			<xsl:if test="fpml:swbExpectedNOverride">
				<xsl:call-template name="isValidBoolean">
					<xsl:with-param name="elementName">swbExpectedNOverride</xsl:with-param>
					<xsl:with-param name="elementValue">
						<xsl:value-of select="fpml:swbExpectedNOverride"/>
					</xsl:with-param>
					<xsl:with-param name="testNumber"/>
					<xsl:with-param name="context">
						<xsl:value-of select="$newContext"/>
					</xsl:with-param>
				</xsl:call-template>
			</xsl:if>
			<!-- Test that swbComponentWeighting, where present, is a valid number and in the range 0.001 to 100.000-->
			<xsl:if test="fpml:swbComponentWeighting">
				<xsl:call-template name="isValidNumber">
					<xsl:with-param name="elementName">swbComponentWeighting</xsl:with-param>
					<xsl:with-param name="elementValue">
						<xsl:value-of select="fpml:swbComponentWeighting"/>
					</xsl:with-param>
					<xsl:with-param name="minIncl">0.001</xsl:with-param>
					<xsl:with-param name="maxIncl">100.000</xsl:with-param>
					<xsl:with-param name="maxDecs">3</xsl:with-param>
					<xsl:with-param name="context">
						<xsl:value-of select="$newContext"/>
					</xsl:with-param>
				</xsl:call-template>
			</xsl:if>
		</xsl:for-each>
	</xsl:template>
	<xsl:template match="fpml:swbVarianceSwapDetails">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!-- Test for missing volatilityStrikePrice -->
		<xsl:if test="not(fpml:volatilityStrikePrice)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Missing volatilityStrikePrice element in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that volatilityStrikePrice is a valid number and in the range 0.001 to 300.000 when brokerConfirmationType is 'ISDA2007VarianceSwapAsiaExcludingJapan' or 'ISDA2006VarianceSwapJapaneseInterdealer' or 'ISDA2004EquityAmericasInterdealer' -->
		<xsl:if test="fpml:volatilityStrikePrice and ($docsType='ISDA2007VarianceSwapAsiaExcludingJapan' or $docsType='ISDA2006VarianceSwapJapaneseInterdealer' or $docsType='ISDA2004EquityAmericasInterdealer')">
			<xsl:call-template name="isValidNumber">
				<xsl:with-param name="elementName">volatilityStrikePrice</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:volatilityStrikePrice"/>
				</xsl:with-param>
				<xsl:with-param name="minIncl">0.001</xsl:with-param>
				<xsl:with-param name="maxIncl">300.000</xsl:with-param>
				<xsl:with-param name="maxDecs">3</xsl:with-param>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<!-- Test that volatilityStrikePrice is a valid number and in the range 0.01 to 300.00 when brokerConfirmationType is '2005VarianceSwapEuropeanInterdealer' -->
		<xsl:if test="fpml:volatilityStrikePrice and ($docsType='2005VarianceSwapEuropeanInterdealer')">
			<xsl:call-template name="isValidNumber">
				<xsl:with-param name="elementName">volatilityStrikePrice</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:volatilityStrikePrice"/>
				</xsl:with-param>
				<xsl:with-param name="minIncl">0.01</xsl:with-param>
				<xsl:with-param name="maxIncl">300.00</xsl:with-param>
				<xsl:with-param name="maxDecs">2</xsl:with-param>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<!-- Test that swbExpectedNOverride is a valid boolean element -->
		<xsl:if test="fpml:swbExpectedNOverride">
			<xsl:call-template name="isValidBoolean">
				<xsl:with-param name="elementName">swbExpectedNOverride</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:swbExpectedNOverride"/>
				</xsl:with-param>
				<xsl:with-param name="testNumber"/>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<!-- Test that swbSettlementCurrencyVegaNotionalAmount is not present if there is no fxFeature element on the trade -->
		<xsl:if test="fpml:swbSettlementCurrencyVegaNotionalAmount and not (/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:varianceLeg/fpml:equityAmount/fpml:variance/fpml:fxFeature)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected swbSettlementCurrencyVegaNotionalAmount encountered in this context when no fxFeature is present. A settlement currency vega notional is only allowed for trades settling cross currency.</text>
			</error>
		</xsl:if>
		<!-- Test that swbSettlementCurrencyVegaNotionalAmount is present if there is an fxFeature element on the trade and the currency is 'AUD', 'HKD', 'NZD' or 'SGD' -->
		<xsl:choose>
			<xsl:when test="not (fpml:swbSettlementCurrencyVegaNotionalAmount) and  /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:varianceLeg/fpml:equityAmount/fpml:variance/fpml:fxFeature">
				<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:varianceLeg/fpml:equityAmount/fpml:variance/fpml:fxFeature/fpml:referenceCurrency='AUD'">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Missing swbSettlementCurrencyVegaNotionalAmount in this context when currency is AUD. If a normally deliverable currency is traded as non deliverable, swbSettlementCurrencyVegaNotionalAmount is required.</text>
					</error>
				</xsl:if>
				<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:varianceLeg/fpml:equityAmount/fpml:variance/fpml:fxFeature/fpml:referenceCurrency='HKD'">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Missing swbSettlementCurrencyVegaNotionalAmount in this context when currency is HKD. If a normally deliverable currency is traded as non deliverable, swbSettlementCurrencyVegaNotionalAmount is required.</text>
					</error>
				</xsl:if>
				<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:varianceLeg/fpml:equityAmount/fpml:variance/fpml:fxFeature/fpml:referenceCurrency='NZD'">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Missing swbSettlementCurrencyVegaNotionalAmount in this context when currency is NZD. If a normally deliverable currency is traded as non deliverable, swbSettlementCurrencyVegaNotionalAmount is required.</text>
					</error>
				</xsl:if>
				<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:varianceLeg/fpml:equityAmount/fpml:variance/fpml:fxFeature/fpml:referenceCurrency='SGD'">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Missing swbSettlementCurrencyVegaNotionalAmount in this context when currency is SGD. If a normally deliverable currency is traded as non deliverable, swbSettlementCurrencyVegaNotionalAmount is required.</text>
					</error>
				</xsl:if>
			</xsl:when>
		</xsl:choose>
		<!-- Test that swbSettlementCurrencyVegaNotionalAmount is a valid number and in the range 0.01 to 9,999,999,999.99 -->
		<xsl:if test="fpml:swbSettlementCurrencyVegaNotionalAmount">
			<xsl:call-template name="isValidNumber">
				<xsl:with-param name="elementName">swbSettlementCurrencyVegaNotionalAmount</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:swbSettlementCurrencyVegaNotionalAmount"/>
				</xsl:with-param>
				<xsl:with-param name="minIncl">0.01</xsl:with-param>
				<xsl:with-param name="maxIncl">9999999999.99</xsl:with-param>
				<xsl:with-param name="maxDecs">2</xsl:with-param>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<!-- Test that swbVegaFxSpotRate is not present if there is no fxFeature element on the trade -->
		<xsl:if test="fpml:swbVegaFxSpotRate and not (/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:varianceLeg/fpml:equityAmount/fpml:variance/fpml:fxFeature)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected swbVegaFxSpotRate encountered in this context when no fxFeature is present. A vega spot rate is only allowed for trades settling cross currency.</text>
			</error>
		</xsl:if>
		<!-- Test that swbVegaFxSpotRate is present if there is an fxFeature element on the trade and the currency is 'AUD', 'HKD', 'NZD' or 'SGD' -->
		<xsl:choose>
			<xsl:when test="not (fpml:swbVegaFxSpotRate) and /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:varianceLeg/fpml:equityAmount/fpml:variance/fpml:fxFeature">
				<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:varianceLeg/fpml:equityAmount/fpml:variance/fpml:fxFeature/fpml:referenceCurrency='AUD'">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Missing swbVegaFxSpotRate in this context when currency is AUD. If a normally deliverable currency is traded as non deliverable, swbVegaFxSpotRate is required.</text>
					</error>
				</xsl:if>
				<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:varianceLeg/fpml:equityAmount/fpml:variance/fpml:fxFeature/fpml:referenceCurrency='HKD'">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Missing swbVegaFxSpotRate in this context when currency is HKD. If a normally deliverable currency is traded as non deliverable, swbVegaFxSpotRate is required.</text>
					</error>
				</xsl:if>
				<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:varianceLeg/fpml:equityAmount/fpml:variance/fpml:fxFeature/fpml:referenceCurrency='NZD'">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Missing swbVegaFxSpotRate in this context when currency is NZD. If a normally deliverable currency is traded as non deliverable, swbVegaFxSpotRate is required.</text>
					</error>
				</xsl:if>
				<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:varianceLeg/fpml:equityAmount/fpml:variance/fpml:fxFeature/fpml:referenceCurrency='SGD'">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Missing swbVegaFxSpotRate in this context when currency is SGD. If a normally deliverable currency is traded as non deliverable, swbVegaFxSpotRate is required.</text>
					</error>
				</xsl:if>
			</xsl:when>
		</xsl:choose>
		<!-- Test that swbVegaFxSpotRate is a valid number and in the range 0.000001 to 9,999.999999 -->
		<xsl:if test="fpml:swbVegaFxSpotRate">
			<xsl:call-template name="isValidNumber">
				<xsl:with-param name="elementName">swbVegaFxSpotRate</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:swbVegaFxSpotRate"/>
				</xsl:with-param>
				<xsl:with-param name="minIncl">0.000001</xsl:with-param>
				<xsl:with-param name="maxIncl">9999.999999</xsl:with-param>
				<xsl:with-param name="maxDecs">6</xsl:with-param>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<!--Test that fxSpotRateSource element is not present when swbFxDeterminationMethod is 'AsSpecifiedInMasterConfirmation'-->
		<xsl:if test="//fpml:fxFeature//fpml:fxSpotRateSource and (//fpml:swbExtendedTradeDetails/fpml:swbVarianceSwapDetails/fpml:swbFxDeterminationMethod = 'AsSpecifiedInMasterConfirmation')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected fxSpotRateSource element encountered in this context. Element must not be present when swbFxDeterminationMethod is 'AsSpecifiedInMasterConfirmation'</text>
			</error>
		</xsl:if>
	</xsl:template>
	<xsl:template match="fpml:swbDeltaCross">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!--Test that buyerPartyReference/@href is equal to //FpML/trade/equityOptionTransactionSupplement/buyerPartyReference/@href or //FpML/trade/equityOptionTransactionSupplement/sellerPartyReference/@href-->
		<xsl:choose>
			<xsl:when test="fpml:buyerPartyReference/@href=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:buyerPartyReference/@href"/>
			<xsl:when test="fpml:buyerPartyReference/@href=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:sellerPartyReference/@href"/>
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Invalid buyerPartyReference/@href attribute value. Value = '<xsl:value-of select="fpml:buyerPartyReference/@href"/>'.</text>
				</error>
			</xsl:otherwise>
		</xsl:choose>
		<!--Test that sellerPartyReference/@href is equal to //FpML/trade/equityOptionTransactionSupplement/sellerPartyReference/@href or //FpML/trade/equityOptionTransactionSupplement/sellerPartyReference/@href-->
		<xsl:choose>
			<xsl:when test="fpml:sellerPartyReference/@href=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:buyerPartyReference/@href"/>
			<xsl:when test="fpml:sellerPartyReference/@href=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:sellerPartyReference/@href"/>
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Invalid sellerPartyReference/@href attribute value. Value = '<xsl:value-of select="fpml:sellerPartyReference/@href"/>'.</text>
				</error>
			</xsl:otherwise>
		</xsl:choose>
		<!--Test that buyerPartyReference/@href and sellerPartyReference/@href are not the same-->
		<xsl:if test="fpml:buyerPartyReference/@href = fpml:sellerPartyReference/@href">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** buyerPartyReference/@href and sellerPartyReference/@href values are the same.</text>
			</error>
		</xsl:if>
		<!--Test that equity element is present if product type is 'Equity Share Option'-->
		<xsl:if test="not(fpml:equity) and $productType = 'Equity Share Option'">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Missing equity element when product type is 'Equity Share Option'.</text>
			</error>
		</xsl:if>
		<!--Test that equity/instrumentId element is equal to //FpML/trade/equityOptionTransactionSupplement/underlyer/singleUnderlyer/equity/instrumentId if productType is equal to 'Equity Share Option'-->
		<xsl:if test="$productType = 'Equity Share Option'">
			<xsl:if test="not(fpml:equity/fpml:instrumentId = //fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:underlyer/fpml:singleUnderlyer/fpml:equity/fpml:instrumentId)">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** The equity/instrumentId must equal the //FpML/trade/equityOptionTransactionSupplement/underlyer/singleUnderlyer/equity/instrumentId.</text>
				</error>
			</xsl:if>
		</xsl:if>
		<!--Test that the equity tag on DeltaCross should only be available for Equity Options-->
		<xsl:if test="fpml:equity and not($productType = 'Equity Share Option')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** The swbDeltaCross/equity should only be present for Share Options.</text>
			</error>
		</xsl:if>
		<!--Test that the future tag on DeltaCross should only be available for Index Options-->
		<xsl:if test="fpml:future and not($productType = 'Equity Index Option')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** The swbDeltaCross/future should only be present for Index Options.</text>
			</error>
		</xsl:if>
		<xsl:apply-templates select="fpml:equity|fpml:future">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<xsl:apply-templates select="fpml:swbPrice">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<!--Test that swbQuantity is a valid number and in the range 0 to 9,999,999,999.9999-->
		<xsl:call-template name="isValidNumber">
			<xsl:with-param name="elementName">swbQuantity</xsl:with-param>
			<xsl:with-param name="elementValue">
				<xsl:value-of select="fpml:swbQuantity"/>
			</xsl:with-param>
			<xsl:with-param name="minIncl">0</xsl:with-param>
			<xsl:with-param name="maxIncl">9999999999.9999</xsl:with-param>
			<xsl:with-param name="maxDecs">4</xsl:with-param>
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:call-template>
		<!--Test that swbDelta is a valid number and in the range 0 to 99.9999999 -->
		<xsl:if test="fpml:swbDelta">
			<xsl:call-template name="isValidNumber">
				<xsl:with-param name="elementName">swbDelta</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:swbDelta"/>
				</xsl:with-param>
				<xsl:with-param name="minIncl">0</xsl:with-param>
				<xsl:with-param name="maxIncl">99.9999999</xsl:with-param>
				<xsl:with-param name="maxDecs">7</xsl:with-param>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<!--Test that swbOffshoreCross element is not present unless the brokerConfirmationType is 'ISDA2005EquityAsiaExcludingJapanInterdealer' or 'ISDA2008EquityAsiaExcludingJapan' or 'EquityOptionAEJPrivate' and product type is 'Equity Share Option'-->
		<xsl:if test="fpml:swbOffshoreCross and not(($docsType='ISDA2005EquityAsiaExcludingJapanInterdealer' or $docsType='ISDA2008EquityAsiaExcludingJapan' or $docsType='EquityOptionAEJPrivate') and $productType = 'Equity Share Option')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected swbOffshoreCross in this context when brokerConfirmation type is '<xsl:value-of select="$docsType"/>' and product is 'Equity Share Option'. This element may only be used with 'ISDA2005EquityAsiaExcludingJapanInterdealer' or 'ISDA2008EquityAsiaExcludingJapan' or 'EquityOptionAEJPrivate' Share Options.</text>
			</error>
		</xsl:if>
		<!--Test that swbOffshoreCross/swbOffshoreCrossLocation contains a valid business centre code when brokerConfirmationType is 'ISDA2005EquityAsiaExcludingJapanInterdealer' or 'ISDA2008EquityAsiaExcludingJapan' or 'EquityOptionAEJPrivate'-->
		<xsl:if test="fpml:swbOffshoreCross and  ($docsType='ISDA2005EquityAsiaExcludingJapanInterdealer' or $docsType='ISDA2008EquityAsiaExcludingJapan' or $docsType='EquityOptionAEJPrivate')">
			<xsl:call-template name="isValidBusinessCenter">
				<xsl:with-param name="elementName">swbOffshoreCrossLocation</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:swbOffshoreCross/fpml:swbOffshoreCrossLocation"/>
				</xsl:with-param>
				<xsl:with-param name="assetClass">
					<xsl:value-of select="$assetClass"/>
				</xsl:with-param>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<!-- Test that swbCrossExchangeId is present only for productType 'Equity Share Option', brokerConfirmationType 'ISDA2004EquityAmericasInterdealer' or 'ISDA2008EquityAmericas' or 'ISDA2009EquityAmericas' or 'EquityOptionAmericasPrivate' and currency 'USD'  -->
		<!--[NOTE] Is this correct? EMEA not added for now -->
		<xsl:if test="not($docsType='ISDA2010EquityEMEAInterdealer' or $docsType='EquityOptionEMEAPrivate') ">
			<xsl:if test="fpml:swbCrossExchangeId and not($productType='Equity Share Option' and ($docsType='ISDA2004EquityAmericasInterdealer' or $docsType='ISDA2008EquityAmericas' or $docsType='ISDA2009EquityAmericas'  or $docsType='EquityOptionAmericasPrivate' ) and //fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:equityPremium/fpml:paymentAmount/fpml:currency='USD')">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Unexpected swbCrossExchangeId in this context. This element may only be used for product type 'Equity Share Options', brokerConfirmationType 'ISDA2004EquityAmericasInterdealer' or 'ISDA2008EquityAmericas'  or 'ISDA2009EquityAmericas' or 'EquityOptionAmericasPrivate' and currency 'USD' </text>
				</error>
			</xsl:if>
		</xsl:if>
		<!--Test that swbDeltaOptionQuantity is a valid number and in the range 0 to 999999999 -->
		<xsl:if test="fpml:swbDeltaOptionQuantity">
			<xsl:call-template name="isValidNumber">
				<xsl:with-param name="elementName">swbDeltaOptionQuantity</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:swbDeltaOptionQuantity"/>
				</xsl:with-param>
				<xsl:with-param name="minIncl">1</xsl:with-param>
				<xsl:with-param name="maxIncl">99999999999</xsl:with-param>
				<xsl:with-param name="maxDecs">0</xsl:with-param>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
			<xsl:if test="not(//fpml:SWBML/fpml:swbHeader/fpml:swbStrategyType)">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Unexpected Delta Option Quantity found in this context. Not expected for non-Strategy trades.</text>
				</error>
			</xsl:if>
		</xsl:if>
	</xsl:template>
	<xsl:template match="fpml:swbEquityOptionDetails">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<xsl:if test="fpml:swbDefaultSettlementMethod">
			<xsl:call-template name="isValidDefaultSettlementMethod">
				<xsl:with-param name="elementName">swbDefaultSettlementMethod</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:swbDefaultSettlementMethod"/>
				</xsl:with-param>
				<xsl:with-param name="testNumber"/>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<xsl:if test="fpml:swbSettlementPriceDefaultElection">
			<xsl:call-template name="isValidSettlementPriceDefaultElectionMethod">
				<xsl:with-param name="elementName">SettlementPriceDefaultElection</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:swbSettlementPriceDefaultElection"/>
				</xsl:with-param>
				<xsl:with-param name="testNumber"/>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<!-- Test that Settlement Price Default Election is only present where the DocsType is 'ISDA2005EquityAsiaExcludingJapanInterdealer' or 'ISDA2008EquityAsiaExcludingJapan' -->
		<xsl:if test="(fpml:swbSettlementPriceDefaultElection) and not($docsType='ISDA2008EquityAsiaExcludingJapan') and not($docsType='ISDA2005EquityAsiaExcludingJapanInterdealer')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Settlement Price Default Election should only be supplied where Docs Type is 'ISDA2005EquityAsiaExcludingJapanInterdealer' or 'ISDA2008EquityAsiaExcludingJapan' .</text>
			</error>
		</xsl:if>
		<!-- Test that Settlement Price Default Election is only present when product type is 'Equity Share Option' -->
		<xsl:if test="(fpml:swbSettlementPriceDefaultElection and $productType!='Equity Share Option')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Settlement Price Default Election should only be supplied where product type is Equity Share Option.</text>
			</error>
		</xsl:if>
		<!--Test that Settlement Price Default Election is only present when equityExercise/settlementCurrency is a non-deliverable currency -->
		<xsl:if test="(fpml:swbSettlementPriceDefaultElection) and (($docsType = 'ISDA2008EquityAsiaExcludingJapan') or ($docsType = 'ISDA2005EquityAsiaExcludingJapanInterdealer'))">
			<xsl:choose>
				<xsl:when test="//fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:equityExercise/fpml:settlementCurrency = 'USD'"/>
				<xsl:otherwise>
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Settlement Price Default Election can only be present when equityExercise/settlementCurrency is a non-deliverable currency and docsType is 'ISDA2005EquityAsiaExcludingJapanInterdealer' or 'ISDA2008EquityAsiaExcludingJapan'.</text>
					</error>
				</xsl:otherwise>
			</xsl:choose>
		</xsl:if>
		<!--Test that swbReferenceFXRate is a valid number and in the range 0 to 99999.999999-->
		<xsl:if test="fpml:swbReferenceFXRate">
			<xsl:call-template name="isValidNumber">
				<xsl:with-param name="elementName">swbReferenceFXRate</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:swbReferenceFXRate"/>
				</xsl:with-param>
				<xsl:with-param name="minIncl">0</xsl:with-param>
				<xsl:with-param name="maxIncl">99999.999999</xsl:with-param>
				<xsl:with-param name="maxDecs">6</xsl:with-param>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<xsl:if test="(not //fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:fxFeature/fpml:composite or not //fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:fxFeature/fpml:crossCurrency or not //fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:fxFeature/fpml:quanto) and fpml:swbReferenceFXRate">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected swReferenceFXRate provided - Not expected for Vanilla Trades.</text>
			</error>
		</xsl:if>
		<xsl:if test="(not //fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEquityOptionDetails/fpml:swbEquityOptionPercentInput) and fpml:swbReferenceFXRate">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected swReferenceFXRate provided - Not expected for non percent input Trades.</text>
			</error>
		</xsl:if>
		<xsl:if test="fpml:swbEquityOptionPercentInput">
			<xsl:apply-templates select="fpml:swbEquityOptionPercentInput">
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:apply-templates>
		</xsl:if>
		<xsl:if test="fpml:swbAveragingDates">
			<xsl:apply-templates select="fpml:swbAveragingDates">
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:apply-templates>
		</xsl:if>
	</xsl:template>
	<xsl:template match="fpml:swbDividendSwapDetails">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!-- Test that if swbSplitCollateral is present then so is fpml:collateral -->
		<xsl:if test="fpml:swbSplitCollateral and not (/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:collateral)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Missing fpml:collateral sequence, expected in this context</text>
			</error>
		</xsl:if>
		<!-- Test that if swbSplitCollateral is present then so is swbBreakoutTrade -->
		<xsl:if test="fpml:swbSplitCollateral and not (/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbDividendSwapDetails/fpml:swbBreakOutTrade)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Missing swbBreakOutTrade element, expected in this context</text>
			</error>
		</xsl:if>
	</xsl:template>
	<xsl:template match="fpml:swbEquityOptionPercentInput">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!--Test that  pricePerOption/amount has a value for % input options-->
		<xsl:if test="not(//fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:equityPremium/fpml:pricePerOption/fpml:amount)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Missing Price element. You must supply pricePerOption/amount for % input trades. Required in this context.</text>
			</error>
		</xsl:if>
		<!--Test that swbPremiumPercentage has a value for % input options-->
		<xsl:if test="not($docsType = 'ISDA2008EquityJapanese')">
			<xsl:if test="not(/fpml:SWBML//fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEquityOptionDetails/fpml:swbEquityOptionPercentInput/fpml:swbPremiumPercentage)">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Missing element. You must supply swbPremiumPercentage for % input trades. Required in this context.</text>
				</error>
			</xsl:if>
		</xsl:if>
		<!--Test that paymentAmount/amount  has a value for % input options-->
		<xsl:if test="not (//fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:equityPremium/fpml:paymentAmount/fpml:amount) ">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Missing element. You must supply paymentAmount/amount for % input trades. Required in this context.</text>
			</error>
		</xsl:if>
		<!--Test that swbStrikePercentage has a value for % input options where the trade is not forward starting-->
		<xsl:if test="not(/fpml:SWBML//fpml:swbStructuredTradeDetails//fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:strike/fpml:strikePercentage)">
			<xsl:if test="not(/fpml:SWBML//fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEquityOptionDetails/fpml:swbEquityOptionPercentInput/fpml:swbStrikePercentage)">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Missing element. You must supply swbStrikePercentage for % input trades. Required in this context.</text>
				</error>
			</xsl:if>
		</xsl:if>
		<!--Test that docs type is valid for percentage input options-->
		<xsl:if test="not ($docsType = 'ISDA2005EquityJapaneseInterdealer' or $docsType = 'ISDA2008EquityJapanese' or $docsType = 'ISDA2005EquityAsiaExcludingJapanInterdealer' or $docsType = 'ISDA2008EquityAsiaExcludingJapan' or $docsType = 'EquityOptionAEJPrivate' )">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected swbEquityOptionPercentInput element encountered in this context. Element must not be present if product is not on a Japanese or AEJ Underlier. Value = '<xsl:value-of select="$docsType"/>'</text>
			</error>
		</xsl:if>
		<!--Test that  product type for percentage input options is equal to 'Equity Index Option' or 'Equity Share Option'-->
		<xsl:if test="not ($productType!='Equity Index Option' or $productType!='Equity Share Option')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected swbEquityOptionPercentInput element encountered in this context. Element must not be present if product is not an Equity Index Option or Equity Share Option.</text>
			</error>
		</xsl:if>
		<!-- Test that swHedgeLevel is present -->
		<xsl:if test="not(fpml:swbHedgeLevel)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Missing swbHedgeLevel element encountered in this context. Element must be present if swbEquityOptionPercentInput is present.</text>
			</error>
		</xsl:if>
		<!--Test that swbHedgeLevel is a valid number and in the range 0.000001 to 999,999.99999-->
		<xsl:call-template name="isValidNumber">
			<xsl:with-param name="elementName">swbHedgeLevel</xsl:with-param>
			<xsl:with-param name="elementValue">
				<xsl:value-of select="fpml:swbHedgeLevel"/>
			</xsl:with-param>
			<xsl:with-param name="minIncl">0.000001</xsl:with-param>
			<xsl:with-param name="maxIncl">9999999.999999</xsl:with-param>
			<xsl:with-param name="maxDecs">6</xsl:with-param>
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:call-template>
		<!--Test that swBasis is only supplied for index options-->
		<xsl:if test="$productType = 'Equity Share Option'">
			<xsl:if test="fpml:swbBasis or fpml:swbImpliedLevel">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** swbBasis should only be specified on Index Options.</text>
				</error>
			</xsl:if>
		</xsl:if>
		<!--Test that swImpliedLevel is only supplied for index options-->
		<xsl:if test="$productType = 'Equity Share Option'">
			<xsl:if test="fpml:swbImpliedLevel">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** swbImpliedLevel should only be specified on Index Options.</text>
				</error>
			</xsl:if>
		</xsl:if>
		<!--Test that swbBasis is a valid number and in the range -9999999.999999 to 999,999.99999-->
		<xsl:if test="fpml:swbBasis">
			<xsl:call-template name="isValidNumber">
				<xsl:with-param name="elementName">swbBasis</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:swbBasis"/>
				</xsl:with-param>
				<xsl:with-param name="minIncl">-9999999.999999</xsl:with-param>
				<xsl:with-param name="maxIncl">9999999.999999</xsl:with-param>
				<xsl:with-param name="maxDecs">6</xsl:with-param>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<!--Test that swbImpliedLevel is a valid number and in the range 0.000001 to 999,999.99999-->
		<xsl:if test="fpml:swbImpliedLevel">
			<xsl:call-template name="isValidNumber">
				<xsl:with-param name="elementName">swbImpliedLevel</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:swbImpliedLevel"/>
				</xsl:with-param>
				<xsl:with-param name="minIncl">0.000001</xsl:with-param>
				<xsl:with-param name="maxIncl">9999999.999999</xsl:with-param>
				<xsl:with-param name="maxDecs">6</xsl:with-param>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<!--Test that swbPremiumPercentage is a valid number and in the range 0 to 9999999.9999999-->
		<xsl:if test="fpml:swbPremiumPercentage">
			<xsl:call-template name="isValidNumber">
				<xsl:with-param name="elementName">swbPremiumPercentage</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:swbPremiumPercentage"/>
				</xsl:with-param>
				<xsl:with-param name="minIncl">0</xsl:with-param>
				<xsl:with-param name="maxIncl">9999999.9999999</xsl:with-param>
				<xsl:with-param name="maxDecs">7</xsl:with-param>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<!--Test that swbStrikePercentage is a valid number and in the range 0 to 99.9999999-->
		<xsl:if test="fpml:swbStrikePercentage">
			<xsl:call-template name="isValidNumber">
				<xsl:with-param name="elementName">swbStrikePercentage</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:swbStrikePercentage"/>
				</xsl:with-param>
				<xsl:with-param name="minIncl">0</xsl:with-param>
				<xsl:with-param name="maxIncl">99.9999999</xsl:with-param>
				<xsl:with-param name="maxDecs">7</xsl:with-param>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<!--Test that, if supplied swbNotional/currency is equal to 'USD'-->
		<xsl:if test="fpml:swbNotional">
			<xsl:if test="not(/fpml:SWBML//fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEquityOptionDetails/fpml:swbEquityOptionPercentInput/fpml:swbNotional/fpml:currency='USD')">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Unexpected Currency found in this context Currency must be 'USD' in this context. </text>
				</error>
			</xsl:if>
		</xsl:if>
		<!--Test that, if supplied swbNotional/amount is a valid number and in the range 0 to 9999999999999.99-->
		<xsl:if test="fpml:swbNotional">
			<xsl:call-template name="isValidNumber">
				<xsl:with-param name="elementName">swbNotional</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:swbNotional/fpml:amount"/>
				</xsl:with-param>
				<xsl:with-param name="minIncl">0</xsl:with-param>
				<xsl:with-param name="maxIncl">9999999999999.99</xsl:with-param>
				<xsl:with-param name="maxDecs">2</xsl:with-param>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
	</xsl:template>
	<xsl:template match="fpml:swbAveragingDates">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!-- Test that fpml:feature element is present -->
		<xsl:if test="not(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:feature)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Expected fpml:feature element not encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that swbAveragingFrequency element is present -->
		<xsl:if test="not(fpml:swbAveragingFrequency)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Expected swbAveragingFrequency element not encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that swbAveragingFrequency element is equal to 'Custom' -->
		<xsl:if test="not(fpml:swbAveragingFrequency ='Custom')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>***Averaging Frequency must be equal to 'Custom' in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that swbAveragingStart element is present -->
		<xsl:if test="not(fpml:swbAveragingStart)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** ExpectedswbAveragingStart element not encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that swbAveragingEnd element is present -->
		<xsl:if test="not(fpml:swbAveragingEnd)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** ExpectedswbAveragingEnd element not encountered in this context.</text>
			</error>
		</xsl:if>
	</xsl:template>
	<xsl:template match="fpml:swbPrice">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!-- EMEA or Europe Option does not use the FpMlL fxFeature in this context -->
		<xsl:if test="not($docsType='ISDA2010EquityEMEAInterdealer' or $docsType='EquityOptionEMEAPrivate' or $docsType='2004EquityEuropeanInterdealer' or $docsType='ISDA2007EquityEuropean' or $docsType='EquityOptionEuropePrivate')">
			<!--Test that currency is equal to equityPremium/paymentAmount/currency when option is Vanilla settled-->
			<xsl:if test="not($docsType = 'ISDA2008EquityJapanese')">
				<xsl:if test="not(fpml:currency = //fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:equityPremium/fpml:paymentAmount/fpml:currency) and not(//fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:fxFeature)">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** The currency must equal equityPremium/paymentAmount/currency when option is Vanilla settled.</text>
					</error>
				</xsl:if>
			</xsl:if>
			<!-- Test that currency is equal to fxFeature/referenceCurrency when option is not Vanilla settled-->
			<xsl:if test="not(fpml:currency = //fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:fxFeature/fpml:referenceCurrency) and //fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:fxFeature">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** The currency must equal fxFeature/referenceCurrency when option is not Vanilla settled.</text>
				</error>
			</xsl:if>
		</xsl:if>
		<!--Test that amount is a valid number and in the range 0.00001 to 9,999.99999 when product type is 'Equity Share Option' and brokerConfirmationType is '2004EquityEuropeanInterdealer' or 'ISDA2007EquityEuropean' or 'EquityOptionEuropePrivate' or 'ISDA2004EquityAmericasInterdealer' or 'ISDA2008EquityAmericas' or 'ISDA2009EquityAmericas'  or 'EquityOptionAmericasPrivate' or 'ISDA2010EquityEMEAInterdealer' or 'EquityOptionEMEAPrivate'-->
		<!--Test that amount is a valid number and in the range 0.00001 to 999,999,999.99999 when product type is 'Equity Share Option' and brokerConfirmationType is 'ISDA2005EquityJapaneseInterdealer' or 'ISDA2008EquityJapanese' or 'ISDA2005EquityAsiaExcludingJapanInterdealer' or 'ISDA2008EquityAsiaExcludingJapan' or 'EquityOptionAEJPrivate'-->
		<xsl:if test="$productType = 'Equity Share Option'">
			<xsl:choose>
				<xsl:when test="$docsType='2004EquityEuropeanInterdealer' or $docsType='ISDA2007EquityEuropean' or $docsType='EquityOptionEuropePrivate' or $docsType='ISDA2004EquityAmericasInterdealer' or $docsType='ISDA2008EquityAmericas' or $docsType='ISDA2009EquityAmericas' or $docsType='EquityOptionAmericasPrivate' or $docsType='ISDA2010EquityEMEAInterdealer' or $docsType='EquityOptionEMEAPrivate' ">
					<xsl:call-template name="isValidNumber">
						<xsl:with-param name="elementName">amount</xsl:with-param>
						<xsl:with-param name="elementValue">
							<xsl:value-of select="fpml:amount"/>
						</xsl:with-param>
						<xsl:with-param name="minIncl">0.00001</xsl:with-param>
						<xsl:with-param name="maxIncl">9999.99999</xsl:with-param>
						<xsl:with-param name="maxDecs">5</xsl:with-param>
						<xsl:with-param name="context">
							<xsl:value-of select="$newContext"/>
						</xsl:with-param>
					</xsl:call-template>
				</xsl:when>
				<xsl:when test="$docsType='ISDA2005EquityJapaneseInterdealer' or $docsType = 'ISDA2008EquityJapanese' or $docsType='ISDA2005EquityAsiaExcludingJapanInterdealer' or $docsType='ISDA2008EquityAsiaExcludingJapan' or $docsType='EquityOptionAEJPrivate'">
					<xsl:call-template name="isValidNumber">
						<xsl:with-param name="elementName">amount</xsl:with-param>
						<xsl:with-param name="elementValue">
							<xsl:value-of select="fpml:amount"/>
						</xsl:with-param>
						<xsl:with-param name="minIncl">0.00001</xsl:with-param>
						<xsl:with-param name="maxIncl">999999999.99999</xsl:with-param>
						<xsl:with-param name="maxDecs">5</xsl:with-param>
						<xsl:with-param name="context">
							<xsl:value-of select="$newContext"/>
						</xsl:with-param>
					</xsl:call-template>
				</xsl:when>
				<xsl:otherwise>
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Empty or invalid brokerConfirmationType element. Value = '<xsl:value-of select="$docsType"/>'.</text>
					</error>
				</xsl:otherwise>
			</xsl:choose>
		</xsl:if>
		<!--Test that amount is a valid number and in the range 0.00001 to 999,999,999.99999 when product type is 'Equity Index Option'-->
		<xsl:if test="$productType='Equity Index Option'">
			<xsl:call-template name="isValidNumber">
				<xsl:with-param name="elementName">amount</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:amount"/>
				</xsl:with-param>
				<xsl:with-param name="minIncl">0.00001</xsl:with-param>
				<xsl:with-param name="maxIncl">999999999.99999</xsl:with-param>
				<xsl:with-param name="maxDecs">5</xsl:with-param>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
	</xsl:template>
	<xsl:template match="fpml:tradeHeader">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!--Test that there are two partyTradeIdentifier child elements-->
		<xsl:if test="count(fpml:partyTradeIdentifier) != 2">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected number of partyTradeIdentifier child elements encountered. Exactly 2 expected.</text>
			</error>
		</xsl:if>
		<xsl:apply-templates select="fpml:partyTradeIdentifier">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<xsl:apply-templates select="fpml:partyTradeInformation">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
	</xsl:template>
	<xsl:template match="fpml:partyTradeIdentifier">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>]</xsl:variable>
		<!--Test that partyReference/@href is equal to //FpML/trade/equityOptionTransactionSupplement/buyerPartyReference/@href or //FpML/trade/equityOptionTransactionSupplement/sellerPartyReference/@href if product type is 'Equity Share Option' or 'Equity Index Option'-->
		<xsl:if test="$productType = 'Equity Share Option' or $productType = 'Equity Index Option'">
			<xsl:choose>
				<xsl:when test="fpml:partyReference/@href=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:buyerPartyReference/@href"/>
				<xsl:when test="fpml:partyReference/@href=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:sellerPartyReference/@href"/>
				<xsl:otherwise>
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Invalid partyReference/@href attribute value. Value = '<xsl:value-of select="fpml:partyReference/@href"/>'.</text>
					</error>
				</xsl:otherwise>
			</xsl:choose>
		</xsl:if>
		<!--Test that partyReference/@href is equal to //FpML/trade/equitySwapTransactionSupplement/buyerPartyReference/@href or //FpML/trade/equitySwapTransactionSupplement/sellerPartyReference/@href if product type is 'Share Variance Swap' or 'Index Variance Swap'-->
		<xsl:if test="$productType = 'Share Variance Swap' or $productType = 'Index Variance Swap'">
			<xsl:choose>
				<xsl:when test="fpml:partyReference/@href=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:buyerPartyReference/@href"/>
				<xsl:when test="fpml:partyReference/@href=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:sellerPartyReference/@href"/>
				<xsl:otherwise>
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Invalid partyReference/@href attribute value. Value = '<xsl:value-of select="fpml:partyReference/@href"/>'.</text>
					</error>
				</xsl:otherwise>
			</xsl:choose>
		</xsl:if>
		<!--Test for missing or empty tradeId/@tradeIdScheme attribute-->
		<xsl:variable name="tradeIdScheme">
			<xsl:value-of select="fpml:tradeId/@tradeIdScheme"/>
		</xsl:variable>
		<xsl:if test="$tradeIdScheme=''">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Missing or empty tradeId/@tradeIdScheme attribute.</text>
			</error>
		</xsl:if>
		<!--Test for empty tradeId-->
		<xsl:variable name="tradeId">
			<xsl:value-of select="fpml:tradeId"/>
		</xsl:variable>
		<xsl:if test="$tradeId=''">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Empty tradeId element.</text>
			</error>
		</xsl:if>
		<!--Test that linkId element is not present-->
		<xsl:if test="fpml:linkId">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected linkId element encountered in this context.</text>
			</error>
		</xsl:if>
	</xsl:template>
	<xsl:template match="fpml:partyTradeInformation">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>]</xsl:variable>
		<!--Test that partyReference/@href is equal to //FpML/trade/equityOptionTransactionSupplement/buyerPartyReference/@href or //FpML/trade/equityOptionTransactionSupplement/sellerPartyReference/@href if product type is 'Equity Share Option' or 'Equity Index Option'-->
		<xsl:if test="$productType = 'Equity Share Option' or $productType = 'Equity Index Option'">
			<xsl:choose>
				<xsl:when test="fpml:partyReference/@href=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:buyerPartyReference/@href"/>
				<xsl:when test="fpml:partyReference/@href=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:sellerPartyReference/@href"/>
				<xsl:otherwise>
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Invalid partyReference/@href attribute value. Value = '<xsl:value-of select="fpml:partyReference/@href"/>'.</text>
					</error>
				</xsl:otherwise>
			</xsl:choose>
		</xsl:if>
		<!--Test that partyReference/@href is equal to //FpML/trade/equitySwapTransactionSupplement/buyerPartyReference/@href or //FpML/trade/equitySwapTransactionSupplement/sellerPartyReference/@href if product type is 'Share Variance Swap' or 'Index Variance Swap'-->
		<xsl:if test="$productType = 'Share Variance Swap' or $productType = 'Index Variance Swap'">
			<xsl:choose>
				<xsl:when test="fpml:partyReference/@href=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:buyerPartyReference/@href"/>
				<xsl:when test="fpml:partyReference/@href=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:sellerPartyReference/@href"/>
				<xsl:otherwise>
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Invalid partyReference/@href attribute value. Value = '<xsl:value-of select="fpml:partyReference/@href"/>'.</text>
					</error>
				</xsl:otherwise>
			</xsl:choose>
		</xsl:if>
		<!--Test for empty trader element if present-->
		<xsl:if test="fpml:trader">
			<xsl:if test="fpml:trader=''">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Empty trader element.</text>
				</error>
			</xsl:if>
		</xsl:if>
	</xsl:template>
	<xsl:template match="fpml:adjustableDate">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!-- Test that unadjustedDate is a valid date where appropriate -->
		<xsl:variable name="dateValidationApplicable">
			<xsl:choose>
				<xsl:when test="$docsType = 'ISDA2009EquityAmericas' and ($productType='Equity Share Option' or $productType='Equity Index Option') ">true</xsl:when>
				<xsl:when test="$docsType = 'EquityOptionAmericasPrivate' and ($productType='Equity Share Option' or $productType='Equity Index Option') ">true</xsl:when>
				<xsl:when test="$docsType = 'ISDA2010EquityEMEAInterdealer' ">true</xsl:when>
				<xsl:when test="$docsType = 'EquityOptionEMEAPrivate' ">true</xsl:when>
				<xsl:otherwise>false</xsl:otherwise>
			</xsl:choose>
		</xsl:variable>
		<xsl:if test="$dateValidationApplicable = 'true' ">
			<xsl:call-template name="isValidDate">
				<xsl:with-param name="elementName">unadjustedDate</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:unadjustedDate"/>
				</xsl:with-param>
				<xsl:with-param name="testNumber"/>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<xsl:apply-templates select="fpml:dateAdjustments">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
	</xsl:template>
	<xsl:template match="fpml:party">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>]</xsl:variable>
		<!--Test for missing partyId-->
		<xsl:if test="not(fpml:partyId)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Missing partyId element.</text>
			</error>
		</xsl:if>
		<!--Test for empty partyName if present-->
		<xsl:variable name="partyName">
			<xsl:value-of select="fpml:partyName"/>
		</xsl:variable>
		<xsl:if test="fpml:partyName">
			<xsl:if test="$partyName=''">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Empty partyName element.</text>
				</error>
			</xsl:if>
		</xsl:if>
		<!--Test that partyName string length does not exceed 200 characters-->
		<xsl:if test="string-length($partyName) &gt; 200">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Invalid partyName string length. Exceeded max length of 200 characters.</text>
			</error>
		</xsl:if>
	</xsl:template>
	<xsl:template match="fpml:otherPartyPayment">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>]</xsl:variable>
		<!--Test that payerPartyReference/@href is equal to //FpML/trade/equityOptionTransactionSupplement/buyerPartyReference/@href or //FpML/trade/equityOptionTransactionSupplement/sellerPartyReference/@href if product type is 'Equity Share Option' or 'Equity Index Option'-->
		<xsl:if test="$productType='Equity Share Option' or $productType='Equity Index Option'">
			<xsl:choose>
				<xsl:when test="fpml:payerPartyReference/@href=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:buyerPartyReference/@href"/>
				<xsl:when test="fpml:payerPartyReference/@href=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:sellerPartyReference/@href"/>
				<xsl:otherwise>
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Invalid payerPartyReference/@href attribute value. Value = '<xsl:value-of select="fpml:payerPartyReference/@href"/>'.</text>
					</error>
				</xsl:otherwise>
			</xsl:choose>
		</xsl:if>
		<!--Test that receiverPartyReference/@href is not equal to //FpML/trade/equityOptionTransactionSupplement/buyerPartyReference/@href or //FpML/trade/equityOptionTransactionSupplement/sellerPartyReference/@href if product type is 'Equity Share Option' or 'Equity Index Option'-->
		<xsl:if test="$productType='Equity Share Option' or $productType='Equity Index Option'">
			<xsl:choose>
				<xsl:when test="fpml:receiverPartyReference/@href=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:buyerPartyReference/@href">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Invalid receiverPartyReference/@href attribute value. Value = '<xsl:value-of select="fpml:receiverPartyReference/@href"/>'.</text>
					</error>
				</xsl:when>
				<xsl:when test="fpml:receiverPartyReference/@href=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:sellerPartyReference/@href">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Invalid receiverPartyReference/@href attribute value. Value = '<xsl:value-of select="fpml:receiverPartyReference/@href"/>'.</text>
					</error>
				</xsl:when>
				<xsl:otherwise/>
			</xsl:choose>
		</xsl:if>
		<!--Test that payerPartyReference/@href is equal to //FpML/trade/equitySwapTransactionSupplement/buyerPartyReference/@href or //FpML/trade/equitySwapTransactionSupplement/sellerPartyReference/@href if product type is 'Share Variance Swap' or 'Index Variance Swap'-->
		<xsl:if test="$productType='Share Variance Swap' or $productType='Index Variance Swap'">
			<xsl:choose>
				<xsl:when test="fpml:payerPartyReference/@href=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:buyerPartyReference/@href"/>
				<xsl:when test="fpml:payerPartyReference/@href=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:sellerPartyReference/@href"/>
				<xsl:otherwise>
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Invalid payerPartyReference/@href attribute value. Value = '<xsl:value-of select="fpml:payerPartyReference/@href"/>'.</text>
					</error>
				</xsl:otherwise>
			</xsl:choose>
		</xsl:if>
		<!--Test that receiverPartyReference/@href is not equal to //FpML/trade/equitySwapTransactionSupplement/buyerPartyReference/@href or //FpML/trade/equitySwapTransactionSupplement/sellerPartyReference/@href if product type is 'Share Variance Swap' or 'Index Variance Swap'-->
		<xsl:if test="$productType='Share Variance Swap' or $productType='Index Variance Swap'">
			<xsl:choose>
				<xsl:when test="fpml:receiverPartyReference/@href=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:buyerPartyReference/@href">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Invalid receiverPartyReference/@href attribute value. Value = '<xsl:value-of select="fpml:receiverPartyReference/@href"/>'.</text>
					</error>
				</xsl:when>
				<xsl:when test="fpml:receiverPartyReference/@href=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:sellerPartyReference/@href">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Invalid receiverPartyReference/@href attribute value. Value = '<xsl:value-of select="fpml:receiverPartyReference/@href"/>'.</text>
					</error>
				</xsl:when>
				<xsl:otherwise/>
			</xsl:choose>
		</xsl:if>
		<!--Test that payerPartyReference/@href and receiverPartyReference/@href are not the same-->
		<xsl:variable name="href1">
			<xsl:value-of select="fpml:payerPartyReference/@href"/>
		</xsl:variable>
		<xsl:variable name="href2">
			<xsl:value-of select="fpml:receiverPartyReference/@href"/>
		</xsl:variable>
		<xsl:if test="$href1=$href2">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** payerPartyReference/@href and receiverPartyReference/@href values are the same.</text>
			</error>
		</xsl:if>
		<!--Test that receiverPartyReference/@href value has a corresponding //FpML/party/@id value-->
		<xsl:if test="not(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=$href2])">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** The receiverPartyReference/@href value does not match an //FpML/party/@id value for any party. Value = '<xsl:value-of select="$href2"/>'.</text>
			</error>
		</xsl:if>
		<xsl:apply-templates select="fpml:paymentAmount">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<!--Test that paymentDate element is not present-->
		<xsl:if test="fpml:paymentDate">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected paymentDate element encountered in this context. Not expected for brokerage payment.</text>
			</error>
		</xsl:if>
		<!--Test that adjustedPaymentDate element is not present-->
		<xsl:if test="fpml:adjustedPaymentDate">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected adjustedPaymentDate element encountered in this context. Not expected for brokerage payment.</text>
			</error>
		</xsl:if>
		<!--Test that paymentType element is not present-->
		<xsl:if test="fpml:paymentType">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected paymentType element encountered in this context. Not expected for brokerage payment.</text>
			</error>
		</xsl:if>
		<!--Test that settlementInformation element is not present-->
		<xsl:if test="fpml:settlementInformation">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected settlementInformation element encountered in this context. Not expected for brokerage payment.</text>
			</error>
		</xsl:if>
	</xsl:template>
	<xsl:template match="fpml:paymentAmount">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!--Test that amount is a valid number and in the range 0.00 to 999,999,999,999.99 when ancestor element is otherPartyPayment-->
		<xsl:if test="ancestor::fpml:otherPartyPayment">
			<xsl:call-template name="isValidNumber">
				<xsl:with-param name="elementName">amount</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:amount"/>
				</xsl:with-param>
				<xsl:with-param name="minIncl">0.00</xsl:with-param>
				<xsl:with-param name="maxIncl">999999999999.99</xsl:with-param>
				<xsl:with-param name="maxDecs">2</xsl:with-param>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<!--Test that amount is a valid number and in the range 1.00 to 999,999,999,999.99 when ancestor element is independentAmount-->
		<xsl:if test="ancestor::fpml:independentAmount">
			<xsl:call-template name="isValidNumber">
				<xsl:with-param name="elementName">paymentAmount/amount</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:amount"/>
				</xsl:with-param>
				<xsl:with-param name="minIncl">1.00</xsl:with-param>
				<xsl:with-param name="maxIncl">999999999999.99</xsl:with-param>
				<xsl:with-param name="maxDecs">2</xsl:with-param>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<!--Test that amount is a valid number and in the range 0.00 to 9,999,999,999,999.99 when brokerConfirmationType is '2004EquityEuropeanInterdealer'  or 'ISDA2007EquityEuropean' or 'EquityOptionEuropePrivate' or 'ISDA2005EquityAsiaExcludingJapanInterdealer' or 'EquityOptionAEJPrivate' or 'ISDA2004EquityAmericasInterdealer' or 'ISDA2008EquityAmericas' or 'ISDA2009EquityAmericas' or 'EquityOptionAmericasPrivate' or 'ISDA2010EquityEMEAInterdealer' or 'EquityOptionEMEAPrivate' and ancestor element is equityOptionTransactionSupplement-->
		<xsl:if test="($docsType='2004EquityEuropeanInterdealer' or $docsType='ISDA2007EquityEuropean' or $docsType='EquityOptionEuropePrivate' or $docsType='ISDA2005EquityAsiaExcludingJapanInterdealer' or $docsType='ISDA2008EquityAsiaExcludingJapan' or $docsType='EquityOptionAEJPrivate' or $docsType='ISDA2004EquityAmericasInterdealer' or $docsType='ISDA2008EquityAmericas' or $docsType='ISDA2009EquityAmericas' or $docsType='EquityOptionAmericasPrivate' or $docsType='ISDA2010EquityEMEAInterdealer' or $docsType='EquityOptionEMEAPrivate') and ancestor::fpml:equityOptionTransactionSupplement">
			<xsl:call-template name="isValidNumber">
				<xsl:with-param name="elementName">amount</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:amount"/>
				</xsl:with-param>
				<xsl:with-param name="minIncl">0.00</xsl:with-param>
				<xsl:with-param name="maxIncl">9999999999999.99</xsl:with-param>
				<xsl:with-param name="maxDecs">2</xsl:with-param>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<!--Test that amount is a valid integer and in the range 0.00 to 901,000,000,000,000 when brokerConfirmationType is 'ISDA2005EquityJapaneseInterdealer' or 'ISDA2008EquityJapanese' and ancestor element is equityOptionTransactionSupplement-->
		<xsl:if test="($docsType='ISDA2005EquityJapaneseInterdealer'  or $docsType = 'ISDA2008EquityJapanese') and ancestor::fpml:equityOptionTransactionSupplement">
			<xsl:call-template name="isValidIntegerNumber">
				<xsl:with-param name="elementName">amount</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:amount"/>
				</xsl:with-param>
				<xsl:with-param name="minIncl">0</xsl:with-param>
				<xsl:with-param name="maxIncl">901000000000000</xsl:with-param>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<!--Test for empty or invalid paymentAmount/currency when ancestor element is independentAmount-->
		<xsl:if test="ancestor::fpml:independentAmount">
			<xsl:call-template name="isValidCurrency">
				<xsl:with-param name="elementName">currency</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:currency"/>
				</xsl:with-param>
				<xsl:with-param name="testNumber"/>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
	</xsl:template>
	<xsl:template match="fpml:instrumentId">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>]</xsl:variable>
		<!--Test that instrumentId contains a valid instrumentIdScheme attribute value -->
		<xsl:choose>
			<xsl:when test="@instrumentIdScheme='http://www.fpml.org/spec/2003/instrument-id-Reuters-RIC-1-0'"/>
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** @instrumentIdScheme value is invalid. Value = '<xsl:value-of select="@instrumentIdScheme"/>'.</text>
				</error>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:template>
	<xsl:template match="fpml:equityOptionTransactionSupplement">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!--Test that buyerPartyReference/@href value has a corresponding //FpML/party/@id value-->
		<xsl:variable name="buyer">
			<xsl:value-of select="fpml:buyerPartyReference/@href"/>
		</xsl:variable>
		<xsl:if test="not(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=$buyer])">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** The buyerPartyReference/@href value does not match an //FpML/party/@id value for any party. Value = '<xsl:value-of select="$buyer"/>'.</text>
			</error>
		</xsl:if>
		<!--Test that sellerPartyReference/@href value has a corresponding //FpML/party/@id value-->
		<xsl:variable name="seller">
			<xsl:value-of select="fpml:sellerPartyReference/@href"/>
		</xsl:variable>
		<xsl:if test="not(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=$seller])">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** The sellerPartyReference/@href value does not match an //FpML/party/@id value for any party. Value = '<xsl:value-of select="$seller"/>'.</text>
			</error>
		</xsl:if>
		<!--Test that buyerPartyReference/@href and sellerPartyReference/@href are not the same-->
		<xsl:if test="$buyer=$seller">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** buyerPartyReference/@href and sellerPartyReference/@href values are the same.</text>
			</error>
		</xsl:if>
		<!--Test that equityEffectiveDate element is not present-->
		<xsl:if test="fpml:equityEffectiveDate">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected equityEffectiveDate element encountered in this context.</text>
			</error>
		</xsl:if>
		<xsl:apply-templates select="fpml:underlyer">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<!--Test that notional element is not present-->
		<xsl:if test="fpml:notional">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected notional element encountered in this context.</text>
			</error>
		</xsl:if>
		<xsl:apply-templates select="fpml:equityExercise">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<!--Test that fxFeature element is not present unless brokerConfirmationType is 'ISDA2005EquityAsiaExcludingJapanInterdealer' or 'ISDA2008EquityAsiaExcludingJapan' or 'EquityOptionAEJPrivate' and equityExercise/settlementType is 'Cash'-->
		<xsl:if test="fpml:fxFeature and not (($docsType='ISDA2005EquityAsiaExcludingJapanInterdealer' or $docsType = 'ISDA2008EquityAsiaExcludingJapan' or $docsType = 'EquityOptionAEJPrivate') and fpml:equityExercise/fpml:settlementType = 'Cash')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected fxFeature element encountered in this context. Element must not be present when brokerConfirmationType is not 'ISDA2005EquityAsiaExcludingJapanInterdealer' and not 'ISDA2008EquityAsiaExcludingJapan'' and not 'EquityOptionAEJPrivate' and equityExercise/settlementType is not 'Cash'.</text>
			</error>
		</xsl:if>
		<!--Test that fxSpotRateSource element is not present when swbFxDeterminationMethod is 'AsSpecifiedInMasterConfirmation'-->
		<xsl:if test="fpml:fxFeature//fpml:fxSpotRateSource and (//fpml:swbExtendedTradeDetails/fpml:swbEquityOptionDetails/fpml:swbFxDeterminationMethod = 'AsSpecifiedInMasterConfirmation')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected fxSpotRateSource element encountered in this context. Element must not be present when swbFxDeterminationMethod is 'AsSpecifiedInMasterConfirmation'</text>
			</error>
		</xsl:if>
		<!--Test that fxSpotRateSource element is not present when swbSettlementPriceDefaultElection is 'HedgeExecution'-->
		<xsl:if test="fpml:fxFeature//fpml:fxSpotRateSource and (//fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEquityOptionDetails/fpml:swbSettlementPriceDefaultElection = 'HedgeExecution')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected fxSpotRateSource element encountered in this context. Element must not be present when swbSettlementPriceDefaultElection is 'HedgeExecution'</text>
			</error>
		</xsl:if>
		<!--Test that fxSpotRateSource element is present when swbSettlementPriceDefaultElection is 'Close'-->
		<xsl:if test="not(fpml:fxFeature//fpml:fxSpotRateSource) and (//fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEquityOptionDetails/fpml:swbSettlementPriceDefaultElection = 'Close')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected fxSpotRateSource element encountered in this context. Element must not be present when swbSettlementPriceDefaultElection is 'Close'</text>
			</error>
		</xsl:if>
		<xsl:if test="not(//fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEquityOptionDetails/fpml:swbSettlementPriceDefaultElection = 'HedgeExecution')">
			<!--Test that when swbSettlementPriceDefaultElection is not 'HedgeExecution', that fxFeature is present when brokerConfirmationType is 'ISDA2005EquityAsiaExcludingJapanInterdealer' or 'ISDA2008EquityAsiaExcludingJapan' or 'EquityOptionAEJPrivate' and equityExercise/settlementType is 'Cash' and equityExercise/settlementCurrency is a non-deliverable currency -->
			<xsl:if test="not(fpml:fxFeature) and ($docsType='ISDA2005EquityAsiaExcludingJapanInterdealer' or $docsType = 'ISDA2008EquityAsiaExcludingJapan' or $docsType = 'EquityOptionAEJPrivate') and fpml:equityExercise/fpml:settlementType = 'Cash'">
				<xsl:choose>
					<xsl:when test="fpml:equityExercise/fpml:settlementCurrency = 'AUD'"/>
					<xsl:when test="fpml:equityExercise/fpml:settlementCurrency = 'HKD'"/>
					<xsl:when test="fpml:equityExercise/fpml:settlementCurrency = 'NZD'"/>
					<xsl:when test="fpml:equityExercise/fpml:settlementCurrency = 'SGD'"/>
					<xsl:when test="fpml:equityExercise/fpml:settlementCurrency = 'KRW'"/>
					<xsl:when test="fpml:equityExercise/fpml:settlementCurrency = 'INR'"/>
					<xsl:when test="fpml:equityExercise/fpml:settlementCurrency = 'TWD'"/>
					<xsl:when test="fpml:equityExercise/fpml:settlementCurrency = 'THB'"/>
					<xsl:when test="fpml:equityExercise/fpml:settlementCurrency = 'MYR'"/>
					<xsl:when test="fpml:equityExercise/fpml:settlementCurrency = 'PKR'"/>
					<xsl:when test="fpml:equityExercise/fpml:settlementCurrency = 'PHP'"/>
					<xsl:when test="fpml:equityExercise/fpml:settlementCurrency = 'VNP'"/>
					<xsl:when test="fpml:equityExercise/fpml:settlementCurrency = 'IDR'"/>
					<xsl:otherwise>
						<error>
							<context>
								<xsl:value-of select="$newContext"/>
							</context>
							<text>*** Missing fxFeature element when brokerConfirmationType is 'ISDA2005EquityAsiaExcludingJapanInterdealer' or 'ISDA2008EquityAsiaExcludingJapan' or 'EquityOptionAEJPrivate' and equityExercise/settlementType is 'Cash' and equityExercise/settlementCurrency is a non-deliverable currency and swbSettlementPriceDefaultElection is not 'HedgeExecution'.</text>
						</error>
					</xsl:otherwise>
				</xsl:choose>
			</xsl:if>
		</xsl:if>
		<xsl:apply-templates select="fpml:feature">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<xsl:apply-templates select="fpml:fxFeature">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<!--Test that strategyFeature element is not present-->
		<xsl:if test="fpml:strategyFeature">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected strategyFeature element encountered in this context.</text>
			</error>
		</xsl:if>
		<xsl:apply-templates select="fpml:strike">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<!--Test that spotPrice element is not present-->
		<xsl:if test="fpml:spotPrice">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected spotPrice element encountered in this context.</text>
			</error>
		</xsl:if>
		<!--Test that numberOfOptions is a valid number and in the range 0.00001 to 9,999,999,999.9999 when brokerConfirmationType is '2004EquityEuropeanInterdealer'  or 'ISDA2007EquityEuropean' or 'EquityOptionEuropePrivate' or 'ISDA2005EquityAsiaExcludingJapanInterdealer' or 'ISDA2008EquityAsiaExcludingJapan' or 'EquityOptionAEJPrivate' or 'ISDA2004EquityAmericasInterdealer' or 'ISDA2008EquityAmericas'  or 'ISDA2009EquityAmericas' or 'EquityOptionAmericasPrivate' or 'ISDA2010EquityEMEAInterdealer' or 'EquityOptionEMEAPrivate' -->
		<xsl:if test="$docsType='2004EquityEuropeanInterdealer' or $docsType='ISDA2007EquityEuropean' or $docsType='EquityOptionEuropePrivate' or $docsType='ISDA2005EquityAsiaExcludingJapanInterdealer' or $docsType = 'ISDA2008EquityAsiaExcludingJapan' or $docsType='EquityOptionAEJPrivate' or $docsType='ISDA2004EquityAmericasInterdealer' or $docsType='ISDA2008EquityAmericas' or $docsType='ISDA2009EquityAmericas' or $docsType='EquityOptionAmericasPrivate' or $docsType='ISDA2010EquityEMEAInterdealer' or $docsType='EquityOptionEMEAPrivate' ">
			<xsl:call-template name="isValidNumber">
				<xsl:with-param name="elementName">numberOfOptions</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:numberOfOptions"/>
				</xsl:with-param>
				<xsl:with-param name="minIncl">0.00001</xsl:with-param>
				<xsl:with-param name="maxIncl">9999999999.9999</xsl:with-param>
				<xsl:with-param name="maxDecs">5</xsl:with-param>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<!--Test that numberOfOptions is a valid number and in the range 0.01 to 9,999,999,999.99 when brokerConfirmationType is 'ISDA2005EquityJapaneseInterdealer' or 'ISDA2008EquityJapanese'-->
		<xsl:if test="$docsType='ISDA2005EquityJapaneseInterdealer' or $docsType = 'ISDA2008EquityJapanese'">
			<xsl:call-template name="isValidNumber">
				<xsl:with-param name="elementName">numberOfOptions</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:numberOfOptions"/>
				</xsl:with-param>
				<xsl:with-param name="minIncl">0.01</xsl:with-param>
				<xsl:with-param name="maxIncl">9999999999.99</xsl:with-param>
				<xsl:with-param name="maxDecs">2</xsl:with-param>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<xsl:apply-templates select="fpml:equityPremium">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<!--Test for valid exchangeLookAlike element if product type is 'Equity Share Option' and brokerConfirmationType is  '2004EquityEuropeanInterdealer' or 'ISDA2007EquityEuropean' or 'EquityOptionEuropePrivate' -->
		<xsl:if test="$productType='Equity Share Option' and ($docsType='2004EquityEuropeanInterdealer' or $docsType='ISDA2007EquityEuropean' or $docsType='EquityOptionEuropePrivate')">
			<xsl:call-template name="isValidBoolean">
				<xsl:with-param name="elementName">exchangeLookAlike</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:exchangeLookAlike"/>
				</xsl:with-param>
				<xsl:with-param name="testNumber"/>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<!--Test for valid exchangeLookAlike element if present and if product type is 'Equity Share Option' or 'Equity Index Option' and brokerConfirmationType is 'ISDA2008EquityAmericas'-->
		<xsl:if test="($productType='Equity Share Option' or $productType='Equity Index Option') and fpml:exchangeLookAlike and ($docsType='ISDA2008EquityAmericas')">
			<xsl:call-template name="isValidBoolean">
				<xsl:with-param name="elementName">exchangeLookAlike</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:exchangeLookAlike"/>
				</xsl:with-param>
				<xsl:with-param name="testNumber"/>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<!--Test that exchangeLookAlike element is not present when product type is 'Equity Share Option' and brokerConfirmationType is not '2004EquityEuropeanInterdealer' or 'ISDA2007EquityEuropean' or 'EquityOptionEuropePrivate' or 'ISDA2008EquityAmericas' or 'ISDA2010EquityEMEAInterdealer' or 'EquityOptionEMEAPrivate' -->
		<xsl:if test="$productType='Equity Share Option' and fpml:exchangeLookAlike and not($docsType='2004EquityEuropeanInterdealer' or $docsType='ISDA2007EquityEuropean' or $docsType='EquityOptionEuropePrivate' or $docsType='ISDA2008EquityAmericas' or $docsType='ISDA2010EquityEMEAInterdealer' or $docsType='EquityOptionEMEAPrivate')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected exchangeLookAlike element encountered in this context when product type is 'Equity Share Option' and brokerConfirmationType is not '2004EquityEuropeanInterdealer' or 'ISDA2007EquityEuropean' or 'EquityOptionEuropePrivate' or 'ISDA2008EquityAmericas' or 'ISDA2010EquityEMEAInterdealer' or 'EquityOptionEMEAPrivate'.</text>
			</error>
		</xsl:if>
		<!--Test that exchangeLookAlike element is not present when product type is 'Equity Index Option' and brokerConfirmationType is not 'ISDA2008EquityAmericas'-->
		<xsl:if test="$productType='Equity Index Option' and fpml:exchangeLookAlike and $docsType='ISDA2008EquityAmericas'">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected exchangeLookAlike element encountered in this context when product type is 'Equity Index Option' and brokerConfirmationType is not 'ISDA2008EquityAmericas'.</text>
			</error>
		</xsl:if>
		<!--Test that exchangeTradedContractNearest element is not present when productType is 'Equity Index Option' or 'Equity Index Option Strategy' unless Docs Type is 'Equity Options (Europe)' or 'Equity Options (EMEA)' '-->
		<xsl:if test="fpml:exchangeTradedContractNearest and ($productType = 'Equity Index Option' or $productType ='Equity Index Option Strategy') and not($isEuropeOption='true' or $isEMEAOption='true') ">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected exchangeTradedContractNearest element encountered in this context when productType is 'Equity Index Option' or 'Equity Index Option Strategy' and Docs Type is not 'Equity Options (Europe)' or 'Equity Options (EMEA)'.</text>
			</error>
		</xsl:if>
		<!--Test that exchangeTradedContractNearest element is not present when product type is 'Equity Share Option' or 'Equity Share Option Strategy'-->
		<xsl:if test="($productType='Equity Share Option' or $productType='Equity Share Option Strategy') and fpml:exchangeTradedContractNearest">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected exchangeTradedContractNearest element encountered in this context when product type is 'Equity Share Option' or 'Equity Share Option Strategy'.</text>
			</error>
		</xsl:if>
		<!--Test that multipleExchangeIndexAnnexFallback element is not present-->
		<xsl:if test="fpml:multipleExchangeIndexAnnexFallback and ($productType='Equity Share Option' or $productType='Equity Share Option Strategy' or isEuropeOption='false')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected multipleExchangeIndexAnnexFallback element encountered in this context.</text>
			</error>
		</xsl:if>
		<!--Test that methodOfAdjustment is not present when product type is 'Equity Index Option' or when product type is 'Equity Share Option' and brokerConfirmationType is not '2004EquityEuropeanInterdealer' or 'ISDA2007EquityEuropean' or 'EquityOptionEuropePrivate' or '2004EquityAmericasInterdealer' or '2008EquityAmericas' -->
		<xsl:if test="($productType = 'Equity Index Option' and fpml:methodOfAdjustment) or (fpml:methodOfAdjustment and $productType = 'Equity Share Option' and  not($docsType='2004EquityEuropeanInterdealer' or $docsType='ISDA2004EquityAmericasInterdealer' or $docsType='ISDA2008EquityAmericas' or $docsType='ISDA2007EquityEuropean' or $docsType='EquityOptionEuropePrivate'))">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected methodOfAdjustment element encountered in this context. Element must not be present when product type is 'Equity Index Option' or when product type is 'Equity Share Option' and brokerConfirmationType is not 'ISDA2004EquityAmericasInterdealer' or 'ISDA2004EquityEuropeanInterdealer' or 'ISDA2007EquityEuropean' or 'EquityOptionEuropePrivate' or 'ISDA2008EquityAmericas'.</text>
			</error>
		</xsl:if>
		<!-- Test that localJurisdiction is not present -->
		<xsl:if test="fpml:localJurisdiction">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected localJurisdiction element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that optionEntitlement is present only where the field is applicable -->
		<xsl:variable name="optionEntitlementFieldApplicable">
			<xsl:choose>
				<xsl:when test="$productType = 'Equity Share Option' ">true</xsl:when>
				<xsl:when test="$productType = 'Equity Share Option Strategy' ">true</xsl:when>
				<xsl:otherwise>false</xsl:otherwise>
			</xsl:choose>
		</xsl:variable>
		<xsl:if test="fpml:optionEntitlement and $optionEntitlementFieldApplicable = 'false' ">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected optionEntitlement element encountered in this context.</text>
			</error>
		</xsl:if>
		<!--Test that multiplier is not present when product type is 'Equity Share Option' -->
		<xsl:if test="$productType = 'Equity Share Option' and fpml:multiplier">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected multiplier element encountered in this context. Element must not be present when product type is 'Equity Share Option'.</text>
			</error>
		</xsl:if>
		<!--Test for invalid multiplier, if present-->
		<xsl:choose>
			<xsl:when test="fpml:multiplier">
				<xsl:call-template name="isValidIntegerNumber">
					<xsl:with-param name="elementName">multiplier</xsl:with-param>
					<xsl:with-param name="elementValue">
						<xsl:value-of select="fpml:multiplier"/>
					</xsl:with-param>
					<xsl:with-param name="minIncl">1</xsl:with-param>
					<xsl:with-param name="maxIncl">999999</xsl:with-param>
					<xsl:with-param name="context">
						<xsl:value-of select="$newContext"/>
					</xsl:with-param>
				</xsl:call-template>
			</xsl:when>
		</xsl:choose>
	</xsl:template>
	<xsl:template match="fpml:underlyer">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!--Test that basket element is not present-->
		<xsl:if test="fpml:basket">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected basket element encountered in this context.</text>
			</error>
		</xsl:if>
		<xsl:apply-templates select="fpml:singleUnderlyer">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
	</xsl:template>
	<xsl:template match="fpml:singleUnderlyer">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!--Test that equity element is present if product type is 'Equity Share Option' or 'Share Variance Swap'-->
		<xsl:if test="not(fpml:equity) and ($productType = 'Equity Share Option' or $productType = 'Share Variance Swap')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Missing equity element when product type is 'Equity Share Option' or 'Share Variance Swap'.</text>
			</error>
		</xsl:if>
		<!--Test that index element is present if product type is 'Equity Index Option' or 'Index Variance Swap' -->
		<xsl:if test="not(fpml:index) and ($productType = 'Equity Index Option' or $productType = 'Index Variance Swap')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Missing index element when product type is 'Equity Index Option' or 'Index Variance Swap'.</text>
			</error>
		</xsl:if>
		<!--Test that openUnits element is not present-->
		<xsl:if test="fpml:openUnits">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected openUnits element encountered in this context.</text>
			</error>
		</xsl:if>
		<!--Test that dividendPayout element is not present-->
		<xsl:if test="fpml:dividendPayout">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected dividendPayout element encountered in this context.</text>
			</error>
		</xsl:if>
		<!--Test that couponPayout element is not present-->
		<xsl:if test="fpml:couponPayout">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected couponPayout element encountered in this context.</text>
			</error>
		</xsl:if>
		<xsl:apply-templates select="fpml:equity|fpml:index">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
	</xsl:template>
	<xsl:template match="fpml:equity|fpml:index">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!--Test that there is a single instrumentId element present-->
		<xsl:if test="not(count(fpml:instrumentId)=1)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** The instrumentId element must occur once only in this context</text>
			</error>
		</xsl:if>
		<!--Test that description element is not present-->
		<xsl:if test="fpml:description">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected description element encountered in this context.</text>
			</error>
		</xsl:if>
		<!--[NOTE] Presence negative-check for currency element removed -->
		<!--Test that exchangeId element is not present-->
		<xsl:if test="fpml:exchangeId">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected exchangeId element encountered in this context.</text>
			</error>
		</xsl:if>
		<!--Test that clearanceSystem element is not present-->
		<xsl:if test="fpml:clearanceSystem">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected clearanceSystem element encountered in this context.</text>
			</error>
		</xsl:if>
		<!--Test that definition element is not present-->
		<xsl:if test="fpml:definition">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected definition element encountered in this context.</text>
			</error>
		</xsl:if>
		<!--Test that relatedExchangeId is not present if ancestor element is swbDeltaCross -->
		<xsl:if test="ancestor::fpml:swbDeltaCross and fpml:relatedExchangeId">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected relatedExchangeId element encountered in this context when ancestor is swbDeltaCross.</text>
			</error>
		</xsl:if>
		<!--Test that relatedExchangeId is not present if product type is 'Equity Share Option' and brokerConfirmationType is 'ISDA2005EquityJapaneseInterdealer' or 'ISDA2008EquityJapanese' -->
		<xsl:if test="fpml:relatedExchangeId and $productType='Equity Share Option' and ($docsType='ISDA2005EquityJapaneseInterdealer' or $docsType = 'ISDA2008EquityJapanese')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected  relatedExchangeId encountered in this context when product type is 'Equity Share Option' and brokerConfirmationType is 'ISDA2005EquityJapaneseInterdealer or 'ISDA2008EquityJapanese'.</text>
			</error>
		</xsl:if>
		<!-- Test that relatedExchangeId element is not present if brokerConfirmationType is 'ISDA2005EquityAsiaExcludingJapanInterdealer'  or 'ISDA2008EquityAsiaExcludingJapan' or 'EquityOptionAEJPrivate' or 'ISDA2007VarianceSwapAsiaExcludingJapan' unless instrumentId is equal to '.NSEI' -->
		<xsl:if test="fpml:relatedExchangeId and ($docsType='ISDA2005EquityAsiaExcludingJapanInterdealer' or $docsType='ISDA2008EquityAsiaExcludingJapan' or $docsType='EquityOptionAEJPrivate' or $docsType='ISDA2007VarianceSwapAsiaExcludingJapan') and not(fpml:instrumentId = '.NSEI')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected relatedExchangeId element in this context when brokerConfirmationType is 'ISDA2005EquityAsiaExcludingJapanInterdealer' or 'ISDA2008EquityAsiaExcludingJapan' or 'EquityOptionAEJPrivate' or 'ISDA2007VarianceSwapAsiaExcludingJapan' and instrumentId is not equal to '.NSEI'. This element may only be set for AEJ trades if the underlyer is the Nifty index.</text>
			</error>
		</xsl:if>
		<!-- Test that relatedExchangeId element is not present if brokerConfirmationType is 'ISDA2004EquityAmericasInterdealer' -->
		<xsl:if test="fpml:relatedExchangeId and ($docsType='ISDA2004EquityAmericasInterdealer')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected relatedExchangeId element in this context when brokerConfirmationType is 'ISDA2004EquityAmericasInterdealer'. This element may not be set for trades on Americas underlyers.</text>
			</error>
		</xsl:if>
		<!--Test that optionsExchangeId element is not present-->
		<xsl:if test="fpml:optionsExchangeId">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected optionsExchangeId element encountered in this context.</text>
			</error>
		</xsl:if>
		<!--Test that futureId element is not present-->
		<xsl:if test="fpml:futureId">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected futureId element encountered in this context.</text>
			</error>
		</xsl:if>
		<xsl:apply-templates select="fpml:instrumentId">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<xsl:apply-templates select="fpml:relatedExchangeId">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
	</xsl:template>
	<xsl:template match="fpml:future">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!--Test that there is a single instrumentId element present-->
		<xsl:if test="not(count(fpml:instrumentId)=1)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** The instrumentId element must occur once only in this context</text>
			</error>
		</xsl:if>
		<!--Test that instrumentId/@instrumentIdScheme attribute value is equal to 'http://www.swapswire.com/spec/2005/future-id-1-0'-->
		<xsl:if test="not(fpml:instrumentId/@instrumentIdScheme = 'http://www.swapswire.com/spec/2005/future-id-1-0')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Invalid instrumentId/@instrumentIdScheme attribute value. It must equal 'http://www.swapswire.com/spec/2005/future-id-1-0'</text>
			</error>
		</xsl:if>
		<!--Test that currency element is not present-->
		<xsl:if test="fpml:currency">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected currency element encountered in this context.</text>
			</error>
		</xsl:if>
		<!--Test that exchangeId element is not present-->
		<xsl:if test="fpml:exchangeId">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected exchangeId element encountered in this context.</text>
			</error>
		</xsl:if>
		<!--Test that clearanceSystem element is not present-->
		<xsl:if test="fpml:clearanceSystem">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected clearanceSystem element encountered in this context.</text>
			</error>
		</xsl:if>
		<!--Test that definition element is not present-->
		<xsl:if test="fpml:definition">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected definition element encountered in this context.</text>
			</error>
		</xsl:if>
		<!--Test that relatedExchangeId element is not present-->
		<xsl:if test="fpml:relatedExchangeId">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected relatedExchangeId element encountered in this context.</text>
			</error>
		</xsl:if>
		<xsl:apply-templates select="fpml:relatedExchangeId">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<!--Test that optionsExchangeId element is not present-->
		<xsl:if test="fpml:optionsExchangeId">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected optionsExchangeId element encountered in this context.</text>
			</error>
		</xsl:if>
		<!--Test that multiplier element is not present-->
		<xsl:if test="fpml:multiplier">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected multiplier element encountered in this context.</text>
			</error>
		</xsl:if>
		<!--Test that futureContractReference element is not present-->
		<xsl:if test="fpml:futureContractReference">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected futureContractReference element encountered in this context.</text>
			</error>
		</xsl:if>
		<!--Test that maturity element is present-->
		<xsl:if test="not(fpml:maturity)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Missing maturity element.</text>
			</error>
		</xsl:if>
	</xsl:template>
	<xsl:template match="fpml:relatedExchangeId">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>]</xsl:variable>
		<!--Test that relatedExchangeId contains a valid exchangeIdScheme attribute value -->
		<xsl:choose>
			<xsl:when test="@exchangeIdScheme='http://www.fpml.org/spec/2002/exchange-id-REC-1-0'"/>
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** @exchangeIdScheme value is invalid. Value = '<xsl:value-of select="@exchangeIdScheme"/>'.</text>
				</error>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:template>
	<xsl:template match="fpml:equityExercise">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!--Test that equityBermudaExercise element is not present-->
		<xsl:if test="fpml:equityBermudaExercise">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected equityBermudaExercise element encountered in this context.</text>
			</error>
		</xsl:if>
		<!--Test that equityAmericanExercise is not present if brokerConfirmationType is 'ISDA2005EquityJapaneseInterdealer' or 'ISDA2008EquityJapanese'-->
		<xsl:if test="fpml:equityAmericanExercise and ($docsType='ISDA2005EquityJapaneseInterdealer' or $docsType = 'ISDA2008EquityJapanese')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected equityAmericanExercise element in this context when brokerConfirmationType is 'ISDA2005EquityJapaneseInterdealer' or 'ISDA2008EquityJapanese'. Only European Style options can be confirmed under the Japanse Master Confirmation.</text>
			</error>
		</xsl:if>
		<!--Test that automaticExercise element contains the value 'true' when product type is 'Equity Share Option' or 'Equity Index Option'-->
		<xsl:if test="$productType='Equity Share Option' or $productType='Equity Index Option'">
			<xsl:if test="not(fpml:automaticExercise[.='true'])">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Invalid automaticExercise element value. Must contain 'true' when product type is 'Equity Share Option' or 'Equity Index Option'.</text>
				</error>
			</xsl:if>
		</xsl:if>
		<!-- Test that makeWholeProvisions is not present -->
		<xsl:if test="fpml:makeWholeProvisions">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected makeWholeProvisions element encountered in this context.</text>
			</error>
		</xsl:if>
		<!--Test that prePayment element is not present-->
		<xsl:if test="fpml:prePayment">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected prePayment element encountered in this context.</text>
			</error>
		</xsl:if>
		<!--Test that settlementDate is not present when settlementType is 'Physical' or when settlementType is 'Election' and swbDefaultSettlementMethod is not equal to 'Cash' -->
		<xsl:if test="(fpml:settlementDate and fpml:settlementType = 'Physical') or (fpml:settlementDate and fpml:settlementType = 'Election' and /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEquityOptionDetails/fpml:swbDefaultSettlementMethod != 'Cash')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected settlementDate element encountered in this context when settlementType is 'Physical' or when settlementType is 'Election' and swbDefaultSettlementMethod is not equal to 'Cash'. settlementDate only applies to cash settled options or to options for which Settlement Election applies and the default settlement method is 'Cash'.</text>
			</error>
		</xsl:if>
		<!-- Test that settlement currency is equal to  //FpML/trade/equityOptionTransactionSupplement/equityPremium/paymentAmount/currency, unless the DocsType is 'ISDA2008EquityJapanese' -->
		<xsl:if test="not(fpml:settlementCurrency = //fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:equityPremium/fpml:paymentAmount/fpml:currency) and not($docsType='ISDA2008EquityJapanese')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** settlementCurrency must equal //FpML/trade/equityOptionTransactionSupplement/equityPremium/paymentAmount/currency.</text>
			</error>
		</xsl:if>
		<!--Test that settlementPriceSource element is not present-->
		<xsl:if test="fpml:settlementPriceSource">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected settlementPriceSource element encountered in this context.</text>
			</error>
		</xsl:if>
		<!--Test that settlementType is 'Cash' when product type is 'Equity Index Option'-->
		<xsl:if test="not(fpml:settlementType[.='Cash']) and $productType='Equity Index Option'">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Invalid settlementType element encountered in this context when product type is 'Equity Index Option'. Value = '<xsl:value-of select="fpml:settlementType"/>'. Index options must be cash settled.</text>
			</error>
		</xsl:if>
		<!--Test that settlementType is 'Physical' when product type is 'Equity Share Option' and brokerConfirmationType is 'ISDA2005EquityJapaneseInterdealer'. Cash Settlements allowed in 'ISDA2008EquityJapanese' -->
		<xsl:if test="not(fpml:settlementType[.='Physical']) and $productType='Equity Share Option' and $docsType='ISDA2005EquityJapaneseInterdealer'">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Invalid settlementType element encountered in this context when brokerConfirmationType is 'ISDA2005EquityJapaneseInterdealer' and product type = 'Equity Share Option'. Share Options confirmed under the Japanse Master Confirmation.must be physically settled. ISDA2008EquityJapanese allows cash settlements.</text>
			</error>
		</xsl:if>
		<!--Test that settlementType is 'Election' only when product type is 'Equity Share Option' and brokerConfirmationType is 'ISDA2004EquityAmericasInterdealer' or 'ISDA2008EquityAmericas' or 'ISDA2009EquityAmericas' or 'EquityOptionAmericasPrivate' or 'ISDA2005EquityAsiaExcludingJapanInterdealer' or 'ISDA2008EquityAsiaExcludingJapan' or '2004EquityEuropeanInterdealer' or 'ISDA2007EquityEuropean' or 'ISDA2008EquityJapanese' -->
		<xsl:if test="fpml:settlementType = 'Election'">
			<xsl:if test="not($productType='Equity Share Option' and ($docsType='ISDA2004EquityAmericasInterdealer' or $docsType='ISDA2008EquityAmericas' or $docsType='ISDA2009EquityAmericas' or $docsType='EquityOptionAmericasPrivate' or $docsType='ISDA2005EquityAsiaExcludingJapanInterdealer' or $docsType='ISDA2008EquityAsiaExcludingJapan' or $docsType='2004EquityEuropeanInterdealer' or $docsType='ISDA2007EquityEuropean' or $docsType='ISDA2008EquityJapanese'))">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Invalid settlementType 'Election' in this context. 'Election' is valid only when product type is 'Equity Share Option' and brokerConfirmationType is 'ISDA2004EquityAmericasInterdealer' or 'ISDA2008EquityAmericas' or 'ISDA2009EquityAmericas' or 'EquityOptionAmericasPrivate' or 'ISDA2005EquityAsiaExcludingJapanInterdealer' or 'ISDA2008EquityAsiaExcludingJapan' or '2004EquityEuropeanInterdealer' or 'ISDA2007EquityEuropean' or 'ISDA2008EquityJapanese'.</text>
				</error>
			</xsl:if>
		</xsl:if>
		<!--Test that if settlementType is 'Election' the element /SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbEquityOptionDetails/swbDefaultSettlementMethod is present-->
		<xsl:if test="fpml:settlementType='Election' and not(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEquityOptionDetails/fpml:swbDefaultSettlementMethod)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** If settlementType is equal to 'Election' then /SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbEquityOptionDetails/swbDefaultSettlementMethod must be present.</text>
			</error>
		</xsl:if>
		<!--Test that the element /SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbEquityOptionDetails/swbDefaultSettlementMethod is not present unless the settlementType is 'Election'-->
		<xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEquityOptionDetails/fpml:swbDefaultSettlementMethod and fpml:settlementType!='Election'">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** If settlementType is not equal to 'Election' then /SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbEquityOptionDetails/swbDefaultSettlementMethod must not be present.</text>
			</error>
		</xsl:if>
		<!-- Test that settlementMethodElectionDate is present only where the field is applicable -->
		<xsl:variable name="settlementMethodElectionDateFieldApplicable">
			<xsl:choose>
				<xsl:when test="$docsType = 'ISDA2009EquityAmericas' and ($productType = 'Equity Share Option' or $productType='Equity Index Option') and fpml:settlementType = 'Election' ">true</xsl:when>
				<xsl:when test="$docsType = 'EquityOptionAmericasPrivate' and ($productType = 'Equity Share Option' or $productType='Equity Index Option') and fpml:settlementType = 'Election' ">true</xsl:when>
				<xsl:otherwise>false</xsl:otherwise>
			</xsl:choose>
		</xsl:variable>
		<xsl:if test="fpml:settlementMethodElectionDate and $settlementMethodElectionDateFieldApplicable = 'false' ">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected settlementMethodElectionDate element encountered in this context.</text>
			</error>
		</xsl:if>
		<xsl:apply-templates select="fpml:settlementMethodElectionDate">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<!-- Test that settlementMethodElectingPartyReference is present only where the field is applicable -->
		<xsl:variable name="settlementMethodElectingPartyReferenceFieldApplicable">
			<xsl:choose>
				<xsl:when test="$docsType = 'ISDA2009EquityAmericas' and ($productType = 'Equity Share Option' or $productType='Equity Index Option') ">true</xsl:when>
				<xsl:when test="$docsType = 'EquityOptionAmericasPrivate' and ($productType = 'Equity Share Option' or $productType='Equity Index Option') ">true</xsl:when>
				<xsl:otherwise>false</xsl:otherwise>
			</xsl:choose>
		</xsl:variable>
		<xsl:if test="fpml:settlementMethodElectingPartyReference and $settlementMethodElectingPartyReferenceFieldApplicable = 'false' ">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected settlementMethodElectingPartyReference element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that settlementMethodElectingPartyReference/@href has a value of 'partyA' or 'partyB' -->
		<xsl:if test="fpml:settlementMethodElectingPartyReference">
			<xsl:variable name="electingParty">
				<xsl:value-of select="fpml:settlementMethodElectingPartyReference/@href"/>
			</xsl:variable>
			<xsl:choose>
				<xsl:when test="$electingParty='partyA'"/>
				<xsl:when test="$electingParty='partyB'"/>
				<xsl:otherwise>
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Missing or invalid settlementMethodElectingPartyReference/@href value. Value = '<xsl:value-of select="$electingParty"/>'.</text>
					</error>
				</xsl:otherwise>
			</xsl:choose>
		</xsl:if>
		<xsl:apply-templates select="fpml:equityEuropeanExercise|fpml:equityAmericanExercise">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<xsl:apply-templates select="fpml:settlementDate">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<xsl:apply-templates select="fpml:equityValuation">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
	</xsl:template>
	<xsl:template match="fpml:equityValuation">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!-- Test that there are no child elements present when product type is 'Equity Share Option' or when product type is 'Equity Index Option' and brokerConfirmationType is not 'ISDA2005EquityAsiaExcludingJapanInterdealer' or 'ISDA2008EquityAsiaExcludingJapan' or 'EquityOptionAEJPrivate' or 'ISDA2004EquityAmericasInterdealer' or 'ISDA2008EquityAmericas' or 'ISDA2009EquityAmericas' or 'EquityOptionAmericasPrivate' or 'ISDA2008EquityJapanese' or 'ISDA2010EquityEMEAInterdealer' or 'EquityOptionEMEAPrivate' or $docsType='ISDA2005EquityJapaneseInterdealer'or 'EquityOptionAmericasPrivate' or 'ISDA2008EquityJapanese' or $docsType='ISDA2005EquityJapaneseInterdealer' or 'EquityOptionAEJPrivate' or $docsType='2004EquityEuropeanInterdealer' or $docsType='ISDA2007EquityEuropean' or $docsType='EquityOptionEuropePrivate'-->
		<xsl:if test="$productType = 'Equity Share Option' or ($productType='Equity Index Option' and not ($docsType='ISDA2005EquityAsiaExcludingJapanInterdealer' or $docsType = 'ISDA2008EquityAsiaExcludingJapan' or $docsType='EquityOptionAEJPrivate' or $docsType='ISDA2004EquityAmericasInterdealer' or $docsType='ISDA2008EquityAmericas'  or $docsType='ISDA2009EquityAmericas' or $docsType='EquityOptionAmericasPrivate' or $docsType='ISDA2008EquityJapanese' or $docsType='ISDA2010EquityEMEAInterdealer' or $docsType='EquityOptionEMEAPrivate' or $docsType='ISDA2005EquityJapaneseInterdealer' or $docsType='2004EquityEuropeanInterdealer' or $docsType='ISDA2007EquityEuropean' or $docsType='EquityOptionEuropePrivate'))">
			<xsl:if test="not(count(child::*)=0)">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Unexpected child elements  encountered in this context when product type is 'Equity Share Option' or when product type is 'Equity Index Option' and brokerConfirmationType is not 'ISDA2005EquityAsiaExcludingJapanInterdealer' or 'ISDA2008EquityAsiaExcludingJapan' or 'EquityOptionAEJPrivate' or 'ISDA2004EquityAmericasInterdealer' or 'ISDA2008EquityAmericas' or 'ISDA2009EquityAmericas' or 'EquityOptionAmericasPrivate' or 'ISDA2008EquityJapanese' or 'ISDA2010EquityEMEAInterdealer' or 'EquityOptionEMEAPrivate' or $docsType='ISDA2005EquityJapaneseInterdealer' or $docsType='2004EquityEuropeanInterdealer' or $docsType='ISDA2007EquityEuropean' or $docsType='EquityOptionEuropePrivate'.</text>
				</error>
			</xsl:if>
		</xsl:if>
		<!-- Test that @id is present and is equal to "valuationDate" if //equityExercise/settlementDate is present and product type is 'Equity Share Option' or 'Equity Index Option'-->
		<xsl:if test="$productType = 'Equity Share Option' or $productType='Equity Index Option'">
			<xsl:if test="(./@id !='valuationDate' or not(./@id)) and //fpml:equityExercise/fpml:settlementDate">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** @id must be present and must be equal to "valuationDate" in this context if //equityExercise/settlementDate is present and product type is 'Equity Share Option' or 'Equity Index Option'. Value = "<xsl:value-of select="./@id"/>".</text>
				</error>
			</xsl:if>
		</xsl:if>
		<!-- Test that valuationDate element is not present when product type is 'Equity Share Option' or 'Equity  Index Option'-->
		<xsl:if test="fpml:valuationDate and ($productType = 'Equity Share Option' or $productType='Equity Index Option')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected valuationDate element encountered in this context when product type is 'Equity Share Option' or 'Equity Index Option'.</text>
			</error>
		</xsl:if>
		<!-- Test that valuationDates element is not present-->
		<xsl:if test="fpml:valuationDates">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected valuationDates element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that valuationTimeType element is not present -->
		<xsl:if test="fpml:valuationTimeType">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected valuationTimeType element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that valuationTime element is not present-->
		<xsl:if test="fpml:valuationTime">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected valuationTime element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that futuresPriceValuation element is not present when product type is 'Share Variance Swap' or 'Equity Share Option'-->
		<xsl:if test="fpml:futuresPriceValuation and ($productType = 'Share Variance Swap' or $productType='Equity Share Option')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected futuresPriceValuation element encountered in this context when product type is 'Share Variance Swap' or 'Equity Share Option'.</text>
			</error>
		</xsl:if>
		<!-- Test that futuresPriceValuation element is not present when product type is 'Equity Index Option' and brokerConfirmationType is not 'ISDA2005EquityAsiaExcludingJapanInterdealer' or 'ISDA2008EquityAsiaExcludingJapan' or 'ISDA2004EquityAmericasInterdealer' or 'ISDA2008EquityAmericas' or 'ISDA2009EquityAmericas' or 'EquityOptionAmericasPrivate' or 'ISDA2008EquityJapanese' or $docsType='ISDA2005EquityJapaneseInterdealer' or $docsType='2004EquityEuropeanInterdealer' or $docsType='ISDA2007EquityEuropean' or $docsType='EquityOptionEuropePrivate' -->
		<xsl:if test="fpml:futuresPriceValuation and  ($productType='Equity Index Option' and not ($docsType='ISDA2005EquityAsiaExcludingJapanInterdealer' or $docsType = 'ISDA2008EquityAsiaExcludingJapan' or $docsType='ISDA2004EquityAmericasInterdealer' or $docsType='ISDA2008EquityAmericas' or $docsType='ISDA2009EquityAmericas' or $docsType='EquityOptionAmericasPrivate' or $docsType='ISDA2008EquityJapanese' or $docsType='ISDA2005EquityJapaneseInterdealer' or $docsType='EquityOptionAEJPrivate'or $docsType='2004EquityEuropeanInterdealer' or $docsType='ISDA2007EquityEuropean' or $docsType='EquityOptionEuropePrivate' or $docsType='ISDA2010EquityEMEAInterdealer' or $docsType='EquityOptionEMEAPrivate' ))">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected futuresPriceValuation element encountered in this context when product type is 'Equity Index Option' and brokerConfirmationType is not 'ISDA2005EquityAsiaExcludingJapanInterdealer' or 'ISDA2008EquityAsiaExcludingJapan' or 'ISDA2004EquityAmericasInterdealer' or 'ISDA2008EquityAmericas' or 'ISDA2009EquityAmericas' or 'EquityOptionAmericasPrivate' or 'ISDA2008EquityJapanese' or $docsType='ISDA2005EquityJapaneseInterdealer' or 'EquityOptionAEJPrivate' or $docsType='2004EquityEuropeanInterdealer' or $docsType='ISDA2007EquityEuropean' or $docsType='EquityOptionEuropePrivate' or 'ISDA2010EquityEMEAInterdealer' or 'EquityOptionEMEAPrivate'.</text>
			</error>
		</xsl:if>
		<!-- Test that futuresPriceValuation is present when brokerConfirmationType is 'ISDA2004EquityAmericasInterdealer' or 'ISDA2008EquityAmericas' or 'ISDA2009EquityAmericas' or 'EquityOptionAmericasPrivate' or 'ISDA2010EquityEMEAInterdealer' or 'EquityOptionEMEAPrivate' and product type is 'Equity Index Option' -->
		<xsl:if test="not(fpml:futuresPriceValuation) and $productType='Equity Index Option' and ($docsType='ISDA2004EquityAmericasInterdealer' or $docsType='ISDA2008EquityAmericas' or $docsType='ISDA2009EquityAmericas' or $docsType='EquityOptionAmericasPrivate' or $docsType='ISDA2010EquityEMEAInterdealer' or $docsType='EquityOptionEMEAPrivate'
)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** futuresPriceValuation element must be present when product type is 'Equity Index Option' and brokerConfirmationType 'ISDA2004EquityAmericasInterdealer' or 'ISDA2008EquityAmericas' or 'ISDA2009EquityAmericas' or 'EquityOptionAmericasPrivate' or 'ISDA2010EquityEMEAInterdealer' or 'EquityOptionEMEAPrivate'.</text>
			</error>
		</xsl:if>
		<!-- Test for empty or invalid futuresPriceValuation element, if present-->
		<xsl:choose>
			<xsl:when test="fpml:futuresPriceValuation">
				<xsl:call-template name="isValidBoolean">
					<xsl:with-param name="elementName">futuresPriceValuation</xsl:with-param>
					<xsl:with-param name="elementValue">
						<xsl:value-of select="fpml:futuresPriceValuation"/>
					</xsl:with-param>
					<xsl:with-param name="testNumber"/>
					<xsl:with-param name="context">
						<xsl:value-of select="$newContext"/>
					</xsl:with-param>
				</xsl:call-template>
			</xsl:when>
		</xsl:choose>
		<!-- Test that futuresPriceValuation element is not 'True' when product type is 'Equity Index Option' and Docs Type is  'ISDA2004EquityAmericasInterdealer' unless 'equityExpirationTimeType' is 'OSP'  or 'AsSpecifiedInMasterConfirmation' or 'Open' or 'Close'-->
		<xsl:if test="fpml:futuresPriceValuation='true' and $productType='Equity Index Option' and ($docsType='ISDA2004EquityAmericasInterdealer') and not(//fpml:equityExpirationTimeType='OSP' or //fpml:equityExpirationTimeType='AsSpecifiedInMasterConfirmation' or //fpml:equityExpirationTimeType='Open' or //fpml:equityExpirationTimeType='Close')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** futuresPriceValuation should be 'False' where product type is 'Equity Index Option' and Docs Type is 'ISDA2004EquityAmericasInterdealer' unless 'equityExpirationTimeType' is 'OSP' or 'AsSpecifiedInMasterConfirmation' or 'Open' or 'Close'.</text>
			</error>
		</xsl:if>
		<!-- Test that futuresPriceValuation element is not 'True' when product type is 'Equity Index Option' and Docs Type is 'ISDA2008EquityAmericas'  unless 'equityExpirationTimeType' is 'OSP'  or 'AsSpecifiedInMasterConfirmation'-->
		<xsl:if test="fpml:futuresPriceValuation='true' and $productType='Equity Index Option' and ($docsType='ISDA2008EquityAmericas') and not(//fpml:equityExpirationTimeType='OSP' or //fpml:equityExpirationTimeType='AsSpecifiedInMasterConfirmation')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** futuresPriceValuation should be 'False' where product type is 'Equity Index Option' and Docs Type is 'ISDA2008EquityAmericas' unless 'equityExpirationTimeType' is 'OSP' or 'AsSpecifiedInMasterConfirmation' .</text>
			</error>
		</xsl:if>
		<!-- Test that for product type 'Equity Index Option', when Docs Type is 'ISDA2008EquityAmericas' then 'equityExpirationTimeType' has to be 'OSP'-->
		<xsl:if test="$productType='Equity Index Option' and $docsType='ISDA2008EquityAmericas' and //fpml:equityExpirationTimeType!='OSP'">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** When product type is 'Equity Index Option' and Docs Type 'ISDA2008EquityAmericas' equityExpirationTimeType should be 'OSP'.</text>
			</error>
		</xsl:if>
		<!-- Test that optionsPriceValuation element is not present-->
		<xsl:if test="fpml:optionsPriceValuation">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected optionsPriceValuation element encountered in this context.</text>
			</error>
		</xsl:if>
		<xsl:apply-templates select="fpml:valuationDate">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
	</xsl:template>
	<xsl:template match="fpml:valuationDate">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!--Test that relativeDate element is not present-->
		<xsl:if test="fpml:relativeDate">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected relativeDate element encountered in this context.</text>
			</error>
		</xsl:if>
		<xsl:apply-templates select="fpml:adjustableDate">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
	</xsl:template>
	<xsl:template match="fpml:settlementDate">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!-- Test that adjustableDate element is not present -->
		<xsl:if test="fpml:adjustableDate">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected adjustableDate element encountered in this context.</text>
			</error>
		</xsl:if>
		<xsl:apply-templates select="fpml:relativeDate">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
	</xsl:template>
	<xsl:template match="fpml:relativeDate">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!--Test for empty or invalid periodMultiplier-->
		<xsl:call-template name="isValidPeriodMultiplier">
			<xsl:with-param name="elementName">periodMultiplier</xsl:with-param>
			<xsl:with-param name="elementValue">
				<xsl:value-of select="fpml:periodMultiplier"/>
			</xsl:with-param>
			<xsl:with-param name="testNumber"/>
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:call-template>
		<!-- Test the period is equal to 'D' -->
		<xsl:if test="fpml:period!='D'">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** period must be equal to 'D' in this context. Value = '<xsl:value-of select="fpml:period"/>'</text>
			</error>
		</xsl:if>
		<!-- Test that dayType is equal to 'CurrencyBusiness' -->
		<xsl:if test="fpml:dayType != 'CurrencyBusiness'">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** dayType must be equal to 'CurrencyBusiness' in this context. Value = '<xsl:value-of select="fpml:dayType"/>'</text>
			</error>
		</xsl:if>
		<!-- Test that businessDayConvention is equal to 'NotApplicable' -->
		<xsl:if test="fpml:businessDayConvention != 'NotApplicable'">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** businessDayConvention must be equal to 'NotApplicable' in this context. Value = '<xsl:value-of select="fpml:businessDayConvention"/>'</text>
			</error>
		</xsl:if>
		<!-- Test that businessCentersReference element is not present -->
		<xsl:if test="fpml:businessCentersReference">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected businessCentersReference element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that businessCenters element is not present -->
		<xsl:if test="fpml:businessCenters">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected businessCenters element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that dateRelativeTo/@href is equal to 'valuationDate' -->
		<xsl:if test="fpml:dateRelativeTo/@href != 'valuationDate'">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** dateRelativeTo/@href must be equal to 'valuationDate' in this context. Value = '<xsl:value-of select="fpml:dateRelativeTo/@href"/>'</text>
			</error>
		</xsl:if>
	</xsl:template>
	<xsl:template match="fpml:feature">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!-- Test that swbAveragingDates sequence is supplied'-->
		<xsl:if test="not(/fpml:SWBML//fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEquityOptionDetails/fpml:swbAveragingDates)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** swbAveragingDates sequence is compulsory when an Asian feature exists.</text>
			</error>
		</xsl:if>
		<!-- Test that barrier element is not present -->
		<xsl:if test="fpml:barrier">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected barrier element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that knock element is not present -->
		<xsl:if test="fpml:knock">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected knock element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that passThrough element is not present -->
		<xsl:if test="fpml:passThrough">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected passThrough element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that averagingInOut is equal to 'out' -->
		<xsl:if test="not(fpml:asian/fpml:averagingInOut='Out')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** asian/averagingInOut must be equal to 'Out' in this context. Value = '<xsl:value-of select="fpml:asian/fpml:averagingInOut"/>'</text>
			</error>
		</xsl:if>
		<!-- Test that strikeFactor element is not present -->
		<xsl:if test="fpml:asian/fpml:strikeFactor">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected strikeFactor element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that averagingPeriodIn element is not present -->
		<xsl:if test="fpml:asian/fpml:averagingPeriodIn">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected averagingPeriodIn element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that averagingPeriodOut element is present -->
		<xsl:if test="not(fpml:asian/fpml:averagingPeriodOut)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Expected averagingPeriodOut element not encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that the schedule element is not present -->
		<xsl:if test="fpml:asian/fpml:averagingPeriodOut/fpml:schedule">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected schedule element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that averagingDatesTimes element is present -->
		<xsl:if test="not(fpml:asian/fpml:averagingPeriodOut/fpml:averagingDateTimes)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Expected averagingDateTimes element not encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that dateTime element is present -->
		<xsl:if test="not(fpml:asian/fpml:averagingPeriodOut/fpml:averagingDateTimes/fpml:dateTime)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Expected DateTime element not encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that marketDisruption element is present -->
		<xsl:if test="not(fpml:asian/fpml:averagingPeriodOut/fpml:marketDisruption)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Expected marketDisruption element not encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that swbAveragingFrequency element is present -->
		<xsl:if test="not(/fpml:SWBML//fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEquityOptionDetails/fpml:swbAveragingDates/fpml:swbAveragingFrequency)">
			<error>
				<text>*** ExpectedswbAveragingFrequency element not encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that swbAveragingFrequency element is equal to 'Custom' -->
		<xsl:if test="not(/fpml:SWBML//fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEquityOptionDetails/fpml:swbAveragingDates/fpml:swbAveragingFrequency ='Custom')">
			<error>
				<text>***Averaging Frequency must be equal to 'Custom' in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that swbAveragingStart element is present -->
		<xsl:if test="not(/fpml:SWBML//fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEquityOptionDetails/fpml:swbAveragingDates/fpml:swbAveragingStart)">
			<error>
				<text>*** Expected swbAveragingStart element not encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that swbAveragingEnd element is present -->
		<xsl:if test="not(/fpml:SWBML//fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEquityOptionDetails/fpml:swbAveragingDates/fpml:swbAveragingEnd)">
			<error>
				<text>*** Expected swbAveragingEnd element not encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that marketDisruptionScheme is equal to '' -->
		<xsl:if test="not(fpml:asian/fpml:averagingPeriodOut/fpml:marketDisruption = 'Modified Postponement' or fpml:asian/fpml:averagingPeriodOut/fpml:marketDisruption= 'Omission' or  fpml:asian/fpml:averagingPeriodOut/fpml:marketDisruption= 'Postponement')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** marketDisruptionScheme must be equal to 'ModifiedPostponement' or 'Omission' or 'Postponement' in this context. Value = '<xsl:value-of select="fpml:asian/fpml:averagingPeriodOut/fpml:marketDisruption"/>'</text>
			</error>
		</xsl:if>
	</xsl:template>
	<xsl:template match="fpml:fxFeature">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!--Test for invalid referenceCurrency -->
		<xsl:call-template name="isValidReferenceCurrency">
			<xsl:with-param name="elementName">referenceCurrency</xsl:with-param>
			<xsl:with-param name="elementValue">
				<xsl:value-of select="fpml:referenceCurrency"/>
			</xsl:with-param>
			<xsl:with-param name="testNumber"/>
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:call-template>
		<!--Apply tests for composite, crossCurrency or quanto only if these are present -->
		<xsl:if test="fpml:composite|fpml:crossCurrency">
			<xsl:apply-templates select="fpml:composite|fpml:crossCurrency">
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:apply-templates>
		</xsl:if>
		<xsl:if test="fpml:quanto">
			<xsl:apply-templates select="fpml:quanto">
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:apply-templates>
		</xsl:if>
	</xsl:template>
	<xsl:template match="fpml:composite|fpml:crossCurrency">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!--Test that determinationMethod is not present-->
		<xsl:if test="fpml:determinationMethod">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected determinationMethod in this context.</text>
			</error>
		</xsl:if>
		<!--Test that relativeDate is not present-->
		<xsl:if test="fpml:relativeDate">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected relativeDate in this context.</text>
			</error>
		</xsl:if>
		<xsl:apply-templates select="fpml:fxSpotRateSource">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<!--Test that swbReferenceFXRate is present-->
		<xsl:if test="/fpml:SWBML//fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEquityOptionDetails/fpml:swbEquityOptionPercentInput and not (/fpml:SWBML//fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEquityOptionDetails/fpml:swbReferenceFXRate)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** swbReferenceFXRate expected in this context.</text>
			</error>
		</xsl:if>
	</xsl:template>
	<xsl:template match="fpml:fxSpotRateSource">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<xsl:apply-templates select="fpml:primaryRateSource">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<!--Test that secondaryRateSource is not present-->
		<xsl:if test="fpml:secondaryRateSource">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected secondaryRateSource in this context.</text>
			</error>
		</xsl:if>
		<xsl:apply-templates select="fpml:fixingTime">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
	</xsl:template>
	<xsl:template match="fpml:primaryRateSource">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!--Test for invalid rateSource-->
		<xsl:call-template name="isValidRateSource">
			<xsl:with-param name="elementName">rateSource</xsl:with-param>
			<xsl:with-param name="elementValue">
				<xsl:value-of select="fpml:rateSource"/>
			</xsl:with-param>
			<xsl:with-param name="testNumber"/>
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:call-template>
		<!--Test for missing or unrecognised rateSourcePageScheme attribute value-->
		<xsl:variable name="rateSourcePageScheme">
			<xsl:value-of select="fpml:rateSourcePage/@rateSourcePageScheme"/>
		</xsl:variable>
		<xsl:if test="$rateSourcePageScheme != 'http://www.swapswire.com/spec/2006/rate-source-page-1-0'">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Missing or unrecognised rateSourcePage/@rateSourcePageScheme attribute value. Value = '<xsl:value-of select="$rateSourcePageScheme"/>'.</text>
			</error>
		</xsl:if>
		<!--Test for invalid rateSourcePage-->
		<xsl:call-template name="isValidRateSourcePage">
			<xsl:with-param name="elementName">rateSourcePage</xsl:with-param>
			<xsl:with-param name="elementValue">
				<xsl:value-of select="fpml:rateSourcePage"/>
			</xsl:with-param>
			<xsl:with-param name="testNumber"/>
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:call-template>
		<!--Test that rateSourcePageHeading element is not present-->
		<xsl:if test="fpml:rateSourcePageHeading">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected rateSourcePageHeading in this context.</text>
			</error>
		</xsl:if>
	</xsl:template>
	<xsl:template match="fpml:fixingTime">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!--Test for empty or invalid hourMinuteTime-->
		<xsl:call-template name="isValidTime">
			<xsl:with-param name="elementName">hourMinuteTime</xsl:with-param>
			<xsl:with-param name="elementValue">
				<xsl:value-of select="fpml:hourMinuteTime"/>
			</xsl:with-param>
			<xsl:with-param name="testNumber"/>
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:call-template>
		<!--Test for empty or invalid businessCentre-->
		<xsl:call-template name="isValidBusinessCenter">
			<xsl:with-param name="elementName">businessCenter</xsl:with-param>
			<xsl:with-param name="elementValue">
				<xsl:value-of select="fpml:businessCenter"/>
			</xsl:with-param>
			<xsl:with-param name="testNumber"/>
			<xsl:with-param name="assetClass">
				<xsl:value-of select="$assetClass"/>
			</xsl:with-param>
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:call-template>
	</xsl:template>
	<xsl:template match="fpml:quanto">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!-- Test that there are no child elements present-->
		<xsl:if test="not(count(child::*)=0)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected child elements  encountered in this context.</text>
			</error>
		</xsl:if>
		<!--Test that swbReferenceFXRate is present-->
		<xsl:if test="/fpml:SWBML//fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEquityOptionDetails/fpml:swbEquityOptionPercentInput and not (/fpml:SWBML//fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbEquityOptionDetails/fpml:swbReferenceFXRate)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** swbReferenceFXRate expected in this context.</text>
			</error>
		</xsl:if>
	</xsl:template>
	<xsl:template match="fpml:strike">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<xsl:choose>
			<xsl:when test="fpml:strikePrice">
				<!--Test, for trades that do not start forward, that strikePrice is a valid number and in the range 0 to 1,000,000.00000 when brokerConfirmationType is '2004EquityEuropeanInterdealer' or 'ISDA2007EquityEuropean' or 'EquityOptionEuropePrivate' or 'ISDA2004EquityAmericasInterdealer' or 'ISDA2008EquityAmericas' or 'ISDA2009EquityAmericas' or 'EquityOptionAmericasPrivate' or 'ISDA2010EquityEMEAInterdealer' or 'EquityOptionEMEAPrivate' -->
				<xsl:if test="$docsType='2004EquityEuropeanInterdealer' or $docsType='ISDA2004EquityAmericasInterdealer' or $docsType='ISDA2007EquityEuropean' or $docsType='EquityOptionEuropePrivate' or $docsType='ISDA2008EquityAmericas' or $docsType='ISDA2009EquityAmericas' or $docsType='EquityOptionAmericasPrivate' or $docsType='ISDA2010EquityEMEAInterdealer' or $docsType='EquityOptionEMEAPrivate' ">
					<xsl:call-template name="isValidNumber">
						<xsl:with-param name="elementName">strikePrice</xsl:with-param>
						<xsl:with-param name="elementValue">
							<xsl:value-of select="fpml:strikePrice"/>
						</xsl:with-param>
						<xsl:with-param name="minIncl">0</xsl:with-param>
						<xsl:with-param name="maxIncl">1000000.00000</xsl:with-param>
						<xsl:with-param name="maxDecs">5</xsl:with-param>
						<xsl:with-param name="context">
							<xsl:value-of select="$newContext"/>
						</xsl:with-param>
					</xsl:call-template>
				</xsl:if>
				<!--Test, for trades that do not start forward, that strikePrice is a valid number and in the range 0 to 9,999,999.999999 when brokerConfirmationType is 'ISDA2005EquityJapaneseInterdealer' or 'ISDA2008EquityJapanese' or 'ISDA2005EquityAsiaExcludingJapanInterdealer' or 'ISDA2008EquityAsiaExcludingJapan' or 'EquityOptionAEJPrivate'-->
				<xsl:if test="$docsType='ISDA2005EquityJapaneseInterdealer' or $docsType = 'ISDA2008EquityJapanese' or $docsType='ISDA2005EquityAsiaExcludingJapanInterdealer' or $docsType = 'ISDA2008EquityAsiaExcludingJapan' or $docsType='EquityOptionAEJPrivate'">
					<xsl:call-template name="isValidNumber">
						<xsl:with-param name="elementName">strikePrice</xsl:with-param>
						<xsl:with-param name="elementValue">
							<xsl:value-of select="fpml:strikePrice"/>
						</xsl:with-param>
						<xsl:with-param name="minIncl">0</xsl:with-param>
						<xsl:with-param name="maxIncl">9999999.999999</xsl:with-param>
						<xsl:with-param name="maxDecs">6</xsl:with-param>
						<xsl:with-param name="context">
							<xsl:value-of select="$newContext"/>
						</xsl:with-param>
					</xsl:call-template>
				</xsl:if>
				<!--Test, for trades that do not start forward, that strikePercentage element is not present-->
				<xsl:if test="fpml:strikePercentage">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Unexpected strikePercentage element encountered in this context.</text>
					</error>
				</xsl:if>
				<!--Test, for trades that do not start forward, that currency element is present when product type is 'Equity Share Option'-->
				<!--Test, for trades that do not start forward, that currency element is equal to equityPremium/paymentAmount/currency if product type is 'Equity Share Option' and Option is not Cross-Currency or Quanto settled -->
				<!--Test, for trades that do not start forward, that currency element is equal to fxFeature/referenceCurrency if product type is 'Equity Share Option' and Option is Cross-Currency or Quanto settled -->
				<xsl:if test="$productType='Equity Share Option'">
					<xsl:if test="not(fpml:currency)">
						<error>
							<context>
								<xsl:value-of select="$newContext"/>
							</context>
							<text>*** Missing currency element. Required in this context.</text>
						</error>
					</xsl:if>
					<xsl:if test="not($docsType = 'ISDA2008EquityJapanese' or $docsType='ISDA2010EquityEMEAInterdealer' or $docsType='EquityOptionEMEAPrivate' or $docsType='2004EquityEuropeanInterdealer' or $docsType='ISDA2007EquityEuropean' or $docsType='EquityOptionEuropePrivate')">
						<xsl:if test="not(fpml:currency = //fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:equityPremium/fpml:paymentAmount/fpml:currency) and not(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:fxFeature/fpml:crossCurrency or /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:fxFeature/fpml:quanto)">
							<error>
								<context>
									<xsl:value-of select="$newContext"/>
								</context>
								<text>*** The currency must equal equityPremium/paymentAmount/currency unless option is Cross-Currency or Quanto settled.</text>
							</error>
						</xsl:if>
					</xsl:if>
					<xsl:if test="not(fpml:currency = //fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:fxFeature/fpml:referenceCurrency) and (//fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:fxFeature/fpml:crossCurrency or //fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:fxFeature/fpml:quanto)">
						<error>
							<context>
								<xsl:value-of select="$newContext"/>
							</context>
							<text>*** The currency must equal fxFeature/referenceCurrency when option is Cross-Currency or Quanto settled.</text>
						</error>
					</xsl:if>
				</xsl:if>
				<!--Test, for trades that do not start forward, that currency element is not present if product type is 'Equity Index Option'-->
				<xsl:if test="fpml:currency and $productType='Equity Index Option'">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Unexpected currency element encountered in this context when product type is 'Equity Index Option'.</text>
					</error>
				</xsl:if>
			</xsl:when>
			<xsl:when test="fpml:strikePercentage">
				<!-- Test that a trade is not forward starting unless the brokerConfirmationType is '2004EquityEuropeanInterdealer' or 'ISDA2007EquityEuropean' or 'EquityOptionEuropePrivate' -->
				<xsl:if test="fpml:strikePercentage and $docsType != '2004EquityEuropeanInterdealer' and $docsType !='ISDA2008EquityAsiaExcludingJapan' and $docsType !='ISDA2007EquityEuropean' and $docsType !='EquityOptionEuropePrivate' ">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Unexpected strikePercentage element encountered in this context. Forward-starting options are only supported under the European Options MCA, and the 2008 AEJ MCA. Submitted brokerConfirmationType = '<xsl:value-of select="$docsType"/>'.</text>
					</error>
				</xsl:if>
				<!-- Test, for trades that start forward, that the strikPrice element is not present -->
				<xsl:if test="fpml:strikePrice">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Unexpected strikePrice element encountered in this context. Forward-starting trades should have their strike expressed as a strikePercentage to be determined on the strikDeterminationDate.</text>
					</error>
				</xsl:if>
				<!-- Test, for trades that start forward, that the strikeDeterminationDate element is present -->
				<xsl:if test="not(fpml:strikeDeterminationDate)">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Missing strikeDeterminationDate element in this context. Forward-starting trades should have their strike expressed as a strikePercentage to be determined on the strikDeterminationDate.</text>
					</error>
				</xsl:if>
				<!--Test, for trades that start forward, that strikePercentage is a valid percentage in the range 0 - 9.99999999 -->
				<xsl:call-template name="isValidNumber">
					<xsl:with-param name="elementName">strikePercentage</xsl:with-param>
					<xsl:with-param name="elementValue">
						<xsl:value-of select="fpml:strikePercentage"/>
					</xsl:with-param>
					<xsl:with-param name="minIncl">0</xsl:with-param>
					<xsl:with-param name="maxIncl">9.99999999</xsl:with-param>
					<xsl:with-param name="maxDecs">8</xsl:with-param>
					<xsl:with-param name="context">
						<xsl:value-of select="$newContext"/>
					</xsl:with-param>
				</xsl:call-template>
				<!-- Test that strikeDeterminationDate is a valid date -->
				<xsl:call-template name="isValidDate">
					<xsl:with-param name="elementName">strikeDeterminationDate</xsl:with-param>
					<xsl:with-param name="elementValue">
						<xsl:value-of select="fpml:strikeDeterminationDate/fpml:adjustableDate/fpml:unadjustedDate"/>
					</xsl:with-param>
					<xsl:with-param name="testNumber"/>
					<xsl:with-param name="context">
						<xsl:value-of select="$newContext"/>
					</xsl:with-param>
				</xsl:call-template>
				<!--Test, for trades that start forward, that currency element is not present-->
				<xsl:if test="fpml:currency">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Unexpected currency element encountered in this context when trade is forward starting.</text>
					</error>
				</xsl:if>
			</xsl:when>
		</xsl:choose>
	</xsl:template>
	<xsl:template match="fpml:equityPremium">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!--Test that payerPartyReference/@href is equal to //FpML/trade/equityOptionTransactionSupplement/buyerPartyReference/@href (payer of premium is option buyer)-->
		<xsl:if test="not(fpml:payerPartyReference/@href = /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:buyerPartyReference/@href)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Invalid payerPartyReference/@href attribute value. The payerPartyReference/@href must be equal to //FpML/trade/equityOptionTransactionSupplement/buyerPartyReference/@href (payer of premium is option buyer).</text>
			</error>
		</xsl:if>
		<!--Test that receiverPartyReference/@href is equal to //FpML/trade/equityOptionTransactionSupplement/sellerPartyReference/@href (receiver of premium is option seller)-->
		<xsl:if test="not(fpml:receiverPartyReference/@href = /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:sellerPartyReference/@href)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Invalid receiverPartyReference/@href attribute value. The receiverPartyReference/@href must be equal to //FpML/trade/equityOptionTransactionSupplement/sellerPartyReference/@href (receiver of premium is option seller).</text>
			</error>
		</xsl:if>
		<!--Test that premiumType element is not present-->
		<xsl:if test="fpml:premiumType">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected premiumType element encountered in this context.</text>
			</error>
		</xsl:if>
		<!--Test that paymentAmount is present-->
		<xsl:if test="not(fpml:paymentAmount)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Missing paymentAmount element. Required in this context.</text>
			</error>
		</xsl:if>
		<xsl:apply-templates select="fpml:paymentAmount">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<!--Test that paymentAmount/currency is equal to pricePerOption/currency-->
		<xsl:if test="not(fpml:paymentAmount/fpml:currency = fpml:pricePerOption/fpml:currency)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** The paymentAmount/currency and pricePerOption/currency must be equal.</text>
			</error>
		</xsl:if>
		<!--Test that paymentDate is present-->
		<xsl:if test="not(fpml:paymentDate)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Missing paymentDate element. Required in this context.</text>
			</error>
		</xsl:if>
		<xsl:apply-templates select="fpml:paymentDate">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<!--Test that swapPremium element is not present-->
		<xsl:if test="fpml:swapPremium">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected swapPremium element encountered in this context.</text>
			</error>
		</xsl:if>
		<!--Test that pricePerOption is present-->
		<xsl:if test="not(fpml:pricePerOption)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Missing pricePerOption element. Required in this context.</text>
			</error>
		</xsl:if>
		<xsl:apply-templates select="fpml:pricePerOption">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<!--Test that percentageOfNotional element is not present-->
		<xsl:if test="fpml:percentageOfNotional">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected percentageOfNotional element encountered in this context.</text>
			</error>
		</xsl:if>
	</xsl:template>
	<xsl:template match="fpml:paymentDate">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<xsl:apply-templates select="fpml:dateAdjustments">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
	</xsl:template>
	<xsl:template match="fpml:dateAdjustments">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!--Test that businessDayConvention element contains the value 'NotApplicable'-->
		<xsl:if test="not(fpml:businessDayConvention[.='NotApplicable'])">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Invalid businessDayConvention element value. Must contain 'NotApplicable' when product type is 'Equity Share Option', 'Equity Index Option', 'Share Variance Swap' or 'Index Variance Swap'.</text>
			</error>
		</xsl:if>
		<!--Test that businessCenters element is not present-->
		<xsl:if test="fpml:businessCenters">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected businessCenters element encountered in this context when product type is 'Equity Share Option', 'Equity Index Option', 'Share Variance Swap' or 'Index Variance Swap'.</text>
			</error>
		</xsl:if>
		<!--Test that businessCentersReference element is not present-->
		<xsl:if test="fpml:businessCentersReference">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected businessCentersReference element encountered in this context.</text>
			</error>
		</xsl:if>
	</xsl:template>
	<xsl:template match="fpml:pricePerOption">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!--Test that amount is a valid number and in the range 0 to 999999.99999 when brokerConfirmationType is '2004EquityEuropeanInterdealer' or 'ISDA2007EquityEuropean' or 'EquityOptionEuropePrivate' -->
		<xsl:if test="$docsType='2004EquityEuropeanInterdealer' or $docsType='ISDA2007EquityEuropean' or $docsType='EquityOptionEuropePrivate' ">
			<xsl:call-template name="isValidNumber">
				<xsl:with-param name="elementName">amount</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:amount"/>
				</xsl:with-param>
				<xsl:with-param name="minIncl">0</xsl:with-param>
				<xsl:with-param name="maxIncl">999999.99999</xsl:with-param>
				<xsl:with-param name="maxDecs">5</xsl:with-param>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<!--Test that amount is a valid number and in the range 0 to 999999.999999 when brokerConfirmationType is 'ISDA2004EquityAmericasInterdealer' or 'ISDA2008EquityAmericas' or 'ISDA2009EquityAmericas' or 'EquityOptionAmericasPrivate' or 'ISDA2010EquityEMEAInterdealer' or 'EquityOptionEMEAPrivate' -->
		<xsl:if test="$docsType='ISDA2004EquityAmericasInterdealer' or $docsType='ISDA2008EquityAmericas' or $docsType='ISDA2009EquityAmericas' or $docsType='EquityOptionAmericasPrivate' or $docsType='ISDA2010EquityEMEAInterdealer' or $docsType='EquityOptionEMEAPrivate' ">
			<xsl:call-template name="isValidNumber">
				<xsl:with-param name="elementName">amount</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:amount"/>
				</xsl:with-param>
				<xsl:with-param name="minIncl">0</xsl:with-param>
				<xsl:with-param name="maxIncl">999999.999999</xsl:with-param>
				<xsl:with-param name="maxDecs">6</xsl:with-param>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<!--Test that amount is a valid number and in the range 0 to 999999.99999999 when brokerConfirmationType is 'ISDA2005EquityAsiaExcludingJapanInterdealer' or 'ISDA2008EquityAsiaExcludingJapan' or 'EquityOptionAEJPrivate'-->
		<xsl:if test=" $docsType='ISDA2005EquityAsiaExcludingJapanInterdealer' or $docsType='EquityOptionAEJPrivate' or $docsType='ISDA2008EquityAsiaExcludingJapan'">
			<xsl:call-template name="isValidNumber">
				<xsl:with-param name="elementName">amount</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:amount"/>
				</xsl:with-param>
				<xsl:with-param name="minIncl">0</xsl:with-param>
				<xsl:with-param name="maxIncl">999999.99999999</xsl:with-param>
				<xsl:with-param name="maxDecs">8</xsl:with-param>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<!--Test that amount is a valid number and in the range 0 to 999999.99999 when brokerConfirmationType is 'ISDA2005EquityJapaneseInterdealer' or 'ISDA2008EquityJapanese'-->
		<xsl:if test="$docsType='ISDA2005EquityJapaneseInterdealer' or $docsType = 'ISDA2008EquityJapanese'">
			<xsl:call-template name="isValidNumber">
				<xsl:with-param name="elementName">amount</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:amount"/>
				</xsl:with-param>
				<xsl:with-param name="minIncl">0</xsl:with-param>
				<xsl:with-param name="maxIncl">999999.99999</xsl:with-param>
				<xsl:with-param name="maxDecs">5</xsl:with-param>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
	</xsl:template>
	<!--DISPERSION VARIANCE SWAP SPECIFIC ITEMS, ADDED BY JC. FEB 2009.-->
	<xsl:template match="fpml:varianceSwapTransactionSupplement">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!--Start of Dispersion Variance specific items -->
		<xsl:if test="$productType='Dispersion Variance Swap'">
			<!-- Test that productType element is not present -->
			<xsl:if test="fpml:productType">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Unexpected productType element encountered in this context.</text>
				</error>
			</xsl:if>
			<!-- Test that productId element is not present -->
			<xsl:if test="fpml:productId">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Unexpected productId element encountered in this context.</text>
				</error>
			</xsl:if>
			<!-- Test that varianceLeg element is present -->
			<xsl:if test="not(fpml:varianceLeg)">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Unexpected equityLeg element encountered in this context.</text>
				</error>
			</xsl:if>
			<!-- Test that localJurisdiction element is not present -->
			<xsl:if test="fpml:localJurisdiction">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Unexpected mutualEarlyTermination element encountered in this context.</text>
				</error>
			</xsl:if>
			<!-- Test that relevantJurisdiction element is not present -->
			<xsl:if test="fpml:relevantJurisdiction">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Unexpected mutualEarlyTermination element encountered in this context.</text>
				</error>
			</xsl:if>
			<!--Test that multipleExchangeIndexAnnexFallback element is not present-->
			<xsl:if test="fpml:multipleExchangeIndexAnnexFallback">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Unexpected multipleExchangeIndexAnnexFallback element encountered in this context.</text>
				</error>
			</xsl:if>
			<xsl:apply-templates select="fpml:varianceLeg">
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:apply-templates>
		</xsl:if>
	</xsl:template>
	<xsl:template match="fpml:valuation">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!-- Test that valuationDates element is not present-->
		<xsl:if test="fpml:valuationDates">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected valuationDates element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that valuationTimeType element is not present -->
		<xsl:if test="fpml:valuationTimeType">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected valuationTimeType element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that valuationTime element is not present-->
		<xsl:if test="fpml:valuationTime">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected valuationTime element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that futuresPriceValuation element is not present for share legs-->
		<xsl:if test="fpml:futuresPriceValuation and  //fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:varianceSwapTransactionSupplement/fpml:underlyer/fpml:singleUnderlyer//fpml:equity">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected futuresPriceValuation element encountered in this context when underlyer is a share</text>
			</error>
		</xsl:if>
		<!-- Test for empty or invalid futuresPriceValuation element, if present-->
		<xsl:choose>
			<xsl:when test="fpml:futuresPriceValuation">
				<xsl:call-template name="isValidBoolean">
					<xsl:with-param name="elementName">futuresPriceValuation</xsl:with-param>
					<xsl:with-param name="elementValue">
						<xsl:value-of select="fpml:futuresPriceValuation"/>
					</xsl:with-param>
					<xsl:with-param name="testNumber"/>
					<xsl:with-param name="context">
						<xsl:value-of select="$newContext"/>
					</xsl:with-param>
				</xsl:call-template>
			</xsl:when>
		</xsl:choose>
		<!-- Test that optionsPriceValuation element is not present-->
		<xsl:if test="fpml:optionsPriceValuation">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected optionsPriceValuation element encountered in this context.</text>
			</error>
		</xsl:if>
		<xsl:apply-templates select="fpml:valuationDate">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
	</xsl:template>
	<xsl:template match="fpml:equityEuropeanExercise">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<xsl:apply-templates select="fpml:expirationDate">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<!-- Test that equityExpirationTime is present only where the field is applicable -->
		<xsl:variable name="equityExpirationTimeFieldApplicable">
			<xsl:choose>
				<xsl:when test="$docsType = 'ISDA2009EquityAmericas' and ($productType = 'Equity Index Option' or $productType = 'Equity Share Option') and fpml:equityExpirationTimeType = 'SpecificTime' ">true</xsl:when>
				<xsl:when test="$docsType = 'EquityOptionAmericasPrivate' and ($productType = 'Equity Index Option' or $productType = 'Equity Share Option') and fpml:equityExpirationTimeType = 'SpecificTime' ">true</xsl:when>
				<xsl:otherwise>false</xsl:otherwise>
			</xsl:choose>
		</xsl:variable>
		<xsl:if test="fpml:equityExpirationTime and $equityExpirationTimeFieldApplicable = 'false' ">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected equityExpirationTime element encountered in this context.</text>
			</error>
		</xsl:if>
		<!--Test for empty or equityExpirationTime//hourMinuteTime -->
		<xsl:if test="fpml:equityExpirationTime">
			<xsl:call-template name="isValidHourMinuteTime">
				<xsl:with-param name="elementName">equityExpirationTime/hourMinuteTime</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:equityExpirationTime/fpml:hourMinuteTime"/>
				</xsl:with-param>
				<xsl:with-param name="testNumber"/>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<!--Test for empty or invalid equityExpirationTimeType  -->
		<xsl:call-template name="isValidEquityExpirationTimeType">
			<xsl:with-param name="elementName">equityExpirationTimeType</xsl:with-param>
			<xsl:with-param name="elementValue">
				<xsl:value-of select="fpml:equityExpirationTimeType"/>
			</xsl:with-param>
			<xsl:with-param name="testNumber"/>
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:call-template>
		<xsl:if test="$productType = 'Equity Index Option' and ($docsType='ISDA2008EquityAmericas')">
			<xsl:if test="fpml:equityExpirationTimeType='OSP' and not(//fpml:futuresPriceValuation='true')">
				<error>
					<context>
						<xsl:value-of select="$context"/>
					</context>
					<text>*** When product type is 'Equity Index Option'  and Docs Type is 'ISDA2008EquityAmericas', the 'OSP' can only be supplied when fpml:futuresPriceValuation is 'true'.</text>
				</error>
			</xsl:if>
		</xsl:if>
		<xsl:if test="$productType = 'Equity Share Option' and ($docsType='ISDA2004EquityAmericasInterdealer' or $docsType='ISDA2008EquityAmericas')">
			<xsl:if test="(fpml:equityExpirationTimeType='Open') and not(fpml:settlementType='Cash') and not(//fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:equityExercise/fpml:equityAmericanExercise)">
				<error>
					<context>
						<xsl:value-of select="$context"/>
					</context>
					<text>***  When product type is 'Equity Share Option' and Docs Type is 'ISDA2004EquityAmericasInterdealer' or 'ISDA2008EquityAmericas', 'Open' can only be supplied when option style is 'American' and SettlementType is 'Cash'.</text>
				</error>
			</xsl:if>
		</xsl:if>
	</xsl:template>
	<xsl:template match="fpml:expirationDate|fpml:commencementDate|fpml:settlementMethodElectionDate">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!--Test that relativeDate element is not present-->
		<xsl:if test="fpml:relativeDate">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected relativeDate element encountered in this context.</text>
			</error>
		</xsl:if>
		<xsl:apply-templates select="fpml:adjustableDate">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
	</xsl:template>
	<xsl:template match="fpml:equityAmericanExercise">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<xsl:apply-templates select="fpml:commencementDate">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<xsl:apply-templates select="fpml:expirationDate">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<!--Test that the commencementDate/adjustableDate/unadjustedDate is equal to the //FpML/trade/tradeHeader/tradeDate-->
		<xsl:if test="not(fpml:commencementDate/fpml:adjustableDate/fpml:unadjustedDate = //fpml:FpML/fpml:trade/fpml:tradeHeader/fpml:tradeDate)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** The commencementDate/adjustableDate/unadjustedDate must equal the //FpML/trade/tradeHeader/tradeDate (American exercise period must commence on the trade date).</text>
			</error>
		</xsl:if>
		<!--Test that latestExerciseTime element is not present-->
		<xsl:if test="fpml:latestExerciseTime">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected latestExerciseTime element encountered in this context.</text>
			</error>
		</xsl:if>
		<!--Test that latestExerciseTimeType element is only present when docs type is 'ISDA2009EquityAmericas' or 'EquityOptionAmericasPrivate' -->
		<xsl:if test="fpml:latestExerciseTimeType">
			<xsl:choose>
				<xsl:when test="$docsType='ISDA2009EquityAmericas'"/>
				<xsl:when test="$docsType='EquityOptionAmericasPrivate'"/>
				<xsl:otherwise>
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Unexpected latestExerciseTimeType element encountered in this context.</text>
					</error>
				</xsl:otherwise>
			</xsl:choose>
		</xsl:if>
		<!-- Test that equityExpirationTime is present only where the field is applicable -->
		<xsl:variable name="equityExpirationTimeFieldApplicable">
			<xsl:choose>
				<xsl:when test="$docsType = 'ISDA2009EquityAmericas' and ($productType = 'Equity Index Option' or $productType = 'Equity Share Option') and fpml:equityExpirationTimeType = 'SpecificTime' ">true</xsl:when>
				<xsl:when test="$docsType = 'EquityOptionAmericasPrivate' and ($productType = 'Equity Index Option' or $productType = 'Equity Share Option') and fpml:equityExpirationTimeType = 'SpecificTime' ">true</xsl:when>
				<xsl:otherwise>false</xsl:otherwise>
			</xsl:choose>
		</xsl:variable>
		<xsl:if test="fpml:equityExpirationTime and $equityExpirationTimeFieldApplicable = 'false' ">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected equityExpirationTime element encountered in this context.</text>
			</error>
		</xsl:if>
		<!--Test for empty or equityExpirationTime//hourMinuteTime -->
		<xsl:if test="fpml:equityExpirationTime">
			<xsl:call-template name="isValidHourMinuteTime">
				<xsl:with-param name="elementName">equityExpirationTime/hourMinuteTime</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:equityExpirationTime/fpml:hourMinuteTime"/>
				</xsl:with-param>
				<xsl:with-param name="testNumber"/>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<!--Test that equityExpirationTime/businessCenter has a value of 'NotApplicable', if present -->
		<xsl:if test="fpml:equityExpirationTime/fpml:businessCenter">
			<xsl:if test="not(fpml:equityExpirationTime/fpml:businessCenter = 'NotApplicable')">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Invalid businessCenter element value. Must contain 'NotApplicable' in this context. Value = '<xsl:value-of select="fpml:equityExpirationTime/fpml:businessCenter"/>
					</text>
				</error>
			</xsl:if>
		</xsl:if>
		<!--Test for empty or invalid equityExpirationTimeType  -->
		<xsl:call-template name="isValidEquityExpirationTimeType">
			<xsl:with-param name="elementName">equityExpirationTimeType</xsl:with-param>
			<xsl:with-param name="elementValue">
				<xsl:value-of select="fpml:equityExpirationTimeType"/>
			</xsl:with-param>
			<xsl:with-param name="testNumber"/>
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:call-template>
		<!-- Test that equityMultipleExercise is present only where the field is applicable -->
		<xsl:variable name="equityMultipleExerciseFieldApplicable">
			<xsl:choose>
				<xsl:when test="$docsType = 'ISDA2009EquityAmericas' ">true</xsl:when>
				<xsl:when test="$docsType = 'EquityOptionAmericasPrivate' ">true</xsl:when>
				<xsl:when test="$docsType = 'ISDA2010EquityEMEAInterdealer' ">true</xsl:when>
				<xsl:when test="$docsType = 'EquityOptionEMEAPrivate' ">true</xsl:when>
				<xsl:otherwise>false</xsl:otherwise>
			</xsl:choose>
		</xsl:variable>
		<xsl:if test="fpml:equityMultipleExercise and $equityMultipleExerciseFieldApplicable = 'false' ">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected equityMultipleExercise element encountered in this context.</text>
			</error>
		</xsl:if>
		<xsl:if test="$productType = 'Equity Index Option' and ($docsType='ISDA2004EquityAmericasInterdealer' or $docsType='ISDA2008EquityAmericas')">
			<xsl:if test="fpml:equityExpirationTimeType='OSP' and not(//fpml:futuresPriceValuation='true')">
				<error>
					<context>
						<xsl:value-of select="$context"/>
					</context>
					<text>*** When product type is 'Equity Index Option'  and Docs Type is 'ISDA2004EquityAmericasInterdealer' or 'ISDA2008EquityAmericas', the 'OSP' can only be supplied when fpml:futuresPriceValuation is 'true'.</text>
				</error>
			</xsl:if>
		</xsl:if>
		<xsl:if test="$productType = 'Equity Share Option' and ($docsType='ISDA2004EquityAmericasInterdealer' or $docsType='ISDA2008EquityAmericas')">
			<xsl:if test="(fpml:equityExpirationTimeType='Open' or fpml:equityExpirationTimeType='Close') and not(fpml:settlementType='Cash') and not(//fpml:FpML/fpml:trade/fpml:equityOptionTransactionSupplement/fpml:equityExercise/fpml:equityAmericanExercise)">
				<error>
					<context>
						<xsl:value-of select="$context"/>
					</context>
					<text>***  When product type is 'Equity Share Option'  and Docs Type is 'ISDA2004EquityAmericasInterdealer' or 'ISDA2008EquityAmericas', the 'Open' and 'Close' can only be supplied when option style is 'American' and SettlementType is 'Cash'.</text>
				</error>
			</xsl:if>
		</xsl:if>
	</xsl:template>
	<!--DIVIDEND SWAP SPECIFIC ITEMS, added by JC-->
	<xsl:template match="fpml:dividendSwapTransactionSupplement">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!-- Test that productType element is not present -->
		<xsl:if test="fpml:productType">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected productType element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that productId element is not present -->
		<xsl:if test="fpml:productId">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected productId element encountered in this context.</text>
			</error>
		</xsl:if>
		<!--DIVIDEND SWAP DIVIDEND LEG SPECIFIC ITEMS-->
		<!--Test that payerPartyReference/@href value has a corresponding //FpML/party/@id value-->
		<xsl:variable name="payer">
			<xsl:value-of select="fpml:dividendLeg/fpml:payerPartyReference/@href"/>
		</xsl:variable>
		<xsl:if test="not(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=$payer])">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** The payerPartyReference/@href value does not match an //FpML/party/@id value for any party. Value = '<xsl:value-of select="$payer"/>'.</text>
			</error>
		</xsl:if>
		<!--Test that receiverPartyReference/@href value has a corresponding //FpML/party/@id value-->
		<xsl:variable name="receiver">
			<xsl:value-of select="fpml:dividendLeg/fpml:receiverPartyReference/@href"/>
		</xsl:variable>
		<xsl:if test="not(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=$receiver])">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** The receiverPartyReference/@href value does not match an //FpML/party/@id value for any party. Value = '<xsl:value-of select="$receiver"/>'.</text>
			</error>
		</xsl:if>
		<!--Test that payerPartyReference/@href and receiverPartyReference/@href are not the same-->
		<xsl:if test="$payer=$receiver">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** payerPartyReference/@href and receiverPartyReference/@href values are the same.</text>
			</error>
		</xsl:if>
		<!--DIVIDEND SWAP UNDERLIER SPECIFIC ITEMS-->
		<!-- Test that instrumentId element is present-->
		<xsl:if test="not(fpml:dividendLeg/fpml:underlyer/fpml:singleUnderlyer//fpml:instrumentId)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Expected instrumentId element not found in this context.</text>
			</error>
		</xsl:if>
		<!--Test for empty or invalid currency-->
		<xsl:if test="fpml:dividendLeg/fpml:underlyer/fpml:singleUnderlyer//fpml:currency">
			<xsl:call-template name="isValidCurrency">
				<xsl:with-param name="elementName">currency</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:dividendLeg/fpml:underlyer/fpml:singleUnderlyer//fpml:currency"/>
				</xsl:with-param>
				<xsl:with-param name="testNumber"/>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<xsl:if test="$docsType='ISDA2008DividendSwapJapan' or $docsType='ISDA2008DividendSwapJapaneseRev1'">
			<!-- Test that index/exchangeId element has a value of 'TYO' -->
			<xsl:if test="not(fpml:dividendLeg/fpml:underlyer/fpml:singleUnderlyer/fpml:index/fpml:exchangeId = 'TYO') ">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Unexpected exchangeId value encountered in this context. The value must be 'TYO' </text>
				</error>
			</xsl:if>
		</xsl:if>
		<xsl:if test="not($docsType='ISDA2008DividendSwapJapan' or $docsType='ISDA2008DividendSwapJapaneseRev1')">
			<!-- Test that relatedExchangeId element is present-->
			<xsl:if test="not(fpml:dividendLeg/fpml:underlyer/fpml:singleUnderlyer//fpml:relatedExchangeId)">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Expected relatedExchangeId element not found in this context.</text>
				</error>
			</xsl:if>
		</xsl:if>
		<xsl:if test="$docsType='ISDA2008DividendSwapJapan' or $docsType='ISDA2008DividendSwapJapaneseRev1'">
			<!-- Test that relatedExchangeId element is NOT present-->
			<xsl:if test="fpml:dividendLeg/fpml:underlyer/fpml:singleUnderlyer//fpml:relatedExchangeId">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Unexpected relatedExchangeId element encountered in this context.</text>
				</error>
			</xsl:if>
		</xsl:if>
		<!-- Test that openUnits element is present -->
		<xsl:if test="not(fpml:dividendLeg/fpml:underlyer/fpml:singleUnderlyer/fpml:openUnits)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** MissingopenUnits element in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that settlementType element is present -->
		<xsl:if test="not(fpml:dividendLeg/fpml:settlementType)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Missing settlementType element in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that settlementDate element is not present -->
		<xsl:if test="fpml:dividendLeg/fpml:settlementDate">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected settlementDate element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that effectiveDate element is not present -->
		<xsl:if test="fpml:dividendLeg/fpml:effectiveDate">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected effectiveDate element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that terminationDate element is not present -->
		<xsl:if test="fpml:dividendLeg/fpml:terminationDate">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected terminationDate element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that fxFeature element is not present -->
		<xsl:if test="fpml:dividendLeg/fpml:fxFeature">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected fxFeature element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that settlementType element is equal to 'Cash' -->
		<xsl:if test="not(fpml:dividendLeg/fpml:settlementType='Cash')">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>***Settlement Type must be equal to 'Cash' in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that settlementAmount element is not present -->
		<xsl:if test="fpml:dividendLeg/fpml:settlementAmount">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** settlementAmount element encountered, not expected in this context.</text>
			</error>
		</xsl:if>
		<!--Test for empty or invalid currency-->
		<xsl:if test="fpml:dividendLeg/fpml:settlementCurrency">
			<xsl:call-template name="isValidCurrency">
				<xsl:with-param name="elementName">settlementCurrency</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:dividendLeg/fpml:settlementCurrency"/>
				</xsl:with-param>
				<xsl:with-param name="testNumber"/>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<!-- Test that settlementCurrency element is present -->
		<xsl:if test="not(fpml:dividendLeg/fpml:settlementCurrency)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Missing settlementCurrency element, expected in this context.</text>
			</error>
		</xsl:if>
		<xsl:if test="not($docsType='ISDA2008DividendSwapJapan' or $docsType='ISDA2008DividendSwapJapaneseRev1')">
			<!-- Test that declaredCashDividendPercentage element is present -->
			<xsl:if test="not(fpml:dividendLeg/fpml:declaredCashDividendPercentage)">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Missing declaredCashDividendPercentage element in this context.</text>
				</error>
			</xsl:if>
			<!-- Test that declaredCashEquivalentDividendPercentage element is present -->
			<xsl:if test="not(fpml:dividendLeg/fpml:declaredCashEquivalentDividendPercentage)">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Missing declaredCashEquivalentDividendPercentage element in this context.</text>
				</error>
			</xsl:if>
		</xsl:if>
		<xsl:if test="$docsType='ISDA2008DividendSwapJapan' or $docsType='ISDA2008DividendSwapJapaneseRev1'">
			<!-- Test that declaredCashDividendPercentage element is NOT present -->
			<xsl:if test="fpml:dividendLeg/fpml:declaredCashDividendPercentage">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Unexpected declaredCashDividendPercentage element encountered in this context.</text>
				</error>
			</xsl:if>
			<!-- Test that declaredCashEquivalentDividendPercentage element is NOT present -->
			<xsl:if test="fpml:dividendLeg/fpml:declaredCashEquivalentDividendPercentage">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Unexpected declaredCashEquivalentDividendPercentage element encountered in this context.</text>
				</error>
			</xsl:if>
		</xsl:if>
		<!--Test that declaredCashDividendPercentage is a valid number and in the range 0.0001 to 1.0000'-->
		<xsl:if test="fpml:dividendLeg/fpml:declaredCashDividendPercentage">
			<xsl:call-template name="isValidNumber">
				<xsl:with-param name="elementName">declaredCashDividendPercentage</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:dividendLeg/fpml:declaredCashDividendPercentage"/>
				</xsl:with-param>
				<xsl:with-param name="minIncl">0.0001</xsl:with-param>
				<xsl:with-param name="maxIncl">1.0000</xsl:with-param>
				<xsl:with-param name="maxDecs">4</xsl:with-param>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<!--Test that declaredCashEquivalentDividendPercentage is a valid number and in the range 0.0001 to 1.0000'-->
		<xsl:if test="fpml:dividendLeg/fpml:declaredCashEquivalentDividendPercentage">
			<xsl:call-template name="isValidNumber">
				<xsl:with-param name="elementName">declaredCashDividendPercentage</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:dividendLeg/fpml:declaredCashEquivalentDividendPercentage"/>
				</xsl:with-param>
				<xsl:with-param name="minIncl">0.0001</xsl:with-param>
				<xsl:with-param name="maxIncl">1.0000</xsl:with-param>
				<xsl:with-param name="maxDecs">4</xsl:with-param>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<!-- Test that dividendPeriod element is present -->
		<xsl:if test="not(fpml:dividendLeg/fpml:dividendPeriod)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Missing dividendPeriod element in this context.</text>
			</error>
		</xsl:if>
		<!--TESTS THAT CONTENT OF DIVIDEND PERIODS ARE VALID - FOR DIVIDEND SWAPS-->
		<xsl:variable name="reldate1">
			<xsl:value-of select="fpml:dividendLeg/fpml:dividendPeriod/fpml:paymentDate/fpml:relativeDate/fpml:periodMultiplier"/>
		</xsl:variable>
		<xsl:variable name="relmult1">
			<xsl:value-of select="fpml:dividendLeg/fpml:dividendPeriod/fpml:paymentDate/fpml:relativeDate/fpml:period"/>
		</xsl:variable>
		<!-- Test that number of dividend periods is equal to the number of fixed payments -->
		<xsl:if test="count(fpml:dividendLeg/fpml:dividendPeriod) != count(fpml:fixedLeg/fpml:fixedPayment)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Number of Dividend Periods (<xsl:value-of select="count(fpml:dividendLeg/fpml:dividendPeriod)"/>) is different to the number of Fixed payments (<xsl:value-of select="count(fpml:fixedLeg/fpml:fixedPayment)"/>) in this context.</text>
			</error>
		</xsl:if>
		<xsl:for-each select="fpml:dividendLeg/fpml:dividendPeriod">
			<!--Test for empty dividendPeriod/@id value-->
			<xsl:variable name="divid">
				<xsl:value-of select="./@id"/>
			</xsl:variable>
			<xsl:choose>
				<xsl:when test="$divid != ''"/>
				<xsl:otherwise>
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Empty dividendPeriod/@id attribute.</text>
					</error>
				</xsl:otherwise>
			</xsl:choose>
			<!-- Test that unadjustedStartDate is present -->
			<xsl:if test="not(fpml:unadjustedStartDate)">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Missing element in this context.</text>
				</error>
			</xsl:if>
			<!-- Test that unadjustedStartDate is a valid date -->
			<xsl:call-template name="isValidDate">
				<xsl:with-param name="elementName">unadjustedStartDate</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:unadjustedStartDate"/>
				</xsl:with-param>
				<xsl:with-param name="testNumber"/>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
			<!-- Test that unadjustedEndDate is present -->
			<xsl:if test="not(fpml:unadjustedEndDate)">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Missing unadjusted end date element expected  in this context.</text>
				</error>
			</xsl:if>
			<!-- Test that unadjustedEndDate is a valid date -->
			<xsl:call-template name="isValidDate">
				<xsl:with-param name="elementName">unadjustedEndDate</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:unadjustedEndDate"/>
				</xsl:with-param>
				<xsl:with-param name="testNumber"/>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
			<!--Test for empty unadjustedEndDate/@id value-->
			<xsl:if test="not($docsType='ISDA2008DividendSwapJapan' or $docsType='ISDA2008DividendSwapJapaneseRev1')">
				<xsl:variable name="endid">
					<xsl:value-of select="fpml:unadjustedEndDate/@id"/>
				</xsl:variable>
				<xsl:choose>
					<xsl:when test="$endid != ''"/>
					<xsl:otherwise>
						<error>
							<context>
								<xsl:value-of select="$newContext"/>
							</context>
							<text>*** Empty unadjustedEndDate/@id attribute.</text>
						</error>
					</xsl:otherwise>
				</xsl:choose>
			</xsl:if>
			<!-- Test that dateAdjustments is present -->
			<xsl:if test="not(fpml:dateAdjustments)">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Missing dateadjustments element in this context.</text>
				</error>
			</xsl:if>
			<!-- Test that dateAdjustments/businessDayConvention is present -->
			<xsl:if test="not(fpml:paymentDate/fpml:relativeDate/fpml:businessDayConvention)">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Missing businessDayConention element in this context.</text>
				</error>
			</xsl:if>
			<!--Test that businessDayConvention element contains the value 'NotApplicable'-->
			<xsl:if test="not(fpml:paymentDate/fpml:relativeDate/fpml:businessDayConvention[.='FOLLOWING'])">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Invalid businessDayConvention element value. Must contain 'FOLLOWING' when product type is 'Share Dividend Swap' or 'Index Dividend Swap'</text>
				</error>
			</xsl:if>
			<!--Test that businessDayConvention element contains the value 'NotApplicable'-->
			<xsl:if test="not(fpml:dateAdjustments/fpml:businessDayConvention[.='NotApplicable'])">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Invalid businessDayConvention element value. Must contain 'NotApplicable' when product type is 'Share Dividend Swap' or 'Index Dividend Swap'</text>
				</error>
			</xsl:if>
			<!-- Test that businessCentersReference element is not present -->
			<xsl:if test="fpml:dateAdjustments/fpml:businessCentersReference">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Unexpected businessCentersReference element encountered in this context.</text>
				</error>
			</xsl:if>
			<!-- Test that businessCenters element is not present -->
			<xsl:if test="fpml:dateAdjustments/fpml:businessCenters">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Unexpected businessCenters element encountered in this context.</text>
				</error>
			</xsl:if>
			<!-- Test that fixedStrike is present -->
			<xsl:if test="not(fpml:fixedStrike)">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Missing fixedStrike element in this context.</text>
				</error>
			</xsl:if>
			<!--Test that DividendLegPayment/paymentDate is present-->
			<xsl:if test="not(fpml:paymentDate)">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Missing paymentDate 1 element, expected in this context.</text>
				</error>
			</xsl:if>
			<!--Test for empty paymentdate/@id value-->
			<xsl:variable name="payid">
				<xsl:value-of select="fpml:paymentDate/@id"/>
			</xsl:variable>
			<xsl:choose>
				<xsl:when test="$payid != ''"/>
				<xsl:otherwise>
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Empty paymentDate/@id attribute.</text>
					</error>
				</xsl:otherwise>
			</xsl:choose>
			<!--Test for empty or invalid periodMultiplier-->
			<xsl:call-template name="isValidPeriodMultiplier">
				<xsl:with-param name="elementName">periodMultiplier</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:paymentDate/fpml:relativeDate/fpml:periodMultiplier"/>
				</xsl:with-param>
				<xsl:with-param name="testNumber"/>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
			<!-- Test that adjustableDate element is not present -->
			<xsl:if test="fpml:paymentDate/fpml:adjustableDate">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Unexpected adjustableDate element encountered in this context.</text>
				</error>
			</xsl:if>
			<!-- Test that @id is not present for relativeDate-->
			<xsl:if test="fpml:paymentDate/fpml:relativeDate/@id">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Unexpected @id element encountered in this context.</text>
				</error>
			</xsl:if>
			<!-- Test the period is equal to 'D' -->
			<xsl:if test="fpml:paymentDate/fpml:relativeDate/fpml:period!='D'">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** period must be equal to 'D' in this context. Value = '<xsl:value-of select="fpml:paymentDate/fpml:relativeDate/fpml:period"/>'</text>
				</error>
			</xsl:if>
			<!--Test that DividendPeriod relativeDate periodMultipliers match-->
			<xsl:variable name="reldate2">
				<xsl:value-of select="fpml:paymentDate/fpml:relativeDate/fpml:periodMultiplier"/>
			</xsl:variable>
			<xsl:if test="$reldate1!= $reldate2">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** dividendPeriod multipliers do not match. Value = '<xsl:value-of select="$reldate1"/>' Value = '<xsl:value-of select="$reldate2"/>'</text>
				</error>
			</xsl:if>
			<!--Test that DividendPeriod relativeDate periods match-->
			<xsl:variable name="relmult2">
				<xsl:value-of select="fpml:paymentDate/fpml:relativeDate/fpml:period"/>
			</xsl:variable>
			<xsl:if test="$relmult1!= $relmult2">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** dividendPeriod periods do not match. Value = '<xsl:value-of select="$relmult1"/>' Value = '<xsl:value-of select="$relmult2"/>'</text>
				</error>
			</xsl:if>
			<!-- Test that dayType element is not present -->
			<xsl:if test="fpml:paymentDate/fpml:relativeDate/fpml:dayType">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Unexpected dayType element encountered in this context.</text>
				</error>
			</xsl:if>
			<!--Test that businessDayConvention is present-->
			<xsl:if test="not(fpml:paymentDate/fpml:relativeDate/fpml:businessDayConvention)">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Missing   businessDayConvention element, expected in this context.</text>
				</error>
			</xsl:if>
			<!-- Test that businessCenters element is not present -->
			<xsl:if test="fpml:paymentDate/fpml:relativeDate/fpml:businessCenters">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Unexpected businessCenters element encountered in this context.</text>
				</error>
			</xsl:if>
			<!-- Test that businessCentersReference element is not present -->
			<xsl:if test="fpml:paymentDate/fpml:relativeDate/fpml:businessCentersReference">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Unexpected businessCentersReference element encountered in this context.</text>
				</error>
			</xsl:if>
			<!--Test that dateRelativeTo is present-->
			<xsl:if test="not(fpml:paymentDate/fpml:relativeDate/fpml:dateRelativeTo/@href)">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Missing dateRelativeTo element reference, expected in this context.</text>
				</error>
			</xsl:if>
			<xsl:variable name="dividendLegDateRelativeTo_href">
				<xsl:value-of select="fpml:paymentDate/fpml:relativeDate/fpml:dateRelativeTo/@href"/>
			</xsl:variable>
			<!--For Japan, check that Dividend dateRelativeTo references valuationDate-->
			<xsl:if test="$docsType='ISDA2008DividendSwapJapan' or $docsType='ISDA2008DividendSwapJapaneseRev1'">
				<xsl:if test="not(fpml:valuationDate[@id=$dividendLegDateRelativeTo_href])">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** The dateRelativeTo/@href value does not match the valuationDate/@id value. Value = '<xsl:value-of select="$dividendLegDateRelativeTo_href"/>'.</text>
					</error>
				</xsl:if>
			</xsl:if>
			<!--For non-Japan, check that Dividend dateRelativeTo references unadjustedEndDate-->
			<xsl:if test="not($docsType='ISDA2008DividendSwapJapan' or $docsType='ISDA2008DividendSwapJapaneseRev1')">
				<xsl:if test="not(fpml:unadjustedEndDate[@id=$dividendLegDateRelativeTo_href])">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** The dateRelativeTo/@href value does not match the unadjustedEndDate/@id value. Value = '<xsl:value-of select="$dividendLegDateRelativeTo_href"/>'.</text>
					</error>
				</xsl:if>
			</xsl:if>
			<!--<xsl:sort select="."/>-->
			<!--Test that fixedStrike is a valid number and in the range 0.00001to 999999.99999'-->
			<xsl:if test="fpml:fixedStrike">
				<xsl:call-template name="isValidNumber">
					<xsl:with-param name="elementName">fixedStrike</xsl:with-param>
					<xsl:with-param name="elementValue">
						<xsl:value-of select="fpml:fixedStrike"/>
					</xsl:with-param>
					<xsl:with-param name="minIncl">0.00001</xsl:with-param>
					<xsl:with-param name="maxIncl">999999.99999</xsl:with-param>
					<xsl:with-param name="maxDecs">5</xsl:with-param>
					<xsl:with-param name="context">
						<xsl:value-of select="$newContext"/>
					</xsl:with-param>
				</xsl:call-template>
			</xsl:if>
			<!-- Test that paymentDate is present -->
			<xsl:if test="not(fpml:paymentDate/fpml:relativeDate)">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Missing paymentDate/relativeDate element in this context.</text>
				</error>
			</xsl:if>
			<!-- Test that adjustableDate is not present -->
			<xsl:if test="fpml:paymentDate/fpml:adjustableDate">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>***Unexpected adjustableDate element in this context.</text>
				</error>
			</xsl:if>
			<!-- [NOTE] start: ISDA2008DividendSwapJapan and ISDA2008DividnedSwapJapan2008Rev1 specific block-->
			<xsl:if test="$docsType='ISDA2008DividendSwapJapan' or $docsType='ISDA2008DividendSwapJapaneseRev1'">
				<!-- Test that valuationDate is present -->
				<xsl:if test="not(fpml:valuationDate)">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>***Missing valuationDate element in this context.</text>
					</error>
				</xsl:if>
				<!-- Test that valuationDate/@id is NOT empty -->
				<xsl:variable name="vdid">
					<xsl:value-of select="fpml:valuationDate/@id"/>
				</xsl:variable>
				<xsl:if test="$vdid = '' ">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>***Missing valuationDate id value in this context.</text>
					</error>
				</xsl:if>
				<!-- Test that valuationDate//unadjustedDate is a valid date -->
				<xsl:call-template name="isValidDate">
					<xsl:with-param name="elementName">unadjustedDate</xsl:with-param>
					<xsl:with-param name="elementValue">
						<xsl:value-of select="fpml:valuationDate/fpml:adjustableDate/fpml:unadjustedDate"/>
					</xsl:with-param>
					<xsl:with-param name="testNumber"/>
					<xsl:with-param name="context">
						<xsl:value-of select="$newContext"/>
					</xsl:with-param>
				</xsl:call-template>
				<!-- Test that valuationDate//businessCentersReference is not present -->
				<xsl:if test="fpml:valuationDate/fpml:adjustableDate/fpml:dateAdjustments/fpml:businessCentersReference">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>***Unexpected businessCentersReference element in this context.</text>
					</error>
				</xsl:if>
				<!-- Test that valuationDate//businessCenters is present -->
				<xsl:if test="not(fpml:valuationDate/fpml:adjustableDate/fpml:dateAdjustments/fpml:businessCenters)">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>***Missing businessCenters in this context.</text>
					</error>
				</xsl:if>
			</xsl:if>
			<!-- [NOTE] end: ISDA2008DividendSwapJapan and ISDA2008DividendSwapJapaneseRev1 specific block-->
			<!-- <xsl:sort select="."/>-->
		</xsl:for-each>
		<!--DIVIDEND SWAP FIXED LEG SPECIFIC ITEMS-->
		<!--Test that payerPartyReference/@href value has a corresponding //FpML/party/@id value-->
		<xsl:variable name="payer2">
			<xsl:value-of select="fpml:fixedLeg/fpml:payerPartyReference/@href"/>
		</xsl:variable>
		<xsl:if test="not(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=$payer])">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** The payerPartyReference/@href value does not match an //FpML/party/@id value for any party. Value = '<xsl:value-of select="$payer2"/>'.</text>
			</error>
		</xsl:if>
		<!--Test that receiverPartyReference/@href value has a corresponding //FpML/party/@id value-->
		<xsl:variable name="receiver2">
			<xsl:value-of select="fpml:fixedLeg/fpml:receiverPartyReference/@href"/>
		</xsl:variable>
		<xsl:if test="not(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=$receiver])">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** The receiverPartyReference/@href value does not match an //FpML/party/@id value for any party. Value = '<xsl:value-of select="$receiver2"/>' '<xsl:value-of select="$payer2"/>'.</text>
			</error>
		</xsl:if>
		<!--Test that payerPartyReference/@href and receiverPartyReference/@href are not the same-->
		<xsl:if test="$payer2=$receiver2">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** payerPartyReference/@href and receiverPartyReference/@href values are the same. Value = '<xsl:value-of select="$receiver2"/>
				</text>
			</error>
		</xsl:if>
		<!-- Test that effectiveDate element is not present -->
		<xsl:if test="fpml:fixedLeg/fpml:effectiveDate">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected effectiveDate element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that terminationDate element is not present -->
		<xsl:if test="fpml:fixedLeg/fpml:terminationDate">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected terminationDate element encountered in this context.</text>
			</error>
		</xsl:if>
		<xsl:variable name="currency1">
			<xsl:value-of select="fpml:fixedLeg/fpml:fixedPayment/fpml:paymentAmount/fpml:currency"/>
		</xsl:variable>
		<xsl:for-each select="fpml:fixedLeg/fpml:fixedPayment">
			<!--Test that fixedPayment/paymentDate is present-->
			<xsl:if test="not(fpml:paymentDate)">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Missing paymentDate element, expected in this context.</text>
				</error>
			</xsl:if>
			<!--Test that fixedPaymentCurrency is present-->
			<xsl:if test="not(fpml:paymentAmount/fpml:currency)">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Missing currency element, expected in this context.</text>
				</error>
			</xsl:if>
			<!--Test that FixedLeg Currencies match-->
			<xsl:variable name="currency2">
				<xsl:value-of select="fpml:paymentAmount/fpml:currency"/>
			</xsl:variable>
			<xsl:if test="$currency1!= $currency2">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** fixedLeg currencies do not match. Value = '<xsl:value-of select="$currency1"/>' Value = '<xsl:value-of select="$currency2"/>'</text>
				</error>
			</xsl:if>
			<!--Test that amount is a valid number and in the range 0.01 to 999999999989990.00'-->
			<xsl:if test="fpml:paymentAmount/fpml:amount">
				<xsl:call-template name="isValidNumber">
					<xsl:with-param name="elementName">amount</xsl:with-param>
					<xsl:with-param name="elementValue">
						<xsl:value-of select="fpml:paymentAmount/fpml:amount"/>
					</xsl:with-param>
					<xsl:with-param name="minIncl">0.01</xsl:with-param>
					<xsl:with-param name="maxIncl">999999999989990.00</xsl:with-param>
					<xsl:with-param name="maxDecs">2</xsl:with-param>
					<xsl:with-param name="context">
						<xsl:value-of select="$newContext"/>
					</xsl:with-param>
				</xsl:call-template>
			</xsl:if>
			<xsl:if test="not($docsType='ISDA2008DividendSwapJapan' or $docsType='ISDA2008DividendSwapJapaneseRev1')">
				<!--Test for empty or invalid periodMultiplier-->
				<xsl:call-template name="isValidNumber">
					<xsl:with-param name="elementName">periodMultiplier</xsl:with-param>
					<xsl:with-param name="elementValue">
						<xsl:value-of select="fpml:paymentDate/fpml:periodMultiplier"/>
					</xsl:with-param>
					<xsl:with-param name="testNumber"/>
					<xsl:with-param name="minIncl">0</xsl:with-param>
					<xsl:with-param name="maxIncl">0</xsl:with-param>
					<xsl:with-param name="maxDecs">0</xsl:with-param>
					<xsl:with-param name="context">
						<xsl:value-of select="$newContext"/>
					</xsl:with-param>
				</xsl:call-template>
			</xsl:if>
			<!-- Test the period is equal to 'D' -->
			<xsl:if test="fpml:paymentDate/fpml:period!='D'">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** period must be equal to 'D' in this context. Value = '<xsl:value-of select="fpml:paymentDate/fpml:period"/>'</text>
				</error>
			</xsl:if>
			<!-- Test that dayType element is not present -->
			<xsl:if test="fpml:paymentDate/fpml:dayType">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Unexpected dayType element encountered in this context.</text>
				</error>
			</xsl:if>
			<!-- Test that businessCenters element is not present -->
			<xsl:if test="fpml:paymentDate/fpml:businessCenters">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Unexpected businessCenters element encountered in this context.</text>
				</error>
			</xsl:if>
			<!-- Test that businessCentersReference element is not present -->
			<xsl:if test="fpml:paymentDate/fpml:businessCentersReference">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Unexpected businessCentersReference element encountered in this context.</text>
				</error>
			</xsl:if>
			<!--Test that fixedPayment/paymentDate/businessDayConvention is present-->
			<xsl:if test="not(fpml:paymentDate/fpml:businessDayConvention)">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Missing 2 businessDayConvention element, expected in this context.</text>
				</error>
			</xsl:if>
			<!--Test that fixedPayment/paymentDate/dateRelativeTo is present-->
			<xsl:if test="not(fpml:paymentDate/fpml:dateRelativeTo/@href)">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Missing dateRelativeTo element reference, expected in this context.</text>
				</error>
			</xsl:if>
			<!--Test for empty dateRelativeTo/@href value-->
			<xsl:variable name="drtid">
				<xsl:value-of select="fpml:paymentDate/fpml:dateRelativeTo/@href"/>
			</xsl:variable>
			<xsl:choose>
				<xsl:when test="$drtid != ''"/>
				<xsl:otherwise>
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Empty dateRelativeTo/@href attribute.</text>
					</error>
				</xsl:otherwise>
			</xsl:choose>
			<!-- For Japan, test that the dateRelative href matches a valuationDate/@id-->
			<xsl:if test="$docsType='ISDA2008DividendSwapJapan' or $docsType='ISDA2008DividendSwapJapaneseRev1'">
				<xsl:if test="not(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:dividendSwapTransactionSupplement/fpml:dividendLeg/fpml:dividendPeriod/fpml:valuationDate[@id=$drtid])">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** The fixedleg/fixedPayment/dateRelativeTo/@href value does not match a dividendLeg/dividendPeriod/valuationDate/@id value. Value = '<xsl:value-of select="$drtid"/>'.</text>
					</error>
				</xsl:if>
			</xsl:if>
			<!-- For non-Japan, test that the dateRelative href matches a paymentDate/@id-->
			<xsl:if test="not($docsType='ISDA2008DividendSwapJapan' or $docsType='ISDA2008DividendSwapJapaneseRev1')">
				<xsl:if test="not(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:dividendSwapTransactionSupplement/fpml:dividendLeg/fpml:dividendPeriod/fpml:paymentDate[@id=$drtid])">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** The fixedLeg/fixedPayment/dateRelativeTo/@href value does not match a dividendLeg/dividendPeriod/paymentDate/@id value. Value = '<xsl:value-of select="$drtid"/>'.</text>
					</error>
				</xsl:if>
			</xsl:if>
			<!--<xsl:sort select="."/>-->
		</xsl:for-each>
	</xsl:template>
	<!-- VARIANCE SWAP SPECIFIC ITEMS -->
	<xsl:template match="fpml:equitySwapTransactionSupplement">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!--Test that buyerPartyReference/@href value has a corresponding //FpML/party/@id value-->
		<xsl:variable name="buyer">
			<xsl:value-of select="fpml:buyerPartyReference/@href"/>
		</xsl:variable>
		<xsl:if test="not(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=$buyer])">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** The buyerPartyReference/@href value does not match an //FpML/party/@id value for any party. Value = '<xsl:value-of select="$buyer"/>'.</text>
			</error>
		</xsl:if>
		<!--Test that sellerPartyReference/@href value has a corresponding //FpML/party/@id value-->
		<xsl:variable name="seller">
			<xsl:value-of select="fpml:sellerPartyReference/@href"/>
		</xsl:variable>
		<xsl:if test="not(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=$seller])">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** The sellerPartyReference/@href value does not match an //FpML/party/@id value for any party. Value = '<xsl:value-of select="$seller"/>'.</text>
			</error>
		</xsl:if>
		<!--Test that buyerPartyReference/@href and sellerPartyReference/@href are not the same-->
		<xsl:if test="$buyer=$seller">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** buyerPartyReference/@href and sellerPartyReference/@href values are the same.</text>
			</error>
		</xsl:if>
		<!-- Test that productType element is not present -->
		<xsl:if test="fpml:productType">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected productType element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that productId element is not present -->
		<xsl:if test="fpml:productId">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected productId element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that equityLeg element is not present -->
		<xsl:if test="fpml:equityLeg">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected equityLeg element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that interestLeg element is not present -->
		<xsl:if test="fpml:interestLeg">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected interestLeg element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that returnLeg element is not present -->
		<xsl:if test="fpml:returnLeg">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected returnLeg element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that principalExchangeFeatures element is not present -->
		<xsl:if test="fpml:principalExchangeFeatures">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected principalExchangeFeatures element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that mutualEarlyTermination element is not present -->
		<xsl:if test="fpml:mutualEarlyTermination">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected mutualEarlyTermination element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that multipleExchangeIndexAnnexFallback element is not present -->
		<xsl:if test="fpml:multipleExchangeIndexAnnexFallback">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected multipleExchangeIndexAnnexFallback element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that localJurisdiction element is not present -->
		<xsl:if test="fpml:localJurisdiction">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected localJurisdiction element encountered in this context.</text>
			</error>
		</xsl:if>
		<xsl:apply-templates select="fpml:varianceLeg">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
	</xsl:template>
	<xsl:template match="fpml:varianceLeg">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<xsl:if test="not($productType='Dispersion Variance Swap')">
			<!--Test that payerPartyReference/@href value is equal to  //FpML/trade/equitySwapTransactionSupplement/buyerPartyReference -->
			<xsl:variable name="payer">
				<xsl:value-of select="fpml:payerPartyReference/@href"/>
			</xsl:variable>
			<xsl:if test="not(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:buyerPartyReference[@href=$payer])">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** The payerPartyReference/@href value does not match the /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/trade/equitySwapTransactionSupplement/buyerPartyReference. Value = '<xsl:value-of select="$payer"/>'.</text>
				</error>
			</xsl:if>
			<!--Test that receiverPartyReference/@href value is equal to  //FpML/trade/equitySwapTransactionSupplement/sellerPartyReference -->
			<xsl:variable name="receiver">
				<xsl:value-of select="fpml:receiverPartyReference/@href"/>
			</xsl:variable>
			<xsl:if test="not(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:equitySwapTransactionSupplement/fpml:sellerPartyReference[@href=$receiver])">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** The receiverPartyReference/@href value does not match the //FpML/trade/equitySwapTransactionSupplement/sellerPartyReference. Value = '<xsl:value-of select="$receiver"/>'.</text>
				</error>
			</xsl:if>
			<!--Test that payerPartyReference/@href and receiverPartyReference/@href are not the same -->
			<xsl:if test="$payer=$receiver">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** payerPartyReference/@href and receiverPartyReference/@href values are the same.</text>
				</error>
			</xsl:if>
			<!-- Test that paymentFequency element is not present -->
			<xsl:if test="fpml:paymentFrequency">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Unexpected paymentFrequency element encountered in this context.</text>
				</error>
			</xsl:if>
			<xsl:apply-templates select="fpml:underlyer">
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:apply-templates>
			<xsl:apply-templates select="fpml:equityValuation">
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:apply-templates>
			<xsl:apply-templates select="fpml:equityAmount">
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:apply-templates>
		</xsl:if>
		<xsl:if test="$productType='Dispersion Variance Swap'">
			<xsl:for-each select=".">
				<xsl:sort select="."/>
				<!--Test for empty @id value-->
				<xsl:variable name="varid">
					<xsl:value-of select=".//@id"/>
				</xsl:variable>
				<!--Test that Legid is a valid integer -->
				<xsl:call-template name="isValidIntegerNumber">
					<xsl:with-param name="elementName">legId</xsl:with-param>
					<xsl:with-param name="elementValue">
						<xsl:value-of select=".//fpml:legId"/>
					</xsl:with-param>
					<xsl:with-param name="minIncl">0</xsl:with-param>
					<xsl:with-param name="maxIncl">10000</xsl:with-param>
					<xsl:with-param name="context">
						<xsl:value-of select="$newContext"/>
					</xsl:with-param>
				</xsl:call-template>
				<!-- Test that Version is a valid integer -->
				<xsl:call-template name="isValidIntegerNumber">
					<xsl:with-param name="elementName">version</xsl:with-param>
					<xsl:with-param name="elementValue">
						<xsl:value-of select=".//fpml:version"/>
					</xsl:with-param>
					<xsl:with-param name="minIncl">0</xsl:with-param>
					<xsl:with-param name="maxIncl">10000</xsl:with-param>
					<xsl:with-param name="context">
						<xsl:value-of select="$newContext"/>
					</xsl:with-param>
				</xsl:call-template>
				<!-- Test that LegId is 0 for index leg-->
				<xsl:if test=".//fpml:underlyer/fpml:singleUnderlyer/fpml:index ">
					<xsl:call-template name="isValidNumber">
						<xsl:with-param name="elementName">LegId</xsl:with-param>
						<xsl:with-param name="elementValue">
							<xsl:value-of select=".//fpml:legId"/>
						</xsl:with-param>
						<xsl:with-param name="minIncl">0</xsl:with-param>
						<xsl:with-param name="maxIncl">0</xsl:with-param>
						<xsl:with-param name="maxDecs">0</xsl:with-param>
						<xsl:with-param name="context">
							<xsl:value-of select="$newContext"/>
						</xsl:with-param>
					</xsl:call-template>
				</xsl:if>
				<!-- Test that LegID > 0 for share leg(s)-->
				<xsl:if test=".//fpml:underlyer/fpml:singleUnderlyer/fpml:equity">
					<xsl:call-template name="isValidNumber">
						<xsl:with-param name="elementName">LegId</xsl:with-param>
						<xsl:with-param name="elementValue">
							<xsl:value-of select=".//fpml:legId"/>
						</xsl:with-param>
						<xsl:with-param name="minIncl">1</xsl:with-param>
						<xsl:with-param name="maxIncl">10000</xsl:with-param>
						<xsl:with-param name="maxDecs">0</xsl:with-param>
						<xsl:with-param name="context">
							<xsl:value-of select="$newContext"/>
						</xsl:with-param>
					</xsl:call-template>
				</xsl:if>
				<!--Test that allDividends element only appears on Leg 1 of a Dispersion Variance Swap trade-->
				<xsl:variable name="LegIdDis">
					<xsl:value-of select=".//fpml:legId"/>
				</xsl:variable>
				<xsl:if test="number($LegIdDis) &lt; 1 and .//fpml:amount/fpml:allDividends">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Invalid allDividends element. allDividends can only be submitted on Leg One of a Dispersion Variance Swap Trade.</text>
					</error>
				</xsl:if>
				<!--Test that futuresPriceValuation element only appears on Leg 0 of a Dispersion Variance Swap trade-->
				<xsl:variable name="LegIdDis2">
					<xsl:value-of select=".//fpml:legId"/>
				</xsl:variable>
				<xsl:if test="number($LegIdDis2) &gt; 0 and .//fpml:valuation//fpml:futuresPriceValuation">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Invalid futuresPriceValuation element. futuresPriceValuation can only be submitted on the Index Leg of a Dispersion Variance Swap Trade.</text>
					</error>
				</xsl:if>
				<!--Test that settlementDate element only appears on Leg 0 of a Dispersion Variance Swap trade-->
				<xsl:variable name="LegIdDis3">
					<xsl:value-of select=".//fpml:legId"/>
				</xsl:variable>
				<xsl:if test="number($LegIdDis3) &gt; 0 and .//fpml:settlementDate">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Unexpected settlement element. SettlementDate can only be submitted on the Index Leg of a Dispersion Variance Swap Trade.</text>
					</error>
				</xsl:if>
				<xsl:variable name="LegIdDis0">
					<xsl:value-of select=".//fpml:legId"/>
				</xsl:variable>
				<xsl:if test="number($LegIdDis0) &gt; 1 and .//fpml:amount/fpml:allDividends">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Invalid allDividends element. allDividends can only be submitted on Leg One of a Dispersion Variance Swap Trade.</text>
					</error>
				</xsl:if>
				<!--Test that varianceCap element doesn't appear on legs greater than 1 of a Dispersion Variance Swap trade-->
				<xsl:variable name="LegIdDis4">
					<xsl:value-of select=".//fpml:legId"/>
				</xsl:variable>
				<xsl:if test="number($LegIdDis4) &gt; 1 and .//fpml:amount/fpml:variance/fpml:varianceCap">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Unexpected varianceCap element. varianceCap can only be submitted on the Index Leg and first share leg of a Dispersion Variance Swap Trade.</text>
					</error>
				</xsl:if>
				<!--Test that unadjustedVarianceCap element doesn't appear on legs greater than 1 of a Dispersion Variance Swap trade-->
				<xsl:variable name="LegIdDis5">
					<xsl:value-of select=".//fpml:legId"/>
				</xsl:variable>
				<xsl:if test="number($LegIdDis5) &gt; 1 and .//fpml:amount/fpml:variance/fpml:unadjustedVarianceCap">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Unexpected unadjustedVarianceCap element. unadjustedVarianceCap can only be submitted on the Index Leg and first share leg of a Dispersion Variance Swap Trade.</text>
					</error>
				</xsl:if>
				<!--Test that multipleExchangeIndexAnnexFallback element only appears on Leg 0 of a Dispersion Variance Swap trade-->
				<xsl:variable name="LegIdDis6">
					<xsl:value-of select=".//fpml:legId"/>
				</xsl:variable>
				<xsl:if test="number($LegIdDis6) &gt; 0 and .//fpml:multipleExchangeIndexAnnexFallback">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Invalid multipleExchangeIndexAnnexFallback element. multipleExchangeIndexAnnexFallback can only be submitted on the Index Leg of a Dispersion Variance Swap Trade.</text>
					</error>
				</xsl:if>
				<!--Test that payerPartyReference/@href value has a corresponding //FpML/party/@id value-->
				<xsl:variable name="payer">
					<xsl:value-of select="fpml:payerPartyReference/@href"/>
				</xsl:variable>
				<xsl:if test="not(//fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=$payer])">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** The payerPartyReference/@href value does not match an //FpML/party/@id value for any party. Value = '<xsl:value-of select="$payer"/>'.</text>
					</error>
				</xsl:if>
				<!--Test that receiverPartyReference/@href value has a corresponding //FpML/party/@id value-->
				<xsl:variable name="receiver">
					<xsl:value-of select="//fpml:receiverPartyReference/@href"/>
				</xsl:variable>
				<xsl:if test="not(//fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=$receiver])">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** The receiverPartyReference/@href value does not match an //FpML/party/@id value for any party. Value = '<xsl:value-of select="$receiver"/>'.</text>
					</error>
				</xsl:if>
				<!--Test that payerPartyReference/@href and receiverPartyReference/@href are not the same on each leg.-->
				<xsl:variable name="href1">
					<xsl:value-of select="fpml:payerPartyReference/@href"/>
				</xsl:variable>
				<xsl:variable name="href2">
					<xsl:value-of select="fpml:receiverPartyReference/@href"/>
				</xsl:variable>
				<xsl:if test="$href1=$href2">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** payerPartyReference/@href and receiverPartyReference/@href values are the same</text>
					</error>
				</xsl:if>
				<!-- Test that paymentFrequency element is not present -->
				<xsl:if test=".//fpml:paymentFrequency">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Unexpected paymentFrequency element encountered in this context.</text>
					</error>
				</xsl:if>
				<!-- Test that effectiveDate element is not present -->
				<xsl:if test=".//fpml:effectiveDate">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Unexpected effectiveDate element encountered in this context.</text>
					</error>
				</xsl:if>
				<!-- Test that terminationDate element is not present -->
				<xsl:if test=".//fpml:terminationDate">
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Unexpected termination Date element encountered in this context.</text>
					</error>
				</xsl:if>
				<xsl:apply-templates select="fpml:underlyer">
					<xsl:with-param name="context">
						<xsl:value-of select="$newContext"/>
					</xsl:with-param>
				</xsl:apply-templates>
				<!-- Test that, if provided settlementType is equal to 'Cash'-->
				<xsl:if test="fpml:settlementType">
					<xsl:if test="(fpml:settlementType != 'Cash')">
						<error>
							<context>
								<xsl:value-of select="$newContext"/>
							</context>
							<text>*** Settlement Type must equal 'Cash' in this context.</text>
						</error>
					</xsl:if>
				</xsl:if>
				<!-- Test that settlementDate sequence is provided and is valid-->
				<xsl:apply-templates select="fpml:settlementDate">
					<xsl:with-param name="context">
						<xsl:value-of select="$newContext"/>
					</xsl:with-param>
				</xsl:apply-templates>
				<!-- Test that settlementCurrency is provided and is valid-->
				<xsl:if test="fpml:settlementCurrency">
					<xsl:call-template name="isValidCurrency">
						<xsl:with-param name="elementName">settlementCurrency</xsl:with-param>
						<xsl:with-param name="elementValue">
							<xsl:value-of select="fpml:settlementCurrency"/>
						</xsl:with-param>
						<xsl:with-param name="testNumber"/>
						<xsl:with-param name="context">
							<xsl:value-of select="$newContext"/>
						</xsl:with-param>
					</xsl:call-template>
				</xsl:if>
				<xsl:apply-templates select="fpml:underlyer">
					<xsl:with-param name="context">
						<xsl:value-of select="$newContext"/>
					</xsl:with-param>
				</xsl:apply-templates>
				<xsl:apply-templates select="fpml:valuation">
					<xsl:with-param name="context">
						<xsl:value-of select="$newContext"/>
					</xsl:with-param>
				</xsl:apply-templates>
				<xsl:apply-templates select="fpml:amount">
					<xsl:with-param name="context">
						<xsl:value-of select="$newContext"/>
					</xsl:with-param>
				</xsl:apply-templates>
			</xsl:for-each>
		</xsl:if>
	</xsl:template>
	<xsl:template match="fpml:equityAmount">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!-- Test that cashSettlement element has a value of true -->
		<xsl:if test="not(fpml:cashSettlement[.='true'])">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Invalid cashSettlement element value. Must contain 'true'.</text>
			</error>
		</xsl:if>
		<!-- Test that paymentCurrency element is not present unless docsType is 'ISDA2006VarianceSwapJapaneseInterdealer' or '2005VarianceSwapEuropeanInterdealer' or ''ISDA2007VarianceSwapEuropean'-->
		<xsl:if test="not ($docsType = 'ISDA2006VarianceSwapJapaneseInterdealer' or $docsType = '2005VarianceSwapEuropeanInterdealer' or $docsType ='ISDA2007VarianceSwapEuropean')">
			<xsl:if test="fpml:paymentCurrency">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Unexpected paymentCurrency element encountered in this context. paymentCurrency is not expected unless docsType is 'ISDA2006VarianceSwapJapaneseInterdealer' or '2005VarianceSwapEuropeanInterdealer' or 'ISDA2007VarianceSwapEuropean'</text>
				</error>
			</xsl:if>
		</xsl:if>
		<!-- Test that referenceAmount element is not present -->
		<xsl:if test="fpml:referenceAmount">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected referenceAmount element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that formula element is not present -->
		<xsl:if test="fpml:formula">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected formula element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that encodedDescription element is not present -->
		<xsl:if test="fpml:encodedDescription">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected encodedDescription element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that calculationDates element is not present -->
		<xsl:if test="fpml:calculationDates">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected calculationDates element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that optionsExchangeDividends element is not present -->
		<xsl:if test="fpml:optionsExchangeDividends">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected optionsExchangeDividends element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that additionalDividends element is not present -->
		<xsl:if test="fpml:additionalDividends">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected additionalDividends element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that observationStartDate element is present -->
		<xsl:if test="not(fpml:observationStartDate)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Missing observationStartDate element in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that allDividends element is not present when productType is 'Index Variance Swap' or brokerConfirmationType is 'ISDA2006VarianceSwapJapaneseInterdealer' or brokerConfirmationType is 'ISDA2004EquityAmericasInterdealer'-->
		<xsl:if test="fpml:allDividends and ($productType = 'Index Variance Swap' or ($docsType='ISDA2006VarianceSwapJapaneseInterdealer' or $docsType='ISDA2004EquityAmericasInterdealer' or $docsType='ISDA2008EquityAmericas'))">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected allDividends element encountered in this context when productType is 'Index Variance Swap' or brokerConfirmationType is 'ISDA2006VarianceSwapJapaneseInterdealer' or brokerConfirmationType is 'ISDA2004EquityAmericasInterdealer' or 'ISDA2008EquityAmericas'.</text>
			</error>
		</xsl:if>
		<xsl:apply-templates select="fpml:variance">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<xsl:apply-templates select="fpml:cashSettlementPaymentDate">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		<xsl:apply-templates select="fpml:observationStartDate">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
	</xsl:template>
	<xsl:template match="fpml:amount">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!-- Test that calculationDates element is not present -->
		<xsl:if test="fpml:calculationDates">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected calculationDates element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that observationStartDate element is present -->
		<xsl:if test="not(//fpml:observationStartDate)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Missing observationStartDate element in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that optionsExchangeDividends element is not present -->
		<xsl:if test="fpml:optionsExchangeDividends">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected optionsExchangeDividends element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that additionalDividends element is not present -->
		<xsl:if test="fpml:additionalDividends">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected additionalDividends element encountered in this context.</text>
			</error>
		</xsl:if>
		<xsl:apply-templates select="fpml:variance">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
	</xsl:template>
	<xsl:template match="fpml:variance">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!-- Test that initialLevel is a valid number and in the range 0.01 to 999,999,999,999.99, if present -->
		<xsl:if test="fpml:initialLevel">
			<xsl:call-template name="isValidNumber">
				<xsl:with-param name="elementName">initialLevel</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:initialLevel"/>
				</xsl:with-param>
				<xsl:with-param name="minIncl">0.01</xsl:with-param>
				<xsl:with-param name="maxIncl">999999999999.99</xsl:with-param>
				<xsl:with-param name="maxDecs">2</xsl:with-param>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<!-- Test that closingLevel is a valid Boolean, if present -->
		<xsl:if test="fpml:closingLevel">
			<xsl:call-template name="isValidBoolean">
				<xsl:with-param name="elementName">closingLevel</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:closingLevel"/>
				</xsl:with-param>
				<xsl:with-param name="testNumber"/>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<!-- Test that expiringLevel is not present when productType is 'Share Variance Swap -->
		<xsl:if test="fpml:expiringLevel and $productType = 'Share Variance Swap'">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected expiringLevel element in this context. Element must not be present when productType is 'Share Variance Swap'.</text>
			</error>
		</xsl:if>
		<!-- Test that varianceamount/amount is a valid number and in the range 0.01 to 9,999,999,999.99, if present -->
		<xsl:call-template name="isValidNumber">
			<xsl:with-param name="elementName">amount</xsl:with-param>
			<xsl:with-param name="elementValue">
				<xsl:value-of select="fpml:varianceAmount/fpml:amount"/>
			</xsl:with-param>
			<xsl:with-param name="minIncl">0.01</xsl:with-param>
			<xsl:with-param name="maxIncl">9999999999.99</xsl:with-param>
			<xsl:with-param name="maxDecs">2</xsl:with-param>
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:call-template>
		<!-- Test that varianceStrikePrice is present -->
		<xsl:if test="not(fpml:varianceStrikePrice)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Missing varianceStrikePrice element in this context. Element must be present for all Variance Swap products - the volatilityStrikePrice element should be submitted in the swVarianceSwapDetails or swDispersionVarianceSwap details component.</text>
			</error>
		</xsl:if>
		<!-- Test that varianceStrikePrice is a valid number and in the range 0.0001 to 99,999,999.9999, if present -->
		<xsl:if test="fpml:varianceStrikePrice">
			<xsl:call-template name="isValidNumber">
				<xsl:with-param name="elementName">varianceStrikePrice</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:varianceStrikePrice"/>
				</xsl:with-param>
				<xsl:with-param name="minIncl">0.0001</xsl:with-param>
				<xsl:with-param name="maxIncl">99999999.9999</xsl:with-param>
				<xsl:with-param name="maxDecs">4</xsl:with-param>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<!-- Test that expiringLevel is a valid Boolean, if present -->
		<xsl:if test="fpml:expiringLevel">
			<xsl:call-template name="isValidBoolean">
				<xsl:with-param name="elementName">expiringLevel</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:expiringLevel"/>
				</xsl:with-param>
				<xsl:with-param name="testNumber"/>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<!-- Test that expectedN is present if 'swbExpectedNOverride' is set to true -->
		<xsl:if test="not(fpml:expectedN) and //fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbVarianceSwapDetails/fpml:swbExpectedNOverride[.='true']">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Missing expectedN element in this context. Element must be present for all Variance Swap products where the expectedN value has been overridden.</text>
			</error>
		</xsl:if>
		<!-- Test that unadjustedVarianceCap element is present if varianceCap element is set to 'true' -->
		<xsl:if test="fpml:varianceCap[.='true'] and not(fpml:unadjustedVarianceCap)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Missing unadjustedVarianceCap element when varianceCap is set to 'true'.</text>
			</error>
		</xsl:if>
		<!-- Test that varianceCap is a valid Boolean, if present -->
		<xsl:if test="fpml:varianceCap">
			<xsl:call-template name="isValidBoolean">
				<xsl:with-param name="elementName">varianceCap</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:varianceCap"/>
				</xsl:with-param>
				<xsl:with-param name="testNumber"/>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<!-- Test that unadjustedVarianceCap element is not present if varianceCap element is set to 'false' -->
		<xsl:if test="fpml:varianceCap[.='false'] and fpml:unadjustedVarianceCap">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected unadjustedVarianceCap element when varianceCap is set to 'false'.</text>
			</error>
		</xsl:if>
		<!-- Test that volatilityStrikePrice element is not present -->
		<xsl:if test="fpml:volatilityStrikePrice">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected volatilityStrikePrice element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that exchangeTradedContractNearest element is not present -->
		<xsl:if test="fpml:exchangeTradedContractNearest">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected exchangeTradedContractNearest element encountered in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that vegaNotionalAmount element is present -->
		<xsl:if test="not(fpml:vegaNotionalAmount)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Missing vegaNotionalAmount element in this context.</text>
			</error>
		</xsl:if>
		<!-- Test that vegaNotionalAmount is a valid number and in the range 0.01 to 9,999,999,999.99 -->
		<xsl:if test="fpml:vegaNotionalAmount">
			<xsl:call-template name="isValidNumber">
				<xsl:with-param name="elementName">vegaNotionalAmount</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:vegaNotionalAmount"/>
				</xsl:with-param>
				<xsl:with-param name="minIncl">0.01</xsl:with-param>
				<xsl:with-param name="maxIncl">9999999999.99</xsl:with-param>
				<xsl:with-param name="maxDecs">2</xsl:with-param>
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
		<!-- Test that fxFeature is not present when brokerConfirmationType is not 'ISDA2007VarianceSwapAsiaExcludingJapan' -->
		<xsl:if test="fpml:fxFeature and $docsType != 'ISDA2007VarianceSwapAsiaExcludingJapan'">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected fxFeature element in this context. Element must not be present when brokerConfirmationType is not 'ISDA2007VarianceSwapAsiaExcludingJapan'.</text>
			</error>
		</xsl:if>
		<!-- Test that fxFeature is present when brokerConfirmationType is 'ISDA2007VarianceSwapAsiaExcludingJapan' and varianceAmount/currency is a non-deliverable currency-->
		<xsl:if test="not(fpml:fxFeature) and $docsType='ISDA2007VarianceSwapAsiaExcludingJapan'">
			<xsl:choose>
				<xsl:when test="fpml:varianceAmount/fpml:currency = 'AUD'"/>
				<xsl:when test="fpml:varianceAmount/fpml:currency = 'HKD'"/>
				<xsl:when test="fpml:varianceAmount/fpml:currency = 'NZD'"/>
				<xsl:when test="fpml:varianceAmount/fpml:currency = 'SGD'"/>
				<xsl:otherwise>
					<error>
						<context>
							<xsl:value-of select="$newContext"/>
						</context>
						<text>*** Missing fxFeature element  when brokerConfirmationType is 'ISDA2007VarianceSwapAsiaExcludingJapan' and varianceAmount/currency is a non-deliverable currency.</text>
					</error>
				</xsl:otherwise>
			</xsl:choose>
		</xsl:if>
		<xsl:apply-templates select="fpml:fxFeature">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
	</xsl:template>
	<xsl:template match="fpml:cashSettlementPaymentDate">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!-- Test that adjustableDate element is not present -->
		<xsl:if test="fpml:adjustableDate">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected adjustableDate element encountered in this context.</text>
			</error>
		</xsl:if>
		<xsl:apply-templates select="fpml:relativeDate">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
	</xsl:template>
	<xsl:template match="fpml:observationStartDate">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!--Test that relativeDate element is not present-->
		<xsl:if test="fpml:relativeDate">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** Unexpected relativeDate element encountered in this context.</text>
			</error>
		</xsl:if>
		<xsl:apply-templates select="fpml:adjustableDate">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
	</xsl:template>
	<!--- SHARED SWAPSWIRE TEMPLATES -->
	<xsl:template name="isValidBoolean">
		<xsl:param name="elementName"/>
		<xsl:param name="elementValue"/>
		<xsl:param name="testNumber"/>
		<xsl:param name="context"/>
		<xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> element. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
		<xsl:choose>
			<xsl:when test="$elementValue='true'"/>
			<xsl:when test="$elementValue='false'"/>
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$context"/>
					</context>
					<text>*** <xsl:value-of select="$errorText"/>
					</text>
				</error>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:template>
	<xsl:template name="isValidCurrency">
		<xsl:param name="elementName"/>
		<xsl:param name="elementValue"/>
		<xsl:param name="testNumber"/>
		<xsl:param name="context"/>
		<xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> element. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
		<xsl:choose>
			<xsl:when test="$elementValue='BHD'"/>
			<xsl:when test="$elementValue='CAD'"/>
			<xsl:when test="$elementValue='CHF'"/>
			<xsl:when test="$elementValue='DKK'"/>
			<xsl:when test="$elementValue='EUR'"/>
			<xsl:when test="$elementValue='GBP'"/>
			<xsl:when test="$elementValue='JPY'"/>
			<xsl:when test="$elementValue='NOK'"/>
			<xsl:when test="$elementValue='SEK'"/>
			<xsl:when test="$elementValue='USD'"/>
			<xsl:when test="$elementValue='HKD'"/>
			<xsl:when test="$elementValue='AUD'"/>
			<xsl:when test="$elementValue='SGD'"/>
			<xsl:when test="$elementValue='NZD'"/>
			<xsl:when test="$elementValue='PLN'"/>
			<xsl:when test="$elementValue='TRY'"/>
			<xsl:when test="$elementValue='ZAR'"/>
			<xsl:when test="$elementValue='EGP'"/>
			<xsl:when test="$elementValue='CZK'"/>
			<xsl:when test="$elementValue='HUF'"/>
			<xsl:when test="$elementValue='ILS'"/>
			<xsl:when test="$elementValue='KWD'"/>
			<xsl:when test="$elementValue='QAR'"/>
			<xsl:when test="$elementValue='RUB'"/>
			<xsl:when test="$elementValue='AED'"/>
			<xsl:when test="$elementValue='BRL'"/>
			<xsl:when test="$elementValue='INR'"/>
			<xsl:when test="$elementValue='KRW'"/>
			<xsl:when test="$elementValue='TWD'"/>
			<xsl:when test="$elementValue='THB'"/>
			<xsl:when test="$elementValue='MYR'"/>
			<xsl:when test="$elementValue='PKR'"/>
			<xsl:when test="$elementValue='PHP'"/>
			<xsl:when test="$elementValue='VNP'"/>
			<xsl:when test="$elementValue='IDR'"/>
			<xsl:when test="$elementValue='RON'"/>
			<xsl:when test="$elementValue='MAD'"/>
			<xsl:when test="$elementValue='COP'"/>
			<xsl:when test="$elementValue='NGN'"/>
			<xsl:when test="$elementValue='MXN'"/>
			<xsl:when test="$elementValue='OMR'"/>
			<xsl:when test="$elementValue='SAR'"/>
			<xsl:when test="$elementValue='CLP'"/>
			<xsl:when test="$elementValue='UAH'"/>
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$context"/>
					</context>
					<text>*** <xsl:value-of select="$errorText"/>
					</text>
				</error>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:template>
	<xsl:template name="isValidDate">
		<xsl:param name="elementName"/>
		<xsl:param name="elementValue"/>
		<xsl:param name="testNumber"/>
		<xsl:param name="context"/>
		<xsl:variable name="errorText">Invalid date format for <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
		<xsl:if test="not(string-length($elementValue)=10)">
			<error>
				<context>
					<xsl:value-of select="$context"/>
				</context>
				<text>*** <xsl:value-of select="$errorText"/>
				</text>
			</error>
		</xsl:if>
		<!-- Tests for valid YYYY-MM-DD format. YYYY,MM,DD must be digits. Checks YYYY > 0, 0 < MM <= 12 and 0 < DD <= 31. Doesn't check day is valid for month, e.g. 29, 30, 31 tests. -->
		<xsl:choose>
			<xsl:when test="substring($elementValue,5,1)='-'">
				<xsl:choose>
					<xsl:when test="substring($elementValue,8,1)='-'">
						<xsl:choose>
							<xsl:when test="string(number(substring($elementValue,1,1)))!= 'NaN'">
								<xsl:choose>
									<xsl:when test="string(number(substring($elementValue,2,1)))!= 'NaN'">
										<xsl:choose>
											<xsl:when test="string(number(substring($elementValue,3,1)))!= 'NaN'">
												<xsl:choose>
													<xsl:when test="string(number(substring($elementValue,4,1)))!= 'NaN'">
														<xsl:choose>
															<xsl:when test="string(number(substring($elementValue,6,1)))!= 'NaN'">
																<xsl:choose>
																	<xsl:when test="string(number(substring($elementValue,7,1)))!= 'NaN'">
																		<xsl:choose>
																			<xsl:when test="string(number(substring($elementValue,9,1)))!= 'NaN'">
																				<xsl:choose>
																					<xsl:when test="string(number(substring($elementValue,10,1)))!= 'NaN'">
																						<xsl:choose>
																							<xsl:when test="number(substring($elementValue,1,4)) != 0">
																								<xsl:choose>
																									<xsl:when test="number(substring($elementValue,6,2)) != 0 and number(substring($elementValue,6,2)) &lt; 13">
																										<xsl:choose>
																											<xsl:when test="number(substring($elementValue,9,2)) != 0 and number(substring($elementValue,9,2)) &lt; 32">
                                                    </xsl:when>
																											<xsl:otherwise>
																												<error>
																													<context>
																														<xsl:value-of select="$context"/>
																													</context>
																													<text>*** <xsl:value-of select="$errorText"/>
																													</text>
																												</error>
																											</xsl:otherwise>
																										</xsl:choose>
																									</xsl:when>
																									<xsl:otherwise>
																										<error>
																											<context>
																												<xsl:value-of select="$context"/>
																											</context>
																											<text>*** <xsl:value-of select="$errorText"/>
																											</text>
																										</error>
																									</xsl:otherwise>
																								</xsl:choose>
																							</xsl:when>
																							<xsl:otherwise>
																								<error>
																									<context>
																										<xsl:value-of select="$context"/>
																									</context>
																									<text>*** <xsl:value-of select="$errorText"/>
																									</text>
																								</error>
																							</xsl:otherwise>
																						</xsl:choose>
																					</xsl:when>
																					<xsl:otherwise>
																						<error>
																							<context>
																								<xsl:value-of select="$context"/>
																							</context>
																							<text>*** <xsl:value-of select="$errorText"/>
																							</text>
																						</error>
																					</xsl:otherwise>
																				</xsl:choose>
																			</xsl:when>
																			<xsl:otherwise>
																				<error>
																					<context>
																						<xsl:value-of select="$context"/>
																					</context>
																					<text>*** <xsl:value-of select="$errorText"/>
																					</text>
																				</error>
																			</xsl:otherwise>
																		</xsl:choose>
																	</xsl:when>
																	<xsl:otherwise>
																		<error>
																			<context>
																				<xsl:value-of select="$context"/>
																			</context>
																			<text>*** <xsl:value-of select="$errorText"/>
																			</text>
																		</error>
																	</xsl:otherwise>
																</xsl:choose>
															</xsl:when>
															<xsl:otherwise>
																<error>
																	<context>
																		<xsl:value-of select="$context"/>
																	</context>
																	<text>*** <xsl:value-of select="$errorText"/>
																	</text>
																</error>
															</xsl:otherwise>
														</xsl:choose>
													</xsl:when>
													<xsl:otherwise>
														<error>
															<context>
																<xsl:value-of select="$context"/>
															</context>
															<text>*** <xsl:value-of select="$errorText"/>
															</text>
														</error>
													</xsl:otherwise>
												</xsl:choose>
											</xsl:when>
											<xsl:otherwise>
												<error>
													<context>
														<xsl:value-of select="$context"/>
													</context>
													<text>*** <xsl:value-of select="$errorText"/>
													</text>
												</error>
											</xsl:otherwise>
										</xsl:choose>
									</xsl:when>
									<xsl:otherwise>
										<error>
											<context>
												<xsl:value-of select="$context"/>
											</context>
											<text>*** <xsl:value-of select="$errorText"/>
											</text>
										</error>
									</xsl:otherwise>
								</xsl:choose>
							</xsl:when>
							<xsl:otherwise>
								<error>
									<context>
										<xsl:value-of select="$context"/>
									</context>
									<text>*** <xsl:value-of select="$errorText"/>
									</text>
								</error>
							</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:otherwise>
						<error>
							<context>
								<xsl:value-of select="$context"/>
							</context>
							<text>*** <xsl:value-of select="$errorText"/>
							</text>
						</error>
					</xsl:otherwise>
				</xsl:choose>
			</xsl:when>
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$context"/>
					</context>
					<text>*** <xsl:value-of select="$errorText"/>
					</text>
				</error>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:template>
	<xsl:template name="isValidDefaultSettlementMethod">
		<xsl:param name="elementName"/>
		<xsl:param name="elementValue"/>
		<xsl:param name="testNumber"/>
		<xsl:param name="context"/>
		<xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> element. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
		<xsl:choose>
			<xsl:when test="$elementValue='Cash'"/>
			<xsl:when test="$elementValue='Physical'"/>
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$context"/>
					</context>
					<text>*** <xsl:value-of select="$errorText"/>
					</text>
				</error>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:template>
	<xsl:template name="isValidSettlementPriceDefaultElectionMethod">
		<xsl:param name="elementName"/>
		<xsl:param name="elementValue"/>
		<xsl:param name="testNumber"/>
		<xsl:param name="context"/>
		<xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> element. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
		<xsl:choose>
			<xsl:when test="$elementValue='Close'"/>
			<xsl:when test="$elementValue='HedgeExecution'"/>
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$context"/>
					</context>
					<text>*** <xsl:value-of select="$errorText"/>
					</text>
				</error>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:template>
	<xsl:template name="isValidStrategyType">
		<xsl:param name="elementName"/>
		<xsl:param name="elementValue"/>
		<xsl:param name="testNumber"/>
		<xsl:param name="context"/>
		<xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> element. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
		<xsl:choose>
			<xsl:when test="$elementValue='Butterfly'"/>
			<xsl:when test="$elementValue='Calendar Spread'"/>
			<xsl:when test="$elementValue='Risk Reversal'"/>
			<xsl:when test="$elementValue='Custom'"/>
			<xsl:when test="$elementValue='Ratio Spread'"/>
			<xsl:when test="$elementValue='Spread'"/>
			<xsl:when test="$elementValue='Straddle'"/>
			<xsl:when test="$elementValue='Strangle'"/>
			<xsl:when test="$elementValue='Synthetic Underlying'"/>
			<xsl:when test="$elementValue='Option with Synthetic Fwd'"/>
			<xsl:when test="$elementValue='Synthetic Roll'"/>
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$context"/>
					</context>
					<text>*** <xsl:value-of select="$errorText"/>
					</text>
				</error>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:template>
	<xsl:template name="isValidEquityConfirmationType">
		<xsl:param name="elementName"/>
		<xsl:param name="elementValue"/>
		<xsl:param name="testNumber"/>
		<xsl:param name="context"/>
		<xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> element. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
		<xsl:choose>
			<xsl:when test="$elementValue='2004EquityEuropeanInterdealer'"/>
			<xsl:when test="$elementValue='ISDA2007EquityEuropean'"/>
			<xsl:when test="$elementValue='EquityOptionEuropePrivate'"/>
			<xsl:when test="$elementValue='ISDA2005EquityJapaneseInterdealer'"/>
			<xsl:when test="$elementValue='ISDA2008EquityJapanese'"/>
			<xsl:when test="$elementValue='ISDA2005EquityAsiaExcludingJapanInterdealer'"/>
			<xsl:when test="$elementValue='EquityOptionAEJPrivate'"/>
			<xsl:when test="$elementValue='ISDA2008EquityAsiaExcludingJapan'"/>
			<xsl:when test="$elementValue='ISDA2004EquityAmericasInterdealer'"/>
			<xsl:when test="$elementValue='ISDA2008EquityAmericas'"/>
			<xsl:when test="$elementValue='ISDA2009EquityAmericas'"/>
			<xsl:when test="$elementValue='EquityOptionAmericasPrivate'"/>
			<xsl:when test="$elementValue='ISDA2010EquityEMEAInterdealer'"/>
			<xsl:when test="$elementValue='EquityOptionEMEAPrivate'"/>
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$context"/>
					</context>
					<text>*** <xsl:value-of select="$errorText"/>
					</text>
				</error>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:template>
	<xsl:template name="isValidEquityExpirationTimeType">
		<xsl:param name="elementName"/>
		<xsl:param name="elementValue"/>
		<xsl:param name="testNumber"/>
		<xsl:param name="context"/>
		<xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> element. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
		<xsl:choose>
			<xsl:when test="$productType = 'Equity Index Option' and ($docsType='2004EquityEuropeanInterdealer' or $docsType='ISDA2007EquityEuropean' or $docsType='EquityOptionEuropePrivate')">
				<xsl:choose>
					<xsl:when test="$elementValue='OSP'"/>
					<xsl:when test="$elementValue='Open'"/>
					<xsl:when test="$elementValue='Close'"/>
					<xsl:otherwise>
						<error>
							<context>
								<xsl:value-of select="$context"/>
							</context>
							<text>*** <xsl:value-of select="$errorText"/> When product type is 'Equity Index Option' and brokerConfirmationType is '2004EquityEuropeanInterdealer' or 'ISDA2007EquityEuropean' or 'EquityOptionEuropePrivate', the permitted values are 'OSP', 'Open' or 'Close'.</text>
						</error>
					</xsl:otherwise>
				</xsl:choose>
			</xsl:when>
			<xsl:when test="$productType = 'Equity Share Option' and ($docsType='2004EquityEuropeanInterdealer' or $docsType='ISDA2007EquityEuropean' or $docsType='EquityOptionEuropePrivate')">
				<xsl:choose>
					<xsl:when test="$elementValue='AsSpecifiedInMasterConfirmation'"/>
					<xsl:when test="$elementValue='Open'"/>
					<xsl:when test="$elementValue='Close'"/>
					<xsl:otherwise>
						<error>
							<context>
								<xsl:value-of select="$context"/>
							</context>
							<text>*** <xsl:value-of select="$errorText"/> When product type is 'Equity Share Option' and brokerConfirmationType is '2004EquityEuropeanInterdealer' or 'ISDA2007EquityEuropean' or 'EquityOptionEuropePrivate', the permitted values are 'AsSpecifiedInMasterConfirmation', 'Open' or 'Close'.</text>
						</error>
					</xsl:otherwise>
				</xsl:choose>
			</xsl:when>
			<xsl:when test="$productType = 'Equity Index Option' and ($docsType='ISDA2004EquityAmericasInterdealer' or $docsType='ISDA2008EquityAmericas')">
				<xsl:choose>
					<xsl:when test="$elementValue='AsSpecifiedInMasterConfirmation'"/>
					<xsl:when test="$elementValue='OSP'"/>
					<xsl:when test="$elementValue='Open'"/>
					<xsl:when test="$elementValue='Close'"/>
					<xsl:otherwise>
						<error>
							<context>
								<xsl:value-of select="$context"/>
							</context>
							<text>*** <xsl:value-of select="$errorText"/> When product type is 'Equity Index Option' and Docs Type is 'Equity Options (Americas)', the permitted values are 'OSP', 'Open' or 'Close'.</text>
						</error>
					</xsl:otherwise>
				</xsl:choose>
			</xsl:when>
			<xsl:when test="$productType = 'Equity Share Option' and ($docsType='ISDA2004EquityAmericasInterdealer' or $docsType='ISDA2008EquityAmericas')">
				<xsl:choose>
					<xsl:when test="$elementValue='AsSpecifiedInMasterConfirmation'"/>
					<xsl:when test="$elementValue='Open'"/>
					<xsl:when test="$elementValue='Close'"/>
					<xsl:otherwise>
						<error>
							<context>
								<xsl:value-of select="$context"/>
							</context>
							<text>*** <xsl:value-of select="$errorText"/> When product type is 'Equity Share Option' and Docs Type is 'Equity Options (Americas)', the permitted values are 'AsSpecifiedInMasterConfirmation', 'Open' or 'Close'.</text>
						</error>
					</xsl:otherwise>
				</xsl:choose>
			</xsl:when>
			<xsl:when test="($productType = 'Equity Share Option' or $productType = 'Equity Index Option') and ($docsType='ISDA2009EquityAmericas')">
				<xsl:choose>
					<xsl:when test="$elementValue='AsSpecifiedInMasterConfirmation' "/>
					<xsl:when test="$elementValue='SpecificTime' "/>
					<xsl:otherwise>
						<error>
							<context>
								<xsl:value-of select="$context"/>
							</context>
							<text>*** <xsl:value-of select="$errorText"/> When product type is 'Equity Share Option' or 'Equity Index Option' and Docs Type is 'ISDA2009EquityAmericas', the permitted values are 'AsSpecifiedInMasterConfirmation' or 'SpecificTime'.</text>
						</error>
					</xsl:otherwise>
				</xsl:choose>
			</xsl:when>
			<xsl:when test="($productType = 'Equity Share Option' or $productType = 'Equity Index Option') and ($docsType='EquityOptionAmericasPrivate')">
				<xsl:choose>
					<xsl:when test="$elementValue='AsSpecifiedInMasterConfirmation' "/>
					<xsl:when test="$elementValue='SpecificTime' "/>
					<xsl:otherwise>
						<error>
							<context>
								<xsl:value-of select="$context"/>
							</context>
							<text>*** <xsl:value-of select="$errorText"/> When product type is 'Equity Share Option' or 'Equity Index Option' and Docs Type is 'EquityOptionAmericasPrivate', the permitted values are 'AsSpecifiedInMasterConfirmation' or 'SpecificTime'.</text>
						</error>
					</xsl:otherwise>
				</xsl:choose>
			</xsl:when>
			<xsl:when test="$productType = 'Equity Index Option' and ($docsType='ISDA2008EquityJapanese') and //fpml:futuresPriceValuation='true'">
				<xsl:choose>
					<xsl:when test="$elementValue='AsSpecifiedInMasterConfirmation'"/>
					<xsl:when test="$elementValue='OSP'"/>
					<xsl:when test="$elementValue='Close'"/>
					<xsl:otherwise>
						<error>
							<context>
								<xsl:value-of select="$context"/>
							</context>
							<text>*** <xsl:value-of select="$errorText"/> When product type is 'Equity Index Option' and Docs Type is 'ISDA2008EquityJapanese', the permitted values are 'AsSpecifiedInMasterConfirmation', 'OSP' when FPV is 'true'.</text>
						</error>
					</xsl:otherwise>
				</xsl:choose>
			</xsl:when>
			<xsl:otherwise>
				<xsl:choose>
					<xsl:when test="$elementValue='AsSpecifiedInMasterConfirmation'"/>
					<xsl:otherwise>
						<error>
							<context>
								<xsl:value-of select="$context"/>
							</context>
							<text>*** <xsl:value-of select="$errorText"/> Element must be passed with a value of 'AsSpecifiedInMasterConfirmation' when brokerConfirmationType is 'ISDA2005EquityJapaneseInterdealer' or 'ISDA2008EquityJapanese' OR you have chosen another invalid value.</text>
						</error>
					</xsl:otherwise>
				</xsl:choose>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:template>
	<xsl:template name="isValidHourMinuteTime">
		<xsl:param name="elementName"/>
		<xsl:param name="elementValue"/>
		<xsl:param name="testNumber"/>
		<xsl:param name="context"/>
		<xsl:variable name="errorText">Missing, empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
		<xsl:variable name="hour">
			<xsl:value-of select="substring($elementValue,1,2)"/>
		</xsl:variable>
		<xsl:variable name="minute">
			<xsl:value-of select="substring($elementValue,4,2)"/>
		</xsl:variable>
		<xsl:variable name="second">
			<xsl:value-of select="substring($elementValue,7,2)"/>
		</xsl:variable>
		<xsl:choose>
			<xsl:when test="$hour='00' "/>
			<xsl:when test="$hour='01' "/>
			<xsl:when test="$hour='02' "/>
			<xsl:when test="$hour='03' "/>
			<xsl:when test="$hour='04' "/>
			<xsl:when test="$hour='05' "/>
			<xsl:when test="$hour='06' "/>
			<xsl:when test="$hour='07' "/>
			<xsl:when test="$hour='08' "/>
			<xsl:when test="$hour='09' "/>
			<xsl:when test="$hour='10' "/>
			<xsl:when test="$hour='11' "/>
			<xsl:when test="$hour='12' "/>
			<xsl:when test="$hour='13' "/>
			<xsl:when test="$hour='14' "/>
			<xsl:when test="$hour='15' "/>
			<xsl:when test="$hour='16' "/>
			<xsl:when test="$hour='17' "/>
			<xsl:when test="$hour='18' "/>
			<xsl:when test="$hour='19' "/>
			<xsl:when test="$hour='20' "/>
			<xsl:when test="$hour='21' "/>
			<xsl:when test="$hour='22' "/>
			<xsl:when test="$hour='23' "/>
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$context"/>
					</context>
					<text>*** <xsl:value-of select="$errorText"/> Invalid Hour value.</text>
				</error>
			</xsl:otherwise>
		</xsl:choose>
		<xsl:choose>
			<xsl:when test="$minute='00' "/>
			<xsl:when test="$minute='15' "/>
			<xsl:when test="$minute='30' "/>
			<xsl:when test="$minute='45' "/>
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$context"/>
					</context>
					<text>*** <xsl:value-of select="$errorText"/> Invalid Minute value.</text>
				</error>
			</xsl:otherwise>
		</xsl:choose>
		<xsl:if test="not($second='00')">
			<error>
				<context>
					<xsl:value-of select="$context"/>
				</context>
				<text>*** <xsl:value-of select="$errorText"/> Invalid Second value.</text>
			</error>
		</xsl:if>
	</xsl:template>
	<xsl:template name="isValidIntegerNumber">
		<xsl:param name="elementName"/>
		<xsl:param name="elementValue"/>
		<xsl:param name="minIncl"/>
		<xsl:param name="maxIncl"/>
		<xsl:param name="context"/>
		<xsl:choose>
			<xsl:when test="string(number($elementValue)) != 'NaN' and not(contains($elementValue,'.')) and not(contains($elementValue,' '))">
				<xsl:if test="number($elementValue) &lt; $minIncl or number($elementValue) &gt; $maxIncl">
					<error>
						<context>
							<xsl:value-of select="$context"/>
						</context>
						<text>*** <xsl:value-of select="$elementName"/> is outside allowable range; minIncl=<xsl:value-of select="$minIncl"/>, maxIncl=<xsl:value-of select="$maxIncl"/>. Value = '<xsl:value-of select="$elementValue"/>'.</text>
					</error>
				</xsl:if>
			</xsl:when>
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$context"/>
					</context>
					<text>*** <xsl:value-of select="$elementName"/> is not a valid integer number. Value = '<xsl:value-of select="$elementValue"/>'.</text>
				</error>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:template>
	<xsl:template name="isValidNumber">
		<xsl:param name="elementName"/>
		<xsl:param name="elementValue"/>
		<xsl:param name="minIncl"/>
		<xsl:param name="maxIncl"/>
		<xsl:param name="maxDecs"/>
		<xsl:param name="context"/>
		<xsl:choose>
			<xsl:when test="string(number($elementValue)) !='NaN' and not(contains($elementValue,' ')) and not(contains($elementValue,'e'))">
				<xsl:if test="number($elementValue) &lt; $minIncl or number($elementValue) &gt; $maxIncl">
					<error>
						<context>
							<xsl:value-of select="$context"/>
						</context>
						<text>*** <xsl:value-of select="$elementName"/> is outside allowable range; minIncl=<xsl:value-of select="$minIncl"/>, maxIncl=<xsl:value-of select="$maxIncl"/>. Value = '<xsl:value-of select="$elementValue"/>'.</text>
					</error>
				</xsl:if>
			</xsl:when>
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$context"/>
					</context>
					<text>*** <xsl:value-of select="$elementName"/> is not a valid number. Value = '<xsl:value-of select="$elementValue"/>'.</text>
				</error>
			</xsl:otherwise>
		</xsl:choose>
		<xsl:if test="string-length(substring-after($elementValue,'.')) &gt; $maxDecs">
			<error>
				<context>
					<xsl:value-of select="$context"/>
				</context>
				<text>*** <xsl:value-of select="$elementName"/> has too many decimal places; maxDecs=<xsl:value-of select="$maxDecs"/>. Value = '<xsl:value-of select="$elementValue"/>'.</text>
			</error>
		</xsl:if>
	</xsl:template>
	<xsl:template name="isValidPeriod">
		<xsl:param name="elementName"/>
		<xsl:param name="elementValue"/>
		<xsl:param name="testNumber"/>
		<xsl:param name="context"/>
		<xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> element for product type of '<xsl:value-of select="$productType"/>'. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
		<xsl:choose>
			<xsl:when test="$elementValue='D'"/>
			<xsl:when test="$elementValue='M'"/>
			<xsl:when test="$elementValue='Y'"/>
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$context"/>
					</context>
					<text>*** <xsl:value-of select="$errorText"/>
					</text>
				</error>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:template>
	<xsl:template name="isValidPeriodMultiplier">
		<xsl:param name="elementName"/>
		<xsl:param name="elementValue"/>
		<xsl:param name="testNumber"/>
		<xsl:param name="context"/>
		<xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> element. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
		<xsl:choose>
			<xsl:when test="not(contains($elementValue,'.'))">
				<xsl:if test="string(number($elementValue)) ='NaN'">
					<error>
						<context>
							<xsl:value-of select="$context"/>
						</context>
						<text>*** <xsl:value-of select="$errorText"/>
						</text>
					</error>
				</xsl:if>
			</xsl:when>
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$context"/>
					</context>
					<text>*** <xsl:value-of select="$errorText"/>
					</text>
				</error>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:template>
	<xsl:template name="isValidProductType">
		<xsl:param name="elementName"/>
		<xsl:param name="elementValue"/>
		<xsl:param name="testNumber"/>
		<xsl:param name="context"/>
		<xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> element when SWBML version = "<xsl:value-of select="$version"/>". Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
		<xsl:if test="$version='4-9'">
			<xsl:choose>
				<xsl:when test="$elementValue='Index Variance Swap'"/>
				<xsl:when test="$elementValue='Share Variance Swap'"/>
				<xsl:when test="$elementValue='Equity Share Option'"/>
				<xsl:when test="$elementValue='Equity Index Option'"/>
				<xsl:when test="$elementValue='Share Dividend Swap'"/>
				<xsl:when test="$elementValue='Index Dividend Swap'"/>
				<xsl:when test="$elementValue='Dispersion Variance Swap'"/>
				<xsl:otherwise>
					<error>
						<context>
							<xsl:value-of select="$context"/>
						</context>
						<text>*** <xsl:value-of select="$errorText"/>
						</text>
					</error>
				</xsl:otherwise>
			</xsl:choose>
		</xsl:if>
	</xsl:template>
	<xsl:template name="isValidRateSource">
		<xsl:param name="elementName"/>
		<xsl:param name="elementValue"/>
		<xsl:param name="testNumber"/>
		<xsl:param name="context"/>
		<xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> element. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
		<xsl:choose>
			<xsl:when test="$elementValue='Reuters'"/>
			<xsl:when test="$elementValue='Telerate'"/>
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$context"/>
					</context>
					<text>*** <xsl:value-of select="$errorText"/>
					</text>
				</error>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:template>
	<xsl:template name="isValidRateSourcePage">
		<xsl:param name="elementName"/>
		<xsl:param name="elementValue"/>
		<xsl:param name="testNumber"/>
		<xsl:param name="context"/>
		<xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> element. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
		<xsl:choose>
			<xsl:when test="$elementValue='TAIFX1'"/>
			<xsl:when test="$elementValue='HKD='"/>
			<xsl:when test="$elementValue='KRW='"/>
			<xsl:when test="$elementValue='INR='"/>
			<xsl:when test="$elementValue='MYR='"/>
			<xsl:when test="$elementValue='NZD='"/>
			<xsl:when test="$elementValue='IDR01'"/>
			<xsl:when test="$elementValue='THBDFIX=ABSG'"/>
			<xsl:when test="$elementValue='SIBP'"/>
			<xsl:when test="$elementValue='HSRA'"/>
			<xsl:when test="$elementValue='Official RBIB'"/>
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$context"/>
					</context>
					<text>*** <xsl:value-of select="$errorText"/>
					</text>
				</error>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:template>
	<xsl:template name="isValidReferenceCurrency">
		<xsl:param name="elementName"/>
		<xsl:param name="elementValue"/>
		<xsl:param name="testNumber"/>
		<xsl:param name="context"/>
		<xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> element. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
		<xsl:choose>
			<xsl:when test="$elementValue='AUD'"/>
			<xsl:when test="$elementValue='HKD'"/>
			<xsl:when test="$elementValue='IDR'"/>
			<xsl:when test="$elementValue='INR'"/>
			<xsl:when test="$elementValue='KRW'"/>
			<xsl:when test="$elementValue='MYR'"/>
			<xsl:when test="$elementValue='NZD'"/>
			<xsl:when test="$elementValue='SGD'"/>
			<xsl:when test="$elementValue='THB'"/>
			<xsl:when test="$elementValue='TWD'"/>
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$context"/>
					</context>
					<text>*** <xsl:value-of select="$errorText"/>
					</text>
				</error>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:template>
	<xsl:template name="isValidTime">
		<xsl:param name="elementName"/>
		<xsl:param name="elementValue"/>
		<xsl:param name="testNumber"/>
		<xsl:param name="context"/>
		<xsl:variable name="errorText">Missing, empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
		<xsl:choose>
			<xsl:when test="$elementValue='10:00:00'"/>
			<xsl:when test="$elementValue='11:00:00'"/>
			<xsl:when test="$elementValue='11:30:00'"/>
			<xsl:when test="$elementValue='12:00:00'"/>
			<xsl:when test="$elementValue='12:30:00'"/>
			<xsl:when test="$elementValue='14:10:00'"/>
			<xsl:when test="$elementValue='14:15:00'"/>
			<xsl:when test="$elementValue='14:30:00'"/>
			<xsl:when test="$elementValue='14:45:00'"/>
			<xsl:when test="$elementValue='15:15:00'"/>
			<xsl:when test="$elementValue='16:00:00'"/>
			<xsl:when test="$elementValue='16:30:00'"/>
			<xsl:when test="$elementValue='17:00:00'"/>
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$context"/>
					</context>
					<text>*** <xsl:value-of select="$errorText"/>
					</text>
				</error>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:template>
	<xsl:template name="isValidVarianceSwapConfirmationType">
		<xsl:param name="elementName"/>
		<xsl:param name="elementValue"/>
		<xsl:param name="testNumber"/>
		<xsl:param name="context"/>
		<xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> element. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
		<xsl:choose>
			<xsl:when test="$elementValue='ISDA2004EquityAmericasInterdealer'"/>
			<xsl:when test="$elementValue='ISDA2007VarianceSwapAmericas'"/>			
			<xsl:when test="$elementValue='ISDA2007VarianceSwapEuropean'"/>		
			<xsl:when test="$elementValue='2005VarianceSwapEuropeanInterdealer'"/>
			<xsl:when test="$elementValue='ISDA2006VarianceSwapJapaneseInterdealer'"/>
			<xsl:when test="$elementValue='ISDA2007VarianceSwapAsiaExcludingJapan'"/>
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$context"/>
					</context>
					<text>*** <xsl:value-of select="$errorText"/>
					</text>
				</error>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:template>
	<xsl:template name="isValidDispersionVarianceSwapConfirmationType">
		<xsl:param name="elementName"/>
		<xsl:param name="elementValue"/>
		<xsl:param name="testNumber"/>
		<xsl:param name="context"/>
		<xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> element. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
		<xsl:choose>
			<xsl:when test="$elementValue='ISDA2007DispersionVarianceSwapEuropean'"/>
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$context"/>
					</context>
					<text>*** <xsl:value-of select="$errorText"/>
					</text>
				</error>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:template>
	<xsl:template name="isValidDividendSwapConfirmationType">
		<xsl:param name="elementName"/>
		<xsl:param name="elementValue"/>
		<xsl:param name="testNumber"/>
		<xsl:param name="context"/>
		<xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> element. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
		<xsl:choose>
			<xsl:when test="$elementValue='2006DividendSwapEuropeanInterdealer'"/>
			<xsl:when test="$elementValue='DividendSwapAmericasPrivate'"/>
			<xsl:when test="$elementValue='ISDA2008DividendSwapJapan' "/>
			<xsl:when test="$elementValue='ISDA2008DividendSwapJapaneseRev1' "/>
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$context"/>
					</context>
					<text>*** <xsl:value-of select="$errorText"/>
					</text>
				</error>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:template>
	<xsl:template match="fpml:swbBusinessConductDetails">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<xsl:apply-templates select="fpml:swbMidMarketPrice">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
	</xsl:template>
	<xsl:template match="fpml:swbMidMarketPrice">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!-- Check that Mid Market Price Type is one the values specified in Scheme-->
		<xsl:if test="fpml:swbUnit">
			<xsl:choose>
				<xsl:when test="fpml:swbUnit/text()='Price'"/>
				<xsl:when test="fpml:swbUnit/text()='BasisPoints'"/>
				<xsl:when test="fpml:swbUnit/text()='Percentage'"/>
				<xsl:when test="fpml:swbUnit/text()='Level'"/>
				<xsl:otherwise>
					<error>
						<context>
							<xsl:value-of select="$context"/>
						</context>
						<text>*** Invalid value submitted for <xsl:value-of select="local-name()"/>/fpml:swbUnit Value = '<xsl:value-of select="fpml:swbUnit/text()"/>'.</text>
					</error>
				</xsl:otherwise>
			</xsl:choose>
		</xsl:if>
		<!-- Check that Mid Market Price amount is valid-->
		<xsl:if test=" fpml:swbAmount and (string(number(fpml:swbAmount/text())) ='NaN' or contains(fpml:swbAmount/text(),'e') or 	contains(fpml:swbAmount/text(),'E'))">
			<error>
				<context>
					<xsl:value-of select="$context"/>
				</context>
				<text>*** Invalid value submitted for <xsl:value-of select="local-name()"/>/swbAmount Value = '<xsl:value-of select="fpml:swbAmount/text()"/>'.</text>
			</error>
		</xsl:if>
		<!-- Check that Mid Market Price amount is valid-->
		<xsl:call-template name="isValidMidMarketAmount">
			<xsl:with-param name="elementName">fpml:swbAmount</xsl:with-param>
			<xsl:with-param name="elementValue">
				<xsl:value-of select="fpml:swbAmount"/>
			</xsl:with-param>
			<xsl:with-param name="minIncl">-9999999999.99999999</xsl:with-param>
			<xsl:with-param name="maxIncl">9999999999.99999999</xsl:with-param>
			<xsl:with-param name="maxDecs">8</xsl:with-param>
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:call-template>
		<!-- Check that Mid Market Price type is specified when Currency & Amount are not null-->
		<xsl:if test="not(string-length(fpml:swbUnit) &gt; 0) and (fpml:swbCurrency or fpml:swbAmount)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>***Mid-Market Price Type is required.</text>
			</error>
		</xsl:if>
		<!--Check that Mid Market Price value is specified when Type is not null-->
		<xsl:if test="string-length(fpml:swbUnit) &gt; 0 and not (fpml:swbCurrency) and not (fpml:swbAmount)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>***Mid-Market Price Value is required.</text>
			</error>
		</xsl:if>
		<!-- Check that Mid Market Price value is specified when Type and Currency are not null-->
		<xsl:if test="fpml:swbUnit/text() = 'Price' and  fpml:swbCurrency and not(fpml:swbAmount)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>***Mid-Market Price Value is required.</text>
			</error>
		</xsl:if>
		<!--Check that Mid Market Price currency is not specified when type is not 'Price'-->
		<xsl:if test="not(fpml:swbUnit/text() = 'Price') and string-length(fpml:swbUnit) &gt; 0 and string-length(fpml:swbCurrency) &gt; 0">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>***Mid-Market Price Currency not allowed for type.</text>
			</error>
		</xsl:if>
		<!--Check that Mid Market Price currency is specified when type is 'Price'-->
		<xsl:if test=" fpml:swbUnit/text()= 'Price' and fpml:swbAmount and not(string-length(fpml:swbCurrency) &gt; 0)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>***Mid-Market Price currency cannot be blank.</text>
			</error>
		</xsl:if>
	</xsl:template>
	<xsl:template name="isValidMidMarketAmount">
		<xsl:param name="elementName"/>
		<xsl:param name="elementValue"/>
		<xsl:param name="minIncl"/>
		<xsl:param name="maxIncl"/>
		<xsl:param name="maxDecs"/>
		<xsl:param name="context"/>
		<xsl:if test="string(number($elementValue)) and (string(number($elementValue)) !='NaN' and not(contains($elementValue,'e')) and    not(contains($elementValue,'E')))">
			<xsl:if test="number($elementValue) &lt; $minIncl or number($elementValue) &gt; $maxIncl">
				<error>
					<context>
						<xsl:value-of select="$context"/>
					</context>
					<text>*** <xsl:value-of select="$elementName"/> is outside allowable range; minIncl=<xsl:value-of select="$minIncl"/>, maxIncl=<xsl:value-of select="$maxIncl"/>. Value = '<xsl:value-of select="$elementValue"/>'.</text>
				</error>
			</xsl:if>
		</xsl:if>
		<xsl:if test="string-length(substring-after($elementValue,'.')) &gt; $maxDecs">
			<error>
				<context>
					<xsl:value-of select="$context"/>
				</context>
				<text>*** <xsl:value-of select="$elementName"/> has too many decimal places; maxDecs=<xsl:value-of select="$maxDecs"/>. Value = '<xsl:value-of select="$elementValue"/>'.</text>
			</error>
		</xsl:if>
	</xsl:template>
	<xsl:template match="fpml:swbAllocations">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<xsl:apply-templates select="fpml:swbAllocation">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
	</xsl:template>
	<xsl:template match="fpml:swbAllocation">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>]
		</xsl:variable>
		<xsl:variable name="reportingAllocationData.rtf">
			<xsl:apply-templates select="fpml:swbAllocationReportingDetails/node()" mode="mapReportingData"/>
		</xsl:variable>
		<!-- Start DF Fields -->
		<!-- New call-template (template is in included .xsl) -->
		<xsl:choose>
			<xsl:when test="function-available('common:node-set')">
				<xsl:call-template name="swbAllocationReportingDetails">
					<xsl:with-param name="reportingAllocationData" select="common:node-set($reportingAllocationData.rtf)"/>
				</xsl:call-template>
			</xsl:when>
			<xsl:otherwise>
				<xsl:call-template name="swbAllocationReportingDetails">
					<xsl:with-param name="reportingAllocationData" select="$reportingAllocationData.rtf"/>
				</xsl:call-template>
			</xsl:otherwise>
		</xsl:choose>
		<!-- End DF Fields -->
	</xsl:template>
</xsl:stylesheet>
