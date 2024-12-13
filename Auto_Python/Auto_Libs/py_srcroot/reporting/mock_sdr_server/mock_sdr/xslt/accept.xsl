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

<xsl:template match="@*|node()">
  <xsl:copy>
    <xsl:apply-templates select="@*|node()"/>
  </xsl:copy>
</xsl:template>


<!-- ODRF messages are enclosed in SOAP -->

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
  <xsl:text>Acknowledgement</xsl:text>
</xsl:template>

<!-- ODRF rates use reporting:eventActivityReport -->
<xsl:template match="//env:Body//reporting:eventActivityReport//reporting:sentBy/text()">
  <xsl:value-of select="../../reporting:sendTo"/>
</xsl:template>

<xsl:template match="//env:Body//reporting:eventActivityReport//reporting:sendTo/text()">
  <xsl:value-of select="../../reporting:sentBy"/>
</xsl:template>

<!-- ODRF equities use recordkeeping:nonpublicExecutionReport, but not all DF nodes e.g. inReplyTo -->
<xsl:template match="//env:Body//recordkeeping:nonpublicExecutionReport//recordkeeping:sentBy/text()">
  <xsl:value-of select="../../recordkeeping:sendTo"/>
</xsl:template>

<xsl:template match="//env:Body//recordkeeping:nonpublicExecutionReport//recordkeeping:sendTo/text()">
  <xsl:value-of select="../../recordkeeping:sentBy"/>
</xsl:template>

<!-- Hack before we get more examples -->
<xsl:template match="/env:Envelope[//sdrb:AssetClass='EQ']/env:Header/sdrh:SDR_Header//sdrh:From/text()">
  <xsl:text>DTCC</xsl:text>
</xsl:template>

<xsl:template match="/env:Envelope[//sdrb:AssetClass='EQ']/env:Header/sdrh:SDR_Header//sdrh:To/text()">
  <xsl:text>DTCCGTR</xsl:text>
</xsl:template>


<!-- Dodd Frank -->

<xsl:template match="/transparency:publicExecutionReport">
  <publicExecutionReportAcknowledgement xmlns="http://www.fpml.org/FpML-5/transparency" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" fpmlVersion="5-3" xsi:schemaLocation="http://www.fpml.org/FpML-5/transparency /../xmls/SDR/transparency/fpml-main-5-3.xsd">
    <header>
      <xsl:apply-templates select="transparency:header/*"/>
    </header>
    <originalMessage>
      <xsl:copy-of select="."/>
    </originalMessage>
  </publicExecutionReportAcknowledgement>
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
  <nonpublicExecutionReportAcknowledgement xmlns="http://www.fpml.org/FpML-5/recordkeeping" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" fpmlVersion="5-3" xsi:schemaLocation="http://www.fpml.org/FpML-5/recordkeeping /../xmls/SDR/recordkeeping/fpml-main-5-3.xsd">
    <header>
      <xsl:apply-templates select="recordkeeping:header/*"/>
    </header>
    <originalMessage>
      <xsl:copy-of select="."/>
    </originalMessage>
  </nonpublicExecutionReportAcknowledgement>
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
          <AcceptText>Success</AcceptText>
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
