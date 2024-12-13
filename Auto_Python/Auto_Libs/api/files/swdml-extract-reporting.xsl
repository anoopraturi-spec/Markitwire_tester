<?xml version="1.0" encoding="UTF-8"?>
<xsl:stylesheet version="1.0"
                xmlns:xsl="http://www.w3.org/1999/XSL/Transform" 
                xmlns:tx="http://www.markitserv.com/detail/SWDMLTrade.xsl" 
                xmlns:common="http://exslt.org/common"
                exclude-result-prefixes="common tx">
    <xsl:import href="SWDMLTrade.xsl"/>
    <xsl:output method="xml"/>

    <xsl:template match="/">
        <xsl:apply-templates select="*" mode="get-reporting-data"/>
    </xsl:template>

    <!-- To be defined in importer. -->        
    <xsl:variable name="reportingData.rtf"/>
    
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
    <!-- this match is used by xsltproc and Xalan -->
    <xsl:template match="/*[function-available('common:node-set')]" mode="get-reporting-data">
        <xsl:apply-templates select=".">
            <xsl:with-param name="reportingData" select="common:node-set($reportingData.rtf)"/>
        </xsl:apply-templates>
    </xsl:template>

    <!-- this match is used by xmlspy -->
    <xsl:template match="/*[not(function-available('common:node-set'))]" mode="get-reporting-data">
        <xsl:apply-templates select=".">
            <xsl:with-param name="reportingData" select="$reportingData.rtf"/>
        </xsl:apply-templates>
    </xsl:template>

    <!-- Stuff to strip namespaces.-->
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



    <xsl:template name="rcpForNovation">
        <xsl:param name="rcp"/>
        <xsl:param name="reportingData"/>

        <xsl:choose>
            <xsl:when test="/SWDML/@version = '3-0' or /SWDML/@version = '3-1'">
                <xsl:choose>
                    <xsl:when test="$rcp = substring-after($reportingData/partyRoles/remainingParty,'#')">partyB</xsl:when>
                    <xsl:when test="$rcp = substring-after($reportingData/partyRoles/transferor,'#')">partyA</xsl:when>
                    <!-- is this correct ? -->
                    <!-- for four way novations also accept partyD as an alias for the RP -->
                    <xsl:when test="$reportingData/partyRoles/otherRemainingParty[$rcp = substring-after(., '#')]">partyB</xsl:when>
                </xsl:choose>
            </xsl:when>
            <xsl:otherwise>
                <xsl:choose>
                    <xsl:when test="$rcp = $reportingData/partyRoles/remainingParty">partyB</xsl:when>
                    <xsl:when test="$rcp = $reportingData/partyRoles/transferor">partyA</xsl:when>
                    <!-- is this correct ? -->
                    <!-- for four way novations also accept partyD as an alias for the RP -->
                    <xsl:when test="$reportingData/partyRoles/otherRemainingParty[$rcp = .]">partyB</xsl:when>
                </xsl:choose>
            </xsl:otherwise>
        </xsl:choose>
    </xsl:template>

    <xsl:template name="outputCommonReportingFields">
        
        <xsl:param name="reportingData"/>		
		     
        <xsl:variable name="NewNovated"  select="$reportingData/swNewNovatedTradeReportingDetails"/>
        <xsl:variable name="Novated"     select="$reportingData/swNovatedTradeReportingDetails"/>
        <xsl:variable name="NovationFee" select="$reportingData/swNovationFeeTradeReportingDetails"/>
        
		<!-- Extract Dodd Frank specific reporting information-->	
		<xsl:variable name="dfReportingRegimeInfo" select="$reportingData/swReportingRegimeInformation[swJurisdiction=$dfJurisdiction]"/>		
		<xsl:variable name="dfNewNovated" select="$NewNovated/swReportingRegimeInformation[swJurisdiction=$dfJurisdiction]"/>		
		<xsl:variable name="dfNovated" select="$Novated/swReportingRegimeInformation[swJurisdiction=$dfJurisdiction]"/>
		<xsl:variable name="dfNovationFee" select="$NovationFee/swReportingRegimeInformation[swJurisdiction=$dfJurisdiction]"/>
		
		<!-- Extract Dodd Frank specific reporting information-->	
		<xsl:variable name="jfsaReportingRegimeInfo" select="$reportingData/swReportingRegimeInformation[swJurisdiction=$jfsaJurisdiction]"/>		
		<xsl:variable name="jfsaNewNovated" select="$NewNovated/swReportingRegimeInformation[swJurisdiction=$jfsaJurisdiction]"/>		
		<xsl:variable name="jfsaNovated" select="$Novated/swReportingRegimeInformation[swJurisdiction=$jfsaJurisdiction]"/>	
		
		<!-- Extract ESMA specific reporting information-->	
		<xsl:variable name="esmaReportingRegimeInfo" select="$reportingData/swReportingRegimeInformation[swJurisdiction=$esmaJurisdiction]"/>		
		<xsl:variable name="esmaNewNovated" select="$NewNovated/swReportingRegimeInformation[swJurisdiction=$esmaJurisdiction]"/>		
		<xsl:variable name="esmaNovated" select="$Novated/swReportingRegimeInformation[swJurisdiction=$esmaJurisdiction]"/>				

        <!-- Extract HKMA specific reporting information-->
        <xsl:variable name="hkmaReportingRegimeInfo" select="$reportingData/swReportingRegimeInformation[swJurisdiction=$hkmaJurisdiction]"/>
        <xsl:variable name="hkmaNewNovated" select="$NewNovated/swReportingRegimeInformation[swJurisdiction=$hkmaJurisdiction]"/>
        <xsl:variable name="hkmaNovated" select="$Novated/swReportingRegimeInformation[swJurisdiction=$hkmaJurisdiction]"/>
        
        <xsl:call-template name="tx:DFData">
	
			<!-- execution type marked for removal-->
            <xsl:with-param name="ExecutionType"                select="$reportingData/swExecutionType"/>
            <xsl:with-param name="PriceNotationType"            select="$reportingData/swPriceNotation/swUnit"/>
            <xsl:with-param name="PriceNotationValue"           select="$reportingData/swPriceNotation/swAmount"/>
            <xsl:with-param name="AdditionalPriceNotationType"  select="$reportingData/swAdditionalPriceNotation/swUnit"/>
            <xsl:with-param name="AdditionalPriceNotationValue" select="$reportingData/swAdditionalPriceNotation/swAmount"/>                        
			<xsl:with-param name="PriceNotation">
				<xsl:variable name="PriceNotation" select="$reportingData/swPriceNotation"/>
				<xsl:for-each select="$PriceNotation">
					<xsl:call-template name="tx:PriceNotation">
						<xsl:with-param name="PriceNotationType">
							<xsl:value-of select="swUnit"/>
						</xsl:with-param>
						<xsl:with-param name="PriceNotationValue">
							<xsl:value-of select="swAmount"/>
						</xsl:with-param>																
					</xsl:call-template>
				</xsl:for-each>
			</xsl:with-param>			
			<xsl:with-param name="AdditionalPriceNotation">
				<xsl:variable name="AdditionalPriceNotation" select="$reportingData/swAdditionalPriceNotation"/>
				<xsl:for-each select="$AdditionalPriceNotation">
					<xsl:call-template name="tx:AdditionalPriceNotation">
						<xsl:with-param name="AdditionalPriceNotationType">
							<xsl:value-of select="swUnit"/>
						</xsl:with-param>
						<xsl:with-param name="AdditionalPriceNotationValue">
							<xsl:value-of select="swAmount"/>
						</xsl:with-param>												
                    </xsl:call-template>
				</xsl:for-each>
            </xsl:with-param>
            
         
            <xsl:with-param name="DFDataPresent" select="boolean($dfReportingRegimeInfo)"/>  
            <xsl:with-param name="DFRegulatorType" select="$dfReportingRegimeInfo/swSupervisoryBodyCategory"/>            
            <xsl:with-param name="Route1Destination">
                <xsl:choose>
                    <xsl:when test="$dfReportingRegimeInfo/swReportTo/swRoute/swDestination">
                        <xsl:apply-templates select="$dfReportingRegimeInfo/swReportTo/swRoute/swDestination"/>
                    </xsl:when>
                </xsl:choose>
            </xsl:with-param>
            <xsl:with-param name="Route1Intermediary">
                <xsl:choose>
                    <xsl:when test="$dfReportingRegimeInfo/swReportTo/swRoute/swIntermediary">
                        <xsl:apply-templates select="$dfReportingRegimeInfo/swReportTo/swRoute/swIntermediary"/>
                    </xsl:when>
                </xsl:choose>
            </xsl:with-param>    
            
            <xsl:with-param name="USINamespace"              select="$dfReportingRegimeInfo/swUniqueTransactionId/swIssuer"/>
            <xsl:with-param name="IntentToBlankUSINamespace" select="boolean($dfReportingRegimeInfo/swUniqueTransactionId/swIssuer[normalize-space(.) = ''])"/>
            <xsl:with-param name="USINamespacePrefix">
                <xsl:variable name="issuerPrefix" select="$dfReportingRegimeInfo/swUniqueTransactionId/swIssuer/@issuerIdScheme"/>                
                <xsl:choose>
                    <xsl:when test="string($issuerPrefix)='http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier'">CFTC</xsl:when>
                </xsl:choose>
            </xsl:with-param>
            <xsl:with-param name="USI"                 select="$dfReportingRegimeInfo/swUniqueTransactionId/swTradeId"/>
            <xsl:with-param name="IntentToBlankUSI"    select="boolean($dfReportingRegimeInfo/swUniqueTransactionId/swTradeId[normalize-space(.) = ''])"/>	 
            <xsl:with-param name="ObligatoryReporting" select="$dfReportingRegimeInfo/swObligatoryReporting"/>
            <xsl:with-param name="SecondaryAssetClass" select="$reportingData/swReportableProduct/swSecondaryAssetClass"/>
            <xsl:with-param name="ReportingCounterparty">
                <xsl:variable name="swReportingCounterpartyReference" select="$dfReportingRegimeInfo/swReportingCounterpartyReference/@href"/>                                
                <xsl:choose>						
                    <xsl:when test="$reportingData/productType='Offline Trade Credit'">
                        <xsl:choose>
                            <xsl:when test="$swReportingCounterpartyReference = $reportingData/partyRoles/transferor">partyA</xsl:when>
                            <xsl:when test="$swReportingCounterpartyReference = $reportingData/partyRoles/remainingParty">partyB</xsl:when>
                        </xsl:choose>
                    </xsl:when>
                    <xsl:when test="$reportingData/productType='Generic Product'">
						<xsl:value-of select="string($swReportingCounterpartyReference)"/>
                    </xsl:when>                    
                    <xsl:otherwise>
                        <xsl:variable name="rcpHref">
                            <xsl:choose>
                                <xsl:when test="/SWDML/@version = '3-0' or /SWDML/@version = '3-1'">
                                    <xsl:value-of select="substring-after($swReportingCounterpartyReference,'#')"/>
                                </xsl:when>
                                <xsl:otherwise>
                                    <xsl:value-of select="string($swReportingCounterpartyReference)"/>
                                </xsl:otherwise>
                            </xsl:choose>
                        </xsl:variable>
                        <xsl:choose>
                            <xsl:when test="string-length($reportingData/partyRoles/transferor)&gt; 0">
                                <xsl:choose>
                                    <xsl:when test="/SWDML/@version = '3-0' or /SWDML/@version = '3-1'">
                                        <xsl:choose>
                                            <xsl:when test="$swReportingCounterpartyReference = substring-after($reportingData/partyRoles/remainingParty,'#')">partyB</xsl:when>
                                            <xsl:when test="$swReportingCounterpartyReference = substring-after($reportingData/partyRoles/transferor,'#')">partyA</xsl:when>
                                            <xsl:when test="$swReportingCounterpartyReference = substring-after($reportingData/partyRoles/transferee,'#')">partyC</xsl:when>
                                            <!-- is this correct ? -->
                                            <!-- for four way novations also accept partyD as an alias for the RP -->
                                            <xsl:when test="$reportingData/partyRoles/otherRemainingParty and ($swReportingCounterpartyReference = substring-after($reportingData/partyRoles/otherRemainingParty,'#'))">partyB</xsl:when>
                                        </xsl:choose>
                                    </xsl:when>
                                    <xsl:otherwise>
                                        <xsl:choose>
                                            <xsl:when test="$swReportingCounterpartyReference = $reportingData/partyRoles/remainingParty">partyB</xsl:when>
                                            <xsl:when test="$swReportingCounterpartyReference = $reportingData/partyRoles/transferor">partyA</xsl:when>
                                            <xsl:when test="$swReportingCounterpartyReference = $reportingData/partyRoles/transferee">partyC</xsl:when>
                                            <!-- is this correct ? -->
                                            <!-- for four way novations also accept partyD as an alias for the RP -->
                                            <xsl:when test="$reportingData/partyRoles/otherRemainingParty and ($swReportingCounterpartyReference = $reportingData/partyRoles/otherRemainingParty)">partyB</xsl:when>
                                        </xsl:choose>
                                    </xsl:otherwise>
                                </xsl:choose>
                            </xsl:when>
                            <xsl:when test="$rcpHref = ''"/>
                            <xsl:when test="$rcpHref = $partyA">partyA</xsl:when>
                            <xsl:when test="$rcpHref = $partyB">partyB</xsl:when>
                            <xsl:when test="$rcpHref = $partyC">partyC</xsl:when>
                            <xsl:when test="string-length($reportingData/partyRoles/primeBrokerA) &gt; 0 and $rcpHref = $partyC">partyPB</xsl:when>
                            <xsl:when test="string-length($reportingData/partyRoles/primeBrokerB) &gt; 0 and $rcpHref = $partyD">partyPB</xsl:when>
                        </xsl:choose>
                    </xsl:otherwise>
                </xsl:choose>
            </xsl:with-param>
            <xsl:with-param name="DFClearingMandatory"                    select="$dfReportingRegimeInfo/swMandatoryClearingIndicator"/>
            <!--New Novated Trade Bilateral DF elements starts here-->            
			<!-- Please refer Credit Generic product schemas - Start -->	
            <xsl:with-param name="NewNovatedPriceNotationType"            select="$dfNewNovated/swPriceNotation/swUnit"/>
            <xsl:with-param name="NewNovatedPriceNotationValue"           select="$dfNewNovated/swPriceNotation/swAmount"/>
            <xsl:with-param name="NewNovatedAdditionalPriceNotationType"  select="$dfNewNovated/swAdditionalPriceNotation/swUnit"/>
            <xsl:with-param name="NewNovatedAdditionalPriceNotationValue" select="$dfNewNovated/swAdditionalPriceNotation/swAmount"/>
			<!-- Please refer Credit Generic product schemas - End -->	
            <xsl:with-param name="NewNovatedDFDataPresent"                select="boolean($dfNewNovated)"/>
            <xsl:with-param name="NewNovatedDFRegulatorType"              select="$dfNewNovated/swSupervisoryBodyCategory"/>
            <xsl:with-param name="NewNovatedRoute1Destination">
                <xsl:choose>
                    <xsl:when test="$dfNewNovated/swReportTo/swRoute/swDestination">
                        <xsl:apply-templates select="$dfNewNovated/swReportTo/swRoute/swDestination"/>
                    </xsl:when>
                </xsl:choose>
            </xsl:with-param>
            <xsl:with-param name="NewNovatedRoute1Intermediary">
                <xsl:choose>
                    <xsl:when test="$dfNewNovated/swReportTo/swRoute/swIntermediary">
                        <xsl:apply-templates select="$dfNewNovated/swReportTo/swRoute/swIntermediary"/>
                    </xsl:when>
                </xsl:choose>
            </xsl:with-param>
            <xsl:with-param name="NewNovatedUSINamespace" select="$dfNewNovated/swUniqueTransactionId/swIssuer"/>
            <xsl:with-param name="NewNovatedUSINamespacePrefix">
                <xsl:variable name="issuerPrefix" select="$dfNewNovated/swUniqueTransactionId/swIssuer/@issuerIdScheme"/>
                <!-- currently schema only allows up to 1 occurence. may be loosened depending on other jurisdictions -->
                <xsl:choose>
                    <xsl:when test="string($issuerPrefix)='http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier'">CFTC</xsl:when>
                </xsl:choose>
            </xsl:with-param>
            <xsl:with-param name="NewNovatedUSI"                 select="$dfNewNovated/swUniqueTransactionId/swTradeId"/>
            <xsl:with-param name="NewNovatedObligatoryReporting" select="$dfNewNovated/swObligatoryReporting"/>
            <xsl:with-param name="NewNovatedReportingCounterparty">
                <xsl:variable name="reportingCounterpartyReference" select="$dfNewNovated/swReportingCounterpartyReference/@href"/>
                <xsl:choose>
                    <xsl:when test="/SWDML/@version = '3-0' or /SWDML/@version = '3-1'">
                        <xsl:choose>
                            <xsl:when test="$reportingCounterpartyReference = substring-after($reportingData/partyRoles/remainingParty,'#')">partyB</xsl:when>
                            <xsl:when test="$reportingCounterpartyReference = substring-after($reportingData/partyRoles/transferee,'#')">partyA</xsl:when>
                            <!-- for four way novations also accept partyD as an alias for the RP -->
                            <xsl:when test="$reportingData/partyRoles/otherRemainingParty and ($reportingCounterpartyReference = substring-after($reportingData/partyRoles/otherRemainingParty,'#'))">partyB</xsl:when>
                        </xsl:choose>
                    </xsl:when>
                    <xsl:otherwise>
                        <xsl:choose>
                            <xsl:when test="$reportingCounterpartyReference = $reportingData/partyRoles/remainingParty">partyB</xsl:when>
                            <xsl:when test="$reportingCounterpartyReference = $reportingData/partyRoles/transferee">partyA</xsl:when>
                            <!-- for four way novations also accept partyD as an alias for the RP -->
                            <xsl:when test="$reportingData/partyRoles/otherRemainingParty and ($reportingCounterpartyReference = $reportingData/partyRoles/otherRemainingParty)">partyB</xsl:when>
                        </xsl:choose>
                    </xsl:otherwise>
                </xsl:choose>
            </xsl:with-param>
            <xsl:with-param name="NewNovatedDFClearingMandatory"       select="$dfNewNovated/swMandatoryClearingIndicator"/>
            <!--New Novated Trade Bilateral DF elements ends here-->
            <!--Novated Trade Bilateral DF elements starts here-->
            <xsl:with-param name="NovatedPriceNotationType"            select="$dfNovated/swPriceNotation/swUnit"/>
            <xsl:with-param name="NovatedPriceNotationValue"           select="$dfNovated/swPriceNotation/swAmount"/>
            <xsl:with-param name="NovatedAdditionalPriceNotationType"  select="$dfNovated/swAdditionalPriceNotation/swUnit"/>
            <xsl:with-param name="NovatedAdditionalPriceNotationValue" select="$dfNovated/swAdditionalPriceNotation/swAmount"/>
            <xsl:with-param name="NovatedDFDataPresent"                select="boolean($dfNewNovated)"/>
            <xsl:with-param name="NovatedDFRegulatorType"              select="$dfNovated/swSupervisoryBodyCategory"/>
            <xsl:with-param name="NovatedUSINamespace"                 select="$dfNovated/swUniqueTransactionId/swIssuer"/>
            <xsl:with-param name="NovatedUSINamespacePrefix">
                <xsl:variable name="issuerPrefix" select="$dfNovated/swUniqueTransactionId/swIssuer/@issuerIdScheme"/>
                <!-- currently schema only allows up to 1 occurence. may be loosened depending on other jurisdictions -->
                <xsl:choose>
                    <xsl:when test="string($issuerPrefix)='http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier'">CFTC</xsl:when>
                </xsl:choose>
            </xsl:with-param>
            <xsl:with-param name="NovatedUSI"                 select="$dfNovated/swUniqueTransactionId/swTradeId"/>
            <xsl:with-param name="NovatedObligatoryReporting" select="$dfNovated/swObligatoryReporting"/>
            <xsl:with-param name="NovatedReportingCounterparty">
                <xsl:choose>
                    <xsl:when test="/SWDML/@version = '3-0' or /SWDML/@version = '3-1'">
                        <xsl:choose>
                            <xsl:when test="$dfNovated/swReportingCounterpartyReference/@href = substring-after($reportingData/partyRoles/remainingParty,'#')">partyB</xsl:when>
                            <xsl:when test="$dfNovated/swReportingCounterpartyReference/@href = substring-after($reportingData/partyRoles/transferee,'#')">partyA</xsl:when>
                            <!-- for four way novations also accept partyD as an alias for the RP -->
                            <xsl:when test="$reportingData/partyRoles/otherRemainingParty and ($dfNovated/swReportingCounterpartyReference/@href = substring-after($reportingData/partyRoles/otherRemainingParty,'#'))">partyB</xsl:when>
                        </xsl:choose>
                    </xsl:when>
                    <xsl:otherwise>
                        <xsl:choose>
                            <xsl:when test="$dfNovated/swReportingCounterpartyReference/@href = $reportingData/partyRoles/remainingParty">partyB</xsl:when>
                            <xsl:when test="$dfNovated/swReportingCounterpartyReference/@href = $reportingData/partyRoles/transferee">partyA</xsl:when>
                            <!-- for four way novations also accept partyD as an alias for the RP -->
                            <xsl:when test="$reportingData/partyRoles/otherRemainingParty and ($dfNovated/swReportingCounterpartyReference/@href = $reportingData/partyRoles/otherRemainingParty)">partyB</xsl:when>
                        </xsl:choose>
                    </xsl:otherwise>
                </xsl:choose>
            </xsl:with-param>
            <xsl:with-param name="NovatedDFClearingMandatory"              select="$dfNovated/swMandatoryClearingIndicator"/>
            <!--Novated Trade Bilateral DF elements ends here-->
            <!--Novation Fee Trade Bilateral DF elements starts here-->
            <xsl:with-param name="NovationFeePriceNotationType"            select="$dfNovationFee/swPriceNotation/swUnit"/>
            <xsl:with-param name="NovationFeePriceNotationValue"           select="$dfNovationFee/swPriceNotation/swAmount"/>
            <xsl:with-param name="NovationFeeAdditionalPriceNotationType"  select="$dfNovationFee/swAdditionalPriceNotation/swUnit"/>
            <xsl:with-param name="NovationFeeAdditionalPriceNotationValue" select="$dfNovationFee/swAdditionalPriceNotation/swAmount"/>
            <xsl:with-param name="NovationFeeDFDataPresent"                select="boolean($dfNovationFee)"/>
            <xsl:with-param name="NovationFeeDFRegulatorType"              select="$dfNovationFee/swSupervisoryBodyCategory"/>
            <xsl:with-param name="NovationFeeRoute1Destination">
                <xsl:choose>
                    <xsl:when test="$dfNovationFee/swReportTo/swRoute/swDestination">
                        <xsl:apply-templates select="$dfNovationFee/swReportTo/swRoute/swDestination"/>
                    </xsl:when>
                </xsl:choose>
            </xsl:with-param>
            <xsl:with-param name="NovationFeeRoute1Intermediary">
                <xsl:choose>
                    <xsl:when test="$dfNovationFee/swReportTo/swRoute/swIntermediary">
                        <xsl:apply-templates select="$dfNovationFee/swReportTo/swRoute/swIntermediary"/>
                    </xsl:when>
                </xsl:choose>
            </xsl:with-param>
            <xsl:with-param name="NovationFeeUSINamespace">
                <!--xsl:value-of select="$dfNovationFee/swUniqueTransactionId/swIssuer"/-->
                <xsl:choose>
                    <xsl:when test="$reportingData/productType = 'Offline Trade Credit'">
                        <xsl:value-of select="$reportingData/novationExecutionUniqueTransactionId/swIssuer"/>
                    </xsl:when>
                    <xsl:otherwise>
                        <xsl:value-of select="$dfNovationFee/swUniqueTransactionId/swIssuer"/>
                    </xsl:otherwise>
                </xsl:choose>
            </xsl:with-param>
            <xsl:with-param name="NovationFeeUSINamespacePrefix">
                <!--xsl:variable name="issuerPrefix" select="$dfNovationFee/swUniqueTransactionId/swIssuer/@issuerIdScheme"/-->
                <xsl:variable name="issuerPrefix">
                    <xsl:choose>
                        <xsl:when test="$reportingData/productType = 'Offline Trade Credit'">
                            <xsl:value-of select="$reportingData/novationExecutionUniqueTransactionId/swIssuer/@issuerIdScheme"/>
                        </xsl:when>
                        <xsl:otherwise>
                            <xsl:value-of select="$dfNovationFee/swUniqueTransactionId/swIssuer/@issuerIdScheme"/>
                        </xsl:otherwise>
                    </xsl:choose>
                </xsl:variable>
                <!-- currently schema only allows up to 1 occurence. may be loosened depending on other jurisdictions -->
                <xsl:choose>
                    <xsl:when test="string($issuerPrefix)='http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier'">CFTC</xsl:when>
                </xsl:choose>
            </xsl:with-param>
            <xsl:with-param name="NovationFeeUSI">
                <!--xsl:value-of select="$dfNovationFee/swUniqueTransactionId/swTradeId"/-->
                <xsl:choose>
                    <xsl:when test="$reportingData/productType = 'Offline Trade Credit'">
                        <xsl:value-of select="$reportingData/novationExecutionUniqueTransactionId/swTradeId"/>
                    </xsl:when>
                    <xsl:otherwise>
                        <xsl:value-of select="$dfNovationFee/swUniqueTransactionId/swTradeId"/>
                    </xsl:otherwise>
                </xsl:choose>
            </xsl:with-param>
            <xsl:with-param name="NovationFeeObligatoryReporting" select="$dfNovationFee/swObligatoryReporting"/>
            <xsl:with-param name="NovationFeeReportingCounterparty">
                <xsl:choose>
                    <xsl:when test="/SWDML/@version = '3-0' or /SWDML/@version = '3-1'">
                        <xsl:choose>
                            <xsl:when test="$dfNovationFee/swReportingCounterpartyReference/@href = substring-after($reportingData/partyRoles/transferor,'#')">partyA</xsl:when>
                            <xsl:when test="$dfNovationFee/swReportingCounterpartyReference/@href = substring-after($reportingData/partyRoles/transferee,'#')">partyB</xsl:when>
                        </xsl:choose>
                    </xsl:when>
                    <xsl:otherwise>
                        <xsl:choose>
                            <xsl:when test="$dfNovationFee/swReportingCounterpartyReference/@href = $reportingData/partyRoles/transferor">partyA</xsl:when>
                            <xsl:when test="$dfNovationFee/swReportingCounterpartyReference/@href = $reportingData/partyRoles/transferee">partyB</xsl:when>
                        </xsl:choose>
                    </xsl:otherwise>
                </xsl:choose>
            </xsl:with-param>
            <xsl:with-param name="NovationFeeDFClearingMandatory" select="$dfNovationFee/swMandatoryClearingIndicator"/>
            <!--Novation Fee Trade Bilateral DF elements ends here-->                                
        </xsl:call-template>
        <xsl:call-template name="tx:JFSAData">
			<xsl:with-param name="JFSADataPresent" select="boolean($jfsaReportingRegimeInfo)"/>  
			<xsl:with-param name="JFSANewNovatedDataPresent"  select="boolean($jfsaNewNovated)"/>
			<xsl:with-param name="JFSANovatedDataPresent"       select="boolean($jfsaNovated)"/>
			                        
            <xsl:with-param name="JFSAUTINamespace" select="$jfsaReportingRegimeInfo/swUniqueTransactionId/swIssuer"/>
            <xsl:with-param name="JFSAUTINamespacePrefix">
                <xsl:variable name="issuerPrefix" select="$jfsaReportingRegimeInfo/swUniqueTransactionId/swIssuer/@issuerIdScheme"/>                
                <xsl:choose>
                    <xsl:when test="string($issuerPrefix)='http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier'">CFTC</xsl:when>
                    <xsl:when test="string($issuerPrefix)='http://www.fpml.org/coding-scheme/external/dtcc/issuer-identifier'">DTCC</xsl:when>                    
                </xsl:choose>
               </xsl:with-param> 
               
            <xsl:with-param name="JFSAUTI"                 select="$jfsaReportingRegimeInfo/swUniqueTransactionId/swTradeId"/>
            
            <xsl:with-param name="JFSAIntentToBlankUTINamespace" select="boolean($jfsaReportingRegimeInfo/swUniqueTransactionId/swIssuer[normalize-space(.) = ''])"/>            
            <xsl:with-param name="JFSAIntentToBlankUTI"    select="boolean($jfsaReportingRegimeInfo/swUniqueTransactionId/swTradeId[normalize-space(.) = ''])"/>            
            <xsl:with-param name="JFSANovatedUTINamespace"                 select="$jfsaNovated/swUniqueTransactionId/swIssuer"/>
            <xsl:with-param name="JFSANovatedUTINamespacePrefix">
                <xsl:variable name="issuerPrefix" select="$jfsaNovated/swUniqueTransactionId/swIssuer/@issuerIdScheme"/>
                <!-- currently schema only allows up to 1 occurence. may be loosened depending on other jurisdictions -->
                <xsl:choose>
                    <xsl:when test="string($issuerPrefix)='http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier'">CFTC</xsl:when>
                    <xsl:when test="string($issuerPrefix)='http://www.fpml.org/coding-scheme/external/dtcc/issuer-identifier'">DTCC</xsl:when>                    
                </xsl:choose>
            </xsl:with-param>
            <xsl:with-param name="JFSANovatedUTI"                 select="$jfsaNovated/swUniqueTransactionId/swTradeId"/>	   
            <xsl:with-param name="JFSANewNovatedUTINamespace" select="$jfsaNewNovated/swUniqueTransactionId/swIssuer"/>
            <xsl:with-param name="JFSANewNovatedUTINamespacePrefix">
                <xsl:variable name="issuerPrefix" select="$dfNewNovated/swUniqueTransactionId/swIssuer/@issuerIdScheme"/>
                <!-- currently schema only allows up to 1 occurence. may be loosened depending on other jurisdictions -->
                <xsl:choose>
                    <xsl:when test="string($issuerPrefix)='http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier'">CFTC</xsl:when>
                    <xsl:when test="string($issuerPrefix)='http://www.fpml.org/coding-scheme/external/dtcc/issuer-identifier'">DTCC</xsl:when>                    
                </xsl:choose>
            </xsl:with-param>            
            <xsl:with-param name="JFSANewNovatedUTI"                 select="$jfsaNewNovated/swUniqueTransactionId/swTradeId"/>          
        </xsl:call-template>  
        <xsl:call-template name="tx:ESMAData">
			<xsl:with-param name="ESMADataPresent" select="boolean($esmaReportingRegimeInfo)"/>  
			<xsl:with-param name="ESMANewNovatedDataPresent"  select="boolean($esmaNewNovated)"/>
			<xsl:with-param name="ESMANovatedDataPresent"       select="boolean($esmaNovated)"/>
			                        
            <xsl:with-param name="ESMAUTINamespace" select="$esmaReportingRegimeInfo/swUniqueTransactionId/swIssuer"/>
            <xsl:with-param name="ESMAUTINamespacePrefix">
                <xsl:variable name="issuerPrefix" select="$esmaReportingRegimeInfo/swUniqueTransactionId/swIssuer/@issuerIdScheme"/>                
                <xsl:choose>
                    <xsl:when test="string($issuerPrefix)='http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier'">CFTC</xsl:when>
                    <xsl:when test="string($issuerPrefix)='http://www.fpml.org/coding-scheme/external/dtcc/issuer-identifier'">DTCC</xsl:when>                    
                </xsl:choose>
               </xsl:with-param> 
               
            <xsl:with-param name="ESMAUTI"                 select="$esmaReportingRegimeInfo/swUniqueTransactionId/swTradeId"/>
            
            <xsl:with-param name="ESMAIntentToBlankUTINamespace" select="boolean($esmaReportingRegimeInfo/swUniqueTransactionId/swIssuer[normalize-space(.) = ''])"/>            
            <xsl:with-param name="ESMAIntentToBlankUTI"    select="boolean($esmaReportingRegimeInfo/swUniqueTransactionId/swTradeId[normalize-space(.) = ''])"/>            
            <xsl:with-param name="ESMANovatedUTINamespace"                 select="$esmaNovated/swUniqueTransactionId/swIssuer"/>
            <xsl:with-param name="ESMANovatedUTINamespacePrefix">
                <xsl:variable name="issuerPrefix" select="$esmaNovated/swUniqueTransactionId/swIssuer/@issuerIdScheme"/>
                <!-- currently schema only allows up to 1 occurence. may be loosened depending on other jurisdictions -->
                <xsl:choose>
                    <xsl:when test="string($issuerPrefix)='http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier'">CFTC</xsl:when>
                    <xsl:when test="string($issuerPrefix)='http://www.fpml.org/coding-scheme/external/dtcc/issuer-identifier'">DTCC</xsl:when>                    
                </xsl:choose>
            </xsl:with-param>
            <xsl:with-param name="ESMANovatedUTI"                 select="$esmaNovated/swUniqueTransactionId/swTradeId"/>	   
            <xsl:with-param name="ESMANewNovatedUTINamespace" select="$esmaNewNovated/swUniqueTransactionId/swIssuer"/>
            <xsl:with-param name="ESMANewNovatedUTINamespacePrefix">
                <xsl:variable name="issuerPrefix" select="$dfNewNovated/swUniqueTransactionId/swIssuer/@issuerIdScheme"/>
                <!-- currently schema only allows up to 1 occurence. may be loosened depending on other jurisdictions -->
                <xsl:choose>
                    <xsl:when test="string($issuerPrefix)='http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier'">CFTC</xsl:when>
                    <xsl:when test="string($issuerPrefix)='http://www.fpml.org/coding-scheme/external/dtcc/issuer-identifier'">DTCC</xsl:when>                    
                </xsl:choose>
            </xsl:with-param>            
            <xsl:with-param name="ESMANewNovatedUTI"                 select="$esmaNewNovated/swUniqueTransactionId/swTradeId"/>          
        </xsl:call-template>
        <xsl:call-template name="tx:HKMAData">
            <xsl:with-param name="HKMADataPresent" select="boolean($hkmaReportingRegimeInfo)"/>
            <xsl:with-param name="HKMANewNovatedDataPresent"  select="boolean($hkmaNewNovated)"/>
            <xsl:with-param name="HKMANovatedDataPresent"       select="boolean($hkmaNovated)"/>

            <xsl:with-param name="HKMAUTINamespace" select="$hkmaReportingRegimeInfo/swUniqueTransactionId/swIssuer"/>
            <xsl:with-param name="HKMAUTINamespacePrefix">
                <xsl:variable name="issuerPrefix" select="$hkmaReportingRegimeInfo/swUniqueTransactionId/swIssuer/@issuerIdScheme"/>
                <xsl:choose>
                    <xsl:when test="string($issuerPrefix)='http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier'">CFTC</xsl:when>
                    <xsl:when test="string($issuerPrefix)='http://www.fpml.org/coding-scheme/external/dtcc/issuer-identifier'">DTCC</xsl:when>
                </xsl:choose>
               </xsl:with-param>

            <xsl:with-param name="HKMAUTI"                 select="$hkmaReportingRegimeInfo/swUniqueTransactionId/swTradeId"/>

            <xsl:with-param name="HKMAIntentToBlankUTINamespace" select="boolean($hkmaReportingRegimeInfo/swUniqueTransactionId/swIssuer[normalize-space(.) = ''])"/>
            <xsl:with-param name="HKMAIntentToBlankUTI"    select="boolean($hkmaReportingRegimeInfo/swUniqueTransactionId/swTradeId[normalize-space(.) = ''])"/>
            <xsl:with-param name="HKMANovatedUTINamespace"                 select="$hkmaNovated/swUniqueTransactionId/swIssuer"/>
            <xsl:with-param name="HKMANovatedUTINamespacePrefix">
                <xsl:variable name="issuerPrefix" select="$hkmaNovated/swUniqueTransactionId/swIssuer/@issuerIdScheme"/>
                <!-- currently schema only allows up to 1 occurence. may be loosened depending on other jurisdictions -->
                <xsl:choose>
                    <xsl:when test="string($issuerPrefix)='http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier'">CFTC</xsl:when>
                    <xsl:when test="string($issuerPrefix)='http://www.fpml.org/coding-scheme/external/dtcc/issuer-identifier'">DTCC</xsl:when>
                </xsl:choose>
            </xsl:with-param>
            <xsl:with-param name="HKMANovatedUTI"                 select="$hkmaNovated/swUniqueTransactionId/swTradeId"/>
            <xsl:with-param name="HKMANewNovatedUTINamespace" select="$hkmaNewNovated/swUniqueTransactionId/swIssuer"/>
            <xsl:with-param name="HKMANewNovatedUTINamespacePrefix">
                <xsl:variable name="issuerPrefix" select="$dfNewNovated/swUniqueTransactionId/swIssuer/@issuerIdScheme"/>
                <!-- currently schema only allows up to 1 occurence. may be loosened depending on other jurisdictions -->
                <xsl:choose>
                    <xsl:when test="string($issuerPrefix)='http://www.fpml.org/coding-scheme/external/cftc/issuer-identifier'">CFTC</xsl:when>
                    <xsl:when test="string($issuerPrefix)='http://www.fpml.org/coding-scheme/external/dtcc/issuer-identifier'">DTCC</xsl:when>
                </xsl:choose>
            </xsl:with-param>
            <xsl:with-param name="HKMANewNovatedUTI"                 select="$hkmaNewNovated/swUniqueTransactionId/swTradeId"/>
        </xsl:call-template>
    </xsl:template>
    <xsl:template name="swDestination">
        <xsl:value-of select="swDestination"/>
    </xsl:template>
    <xsl:template name="swIntermediary">
        <xsl:value-of select="swIntermediary"/>
    </xsl:template>
</xsl:stylesheet>
