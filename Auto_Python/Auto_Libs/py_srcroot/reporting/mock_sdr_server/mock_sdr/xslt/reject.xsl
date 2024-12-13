<?xml version="1.0" encoding="UTF-8"?>

<xsl:stylesheet version="1.0"
                xmlns:xsl="http://www.w3.org/1999/XSL/Transform"
                xmlns:env="http://schemas.xmlsoap.org/soap/envelope/"
                xmlns:sdrh="SDR_Header_1-0"
                xmlns:sdrb="SDR_Body_1-0"
                xmlns:reporting="http://www.fpml.org/FpML-5/reporting"
                xmlns:transparency="http://www.fpml.org/FpML-5/transparency"
                xmlns:recordkeeping="http://www.fpml.org/FpML-5/recordkeeping"
                exclude-result-prefixes="env sdrh sdrb reporting transparency recordkeeping"
>

<xsl:output method="xml" version="1.0" encoding="UTF-8" indent="yes"/>

<xsl:param name="currentTime"/>
<xsl:param name="reasonCode"/>
<xsl:param name="location"/>
<xsl:param name="description"/>


<xsl:template match="/">
  <xsl:apply-templates select="@*|node()"/>
</xsl:template>

<xsl:template match="@*|node()">
  <xsl:copy>
    <xsl:apply-templates select="@*|node()"/>
  </xsl:copy>
</xsl:template>

<xsl:template match="//env:Header/sdrh:SDR_Header//sdrh:From/text()">
  <xsl:value-of select="../../sdrh:To"/>
</xsl:template>

<xsl:template match="//env:Header/sdrh:SDR_Header//sdrh:To/text()">
  <xsl:value-of select="../../sdrh:From"/>
</xsl:template>

<xsl:template match="//env:Header/sdrh:SDR_Header//sdrh:RouteHist">
  <xsl:copy>
    <xsl:apply-templates select="@*|node()"/>
    <Route xmlns="SDR_Header_1-0">
      <RouteAddress>www.dtcc.com</RouteAddress>
      <ReceiveTime><xsl:value-of select="$currentTime"/></ReceiveTime>
      <ReleaseTime><xsl:value-of select="$currentTime"/></ReleaseTime>
    </Route>
  </xsl:copy>
</xsl:template>

<xsl:template match="//env:Body/sdrb:SDR_Body//sdrb:Status/text()">
  <xsl:text>Error</xsl:text>
</xsl:template>

<xsl:template match="//env:Body//reporting:eventActivityReport"
              xmlns="http://www.fpml.org/FpML-5/reporting">
  <eventActivityReportException fpmlVersion="5-2">
    <xsl:apply-templates select="reporting:header"/>
    <reason>
      <reasonCode><xsl:value-of select="$reasonCode"/></reasonCode>
      <location><xsl:value-of select="$location"/></location>
      <description><xsl:value-of select="$description"/></description>
    </reason>
    <additionalData>
      <string>
        <xsl:text disable-output-escaping="yes">&lt;![CDATA[&lt;?xml version="1.0" encoding="UTF-8"?&gt;</xsl:text>  
        <xsl:copy-of select="/"/>
        <xsl:text disable-output-escaping="yes">]]&gt;</xsl:text>
      </string>
    </additionalData>
  </eventActivityReportException>
</xsl:template>

<xsl:template match="//env:Body//sdrb:TradeDetails">
</xsl:template>

<xsl:template match="//env:Body//sdrb:WorkflowFields">
</xsl:template>

<xsl:template match="//env:Body//reporting:eventActivityReport/reporting:header/reporting:messageId"
              xmlns="http://www.fpml.org/FpML-5/reporting">
  <messageId messageIdScheme="www.dtcc.com/sdr_msg_id">7557992</messageId>
  <inReplyTo messageIdScheme="www.markitserv.com/msg_id"><xsl:value-of select="text()"/></inReplyTo>
</xsl:template>

<xsl:template match="//env:Body//reporting:eventActivityReport//reporting:sentBy/text()">
  <xsl:value-of select="../../reporting:sendTo"/>
</xsl:template>

<xsl:template match="//env:Body//reporting:eventActivityReport//reporting:sendTo/text()">
  <xsl:value-of select="../../reporting:sentBy"/>
</xsl:template>


<!-- Dodd Frank -->

