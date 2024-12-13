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
		
		<xsl:variable name="dfJurisdiction">
			<xsl:text>DoddFrank</xsl:text>			
		</xsl:variable>    
    
		<xsl:variable name="jfsaJurisdiction">
			<xsl:text>JFSA</xsl:text>			
		</xsl:variable>  
    
		<xsl:variable name="esmaJurisdiction">
			<xsl:text>ESMA</xsl:text>			
		</xsl:variable>   	

        <xsl:variable name="hkmaJurisdiction">
            <xsl:text>HKMA</xsl:text>
        </xsl:variable>     

		<!-- Multi-Lateral  regulatory reporting information-->	
        <xsl:variable name="dfReportingRegimeInfo" select="$reportingData/swbReportingRegimeInformation[swbJurisdiction=$dfJurisdiction]"/>                
        <xsl:variable name="jfsaReportingRegimeInfo" select="$reportingData/swbReportingRegimeInformation[swbJurisdiction=$jfsaJurisdiction]"/>
        <xsl:variable name="esmaReportingRegimeInfo" select="$reportingData/swbReportingRegimeInformation[swbJurisdiction=$esmaJurisdiction]"/>  
        <xsl:variable name="hkmaReportingRegimeInfo" select="$reportingData/swbReportingRegimeInformation[swbJurisdiction=$hkmaJurisdiction]"/>
		<!-- This block contains the details of prime broker regulatory reporting details, for prime broker vs client trade -->	
		<xsl:variable name="jfsaPBReportingRegimeInfo" select="$reportingData/swbPBClientTradeReportingDetails/swbReportingRegimeInformation[swbJurisdiction=$jfsaJurisdiction]"/>       
		<xsl:variable name="esmaPBReportingRegimeInfo" select="$reportingData/swbPBClientTradeReportingDetails/swbReportingRegimeInformation[swbJurisdiction=$esmaJurisdiction]"/> 		
        <xsl:variable name="hkmaPBReportingRegimeInfo" select="$reportingData/swbPBClientTradeReportingDetails/swbReportingRegimeInformation[swbJurisdiction=$hkmaJurisdiction]"/>
		<!-- Unilateral information -->
		<xsl:variable name="swbPrivateData" select="$reportingData/swbPrivateData"/>
        <xsl:variable name="swbDFReporting" select="$swbPrivateData/swbDFReporting"/>      

		<!-- Broker's side regulatory reporting information, please note depending on workflow, broker regulatory reporting unilaterl information would be copied
		to both parties unilateral regulatory reporting fields-->	        
		<xsl:variable name="jfsaBrokerPrivateReportingRegimeInfo" select="$brokerPrivateData/swbPartyReportingRegimeInformation[swbJurisdiction=$jfsaJurisdiction]"/>        
		<xsl:variable name="esmaBrokerPrivateReportingRegimeInfo" select="$brokerPrivateData/swbPartyReportingRegimeInformation[swbJurisdiction=$esmaJurisdiction]"/>
        <xsl:variable name="hkmaBrokerPrivateReportingRegimeInfo" select="$brokerPrivateData/swbPartyReportingRegimeInformation[swbJurisdiction=$hkmaJurisdiction]"/>
		<!-- PartyA's regulatory reporting information-->	        		
		<xsl:variable name="jfsaPartyAPrivateReportingRegimeInfo" select="$partyAPrivateData/swbPartyReportingRegimeInformation[swbJurisdiction=$jfsaJurisdiction]"/>        
		<xsl:variable name="esmaPartyAPrivateReportingRegimeInfo" select="$partyAPrivateData/swbPartyReportingRegimeInformation[swbJurisdiction=$esmaJurisdiction]"/>        
        <xsl:variable name="hkmaPartyAPrivateReportingRegimeInfo" select="$partyAPrivateData/swbPartyReportingRegimeInformation[swbJurisdiction=$hkmaJurisdiction]"/>
		<!-- PartyB's regulatory reporting information-->	        		
		<xsl:variable name="jfsaPartyBPrivateReportingRegimeInfo" select="$partyBPrivateData/swbPartyReportingRegimeInformation[swbJurisdiction=$jfsaJurisdiction]"/>        
		<xsl:variable name="esmaPartyBPrivateReportingRegimeInfo" select="$partyBPrivateData/swbPartyReportingRegimeInformation[swbJurisdiction=$esmaJurisdiction]"/>
        <xsl:variable name="hkmaPartyBPrivateReportingRegimeInfo" select="$partyBPrivateData/swbPartyReportingRegimeInformation[swbJurisdiction=$hkmaJurisdiction]"/>
		<!-- This block contains the details of broker's unilateral regulatory reporting details, for prime broker vs client trade -->	        		
		<xsl:variable name="jfsaPBBrokerPrivateReportingRegimeInfo" select="$brokerPrivateData/swbPBClientTradePrivateReportingDetails/swbPartyReportingRegimeInformation[swbJurisdiction=$jfsaJurisdiction]"/>        		
		<xsl:variable name="esmaPBBrokerPrivateReportingRegimeInfo" select="$brokerPrivateData/swbPBClientTradePrivateReportingDetails/swbPartyReportingRegimeInformation[swbJurisdiction=$esmaJurisdiction]"/>      			
        <xsl:variable name="hkmaPBBrokerPrivateReportingRegimeInfo" select="$brokerPrivateData/swbPBClientTradePrivateReportingDetails/swbPartyReportingRegimeInformation[swbJurisdiction=$hkmaJurisdiction]"/>
		<!-- This block contains the details of prime broker's unilateral regulatory reporting details, for prime broker vs client trade -->	        		
		<xsl:variable name="jfsaPbPrivateReportingRegimeInfo" select="$pbPrivateData/swbPartyReportingRegimeInformation[swbJurisdiction=$jfsaJurisdiction]"/>        		
		<xsl:variable name="esmaPbPrivateReportingRegimeInfo" select="$pbPrivateData/swbPartyReportingRegimeInformation[swbJurisdiction=$esmaJurisdiction]"/>
        <xsl:variable name="hkmaPbPrivateReportingRegimeInfo" select="$pbPrivateData/swbPartyReportingRegimeInformation[swbJurisdiction=$hkmaJurisdiction]"/>
		<!-- This block contains the details of client's unilateral regulatory reporting details, for prime broker vs client trade -->	        		        		
		<xsl:variable name="jfsaClientPrivateReportingRegimeInfo" select="$clientPrivateData/swbPartyReportingRegimeInformation[swbJurisdiction=$jfsaJurisdiction]"/>        
		<xsl:variable name="esmaClientPrivateReportingRegimeInfo" select="$clientPrivateData/swbPartyReportingRegimeInformation[swbJurisdiction=$esmaJurisdiction]"/>  
        <xsl:variable name="hkmaClientPrivateReportingRegimeInfo" select="$clientPrivateData/swbPartyReportingRegimeInformation[swbJurisdiction=$hkmaJurisdiction]"/>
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
			<xsl:value-of select="$dfReportingRegimeInfo/swbSupervisoryBodyCategory"/>
		</DFRegulatorType>
		<Route1Destination>
			<xsl:choose>
				<xsl:when test="$reportingData/swbReportingRegimeInformation/swbReportTo/swbRoute/swbDestination">
					<xsl:apply-templates select="$reportingData/swbReportingRegimeInformation/swbReportTo/swbRoute/swbDestination"/>
				</xsl:when>
			</xsl:choose>
		</Route1Destination>
		<Route1Intermediary>
			<xsl:choose>
				<xsl:when test="$dfReportingRegimeInfo/swbReportTo/swbRoute/swbIntermediary">
					<xsl:apply-templates select="$dfReportingRegimeInfo/swbReportTo/swbRoute/swbIntermediary"/>
				</xsl:when>
			</xsl:choose>
		</Route1Intermediary>
		<USINamespace>
			<xsl:value-of select="$dfReportingRegimeInfo/swbUniqueTransactionId/swbIssuer"/>
		</USINamespace>
		
		<IntentToBlankUSINamespace>			
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="usins" select="normalize-space($dfReportingRegimeInfo/swbUniqueTransactionId/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$dfReportingRegimeInfo/swbUniqueTransactionId/swbIssuer and $usins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>			
		</IntentToBlankUSINamespace>			
		
		<USINamespacePrefix>
			<xsl:variable name="issuerPrefix" select="$dfReportingRegimeInfo/swbUniqueTransactionId/swbIssuer/@issuerIdScheme"/>
			<!-- currently schema only allows up to 1 occurence. may be loosened depending on other jurisdictions -->
			<xsl:choose>
				<xsl:when test="string($issuerPrefix)='http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier'">CFTC</xsl:when>
			</xsl:choose>
		</USINamespacePrefix>
		<USI>
			<xsl:value-of select="$dfReportingRegimeInfo/swbUniqueTransactionId/swbTradeId"/>
		</USI>

		<IntentToBlankUSI>			
			<xsl:variable name="usi" select="normalize-space($dfReportingRegimeInfo/swbUniqueTransactionId/swbTradeId)"/>
			<xsl:choose>				
				<xsl:when test="$dfReportingRegimeInfo/swbUniqueTransactionId/swbTradeId and $usi ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</IntentToBlankUSI>

		<ObligatoryReporting>
			<xsl:value-of select="$dfReportingRegimeInfo/swbObligatoryReporting"/>
		</ObligatoryReporting>
		<SecondaryAssetClass>
			<xsl:value-of select="$reportingData/swbReportableProduct/swbSecondaryAssetClass"/>
		</SecondaryAssetClass>
        <ReportingCounterparty>
           <xsl:choose>
                <xsl:when test="$reportingData/productType='Offline Trade Credit'">
                    <xsl:choose>
                        <xsl:when test="$dfReportingRegimeInfo/swbReportingCounterpartyReference/@href = $reportingData/partyRoles/transferor">partyA</xsl:when>              
                        <xsl:when test="$dfReportingRegimeInfo/swbReportingCounterpartyReference/@href = $reportingData/partyRoles/remainingParty">partyB</xsl:when>
                    </xsl:choose>
                </xsl:when>   
                <xsl:otherwise>
                    <xsl:variable name="rcpHref">
	                <xsl:choose>
                            <xsl:when test="/SWBML/@version = '3-0' or /SWBML/@version = '3-1'">
                                <xsl:value-of select="substring-after($dfReportingRegimeInfo/swbReportingCounterpartyReference/@href,'#')"/>
                            </xsl:when>
                            <xsl:otherwise>
                                <xsl:value-of select="string($dfReportingRegimeInfo/swbReportingCounterpartyReference/@href)"/>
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
			<xsl:value-of select="$dfReportingRegimeInfo/swbMandatoryClearingIndicator"/>
		</DFClearingMandatory>
		<DFLargeSizeTrade>
			<xsl:value-of select="$brokerPrivateData/swbPartyReportingRegimeInformation[swbJurisdiction=$dfJurisdiction]/swbLargeSizeTrade"/>
		</DFLargeSizeTrade>
		<PartyADFLargeSizeTrade>
			<xsl:value-of select="$partyAPrivateData/swbPartyReportingRegimeInformation[swbJurisdiction=$dfJurisdiction]/swbLargeSizeTrade"/>
		</PartyADFLargeSizeTrade>	
		<PartyBDFLargeSizeTrade>
			<xsl:value-of select="$partyBPrivateData/swbPartyReportingRegimeInformation[swbJurisdiction=$dfJurisdiction]/swbLargeSizeTrade"/>
		</PartyBDFLargeSizeTrade>		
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
			<xsl:variable name="usins" select="normalize-space($dfReportingRegimeInfo/swbUniqueTransactionId/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$dfReportingRegimeInfo/swbUniqueTransactionId/swbIssuer and $usins ='' ">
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
			<xsl:variable name="usins" select="normalize-space($dfReportingRegimeInfo/swbUniqueTransactionId/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$dfReportingRegimeInfo/swbUniqueTransactionId/swbIssuer and $usins ='' ">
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
			<xsl:variable name="usins" select="normalize-space($dfReportingRegimeInfo/swbUniqueTransactionId/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$dfReportingRegimeInfo/swbUniqueTransactionId/swbIssuer and $usins ='' ">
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
			<xsl:variable name="usins" select="normalize-space($dfReportingRegimeInfo/swbUniqueTransactionId/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$dfReportingRegimeInfo/swbUniqueTransactionId/swbIssuer and $usins ='' ">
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
			<xsl:variable name="usins" select="normalize-space($dfReportingRegimeInfo/swbUniqueTransactionId/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$dfReportingRegimeInfo/swbUniqueTransactionId/swbIssuer and $usins ='' ">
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
			<xsl:variable name="usins" select="normalize-space($dfReportingRegimeInfo/swbUniqueTransactionId/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$dfReportingRegimeInfo/swbUniqueTransactionId/swbIssuer and $usins ='' ">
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
			<xsl:variable name="usins" select="normalize-space($dfReportingRegimeInfo/swbUniqueTransactionId/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$dfReportingRegimeInfo/swbUniqueTransactionId/swbIssuer and $usins ='' ">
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
			<xsl:variable name="usins" select="normalize-space($dfReportingRegimeInfo/swbUniqueTransactionId/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$dfReportingRegimeInfo/swbUniqueTransactionId/swbIssuer and $usins ='' ">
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
			<xsl:variable name="usins" select="normalize-space($dfReportingRegimeInfo/swbUniqueTransactionId/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$dfReportingRegimeInfo/swbUniqueTransactionId/swbIssuer and $usins ='' ">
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
			<xsl:variable name="usins" select="normalize-space($dfReportingRegimeInfo/swbUniqueTransactionId/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$dfReportingRegimeInfo/swbUniqueTransactionId/swbIssuer and $usins ='' ">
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
			<xsl:variable name="usins" select="normalize-space($dfReportingRegimeInfo/swbUniqueTransactionId/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$dfReportingRegimeInfo/swbUniqueTransactionId/swbIssuer and $usins ='' ">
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
			<xsl:variable name="usins" select="normalize-space($dfReportingRegimeInfo/swbUniqueTransactionId/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$dfReportingRegimeInfo/swbUniqueTransactionId/swbIssuer and $usins ='' ">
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
			<xsl:value-of select="$brokerPrivateData/swbPBClientTradePrivateReportingDetails/swbPartyReportingRegimeInformation[swbJurisdiction=$dfJurisdiction]/swbLargeSizeTrade"/>
		</PBClientDFLargeSizeTrade>
		<PartyAPBClientDFLargeSizeTrade>
			<xsl:value-of select="$partyAPrivateData/swbPBClientTradePrivateReportingDetails/swbPartyReportingRegimeInformation[swbJurisdiction=$dfJurisdiction]/swbLargeSizeTrade"/>
		</PartyAPBClientDFLargeSizeTrade>
		<PartyBPBClientDFLargeSizeTrade>
			<xsl:value-of select="$partyBPrivateData/swbPBClientTradePrivateReportingDetails/swbPartyReportingRegimeInformation[swbJurisdiction=$dfJurisdiction]/swbLargeSizeTrade"/>
		</PartyBPBClientDFLargeSizeTrade>				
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
		
		<JFSADataPresent>
			<xsl:choose>
				<xsl:when test="$reportingData/swbReportingRegimeInformation/swbJurisdiction='JFSA'">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>		
		</JFSADataPresent>		
		<JFSARegulatorType>
			<xsl:value-of select="$jfsaReportingRegimeInfo/swbSupervisoryBodyCategory"/>
		</JFSARegulatorType>
		<JFSARoute1Destination>
			<!-- Broker/SEF not allowed to add/override JFSA destination-->
		</JFSARoute1Destination>
		<JFSARoute1Intermediary>
			<!-- Broker/SEF not allowed to add/override JFSA Intermediary-->	
		</JFSARoute1Intermediary>				
		<JFSAUTINamespace>
			<xsl:value-of select="$jfsaReportingRegimeInfo/swbUniqueTransactionId/swbIssuer"/>
		</JFSAUTINamespace>		
		<JFSAIntentToBlankUTINamespace>			
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="utins" select="normalize-space($jfsaReportingRegimeInfo/swbUniqueTransactionId/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$jfsaReportingRegimeInfo/swbUniqueTransactionId/swbIssuer and $utins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>			
		</JFSAIntentToBlankUTINamespace>					
		<JFSAUTINamespacePrefix>
			<xsl:variable name="issuerPrefix" select="$jfsaReportingRegimeInfo/swbUniqueTransactionId/swbIssuer/@issuerIdScheme"/>
			<!-- currently schema only allows up to 1 occurence. may be loosened depending on other jurisdictions -->
			<xsl:choose>
				<xsl:when test="string($issuerPrefix)='http://www.fpml.org/coding-scheme/external/issuer-identifier'">UTI</xsl:when>
				<xsl:otherwise>UNKNOWN</xsl:otherwise>
			</xsl:choose>
		</JFSAUTINamespacePrefix>
		<JFSAUTI>
			<xsl:value-of select="$jfsaReportingRegimeInfo/swbUniqueTransactionId/swbTradeId"/>
		</JFSAUTI>
		<JFSAIntentToBlankUTI>			
			<xsl:variable name="uti" select="normalize-space($jfsaReportingRegimeInfo/swbUniqueTransactionId/swbTradeId)"/>
			<xsl:choose>				
				<xsl:when test="$jfsaReportingRegimeInfo/swbUniqueTransactionId/swbTradeId and $uti ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</JFSAIntentToBlankUTI>
		<JFSABlockUTINamespace>
			<xsl:value-of select="$jfsaBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer"/>
		</JFSABlockUTINamespace>
		<JFSAIntentToBlankBlockUTINamespace>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="utins" select="normalize-space($jfsaBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$jfsaBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer and $utins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</JFSAIntentToBlankBlockUTINamespace>
		<JFSABlockUTI>
			<xsl:value-of select="$jfsaBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId"/>
		</JFSABlockUTI>
		<JFSAIntentToBlankBlockUTI>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="uti" select="normalize-space($jfsaBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$jfsaBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId and $uti ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</JFSAIntentToBlankBlockUTI>
		<JFSAClearingException>
			<!-- Broker/SEF not allowed to add/override JFSA Clearing Exception -->
		</JFSAClearingException>		
		<JFSAPriorUTINamespace>
			<xsl:value-of select="$jfsaBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer"/>
		</JFSAPriorUTINamespace>
		<JFSAIntentToBlankPriorUTINamespace>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="utins" select="normalize-space($jfsaBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$jfsaBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer and $utins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</JFSAIntentToBlankPriorUTINamespace>
		<JFSAPriorUTI>
			<xsl:value-of select="$jfsaBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId"/>
		</JFSAPriorUTI>
		<JFSAIntentToBlankPriorUTI>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="uti" select="normalize-space($jfsaBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$jfsaBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId and $uti ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</JFSAIntentToBlankPriorUTI>		
		<JFSAPartyABlockUTINamespace>
			<xsl:value-of select="$jfsaPartyAPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer"/>
		</JFSAPartyABlockUTINamespace>
		<JFSAPartyAIntentToBlankBlockUTINamespace>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="utins" select="normalize-space($jfsaPartyAPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$jfsaPartyAPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer and $utins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</JFSAPartyAIntentToBlankBlockUTINamespace>
		<JFSAPartyABlockUTI>
			<xsl:value-of select="$jfsaPartyAPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId"/>
		</JFSAPartyABlockUTI>
		<JFSAPartyAIntentToBlankBlockUTI>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="uti" select="normalize-space($jfsaPartyAPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$jfsaPartyAPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId and $uti ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</JFSAPartyAIntentToBlankBlockUTI>
		<JFSAPartyAClearingException>
			<!-- Broker/SEF not allowed to add/override JFSA ClearingException -->
		</JFSAPartyAClearingException>	
		<JFSAPartyAPriorUTINamespace>
			<xsl:value-of select="$jfsaPartyAPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer"/>
		</JFSAPartyAPriorUTINamespace>
		<JFSAPartyAIntentToBlankPriorUTINamespace>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="utins" select="normalize-space($dfReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$jfsaPartyAPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer and $utins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</JFSAPartyAIntentToBlankPriorUTINamespace>
		<JFSAPartyAPriorUTI>
			<xsl:value-of select="$jfsaPartyAPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId"/>
		</JFSAPartyAPriorUTI>
		<JFSAPartyAIntentToBlankPriorUTI>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="uti" select="normalize-space($jfsaPartyAPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$jfsaPartyAPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId and $uti ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</JFSAPartyAIntentToBlankPriorUTI>		
		<JFSAPartyBBlockUTINamespace>
			<xsl:value-of select="$jfsaPartyBPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer"/>
		</JFSAPartyBBlockUTINamespace>
		<JFSAPartyBIntentToBlankBlockUTINamespace>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="utins" select="normalize-space($jfsaPartyBPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$jfsaPartyBPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer and $utins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</JFSAPartyBIntentToBlankBlockUTINamespace>
		<JFSAPartyBBlockUTI>
			<xsl:value-of select="$jfsaPartyBPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId"/>
		</JFSAPartyBBlockUTI>
		<JFSAPartyBIntentToBlankBlockUTI>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="uti" select="normalize-space($jfsaPartyBPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$jfsaPartyBPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId and $uti ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</JFSAPartyBIntentToBlankBlockUTI>
		<JFSAPartyBClearingException>
			<!-- Broker/SEF not allowed to add/override JFSA ClearingException -->
		</JFSAPartyBClearingException>
		<JFSAPartyBPriorUTINamespace>
			<xsl:value-of select="$jfsaPartyBPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer"/>
		</JFSAPartyBPriorUTINamespace>
		<JFSAPartyBIntentToBlankPriorUTINamespace>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="utins" select="normalize-space($jfsaPartyBPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$jfsaPartyBPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer and $utins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</JFSAPartyBIntentToBlankPriorUTINamespace>
		<JFSAPartyBPriorUTI>
			<xsl:value-of select="$jfsaPartyBPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId"/>
		</JFSAPartyBPriorUTI>
		<JFSAPartyBIntentToBlankPriorUTI>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="uti" select="normalize-space($jfsaPartyBPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$jfsaPartyBPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId and $uti ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</JFSAPartyBIntentToBlankPriorUTI>		
		<JFSAPBClientDataPresent>
			<xsl:choose>
				<xsl:when test="$jfsaPBReportingRegimeInfo/swbJurisdiction='JFSA'">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</JFSAPBClientDataPresent>
		<JFSAPBClientRegulatorType>
			<xsl:value-of select="$jfsaPBReportingRegimeInfo/swbSupervisoryBodyCategory"/>
		</JFSAPBClientRegulatorType>
		<JFSAPBClientRoute1Destination>
			<!-- Broker/SEF not allowed to add/override JFSA destination-->		
		</JFSAPBClientRoute1Destination>
		<JFSAPBClientRoute1Intermediary>
			<!-- Broker/SEF not allowed to add/override JFSA intermediary -->		
		</JFSAPBClientRoute1Intermediary>		
		<JFSAPBClientUTINamespace>
			<xsl:value-of select="$jfsaPBReportingRegimeInfo/swbUniqueTransactionId/swbIssuer"/>
		</JFSAPBClientUTINamespace>
		<JFSAPBClientIntentToBlankUTINamespace>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="utins" select="normalize-space($jfsaPBReportingRegimeInfo/swbUniqueTransactionId/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$jfsaPBReportingRegimeInfo/swbUniqueTransactionId/swbIssuer and $utins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>		
		</JFSAPBClientIntentToBlankUTINamespace>
		<JFSAPBClientUTINamespacePrefix>
			<xsl:variable name="issuerPrefix" select="$jfsaPBReportingRegimeInfo/swbUniqueTransactionId/swbIssuer/@issuerIdScheme"/>
			<!-- currently schema only allows up to 1 occurence. may be loosened depending on other jurisdictions -->
			<xsl:choose>
				<xsl:when test="string($issuerPrefix)='http://www.fpml.org/coding-scheme/external/issuer-identifier'">UTI</xsl:when>
			</xsl:choose>
		</JFSAPBClientUTINamespacePrefix>
		<JFSAPBClientUTI>
			<xsl:value-of select="$jfsaPBReportingRegimeInfo/swbUniqueTransactionId/swbTradeId"/>
		</JFSAPBClientUTI>
		<JFSAPBClientIntentToBlankUTI>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="uti" select="normalize-space($jfsaPBReportingRegimeInfo/swbUniqueTransactionId/swbTradeId)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$jfsaPBReportingRegimeInfo/swbUniqueTransactionId/swbTradeId and $uti ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>		
		</JFSAPBClientIntentToBlankUTI>			
		<JFSAPBClientBrokerBlockUTINamespace>
			<xsl:value-of select="$jfsaPBBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer"/>		
		</JFSAPBClientBrokerBlockUTINamespace>
		<JFSAPBClientBrokerIntentToBlankBlockUTINamespace>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="utins" select="normalize-space($jfsaPBBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$jfsaPBBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer and $utins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>				
		</JFSAPBClientBrokerIntentToBlankBlockUTINamespace>
		<JFSAPBClientBrokerBlockUTI>
			<xsl:value-of select="$jfsaPBBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId"/>
		</JFSAPBClientBrokerBlockUTI>
		<JFSAPBClientBrokerIntentToBlankBlockUTI>
			<xsl:variable name="uti" select="normalize-space($jfsaPBBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$jfsaPBBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId and $uti ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>					
		</JFSAPBClientBrokerIntentToBlankBlockUTI>	
		<JFSAPBClientBrokerPriorUTINamespace>
			<xsl:value-of select="$jfsaPBBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer"/>
		</JFSAPBClientBrokerPriorUTINamespace>
		<JFSAPBClientBrokerIntentToBlankPriorUTINamespace>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="utins" select="normalize-space($jfsaPBBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$jfsaPBBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer and $utins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>			
		</JFSAPBClientBrokerIntentToBlankPriorUTINamespace>
		<JFSAPBClientBrokerPriorUTI>
			<xsl:value-of select="$jfsaPBBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId"/>
		</JFSAPBClientBrokerPriorUTI>			
		<JFSAPBPriorUTINamespace>
			<xsl:value-of select="$jfsaPbPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer"/>
		</JFSAPBPriorUTINamespace>
		<JFSAPBIntentToBlankPriorUTINamespace>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="utins" select="normalize-space($jfsaPbPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$jfsaPbPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer and $utins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>			
		</JFSAPBIntentToBlankPriorUTINamespace>		
		<JFSAPBPriorUTI>
			<xsl:value-of select="$jfsaPbPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId"/>
		</JFSAPBPriorUTI>		
		<JFSAPBIntentToBlankPriorUTI>
			<xsl:variable name="uti" select="normalize-space($jfsaPbPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$jfsaPbPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId and $uti ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>			
		</JFSAPBIntentToBlankPriorUTI>	
		<JFSAClientBlockUTINamespace>
			<xsl:value-of select="$jfsaClientPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer"/>			
		</JFSAClientBlockUTINamespace>
		<JFSAClientIntentToBlankBlockUTINamespace>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="utins" select="normalize-space($jfsaClientPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$jfsaClientPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer and $utins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>		
		</JFSAClientIntentToBlankBlockUTINamespace>
		<JFSAClientBlockUTI>
			<xsl:value-of select="$jfsaClientPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId"/>
		</JFSAClientBlockUTI>
		<JFSAClientIntentToBlankBlockUTI>
		<xsl:variable name="uti" select="normalize-space($jfsaPbPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$jfsaClientPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId and $uti ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>			
		</JFSAClientIntentToBlankBlockUTI>		
		<JFSAClientPriorUTINamespace>
			<xsl:value-of select="$jfsaClientPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer"/>
		</JFSAClientPriorUTINamespace>
		<JFSAClientIntentToBlankPriorUTINamespace>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="utins" select="normalize-space($jfsaClientPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$jfsaClientPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer and $utins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>				
		</JFSAClientIntentToBlankPriorUTINamespace>
		<JFSAClientPriorUTI>
			<xsl:value-of select="$jfsaClientPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId"/>
		</JFSAClientPriorUTI>
		<JFSAClientIntentToBlankPriorUTI>
		<xsl:variable name="uti" select="normalize-space($jfsaClientPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$jfsaClientPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId and $uti ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>			
		</JFSAClientIntentToBlankPriorUTI>		
		
		
		<ESMADataPresent>
			<xsl:choose>
				<xsl:when test="$reportingData/swbReportingRegimeInformation/swbJurisdiction='ESMA'">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>		
		</ESMADataPresent>		
		<ESMARegulatorType>
			<xsl:value-of select="$esmaReportingRegimeInfo/swbSupervisoryBodyCategory"/>
		</ESMARegulatorType>
		<ESMARoute1Destination>
			<!-- Broker/SEF not allowed to add/override ESMA destination-->
		</ESMARoute1Destination>
		<ESMARoute1Intermediary>
			<!-- Broker/SEF not allowed to add/override ESMA Intermediary-->	
		</ESMARoute1Intermediary>				
		<ESMAUTINamespace>
			<xsl:value-of select="$esmaReportingRegimeInfo/swbUniqueTransactionId/swbIssuer"/>
		</ESMAUTINamespace>		
		<ESMAIntentToBlankUTINamespace>			
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="utins" select="normalize-space($esmaReportingRegimeInfo/swbUniqueTransactionId/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$esmaReportingRegimeInfo/swbUniqueTransactionId/swbIssuer and $utins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>			
		</ESMAIntentToBlankUTINamespace>					
		<ESMAUTINamespacePrefix>
			<xsl:variable name="issuerPrefix" select="$esmaReportingRegimeInfo/swbUniqueTransactionId/swbIssuer/@issuerIdScheme"/>
			<!-- currently schema only allows up to 1 occurence. may be loosened depending on other jurisdictions -->
			<xsl:choose>
				<xsl:when test="string($issuerPrefix)='http://www.fpml.org/coding-scheme/external/issuer-identifier'">UTI</xsl:when>
				<xsl:otherwise>UNKNOWN</xsl:otherwise>
			</xsl:choose>
		</ESMAUTINamespacePrefix>
		<ESMAUTI>
			<xsl:value-of select="$esmaReportingRegimeInfo/swbUniqueTransactionId/swbTradeId"/>
		</ESMAUTI>
		<ESMAIntentToBlankUTI>			
			<xsl:variable name="uti" select="normalize-space($esmaReportingRegimeInfo/swbUniqueTransactionId/swbTradeId)"/>
			<xsl:choose>				
				<xsl:when test="$esmaReportingRegimeInfo/swbUniqueTransactionId/swbTradeId and $uti ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</ESMAIntentToBlankUTI>
		<ESMABlockUTINamespace>
			<xsl:value-of select="$esmaBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer"/>
		</ESMABlockUTINamespace>
		<ESMAIntentToBlankBlockUTINamespace>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="utins" select="normalize-space($esmaBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$esmaBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer and $utins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</ESMAIntentToBlankBlockUTINamespace>
		<ESMABlockUTI>
			<xsl:value-of select="$esmaBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId"/>
		</ESMABlockUTI>
		<ESMAIntentToBlankBlockUTI>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="uti" select="normalize-space($esmaBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$esmaBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId and $uti ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</ESMAIntentToBlankBlockUTI>
		<ESMAClearingException>
			<!-- Broker/SEF not allowed to add/override ESMA Clearing Exception -->
		</ESMAClearingException>		
		<ESMAPriorUTINamespace>
			<xsl:value-of select="$esmaBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer"/>
		</ESMAPriorUTINamespace>
		<ESMAIntentToBlankPriorUTINamespace>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="utins" select="normalize-space($esmaBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$esmaBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer and $utins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</ESMAIntentToBlankPriorUTINamespace>
		<ESMAPriorUTI>
			<xsl:value-of select="$esmaBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId"/>
		</ESMAPriorUTI>
		<ESMAIntentToBlankPriorUTI>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="uti" select="normalize-space($esmaBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$esmaBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId and $uti ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</ESMAIntentToBlankPriorUTI>		
		<ESMAPartyABlockUTINamespace>
			<xsl:value-of select="$esmaPartyAPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer"/>
		</ESMAPartyABlockUTINamespace>
		<ESMAPartyAIntentToBlankBlockUTINamespace>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="utins" select="normalize-space($esmaPartyAPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$esmaPartyAPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer and $utins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</ESMAPartyAIntentToBlankBlockUTINamespace>
		<ESMAPartyABlockUTI>
			<xsl:value-of select="$esmaPartyAPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId"/>
		</ESMAPartyABlockUTI>
		<ESMAPartyAIntentToBlankBlockUTI>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="uti" select="normalize-space($esmaPartyAPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$esmaPartyAPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId and $uti ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</ESMAPartyAIntentToBlankBlockUTI>
		<ESMAPartyAClearingException>
			<!-- Broker/SEF not allowed to add/override ESMA ClearingException -->
		</ESMAPartyAClearingException>	
		<ESMAPartyAPriorUTINamespace>
			<xsl:value-of select="$esmaPartyAPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer"/>
		</ESMAPartyAPriorUTINamespace>
		<ESMAPartyAIntentToBlankPriorUTINamespace>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="utins" select="normalize-space($dfReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$esmaPartyAPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer and $utins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</ESMAPartyAIntentToBlankPriorUTINamespace>
		<ESMAPartyAPriorUTI>
			<xsl:value-of select="$esmaPartyAPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId"/>
		</ESMAPartyAPriorUTI>
		<ESMAPartyAIntentToBlankPriorUTI>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="uti" select="normalize-space($esmaPartyAPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$esmaPartyAPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId and $uti ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</ESMAPartyAIntentToBlankPriorUTI>		
		<ESMAPartyBBlockUTINamespace>
			<xsl:value-of select="$esmaPartyBPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer"/>
		</ESMAPartyBBlockUTINamespace>
		<ESMAPartyBIntentToBlankBlockUTINamespace>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="utins" select="normalize-space($esmaPartyBPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$esmaPartyBPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer and $utins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</ESMAPartyBIntentToBlankBlockUTINamespace>
		<ESMAPartyBBlockUTI>
			<xsl:value-of select="$esmaPartyBPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId"/>
		</ESMAPartyBBlockUTI>
		<ESMAPartyBIntentToBlankBlockUTI>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="uti" select="normalize-space($esmaPartyBPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$esmaPartyBPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId and $uti ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</ESMAPartyBIntentToBlankBlockUTI>
		<ESMAPartyBClearingException>
			<!-- Broker/SEF not allowed to add/override ESMA ClearingException -->
		</ESMAPartyBClearingException>
		<ESMAPartyBPriorUTINamespace>
			<xsl:value-of select="$esmaPartyBPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer"/>
		</ESMAPartyBPriorUTINamespace>
		<ESMAPartyBIntentToBlankPriorUTINamespace>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="utins" select="normalize-space($esmaPartyBPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$esmaPartyBPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer and $utins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</ESMAPartyBIntentToBlankPriorUTINamespace>
		<ESMAPartyBPriorUTI>
			<xsl:value-of select="$esmaPartyBPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId"/>
		</ESMAPartyBPriorUTI>
		<ESMAPartyBIntentToBlankPriorUTI>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="uti" select="normalize-space($esmaPartyBPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$esmaPartyBPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId and $uti ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</ESMAPartyBIntentToBlankPriorUTI>		
		<ESMAPBClientDataPresent>
			<xsl:choose>
				<xsl:when test="$esmaPBReportingRegimeInfo/swbJurisdiction='ESMA'">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</ESMAPBClientDataPresent>
		<ESMAPBClientRegulatorType>
			<xsl:value-of select="$esmaPBReportingRegimeInfo/swbSupervisoryBodyCategory"/>
		</ESMAPBClientRegulatorType>
		<ESMAPBClientRoute1Destination>
			<!-- Broker/SEF not allowed to add/override ESMA destination-->		
		</ESMAPBClientRoute1Destination>
		<ESMAPBClientRoute1Intermediary>
			<!-- Broker/SEF not allowed to add/override ESMA intermediary -->		
		</ESMAPBClientRoute1Intermediary>		
		<ESMAPBClientUTINamespace>
			<xsl:value-of select="$esmaPBReportingRegimeInfo/swbUniqueTransactionId/swbIssuer"/>
		</ESMAPBClientUTINamespace>
		<ESMAPBClientIntentToBlankUTINamespace>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="utins" select="normalize-space($esmaPBReportingRegimeInfo/swbUniqueTransactionId/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$esmaPBReportingRegimeInfo/swbUniqueTransactionId/swbIssuer and $utins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>		
		</ESMAPBClientIntentToBlankUTINamespace>
		<ESMAPBClientUTINamespacePrefix>
			<xsl:variable name="issuerPrefix" select="$esmaPBReportingRegimeInfo/swbUniqueTransactionId/swbIssuer/@issuerIdScheme"/>
			<!-- currently schema only allows up to 1 occurence. may be loosened depending on other jurisdictions -->
			<xsl:choose>
				<xsl:when test="string($issuerPrefix)='http://www.fpml.org/coding-scheme/external/issuer-identifier'">UTI</xsl:when>
			</xsl:choose>
		</ESMAPBClientUTINamespacePrefix>
		<ESMAPBClientUTI>
			<xsl:value-of select="$esmaPBReportingRegimeInfo/swbUniqueTransactionId/swbTradeId"/>
		</ESMAPBClientUTI>
		<ESMAPBClientIntentToBlankUTI>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="uti" select="normalize-space($esmaPBReportingRegimeInfo/swbUniqueTransactionId/swbTradeId)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$esmaPBReportingRegimeInfo/swbUniqueTransactionId/swbTradeId and $uti ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>		
		</ESMAPBClientIntentToBlankUTI>			
		<ESMAPBClientBrokerBlockUTINamespace>
			<xsl:value-of select="$esmaPBBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer"/>		
		</ESMAPBClientBrokerBlockUTINamespace>
		<ESMAPBClientBrokerIntentToBlankBlockUTINamespace>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="utins" select="normalize-space($esmaPBBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$esmaPBBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer and $utins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>				
		</ESMAPBClientBrokerIntentToBlankBlockUTINamespace>
		<ESMAPBClientBrokerBlockUTI>
			<xsl:value-of select="$esmaPBBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId"/>
		</ESMAPBClientBrokerBlockUTI>
		<ESMAPBClientBrokerIntentToBlankBlockUTI>
			<xsl:variable name="uti" select="normalize-space($esmaPBBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$esmaPBBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId and $uti ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>					
		</ESMAPBClientBrokerIntentToBlankBlockUTI>	
		<ESMAPBClientBrokerPriorUTINamespace>
			<xsl:value-of select="$esmaPBBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer"/>
		</ESMAPBClientBrokerPriorUTINamespace>
		<ESMAPBClientBrokerIntentToBlankPriorUTINamespace>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="utins" select="normalize-space($esmaPBBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$esmaPBBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer and $utins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>			
		</ESMAPBClientBrokerIntentToBlankPriorUTINamespace>
		<ESMAPBClientBrokerPriorUTI>
			<xsl:value-of select="$esmaPBBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId"/>
		</ESMAPBClientBrokerPriorUTI>			
		<ESMAPBPriorUTINamespace>
			<xsl:value-of select="$esmaPbPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer"/>
		</ESMAPBPriorUTINamespace>
		<ESMAPBIntentToBlankPriorUTINamespace>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="utins" select="normalize-space($esmaPbPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$esmaPbPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer and $utins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>			
		</ESMAPBIntentToBlankPriorUTINamespace>		
		<ESMAPBPriorUTI>
			<xsl:value-of select="$esmaPbPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId"/>
		</ESMAPBPriorUTI>		
		<ESMAPBIntentToBlankPriorUTI>
			<xsl:variable name="uti" select="normalize-space($esmaPbPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$esmaPbPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId and $uti ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>			
		</ESMAPBIntentToBlankPriorUTI>	
		<ESMAClientBlockUTINamespace>
			<xsl:value-of select="$esmaClientPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer"/>			
		</ESMAClientBlockUTINamespace>
		<ESMAClientIntentToBlankBlockUTINamespace>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="utins" select="normalize-space($esmaClientPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$esmaClientPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer and $utins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>		
		</ESMAClientIntentToBlankBlockUTINamespace>
		<ESMAClientBlockUTI>
			<xsl:value-of select="$esmaClientPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId"/>
		</ESMAClientBlockUTI>
		<ESMAClientIntentToBlankBlockUTI>
		<xsl:variable name="uti" select="normalize-space($esmaPbPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$esmaClientPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId and $uti ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>			
		</ESMAClientIntentToBlankBlockUTI>		
		<ESMAClientPriorUTINamespace>
			<xsl:value-of select="$esmaClientPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer"/>
		</ESMAClientPriorUTINamespace>
		<ESMAClientIntentToBlankPriorUTINamespace>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="utins" select="normalize-space($esmaClientPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$esmaClientPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer and $utins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>				
		</ESMAClientIntentToBlankPriorUTINamespace>
		<ESMAClientPriorUTI>
			<xsl:value-of select="$esmaClientPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId"/>
		</ESMAClientPriorUTI>
		<ESMAClientIntentToBlankPriorUTI>
		<xsl:variable name="uti" select="normalize-space($esmaClientPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$esmaClientPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId and $uti ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>			
		</ESMAClientIntentToBlankPriorUTI>		

        <HKMADataPresent>
            <xsl:choose>
                <xsl:when test="$reportingData/swbReportingRegimeInformation/swbJurisdiction='HKMA'">
                    <xsl:value-of select="'true'"/>
                </xsl:when>
                <xsl:otherwise>
                    <xsl:value-of select="'false'"/>
                </xsl:otherwise>
            </xsl:choose>
        </HKMADataPresent>
        <HKMARegulatorType>
            <xsl:value-of select="$hkmaReportingRegimeInfo/swbSupervisoryBodyCategory"/>
        </HKMARegulatorType>
        <HKMARoute1Destination>
            <!-- Broker/SEF not allowed to add/override HKMA destination-->
        </HKMARoute1Destination>
        <HKMARoute1Intermediary>
            <!-- Broker/SEF not allowed to add/override HKMA Intermediary-->
        </HKMARoute1Intermediary>
        <HKMAUTINamespace>
            <xsl:value-of select="$hkmaReportingRegimeInfo/swbUniqueTransactionId/swbIssuer"/>
        </HKMAUTINamespace>
        <HKMAIntentToBlankUTINamespace>
            <!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->
            <xsl:variable name="utins" select="normalize-space($hkmaReportingRegimeInfo/swbUniqueTransactionId/swbIssuer)"/>
            <xsl:choose>
                <!-- check node is present and normalized node is blank-->
                <xsl:when test="$hkmaReportingRegimeInfo/swbUniqueTransactionId/swbIssuer and $utins ='' ">
                    <xsl:value-of select="'true'"/>
                </xsl:when>
                <xsl:otherwise>
                    <xsl:value-of select="'false'"/>
                </xsl:otherwise>
            </xsl:choose>
        </HKMAIntentToBlankUTINamespace>
        <HKMAUTINamespacePrefix>
            <xsl:variable name="issuerPrefix" select="$hkmaReportingRegimeInfo/swbUniqueTransactionId/swbIssuer/@issuerIdScheme"/>
            <!-- currently schema only allows up to 1 occurence. may be loosened depending on other jurisdictions -->
            <xsl:choose>
                <xsl:when test="string($issuerPrefix)='http://www.fpml.org/coding-scheme/external/issuer-identifier'">UTI</xsl:when>
                <xsl:otherwise>UNKNOWN</xsl:otherwise>
            </xsl:choose>
        </HKMAUTINamespacePrefix>
        <HKMAUTI>
            <xsl:value-of select="$hkmaReportingRegimeInfo/swbUniqueTransactionId/swbTradeId"/>
        </HKMAUTI>
        <HKMAIntentToBlankUTI>
            <xsl:variable name="uti" select="normalize-space($hkmaReportingRegimeInfo/swbUniqueTransactionId/swbTradeId)"/>
            <xsl:choose>
                <xsl:when test="$hkmaReportingRegimeInfo/swbUniqueTransactionId/swbTradeId and $uti ='' ">
                    <xsl:value-of select="'true'"/>
                </xsl:when>
                <xsl:otherwise>
                    <xsl:value-of select="'false'"/>
                </xsl:otherwise>
            </xsl:choose>
        </HKMAIntentToBlankUTI>
        <HKMABlockUTINamespace>
            <xsl:value-of select="$hkmaBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer"/>
        </HKMABlockUTINamespace>
        <HKMAIntentToBlankBlockUTINamespace>
            <!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->
            <xsl:variable name="utins" select="normalize-space($hkmaBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer)"/>
            <xsl:choose>
                <!-- check node is present and normalized node is blank-->
                <xsl:when test="$hkmaBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer and $utins ='' ">
                    <xsl:value-of select="'true'"/>
                </xsl:when>
                <xsl:otherwise>
                    <xsl:value-of select="'false'"/>
                </xsl:otherwise>
            </xsl:choose>
        </HKMAIntentToBlankBlockUTINamespace>
        <HKMABlockUTI>
            <xsl:value-of select="$hkmaBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId"/>
        </HKMABlockUTI>
        <HKMAIntentToBlankBlockUTI>
            <!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->
            <xsl:variable name="uti" select="normalize-space($hkmaBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId)"/>
            <xsl:choose>
                <!-- check node is present and normalized node is blank-->
                <xsl:when test="$hkmaBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId and $uti ='' ">
                    <xsl:value-of select="'true'"/>
                </xsl:when>
                <xsl:otherwise>
                    <xsl:value-of select="'false'"/>
                </xsl:otherwise>
            </xsl:choose>
        </HKMAIntentToBlankBlockUTI>
        <HKMAClearingException>
            <!-- Broker/SEF not allowed to add/override HKMA Clearing Exception -->
        </HKMAClearingException>
        <HKMAPriorUTINamespace>
            <xsl:value-of select="$hkmaBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer"/>
        </HKMAPriorUTINamespace>
        <HKMAIntentToBlankPriorUTINamespace>
            <!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->
            <xsl:variable name="utins" select="normalize-space($hkmaBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer)"/>
            <xsl:choose>
                <!-- check node is present and normalized node is blank-->
                <xsl:when test="$hkmaBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer and $utins ='' ">
                    <xsl:value-of select="'true'"/>
                </xsl:when>
                <xsl:otherwise>
                    <xsl:value-of select="'false'"/>
                </xsl:otherwise>
            </xsl:choose>
        </HKMAIntentToBlankPriorUTINamespace>
        <HKMAPriorUTI>
            <xsl:value-of select="$hkmaBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId"/>
        </HKMAPriorUTI>
        <HKMAIntentToBlankPriorUTI>
            <!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->
            <xsl:variable name="uti" select="normalize-space($hkmaBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId)"/>
            <xsl:choose>
                <!-- check node is present and normalized node is blank-->
                <xsl:when test="$hkmaBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId and $uti ='' ">
                    <xsl:value-of select="'true'"/>
                </xsl:when>
                <xsl:otherwise>
                    <xsl:value-of select="'false'"/>
                </xsl:otherwise>
            </xsl:choose>
        </HKMAIntentToBlankPriorUTI>
        <HKMAPartyABlockUTINamespace>
            <xsl:value-of select="$hkmaPartyAPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer"/>
        </HKMAPartyABlockUTINamespace>
        <HKMAPartyAIntentToBlankBlockUTINamespace>
            <!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->
            <xsl:variable name="utins" select="normalize-space($hkmaPartyAPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer)"/>
            <xsl:choose>
                <!-- check node is present and normalized node is blank-->
                <xsl:when test="$hkmaPartyAPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer and $utins ='' ">
                    <xsl:value-of select="'true'"/>
                </xsl:when>
                <xsl:otherwise>
                    <xsl:value-of select="'false'"/>
                </xsl:otherwise>
            </xsl:choose>
        </HKMAPartyAIntentToBlankBlockUTINamespace>
        <HKMAPartyABlockUTI>
            <xsl:value-of select="$hkmaPartyAPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId"/>
        </HKMAPartyABlockUTI>
        <HKMAPartyAIntentToBlankBlockUTI>
            <!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->
            <xsl:variable name="uti" select="normalize-space($hkmaPartyAPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId)"/>
            <xsl:choose>
                <!-- check node is present and normalized node is blank-->
                <xsl:when test="$hkmaPartyAPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId and $uti ='' ">
                    <xsl:value-of select="'true'"/>
                </xsl:when>
                <xsl:otherwise>
                    <xsl:value-of select="'false'"/>
                </xsl:otherwise>
            </xsl:choose>
        </HKMAPartyAIntentToBlankBlockUTI>
        <HKMAPartyAClearingException>
            <!-- Broker/SEF not allowed to add/override HKMA ClearingException -->
        </HKMAPartyAClearingException>
        <HKMAPartyAPriorUTINamespace>
            <xsl:value-of select="$hkmaPartyAPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer"/>
        </HKMAPartyAPriorUTINamespace>
        <HKMAPartyAIntentToBlankPriorUTINamespace>
            <!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->
            <xsl:variable name="utins" select="normalize-space($dfReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer)"/>
            <xsl:choose>
                <!-- check node is present and normalized node is blank-->
                <xsl:when test="$hkmaPartyAPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer and $utins ='' ">
                    <xsl:value-of select="'true'"/>
                </xsl:when>
                <xsl:otherwise>
                    <xsl:value-of select="'false'"/>
                </xsl:otherwise>
            </xsl:choose>
        </HKMAPartyAIntentToBlankPriorUTINamespace>
        <HKMAPartyAPriorUTI>
            <xsl:value-of select="$hkmaPartyAPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId"/>
        </HKMAPartyAPriorUTI>
        <HKMAPartyAIntentToBlankPriorUTI>
            <!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->
            <xsl:variable name="uti" select="normalize-space($hkmaPartyAPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId)"/>
            <xsl:choose>
                <!-- check node is present and normalized node is blank-->
                <xsl:when test="$hkmaPartyAPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId and $uti ='' ">
                    <xsl:value-of select="'true'"/>
                </xsl:when>
                <xsl:otherwise>
                    <xsl:value-of select="'false'"/>
                </xsl:otherwise>
            </xsl:choose>
        </HKMAPartyAIntentToBlankPriorUTI>
        <HKMAPartyBBlockUTINamespace>
            <xsl:value-of select="$hkmaPartyBPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer"/>
        </HKMAPartyBBlockUTINamespace>
        <HKMAPartyBIntentToBlankBlockUTINamespace>
            <!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->
            <xsl:variable name="utins" select="normalize-space($hkmaPartyBPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer)"/>
            <xsl:choose>
                <!-- check node is present and normalized node is blank-->
                <xsl:when test="$hkmaPartyBPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer and $utins ='' ">
                    <xsl:value-of select="'true'"/>
                </xsl:when>
                <xsl:otherwise>
                    <xsl:value-of select="'false'"/>
                </xsl:otherwise>
            </xsl:choose>
        </HKMAPartyBIntentToBlankBlockUTINamespace>
        <HKMAPartyBBlockUTI>
            <xsl:value-of select="$hkmaPartyBPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId"/>
        </HKMAPartyBBlockUTI>
        <HKMAPartyBIntentToBlankBlockUTI>
            <!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->
            <xsl:variable name="uti" select="normalize-space($hkmaPartyBPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId)"/>
            <xsl:choose>
                <!-- check node is present and normalized node is blank-->
                <xsl:when test="$hkmaPartyBPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId and $uti ='' ">
                    <xsl:value-of select="'true'"/>
                </xsl:when>
                <xsl:otherwise>
                    <xsl:value-of select="'false'"/>
                </xsl:otherwise>
            </xsl:choose>
        </HKMAPartyBIntentToBlankBlockUTI>
        <HKMAPartyBClearingException>
            <!-- Broker/SEF not allowed to add/override HKMA ClearingException -->
        </HKMAPartyBClearingException>
        <HKMAPartyBPriorUTINamespace>
            <xsl:value-of select="$hkmaPartyBPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer"/>
        </HKMAPartyBPriorUTINamespace>
        <HKMAPartyBIntentToBlankPriorUTINamespace>
            <!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->
            <xsl:variable name="utins" select="normalize-space($hkmaPartyBPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer)"/>
            <xsl:choose>
                <!-- check node is present and normalized node is blank-->
                <xsl:when test="$hkmaPartyBPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer and $utins ='' ">
                    <xsl:value-of select="'true'"/>
                </xsl:when>
                <xsl:otherwise>
                    <xsl:value-of select="'false'"/>
                </xsl:otherwise>
            </xsl:choose>
        </HKMAPartyBIntentToBlankPriorUTINamespace>
        <HKMAPartyBPriorUTI>
            <xsl:value-of select="$hkmaPartyBPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId"/>
        </HKMAPartyBPriorUTI>
        <HKMAPartyBIntentToBlankPriorUTI>
            <!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->
            <xsl:variable name="uti" select="normalize-space($hkmaPartyBPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId)"/>
            <xsl:choose>
                <!-- check node is present and normalized node is blank-->
                <xsl:when test="$hkmaPartyBPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId and $uti ='' ">
                    <xsl:value-of select="'true'"/>
                </xsl:when>
                <xsl:otherwise>
                    <xsl:value-of select="'false'"/>
                </xsl:otherwise>
            </xsl:choose>
        </HKMAPartyBIntentToBlankPriorUTI>
        <HKMAPBClientDataPresent>
            <xsl:choose>
                <xsl:when test="$hkmaPBReportingRegimeInfo/swbJurisdiction='HKMA'">
                    <xsl:value-of select="'true'"/>
                </xsl:when>
                <xsl:otherwise>
                    <xsl:value-of select="'false'"/>
                </xsl:otherwise>
            </xsl:choose>
        </HKMAPBClientDataPresent>
        <HKMAPBClientRegulatorType>
            <xsl:value-of select="$hkmaPBReportingRegimeInfo/swbSupervisoryBodyCategory"/>
        </HKMAPBClientRegulatorType>
        <HKMAPBClientRoute1Destination>
            <!-- Broker/SEF not allowed to add/override HKMA destination-->
        </HKMAPBClientRoute1Destination>
        <HKMAPBClientRoute1Intermediary>
            <!-- Broker/SEF not allowed to add/override HKMA intermediary -->
        </HKMAPBClientRoute1Intermediary>
        <HKMAPBClientUTINamespace>
            <xsl:value-of select="$hkmaPBReportingRegimeInfo/swbUniqueTransactionId/swbIssuer"/>
        </HKMAPBClientUTINamespace>
        <HKMAPBClientIntentToBlankUTINamespace>
            <!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->
            <xsl:variable name="utins" select="normalize-space($hkmaPBReportingRegimeInfo/swbUniqueTransactionId/swbIssuer)"/>
            <xsl:choose>
                <!-- check node is present and normalized node is blank-->
                <xsl:when test="$hkmaPBReportingRegimeInfo/swbUniqueTransactionId/swbIssuer and $utins ='' ">
                    <xsl:value-of select="'true'"/>
                </xsl:when>
                <xsl:otherwise>
                    <xsl:value-of select="'false'"/>
                </xsl:otherwise>
            </xsl:choose>
        </HKMAPBClientIntentToBlankUTINamespace>
        <HKMAPBClientUTINamespacePrefix>
            <xsl:variable name="issuerPrefix" select="$hkmaPBReportingRegimeInfo/swbUniqueTransactionId/swbIssuer/@issuerIdScheme"/>
            <!-- currently schema only allows up to 1 occurence. may be loosened depending on other jurisdictions -->
            <xsl:choose>
                <xsl:when test="string($issuerPrefix)='http://www.fpml.org/coding-scheme/external/issuer-identifier'">UTI</xsl:when>
            </xsl:choose>
        </HKMAPBClientUTINamespacePrefix>
        <HKMAPBClientUTI>
            <xsl:value-of select="$hkmaPBReportingRegimeInfo/swbUniqueTransactionId/swbTradeId"/>
        </HKMAPBClientUTI>
        <HKMAPBClientIntentToBlankUTI>
            <!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->
            <xsl:variable name="uti" select="normalize-space($hkmaPBReportingRegimeInfo/swbUniqueTransactionId/swbTradeId)"/>
            <xsl:choose>
                <!-- check node is present and normalized node is blank-->
                <xsl:when test="$hkmaPBReportingRegimeInfo/swbUniqueTransactionId/swbTradeId and $uti ='' ">
                    <xsl:value-of select="'true'"/>
                </xsl:when>
                <xsl:otherwise>
                    <xsl:value-of select="'false'"/>
                </xsl:otherwise>
            </xsl:choose>
        </HKMAPBClientIntentToBlankUTI>
        <HKMAPBClientBrokerBlockUTINamespace>
            <xsl:value-of select="$hkmaPBBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer"/>
        </HKMAPBClientBrokerBlockUTINamespace>
        <HKMAPBClientBrokerIntentToBlankBlockUTINamespace>
            <!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->
            <xsl:variable name="utins" select="normalize-space($hkmaPBBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer)"/>
            <xsl:choose>
                <!-- check node is present and normalized node is blank-->
                <xsl:when test="$hkmaPBBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer and $utins ='' ">
                    <xsl:value-of select="'true'"/>
                </xsl:when>
                <xsl:otherwise>
                    <xsl:value-of select="'false'"/>
                </xsl:otherwise>
            </xsl:choose>
        </HKMAPBClientBrokerIntentToBlankBlockUTINamespace>
        <HKMAPBClientBrokerBlockUTI>
            <xsl:value-of select="$hkmaPBBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId"/>
        </HKMAPBClientBrokerBlockUTI>
        <HKMAPBClientBrokerIntentToBlankBlockUTI>
            <xsl:variable name="uti" select="normalize-space($hkmaPBBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId)"/>
            <xsl:choose>
                <!-- check node is present and normalized node is blank-->
                <xsl:when test="$hkmaPBBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId and $uti ='' ">
                    <xsl:value-of select="'true'"/>
                </xsl:when>
                <xsl:otherwise>
                    <xsl:value-of select="'false'"/>
                </xsl:otherwise>
            </xsl:choose>
        </HKMAPBClientBrokerIntentToBlankBlockUTI>
        <HKMAPBClientBrokerPriorUTINamespace>
            <xsl:value-of select="$hkmaPBBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer"/>
        </HKMAPBClientBrokerPriorUTINamespace>
        <HKMAPBClientBrokerIntentToBlankPriorUTINamespace>
            <!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->
            <xsl:variable name="utins" select="normalize-space($hkmaPBBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer)"/>
            <xsl:choose>
                <!-- check node is present and normalized node is blank-->
                <xsl:when test="$hkmaPBBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer and $utins ='' ">
                    <xsl:value-of select="'true'"/>
                </xsl:when>
                <xsl:otherwise>
                    <xsl:value-of select="'false'"/>
                </xsl:otherwise>
            </xsl:choose>
        </HKMAPBClientBrokerIntentToBlankPriorUTINamespace>
        <HKMAPBClientBrokerPriorUTI>
            <xsl:value-of select="$hkmaPBBrokerPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId"/>
        </HKMAPBClientBrokerPriorUTI>
        <HKMAPBPriorUTINamespace>
            <xsl:value-of select="$hkmaPbPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer"/>
        </HKMAPBPriorUTINamespace>
        <HKMAPBIntentToBlankPriorUTINamespace>
            <!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->
            <xsl:variable name="utins" select="normalize-space($hkmaPbPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer)"/>
            <xsl:choose>
                <!-- check node is present and normalized node is blank-->
                <xsl:when test="$hkmaPbPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer and $utins ='' ">
                    <xsl:value-of select="'true'"/>
                </xsl:when>
                <xsl:otherwise>
                    <xsl:value-of select="'false'"/>
                </xsl:otherwise>
            </xsl:choose>
        </HKMAPBIntentToBlankPriorUTINamespace>
        <HKMAPBPriorUTI>
            <xsl:value-of select="$hkmaPbPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId"/>
        </HKMAPBPriorUTI>
        <HKMAPBIntentToBlankPriorUTI>
            <xsl:variable name="uti" select="normalize-space($hkmaPbPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId)"/>
            <xsl:choose>
                <!-- check node is present and normalized node is blank-->
                <xsl:when test="$hkmaPbPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId and $uti ='' ">
                    <xsl:value-of select="'true'"/>
                </xsl:when>
                <xsl:otherwise>
                    <xsl:value-of select="'false'"/>
                </xsl:otherwise>
            </xsl:choose>
        </HKMAPBIntentToBlankPriorUTI>
        <HKMAClientBlockUTINamespace>
            <xsl:value-of select="$hkmaClientPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer"/>
        </HKMAClientBlockUTINamespace>
        <HKMAClientIntentToBlankBlockUTINamespace>
            <!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->
            <xsl:variable name="utins" select="normalize-space($hkmaClientPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer)"/>
            <xsl:choose>
                <!-- check node is present and normalized node is blank-->
                <xsl:when test="$hkmaClientPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbIssuer and $utins ='' ">
                    <xsl:value-of select="'true'"/>
                </xsl:when>
                <xsl:otherwise>
                    <xsl:value-of select="'false'"/>
                </xsl:otherwise>
            </xsl:choose>
        </HKMAClientIntentToBlankBlockUTINamespace>
        <HKMAClientBlockUTI>
            <xsl:value-of select="$hkmaClientPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId"/>
        </HKMAClientBlockUTI>
        <HKMAClientIntentToBlankBlockUTI>
        <xsl:variable name="uti" select="normalize-space($hkmaPbPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId)"/>
            <xsl:choose>
                <!-- check node is present and normalized node is blank-->
                <xsl:when test="$hkmaClientPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='BlockUTI']/swbTradeId and $uti ='' ">
                    <xsl:value-of select="'true'"/>
                </xsl:when>
                <xsl:otherwise>
                    <xsl:value-of select="'false'"/>
                </xsl:otherwise>
            </xsl:choose>
        </HKMAClientIntentToBlankBlockUTI>
        <HKMAClientPriorUTINamespace>
            <xsl:value-of select="$hkmaClientPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer"/>
        </HKMAClientPriorUTINamespace>
        <HKMAClientIntentToBlankPriorUTINamespace>
            <!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->
            <xsl:variable name="utins" select="normalize-space($hkmaClientPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer)"/>
            <xsl:choose>
                <!-- check node is present and normalized node is blank-->
                <xsl:when test="$hkmaClientPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbIssuer and $utins ='' ">
                    <xsl:value-of select="'true'"/>
                </xsl:when>
                <xsl:otherwise>
                    <xsl:value-of select="'false'"/>
                </xsl:otherwise>
            </xsl:choose>
        </HKMAClientIntentToBlankPriorUTINamespace>
        <HKMAClientPriorUTI>
            <xsl:value-of select="$hkmaClientPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId"/>
        </HKMAClientPriorUTI>
        <HKMAClientIntentToBlankPriorUTI>
        <xsl:variable name="uti" select="normalize-space($hkmaClientPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId)"/>
            <xsl:choose>
                <!-- check node is present and normalized node is blank-->
                <xsl:when test="$hkmaClientPrivateReportingRegimeInfo/swbRelatedTradeId[swbRelationshipType='PriorUTI']/swbTradeId and $uti ='' ">
                    <xsl:value-of select="'true'"/>
                </xsl:when>
                <xsl:otherwise>
                    <xsl:value-of select="'false'"/>
                </xsl:otherwise>
            </xsl:choose>
        </HKMAClientIntentToBlankPriorUTI>
    </xsl:template>
	<xsl:template name="outputAllocationReportingFields">
		<xsl:param name="reportingAllocationData" select="node()"/>
		<xsl:param name="partyIdentifiers" select="node()"/>
		<DFDataPresent>
			<xsl:choose>
				<xsl:when test="$reportingAllocationData/swbReportingRegimeInformation/swbJurisdiction='DoddFrank'">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</DFDataPresent>
		<USINamespace>
			<xsl:value-of select="$reportingAllocationData/swbReportingRegimeInformation/swbUniqueTransactionId/swbIssuer"/>
		</USINamespace>
		<IntentToBlankUSINamespace>
			<!-- Possible to use a template isPresentAndBlank, but this will need bit of coding in XSLT 1.0, hence this aprroach-->		
			<xsl:variable name="usins" select="normalize-space($reportingAllocationData/swbReportingRegimeInformation/swbUniqueTransactionId/swbIssuer)"/>
			<xsl:choose>		
				<!-- check node is present and normalized node is blank-->
				<xsl:when test="$reportingAllocationData/swbReportingRegimeInformation/swbUniqueTransactionId/swbIssuer and $usins ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>			
		</IntentToBlankUSINamespace>
		<USINamespacePrefix>
			<xsl:variable name="issuerPrefix" select="$reportingAllocationData/swbReportingRegimeInformation/swbUniqueTransactionId/swbIssuer/@issuerIdScheme"/>
			<!-- currently schema only allows up to 1 occurence. may be loosened depending on other jurisdictions -->
			<xsl:choose>
				<xsl:when test="string($issuerPrefix)='http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier'">CFTC</xsl:when>
			</xsl:choose>
		</USINamespacePrefix>
		<USI>
			<xsl:value-of select="$reportingAllocationData/swbReportingRegimeInformation/swbUniqueTransactionId/swbTradeId"/>
		</USI>
		<IntentToBlankUSI>
			<xsl:variable name="usi" select="normalize-space($reportingAllocationData/swbReportingRegimeInformation/swbUniqueTransactionId/swbTradeId)"/>
			<xsl:choose>				
				<xsl:when test="$reportingAllocationData/swbReportingRegimeInformation/swbUniqueTransactionId/swbTradeId and $usi ='' ">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</IntentToBlankUSI>
		<ObligatoryReporting>
			<xsl:value-of select="$reportingAllocationData/swbReportingRegimeInformation/swbObligatoryReporting"/>
		</ObligatoryReporting>
		<ReportingCounterparty>
			<xsl:choose>
                <xsl:when test="$reportingAllocationData/productType='Offline Trade Credit'">
                    <xsl:choose>
                        <xsl:when test="$reportingAllocationData/swbReportingRegimeInformation/swbReportingCounterpartyReference/@href = $reportingAllocationData/partyRoles/transferor">partyA</xsl:when>              
                        <xsl:when test="$reportingAllocationData/swbReportingRegimeInformation/swbReportingCounterpartyReference/@href = $reportingAllocationData/partyRoles/remainingParty">partyB</xsl:when>
                    </xsl:choose>
                </xsl:when>   
                <xsl:otherwise>
                    <xsl:variable name="rcpHref">
	                <xsl:choose>
                            <xsl:when test="/SWBML/@version = '3-0' or /SWBML/@version = '3-1'">
                                <xsl:value-of select="substring-after($reportingAllocationData/swbReportingRegimeInformation/swbReportingCounterpartyReference/@href,'#')"/>
                            </xsl:when>
                            <xsl:otherwise>
                                <xsl:value-of select="string($reportingAllocationData/swbReportingRegimeInformation/swbReportingCounterpartyReference/@href)"/>
                            </xsl:otherwise>
                        </xsl:choose>
                    </xsl:variable>
                    <xsl:choose>
                        <xsl:when test="$rcpHref = ''"></xsl:when>
                        <xsl:otherwise><xsl:value-of select="$partyIdentifiers/party[@id=$rcpHref]/partyId"/></xsl:otherwise>
                    </xsl:choose>
                </xsl:otherwise>
            </xsl:choose>
        </ReportingCounterparty>
		<Collateralized>
			<xsl:value-of select="$reportingAllocationData/swbPartyTradeInformation/swbCollateralizationType"/>
		</Collateralized>
	</xsl:template>
	<xsl:template name="swbDestination">
		<xsl:value-of select="swbDestination"/>
	</xsl:template>
	<xsl:template name="swbIntermediary">
		<xsl:value-of select="swbIntermediary"/>
	</xsl:template>
</xsl:stylesheet>
