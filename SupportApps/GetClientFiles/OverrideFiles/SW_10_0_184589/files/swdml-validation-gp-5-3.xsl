<?xml version="1.0" ?>
<xsl:stylesheet 	
	xmlns:swml="http://www.markitserv.com/swml" 
 	  xmlns:fpml="http://www.fpml.org/FpML-5/confirmation"
		xmlns:xsl="http://www.w3.org/1999/XSL/Transform"  		
			exclude-result-prefixes="swml fpml"
				version="1.0">

    <xsl:output method="xml"/>
    
<!--  ***************************** GLOBAL  DECLARATIONS     ***************************** -->    
    <xsl:variable name="SWDML" select="swml:SWDML"/>
    <xsl:variable name="swLongFormTrade" select="$SWDML/swml:swLongFormTrade"/>
    <xsl:variable name="swStructuredTradeDetails" select="$swLongFormTrade/swml:swStructuredTradeDetails"/>
    <xsl:variable name="dataDocument" select="$swStructuredTradeDetails/fpml:dataDocument"/>
    <xsl:variable name="trade" select="$dataDocument/fpml:trade"/>
    <xsl:variable name="genericProduct" select="$trade/swml:swGenericProduct"/>
    <xsl:variable name="primaryAssetClass" select="normalize-space($genericProduct/fpml:primaryAssetClass)"/>
    <xsl:variable name="fixeddcf">
		<xsl:value-of select="$genericProduct/swml:swDayCountFraction[@dayCountFractionScheme='http://www.markitserv.com/day-count-fraction/FIX']"/>
    </xsl:variable> 
        <xsl:variable name="floatdcf">
		<xsl:value-of select="$genericProduct/swml:swDayCountFraction[@dayCountFractionScheme='http://www.markitserv.com/day-count-fraction/FLOAT']"/>
    </xsl:variable> 
    
    <xsl:variable name="product" select="$swStructuredTradeDetails/swml:swProductType"/>
    
<!--  ***************************** Entry Point  ***************************** -->    
    <xsl:template match="/">
        <xsl:apply-templates select="swml:SWDML"/>
    </xsl:template>
    
 <!-- 		-->   
	<xsl:template match="swml:SWDML">
		<xsl:variable name="newContext">In <xsl:value-of select="local-name()"/>
		</xsl:variable>
		<results version="1.0">		
		   
			<xsl:apply-templates select="swml:swLongFormTrade">
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:apply-templates>			
			
			<!-- Generic Product specific : Instrument validations-->		
			
			
			<!-- Generic Product specific : Reporting validations-->		
			<xsl:apply-templates select="swml:swTradeEventReportingDetails">
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
			</xsl:apply-templates>
			
		</results>	
	</xsl:template>
	
	<!-- Product validations-->
	<!-- Asset validations -->
	<xsl:template match="swml:swLongFormTrade">
		
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		
		<xsl:apply-templates select="swml:swStructuredTradeDetails">
			<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		
	</xsl:template>
	
	<xsl:template match="swml:swStructuredTradeDetails">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>	
		
		<xsl:apply-templates select="fpml:dataDocument">
			<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
		
	</xsl:template>
	
	<xsl:template match="fpml:dataDocument">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>	

		<xsl:apply-templates select="fpml:trade">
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
		
		<xsl:apply-templates select="swml:swGenericProduct">
			<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
			</xsl:with-param>
		</xsl:apply-templates>
				
	</xsl:template>
	
	<xsl:template match="swml:swGenericProduct">
		
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		
		<xsl:if test="$primaryAssetClass = 'Credit' and  $fixeddcf =''  ">
			<xsl:variable name="error">
				[ ERR-VALID-GP-00502 ] For [<xsl:value-of select="$primaryAssetClass"/>] primary asset class, fixed rate day count fraction field is mandatory for [<xsl:value-of select="$product"/>]. 
			</xsl:variable>	
				
			<xsl:call-template name="buildErrorData">
				<xsl:with-param name="context" select="$newContext"/>
				<xsl:with-param name="error" select="$error"/>
			</xsl:call-template>		
		</xsl:if>		
	
	</xsl:template>
		
	<!-- Reporting validations -->
	<xsl:template match="swml:swTradeEventReportingDetails">
		<xsl:param name="context"/>
		<xsl:variable name="newContext">
			<xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>
		</xsl:variable>
		
		<xsl:variable name="mandatoryClearingIndicator">
			<xsl:value-of select="swml:swReportingRegimeInformation/swml:swMandatoryClearingIndicator"/>
		</xsl:variable>
		
		<!-- Generic product are not designed to clear, schema validation will ensure mandatoryClearingIndicator is either true/false-->	
		<xsl:if test="$mandatoryClearingIndicator = 'true' ">		
			<xsl:variable name="error">
				[ ERR-VALID-GP-00501 ] Mandatory Clearing Indicator value [<xsl:value-of select="$mandatoryClearingIndicator"/>] is invalid for [<xsl:value-of select="$product"/>]. 
			</xsl:variable>	
				
			<xsl:call-template name="buildErrorData">
				<xsl:with-param name="context" select="$newContext"/>
				<xsl:with-param name="error" select="$error"/>
			</xsl:call-template>
		</xsl:if>
	
	</xsl:template>

	<!-- Named templates-->
	<!-- buildErrorData, this named template builds the error xml structure, based on the current context and error description-->
	<xsl:template name="buildErrorData">
		<xsl:param name="context"/>
		<xsl:param name="error"/>
		<error>
			<context>
				<xsl:value-of select="$context"/>
			</context>
			<text>
				<xsl:value-of select="$error"/>
			</text>
		</error>
	</xsl:template>
    
</xsl:stylesheet>

