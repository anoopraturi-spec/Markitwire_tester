
<!--
	[Description]
	
	
	This transform is responsible for generating a variety of responses and original RTS messages:
	
	
	
	@author $Author: lance $
	@version $Revision: #1 $
	
	Perforce:
	Changelist : $Change: 27707 $
	Date       : $DateTime: 2014/10/17 07:27:38 $
	Id         : $Id: //depot/TradeSTP4/release/FXWEB_1.0.7/etc-fxweb/notify/NOE2NOEAck.xsl#1 $
-->

<xsl:stylesheet xmlns:xsl="http://www.w3.org/1999/XSL/Transform"
	xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
	xmlns:FPML="http://www.fpml.org/FpML-5/confirmation"
	xmlns:xslutils="com.markitserv.fxweb.utils.XSLTemplateUtils"
	xmlns:fxwebutils="com.markitserv.tradestp.utils.FXWebUtils"
	xmlns:fxweb="http://www.markitserv.com/fxweb/documents"
	xmlns:javauid="java.rmi.server.UID"
	xmlns:exsl="http://exslt.org/common"
	xmlns:mservfx="http://www.markitserv.com/mservfx"
	exclude-result-prefixes="xslutils javauid fxweb exsl fxwebutils mservfx" version="1.0">
	<xsl:output method="xml" indent="yes"/>
	
	<xsl:param name="defaultRejectTriggerVolume"/>
	<xsl:param name="typeCData"/>
	<xsl:variable name="UID">1f881897:149c351d7f0:-7f64</xsl:variable>
		<!-- UID generator....must be limited to 35 chars, to fit in as component on messageId -->
		<!--<xsl:value-of select="javauid:new()"/>-->
		
	
	<xsl:variable name="noeMessageId">
		<xsl:value-of select="//FPML:header/FPML:messageId[@messageIdScheme='MarkitSERV']"/>
	</xsl:variable>
	
	<xsl:variable name="noeSentBy">
		<xsl:value-of select="//FPML:header/FPML:sentBy[@messageAddressScheme='MarkitSERV']"/>
	</xsl:variable>
	
	<xsl:variable name="noeSequenceNumber">
		<xsl:value-of select="//FPML:sequenceNumber"/>
	</xsl:variable>
	<xsl:variable name="noeSendTo">
		<xsl:value-of select="//FPML:header/FPML:sendTo[@messageAddressScheme='MarkitSERV']"/>
	</xsl:variable>
	<xsl:variable name="noeCorrelationId">
		<xsl:value-of select="//FPML:correlationId"/>
	</xsl:variable>
	<xsl:variable name="markitSERVStrategyId">
		<xsl:value-of select="//FPML:partyTradeIdentifier/FPML:partyReference[@href='MarkitSERV']/parent::node()/FPML:tradeId[@tradeIdScheme='StrategyId']"/>
	</xsl:variable>
	<xsl:variable name="markitSERVDealId">
		<xsl:value-of select="//FPML:partyTradeIdentifier/FPML:partyReference[@href='MarkitSERV']/parent::node()/FPML:tradeId[@tradeIdScheme='DealId']"/>
	</xsl:variable>
	<xsl:variable name="markitSERVLegId">
		<xsl:value-of select="//FPML:partyTradeIdentifier/FPML:partyReference[@href='MarkitSERV']/parent::node()/FPML:tradeId[@tradeIdScheme='LegId']"/>
	</xsl:variable>
	<xsl:variable name="markitSERVLegId2">
		<xsl:value-of select="//FPML:partyTradeIdentifier/FPML:partyReference[@href='MarkitSERV']/parent::node()/FPML:tradeId[@tradeIdScheme='LegId2']"/>
	</xsl:variable>
	<xsl:variable name="executionVenue">
		<xsl:value-of select="//FPML:party[@id='ExecutionVenue']/FPML:partyId[@partyIdScheme='MarkitSERVEntityId']"/>
	</xsl:variable>
	<xsl:variable name="executingParty">
		<xsl:value-of select="//FPML:party[@id='ExecutingParty']/FPML:partyId[@partyIdScheme='MarkitSERVEntityId']"/>
	</xsl:variable>
	
	<xsl:variable name="rejectTriggerVolume">
		<xsl:choose>
			<xsl:when
				test="string-length($defaultRejectTriggerVolume) &gt; 0 and (number($defaultRejectTriggerVolume) = $defaultRejectTriggerVolume)">
				<!-- defaultRejectTriggerVolume is a number -->
				<xsl:value-of select="$defaultRejectTriggerVolume"/>
			</xsl:when>
			<xsl:otherwise>
				<!-- Giv a stupidly big default number -->
				<xsl:text>100000000000</xsl:text>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="ccy1volume">
		<xsl:choose>
			<xsl:when test="//FPML:trade/FPML:fxSingleLeg">
				<xsl:value-of select="//FPML:trade/FPML:fxSingleLeg/FPML:exchangedCurrency1/FPML:paymentAmount/FPML:amount"/>
			</xsl:when>
			<xsl:when test="//FPML:fxSwap/FPML:nearLeg">
				<xsl:value-of select="//FPML:trade/FPML:fxSwap/FPML:nearLeg/FPML:exchangedCurrency1/FPML:paymentAmount/FPML:amount"/>
			</xsl:when>
		</xsl:choose>
	</xsl:variable>
	<xsl:template name="generateNOEExecException">
		<mservfx:executionException xmlns:mservfx="http://www.markitserv.com/mservfx"
			xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
			xsi:schemaLocation="http://www.markitserv.com/mservfx ../../../Schemas/Dealers/markitserv-fx-notify-1-0.xsd"
			xmlns="http://www.fpml.org/FpML-5/confirmation" fpmlVersion="5-6" actualBuild="5">
			<header>
				<messageId messageIdScheme="ExecutingParty">
					<xsl:value-of select="$UID"/>
				</messageId>
				<inReplyTo messageIdScheme="MarkitSERV">
					<xsl:value-of select="$noeMessageId"/>
				</inReplyTo>
				<sentBy>
					<xsl:value-of select="$noeSendTo"/>
				</sentBy>
				<sendTo>
					<xsl:value-of select="$noeSentBy"/>
				</sendTo>
				<creationTimestamp>2014-11-18T18:14:56.211Z</creationTimestamp>
					<!--<xsl:value-of select='xslutils:getDateTime("yyyy-MM-dd&apos;T&apos;HH:mm:ss&apos;Z&apos;")'/>-->
					
			</header>
			<correlationId correlationIdScheme="MarkitSERV">
				<xsl:value-of select="$noeCorrelationId"/>
			</correlationId>
			<sequenceNumber>
				<xsl:value-of select="$noeSequenceNumber"/>
			</sequenceNumber>			
			<reason>
				<reasonCode>E101</reasonCode>
				<description>Dummy Description</description>
			</reason>
			<additionalData>
				<mimeType>text/xml</mimeType>
				<originalMessage>
					<string>
						<xsl:variable name="cdataContent">
							<xsl:choose>
								<xsl:when test="$typeCData='long'">
									<xsl:copy-of select="."/>
								</xsl:when>
								<xsl:when test="$typeCData='short' and //FPML:trade/FPML:fxSingleLeg">
									<xsl:copy-of select="./FPML:trade/FPML:tradeHeader/FPML:partyTradeIdentifier[2]"/>
								</xsl:when>
								<xsl:when test="$typeCData='short' and //FPML:fxSwap">
									<xsl:copy-of select="./FPML:trade/FPML:tradeHeader/FPML:partyTradeIdentifier[3]"/>
								</xsl:when>
							</xsl:choose>
						</xsl:variable>
						
						<xsl:text disable-output-escaping="yes">&lt;![CDATA[</xsl:text>
						<xsl:copy-of select="$cdataContent"/>
						<xsl:text disable-output-escaping="yes">]]&gt;</xsl:text>
					</string>
					
				</originalMessage>
			</additionalData> 
		</mservfx:executionException>
	</xsl:template>
	<xsl:template name="generateNOEExecAck">
		<mservfx:executionAcknowledgement xmlns:mservfx="http://www.markitserv.com/mservfx"
			xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
			xsi:schemaLocation="http://www.markitserv.com/mservfx ../../../Schemas/Dealers/markitserv-fx-notify-1-0.xsd"
			xmlns="http://www.fpml.org/FpML-5/confirmation" fpmlVersion="5-6" actualBuild="5">
			<header>
				<messageId messageIdScheme="ExecutingParty">
					<xsl:value-of select="$UID"/>
				</messageId>
				<inReplyTo messageIdScheme="MarkitSERV">
					<xsl:value-of select="$noeMessageId"/>
				</inReplyTo>
				<sentBy>
					<xsl:value-of select="$noeSendTo"/>
				</sentBy>
				<sendTo>
					<xsl:value-of select="$noeSentBy"/>
				</sendTo>
				<creationTimestamp>2014-11-18T18:14:56Z</creationTimestamp>
					<!--<xsl:value-of select='xslutils:getDateTime("yyyy-MM-dd&apos;T&apos;HH:mm:ss&apos;Z&apos;")'/>-->
					
			</header>
			<correlationId correlationIdScheme="MarkitSERV">
				<xsl:value-of select="$noeCorrelationId"/>
			</correlationId>
			<sequenceNumber>
				<xsl:value-of select="$noeSequenceNumber"/>
			</sequenceNumber>
			<tradeReferenceInformation>
				<partyTradeIdentifier>
					<partyReference href="MarkitSERV"/>
					<tradeId tradeIdScheme="StrategyId">
						<xsl:value-of select="$markitSERVStrategyId"/>
					</tradeId>
					<tradeId tradeIdScheme="DealId">
						<xsl:value-of select="$markitSERVDealId"/>
					</tradeId>
					<tradeId tradeIdScheme="LegId">
						<xsl:value-of select="$markitSERVLegId"/>
					</tradeId>
					<xsl:if test="string-length($markitSERVLegId2) &gt; 0">
						<tradeId tradeIdScheme="LegId2">
							<xsl:value-of select="$markitSERVLegId2"/>
						</tradeId>
					</xsl:if>
				</partyTradeIdentifier>
				<partyTradeIdentifier>
					<partyReference href="ExecutingParty"/>
					<tradeId tradeIdScheme="PartyTradeReference">
						<xsl:value-of select="concat($UID, '_ACK')"/>
					</tradeId>
				</partyTradeIdentifier>
			</tradeReferenceInformation>
			<mservfx:additionalInformation>
				<mservfx:partyReference href="ExecutingParty"/>
				<mservfx:comments>COMMENT123</mservfx:comments>
			</mservfx:additionalInformation>
			<party id="ExecutionVenue">
				<partyId partyIdScheme="MarkitSERVEntityId">
					<xsl:value-of select="$executionVenue"/>
				</partyId>
			</party>
			<party id="ExecutingParty">
				<partyId partyIdScheme="MarkitSERVEntityId">
					<xsl:value-of select="$executingParty"/>
				</partyId>
			</party>
			<party id="MarkitSERV">
				<partyId>MarkitSERV</partyId>
			</party>
		</mservfx:executionAcknowledgement>
		
	</xsl:template>
	<xsl:template match="/mservfx:executionNotification">
		<xsl:variable name="generateExecutionException">
			<xsl:choose>
				<xsl:when test="number($ccy1volume) &gt; number($rejectTriggerVolume)">
					<xsl:value-of select="'true'"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="'false'"/>
				</xsl:otherwise>
			</xsl:choose>
		</xsl:variable>
		<xsl:choose>
			<xsl:when test="$generateExecutionException = 'false'">
				<xsl:call-template name="generateNOEExecAck"/>				
			</xsl:when>
			<xsl:when test="$generateExecutionException = 'true'">
				<xsl:call-template name="generateNOEExecException"/>				
			</xsl:when>
		</xsl:choose>
	</xsl:template>
	<xsl:template match="/mservfx:executionRetracted">
		<xsl:variable name="generateExecutionException">
			<xsl:text>false</xsl:text>
		</xsl:variable>
		<xsl:choose>
			<xsl:when test="$generateExecutionException = 'false'">
				<xsl:call-template name="generateNOEExecAck">
					
				</xsl:call-template>
			</xsl:when>
			<xsl:when test="$generateExecutionException = 'true'">
				
			</xsl:when>
		</xsl:choose>
	</xsl:template>
</xsl:stylesheet>