<xsl:template match="/transparency:publicExecutionReport">
  <publicExecutionReportException xmlns="http://www.fpml.org/FpML-5/transparency" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" fpmlVersion="5-3" xsi:schemaLocation="http://www.fpml.org/FpML-5/transparency /../xmls/SDR/transparency/fpml-main-5-3.xsd">
    <header>
      <xsl:apply-templates select="transparency:header/*"/>
    </header>
    <reason>
      <reasonCode><xsl:value-of select="$reasonCode"/></reasonCode>
      <location><xsl:value-of select="$location"/></location>
      <description><xsl:value-of select="$description"/></description>
    </reason>
    <additionalData>
      <string>
        <xsl:text disable-output-escaping="yes">&lt;![CDATA[&lt;?xml version="1.0" encoding="UTF-8"?&gt;</xsl:text>  
        <xsl:copy-of select="/"/>
        <xsl:text disable-output-escaping="yes">]]&gt;</xsl:text>
      </string>
    </additionalData>
  </publicExecutionReportException>
</xsl:template>


<xsl:template match="/transparency:publicExecutionReport//transparency:header/transparency:messageId">
  <inReplyTo xmlns="http://www.fpml.org/FpML-5/transparency" messageIdScheme="{@messageIdScheme}">
    <xsl:value-of select="."/>
  </inReplyTo>
</xsl:template>


<xsl:template match="/transparency:publicExecutionReport//transparency:header/transparency:sentBy">
  <sentBy xmlns="http://www.fpml.org/FpML-5/transparency" messageAddressScheme="#Trader1">SEFCORP</sentBy>
</xsl:template>


<xsl:template match="/transparency:publicExecutionReport//transparency:header/transparency:sendTo">
  <sendTo xmlns="http://www.fpml.org/FpML-5/transparency" >DTCCGTR</sendTo>
</xsl:template>


<xsl:template match="/recordkeeping:nonpublicExecutionReport">
  <nonpublicExecutionReportException xmlns="http://www.fpml.org/FpML-5/recordkeeping" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" fpmlVersion="5-3" xsi:schemaLocation="http://www.fpml.org/FpML-5/recordkeeping /../xmls/SDR/recordkeeping/fpml-main-5-3.xsd">
    <header>
      <xsl:apply-templates select="recordkeeping:header/*"/>
    </header>
    <reason>
      <reasonCode><xsl:value-of select="$reasonCode"/></reasonCode>
      <location><xsl:value-of select="$location"/></location>
      <description><xsl:value-of select="$description"/></description>
    </reason>
    <additionalData>
      <string>
        <xsl:text disable-output-escaping="yes">&lt;![CDATA[&lt;?xml version="1.0" encoding="UTF-8"?&gt;</xsl:text>  
        <xsl:copy-of select="/"/>
        <xsl:text disable-output-escaping="yes">]]&gt;</xsl:text>
      </string>
    </additionalData>
  </nonpublicExecutionReportException>
</xsl:template>


<xsl:template match="/recordkeeping:nonpublicExecutionReport//recordkeeping:header/recordkeeping:messageId">
  <inReplyTo xmlns="http://www.fpml.org/FpML-5/recordkeeping" messageIdScheme="{@messageIdScheme}">
    <xsl:value-of select="."/>
  </inReplyTo>
</xsl:template>


<xsl:template match="/recordkeeping:nonpublicExecutionReport//recordkeeping:header/recordkeeping:sentBy">
  <sentBy xmlns="http://www.fpml.org/FpML-5/recordkeeping" messageAddressScheme="#Trader1">SEFCORP</sentBy>
</xsl:template>


<xsl:template match="/recordkeeping:nonpublicExecutionReport//recordkeeping:header/recordkeeping:sendTo">
  <sendTo xmlns="http://www.fpml.org/FpML-5/recordkeeping" >DTCCGTR</sendTo>
</xsl:template>



<xsl:template match="/Interop_Publishing">
<TRIRenameMessage>
  <xsl:text>
  </xsl:text>
  <PML version="1.0">
    <TradeEnrich>
      <TRIUpdate>
        <MatchingTradeReference>
          <xsl:value-of select="tradeReference/tradeId"/>
        </MatchingTradeReference>
        <Accept>
          <AcceptText>Failure</AcceptText>
        </Accept>
      </TRIUpdate>
    </TradeEnrich>
    <MarkitWireTradeReference>
      <xsl:value-of select="tradeReference/tradeId"/>
    </MarkitWireTradeReference>
    <MarkitWirePartyID>
      <xsl:value-of select="event/TRIChange/submitter/partyId"/>
    </MarkitWirePartyID>
  </PML>
  <xsl:text>
|</xsl:text>
  <xsl:value-of select="tradeReference/Coloration"/>
  <xsl:text>
</xsl:text>

</TRIRenameMessage>

</xsl:template>


</xsl:stylesheet> 
