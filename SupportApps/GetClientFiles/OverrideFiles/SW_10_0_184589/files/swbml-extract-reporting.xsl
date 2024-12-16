<?xml version="1.0" encoding="UTF-8"?>
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
	<xsl:output method="xml"/>
	<xsl:template name="outputCommonReportingFields">
		<xsl:param name="reportingData" select="node()"/>
		<xsl:param name="brokerPrivateData" select="node()"/>
		<xsl:param name="partyAPrivateData" select="node()"/>
		<xsl:param name="partyBPrivateData" select="node()"/>
		<xsl:param name="brokerPBPrivateData" select="node()"/>
		<xsl:param name="pbPrivateData" select="node()"/>
		<xsl:param name="clientPrivateData" select="node()"/>
		<xsl:variable name="swbPrivateData" 
                      select="$reportingData/swbPrivateData"/>
        <xsl:variable name="swbDFReporting"
                      select="$swbPrivateData/swbDFReporting"/>
		<ExecutionType>
			<xsl:value-of select="$reportingData/swbExecutionType"/>
		</ExecutionType>
		<xsl:choose>
			<xsl:when test="count($reportingData/swbPriceNotation) = 1">
				<PriceNotationType>
					<xsl:value-of select="$reportingData/swbPriceNotation/swbUnit"/>
				</PriceNotationType>
				<PriceNotationValue>
					<xsl:value-of select="$reportingData/swbPriceNotation/swbAmount"/>
				</PriceNotationValue>								
			</xsl:when>			
			<xsl:when test="count($reportingData/swbPriceNotation) &gt; 1">
				<xsl:for-each select="$reportingData/swbPriceNotation">
					<PriceNotation>
						<PriceNotationType>
							<xsl:value-of select="swbUnit"/>
						</PriceNotationType>
						<PriceNotationValue>
							<xsl:value-of select="swbAmount"/>
						</PriceNotationValue>
					</PriceNotation>							
				</xsl:for-each>	
				</xsl:when>			
		</xsl:choose>
		<xsl:choose>
			<xsl:when test="count($reportingData/swbAdditionalPriceNotation) = 1">
				<AdditionalPriceNotationType>
					<xsl:value-of select="$reportingData/swbAdditionalPriceNotation/swbUnit"/>
				</AdditionalPriceNotationType>
				<AdditionalPriceNotationValue>
					<xsl:value-of select="$reportingData/swbAdditionalPriceNotation/swbAmount"/>
				</AdditionalPriceNotationValue>								
			</xsl:when>			
			<xsl:when test="count($reportingData/swbAdditionalPriceNotation) &gt; 1">
				<xsl:for-each select="$reportingData/swbAdditionalPriceNotation">
					<AdditionalPriceNotation>
						<AdditionalPriceNotationType>
							<xsl:value-of select="swbUnit"/>
						</AdditionalPriceNotationType>
						<AdditionalPriceNotationValue>
							<xsl:value-of select="swbAmount"/>
						</AdditionalPriceNotationValue>
					</AdditionalPriceNotation>		
				</xsl:for-each>
			</xsl:when>			
		</xsl:choose>		
		<DFDataPresent>
			<xsl:choose>
				<xsl:when test="$reportingData/swbReportingRegimeInformation/swbJurisdiction='DoddFrank'">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</DFDataPresent>
		<DFRegulatorType>
			<xsl:value-of select="$reportingData/swbReportingRegimeInformation/swbSupervisoryBodyCategory"/>
		</DFRegulatorType>
		<Route1Destination>
			<xsl:choose>
				<xsl:when test="$reportingData/swbReportingRegimeInformation/swbReportTo/swRoute/swbDestination">
					<xsl:apply-templates select="$reportingData/swbReportingRegimeInformation/swbReportTo/swbRoute/swbDestination"/>
				</xsl:when>
			</xsl:choose>
		</Route1Destination>
		<Route1Intermediary>
			<xsl:choose>
				<xsl:when test="$reportingData/swbReportingRegimeInformation/swbReportTo/swbRoute/swbIntermediary">
					<xsl:apply-templates select="$reportingData/swbReportingRegimeInformation/swbReportTo/swbRoute/swbIntermediary"/>
				</xsl:when>
			</xsl:choose>
		</Route1Intermediary>
		<USINamespace>
			<xsl:value-of select="$reportingData/swbReportingRegimeInformation/swbUniqueTransactionId/swbIssuer"/>
		</USINamespace>
		
		<IntentToBlankUSINamespace>			
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="usins" select="normalize-space($reportingData/swbReportingRegimeInformation/swbUniqueTransactionId/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$reportingData/swbReportingRegimeInformation/swbUniqueTransactionId/swbIssuer and $usins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>			
		</IntentToBlankUSINamespace>			
		
		<USINamespacePrefix>
			<xsl:variable name="issuerPrefix" select="$reportingData/swbReportingRegimeInformation/swbUniqueTransactionId/swbIssuer/@issuerIdScheme"/>
			<!-- currently schema only allows up to 1 occurence. may be loosened depending on other jurisdictions -->
			<xsl:choose>
				<xsl:when test="string($issuerPrefix)='http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier'">CFTC</xsl:when>
			</xsl:choose>
		</USINamespacePrefix>
		<USI>
			<xsl:value-of select="$reportingData/swbReportingRegimeInformation/swbUniqueTransactionId/swbTradeId"/>
		</USI>

		<IntentToBlankUSI>			
			<xsl:variable name="usi" select="normalize-space($reportingData/swbReportingRegimeInformation/swbUniqueTransactionId/swbTradeId)"/>
			<xsl:choose>				
				<xsl:when test="$reportingData/swbReportingRegimeInformation/swbUniqueTransactionId/swbTradeId and $usi ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</IntentToBlankUSI>

		<ObligatoryReporting>
			<xsl:value-of select="$reportingData/swbReportingRegimeInformation/swbObligatoryReporting"/>
		</ObligatoryReporting>
		<SecondaryAssetClass>
			<xsl:value-of select="$reportingData/swbReportableProduct/swbSecondaryAssetClass"/>
		</SecondaryAssetClass>
        <ReportingCounterparty>
           <xsl:choose>
                <xsl:when test="$reportingData/productType='Offline Trade Credit'">
                    <xsl:choose>
                        <xsl:when test="$reportingData/swbReportingRegimeInformation/swbReportingCounterpartyReference/@href = $reportingData/partyRoles/transferor">partyA</xsl:when>              
                        <xsl:when test="$reportingData/swbReportingRegimeInformation/swbReportingCounterpartyReference/@href = $reportingData/partyRoles/remainingParty">partyB</xsl:when>
                    </xsl:choose>
                </xsl:when>   
                <xsl:otherwise>
                    <xsl:variable name="rcpHref">
	                <xsl:choose>
                            <xsl:when test="/SWBML/@version = '3-0' or /SWBML/@version = '3-1'">
                                <xsl:value-of select="substring-after($reportingData/swbReportingRegimeInformation/swbReportingCounterpartyReference/@href,'#')"/>
                            </xsl:when>
                            <xsl:otherwise>
                                <xsl:value-of select="string($reportingData/swbReportingRegimeInformation/swbReportingCounterpartyReference/@href)"/>
                            </xsl:otherwise>
                        </xsl:choose>
                    </xsl:variable>
                    <xsl:choose>
                        <xsl:when test="$rcpHref = ''"></xsl:when>
                        <xsl:otherwise><xsl:value-of select="$rcpHref"/></xsl:otherwise>
                    </xsl:choose>
                </xsl:otherwise>
            </xsl:choose>
        </ReportingCounterparty>
		<DFClearingMandatory>
			<xsl:value-of select="$reportingData/swbReportingRegimeInformation/swbMandatoryClearingIndicator"/>
		</DFClearingMandatory>
		<DFLargeSizeTrade>
			<xsl:value-of select="$reportingData/swbReportingRegimeInformation/swbLargeSizeTrade"/>
		</DFLargeSizeTrade>
		<BlockUSINamespace>
			<xsl:choose>
				<xsl:when test="$swbDFReporting/swbBlockUSINamespace">
					<xsl:value-of select="$swbDFReporting/swbBlockUSINamespace"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="$brokerPrivateData/swbPartyReportingRegimeInformation/swbRelatedTradeId[swbRelationshipType='BlockUSI']/swbIssuer"/>
				</xsl:otherwise>
			</xsl:choose>
		</BlockUSINamespace>
		<IntentToBlankBlockUSINamespace>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="usins" select="normalize-space($reportingData/swbReportingRegimeInformation/swbUniqueTransactionId/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$reportingData/swbReportingRegimeInformation/swbUniqueTransactionId/swbIssuer and $usins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</IntentToBlankBlockUSINamespace>
		<BlockUSI>
			<xsl:choose>
				<xsl:when test="$swbDFReporting/swbBlockUSI">
					<xsl:value-of select="$swbDFReporting/swbBlockUSI"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="$brokerPrivateData/swbPartyReportingRegimeInformation/swbRelatedTradeId[swbRelationshipType='BlockUSI']/swbTradeId"/>
				</xsl:otherwise>
			</xsl:choose>
		</BlockUSI>
		<IntentToBlankBlockUSI>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="usins" select="normalize-space($reportingData/swbReportingRegimeInformation/swbUniqueTransactionId/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$reportingData/swbReportingRegimeInformation/swbUniqueTransactionId/swbIssuer and $usins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</IntentToBlankBlockUSI>
		<ClearingException>
			<xsl:value-of select="$brokerPrivateData/swbPartyReportingRegimeInformation/swbEndUserException"/>
		</ClearingException>
		<Collateralized>
			<xsl:value-of select="$brokerPrivateData/swbPartyTradeInformation/swbCollateralizationType"/>
		</Collateralized>
		<ConfirmationTime>
			<xsl:value-of select="$brokerPrivateData/swbPartyTradeInformation/swbTimestamps/swbConfirmed"/>
		</ConfirmationTime>
		<EmbeddedOption/>
		<ExecutionTime>
			<xsl:choose>
				<xsl:when test="$swbPrivateData/swbExecutionDateTime">
					<xsl:value-of select="$swbPrivateData/swbExecutionDateTime"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="$brokerPrivateData/swbPartyTradeInformation/swbExecutionDateTime"/>
				</xsl:otherwise>
			</xsl:choose>
		</ExecutionTime>
		<ExecutionVenue>
			<xsl:value-of select="$brokerPrivateData/swbPartyTradeInformation/swbExecutionVenueType"/>
		</ExecutionVenue>
		<GTRBulkProcessingID>
			<xsl:value-of select="$brokerPrivateData/swbPartyReportingRegimeInformation/swbEventId/swbBulkProcessingEventId"/>
		</GTRBulkProcessingID>
		<NonStandardFlag>
			<xsl:value-of select="$brokerPrivateData/swbPartyTradeInformation/swbNonStandardTerms"/>
		</NonStandardFlag>
		<OffPlatformConfirmationType>
			<xsl:value-of select="$brokerPrivateData/swbPartyTradeInformation/swbConfirmationMethod"/>
		</OffPlatformConfirmationType>
		<OffPlatformVerificationType>
			<xsl:value-of select="$brokerPrivateData/swbPartyTradeInformation/swbVerificationMethod"/>
		</OffPlatformVerificationType>
		<PriceFormingEvent>
			<xsl:value-of select="$brokerPrivateData/swbPriceFormingEvent"/>
		</PriceFormingEvent>
		<PrimaryAssetClass/>
		<PriorUSINamespace>
			<xsl:value-of select="$brokerPrivateData/swbPartyReportingRegimeInformation/swbRelatedTradeId[swbRelationshipType='PriorUSI']/swbIssuer"/>
		</PriorUSINamespace>
		<IntentToBlankPriorUSINamespace>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="usins" select="normalize-space($reportingData/swbReportingRegimeInformation/swbUniqueTransactionId/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$reportingData/swbReportingRegimeInformation/swbUniqueTransactionId/swbIssuer and $usins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</IntentToBlankPriorUSINamespace>
		<PriorUSI>
			<xsl:value-of select="$brokerPrivateData/swbPartyReportingRegimeInformation/swbRelatedTradeId[swbRelationshipType='PriorUSI']/swbTradeId"/>
		</PriorUSI>
		<IntentToBlankPriorUSI>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="usins" select="normalize-space($reportingData/swbReportingRegimeInformation/swbUniqueTransactionId/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$reportingData/swbReportingRegimeInformation/swbUniqueTransactionId/swbIssuer and $usins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</IntentToBlankPriorUSI>
		<ProductIDType/>
		<ProductIDValue/>
		<ReportRT>
			<xsl:value-of select="$brokerPrivateData/swbPartyReportingRegimeInformation/swbReportingSpecification[swbReportingPurpose='RT']/swbReportingInstruction"/>
		</ReportRT>
		<ReportPET>
			<xsl:value-of select="$brokerPrivateData/swbPartyReportingRegimeInformation/swbReportingSpecification[swbReportingPurpose='PET']/swbReportingInstruction"/>
		</ReportPET>
		<ReportCONF>
			<xsl:value-of select="$brokerPrivateData/swbPartyReportingRegimeInformation/swbReportingSpecification[swbReportingPurpose='CONF']/swbReportingInstruction"/>
		</ReportCONF>
		<PartyABlockUSINamespace>
			<xsl:choose>
				<xsl:when test="$swbDFReporting/swbBlockUSINamespace">
					<xsl:value-of select="$swbDFReporting/swbBlockUSINamespace"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="$partyAPrivateData/swbPartyReportingRegimeInformation/swbRelatedTradeId[swbRelationshipType='BlockUSI']/swbIssuer"/>
				</xsl:otherwise>
			</xsl:choose>
		</PartyABlockUSINamespace>
		<PartyAIntentToBlankBlockUSINamespace>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="usins" select="normalize-space($reportingData/swbReportingRegimeInformation/swbUniqueTransactionId/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$reportingData/swbReportingRegimeInformation/swbUniqueTransactionId/swbIssuer and $usins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</PartyAIntentToBlankBlockUSINamespace>
		<PartyABlockUSI>
			<xsl:choose>
				<xsl:when test="$swbDFReporting/swbBlockUSI">
					<xsl:value-of select="$swbDFReporting/swbBlockUSI"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="$partyAPrivateData/swbPartyReportingRegimeInformation/swbRelatedTradeId[swbRelationshipType='BlockUSI']/swbTradeId"/>
				</xsl:otherwise>
			</xsl:choose>
		</PartyABlockUSI>
		<PartyAIntentToBlankBlockUSI>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="usins" select="normalize-space($reportingData/swbReportingRegimeInformation/swbUniqueTransactionId/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$reportingData/swbReportingRegimeInformation/swbUniqueTransactionId/swbIssuer and $usins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</PartyAIntentToBlankBlockUSI>
		<PartyAClearingException>
			<xsl:value-of select="$partyAPrivateData/swbPartyReportingRegimeInformation/swbEndUserException"/>
		</PartyAClearingException>
		<PartyACollateralized>
			<xsl:value-of select="$partyAPrivateData/swbPartyTradeInformation/swbCollateralizationType"/>
		</PartyACollateralized>
		<PartyAConfirmationTime>
			<xsl:value-of select="$partyAPrivateData/swbPartyTradeInformation/swbTimestamps/swbConfirmed"/>
		</PartyAConfirmationTime>
		<PartyAEmbeddedOption/>
		<PartyAExecutionTime>
			<xsl:choose>
				<xsl:when test="$swbPrivateData/swbExecutionDateTime">
					<xsl:value-of select="$swbPrivateData/swbExecutionDateTime"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="$partyAPrivateData/swbPartyTradeInformation/swbExecutionDateTime"/>
				</xsl:otherwise>
			</xsl:choose>
		</PartyAExecutionTime>
		<PartyAExecutionVenue>
			<xsl:value-of select="$partyAPrivateData/swbPartyTradeInformation/swbExecutionVenueType"/>
		</PartyAExecutionVenue>
		<PartyAGTRBulkProcessingID>
			<xsl:value-of select="$partyAPrivateData/swbPartyReportingRegimeInformation/swbEventId/swbBulkProcessingEventId"/>
		</PartyAGTRBulkProcessingID>
		<PartyANonStandardFlag>
			<xsl:value-of select="$partyAPrivateData/swbPartyTradeInformation/swbNonStandardTerms"/>
		</PartyANonStandardFlag>
		<PartyAOffPlatformConfirmationType>
			<xsl:value-of select="$partyAPrivateData/swbPartyTradeInformation/swbConfirmationMethod"/>
		</PartyAOffPlatformConfirmationType>
		<PartyAOffPlatformVerificationType>
			<xsl:value-of select="$partyAPrivateData/swbPartyTradeInformation/swbVerificationMethod"/>
		</PartyAOffPlatformVerificationType>
		<PartyAPriceFormingEvent>
			<xsl:value-of select="$partyAPrivateData/swbPriceFormingEvent"/>
		</PartyAPriceFormingEvent>
		<PartyAPrimaryAssetClass/>
		<PartyAPriorUSINamespace>
			<xsl:value-of select="$partyAPrivateData/swbPartyReportingRegimeInformation/swbRelatedTradeId[swbRelationshipType='PriorUSI']/swbIssuer"/>
		</PartyAPriorUSINamespace>
		<PartyAIntentToBlankPriorUSINamespace>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="usins" select="normalize-space($reportingData/swbReportingRegimeInformation/swbUniqueTransactionId/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$reportingData/swbReportingRegimeInformation/swbUniqueTransactionId/swbIssuer and $usins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</PartyAIntentToBlankPriorUSINamespace>
		<PartyAPriorUSI>
			<xsl:value-of select="$partyAPrivateData/swbPartyReportingRegimeInformation/swbRelatedTradeId[swbRelationshipType='PriorUSI']/swbTradeId"/>
		</PartyAPriorUSI>
		<PartyAIntentToBlankPriorUSI>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="usins" select="normalize-space($reportingData/swbReportingRegimeInformation/swbUniqueTransactionId/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$reportingData/swbReportingRegimeInformation/swbUniqueTransactionId/swbIssuer and $usins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</PartyAIntentToBlankPriorUSI>
		<PartyAProductIDType/>
		<PartyAProductIDValue/>
		<PartyBBlockUSINamespace>
			<xsl:choose>
				<xsl:when test="$swbDFReporting/swbBlockUSINamespace">
					<xsl:value-of select="$swbDFReporting/swbBlockUSINamespace"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="$partyBPrivateData/swbPartyReportingRegimeInformation/swbRelatedTradeId[swbRelationshipType='BlockUSI']/swbIssuer"/>
				</xsl:otherwise>
			</xsl:choose>
		</PartyBBlockUSINamespace>
		<PartyBIntentToBlankBlockUSINamespace>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="usins" select="normalize-space($reportingData/swbReportingRegimeInformation/swbUniqueTransactionId/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$reportingData/swbReportingRegimeInformation/swbUniqueTransactionId/swbIssuer and $usins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</PartyBIntentToBlankBlockUSINamespace>
		<PartyBBlockUSI>
			<xsl:choose>
				<xsl:when test="$swbDFReporting/swbBlockUSI">
					<xsl:value-of select="$swbDFReporting/swbBlockUSI"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="$partyBPrivateData/swbPartyReportingRegimeInformation/swbRelatedTradeId[swbRelationshipType='BlockUSI']/swbTradeId"/>
				</xsl:otherwise>
			</xsl:choose>
		</PartyBBlockUSI>
		<PartyBIntentToBlankBlockUSI>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="usins" select="normalize-space($reportingData/swbReportingRegimeInformation/swbUniqueTransactionId/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$reportingData/swbReportingRegimeInformation/swbUniqueTransactionId/swbIssuer and $usins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</PartyBIntentToBlankBlockUSI>
		<PartyBClearingException>
			<xsl:value-of select="$partyBPrivateData/swbPartyReportingRegimeInformation/swbEndUserException"/>
		</PartyBClearingException>
		<PartyBCollateralized>
			<xsl:value-of select="$partyBPrivateData/swbPartyTradeInformation/swbCollateralizationType"/>
		</PartyBCollateralized>
		<PartyBConfirmationTime>
			<xsl:value-of select="$partyBPrivateData/swbPartyTradeInformation/swbTimestamps/swbConfirmed"/>
		</PartyBConfirmationTime>
		<PartyBEmbeddedOption/>
		<PartyBExecutionTime>
			<xsl:choose>
				<xsl:when test="$swbPrivateData/swbExecutionDateTime">
					<xsl:value-of select="$swbPrivateData/swbExecutionDateTime"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="$partyBPrivateData/swbPartyTradeInformation/swbExecutionDateTime"/>
				</xsl:otherwise>
			</xsl:choose>
		</PartyBExecutionTime>
		<PartyBExecutionVenue>
			<xsl:value-of select="$partyBPrivateData/swbPartyTradeInformation/swbExecutionVenueType"/>
		</PartyBExecutionVenue>
		<PartyBGTRBulkProcessingID>
			<xsl:value-of select="$partyBPrivateData/swbPartyReportingRegimeInformation/swbEventId/swbBulkProcessingEventId"/>
		</PartyBGTRBulkProcessingID>
		<PartyBNonStandardFlag>
			<xsl:value-of select="$partyBPrivateData/swbPartyTradeInformation/swbNonStandardTerms"/>
		</PartyBNonStandardFlag>
		<PartyBOffPlatformConfirmationType>
			<xsl:value-of select="$partyBPrivateData/swbPartyTradeInformation/swbConfirmationMethod"/>
		</PartyBOffPlatformConfirmationType>
		<PartyBOffPlatformVerificationType>
			<xsl:value-of select="$partyBPrivateData/swbPartyTradeInformation/swbVerificationMethod"/>
		</PartyBOffPlatformVerificationType>
		<PartyBPriceFormingEvent>
			<xsl:value-of select="$partyBPrivateData/swbPriceFormingEvent"/>
		</PartyBPriceFormingEvent>
		<PartyBPrimaryAssetClass/>
		<PartyBPriorUSINamespace>
			<xsl:value-of select="$partyBPrivateData/swbPartyReportingRegimeInformation/swbRelatedTradeId[swbRelationshipType='PriorUSI']/swbIssuer"/>
		</PartyBPriorUSINamespace>
		<PartyBIntentToBlankPriorUSINamespace>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="usins" select="normalize-space($reportingData/swbReportingRegimeInformation/swbUniqueTransactionId/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$reportingData/swbReportingRegimeInformation/swbUniqueTransactionId/swbIssuer and $usins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</PartyBIntentToBlankPriorUSINamespace>
		<PartyBPriorUSI>
			<xsl:value-of select="$partyBPrivateData/swbPartyReportingRegimeInformation/swbRelatedTradeId[swbRelationshipType='PriorUSI']/swbTradeId"/>
		</PartyBPriorUSI>
		<PartyBIntentToBlankPriorUSI>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="usins" select="normalize-space($reportingData/swbReportingRegimeInformation/swbUniqueTransactionId/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$reportingData/swbReportingRegimeInformation/swbUniqueTransactionId/swbIssuer and $usins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</PartyBIntentToBlankPriorUSI>
		<PartyBProductIDType/>
		<PartyBProductIDValue/>
		<PBClientExecutionType>
			<xsl:value-of select="$reportingData/swbPBClientTradeReportingDetails/swbExecutionType"/>
		</PBClientExecutionType>
		<PBClientPriceNotationType>
			<xsl:value-of select="$reportingData/swbPBClientTradeReportingDetails/swbPriceNotation/swbUnit"/>
		</PBClientPriceNotationType>
		<PBClientPriceNotationValue>
			<xsl:value-of select="$reportingData/swbPBClientTradeReportingDetails/swbPriceNotation/swbAmount"/>
		</PBClientPriceNotationValue>
		<PBClientAdditionalPriceNotationType>
			<xsl:value-of select="$reportingData/swbPBClientTradeReportingDetails/swbAdditionalPriceNotation/swbUnit"/>
		</PBClientAdditionalPriceNotationType>
		<PBClientAdditionalPriceNotationValue>
			<xsl:value-of select="$reportingData/swbPBClientTradeReportingDetails/swbAdditionalPriceNotation/swbAmount"/>
		</PBClientAdditionalPriceNotationValue>
		<PBClientDFDataPresent>
			<xsl:choose>
				<xsl:when test="$reportingData/swbPBClientTradeReportingDetails/swbReportingRegimeInformation/swbJurisdiction='DoddFrank'">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</PBClientDFDataPresent>
		<PBClientDFRegulatorType>
			<xsl:value-of select="$reportingData/swbPBClientTradeReportingDetails/swbReportingRegimeInformation/swbSupervisoryBodyCategory"/>
		</PBClientDFRegulatorType>
		<PBClientRoute1Destination>
			<xsl:choose>
				<xsl:when test="$reportingData/swbPBClientTradeReportingDetails/swbReportingRegimeInformation/swbReportTo/swbRoute/swbDestination">
					<xsl:apply-templates select="$reportingData/swbPBClientTradeReportingDetails/swbReportingRegimeInformation/swbReportTo/swbRoute/swbDestination"/>
				</xsl:when>
			</xsl:choose>
		</PBClientRoute1Destination>
		<PBClientRoute1Intermediary>
			<xsl:choose>
				<xsl:when test="$reportingData/swbPBClientTradeReportingDetails/swbReportingRegimeInformation/swReportTo/swbRoute/swbIntermediary">
					<xsl:apply-templates select="$reportingData/swbPBClientTradeReportingDetails/swbReportingRegimeInformation/swbReportTo/swRoute/swbIntermediary"/>
				</xsl:when>
			</xsl:choose>
		</PBClientRoute1Intermediary>		
		<PBClientUSINamespace>
			<xsl:value-of select="$reportingData/swbPBClientTradeReportingDetails/swbReportingRegimeInformation/swbUniqueTransactionId/swbIssuer"/>
		</PBClientUSINamespace>
		<PBClientIntentToBlankUSINamespace/>
		<PBClientUSINamespacePrefix>
			<xsl:variable name="issuerPrefix" select="$reportingData/swbPBClientTradeReportingDetails/swbReportingRegimeInformation/swbUniqueTransactionId/swbIssuer/@issuerIdScheme"/>
			<!-- currently schema only allows up to 1 occurence. may be loosened depending on other jurisdictions -->
			<xsl:choose>
				<xsl:when test="string($issuerPrefix)='http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier'">CFTC</xsl:when>
			</xsl:choose>
		</PBClientUSINamespacePrefix>
		<PBClientUSI>
			<xsl:value-of select="$reportingData/swbPBClientTradeReportingDetails/swbReportingRegimeInformation/swbUniqueTransactionId/swbTradeId"/>
		</PBClientUSI>
		<PBClientIntentToBlankUSI/>
		<PBClientObligatoryReporting>
			<xsl:value-of select="$reportingData/swbPBClientTradeReportingDetails/swbReportingRegimeInformation/swbObligatoryReporting"/>
		</PBClientObligatoryReporting>
		<PBClientSecondaryAssetClass>
			<xsl:value-of select="$reportingData/swbPBClientTradeReportingDetails/swbReportableProduct/swbSecondaryAssetClass"/>
		</PBClientSecondaryAssetClass>
        <PBClientReportingCounterparty>
			<xsl:choose>
				<xsl:when test="$reportingData/swbPBClientTradeReportingDetails/productType='Offline Trade Credit'">
					<xsl:choose>
						<xsl:when test="$reportingData/swbPBClientTradeReportingDetails/swbReportingRegimeInformation/swbReportingCounterpartyReference/@href = $reportingData/swbPBClientTradeReportingDetails/partyRoles/transferor">partyA</xsl:when>              
                        <xsl:when test="$reportingData/swbPBClientTradeReportingDetails/swbReportingRegimeInformation/swbReportingCounterpartyReference/@href = $reportingData/swbPBClientTradeReportingDetails/partyRoles/remainingParty">partyB</xsl:when>
                    </xsl:choose>
                </xsl:when>   
                <xsl:otherwise>
                    <xsl:variable name="rcpHref">
	                <xsl:choose>
                            <xsl:when test="/SWBML/@version = '3-0' or /SWBML/@version = '3-1'">
                                <xsl:value-of select="substring-after($reportingData/swbPBClientTradeReportingDetails/swbReportingRegimeInformation/swbReportingCounterpartyReference/@href,'#')"/>
                            </xsl:when>
                            <xsl:otherwise>
                                <xsl:value-of select="string($reportingData/swbPBClientTradeReportingDetails/swbReportingRegimeInformation/swbReportingCounterpartyReference/@href)"/>
                            </xsl:otherwise>
                        </xsl:choose>
                    </xsl:variable>
                    <xsl:choose>
                        <xsl:when test="$rcpHref = ''"></xsl:when>                        
                        <xsl:otherwise><xsl:value-of select="$rcpHref"/></xsl:otherwise>
                    </xsl:choose>
                </xsl:otherwise>
            </xsl:choose>
        </PBClientReportingCounterparty>
		<PBClientDFClearingMandatory>
			<xsl:value-of select="$reportingData/swbPBClientTradeReportingDetails/swbReportingRegimeInformation/swbMandatoryClearingIndicator"/>
		</PBClientDFClearingMandatory>
		<PBClientDFLargeSizeTrade>
			<xsl:value-of select="$reportingData/swbPBClientTradeReportingDetails/swbReportingRegimeInformation/swbLargeSizeTrade"/>
		</PBClientDFLargeSizeTrade>
		<PBClientBrokerBlockUSINamespace>
			<xsl:value-of select="$brokerPBPrivateData/swbPartyReportingRegimeInformation/swbRelatedTradeId[swbRelationshipType='BlockUSI']/swbIssuer"/>
		</PBClientBrokerBlockUSINamespace>
		<PBClientBrokerIntentToBlankBlockUSINamespace/>
		<PBClientBrokerBlockUSI>
			<xsl:value-of select="$brokerPBPrivateData/swbPartyReportingRegimeInformation/swbRelatedTradeId[swbRelationshipType='BlockUSI']/swbTradeId"/>
		</PBClientBrokerBlockUSI>
		<PBClientBrokerIntentToBlankBlockUSI/>
		<PBClientBrokerClearingException/>
		<PBClientBrokerCollateralized>
			<xsl:value-of select="$brokerPBPrivateData/swbPartyTradeInformation/swbCollateralizationType"/>
		</PBClientBrokerCollateralized>
		<PBClientBrokerConfirmationTime>
			<xsl:value-of select="$brokerPBPrivateData/swbPartyTradeInformation/swbTimestamps/swbConfirmed"/>
		</PBClientBrokerConfirmationTime>
		<PBClientBrokerEmbeddedOption/>
		<PBClientBrokerExecutionTime>
			<xsl:value-of select="$brokerPBPrivateData/swbPartyTradeInformation/swbExecutionDateTime"/>
		</PBClientBrokerExecutionTime>
		<PBClientBrokerExecutionVenue>
			<xsl:value-of select="$brokerPBPrivateData/swbPartyTradeInformation/swbExecutionVenueType"/>
		</PBClientBrokerExecutionVenue>
		<PBClientBrokerGTRBulkProcessingID>
			<xsl:value-of select="$brokerPBPrivateData/swbPartyReportingRegimeInformation/swbEventId/swbBulkProcessingEventId"/>
		</PBClientBrokerGTRBulkProcessingID>
		<PBClientBrokerNonStandardFlag>
			<xsl:value-of select="$brokerPBPrivateData/swbPartyTradeInformation/swbNonStandardTerms"/>
		</PBClientBrokerNonStandardFlag>
		<PBClientBrokerOffPlatformConfirmationType>
			<xsl:value-of select="$brokerPBPrivateData/swbPartyTradeInformation/swbConfirmationMethod"/>
		</PBClientBrokerOffPlatformConfirmationType>
		<PBClientBrokerOffPlatformVerificationType>
			<xsl:value-of select="$brokerPBPrivateData/swbPartyTradeInformation/swbVerificationMethod"/>
		</PBClientBrokerOffPlatformVerificationType>
		<PBClientBrokerPrimaryAssetClass/>
		<PBClientBrokerPriorUSINamespace>
			<xsl:value-of select="$brokerPBPrivateData/swbPartyReportingRegimeInformation/swbRelatedTradeId[swbRelationshipType='PriorUSI']/swbIssuer"/>
		</PBClientBrokerPriorUSINamespace>
		<PBClientBrokerIntentToBlankPriorUSINamespace/>
		<PBClientBrokerPriorUSI>
			<xsl:value-of select="$brokerPBPrivateData/swbPartyReportingRegimeInformation/swbRelatedTradeId[swbRelationshipType='PriorUSI']/swbTradeId"/>
		</PBClientBrokerPriorUSI>
		<PBClientBrokerIntentToBlankPriorUSI/>
		<PBClientBrokerProductIDType/>
		<PBClientBrokerProductIDValue/>
		<PBClientBrokerReportPET>
			<xsl:value-of select="$brokerPBPrivateData/swbPartyReportingRegimeInformation/swbReportingSpecification[swbReportingPurpose='PET']/swbReportingInstruction"/>
		</PBClientBrokerReportPET>
		<PBClientBrokerReportCONF>
			<xsl:value-of select="$brokerPBPrivateData/swbPartyReportingRegimeInformation/swbReportingSpecification[swbReportingPurpose='CONF']/swbReportingInstruction"/>
		</PBClientBrokerReportCONF>
		<PBBlockUSINamespace>
			<xsl:value-of select="$pbPrivateData/swbPartyReportingRegimeInformation/swbRelatedTradeId[swbRelationshipType='BlockUSI']/swbIssuer"/>
		</PBBlockUSINamespace>
		<PBIntentToBlankBlockUSINamespace/>
		<PBBlockUSI>
			<xsl:value-of select="$pbPrivateData/swbPartyReportingRegimeInformation/swbRelatedTradeId[swbRelationshipType='BlockUSI']/swbTradeId"/>
		</PBBlockUSI>
		<PBIntentToBlankBlockUSI/>
		<PBClearingException/>
		<PBCollateralized>
			<xsl:value-of select="$pbPrivateData/swbPartyTradeInformation/swbCollateralizationType"/>
		</PBCollateralized>
		<PBConfirmationTime>
			<xsl:value-of select="$pbPrivateData/swbPartyTradeInformation/swbTimestamps/swbConfirmed"/>
		</PBConfirmationTime>
		<PBEmbeddedOption/>
		<PBExecutionTime>
			<xsl:value-of select="$pbPrivateData/swbPartyTradeInformation/swbExecutionDateTime"/>
		</PBExecutionTime>
		<PBExecutionVenue>
			<xsl:value-of select="$pbPrivateData/swbPartyTradeInformation/swbExecutionVenueType"/>
		</PBExecutionVenue>
		<PBGTRBulkProcessingID>
			<xsl:value-of select="$pbPrivateData/swbPartyReportingRegimeInformation/swbEventId/swbBulkProcessingEventId"/>
		</PBGTRBulkProcessingID>
		<PBNonStandardFlag>
			<xsl:value-of select="$pbPrivateData/swbPartyTradeInformation/swbNonStandardTerms"/>
		</PBNonStandardFlag>
		<PBOffPlatformConfirmationType>
			<xsl:value-of select="$pbPrivateData/swbPartyTradeInformation/swbConfirmationMethod"/>
		</PBOffPlatformConfirmationType>
		<PBOffPlatformVerificationType>
			<xsl:value-of select="$pbPrivateData/swbPartyTradeInformation/swbVerificationMethod"/>
		</PBOffPlatformVerificationType>
		<PBPrimaryAssetClass/>
		<PBPriorUSINamespace>
			<xsl:value-of select="$pbPrivateData/swbPartyReportingRegimeInformation/swbRelatedTradeId[swbRelationshipType='PriorUSI']/swbIssuer"/>
		</PBPriorUSINamespace>
		<PBIntentToBlankPriorUSINamespace/>
		<PBPriorUSI>
			<xsl:value-of select="$pbPrivateData/swbPartyReportingRegimeInformation/swbRelatedTradeId[swbRelationshipType='PriorUSI']/swbTradeId"/>
		</PBPriorUSI>
		<PBIntentToBlankPriorUSI/>
		<PBProductIDType/>
		<PBProductIDValue/>
		<ClientBlockUSINamespace>
			<xsl:value-of select="$clientPrivateData/swbPartyReportingRegimeInformation/swbRelatedTradeId[swbRelationshipType='BlockUSI']/swbIssuer"/>
		</ClientBlockUSINamespace>
		<ClientIntentToBlankBlockUSINamespace/>
		<ClientBlockUSI>
			<xsl:value-of select="$clientPrivateData/swbPartyReportingRegimeInformation/swbRelatedTradeId[swbRelationshipType='BlockUSI']/swbTradeId"/>
		</ClientBlockUSI>
		<ClientIntentToBlankBlockUSI/>
		<ClientClearingException/>
		<ClientCollateralized>
			<xsl:value-of select="$clientPrivateData/swbPartyTradeInformation/swbCollateralizationType"/>
		</ClientCollateralized>
		<ClientConfirmationTime>
			<xsl:value-of select="$clientPrivateData/swbPartyTradeInformation/swbTimestamps/swbConfirmed"/>
		</ClientConfirmationTime>
		<ClientEmbeddedOption/>
		<ClientExecutionTime>
			<xsl:value-of select="$clientPrivateData/swbPartyTradeInformation/swbExecutionDateTime"/>
		</ClientExecutionTime>
		<ClientExecutionVenue>
			<xsl:value-of select="$clientPrivateData/swbPartyTradeInformation/swbExecutionVenueType"/>
		</ClientExecutionVenue>
		<ClientGTRBulkProcessingID>
			<xsl:value-of select="$clientPrivateData/swbPartyReportingRegimeInformation/swbEventId/swbBulkProcessingEventId"/>
		</ClientGTRBulkProcessingID>
		<ClientNonStandardFlag>
			<xsl:value-of select="$clientPrivateData/swbPartyTradeInformation/swbNonStandardTerms"/>
		</ClientNonStandardFlag>
		<ClientOffPlatformConfirmationType>
			<xsl:value-of select="$clientPrivateData/swbPartyTradeInformation/swbConfirmationMethod"/>
		</ClientOffPlatformConfirmationType>
		<ClientOffPlatformVerificationType>
			<xsl:value-of select="$clientPrivateData/swbPartyTradeInformation/swbVerificationMethod"/>
		</ClientOffPlatformVerificationType>
		<ClientPrimaryAssetClass/>
		<ClientPriorUSINamespace>
			<xsl:value-of select="$clientPrivateData/swbPartyReportingRegimeInformation/swbRelatedTradeId[swbRelationshipType='PriorUSI']/swbIssuer"/>
		</ClientPriorUSINamespace>
		<ClientIntentToBlankPriorUSINamespace/>
		<ClientPriorUSI>
			<xsl:value-of select="$clientPrivateData/swbPartyReportingRegimeInformation/swbRelatedTradeId[swbRelationshipType='PriorUSI']/swbTradeId"/>
		</ClientPriorUSI>
		<ClientIntentToBlankPriorUSI/>
		<ClientProductIDType/>
		<ClientProductIDValue/>
	</xsl:template>
	<xsl:template name="swbDestination">
		<xsl:value-of select="swbDestination"/>
	</xsl:template>
	<xsl:template name="swbIntermediary">
		<xsl:value-of select="swbIntermediary"/>
	</xsl:template>
</xsl:stylesheet>
