<?xml version="1.0"?>
<xsl:stylesheet xmlns:xsl="http://www.w3.org/1999/XSL/Transform" xmlns:swml="http://www.markitserv.com/swml" exclude-result-prefixes="swml common" version="1.0" xmlns:common="http://exslt.org/common">
	<xsl:import href="CrossAssetValidation.xsl"/>
	<xsl:import href="swbml-validation-reporting.xsl"/>

	<xsl:variable name="reportingData.rtf">
		<xsl:apply-templates select="/swml:SWBML/swml:swbTradeEventReportingDetails" mode="mapReportingData"/>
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
		<xsl:attribute name="{local-name()}">
			<xsl:value-of select="."/>
		</xsl:attribute>
	</xsl:template>
	<xsl:template match="/">
		<xsl:apply-templates select="swml:SWBML" mode="get-reporting-data"/>
	</xsl:template>
	<!-- this match is used by xsltproc and Xalan -->
	<xsl:template match="/swml:SWBML[function-available('common:node-set')]" mode="get-reporting-data">
		<xsl:apply-templates select=".">
			<xsl:with-param name="reportingData" select="common:node-set($reportingData.rtf)"/>
		</xsl:apply-templates>
	</xsl:template>
	<!-- this match is used by xmlspy -->
	<xsl:template match="/swml:SWBML[not(function-available('common:node-set'))]" mode="get-reporting-data">
		<xsl:apply-templates select=".">
			<xsl:with-param name="reportingData" select="$reportingData.rtf"/>
		</xsl:apply-templates>
	</xsl:template>
	
	<xsl:template match="swml:SWBML">
		<xsl:param name="reportingData"/>
		<xsl:variable name="newContext">In <xsl:value-of select="local-name()"/>
		</xsl:variable>
		<results version="1.0">
			<!-- Adding Validations call for Regulatory Reporting by JH-->
			<xsl:call-template name="swbTradeEventReportingDetails">
				<xsl:with-param name="context">
					<xsl:value-of select="$newContext"/>
				</xsl:with-param>
				<xsl:with-param name="reportingData" select="$reportingData"/>
			</xsl:call-template>
		</results>
	</xsl:template>
	
</xsl:stylesheet>
