<?xml version="1.0" encoding="UTF-8"?>
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
	<xsl:output method="xml"/>
	<xsl:variable name="CFTCIssuerIdScheme">http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier</xsl:variable>
	<xsl:variable name="LEIScheme">http://www.fpml.org/coding-scheme/external/iso17442</xsl:variable>
	<xsl:template name="swbTradeEventReportingDetails">
		<xsl:param name="context"/>
		<xsl:param name="reportingData" select="node()"/>
		<xsl:variable name="newContext"><xsl:value-of select="$context"/>/swbTradeEventReportingDetails</xsl:variable>
		<xsl:apply-templates select="$reportingData/node()" mode="reportingFields">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/><!--/<xsl:value-of select="local-name()"/-->
			</xsl:with-param>
			<xsl:with-param name="reportingData" select="$reportingData"/>
		</xsl:apply-templates>
	</xsl:template>
	<xsl:template name="swbAllocationReportingDetails">
		<xsl:param name="context"/>
		<xsl:param name="reportingAllocationData"/>
		<!--xsl:param name="allocationNum"/-->
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!--xsl:apply-templates select="$reportingAllocationData/node()" mode="reportingFields">
			<xsl:with-param name="context">
				<xsl:value-of select="$context"/-->
				<!--/<xsl:value-of select="local-name()"/>[test2]-->
			<!--/xsl:with-param>
			<xsl:with-param name="reportingAllocationData" select="$reportingAllocationData"/>
		</xsl:apply-templates-->
		<!-- Ensure that only settable elements are passed through -->
		<xsl:if test="$reportingAllocationData/swbReportingRegimeInformation/swbSupervisoryBodyCategory">
			<error><context><xsl:value-of select="$newContext"/></context><text>*** Can't submit swbSupervisoryBodyCategory for allocations.</text></error>
		</xsl:if>
		<xsl:if test="$reportingAllocationData/swbReportingRegimeInformation/swbReportTo">
			<error><context><xsl:value-of select="$newContext"/></context><text>*** Can't submit swbReportTo for allocations.</text></error>
		</xsl:if>
		<xsl:if test="$reportingAllocationData/swbReportingRegimeInformation/swbMandatoryClearingIndicator">
			<error><context><xsl:value-of select="$newContext"/></context><text>*** Can't submit swbMandatoryClearingIndicator for allocations.</text></error>
		</xsl:if>
		<xsl:if test="$reportingAllocationData/swbReportingRegimeInformation/swbLargeSizeTrade">
			<error><context><xsl:value-of select="$newContext"/></context><text>*** Can't submit swbLargeSizeTrade for allocations.</text></error>
		</xsl:if>
		<xsl:if test="$reportingAllocationData/swbPartyTradeInformation/swbTimestamps">
			<error><context><xsl:value-of select="$newContext"/></context><text>*** Can't submit swbTimestamps for allocations.</text></error>
		</xsl:if>
		<xsl:if test="$reportingAllocationData/swbPartyTradeInformation/swbExecutionDateTime">
			<error><context><xsl:value-of select="$newContext"/></context><text>*** Can't submit swbExecutionDateTime for allocations.</text></error>
		</xsl:if>
		<xsl:if test="$reportingAllocationData/swbPartyTradeInformation/swbNonStandardTerms">
			<error><context><xsl:value-of select="$newContext"/></context><text>*** Can't submit swbNonStandardTerms for allocations.</text></error>
		</xsl:if>
		<xsl:if test="$reportingAllocationData/swbPartyTradeInformation/swbExecutionVenueType">
			<error><context><xsl:value-of select="$newContext"/></context><text>*** Can't submit swbExecutionVenueType for allocations.</text></error>
		</xsl:if>
		<xsl:if test="$reportingAllocationData/swbPartyTradeInformation/swbVerificationMethod">
			<error><context><xsl:value-of select="$newContext"/></context><text>*** Can't submit swbVerificationMethod for allocations.</text></error>
		</xsl:if>
		<xsl:if test="$reportingAllocationData/swbPartyTradeInformation/swbConfirmationMethod">
			<error><context><xsl:value-of select="$newContext"/></context><text>*** Can't submit swbConfirmationMethod for allocations.</text></error>
		</xsl:if>
		<xsl:apply-templates select="$reportingAllocationData/swbReportingRegimeInformation/swbJurisdiction" mode="reportingFields">
			<xsl:with-param name="context"><xsl:value-of select="$context"/></xsl:with-param><xsl:with-param name="reportingData" select="$reportingAllocationData"/>
		</xsl:apply-templates>
		<xsl:apply-templates select="$reportingAllocationData/swbReportingRegimeInformation/swbObligatoryReporting" mode="reportingFields">
			<xsl:with-param name="context"><xsl:value-of select="$context"/></xsl:with-param><xsl:with-param name="reportingData" select="$reportingAllocationData"/>
		</xsl:apply-templates>
		<xsl:apply-templates select="$reportingAllocationData/swbReportingRegimeInformation/swbReportingCounterpartyReference" mode="reportingFields">
			<xsl:with-param name="context"><xsl:value-of select="$context"/></xsl:with-param><xsl:with-param name="reportingData" select="$reportingAllocationData"/>
		</xsl:apply-templates>
	</xsl:template>
	<xsl:template name="swbNovationExecutionUniqueTransactionId">
		<xsl:param name="context"/>
		<xsl:param name="reportingData"/>		
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>			
		</xsl:variable>
		<xsl:apply-templates select="$reportingData/swbNovationExecutionUniqueTransactionId" mode="reportingFields">
			<xsl:with-param name="context">
				<xsl:value-of select="$context"/>			
			</xsl:with-param>
			<xsl:with-param name="reportingData" select="$reportingData"/>
		</xsl:apply-templates>
	</xsl:template>		
	<xsl:template match="swbJurisdiction" mode="reportingFields">
		<xsl:param name="context"/>
		<xsl:param name="reportingData"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<xsl:choose>
			<xsl:when test="text()='DoddFrank' or text()='JFSA' or text()='ESMA' or text()='HKMA'"/>
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Invalid value submitted for <xsl:value-of select="local-name()"/>.Value = '<xsl:value-of select="text()"/>'.</text>
				</error>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:template>
	<xsl:template match="swbReportingRegimeInformation/swbSupervisoryBodyCategory" mode="reportingFields">
		<xsl:param name="context"/>
		<xsl:param name="reportingData"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<xsl:choose>
			<xsl:when test="text()='BroadBased'"/>
			<xsl:when test="text()='Mixed'"/>
			<xsl:when test="text()='NarrowBased'"/>
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$context"/>
					</context>
					<text>*** Invalid value submitted for <xsl:value-of select="local-name()"/>.Value = '<xsl:value-of select="text()"/>'.</text>
				</error>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:template>
	<!-- for DTD in case of boolean not being defined for the element -->
	<xsl:template match="swbObligatoryReporting" mode="reportingFields">
		<xsl:param name="context"/>
		<xsl:param name="reportingData"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<xsl:choose>
			<xsl:when test="text()='true'"/>
			<xsl:when test="text()='false'"/>
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$context"/>
					</context>
					<text>*** Invalid value submitted for <xsl:value-of select="local-name()"/>. Value = '<xsl:value-of select="text()"/>'.</text>
				</error>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:template>
	<!-- for DTD in case of boolean not being defined for the element -->
	<xsl:template match="swbMandatoryClearingIndicator" mode="reportingFields">
		<xsl:param name="context"/>
		<xsl:param name="reportingData"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<xsl:choose>
			<xsl:when test="text()='true'">
				<xsl:if test="../swbObligatoryReporting='false'">
					<error>
						<context>
							<xsl:value-of select="$context"/>
						</context>
						<text>*** Invalid value submitted for <xsl:value-of select="local-name()"/>. Value = '<xsl:value-of select="text()"/>'. Value cannot be provided where swbObligatoryReporting = 'false'</text>
					</error>
				</xsl:if>
			</xsl:when>
			<xsl:when test="text()='false'"/>
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$context"/>
					</context>
					<text>*** Invalid value submitted for <xsl:value-of select="local-name()"/>. Value = '<xsl:value-of select="text()"/>'.</text>
				</error>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:template>
	<!-- also validates swTradeId -->
	<xsl:template match="swbIssuer" mode="reportingFields">
		<xsl:param name="context"/>
		<xsl:param name="reportingData"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
				<xsl:call-template name="isValidUSI">
					<xsl:with-param name="USI">
						<xsl:value-of select="preceding-sibling::node()/swTradeId/text()"/>
					</xsl:with-param>
					<xsl:with-param name="USINamespace">
						<xsl:value-of select="text()"/>
					</xsl:with-param>
					<xsl:with-param name="issuerIdScheme">
						<xsl:value-of select="@issuerIdScheme"/>
					</xsl:with-param>
					<xsl:with-param name="context">
						<xsl:value-of select="$newContext"/>
					</xsl:with-param>
				</xsl:call-template>
	</xsl:template>
	<xsl:template match="swbReportingCounterpartyReference" mode="reportingFields">
		<xsl:param name="context"/>
		<xsl:param name="reportingData"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<!--xsl:choose>
			<xsl:when test="@href='partyA'"/>
			<xsl:when test="@href='partyB'"/>
			<xsl:when test="@href='#partyA'"/>
			<xsl:when test="@href='#partyB'"/>
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$context"/>
					</context>
					<text>*** Invalid value submitted for <xsl:value-of select="local-name()"/>/@href. Value = '<xsl:value-of select="@href"/>'.</text>
				</error>
			</xsl:otherwise>
		</xsl:choose-->
	</xsl:template>
	<!-- Credit/GT only validation - element CANNOT be present in submitted swdml for other asset classes so is safe to just validate it's vvalue if it exists
	/SWDML/swTradeEventReportingDetails/swPriceNotation/swAmount
	/SWDML/swTradeEventReportingDetails/swPriceNotation/swUnit/@unitScheme
	/SWDML/swTradeEventReportingDetails/swPriceNotation/swUnit
	Price
	BasisPoints
	Percentage
    UpfrontPoints
    Amount
	-->
	<xsl:template match="swbPriceNotation|swAdditionalPriceNotation" mode="reportingFields">
		<xsl:param name="context"/>
		<xsl:param name="reportingData"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<xsl:choose>
			<xsl:when test="swbUnit[not(@unitScheme)]"/>
			<xsl:when test="swbUnit/@unitScheme='http://www.markitwire.com/spec/2012/coding-scheme/price-quote-units'"/>
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$context"/>
					</context>
					<text>*** Invalid value submitted for <xsl:value-of select="local-name()"/>/swbUnit/@unitScheme. Value = '<xsl:value-of select="swbUnit/@unitScheme"/>'.</text>
				</error>
			</xsl:otherwise>
		</xsl:choose>
		<xsl:choose>
			<xsl:when test="swbUnit/text()='Price'"/>
			<xsl:when test="swbUnit/text()='BasisPoints'"/>
			<xsl:when test="swbUnit/text()='Percentage'"/>
			<xsl:when test="swbUnit/text()='UpfrontPoints'"/>
			<xsl:when test="swbUnit/text()='Amount'"/>
			<xsl:when test="swbUnit/text()='Level'"/>
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$context"/>
					</context>
					<text>*** Invalid value submitted for <xsl:value-of select="local-name()"/>/swbUnit. Value = '<xsl:value-of select="swbUnit/text()"/>'.</text>
				</error>
			</xsl:otherwise>
		</xsl:choose>
		<xsl:if test="string(number(swbAmount/text())) ='NaN' or contains(swbAmount/text(),' ') or contains(swbAmount/text(),'e') or contains(swbAmount/text(),'E')">
			<error>
				<context>
					<xsl:value-of select="$context"/>
				</context>
				<text>*** Invalid value submitted for <xsl:value-of select="local-name()"/>/swAmount. Value = '<xsl:value-of select="swbAmount/text()"/>'.</text>
			</error>
		</xsl:if>
	</xsl:template>
	<xsl:template match="swbAdditionalPriceNotation" mode="reportingFields">
		<xsl:param name="context"/>
		<xsl:param name="reportingData"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
	</xsl:template>
	<!-- Equity Only
/SWDML/swTradeEventReportingDetails/swReportableProduct/swSecondaryAssetClass/@assetClassScheme	
/SWDML/swTradeEventReportingDetails/swReportableProduct/swSecondaryAssetClass
-->
	<xsl:template match="swbSecondaryAssetClass" mode="reportingFields">
		<xsl:param name="context"/>
		<xsl:param name="reportingData"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<xsl:choose>
			<xsl:when test="text()='Credit'"/>
			<xsl:when test="text()='InterestRate'"/>
			<xsl:when test="text()='ForeignExchange'"/>
			<xsl:when test="text()='Equity'"/>
			<xsl:when test="text()='Commodity'"/>
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$context"/>
					</context>
					<text>*** Invalid value submitted for <xsl:value-of select="local-name()"/>. Value = '<xsl:value-of select="text()"/>'.</text>
				</error>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:template>
	<xsl:template match="swbReportTo" mode="reportingFields">
		<xsl:param name="context"/>
		<xsl:param name="reportingData"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>

		<!--
		<xsl:apply-templates select="swbPartyReference" mode="checkIsRCP">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>			
			</xsl:with-param>
		</xsl:apply-templates>
		-->
		
		<xsl:if test="count(swbRoute) != 1">
				<error>
					<context>
						<xsl:value-of select="$context"/>
					</context>
					<text>*** Invalid cardinality of <xsl:value-of select="local-name()"/> submission. Current implmentation supports only 1 occurence.</text>
				</error>		
		</xsl:if>
		<xsl:apply-templates select="swbRoute" mode="reportingFields_validateValues">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>			
			</xsl:with-param>
		</xsl:apply-templates>
	</xsl:template>
	<xsl:template match="swbRoute" mode="reportingFields">
		<xsl:apply-templates select="swbDestination" mode="reportingFields_validateValues">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>			
			</xsl:with-param>
		</xsl:apply-templates>
		<xsl:apply-templates select="swbIntermediary" mode="reportingFields_validateValues">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>			
			</xsl:with-param>
		</xsl:apply-templates>
		<xsl:choose>
			<!-- Dodd-Frank / CFTC --> 
			<xsl:when test="swbDestination='DTCCSDR' and swbIntermediary='DTCCGTR'"/>
			<!-- CME SDR -->
			<xsl:when test="swbDestination='CMESDR' and not(swbIntermediary)"/>
			<!-- BBG SDR -->
			<xsl:when test="swbDestination='BBGSDR' and not(swbIntermediary)"/>
			<!-- Unspecified SDR -->
			<xsl:when test="swbDestination='Unspecified' and not(swbIntermediary)"/>
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$context"/>
					</context>
					<text>*** Invalid  combination of values submitted for <xsl:value-of select="local-name()"/> swbDestination = '<xsl:value-of select="swbDestination/text()"/>', swbIntermediary = '<xsl:value-of select="swbIntermediary/text()"/>'.</text>
				</error>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:template>
	<xsl:template match="swbDestination" mode="reportingFields_validateValues">
		<xsl:param name="context"/>
		<xsl:choose>
			<xsl:when test="text()='DTCCSDR'"/>
			<xsl:when test="text()='CMESDR'"/>
			<xsl:when test="text()='BBGSDR'"/>
			<xsl:when test="text()='Unspecified'"/>	
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$context"/>
					</context>
					<text>*** Invalid value submitted for <xsl:value-of select="local-name()"/>. Value = '<xsl:value-of select="text()"/>'.</text>
				</error>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:template>
	<xsl:template match="swbIntermediary" mode="reportingFields_validateValues">
		<xsl:param name="context"/>
		<xsl:choose>
			<xsl:when test="text()='DTCCGTR'"/>
			<xsl:when test="text()='None-Direct'"/>
			<!--xsl:when test="text()='Unspecified'"/-->
			<xsl:otherwise>
				<error>
					<context>
						<xsl:value-of select="$context"/>
					</context>
					<text>*** Invalid value submitted for <xsl:value-of select="local-name()"/>. Value = '<xsl:value-of select="text()"/>'.</text>
				</error>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:template>
	<xsl:template match="swbReportTo/swbPartyReference" mode="checkIsRCP">
		<xsl:param name="context"/>
		<xsl:variable name="rcpHRef" select="../../swbReportingCounterpartyReference/@href"/>
		<xsl:variable name="tradePartyRef" select="@href='partyA' or @href='#partyA' or @href='partyB' or @href='#partyB'"/>
		<xsl:variable name="executionVenue" select="../../../../swbPrivatePartyTradeEventReportingDetails/swbPartyTradeInformation/swbExecutionVenueType"/>
		<xsl:choose>
                        <xsl:when test="$executionVenue='SEF'">
                                <xsl:if test="$tradePartyRef or @href=$rcpHRef">
                                        <error>
                                                <context>
                                                        <xsl:value-of select="$context"/>
                                                </context>
                                                <text>*** Invalid value submitted for <xsl:value-of select="local-name()"/>. Value = '<xsl:value-of select="@href"/>'. Only submission of SEF broker allowed</text>
                                        </error>
                                </xsl:if>
                        </xsl:when>
                        <xsl:when test="$executionVenue">
                                <xsl:if test="($rcpHRef and @href!=$rcpHRef) or (not($rcpHRef) and not($tradePartyRef))">
                                        <error>
                                                <context>
                                                        <xsl:value-of select="$context"/>
                                                </context>
                                                <text>*** Invalid value submitted for <xsl:value-of select="local-name()"/>. Value = '<xsl:value-of select="@href"/>'. Only submission of RCP allowed</text>
                                        </error>
                                </xsl:if>
                        </xsl:when>
                        <xsl:otherwise>
                                <xsl:if test="$tradePartyRef and $rcpHRef and @href!=$rcpHRef">
                                        <error>
                                                <context>
                                                        <xsl:value-of select="$context"/>
                                                </context>
                                                <text>*** Invalid value submitted for <xsl:value-of select="local-name()"/>. Value = '<xsl:value-of select="@href"/>'. Only submission of SEF broker or RCP allowed</text>
                                        </error>
                                </xsl:if>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:template>	
<!--
	For any structural validation on blocks being present, have a template for the block and test in here. Additional data may have to be pulled into the variable
	<xsl:template match="swNovationFeeTradeReportingDetails" mode="reportingFields"/>
	-->
	<!-- general drop through -->
	<xsl:template match="@*|node()" mode="reportingFields">
		<xsl:param name="context"/>
		<xsl:param name="reportingData"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		<xsl:apply-templates select="node()" mode="reportingFields">
			<xsl:with-param name="context">
				<xsl:value-of select="$newContext"/>
			</xsl:with-param>
			<xsl:with-param name="reportingData" select="$reportingData"/>
		</xsl:apply-templates>
	</xsl:template>
</xsl:stylesheet>
