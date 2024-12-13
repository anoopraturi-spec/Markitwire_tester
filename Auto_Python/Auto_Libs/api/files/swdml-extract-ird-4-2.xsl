<?xml version="1.0"?>
<xsl:stylesheet xmlns:xsl="http://www.w3.org/1999/XSL/Transform" xmlns:fpml="http://www.fpml.org/2005/FpML-4-2" xmlns:tx="http://www.markitserv.com/detail/SWDMLTrade.xsl" xmlns:common="http://exslt.org/common" exclude-result-prefixes="fpml common" version="1.0">
	<xsl:import href="swdml-extract-reporting.xsl"/>
	<!-- import new shared reporting stylesheet -->
	<xsl:output method="xml"/>
	<!-- perform the extract but pass in the Dodd-Frank reporting data as a namespace-stripped parameter.
       we need to treat the DF reporting swml as a node-set so we can extract values and copy them into the extract.
       xsltproc and Xalan require us to cast from a silly degenerate type called rtf (result tree fragment)
       using an extension called node-set(.). This is because they comply with the 1.0 spec.
       xmlspy, on the other hand, has no support for the node-set(.) cast, but does not need it as it ignores the rtf limitations
       (which are dropped in xsl 2.0 for being rather silly).

       The use of function-available(.) below is needed to make sure that we:
       1) use the right approach for xsltproc / Xalan vs xmlspy and
       2) do not accidentally cast back into an rtf (which happens if the function-available(.)test occurs within the body of a variable rather than the match). This is because the cast to node-set is cast back to rtf if assigned to a variable inside its body rather than within its select.
       -->
	<xsl:variable name="reportingData.rtf">
		<xsl:apply-templates select="/fpml:SWDML/fpml:swTradeEventReportingDetails/node()" mode="mapReportingData"/>
		<productType><xsl:value-of select="string(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swProductType)"/></productType>
		<partyRoles>
			<transferor><xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:transferor/@href"/></transferor>
			<transferee><xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:transferee/@href"/></transferee>
			<remainingParty><xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:remainingParty/@href"/></remainingParty>
			<otherRemainingParty><xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:otherRemainingParty/@href"/></otherRemainingParty>
		        <primeBrokerA><xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swGiveUp/fpml:swInterDealerTransaction/fpml:swPrimeBroker/@href"/></primeBrokerA>
        		<primeBrokerB><xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swGiveUp/fpml:swCustomerTransaction/fpml:swPrimeBroker/@href"/></primeBrokerB>
		</partyRoles>		
	</xsl:variable>

	<xsl:variable name="swAssociatedTrades" select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swAssociatedTrades"/>	
	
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
		<xsl:apply-templates select="fpml:SWDML" mode="get-reporting-data"/>
	</xsl:template>
	<!-- this match is used by xsltproc and Xalan -->
	<xsl:template match="/fpml:SWDML[function-available('common:node-set')]" mode="get-reporting-data">
		<xsl:apply-templates select=".">
			<xsl:with-param name="reportingData" select="common:node-set($reportingData.rtf)"/>
		</xsl:apply-templates>
	</xsl:template>
	<!-- this match is used by xmlspy -->
	<xsl:template match="/fpml:SWDML[not(function-available('common:node-set'))]" mode="get-reporting-data">
		<xsl:apply-templates select=".">
			<xsl:with-param name="reportingData" select="$reportingData.rtf"/>
		</xsl:apply-templates>
	</xsl:template>
	<xsl:variable name="productType">
		<xsl:choose>
			<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade">
				<xsl:choose>
					<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade//fpml:swCapFloorParameters">CapFloor</xsl:when>
					<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade//fpml:swFraParameters">FRA</xsl:when>
					<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade//fpml:swOisParameters">OIS</xsl:when>
					<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade//fpml:swIrsParameters">IRS</xsl:when>
					<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade//fpml:swSwaptionParameters">Swaption</xsl:when>
					<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade//fpml:swZCInflationSwapParameters">ZCInflationSwap</xsl:when>
					<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade//fpml:swBasisSwapParameters">Single Currency Basis Swap</xsl:when>
					<xsl:otherwise>???</xsl:otherwise>
				</xsl:choose>
			</xsl:when>
			<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade">
				<xsl:choose>
					<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails[fpml:swProductType='SingleCurrencyInterestRateSwap']">IRS</xsl:when>
					<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails[fpml:swProductType='ZC Inflation Swap']">ZCInflationSwap</xsl:when>
					<xsl:otherwise>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swProductType"/>
					</xsl:otherwise>
				</xsl:choose>
			</xsl:when>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="floatingLeg">
		<xsl:choose>
			<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[1][@id='floatingLeg']">1</xsl:when>
			<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[1]/fpml:calculationPeriodAmount/fpml:calculation/fpml:inflationRateCalculation/fpml:inflationLag">1</xsl:when>
			<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade/fpml:swBasisSwapParameters/fpml:swFloatingRateCalculation[1][@id='floatingLeg']">1</xsl:when>
			<xsl:otherwise>2</xsl:otherwise>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="floatingLegId">
		<xsl:choose>
			<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade">
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/@id"/>
			</xsl:when>
			<xsl:otherwise>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swLegDetails[position()=$offlinefloatingLeg]/@id"/>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="fixedLeg">
		<xsl:choose>
			<xsl:when test="$productType = 'Single Currency Basis Swap' or $productType = 'Cross Currency Basis Swap'"/>
			<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[1]/fpml:resetDates">2</xsl:when>
			<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[1]/fpml:calculationPeriodAmount/fpml:calculation/fpml:inflationRateCalculation/fpml:inflationLag">2</xsl:when>
			<xsl:otherwise>1</xsl:otherwise>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="offlinefixedLeg">
		<xsl:if test="$productType='Offline Trade Rates'">
			<xsl:choose>
				<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swLegDetails[1][@id='fixedLeg']">1</xsl:when>
				<xsl:otherwise>0</xsl:otherwise>
			</xsl:choose>
		</xsl:if>
	</xsl:variable>
	<xsl:variable name="fixedLegId">
		<xsl:choose>
			<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade">
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/@id"/>
			</xsl:when>
			<xsl:otherwise>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swLegDetails[position()=$offlinefixedLeg]/@id"/>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="offlinefixedLeg2">
		<!-- Only possible in Offline Trade Rates product only -->
		<xsl:if test="$productType='Offline Trade Rates'">
			<xsl:choose>
				<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swLegDetails[2][@id='fixedLeg2']">2</xsl:when>
				<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swLegDetails[2][@id='fixedLeg']">2</xsl:when>
				<xsl:otherwise>0</xsl:otherwise>
			</xsl:choose>
		</xsl:if>
	</xsl:variable>
	<xsl:variable name="fixedLegId2" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swLegDetails[position()=$offlinefixedLeg2]/@id)"/>
	<xsl:variable name="floatingLeg2">
		<xsl:choose>
			<!-- Occurs in Single Currency Basis Swap and Cross Currency Basis Swap products  -->
			<xsl:when test="$productType != 'Single Currency Basis Swap' and $productType != 'Cross Currency Basis Swap'"/>
			<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[1][@id='floatingLeg2']">1</xsl:when>
			<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade/fpml:swBasisSwapParameters/fpml:swFloatingRateCalculation[1][@id='floatingLeg2']">1</xsl:when>
			<xsl:otherwise>2</xsl:otherwise>
		</xsl:choose>
		<xsl:if test="$productType='Cross Currency IRS'">
			<xsl:value-of select="$floatingLeg"/>
		</xsl:if>
	</xsl:variable>
	<xsl:variable name="offlinefloatingLeg">
		<xsl:if test="$productType='Offline Trade Rates'">
			<xsl:choose>
				<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swLegDetails[1][@id='floatingLeg']">1</xsl:when>
				<xsl:otherwise>0</xsl:otherwise>
			</xsl:choose>
		</xsl:if>
	</xsl:variable>
	<xsl:variable name="offlinefloatingLeg2">
		<xsl:if test="$productType='Offline Trade Rates'">
			<xsl:choose>
				<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swLegDetails[2][@id='floatingLeg2']">2</xsl:when>
				<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swLegDetails[2][@id='floatingLeg']">2</xsl:when>
				<xsl:otherwise>0</xsl:otherwise>
			</xsl:choose>
		</xsl:if>
	</xsl:variable>
	<xsl:variable name="floatingLegId2">
		<xsl:choose>
			<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade">
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/@id"/>
			</xsl:when>
			<xsl:otherwise>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swLegDetails[position()=$offlinefloatingLeg2]/@id"/>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="currency">
		<xsl:choose>
			<xsl:when test="$productType='IRS' or $productType='OIS' or $productType='ZCInflationSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
				<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:notional/fpml:currency"/>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:currency"/>
			</xsl:when>
			<xsl:when test="$productType='FRA'">
				<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swFraParameters/fpml:notional/fpml:currency"/>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:fra/fpml:notional/fpml:currency"/>
			</xsl:when>
			<xsl:when test="$productType='CapFloor'">
				<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:notional/fpml:currency"/>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:currency"/>
			</xsl:when>
			<xsl:when test="$productType='Offline Trade Rates'">
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swLegDetails[1]/fpml:notional/fpml:currency"/>
			</xsl:when>
			<xsl:when test="$productType='Cross Currency IRS'">
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:currency"/>
			</xsl:when>
		</xsl:choose>
	</xsl:variable>
	<!-- partyA is set equal to the originator party id-->
	<!-- For Novations assuming the Originator is the Outgoing party so ignore transferor -->
	<xsl:variable name="partyA">
		<xsl:choose>
			<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:novation">
				<!-- Novation - Set PartyA to Outgoing, so same as template -->
				<xsl:value-of select="/fpml:SWDML//fpml:transferor/@href"/>
			</xsl:when>
			<xsl:when test="starts-with(/fpml:SWDML//fpml:swOriginatorPartyReference/@href,'#')">
				<xsl:value-of select="substring-after(/fpml:SWDML//fpml:swOriginatorPartyReference/@href,'#')"/>
			</xsl:when>
			<xsl:otherwise>
				<xsl:value-of select="/fpml:SWDML//fpml:swOriginatorPartyReference/@href"/>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="partyB">
		<xsl:choose>
			<xsl:when test="(/fpml:SWDML/fpml:swLongFormTrade//fpml:swAllocations or /fpml:SWDML/fpml:swLongFormTrade//fpml:swGiveUp)">
				<!-- If Allocation Block Trade or Prime Broker Primary Trade, Get Party B from within the trade itself-->
				<xsl:for-each select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:tradeHeader/fpml:partyTradeIdentifier">
					<xsl:variable name="party">
						<xsl:choose>
							<xsl:when test="starts-with(/fpml:partyReference/@href,'#')">
								<xsl:value-of select="substring-after(/fpml:partyReference/@href,'#')"/>
							</xsl:when>
							<xsl:otherwise>
								<xsl:value-of select="fpml:partyReference/@href"/>
							</xsl:otherwise>
						</xsl:choose>
					</xsl:variable>
					<xsl:if test="$party!=$partyA">
						<xsl:value-of select="$party"/>
					</xsl:if>
				</xsl:for-each>
			</xsl:when>
			<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:novation">
				<!-- Novation - Set PartyB to Incoming, so same as template -->
				<xsl:value-of select="/fpml:SWDML//fpml:transferee/@href"/>
			</xsl:when>
			<xsl:otherwise>
				<!-- The following assumes there are only 2 party elements which is a safe assumption, i.e. the counterparty is the party not identified as the originator-->
				<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:party[@id!=$partyA]/@id"/>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML//fpml:party[@id!=$partyA]/@id"/>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swOfflineTrade//fpml:party[@id!=$partyA]/@id"/>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="partyC">
		<xsl:choose>
			<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swGiveUp">
				<!-- Get PartyC from the Prime Broker swGiveUp structure-->
				<xsl:choose>
					<xsl:when test="starts-with(/fpml:SWDML//fpml:swInterDealerTransaction/fpml:swPrimeBroker/@href,'#')">
						<xsl:value-of select="substring-after(/fpml:SWDML//fpml:swInterDealerTransaction/fpml:swPrimeBroker/@href,'#')"/>
					</xsl:when>
					<xsl:otherwise>
						<xsl:value-of select="/fpml:SWDML//fpml:swInterDealerTransaction/fpml:swPrimeBroker/@href"/>
					</xsl:otherwise>
				</xsl:choose>
			</xsl:when>
			<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:novation">
				<!-- Novation - Set PartyC to Remaining, so same as template -->
				<xsl:value-of select="/fpml:SWDML//fpml:remainingParty/@href"/>
			</xsl:when>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="partyD">
		<xsl:choose>
			<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swGiveUp">
				<!-- Get PartyD from the Prime Broker swGiveUp structure-->
				<xsl:choose>
					<xsl:when test="starts-with(/fpml:SWDML//fpml:swCustomerTransaction/fpml:swPrimeBroker/@href,'#')">
						<xsl:value-of select="substring-after(/fpml:SWDML/fpml:swCustomerTransaction/fpml:swPrimeBroker/@href,'#')"/>
					</xsl:when>
					<xsl:otherwise>
						<xsl:value-of select="/fpml:SWDML//fpml:swCustomerTransaction/fpml:swPrimeBroker/@href"/>
					</xsl:otherwise>
				</xsl:choose>
			</xsl:when>
			<xsl:when test="/fpml:SWDML//fpml:swLongFormTrade//fpml:novation">
				<!-- Novation - set PartyD to Other Remaining (option) -->
				<xsl:value-of select="/fpml:SWDML//fpml:otherRemainingParty/@href"/>
			</xsl:when>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="partyE">
		<xsl:choose>
			<xsl:when test="/fpml:SWDML//fpml:swLongFormTrade//fpml:novation/fpml:payment">
				<!-- Novation - set PartyE to the receiver party reference for the payment  -->
				<xsl:choose>
					<xsl:when test="$productType = 'Offline Trade Rates'">
						<xsl:value-of select="/fpml:SWDML//fpml:novation/fpml:payment/fpml:receiverPartyReference/@href"/>
					</xsl:when>
					<xsl:otherwise>
						<xsl:choose>
							<xsl:when test="starts-with(/fpml:SWDML//fpml:receiverPartyReference/@href,'#')">
								<xsl:value-of select="substring-after(/fpml:SWDML//fpml:receiverPartyReference/@href,'#')"/>
							</xsl:when>
							<xsl:otherwise>
								<xsl:value-of select="/fpml:SWDML//fpml:receiverPartyReference/@href"/>
							</xsl:otherwise>
						</xsl:choose>
					</xsl:otherwise>
				</xsl:choose>
			</xsl:when>
			<xsl:otherwise>
				<xsl:value-of select="/fpml:SWDML//fpml:receiverPartyReference/@href"/>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="partyF">
		<xsl:choose>
			<xsl:when test="/fpml:SWDML//fpml:swLongFormTrade//fpml:novation/fpml:payment">
				<!-- Novation - set PartyF to the payer party reference for the payment  -->
				<xsl:choose>
					<xsl:when test="$productType = 'Offline Trade Rates'">
						<xsl:value-of select="/fpml:SWDML//fpml:novation/fpml:payment/fpml:payerPartyReference/@href"/>
					</xsl:when>
					<xsl:otherwise>
						<xsl:choose>
							<xsl:when test="starts-with(/fpml:SWDML//fpml:payerPartyReference/@href,'#')">
								<xsl:value-of select="substring-after(/fpml:SWDML//fpml:payerPartyReference/@href,'#')"/>
							</xsl:when>
							<xsl:otherwise>
								<xsl:value-of select="/fpml:SWDML//fpml:payerPartyReference/@href"/>
							</xsl:otherwise>
						</xsl:choose>
					</xsl:otherwise>
				</xsl:choose>
			</xsl:when>
			<xsl:otherwise>
				<xsl:value-of select="/fpml:SWDML//fpml:payerPartyReference/@href"/>
			</xsl:otherwise>
		</xsl:choose>
	</xsl:variable>
	<xsl:variable name="partyG">
		<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swGiveUp">
			<!-- Get PartyG from the ExecutingDealerCustomer swGiveUp structure - Alternate LE-->
			<xsl:choose>
				<xsl:when test="starts-with(/fpml:SWDML//fpml:swExecutingDealerCustomerTransaction/fpml:swExecutingDealer/@href,'#')">
					<xsl:value-of select="substring-after(/fpml:SWDML/fpml:swExecutingDealerCustomerTransaction/fpml:swExecutingDealer/@href,'#')"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="/fpml:SWDML//fpml:swExecutingDealerCustomerTransaction/fpml:swExecutingDealer/@href"/>
				</xsl:otherwise>
			</xsl:choose>
		</xsl:if>
	</xsl:variable>
	<xsl:template match="fpml:SWDML">
		<xsl:param name="reportingData"/>
		<SWDMLTrade version="4-2">
			<xsl:variable name="referenceCurrency">
				<xsl:if test="$productType='IRS' or $productType='OIS' or $productType='Swaption'">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade//fpml:swSettlementProvision/fpml:swNonDeliverableSettlement/fpml:swReferenceCurrency">
							<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swSettlementProvision/fpml:swNonDeliverableSettlement/fpml:swReferenceCurrency"/>
						</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:referenceCurrency">
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:referenceCurrency"/>
						</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swSettlementProvision/fpml:swNonDeliverableSettlement/fpml:swReferenceCurrency">
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swSettlementProvision/fpml:swNonDeliverableSettlement/fpml:swReferenceCurrency"/>
						</xsl:when>
					</xsl:choose>
				</xsl:if>
			</xsl:variable>
			<SWDMLVersion>
				<xsl:value-of select="/fpml:SWDML/@version"/>
			</SWDMLVersion>
			<ShortFormInput>
				<xsl:choose>
					<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade">true</xsl:when>
					<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade">false</xsl:when>
					<xsl:otherwise>???</xsl:otherwise>
				</xsl:choose>
			</ShortFormInput>
			<ProductType>
				<xsl:choose>
					<xsl:when test="$productType='IRS'">Single Currency Interest Rate Swap</xsl:when>
					<xsl:when test="$productType='ZCInflationSwap'">ZC Inflation Swap</xsl:when>
					<xsl:otherwise>
						<xsl:value-of select="$productType"/>
					</xsl:otherwise>
				</xsl:choose>
			</ProductType>
			<ProductSubType>
				<xsl:if test="/fpml:SWDML/fpml:swShortFormTrade and $productType='IRS'">
					<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swIrsParameters/fpml:swProductSubType"/>
				</xsl:if>
			</ProductSubType>
			<ParticipantSupplement>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swParticipantSupplement">
					<xsl:value-of select="fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swParticipantSupplement"/>
				</xsl:if>
				<xsl:if test="/fpml:SWDML/fpml:swShortFormTrade//fpml:swParticipantSupplement">
					<xsl:value-of select="/fpml:swShortFormTrade//fpml:swParticipantSupplement"/>
				</xsl:if>
			</ParticipantSupplement>
			<ConditionPrecedentBondId>
				<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:additionalTerms/fpml:conditionPrecedentBond/fpml:instrumentId"/>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:additionalTerms/fpml:bondReference/fpml:bond/fpml:instrumentId"/>
			</ConditionPrecedentBondId>
			<ConditionPrecedentBondMaturity>
				<xsl:variable name="bondMaturityDate">
					<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:additionalTerms/fpml:conditionPrecedentBond/fpml:maturity"/>
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:additionalTerms/fpml:bondReference/fpml:bond/fpml:maturity"/>
				</xsl:variable>
				<xsl:if test="not($bondMaturityDate='')">
					<xsl:call-template name="formatDate">
						<xsl:with-param name="date" select="string($bondMaturityDate)"/>
					</xsl:call-template>
				</xsl:if>
			</ConditionPrecedentBondMaturity>
			<AllocatedTrade>
				<xsl:value-of select="string(boolean(/fpml:SWDML/fpml:swLongFormTrade//fpml:swAllocations))"/>
			</AllocatedTrade>
			<!-- Calls Allocations Templates if it is an Allocated Block Trade-->
			<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swAllocations">
				<xsl:call-template name="fpml:swAllocations"/>
			</xsl:if>
			<PrimeBrokerTrade>
				<xsl:value-of select="string(boolean(/fpml:SWDML/fpml:swLongFormTrade//fpml:swGiveUp))"/>
			</PrimeBrokerTrade>
			<ReversePrimeBrokerLegalEntities>
				<!-- This determines whether or not the Prime Broker Legal entites mapping needs to be swapped, by checking which is the originator party-->
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swGiveUp">
					<xsl:choose>
						<xsl:when test="starts-with(/fpml:SWDML//fpml:swCustomerTransaction/fpml:swCustomer/@href,'#')">
							<xsl:value-of select="string(boolean(/fpml:SWDML//fpml:swCustomerTransaction/fpml:swCustomer/@href=string($partyA)))"/>
						</xsl:when>
						<xsl:otherwise>
							<xsl:value-of select="string(boolean(string(/fpml:SWDML//fpml:swCustomerTransaction/fpml:swCustomer/@href)=string($partyA)))"/>
						</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</ReversePrimeBrokerLegalEntities>
			<PartyAId>
				<xsl:if test="(/fpml:SWDML/fpml:swLongFormTrade//fpml:swGiveUp or /fpml:SWDML/fpml:swLongFormTrade//fpml:novation)">
					<xsl:attribute name="id"><xsl:value-of select="$partyA"/></xsl:attribute>
				</xsl:if>
				<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:party[@id=$partyA]/fpml:partyId"/>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:party[@id=$partyA]/fpml:partyId"/>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:party[@id=$partyA]/fpml:partyId"/>
			</PartyAId>
			<PartyBId>
				<xsl:if test="(/fpml:SWDML/fpml:swLongFormTrade//fpml:swGiveUp or /fpml:SWDML/fpml:swLongFormTrade//fpml:novation)">
					<xsl:attribute name="id"><xsl:value-of select="$partyB"/></xsl:attribute>
				</xsl:if>
				<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:party[@id=$partyB]/fpml:partyId"/>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:party[@id=$partyB]/fpml:partyId"/>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:party[@id=$partyB]/fpml:partyId"/>
			</PartyBId>
			<PartyCId>
				<xsl:if test="(/fpml:SWDML/fpml:swLongFormTrade//fpml:swGiveUp or /fpml:SWDML/fpml:swLongFormTrade//fpml:novation)">
					<xsl:attribute name="id"><xsl:value-of select="$partyC"/></xsl:attribute>
					<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:party[@id=$partyC]/fpml:partyId"/>
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:party[@id=$partyC]/fpml:partyId"/>
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:party[@id=$partyC]/fpml:partyId"/>
				</xsl:if>
			</PartyCId>
			<PartyDId>
				<xsl:if test="(/fpml:SWDML/fpml:swLongFormTrade//fpml:swGiveUp or /fpml:SWDML/fpml:swLongFormTrade//fpml:novation)">
					<xsl:if test="$partyD!=''">
						<xsl:attribute name="id"><xsl:value-of select="$partyD"/></xsl:attribute>
						<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:party[@id=$partyD]/fpml:partyId"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:party[@id=$partyD]/fpml:partyId"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:party[@id=$partyD]/fpml:partyId"/>
					</xsl:if>
				</xsl:if>
			</PartyDId>
			<PartyGId>
				<xsl:if test="(/fpml:SWDML/fpml:swLongFormTrade//fpml:swGiveUp)">
					<xsl:if test="$partyG!=''">
						<xsl:attribute name="id"><xsl:value-of select="$partyG"/></xsl:attribute>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:party[@id=$partyG]/fpml:partyId"/>
					</xsl:if>
				</xsl:if>
			</PartyGId>
			<Interoperable>
				<xsl:if test="$productType='IRS' or $productType='Swaption'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swInteroperable"/>
				</xsl:if>
			</Interoperable>
			<ExternalInteropabilityId>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swExternalInteropabilityId"/>
			</ExternalInteropabilityId>			
			<InteropNettingString>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swInteropNettingString"/>
			</InteropNettingString>			
			<!-- Set pay/rec or buy/sell direction from the perspective of the originating party, i.e. variable partyA -->
			<DirectionA>
				<xsl:choose>
					<xsl:when test="$productType='CapFloor'">
						<!-- cap/floor floating stream receiver is fixed rate payer (option buyer) -->
						<xsl:variable name="buyer">
							<!-- cap/floor floating stream receiver is fixed rate payer (option buyer) -->
							<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swFixedAmounts/fpml:receiverPartyReference/@href"/>
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:receiverPartyReference/@href"/>
						</xsl:variable>
						<xsl:choose>
							<xsl:when test="string($buyer)=string($partyA)">Buy</xsl:when>
							<xsl:otherwise>Sell</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:when test="$productType='IRS' or $productType='ZCInflationSwap' or $productType='OIS' or $productType='Cross Currency IRS'">
						<xsl:variable name="fixedPayer">
							<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swFixedAmounts/fpml:payerPartyReference/@href"/>
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:payerPartyReference/@href"/>
						</xsl:variable>
						<xsl:choose>
							<xsl:when test="$fixedPayer=string($partyA)">Pay</xsl:when>
							<xsl:otherwise>Rec</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:when test="$productType='Swaption'">
						<xsl:variable name="buyer">
							<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swSwaptionParameters/fpml:buyerPartyReference/@href"/>
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swaption/fpml:buyerPartyReference/@href"/>
						</xsl:variable>
						<xsl:choose>
							<xsl:when test="string($buyer)=string($partyA)">Buy</xsl:when>
							<xsl:otherwise>Sell</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:when test="$productType='FRA'">
						<xsl:variable name="buyer">
							<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swFraParameters/fpml:buyerPartyReference/@href"/>
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:fra/fpml:buyerPartyReference/@href"/>
						</xsl:variable>
						<xsl:choose>
							<xsl:when test="string($buyer)=string($partyA)">Buy</xsl:when>
							<xsl:otherwise>Sell</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:when test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
						<xsl:variable name="floatingRatePayer">
							<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade/fpml:swBasisSwapParameters/fpml:swFloatingRateCalculation[position()=$floatingLeg]/fpml:payerPartyReference/@href"/>
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:payerPartyReference/@href"/>
						</xsl:variable>
						<xsl:choose>
							<xsl:when test="$floatingRatePayer=string($partyA)">Pay</xsl:when>
							<xsl:otherwise>Rec</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:when test="$productType='Offline Trade Rates'">
						<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swLegDetails/fpml:buyerPartyReference">
							<xsl:variable name="buyer" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swLegDetails/fpml:buyerPartyReference/@href)"/>
							<xsl:choose>
								<xsl:when test="string($buyer)=string($partyA)">Buy</xsl:when>
								<xsl:otherwise>Sell</xsl:otherwise>
							</xsl:choose>
						</xsl:if>
						<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swLegDetails/fpml:payerPartyReference">
							<xsl:variable name="payer" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swLegDetails/fpml:payerPartyReference/@href)"/>
							<xsl:choose>
								<xsl:when test="string($payer)=string($partyA)">Pay</xsl:when>
								<xsl:otherwise>Rec</xsl:otherwise>
							</xsl:choose>
						</xsl:if>
					</xsl:when>
				</xsl:choose>
			</DirectionA>
			<TradeDate>
				<xsl:call-template name="formatDate">
					<xsl:with-param name="date">
						<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:tradeDate"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:tradeHeader/fpml:tradeDate"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swTradeDate"/>
					</xsl:with-param>
				</xsl:call-template>
			</TradeDate>
			<StartDateTenor>
				<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swFraParameters/fpml:swEffectiveDateTenor/fpml:periodMultiplier"/>
				<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swFraParameters/fpml:swEffectiveDateTenor/fpml:period"/>
			</StartDateTenor>
			<EndDateTenor>
				<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swFraParameters/fpml:swTerminationDateTenor/fpml:periodMultiplier"/>
				<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swFraParameters/fpml:swTerminationDateTenor/fpml:period"/>
			</EndDateTenor>
			<StartDateDay>
				<xsl:if test="/fpml:SWDML/fpml:swShortFormTrade and $productType='FRA'">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade//fpml:swFraParameters/fpml:rollConvention">
							<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swFraParameters/fpml:rollConvention"/>
						</xsl:when>
						<xsl:otherwise>spot</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</StartDateDay>
			<Tenor>
				<xsl:if test="$productType='IRS'  or $productType='OIS' or $productType='ZCInflationSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='CapFloor' or $productType='Cross Currency Basis Swap' or $productType='Offline Trade Rates' or $productType='Cross Currency IRS'">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade">
							<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swSwapTermTenor/fpml:periodMultiplier"/>
							<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swSwapTermTenor/fpml:period"/>
						</xsl:when>
						<xsl:otherwise>
							<xsl:call-template name="calculateTenor">
								<xsl:with-param name="startDate">
									<xsl:choose>
										<xsl:when test="$productType='CapFloor'">
											<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:unadjustedDate"/>
										</xsl:when>
										<xsl:when test="$productType='Offline Trade Rates'">
											<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:effectiveDate"/>
										</xsl:when>
										<xsl:otherwise>
											<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:unadjustedDate"/>
										</xsl:otherwise>
									</xsl:choose>
								</xsl:with-param>
								<xsl:with-param name="endDate">
									<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:terminationDate/fpml:unadjustedDate"/>
									<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodDates/fpml:terminationDate/fpml:unadjustedDate"/>
									<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:terminationDate"/>
								</xsl:with-param>
							</xsl:call-template>
						</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</Tenor>
			<StartDate>
				<xsl:variable name="startDate">
					<xsl:choose>
						<xsl:when test="$productType='IRS' or $productType='ZCInflationSwap' or $productType='Swaption' or $productType='Cross Currency IRS'">
							<!-- test that long form IRS and fixed and floating legs have same start date -->
							<xsl:variable name="fixedStartDate" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:unadjustedDate)"/>
							<xsl:variable name="floatStartDate" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:unadjustedDate)"/>
							<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade and ($fixedStartDate = $floatStartDate)">
								<xsl:call-template name="formatDate">
									<xsl:with-param name="date" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:unadjustedDate)"/>
								</xsl:call-template>
							</xsl:if>
							<xsl:if test="/fpml:SWDML/fpml:swShortFormTrade//fpml:adjustedEffectiveDate">
								<xsl:call-template name="formatDate">
									<xsl:with-param name="date" select="string(/fpml:SWDML/fpml:swShortFormTrade//fpml:adjustedEffectiveDate)"/>
								</xsl:call-template>
							</xsl:if>
						</xsl:when>
						<xsl:when test="$productType='OIS'">
							<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade or /fpml:SWDML/fpml:swShortFormTrade//fpml:adjustedEffectiveDate">
								<xsl:call-template name="formatDate">
									<xsl:with-param name="date">
										<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:adjustedEffectiveDate"/>
										<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:unadjustedDate"/>
									</xsl:with-param>
								</xsl:call-template>
							</xsl:if>
						</xsl:when>
						<xsl:when test="$productType='FRA'">
							<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade">
								<xsl:call-template name="formatDate">
									<xsl:with-param name="date" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:fra/fpml:adjustedEffectiveDate)"/>
								</xsl:call-template>
							</xsl:if>
						</xsl:when>
						<xsl:when test="$productType='CapFloor'">
							<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:unadjustedDate">
								<xsl:call-template name="formatDate">
									<xsl:with-param name="date" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:unadjustedDate)"/>
								</xsl:call-template>
							</xsl:if>
							<xsl:if test="/fpml:SWDML/fpml:swShortFormTrade//fpml:adjustedEffectiveDate">
								<xsl:call-template name="formatDate">
									<xsl:with-param name="date" select="string(/fpml:SWDML/fpml:swShortFormTrade//fpml:adjustedEffectiveDate)"/>
								</xsl:call-template>
							</xsl:if>
						</xsl:when>
						<xsl:when test="$productType='Offline Trade Rates'">
							<xsl:call-template name="formatDate">
								<xsl:with-param name="date" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:effectiveDate)"/>
							</xsl:call-template>
						</xsl:when>
						<xsl:when test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
							<!-- test that long form Single Currency Basis Swap or Cross Currency Basis Swap and floatingLeg and floatingLeg2 have same start date -->
							<xsl:variable name="floatingStartDate" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:unadjustedDate)"/>
							<xsl:variable name="floating2StartDate" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:unadjustedDate)"/>
							<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade and ($floatingStartDate = $floating2StartDate)">
								<xsl:call-template name="formatDate">
									<xsl:with-param name="date" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:unadjustedDate)"/>
								</xsl:call-template>
							</xsl:if>
							<xsl:if test="/fpml:SWDML/fpml:swShortFormTrade//fpml:adjustedEffectiveDate">
								<xsl:call-template name="formatDate">
									<xsl:with-param name="date" select="string(/fpml:SWDML/fpml:swShortFormTrade//fpml:adjustedEffectiveDate)"/>
								</xsl:call-template>
							</xsl:if>
						</xsl:when>
					</xsl:choose>
				</xsl:variable>
				<xsl:value-of select="$startDate"/>
			</StartDate>
			<FirstFixedPeriodStartDate>
				<xsl:variable name="firstFixedPeriodStartDate">
					<xsl:if test="$productType='IRS' or $productType='Swaption' or $productType='ZCInflationSwap' or $productType='Cross Currency IRS'">
						<xsl:variable name="fixedStartDate" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:unadjustedDate)"/>
						<xsl:variable name="floatStartDate" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:unadjustedDate)"/>
						<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade and ($fixedStartDate != $floatStartDate)">
							<xsl:call-template name="formatDate">
								<xsl:with-param name="date" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:unadjustedDate)"/>
							</xsl:call-template>
						</xsl:if>
					</xsl:if>
				</xsl:variable>
				<xsl:value-of select="$firstFixedPeriodStartDate"/>
			</FirstFixedPeriodStartDate>
			<FirstFloatPeriodStartDate>
				<xsl:variable name="firstFloatPeriodStartDate">
					<xsl:choose>
						<xsl:when test="$productType='IRS' or $productType='Swaption' or $productType='ZCInflationSwap'">
							<xsl:variable name="fixedStartDate" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:unadjustedDate)"/>
							<xsl:variable name="floatStartDate" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:unadjustedDate)"/>
							<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade and ($fixedStartDate != $floatStartDate)">
								<xsl:call-template name="formatDate">
									<xsl:with-param name="date" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:unadjustedDate)"/>
								</xsl:call-template>
							</xsl:if>
						</xsl:when>
						<xsl:when test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
							<xsl:variable name="floatingStartDate" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:unadjustedDate)"/>
							<xsl:variable name="floating2StartDate" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:unadjustedDate)"/>
							<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade and ($floatingStartDate != $floating2StartDate)">
								<xsl:call-template name="formatDate">
									<xsl:with-param name="date" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:unadjustedDate)"/>
								</xsl:call-template>
							</xsl:if>
						</xsl:when>
					</xsl:choose>
				</xsl:variable>
				<xsl:value-of select="$firstFloatPeriodStartDate"/>
			</FirstFloatPeriodStartDate>
			<FirstFloatPeriodStartDate_2>
				<xsl:variable name="firstFloatPeriodStartDate_2">
					<xsl:choose>
						<xsl:when test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
							<xsl:variable name="floatingStartDate" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:unadjustedDate)"/>
							<xsl:variable name="floating2StartDate" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:unadjustedDate)"/>
							<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade and ($floatingStartDate != $floating2StartDate)">
								<xsl:call-template name="formatDate">
									<xsl:with-param name="date" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:unadjustedDate)"/>
								</xsl:call-template>
							</xsl:if>
						</xsl:when>
						<xsl:when test="$productType='Cross Currency IRS'">
							<xsl:variable name="fixedStartDate" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:unadjustedDate)"/>
							<xsl:variable name="floating2StartDate" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:unadjustedDate)"/>
							<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade and ($fixedStartDate != $floating2StartDate)">
								<xsl:call-template name="formatDate">
									<xsl:with-param name="date" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:unadjustedDate)"/>
								</xsl:call-template>
							</xsl:if>
						</xsl:when>
					</xsl:choose>
				</xsl:variable>
				<xsl:value-of select="$firstFloatPeriodStartDate_2"/>
			</FirstFloatPeriodStartDate_2>
			<EndDate>
				<xsl:variable name="endDate">
					<xsl:choose>
						<xsl:when test="$productType='IRS' or $productType='OIS' or $productType='Swaption' or $productType='ZCInflationSwap' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
							<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade or /fpml:SWDML/fpml:swShortFormTrade//fpml:swUnadjustedTerminationDate">
								<xsl:call-template name="formatDate">
									<xsl:with-param name="date">
										<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swUnadjustedTerminationDate"/>
										<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:terminationDate/fpml:unadjustedDate"/>
									</xsl:with-param>
								</xsl:call-template>
							</xsl:if>
						</xsl:when>
						<xsl:when test="$productType='FRA'">
							<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade">
								<xsl:call-template name="formatDate">
									<xsl:with-param name="date" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:fra/fpml:adjustedTerminationDate)"/>
								</xsl:call-template>
							</xsl:if>
						</xsl:when>
						<xsl:when test="$productType='CapFloor'">
							<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade or /fpml:SWDML/fpml:swShortFormTrade//fpml:swUnadjustedTerminationDate">
								<xsl:call-template name="formatDate">
									<xsl:with-param name="date">
										<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swUnadjustedTerminationDate"/>
										<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodDates/fpml:terminationDate/fpml:unadjustedDate"/>
									</xsl:with-param>
								</xsl:call-template>
							</xsl:if>
						</xsl:when>
						<xsl:when test="$productType='Offline Trade Rates'">
							<xsl:call-template name="formatDate">
								<xsl:with-param name="date" select="string(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:terminationDate)"/>
							</xsl:call-template>
						</xsl:when>
					</xsl:choose>
				</xsl:variable>
				<xsl:value-of select="$endDate"/>
			</EndDate>
			<FixedPaymentFreq>
				<xsl:choose>
					<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade and (($productType='IRS') or ($productType='Swaption') or ($productType='OIS'))">
						<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swFixedPaymentFrequency/fpml:periodMultiplier"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swFixedPaymentFrequency/fpml:period"/>
					</xsl:when>
					<xsl:when test="$productType='IRS' or $productType='OIS' or $productType='Swaption' or $productType='ZCInflationSwap' or $productType='Cross Currency IRS'">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:paymentDates/fpml:paymentFrequency/fpml:periodMultiplier"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:paymentDates/fpml:paymentFrequency/fpml:period"/>
					</xsl:when>
					<xsl:when test="$productType='Offline Trade Rates'">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swLegDetails[position()=$offlinefixedLeg]/fpml:paymentFrequency/fpml:periodMultiplier"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swLegDetails[position()=$offlinefixedLeg]/fpml:paymentFrequency/fpml:period"/>
					</xsl:when>
				</xsl:choose>
			</FixedPaymentFreq>
			<FixedPaymentFreq_2>
				<xsl:if test="$productType='Offline Trade Rates'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swLegDetails[position()=$offlinefixedLeg2]/fpml:paymentFrequency/fpml:periodMultiplier"/>
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swLegDetails[position()=$offlinefixedLeg2]/fpml:paymentFrequency/fpml:period"/>
				</xsl:if>
			</FixedPaymentFreq_2>
			<FloatPaymentFreq>
				<xsl:choose>
					<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade">
						<xsl:choose>
							 <xsl:when test="$productType='IRS' or $productType='Swaption'">
								<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swFloatPaymentFrequency/fpml:periodMultiplier"/>
								<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swFloatPaymentFrequency/fpml:period"/>
							</xsl:when>
							<xsl:when test="$productType='Single Currency Basis Swap'">
								<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swFloatingRateCalculation[position()=$floatingLeg]/fpml:swFloatPaymentFrequency/fpml:periodMultiplier"/>
								<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swFloatingRateCalculation[position()=$floatingLeg]/fpml:swFloatPaymentFrequency/fpml:period"/>
							</xsl:when>
						</xsl:choose>
					</xsl:when>
					<xsl:when test="$productType='IRS' or $productType='OIS' or $productType='ZCInflationSwap' or $productType = 'Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:paymentDates/fpml:paymentFrequency/fpml:periodMultiplier"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:paymentDates/fpml:paymentFrequency/fpml:period"/>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:paymentFrequency/fpml:periodMultiplier"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:paymentFrequency/fpml:period"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:paymentDates/fpml:paymentFrequency/fpml:periodMultiplier"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:paymentDates/fpml:paymentFrequency/fpml:period"/>
					</xsl:when>
					<xsl:when test="$productType='Offline Trade Rates'">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swLegDetails[position()=$offlinefloatingLeg]/fpml:paymentFrequency/fpml:periodMultiplier"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swLegDetails[position()=$offlinefloatingLeg]/fpml:paymentFrequency/fpml:period"/>
					</xsl:when>
				</xsl:choose>
			</FloatPaymentFreq>
			<FloatPaymentFreq_2>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:paymentDates/fpml:paymentFrequency/fpml:periodMultiplier"/>
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:paymentDates/fpml:paymentFrequency/fpml:period"/>
					<!-- swShortFormTrade for Single Currency Basis Swap -->
					<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swFloatingRateCalculation[position()=$floatingLeg2]/fpml:swFloatPaymentFrequency/fpml:periodMultiplier"/>
					<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swFloatingRateCalculation[position()=$floatingLeg2]/fpml:swFloatPaymentFrequency/fpml:period"/>
				</xsl:if>
				<xsl:if test="$productType='Offline Trade Rates'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swLegDetails[position()=$offlinefloatingLeg2]/fpml:paymentFrequency/fpml:periodMultiplier"/>
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swLegDetails[position()=$offlinefloatingLeg2]/fpml:paymentFrequency/fpml:period"/>
				</xsl:if>
			</FloatPaymentFreq_2>
			<FloatRollFreq>
				<!-- Since Roll Freq is read only on template for OIS no need to populate this element for OIS -->
				<xsl:choose>
					<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade and (($productType='IRS') or ($productType='Swaption'))">
						<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swRollFrequency/fpml:periodMultiplier"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swRollFrequency/fpml:period"/>
					</xsl:when>
					<xsl:when test="$productType='IRS' or $productType='ZCInflationSwap' or $productType = 'Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:periodMultiplier"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:period"/>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:periodMultiplier"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:period"/>
					</xsl:when>
				</xsl:choose>
			</FloatRollFreq>
			<FloatRollFreq_2>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:periodMultiplier"/>
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:period"/>
				</xsl:if>
			</FloatRollFreq_2>
			<RollsType>
				<xsl:choose>
					<xsl:when test="$productType='IRS' or $productType='ZCInflationSwap' or $productType='OIS' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
						<xsl:variable name="rollConvention">
							<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:rollConvention"/>
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:rollConvention"/>
						</xsl:variable>
						<xsl:choose>
							<xsl:when test="starts-with($rollConvention,'IMM')">IMM</xsl:when>
							<xsl:otherwise>Standard</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:variable name="rollConvention">
							<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:rollConvention"/>
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:rollConvention"/>
						</xsl:variable>
						<xsl:choose>
							<xsl:when test="starts-with($rollConvention,'IMM')">IMM</xsl:when>
							<xsl:otherwise>Standard</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
				</xsl:choose>
			</RollsType>
			<RollsMethod>
				<xsl:if test="$productType='IRS' and ($currency='AUD' or $currency='NZD')">
					<xsl:variable name="rollConvention">
						<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:rollConvention"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:rollConvention"/>
					</xsl:variable>
					<xsl:choose>
						<xsl:when test="starts-with($rollConvention,'IMM') and string-length($rollConvention)=6">
							<xsl:value-of select="substring($rollConvention,4,3)"/>
						</xsl:when>
						<xsl:when test="$rollConvention='IMM'">CME</xsl:when>
					</xsl:choose>
				</xsl:if>
			</RollsMethod>
			<RollDay>
				<xsl:if test="$productType='IRS' or $productType='ZCInflationSwap' or $productType='OIS' or $productType='Swaption' or $productType='CapFloor' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:choose>
						<xsl:when test="$productType='CapFloor'">
							<xsl:variable name="rollConvention">
								<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:rollConvention"/>
								<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:rollConvention"/>
							</xsl:variable>
							<xsl:choose>
								<xsl:when test="starts-with($rollConvention,'IMM')">IMM</xsl:when>
								<xsl:otherwise>
									<xsl:value-of select="$rollConvention"/>
								</xsl:otherwise>
							</xsl:choose>
						</xsl:when>
						<xsl:otherwise>
							<xsl:variable name="rollConvention">
								<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:rollConvention"/>
								<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:rollConvention"/>
							</xsl:variable>
							<xsl:choose>
								<xsl:when test="starts-with($rollConvention,'IMM')">IMM</xsl:when>
								<xsl:otherwise>
									<xsl:value-of select="$rollConvention"/>
								</xsl:otherwise>
							</xsl:choose>
						</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</RollDay>
			<MonthEndRolls>
				<xsl:if test="$productType='IRS' or $productType='OIS' or $productType='Swaption' or $productType='ZCInflationSwap' or $productType='CapFloor' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:variable name="rollConvention">
						<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:rollConvention"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:rollConvention"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:rollConvention"/>
					</xsl:variable>
					<xsl:value-of select="string(boolean($rollConvention='EOM'))"/>
				</xsl:if>
			</MonthEndRolls>
			<FirstPeriodStartDate/>
			<FirstPaymentDate/>
			<LastRegularPaymentDate/>
			<FixedRate>
				<xsl:choose>
					<xsl:when test="$productType='IRS' or $productType='OIS' or $productType='Swaption' or $productType='ZCInflationSwap' or $productType='Cross Currency IRS'">
						<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:fixedRate"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:fixedRateSchedule/fpml:initialValue"/>
					</xsl:when>
					<xsl:when test="$productType='FRA'">
						<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swFraParameters/fpml:fixedRate"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:fra/fpml:fixedRate"/>
					</xsl:when>
					<xsl:when test="$productType='Offline Trade Rates'">
						<xsl:variable name="OfflineProductType" select="string(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swOfflineProductType)"/>
						<xsl:choose>
							<xsl:when test="$OfflineProductType='FRA' or $OfflineProductType='Cap' or $OfflineProductType='Floor' or $OfflineProductType='Swaption'">
								<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swLegDetails/fpml:fixedRate"/>
							</xsl:when>
							<xsl:otherwise>
								<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swLegDetails[position()=$offlinefixedLeg]/fpml:fixedRate"/>
							</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
				</xsl:choose>
			</FixedRate>
			<FixedRate_2>
				<xsl:if test="$productType='Offline Trade Rates'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swLegDetails[position()=$offlinefixedLeg2]/fpml:fixedRate"/>
				</xsl:if>
			</FixedRate_2>
			<initialPoints/>
			<quotationStyle/>
			<RecoveryRate/>
			<FixedSettlement/>
			<Currency>
				<xsl:value-of select="$currency"/>
			</Currency>
			<Currency_2>
				<xsl:if test="$productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule">
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:currency"/>
						</xsl:when>
						<xsl:otherwise>
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:fxLinkedNotionalSchedule/fpml:varyingNotionalCurrency"/>
						</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
				<xsl:if test="$productType='Offline Trade Rates'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swLegDetails[2]/fpml:notional/fpml:currency"/>
				</xsl:if>
			</Currency_2>
			<Notional>
				<xsl:choose>
					<xsl:when test="$productType='IRS' or $productType='OIS' or $productType='ZCInflationSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
						<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:notional/fpml:amount"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:initialValue"/>
					</xsl:when>
					<xsl:when test="$productType='FRA'">
						<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swFraParameters/fpml:notional/fpml:amount"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:fra/fpml:notional/fpml:amount"/>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:notional/fpml:amount"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:initialValue"/>
					</xsl:when>
					<xsl:when test="$productType='Cross Currency IRS'">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:initialValue"/>
					</xsl:when>
					<xsl:when test="$productType='Offline Trade Rates'">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swLegDetails[1]/fpml:notional/fpml:amount"/>
					</xsl:when>
				</xsl:choose>
			</Notional>
			<Notional_2>
				<xsl:if test="$productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:initialValue"/>
				</xsl:if>
				<xsl:if test="$productType='Offline Trade Rates'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swLegDetails[2]/fpml:notional/fpml:amount"/>
				</xsl:if>
			</Notional_2>
			<InitialNotional>
				<xsl:if test="$productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:fxLinkedNotionalSchedule/fpml:initialValue"/>
				</xsl:if>
			</InitialNotional>
			<FixedAmount>
				<xsl:choose>
					<xsl:when test="$productType='ZCInflationSwap'">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:cashflows/fpml:paymentCalculationPeriod/fpml:fixedPaymentAmount"/>
					</xsl:when>
					<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodAmount/fpml:knownAmountSchedule">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodAmount/fpml:knownAmountSchedule/fpml:initialValue"/>
					</xsl:when>
					<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade and $productType='IRS'">
						<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:fixedAmount"/>
					</xsl:when>
				</xsl:choose>
			</FixedAmount>
			<FixedAmountCurrency>
				<xsl:choose>
					<xsl:when test="$productType='ZCInflationSwap'">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:currency"/>
					</xsl:when>
					<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodAmount/fpml:knownAmountSchedule">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodAmount/fpml:knownAmountSchedule/fpml:currency"/>
					</xsl:when>
				</xsl:choose>
			</FixedAmountCurrency>
			<FixedDayBasis>
				<xsl:if test="not($productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap')">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:dayCountFraction"/>
				</xsl:if>
			</FixedDayBasis>
			<FloatDayBasis>
				<xsl:choose>
					<xsl:when test="$productType='IRS' or $productType='OIS' or $productType='ZCInflationSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:dayCountFraction"/>
					</xsl:when>
					<xsl:when test="$productType='FRA'">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:fra/fpml:dayCountFraction"/>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:dayCountFraction"/>
					</xsl:when>
				</xsl:choose>
			</FloatDayBasis>
			<FloatDayBasis_2>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:dayCountFraction"/>
				</xsl:if>
			</FloatDayBasis_2>
			<FixedConvention>
				<xsl:if test="not($productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap')">
					<xsl:value-of select="substring(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:paymentDates/fpml:paymentDatesAdjustments/fpml:businessDayConvention,1,4)"/>
				</xsl:if>
			</FixedConvention>
			<FixedCalcPeriodDatesConvention>
				<xsl:if test="$productType='OIS'">
					<xsl:value-of select="substring (/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodDates/fpml:calculationPeriodDatesAdjustments/fpml:businessDayConvention,1,4)"/>
				</xsl:if>
			</FixedCalcPeriodDatesConvention>
			<FixedTerminationDateConvention>
				<xsl:if test="$productType='IRS' or $productType='OIS' or $productType='Swaption' or $productType='Cross Currency IRS'">
					<xsl:value-of select="substring(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodDates/fpml:terminationDate/fpml:dateAdjustments/fpml:businessDayConvention,1,4)"/>
				</xsl:if>
			</FixedTerminationDateConvention>
			<FloatConvention>
				<xsl:choose>
					<xsl:when test="$productType='IRS' or $productType='OIS' or $productType='ZCInflationSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
						<xsl:value-of select="substring(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:paymentDates/fpml:paymentDatesAdjustments/fpml:businessDayConvention,1,4)"/>
					</xsl:when>
					<xsl:when test="$productType='FRA'">
						<xsl:value-of select="substring(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:fra/fpml:paymentDate/fpml:dateAdjustments/fpml:businessDayConvention,1,4)"/>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:value-of select="substring(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:paymentDates/fpml:paymentDatesAdjustments/fpml:businessDayConvention,1,4)"/>
					</xsl:when>
				</xsl:choose>
			</FloatConvention>
			<FloatCalcPeriodDatesConvention>
				<xsl:if test="$productType='OIS'">
					<xsl:value-of select="substring(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:calculationPeriodDatesAdjustments/fpml:businessDayConvention,1,4)"/>
				</xsl:if>
			</FloatCalcPeriodDatesConvention>
			<FloatTerminationDateConvention>
				<xsl:if test="$productType='IRS' or $productType='OIS' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
					<xsl:value-of select="substring(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:terminationDate/fpml:dateAdjustments/fpml:businessDayConvention,1,4)"/>
				</xsl:if>
			</FloatTerminationDateConvention>
			<FloatConvention_2>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'  or $productType='Cross Currency IRS'">
					<xsl:value-of select="substring(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:paymentDates/fpml:paymentDatesAdjustments/fpml:businessDayConvention,1,4)"/>
				</xsl:if>
			</FloatConvention_2>
			<FloatTerminationDateConvention_2>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'  or $productType='Cross Currency IRS'">
					<xsl:value-of select="substring(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodDates/fpml:terminationDate/fpml:dateAdjustments/fpml:businessDayConvention,1,4)"/>
				</xsl:if>
			</FloatTerminationDateConvention_2>
			<FloatingRateIndex>
				<xsl:choose>
					<xsl:when test="$productType='IRS' or $productType='OIS' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
						<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:floatingRateIndex"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:floatingRateIndex"/>
					</xsl:when>
					<xsl:when test="$productType='ZCInflationSwap'">
						<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swFloatingRateIndex"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:inflationRateCalculation/fpml:floatingRateIndex"/>
					</xsl:when>
					<xsl:when test="$productType='FRA'">
						<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swFraParameters/fpml:floatingRateIndex"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:fra/fpml:floatingRateIndex"/>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:floatingRateIndex"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:floatingRateIndex"/>
					</xsl:when>
					<xsl:when test="$productType='Single Currency Basis Swap'">
						<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade/fpml:swBasisSwapParameters/fpml:swFloatingRateCalculation[position()=$floatingLeg]/fpml:floatingRateIndex"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:floatingRateIndex"/>
					</xsl:when>
					<xsl:when test="$productType='Offline Trade Rates'">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swLegDetails[position()=$offlinefloatingLeg]/fpml:floatingRateIndex"/>
					</xsl:when>
				</xsl:choose>
			</FloatingRateIndex>
			<FloatingRateIndex_2>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'  or $productType='Cross Currency IRS'">
					<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade/fpml:swBasisSwapParameters/fpml:swFloatingRateCalculation[position()=$floatingLeg2]/fpml:floatingRateIndex"/>
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:floatingRateIndex"/>
				</xsl:if>
				<xsl:if test="$productType='Offline Trade Rates'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swLegDetails[position()=$offlinefloatingLeg2]/fpml:floatingRateIndex"/>
				</xsl:if>
			</FloatingRateIndex_2>
			<InflationLag>
				<xsl:if test="$productType='ZCInflationSwap'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:inflationRateCalculation/fpml:inflationLag/fpml:periodMultiplier"/>
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:inflationRateCalculation/fpml:inflationLag/fpml:period"/>
					<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swInflationLag/fpml:periodMultiplier"/>
					<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swInflationLag/fpml:period"/>
				</xsl:if>
			</InflationLag>
			<IndexSource>
				<xsl:if test="$productType='ZCInflationSwap'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:inflationRateCalculation/fpml:indexSource"/>
					<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swIndexSource"/>
				</xsl:if>
			</IndexSource>
			<InterpolationMethod>
				<xsl:if test="$productType='ZCInflationSwap'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:inflationRateCalculation/fpml:interpolationMethod"/>
					<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swInterpolationMethod"/>
				</xsl:if>
			</InterpolationMethod>
			<InitialIndexLevel>
				<xsl:if test="$productType='ZCInflationSwap'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:inflationRateCalculation/fpml:initialIndexLevel"/>
					<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swInitialIndexLevel"/>
				</xsl:if>
			</InitialIndexLevel>
			<RelatedBond>
				<xsl:if test="$productType='ZCInflationSwap'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:additionalTerms/fpml:bondReference/fpml:bond/fpml:instrumentId"/>
					<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swRelatedBond"/>
				</xsl:if>
			</RelatedBond>
			<IndexTenor1>
				<xsl:choose>
					<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade">
						<xsl:choose>
							 <xsl:when test="$productType='IRS' or $productType='Swaption'">
								<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swStubIndexTenor[1]/fpml:periodMultiplier"/>
								<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swStubIndexTenor[1]/fpml:period"/>
							</xsl:when>
							<xsl:when test="$productType='Single Currency Basis Swap'">
								<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swFloatingRateCalculation[position()=$floatingLeg]/fpml:swStubIndexTenor[1]/fpml:periodMultiplier"/>
								<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swFloatingRateCalculation[position()=$floatingLeg]/fpml:swStubIndexTenor[1]/fpml:period"/>
							</xsl:when>
						</xsl:choose>
					</xsl:when>
					<xsl:when test="$productType='FRA'">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:fra/fpml:indexTenor[1]/fpml:periodMultiplier"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:fra/fpml:indexTenor[1]/fpml:period"/>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:indexTenor/fpml:periodMultiplier"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:indexTenor/fpml:period"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:indexTenor/fpml:periodMultiplier"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:indexTenor/fpml:period"/>
					</xsl:when>
					<xsl:when test="$productType='IRS' and /fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:initialStub and /fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:finalStub">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:initialStub/fpml:floatingRate[1]/fpml:indexTenor/fpml:periodMultiplier"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:initialStub/fpml:floatingRate[1]/fpml:indexTenor/fpml:period"/>
					</xsl:when>
					<xsl:when test="$productType='IRS' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[1]/fpml:indexTenor/fpml:periodMultiplier"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[1]/fpml:indexTenor/fpml:period"/>
					</xsl:when>
					<xsl:when test="$productType='Offline Trade Rates'">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swLegDetails[position()=$offlinefloatingLeg]/fpml:indexTenor/fpml:periodMultiplier"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swLegDetails[position()=$offlinefloatingLeg]/fpml:indexTenor/fpml:period"/>
					</xsl:when>
				</xsl:choose>
			</IndexTenor1>
			<IndexTenor1_2>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[1]/fpml:indexTenor/fpml:periodMultiplier"/>
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[1]/fpml:indexTenor/fpml:period"/>
				</xsl:if>
				<!-- swShortFormTrade for Single Currency Basis Swap -->
				<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swFloatingRateCalculation[position()=$floatingLeg]/fpml:swStubIndexTenor[2]/fpml:periodMultiplier"/>
				<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swFloatingRateCalculation[position()=$floatingLeg]/fpml:swStubIndexTenor[2]/fpml:period"/>
				<xsl:if test="$productType='Offline Trade Rates'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swLegDetails[position()=$offlinefloatingLeg2]/fpml:indexTenor/fpml:periodMultiplier"/>
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swLegDetails[position()=$offlinefloatingLeg2]/fpml:indexTenor/fpml:period"/>
				</xsl:if>
			</IndexTenor1_2>
			<LinearInterpolation>
				<xsl:choose>
					<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade and $productType='FRA'">
						<xsl:value-of select="string(boolean(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:fra/fpml:indexTenor[2]))"/>
					</xsl:when>
					<xsl:when test="$productType='IRS' and /fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:initialStub and /fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:finalStub and /fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:initialStub/fpml:floatingRate[1]">
						<xsl:value-of select="string(boolean(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:initialStub/fpml:floatingRate[2]))"/>
					</xsl:when>
					<xsl:when test="($productType='IRS' or $productType='ZCInflationSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap') and /fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[1]">
						<xsl:value-of select="string(boolean(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[2]))"/>
					</xsl:when>
				</xsl:choose>
			</LinearInterpolation>
			<LinearInterpolation_2>
				<xsl:if test="($productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'  or $productType='Cross Currency IRS') and /fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[1]">
					<xsl:value-of select="string(boolean(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[2]))"/>
				</xsl:if>
			</LinearInterpolation_2>
			<IndexTenor2>
				<xsl:choose>
					<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade">
							<xsl:choose>
								<xsl:when test=" $productType='IRS' or $productType='Swaption'">
									<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swStubIndexTenor[2]/fpml:periodMultiplier"/>
									<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swStubIndexTenor[2]/fpml:period"/>
								</xsl:when>
								<xsl:when test=" $productType='Single Currency Basis Swap'">
									<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swFloatingRateCalculation[position()=$floatingLeg2]/fpml:swStubIndexTenor[1]/fpml:periodMultiplier"/>
									<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swFloatingRateCalculation[position()=$floatingLeg2]/fpml:swStubIndexTenor[1]/fpml:period"/>
								</xsl:when>
							</xsl:choose>
					</xsl:when>
					<xsl:when test="$productType='FRA'">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:fra/fpml:indexTenor[2]/fpml:periodMultiplier"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:fra/fpml:indexTenor[2]/fpml:period"/>
					</xsl:when>
					<xsl:when test="$productType='IRS' and /fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:initialStub and /fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:finalStub">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:initialStub/fpml:floatingRate[2]/fpml:indexTenor/fpml:periodMultiplier"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:initialStub/fpml:floatingRate[2]/fpml:indexTenor/fpml:period"/>
					</xsl:when>
					<xsl:when test="$productType='IRS' or $productType='ZCInflationSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[2]/fpml:indexTenor/fpml:periodMultiplier"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[2]/fpml:indexTenor/fpml:period"/>
					</xsl:when>
				</xsl:choose>
			</IndexTenor2>
			<IndexTenor2_2>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'  or $productType='Cross Currency IRS'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[2]/fpml:indexTenor/fpml:periodMultiplier"/>
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[2]/fpml:indexTenor/fpml:period"/>
					<!-- swShortFormTrade for Single Currency Basis Swap -->
					<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swFloatingRateCalculation[position()=$floatingLeg2]/fpml:swStubIndexTenor[2]/fpml:periodMultiplier"/>
					<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swFloatingRateCalculation[position()=$floatingLeg2]/fpml:swStubIndexTenor[2]/fpml:period"/>
				</xsl:if>
			</IndexTenor2_2>
			<InitialInterpolationIndex>
				<xsl:choose>
					<xsl:when test="count(/fpml:SWDML/fpml:swShortFormTrade//fpml:swStubFloatingRateIndex)=2 and /fpml:SWDML/fpml:swShortFormTrade//fpml:swStubFloatingRateIndex[1] != /fpml:SWDML/fpml:swShortFormTrade//fpml:swStubFloatingRateIndex[2] and (($productType='IRS') or ($productType='Swaption'))">
						<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swStubFloatingRateIndex[1]"/>
					</xsl:when>
					<xsl:when test="$productType='CapFloor' and count(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:stubCalculationPeriodAmount//fpml:floatingRate)=2 and /fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:stubCalculationPeriodAmount//fpml:floatingRate[1]/fpml:floatingRateIndex != /fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:stubCalculationPeriodAmount//fpml:floatingRate[2]/fpml:floatingRateIndex">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:stubCalculationPeriodAmount//fpml:floatingRate[1]/fpml:floatingRateIndex"/>			
					</xsl:when>
					<xsl:when test="$productType='IRS' and /fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:initialStub and /fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:finalStub and count(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/initialStub/fpml:floatingRate)=2 and /fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/initialStub/fpml:floatingRate[1]/fpml:floatingRateIndex != /fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/initialStub/fpml:floatingRate[2]/fpml:floatingRateIndex">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/initialStub/fpml:floatingRate[1]/fpml:floatingRateIndex"/>
					</xsl:when>
					<xsl:when test="($productType='IRS' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap') and count(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount//fpml:floatingRate)=2 and /fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[1]/fpml:floatingRateIndex != /fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[2]/fpml:floatingRateIndex">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[1]/fpml:floatingRateIndex"/>			
					</xsl:when>
				</xsl:choose>
			</InitialInterpolationIndex>
			<InitialInterpolationIndex_2>
				<xsl:choose>
					<xsl:when test="$productType='Cross Currency IRS' and count(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount//fpml:floatingRate)=2 and /fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[1]/fpml:floatingRateIndex != /fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[2]/fpml:floatingRateIndex">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[1]/fpml:floatingRateIndex"/>
					</xsl:when>
					<xsl:when test="($productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap') and count(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:stubCalculationPeriodAmount//fpml:floatingRate)=2 and /fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[1]/fpml:floatingRateIndex != /fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[2]/fpml:floatingRateIndex">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:stubCalculationPeriodAmount//fpml:floatingRate[1]/fpml:floatingRateIndex"/>			
					</xsl:when>
				</xsl:choose>
			</InitialInterpolationIndex_2>
			<SpreadOverIndex>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade and ($productType='IRS' or $productType='ZCInflationSwap' or $productType='CapFloor' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap')">
					<!-- not applicable for OIS -->
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:spreadSchedule/fpml:initialValue">
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:spreadSchedule/fpml:initialValue"/>
						</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:spreadSchedule/fpml:initialValue">
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:spreadSchedule/fpml:initialValue"/>
						</xsl:when>
						<xsl:otherwise>0</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</SpreadOverIndex>
			<SpreadOverIndex_2>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade and ($productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS')">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:spreadSchedule/fpml:initialValue">
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:spreadSchedule/fpml:initialValue"/>
						</xsl:when>
						<xsl:otherwise>0</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</SpreadOverIndex_2>
			<FirstFixingRate>
				<xsl:if test="$productType='IRS' or $productType='ZCInflationSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
					<!-- not applicable for OIS -->
					<!-- stubRate if present takes precedence over initialRate -->
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:initialStub/fpml:stubRate">
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:initialStub/fpml:stubRate"/>
						</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:initialRate">
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:initialRate"/>
						</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade//fpml:swIrsParameters/fpml:initialRate">
							<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swIrsParameters/fpml:initialRate"/>
						</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade/fpml:swBasisSwapParameters/fpml:swFloatingRateCalculation[position()=$floatingLeg]/fpml:initialRate">
							<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade/fpml:swBasisSwapParameters/fpml:swFloatingRateCalculation[position()=$floatingLeg]/fpml:initialRate"/>
						</xsl:when>
					</xsl:choose>
				</xsl:if>
			</FirstFixingRate>
			<FirstFixingRate_2>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'  or $productType='Cross Currency IRS'">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:stubCalculationPeriodAmount/fpml:initialStub/fpml:stubRate">
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:stubCalculationPeriodAmount/fpml:initialStub/fpml:stubRate"/>
						</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:initialRate">
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:initialRate"/>
						</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade/fpml:swBasisSwapParameters/fpml:swFloatingRateCalculation[position()=$floatingLeg2]/fpml:initialRate">
							<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade/fpml:swBasisSwapParameters/fpml:swFloatingRateCalculation[position()=$floatingLeg2]/fpml:initialRate"/>
						</xsl:when>
					</xsl:choose>
				</xsl:if>
			</FirstFixingRate_2>
			<FixingDaysOffset>
				<xsl:choose>
					<xsl:when test="$productType='IRS' or $productType='OIS' or $productType='ZCInflationSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:resetDates/fpml:fixingDates/fpml:periodMultiplier"/>
					</xsl:when>
					<xsl:when test="$productType='FRA'">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:fra/fpml:fixingDateOffset/fpml:periodMultiplier"/>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:resetDates/fpml:fixingDates/fpml:periodMultiplier"/>
					</xsl:when>
				</xsl:choose>
			</FixingDaysOffset>
			<FixingDaysOffset_2>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'  or $productType='Cross Currency IRS'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:resetDates/fpml:fixingDates/fpml:periodMultiplier"/>
				</xsl:if>
			</FixingDaysOffset_2>
			<FixingHolidayCentres>
				<xsl:choose>
					<xsl:when test="$productType='IRS'  or $productType='OIS' or $productType='ZCInflationSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
						<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:resetDates/fpml:fixingDates/fpml:businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:when>
					<xsl:when test="$productType='FRA'">
						<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:fra/fpml:fixingDateOffset/fpml:businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:resetDates/fpml:fixingDates/fpml:businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:when>
				</xsl:choose>
			</FixingHolidayCentres>
			<FixingHolidayCentres_2>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'  or $productType='Cross Currency IRS'">
					<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:resetDates/fpml:fixingDates/fpml:businessCenters">
						<xsl:sort select="."/>
					</xsl:apply-templates>
				</xsl:if>
			</FixingHolidayCentres_2>
			<ResetInArrears>
				<xsl:choose>
					<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade and ($productType='IRS' or $productType='ZCInflationSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap')">
						<xsl:value-of select="string(boolean(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:resetDates[fpml:resetRelativeTo='CalculationPeriodEndDate']))"/>
					</xsl:when>
					<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade and $productType='CapFloor'">
						<xsl:value-of select="string(boolean(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:resetDates[fpml:resetRelativeTo='CalculationPeriodEndDate']))"/>
					</xsl:when>
				</xsl:choose>
			</ResetInArrears>
			<ResetInArrears_2>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade and ($productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS')">
					<xsl:value-of select="string(boolean(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:resetDates[fpml:resetRelativeTo='CalculationPeriodEndDate']))"/>
				</xsl:if>
			</ResetInArrears_2>
			<FirstFixingDifferent>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade and ($productType='IRS' or $productType='ZCInflationSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap')">
					<xsl:value-of select="string(boolean(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:resetDates/fpml:initialFixingDate))"/>
				</xsl:if>
			</FirstFixingDifferent>
			<FirstFixingDifferent_2>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade and ($productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS')">
					<xsl:value-of select="string(boolean(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:resetDates/fpml:initialFixingDate))"/>
				</xsl:if>
			</FirstFixingDifferent_2>
			<FirstFixingDaysOffset>
				<xsl:if test="$productType='IRS' or $productType='Swaption' or $productType='ZCInflationSwap' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:resetDates/fpml:initialFixingDate/fpml:periodMultiplier"/>
				</xsl:if>
			</FirstFixingDaysOffset>
			<FirstFixingDaysOffset_2>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'  or $productType='Cross Currency IRS'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:resetDates/fpml:initialFixingDate/fpml:periodMultiplier"/>
				</xsl:if>
			</FirstFixingDaysOffset_2>
			<FirstFixingHolidayCentres>
				<xsl:if test="$productType='IRS' or $productType='Swaption' or $productType='ZCInflationSwap' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
					<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:resetDates/fpml:initialFixingDate">
						<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:resetDates/fpml:initialFixingDate/fpml:businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:if>
				</xsl:if>
			</FirstFixingHolidayCentres>
			<FirstFixingHolidayCentres_2>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'  or $productType='Cross Currency IRS'">
					<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:resetDates/fpml:initialFixingDate">
						<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:resetDates/fpml:initialFixingDate/fpml:businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:if>
				</xsl:if>
			</FirstFixingHolidayCentres_2>
			<PaymentHolidayCentres>
				<xsl:choose>
					<xsl:when test="$productType='IRS' or $productType='ZCInflationSwap' or $productType='OIS' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
						<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:paymentDates/fpml:paymentDatesAdjustments/fpml:businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:when>
					<xsl:when test="$productType='FRA'">
						<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:fra/fpml:paymentDate/fpml:dateAdjustments/fpml:businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:paymentDates/fpml:paymentDatesAdjustments/fpml:businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:when>
					<xsl:when test="$productType='Cross Currency IRS'">
						<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:paymentDates/fpml:paymentDatesAdjustments/fpml:businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:when>
				</xsl:choose>
			</PaymentHolidayCentres>
			<PaymentHolidayCentres_2>
				<xsl:choose>
					<xsl:when test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'  or $productType='Cross Currency IRS'">
						<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:paymentDates/fpml:paymentDatesAdjustments/fpml:businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:when>
					<xsl:when test="$productType='Cross Currency IRS'">
						<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:paymentDates/fpml:paymentDatesAdjustments/fpml:businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:when>
					<xsl:when test="$productType='IRS'">
						<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:paymentDates/fpml:paymentDatesAdjustments/fpml:businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:when>
				</xsl:choose>
			</PaymentHolidayCentres_2>
			<PaymentLag>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade">
					<xsl:choose>
						<xsl:when test="$productType='IRS' or  $productType='OIS' or $productType='Swaption' or $productType='CapFloor' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
							<xsl:choose>
								<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:paymentDates/fpml:paymentDaysOffset">
									<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:paymentDates/fpml:paymentDaysOffset/fpml:periodMultiplier"/>
								</xsl:when>
								<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:paymentDates/fpml:paymentDaysOffset">
									<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:paymentDates/fpml:paymentDaysOffset/fpml:periodMultiplier"/>
								</xsl:when>
								<xsl:otherwise>0</xsl:otherwise>
							</xsl:choose>
						</xsl:when>
						<xsl:when test="$productType='Cross Currency IRS'">
							<xsl:choose>
								<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:paymentDates/fpml:paymentDaysOffset">
									<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:paymentDates/fpml:paymentDaysOffset/fpml:periodMultiplier"/>
								</xsl:when>
								<xsl:otherwise>0</xsl:otherwise>
							</xsl:choose>
						</xsl:when>
					</xsl:choose>
				</xsl:if>
			</PaymentLag>
			<PaymentLag_2>
				<xsl:choose>
					<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade and ($productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'  or $productType='Cross Currency IRS')">
						<xsl:choose>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:paymentDates/fpml:paymentDaysOffset">
								<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:paymentDates/fpml:paymentDaysOffset/fpml:periodMultiplier"/>
							</xsl:when>
							<xsl:otherwise>0</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade and ($productType='Cross Currency IRS')">
						<xsl:choose>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:paymentDates/fpml:paymentDaysOffset">
								<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:paymentDates/fpml:paymentDaysOffset/fpml:periodMultiplier"/>
							</xsl:when>
							<xsl:otherwise>0</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
				</xsl:choose>
			</PaymentLag_2>
			<RollHolidayCentres>
				<xsl:choose>
					<xsl:when test="$productType='IRS' or $productType='ZCInflationSwap' or $productType='OIS' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
		      <xsl:choose>
              <xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:calculationPeriodDatesAdjustments/fpml:businessDayConvention != 'NONE'">
                <xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:calculationPeriodDatesAdjustments/fpml:businessCenters">
                <xsl:sort select="."/>
                </xsl:apply-templates>
              </xsl:when>
              <xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:terminationDate/fpml:dateAdjustments/fpml:businessDayConvention != 'NONE'">
             <xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:terminationDate/fpml:dateAdjustments/fpml:businessCenters">
            <xsl:sort select="."/>
            </xsl:apply-templates>
            </xsl:when>  
            <xsl:otherwise>
            <xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:dateAdjustments/fpml:businessCenters">
            <xsl:sort select="."/>
            </xsl:apply-templates>
            </xsl:otherwise>   
            </xsl:choose>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:choose>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodDates/fpml:calculationPeriodDatesAdjustments/fpml:businessDayConvention = 'NONE'">
								<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:paymentDates/fpml:paymentDatesAdjustments/fpml:businessCenters">
									<xsl:sort select="."/>
								</xsl:apply-templates>
							</xsl:when>
							<xsl:otherwise>
								<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodDates/fpml:calculationPeriodDatesAdjustments/fpml:businessCenters">
									<xsl:sort select="."/>
								</xsl:apply-templates>
							</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:when test="$productType='Cross Currency IRS'">
						<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodDates/fpml:calculationPeriodDatesAdjustments/fpml:businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:when>
				</xsl:choose>
			</RollHolidayCentres>
			<RollHolidayCentres_2>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
              <xsl:choose>
              <xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodDates/fpml:calculationPeriodDatesAdjustments/fpml:businessDayConvention != 'NONE'">
                <xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodDates/fpml:calculationPeriodDatesAdjustments/fpml:businessCenters">
                <xsl:sort select="."/>
                </xsl:apply-templates>
              </xsl:when>
              <xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodDates/fpml:terminationDate/fpml:dateAdjustments/fpml:businessDayConvention != 'NONE'">
             <xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodDates/fpml:terminationDate/fpml:dateAdjustments/fpml:businessCenters">
            <xsl:sort select="."/>
            </xsl:apply-templates>
            </xsl:when>  
            <xsl:otherwise>
            <xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:dateAdjustments/fpml:businessCenters">
            <xsl:sort select="."/>
            </xsl:apply-templates>
            </xsl:otherwise>   
            </xsl:choose>
			</xsl:if>
			<xsl:if test="$productType='IRS'">
                <xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodDates/fpml:calculationPeriodDatesAdjustments/fpml:businessCenters">
					<xsl:sort select="."/>
                </xsl:apply-templates>
            </xsl:if>	
			</RollHolidayCentres_2>
			<AdjustFixedStartDate>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade">
					<xsl:if test="$productType='IRS' or $productType='ZCInflationSwap' or $productType='OIS' or $productType='Swaption' or $productType='Cross Currency IRS'">
						<xsl:variable name="effDateBusDayConv" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:dateAdjustments/fpml:businessDayConvention)"/>
						<xsl:choose>
							<xsl:when test="$effDateBusDayConv='NONE'">false</xsl:when>
							<xsl:otherwise>true</xsl:otherwise>
						</xsl:choose>
					</xsl:if>
				</xsl:if>
			</AdjustFixedStartDate>
			<AdjustFloatStartDate>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade">
					<xsl:choose>
						<xsl:when test="$productType='IRS' or $productType='ZCInflationSwap' or $productType='OIS' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
							<xsl:variable name="effDateBusDayConv" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:dateAdjustments/fpml:businessDayConvention)"/>
							<xsl:choose>
								<xsl:when test="$effDateBusDayConv='NONE'">false</xsl:when>
								<xsl:otherwise>true</xsl:otherwise>
							</xsl:choose>
						</xsl:when>
						<xsl:when test="$productType='CapFloor'">
							<xsl:variable name="effDateBusDayConv" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:dateAdjustments/fpml:businessDayConvention)"/>
							<xsl:choose>
								<xsl:when test="$effDateBusDayConv='NONE'">false</xsl:when>
								<xsl:otherwise>true</xsl:otherwise>
							</xsl:choose>
						</xsl:when>
					</xsl:choose>
				</xsl:if>
			</AdjustFloatStartDate>
			<AdjustFloatStartDate_2>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade and ($productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS')">
					<xsl:variable name="effDateBusDayConv2" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:dateAdjustments/fpml:businessDayConvention)"/>
					<xsl:choose>
						<xsl:when test="$effDateBusDayConv2='NONE'">false</xsl:when>
						<xsl:otherwise>true</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</AdjustFloatStartDate_2>
			<AdjustRollEnd>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade">
					<xsl:if test="$productType='IRS' or $productType='ZCInflationSwap' or $productType='OIS' or $productType='Swaption' or $productType='Cross Currency IRS'">
						<xsl:variable name="fixedCalcPeriodBusDayConv" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodDates/fpml:calculationPeriodDatesAdjustments/fpml:businessDayConvention)"/>
						<xsl:choose>
							<xsl:when test="$fixedCalcPeriodBusDayConv='NONE'">false</xsl:when>
							<xsl:otherwise>true</xsl:otherwise>
						</xsl:choose>
					</xsl:if>
				</xsl:if>
			</AdjustRollEnd>
			<AdjustFloatRollEnd>
                   <xsl:choose>
                    <xsl:when test="$productType='IRS' or $productType='OIS' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency IRS' or $productType='Cross Currency Basis Swap'">
                    <xsl:choose>
                    <xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:calculationPeriodDatesAdjustments/fpml:businessDayConvention = 'NONE'">false</xsl:when>
                    <xsl:otherwise>true</xsl:otherwise>
                    </xsl:choose>
                    </xsl:when>
				    <xsl:when test="$productType='CapFloor'">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodDates/fpml:calculationPeriodDatesAdjustments/fpml:businessDayConvention = 'NONE'">false</xsl:when>
						<xsl:otherwise>true</xsl:otherwise>
					</xsl:choose>
				     </xsl:when>
                    </xsl:choose>
			</AdjustFloatRollEnd>
            <AdjustFloatRollEnd_2>
                    <xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
                    <xsl:choose>
                    <xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodDates/fpml:calculationPeriodDatesAdjustments/fpml:businessDayConvention = 'NONE'">false</xsl:when>
                      <xsl:otherwise>true</xsl:otherwise>
                </xsl:choose>
                </xsl:if>
                </AdjustFloatRollEnd_2>
			<AdjustFixedFinalRollEnd>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade">
					<xsl:if test="$productType='IRS' or $productType='ZCInflationSwap' or $productType='OIS' or $productType='Swaption' or $productType='Cross Currency IRS'">
						<xsl:variable name="termDateBusDayConv" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodDates/fpml:terminationDate/fpml:dateAdjustments/fpml:businessDayConvention)"/>
						<xsl:choose>
							<xsl:when test="$termDateBusDayConv='NONE'">false</xsl:when>
							<xsl:otherwise>true</xsl:otherwise>
						</xsl:choose>
					</xsl:if>
				</xsl:if>
			</AdjustFixedFinalRollEnd>
			<AdjustFinalRollEnd>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade">
					<xsl:choose>
						<xsl:when test="$productType='IRS' or $productType='ZCInflationSwap' or $productType='OIS' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
							<xsl:variable name="termDateBusDayConv" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:terminationDate/fpml:dateAdjustments/fpml:businessDayConvention)"/>
							<xsl:choose>
								<xsl:when test="$termDateBusDayConv='NONE'">false</xsl:when>
								<xsl:otherwise>true</xsl:otherwise>
							</xsl:choose>
						</xsl:when>
						<xsl:when test="$productType='CapFloor'">
							<xsl:variable name="termDateBusDayConv" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodDates/fpml:terminationDate/fpml:dateAdjustments/fpml:businessDayConvention)"/>
							<xsl:choose>
								<xsl:when test="$termDateBusDayConv='NONE'">false</xsl:when>
								<xsl:otherwise>true</xsl:otherwise>
							</xsl:choose>
						</xsl:when>
					</xsl:choose>
				</xsl:if>
			</AdjustFinalRollEnd>
			<AdjustFinalRollEnd_2>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade and ($productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS')">
					<xsl:variable name="termDateBusDayConv2" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodDates/fpml:terminationDate/fpml:dateAdjustments/fpml:businessDayConvention)"/>
					<xsl:choose>
						<xsl:when test="$termDateBusDayConv2='NONE'">false</xsl:when>
						<xsl:otherwise>true</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</AdjustFinalRollEnd_2>
			<CompoundingMethod>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade">
					<xsl:choose>
						<xsl:when test="$productType='IRS' or $productType='ZCInflationSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
							<!-- not applicable for OIS -->
							<xsl:variable name="compoundingMethod" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:compoundingMethod)"/>
							<xsl:choose>
								<xsl:when test="$compoundingMethod='Flat'">F</xsl:when>
								<!-- Flat -->
								<xsl:when test="$compoundingMethod='Straight'">S</xsl:when>
								<!-- Straight -->
								<xsl:when test="$compoundingMethod='SpreadExclusive'">E</xsl:when>
								<!-- Spread Exclusive -->
								<xsl:otherwise>N</xsl:otherwise>
							</xsl:choose>
						</xsl:when>
						<xsl:when test="$productType='CapFloor'">
							<xsl:variable name="compoundingMethod" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:compoundingMethod)"/>
							<xsl:choose>
								<xsl:when test="$compoundingMethod='Flat'">F</xsl:when>
								<!-- Flat  -->
								<xsl:when test="$compoundingMethod='Straight'">S</xsl:when>
								<!-- Straight  -->
								<xsl:when test="$compoundingMethod='SpreadExclusive'">E</xsl:when>
								<!-- Spread Exclusive -->
								<xsl:otherwise>N</xsl:otherwise>
							</xsl:choose>
						</xsl:when>
					</xsl:choose>
				</xsl:if>
				<xsl:if test="/fpml:SWDML/fpml:swShortFormTrade and (($productType='IRS') or ($productType='Swaption'))">
					<xsl:variable name="compoundingMethod" select="string(/fpml:SWDML/fpml:swShortFormTrade//fpml:swCompoundingMethod)"/>
					<xsl:choose>
						<xsl:when test="$compoundingMethod='Flat'">F</xsl:when>
						<!-- Flat -->
						<xsl:when test="$compoundingMethod='Straight'">S</xsl:when>
						<!-- Straight -->
						<xsl:when test="$compoundingMethod='SpreadExclusive'">E</xsl:when>
						<!-- Spread Exclusive -->
						<xsl:when test="$compoundingMethod='None'">N</xsl:when>
						<!--Bugzilla 46843 - If compoundingMethod not provided in short form, set to N when roll frequency = floating payment frequency-->
						<xsl:otherwise>
							<xsl:if test="/fpml:SWDML/fpml:swShortFormTrade//fpml:swFloatPaymentFrequency and /fpml:SWDML/fpml:swShortFormTrade//fpml:swRollFrequency">
								<xsl:if test="(/fpml:SWDML/fpml:swShortFormTrade//fpml:swFloatPaymentFrequency/fpml:periodMultiplier=/fpml:SWDML/fpml:swShortFormTrade//fpml:swRollFrequency/fpml:periodMultiplier) and (/fpml:SWDML/fpml:swShortFormTrade//fpml:swFloatPaymentFrequency/fpml:period=/fpml:SWDML/fpml:swShortFormTrade//fpml:swRollFrequency/fpml:period)">N</xsl:if>
							</xsl:if>
						</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
					<xsl:if test="/fpml:SWDML/fpml:swShortFormTrade and ($productType='Single Currency Basis Swap')">
					<xsl:variable name="compoundingMethod" select="string(/fpml:SWDML/fpml:swShortFormTrade//fpml:swFloatingRateCalculation[position()=$floatingLeg]/fpml:swCompoundingMethod)"/>
					<xsl:choose>
						<xsl:when test="$compoundingMethod='Flat'">F</xsl:when>
						<!-- Flat -->
						<xsl:when test="$compoundingMethod='Straight'">S</xsl:when>
						<!-- Straight -->
						<xsl:when test="$compoundingMethod='SpreadExclusive'">E</xsl:when>
						<!-- Spread Exclusive -->
						<xsl:when test="$compoundingMethod='None'">N</xsl:when>
						<xsl:otherwise>N</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</CompoundingMethod>
			<CompoundingMethod_2>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade and ($productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS')">
					<xsl:variable name="compoundingMethod" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:compoundingMethod)"/>
					<xsl:choose>
						<xsl:when test="$compoundingMethod='Flat'">F</xsl:when>
						<!-- Flat  -->
						<xsl:when test="$compoundingMethod='Straight'">S</xsl:when>
						<!-- Straight -->
						<xsl:when test="$compoundingMethod='SpreadExclusive'">E</xsl:when>
						<!-- Spread Exclusive -->
						<xsl:otherwise>N</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
				<xsl:if test="/fpml:SWDML/fpml:swShortFormTrade and ($productType='Single Currency Basis Swap')">
					<xsl:variable name="compoundingMethod" select="string(/fpml:SWDML/fpml:swShortFormTrade//fpml:swFloatingRateCalculation[position()=$floatingLeg2]/fpml:swCompoundingMethod)"/>
					<xsl:choose>
						<xsl:when test="$compoundingMethod='Flat'">F</xsl:when>
						<!-- Flat -->
						<xsl:when test="$compoundingMethod='Straight'">S</xsl:when>
						<!-- Straight -->
						<xsl:when test="$compoundingMethod='SpreadExclusive'">E</xsl:when>
						<!-- Spread Exclusive -->
						<xsl:when test="$compoundingMethod='None'">N</xsl:when>
						<xsl:otherwise>N</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</CompoundingMethod_2>
			<AveragingMethod>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade and $productType='Single Currency Basis Swap'">
					<xsl:variable name="averagingMethod" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:averagingMethod)"/>
					<xsl:choose>
						<xsl:when test="$averagingMethod='Unweighted'">U</xsl:when>
						<xsl:when test="$averagingMethod='Weighted'">W</xsl:when>
						<xsl:otherwise>N</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</AveragingMethod>
			<AveragingMethod_2>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade and $productType='Single Currency Basis Swap'">
					<xsl:variable name="averagingMethod2" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:averagingMethod)"/>
					<xsl:choose>
						<xsl:when test="$averagingMethod2='Unweighted'">U</xsl:when>
						<xsl:when test="$averagingMethod2='Weighted'">W</xsl:when>
						<xsl:otherwise>N</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</AveragingMethod_2>
			<FloatingRateMultiplier>
				<xsl:if test="$productType='Single Currency Basis Swap'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:floatingRateMultiplierSchedule/fpml:initialValue"/>
					<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade/fpml:swBasisSwapParameters/fpml:swFloatingRateCalculation[position()=$floatingLeg]/fpml:swFloatingRateMultiplier"/>
				</xsl:if>
			</FloatingRateMultiplier>
			<FloatingRateMultiplier_2>
				<xsl:if test="$productType='Single Currency Basis Swap'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:floatingRateMultiplierSchedule/fpml:initialValue"/>
					<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade/fpml:swBasisSwapParameters/fpml:swFloatingRateCalculation[position()=$floatingLeg2]/fpml:swFloatingRateMultiplier"/>
				</xsl:if>
			</FloatingRateMultiplier_2>
			<DesignatedMaturity>
				<xsl:choose>
					<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade  and ($productType='IRS' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap')">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:indexTenor/fpml:periodMultiplier"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:indexTenor/fpml:period"/>
					</xsl:when>
					<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade and $productType='Single Currency Basis Swap'">
						<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade/fpml:swBasisSwapParameters/fpml:swFloatingRateCalculation[position()=$floatingLeg]/fpml:indexTenor/fpml:periodMultiplier"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade/fpml:swBasisSwapParameters/fpml:swFloatingRateCalculation[position()=$floatingLeg]/fpml:indexTenor/fpml:period"/>
					</xsl:when>
				</xsl:choose>
			</DesignatedMaturity>
			<DesignatedMaturity_2>
				<xsl:choose>
					<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade  and ($productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS')">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:indexTenor/fpml:periodMultiplier"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:indexTenor/fpml:period"/>
					</xsl:when>
					<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade and $productType='Single Currency Basis Swap'">
						<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade/fpml:swBasisSwapParameters/fpml:swFloatingRateCalculation[position()=$floatingLeg2]/fpml:indexTenor/fpml:periodMultiplier"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade/fpml:swBasisSwapParameters/fpml:swFloatingRateCalculation[position()=$floatingLeg2]/fpml:indexTenor/fpml:period"/>
					</xsl:when>
				</xsl:choose>
			</DesignatedMaturity_2>
			<ResetFreq>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade and $productType='Single Currency Basis Swap'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:resetDates/fpml:resetFrequency/fpml:periodMultiplier"/>
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:resetDates/fpml:resetFrequency/fpml:period"/>
				</xsl:if>
			</ResetFreq>
			<ResetFreq_2>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade and $productType='Single Currency Basis Swap'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:resetDates/fpml:resetFrequency/fpml:periodMultiplier"/>
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:resetDates/fpml:resetFrequency/fpml:period"/>
				</xsl:if>
			</ResetFreq_2>
			<WeeklyRollConvention>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade  and $productType='Single Currency Basis Swap'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:resetDates/fpml:resetFrequency/fpml:weeklyRollConvention"/>
				</xsl:if>
			</WeeklyRollConvention>
			<WeeklyRollConvention_2>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade  and $productType='Single Currency Basis Swap'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:resetDates/fpml:resetFrequency/fpml:weeklyRollConvention"/>
				</xsl:if>
			</WeeklyRollConvention_2>
			<RateCutOffDays>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade  and $productType='Single Currency Basis Swap'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:resetDates/fpml:rateCutOffDaysOffset/fpml:periodMultiplier"/>
				</xsl:if>
			</RateCutOffDays>
			<RateCutOffDays_2>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade  and $productType='Single Currency Basis Swap'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:resetDates/fpml:rateCutOffDaysOffset/fpml:periodMultiplier"/>
				</xsl:if>
			</RateCutOffDays_2>
			<InitialExchange>
				<xsl:if test="$productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:value-of select="string(boolean(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:principalExchanges/fpml:initialExchange='true'))"/>
				</xsl:if>
			</InitialExchange>
			<FinalExchange>
				<xsl:if test="$productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:value-of select="string(boolean(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:principalExchanges/fpml:finalExchange='true'))"/>
				</xsl:if>
			</FinalExchange>
			<MarkToMarket>
				<xsl:if test="$productType='Cross Currency Basis Swap'  or $productType='Cross Currency IRS'">
					<xsl:value-of select="string(boolean(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:fxLinkedNotionalSchedule))"/>
				</xsl:if>
			</MarkToMarket>
			<IntermediateExchange>
				<xsl:if test="$productType='Cross Currency IRS'">
					<xsl:value-of select="string(boolean(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:principalExchanges/fpml:intermediateExchange='true'))"/>
				</xsl:if>
				<xsl:if test="$productType='Cross Currency Basis Swap'">
				        <xsl:choose>
                                              <xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:principalExchanges/fpml:intermediateExchange">
                                                <xsl:value-of select="string(boolean(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:principalExchanges/fpml:intermediateExchange='true'))"/>
                                              </xsl:when>
                                              <xsl:otherwise>
                                                <xsl:value-of select="string(boolean(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:fxLinkedNotionalSchedule))"/>
                                              </xsl:otherwise>
                                        </xsl:choose>
				</xsl:if>
			</IntermediateExchange>
			<MTMRateSource>
				<xsl:if test="$productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:fxLinkedNotionalSchedule/fpml:fxSpotRateSource/fpml:primaryRateSource/fpml:rateSource"/>
				</xsl:if>
			</MTMRateSource>
			<MTMRateSourcePage>
				<xsl:if test="$productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:fxLinkedNotionalSchedule/fpml:fxSpotRateSource/fpml:primaryRateSource/fpml:rateSourcePage"/>
				</xsl:if>
			</MTMRateSourcePage>
			<MTMFixingDate>
				<xsl:if test="$productType='Cross Currency Basis Swap'  or $productType='Cross Currency IRS'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:fxLinkedNotionalSchedule/fpml:varyingNotionalFixingDates/fpml:periodMultiplier"/>
				</xsl:if>
			</MTMFixingDate>
			<MTMFixingHolidayCentres>
				<xsl:if test="$productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:fxLinkedNotionalSchedule">
						<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:fxLinkedNotionalSchedule/fpml:varyingNotionalFixingDates/fpml:businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:if>
				</xsl:if>
			</MTMFixingHolidayCentres>
			<MTMFixingTime>
				<xsl:if test="$productType='Cross Currency Basis Swap'  or $productType='Cross Currency IRS'">
					<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:fxLinkedNotionalSchedule">
						<xsl:call-template name="formatTime">
							<xsl:with-param name="time" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:fxLinkedNotionalSchedule/fpml:fxSpotRateSource/fpml:fixingTime/fpml:hourMinuteTime)"/>
						</xsl:call-template>
					</xsl:if>
				</xsl:if>
			</MTMFixingTime>
			<MTMLocation>
				<xsl:if test="$productType='Cross Currency Basis Swap'  or $productType='Cross Currency IRS'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:fxLinkedNotionalSchedule/fpml:fxSpotRateSource/fpml:fixingTime/fpml:businessCenter"/>
				</xsl:if>
			</MTMLocation>
			<MTMCutoffTime>
				<xsl:if test="$productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swFxCutoffTime">
						<xsl:call-template name="formatTime">
							<xsl:with-param name="time" select="string(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swFxCutoffTime/fpml:hourMinuteTime)"/>
						</xsl:call-template>
					</xsl:if>
				</xsl:if>
			</MTMCutoffTime>
			<CalculationPeriodDays>
				<xsl:choose>
					<xsl:when test="$productType='FRA'">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:fra/fpml:calculationPeriodNumberOfDays"/>
					</xsl:when>
					<xsl:when test="$productType='IRS' and $referenceCurrency='BRL'">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swFutureValue/fpml:calculationPeriodNumberOfDays"/>
					</xsl:when>
				</xsl:choose>
			</CalculationPeriodDays>
			<FraDiscounting>
				<xsl:if test="$productType='FRA'">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:fra[fpml:fraDiscounting='ISDA']">true</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:fra[fpml:fraDiscounting='NONE']">false</xsl:when>
						<xsl:otherwise>???</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</FraDiscounting>
			<HasBreak>
				<xsl:if test="$productType='IRS' or  $productType='ZCInflationSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='CapFloor' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS' or $productType='OIS'">
					<!-- not applicable for OIS -->
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade//fpml:swEarlyTerminationProvision">true</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swEarlyTerminationProvision">true</xsl:when>
						<xsl:otherwise>false</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</HasBreak>
			<BreakFromSwap>
				<xsl:if test="$productType='IRS' or $productType='ZCInflationSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='CapFloor' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS' or $productType='OIS'">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swEarlyTerminationProvision/fpml:swBreakFirstDate[@offsetFromSwapEffectiveDate='true']">true</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade//fpml:swEarlyTerminationProvision/fpml:swBreakFirstDate[@offsetFromSwapEffectiveDate='true']">true</xsl:when>
						<xsl:otherwise>false</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</BreakFromSwap>
			<BreakOverride>
				<xsl:if test="$productType='IRS' or $productType='ZCInflationSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='CapFloor' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS' or $productType='OIS'">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swEarlyTerminationProvision/fpml:swBreakOverrideFirstDate">true</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade//fpml:swEarlyTerminationProvision/fpml:swBreakOverrideFirstDate">true</xsl:when>
						<xsl:otherwise>false</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</BreakOverride>
			<BreakCalculationMethod>
				<xsl:if test="$productType='IRS' or$productType='ZCInflationSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='CapFloor' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS' or $productType='OIS'">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swEarlyTerminationProvision/fpml:swBreakCalculationMethod='Adjust To Coupon Dates'">Adjusted</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade//fpml:swEarlyTerminationProvision/fpml:swBreakCalculationMethod='Adjust To Coupon Dates'">Adjusted</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swEarlyTerminationProvision/fpml:swBreakCalculationMethod='Straight Calendar Dates'">Unadjusted</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade//fpml:swEarlyTerminationProvision/fpml:swBreakCalculationMethod='Straight Calendar Dates'">Unadjusted</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swEarlyTerminationProvision/fpml:swBreakCalculationMethod='ISDA Standard Method'">Standard</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade//fpml:swEarlyTerminationProvision/fpml:swBreakCalculationMethod='ISDA Standard Method'">Standard</xsl:when>
						<xsl:otherwise>Standard</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</BreakCalculationMethod>
			<BreakFirstDateTenor>
				<xsl:if test="$productType='IRS' or $productType='ZCInflationSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='CapFloor' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS' or $productType='OIS'">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade//fpml:swEarlyTerminationProvision/fpml:swBreakFirstDate">
							<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swEarlyTerminationProvision/fpml:swBreakFirstDate/fpml:periodMultiplier"/>
							<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swEarlyTerminationProvision/fpml:swBreakFirstDate/fpml:period"/>
						</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swEarlyTerminationProvision/fpml:swBreakFirstDate">
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swEarlyTerminationProvision/fpml:swBreakFirstDate/fpml:periodMultiplier"/>
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swEarlyTerminationProvision/fpml:swBreakFirstDate/fpml:period"/>
						</xsl:when>
					</xsl:choose>
				</xsl:if>
			</BreakFirstDateTenor>
			<BreakFrequency>
				<xsl:if test="$productType='IRS' or $productType='ZCInflationSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='CapFloor' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS' or $productType='OIS'">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade//fpml:swEarlyTerminationProvision/fpml:swBreakFrequency">
							<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swEarlyTerminationProvision/fpml:swBreakFrequency/fpml:periodMultiplier"/>
							<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swEarlyTerminationProvision/fpml:swBreakFrequency/fpml:period"/>
						</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swEarlyTerminationProvision/fpml:swBreakFrequency">
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swEarlyTerminationProvision/fpml:swBreakFrequency/fpml:periodMultiplier"/>
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swEarlyTerminationProvision/fpml:swBreakFrequency/fpml:period"/>
						</xsl:when>
					</xsl:choose>
				</xsl:if>
			</BreakFrequency>
			<!-- OM = Optional - Mutual; M = Mandatory; OUM = Optional - Unilateral My Option; OUO = Optional - Unilateral Other Party Option -->
			<BreakOptionA>
				<xsl:if test="$productType='IRS' or $productType='ZCInflationSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS' or $productType='OIS'">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade//fpml:swEarlyTerminationProvision">OM</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision/fpml:mandatoryEarlyTermination">M</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination">
							<xsl:choose>
								<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination/fpml:singlePartyOption/fpml:buyerPartyReference[@href=$partyA]">OUM</xsl:when>
								<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination/fpml:singlePartyOption/fpml:buyerPartyReference[@href=$partyB]">OUO</xsl:when>
								<xsl:otherwise>OM</xsl:otherwise>
							</xsl:choose>
						</xsl:when>
					</xsl:choose>
				</xsl:if>
				<xsl:if test="$productType='CapFloor'">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade//fpml:swEarlyTerminationProvision">OM</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision/fpml:mandatoryEarlyTermination">M</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination">
							<xsl:choose>
								<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination/fpml:singlePartyOption/fpml:buyerPartyReference[@href=$partyA]">OUM</xsl:when>
								<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination/fpml:singlePartyOption/fpml:buyerPartyReference[@href=$partyB]">OUO</xsl:when>
								<xsl:otherwise>OM</xsl:otherwise>
							</xsl:choose>
						</xsl:when>
					</xsl:choose>
				</xsl:if>
			</BreakOptionA>
			<BreakDate>
				<xsl:if test="$productType='IRS' or $productType='ZCInflationSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS' or $productType='OIS'">
					<xsl:if test="//fpml:SWDML/fpml:swShortFormTrade//fpml:swEarlyTerminationProvision/fpml:swBreakOverrideFirstDate">
						<xsl:call-template name="formatDate">
							<xsl:with-param name="date" select="string(/fpml:SWDML/fpml:swShortFormTrade//fpml:swEarlyTerminationProvision/fpml:swBreakOverrideFirstDate)"/>
						</xsl:call-template>
					</xsl:if>
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision">
							<xsl:call-template name="formatDate">
								<xsl:with-param name="date">
									<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision/fpml:mandatoryEarlyTermination/fpml:mandatoryEarlyTerminationDate/fpml:unadjustedDate"/>
									<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination/fpml:cashSettlement/fpml:cashSettlementPaymentDate/fpml:adjustableDates/fpml:unadjustedDate[1]"/>
									<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination/fpml:cashSettlement/fpml:cashSettlementPaymentDate/fpml:businessDateRange/fpml:unadjustedFirstDate"/>
								</xsl:with-param>
							</xsl:call-template>
						</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swEarlyTerminationProvision/fpml:swBreakOverrideFirstDate">
							<xsl:call-template name="formatDate">
								<xsl:with-param name="date">
									<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swEarlyTerminationProvision/fpml:swBreakOverrideFirstDate"/>
								</xsl:with-param>
							</xsl:call-template>
						</xsl:when>
					</xsl:choose>
				</xsl:if>
				<xsl:if test="$productType='CapFloor'">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision">
							<xsl:call-template name="formatDate">
								<xsl:with-param name="date">
									<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision/fpml:mandatoryEarlyTermination/fpml:mandatoryEarlyTerminationDate/fpml:unadjustedDate"/>
									<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination/fpml:cashSettlement/fpml:cashSettlementPaymentDate/fpml:adjustableDates/fpml:unadjustedDate[1]"/>
									<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination/fpml:cashSettlement/fpml:cashSettlementPaymentDate/fpml:businessDateRange/fpml:unadjustedFirstDate"/>
								</xsl:with-param>
							</xsl:call-template>
						</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swEarlyTerminationProvision/fpml:swBreakOverrideFirstDate">
							<xsl:call-template name="formatDate">
								<xsl:with-param name="date">
									<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swEarlyTerminationProvision/fpml:swBreakOverrideFirstDate"/>
								</xsl:with-param>
							</xsl:call-template>
						</xsl:when>
					</xsl:choose>
				</xsl:if>
			</BreakDate>
			<BreakExpirationDate>
				<xsl:if test="$productType='IRS' or $productType='ZCInflationSwap' or $productType='Swaption' or $productType= 'Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS' or $productType='OIS'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination//fpml:expirationDate/fpml:relativeDate/fpml:periodMultiplier"/>
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination/fpml:bermudaExercise/fpml:bermudaExerciseDates/fpml:relativeDates/fpml:periodMultiplier"/>
				</xsl:if>
				<xsl:if test="$productType='CapFloor'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination//fpml:expirationDate/fpml:relativeDate/fpml:periodMultiplier"/>
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination/fpml:bermudaExercise/fpml:bermudaExerciseDates/fpml:relativeDates/fpml:periodMultiplier"/>
				</xsl:if>
			</BreakExpirationDate>
			<BreakEarliestTime>
				<xsl:if test="$productType='IRS' or $productType='ZCInflationSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS' or $productType='OIS'">
					<xsl:if test="//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination">
						<xsl:call-template name="formatTime">
							<xsl:with-param name="time" select="string(//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination//fpml:earliestExerciseTime/fpml:hourMinuteTime)"/>
						</xsl:call-template>
					</xsl:if>
				</xsl:if>
				<xsl:if test="$productType='CapFloor'">
					<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination">
						<xsl:call-template name="formatTime">
							<xsl:with-param name="time" select="string(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination//fpml:earliestExerciseTime/fpml:hourMinuteTime)"/>
						</xsl:call-template>
					</xsl:if>
				</xsl:if>
			</BreakEarliestTime>
			<BreakLatestTime/>
			<BreakCalcAgentA>
				<xsl:if test="$productType='IRS' or $productType='ZCInflationSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS' or $productType='OIS'">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision/fpml:mandatoryEarlyTermination">
							<xsl:choose>
								<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision/fpml:mandatoryEarlyTermination/fpml:calculationAgent/fpml:calculationAgentParty[.='AsSpecifiedInMasterAgreement']">As Specified in Master Agreement</xsl:when>
								<xsl:when test="count(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision/fpml:mandatoryEarlyTermination/fpml:calculationAgent/fpml:calculationAgentPartyReference)=2">Joint</xsl:when>
								<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision/fpml:mandatoryEarlyTermination/fpml:calculationAgent/fpml:calculationAgentPartyReference[@href=$partyA]">My Entity</xsl:when>
								<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision/fpml:mandatoryEarlyTermination/fpml:calculationAgent/fpml:calculationAgentPartyReference[@href=$partyB]">Other Entity</xsl:when>
							</xsl:choose>
						</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination">
							<xsl:choose>
								<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination/fpml:calculationAgent/fpml:calculationAgentParty[.='AsSpecifiedInMasterAgreement']">As Specified in Master Agreement</xsl:when>
								<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination/fpml:calculationAgent/fpml:calculationAgentParty[.='NonExercisingParty']">Non-Exercising Party</xsl:when>
								<xsl:when test="count(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination/fpml:calculationAgent/fpml:calculationAgentPartyReference)=2">Joint</xsl:when>
								<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination/fpml:calculationAgent/fpml:calculationAgentPartyReference[@href=$partyA]">My Entity</xsl:when>
								<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination/fpml:calculationAgent/fpml:calculationAgentPartyReference[@href=$partyB]">Other Entity</xsl:when>
							</xsl:choose>
						</xsl:when>
					</xsl:choose>
				</xsl:if>
				<xsl:if test="$productType='CapFloor'">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision/fpml:mandatoryEarlyTermination">
							<xsl:choose>
								<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision/fpml:mandatoryEarlyTermination/fpml:calculationAgent/fpml:calculationAgentParty[.='AsSpecifiedInMasterAgreement']">As Specified in Master Agreement</xsl:when>
								<xsl:when test="count(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision/fpml:mandatoryEarlyTermination/fpml:calculationAgent/fpml:calculationAgentPartyReference)=2">Joint</xsl:when>
								<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision/fpml:mandatoryEarlyTermination/fpml:calculationAgent/fpml:calculationAgentPartyReference[@href=$partyA]">My Entity</xsl:when>
								<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision/fpml:mandatoryEarlyTermination/fpml:calculationAgent/fpml:calculationAgentPartyReference[@href=$partyB]">Other Entity</xsl:when>
							</xsl:choose>
						</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination">
							<xsl:choose>
								<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination/fpml:calculationAgent/fpml:calculationAgentParty[.='AsSpecifiedInMasterAgreement']">As Specified in Master Agreement</xsl:when>
								<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination/fpml:calculationAgent/fpml:calculationAgentParty[.='NonExercisingParty']">Non-Exercising Party</xsl:when>
								<xsl:when test="count(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination/fpml:calculationAgent/fpml:calculationAgentPartyReference)=2">Joint</xsl:when>
								<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination/fpml:calculationAgent/fpml:calculationAgentPartyReference[@href=$partyA]">My Entity</xsl:when>
								<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination/fpml:calculationAgent/fpml:calculationAgentPartyReference[@href=$partyB]">Other Entity</xsl:when>
							</xsl:choose>
						</xsl:when>
					</xsl:choose>
				</xsl:if>
			</BreakCalcAgentA>
			<BreakExpiryTime>
				<xsl:if test="$productType='IRS' or $productType='ZCInflationSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS' or $productType='OIS'">
					<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination">
						<xsl:call-template name="formatTime">
							<xsl:with-param name="time" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination//fpml:expirationTime/fpml:hourMinuteTime)"/>
						</xsl:call-template>
					</xsl:if>
				</xsl:if>
				<xsl:if test="$productType='CapFloor'">
					<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination">
						<xsl:call-template name="formatTime">
							<xsl:with-param name="time" select="string(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination//fpml:expirationTime/fpml:hourMinuteTime)"/>
						</xsl:call-template>
					</xsl:if>
				</xsl:if>
			</BreakExpiryTime>
			<BreakCashSettleCcy>
				<xsl:if test="$productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swCrossCurrencyMethod/fpml:cashSettlementCurrency"/>
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination/fpml:cashSettlement/fpml:cashPriceMethod/fpml:cashSettlementCurrency"/>
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination/fpml:cashSettlement/fpml:cashPriceAlternateMethod/fpml:cashSettlementCurrency"/>
				</xsl:if>
			</BreakCashSettleCcy>
			<BreakLocation>
				<xsl:if test="$productType='IRS' or $productType='ZCInflationSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS' or $productType='OIS'">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination">
							<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination//fpml:earliestExerciseTime/fpml:businessCenter"/>
						</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision/fpml:mandatoryEarlyTermination">
							<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision/fpml:mandatoryEarlyTermination/fpml:cashSettlement/fpml:cashSettlementValuationTime/fpml:businessCenter"/>
						</xsl:when>
					</xsl:choose>
				</xsl:if>
				<xsl:if test="$productType='CapFloor'">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination">
							<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination//fpml:earliestExerciseTime/fpml:businessCenter"/>
						</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision/fpml:mandatoryEarlyTermination">
							<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision/fpml:mandatoryEarlyTermination/fpml:cashSettlement/fpml:cashSettlementValuationTime/fpml:businessCenter"/>
						</xsl:when>
					</xsl:choose>
				</xsl:if>
			</BreakLocation>
			<BreakHolidayCentre>
				<xsl:if test="$productType='IRS' or $productType='ZCInflationSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS' or $productType='OIS'">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination">
							<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination/fpml:europeanExercise/fpml:expirationDate/fpml:relativeDate/fpml:businessCenters"/>
							<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination/fpml:bermudaExercise/fpml:bermudaExerciseDates/fpml:relativeDates/fpml:businessCenters"/>
							<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination/fpml:americanExercise/fpml:expirationDate/fpml:relativeDate/fpml:businessCenters"/>
						</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision/fpml:mandatoryEarlyTermination">
							<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision/fpml:mandatoryEarlyTermination/fpml:cashSettlement/fpml:cashSettlementValuationDate/fpml:businessCenters"/>
						</xsl:when>
					</xsl:choose>
				</xsl:if>
				<xsl:if test="$productType='CapFloor'">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination">
							<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination/fpml:europeanExercise/fpml:expirationDate/fpml:relativeDate/fpml:businessCenters"/>
							<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination/fpml:bermudaExercise/fpml:bermudaExerciseDates/fpml:relativeDates/fpml:businessCenters"/>
							<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision/fpml:optionalEarlyTermination/fpml:americanExercise/fpml:expirationDate/fpml:relativeDate/fpml:businessCenters"/>
						</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision/fpml:mandatoryEarlyTermination">
							<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision/fpml:mandatoryEarlyTermination/fpml:cashSettlement/fpml:cashSettlementValuationDate/fpml:businessCenters"/>
						</xsl:when>
					</xsl:choose>
				</xsl:if>
			</BreakHolidayCentre>
			<BreakSettlement>
				<xsl:if test="$productType='IRS' or $productType='ZCInflationSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS' or $productType='OIS'">
					<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision//fpml:cashSettlement">
						<xsl:choose>
							<xsl:when test="//fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision//fpml:cashSettlement/fpml:cashPriceMethod">Cash Price</xsl:when>
							<xsl:when test="//fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision//fpml:cashSettlement/fpml:cashPriceAlternateMethod">Cash Price - Alternate Method</xsl:when>
							<xsl:when test="//fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision//fpml:cashSettlement/fpml:parYieldCurveAdjustedMethod">Par Yield Curve - Adjusted</xsl:when>
							<xsl:when test="//fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision//fpml:cashSettlement/fpml:zeroCouponYieldAdjustedMethod">Zero Coupon Yield - Adjusted</xsl:when>
							<xsl:when test="//fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision//fpml:cashSettlement/fpml:parYieldCurveUnadjustedMethod">Par Yield Curve - Unadjusted</xsl:when>
						</xsl:choose>
					</xsl:if>
				</xsl:if>
				<xsl:if test="$productType='CapFloor'">
					<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision//fpml:cashSettlement">
						<xsl:choose>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision//fpml:cashSettlement/fpml:cashPriceMethod">Cash Price</xsl:when>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision//fpml:cashSettlement/fpml:cashPriceAlternateMethod">Cash Price - Alternate Method</xsl:when>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision//fpml:cashSettlement/fpml:parYieldCurveAdjustedMethod">Par Yield Curve - Adjusted</xsl:when>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision//fpml:cashSettlement/fpml:zeroCouponYieldAdjustedMethod">Zero Coupon Yield - Adjusted</xsl:when>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision//fpml:cashSettlement/parYieldCurveUnadjustedMethod">Par Yield Curve - Unadjusted</xsl:when>
						</xsl:choose>
					</xsl:if>
				</xsl:if>
				<xsl:if test="$productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swCrossCurrencyMethod">
						<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swCrossCurrencyMethod">Cross Currency Method</xsl:if>
					</xsl:if>
				</xsl:if>
			</BreakSettlement>
			<BreakValuationDate>
				<xsl:if test="$productType='IRS' or $productType='ZCInflationSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS' or $productType='OIS'">
					<xsl:value-of select="//fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision//fpml:cashSettlement/fpml:cashSettlementValuationDate/fpml:periodMultiplier"/>
				</xsl:if>
				<xsl:if test="$productType='CapFloor'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision//fpml:cashSettlementValuationDate/fpml:periodMultiplier"/>
				</xsl:if>
			</BreakValuationDate>
			<BreakValuationTime>
				<xsl:if test="$productType='IRS' or $productType='ZCInflationSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS' or $productType='OIS'">
					<xsl:if test="//fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision//fpml:cashSettlement">
						<xsl:call-template name="formatTime">
							<xsl:with-param name="time" select="string(//fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision//fpml:cashSettlement/fpml:cashSettlementValuationTime/fpml:hourMinuteTime)"/>
						</xsl:call-template>
					</xsl:if>
				</xsl:if>
				<xsl:if test="$productType='CapFloor'">
					<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision//fpml:cashSettlement">
						<xsl:call-template name="formatTime">
							<xsl:with-param name="time" select="string(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision//fpml:cashSettlement/fpml:cashSettlementValuationTime/fpml:hourMinuteTime)"/>
						</xsl:call-template>
					</xsl:if>
				</xsl:if>
			</BreakValuationTime>
			<BreakSource>
				<xsl:if test="$productType='IRS' or  $productType='ZCInflationSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS' or $productType='OIS'">
					<xsl:if test="//fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision//fpml:cashSettlement">
						<xsl:choose>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision//fpml:cashSettlement//fpml:settlementRateSource/fpml:informationSource/fpml:rateSourcePage">
								<xsl:variable name="pageString" select="' Page '"/>
								<xsl:value-of select="//fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision//fpml:cashSettlement//fpml:settlementRateSource/fpml:informationSource/fpml:rateSource"/>
								<xsl:value-of select="$pageString"/>
								<xsl:value-of select="//fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision//fpml:cashSettlement//fpml:settlementRateSource/fpml:informationSource/fpml:rateSourcePage"/>
							</xsl:when>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision//fpml:cashSettlement//fpml:settlementRateSource/fpml:informationSource/fpml:rateSource[.='ISDA']">ISDA Source</xsl:when>
							<xsl:otherwise>Reference Banks</xsl:otherwise>
						</xsl:choose>
					</xsl:if>
				</xsl:if>
				<xsl:if test="$productType='CapFloor'">
					<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision//fpml:cashSettlement">
						<xsl:choose>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision//fpml:cashSettlement//fpml:settlementRateSource/fpml:informationSource/fpml:rateSourcePage">
								<xsl:variable name="pageString" select="' Page '"/>
								<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision//fpml:cashSettlement//fpml:settlementRateSource/fpml:informationSource/fpml:rateSource"/>
								<xsl:value-of select="$pageString"/>
								<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision//fpml:cashSettlement//fpml:settlementRateSource/fpml:informationSource/fpml:rateSourcePage"/>
							</xsl:when>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision//fpml:cashSettlement//fpml:settlementRateSource/fpml:informationSource/fpml:rateSource[.='ISDA']">ISDA Source</xsl:when>
							<xsl:otherwise>Reference Banks</xsl:otherwise>
						</xsl:choose>
					</xsl:if>
				</xsl:if>
			</BreakSource>
			<BreakReferenceBanks>
				<xsl:if test="$productType='IRS' or $productType='ZCInflationSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS' or $productType='OIS'">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision//fpml:cashSettlementReferenceBanks">
							<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision//fpml:cashSettlementReferenceBanks"/>
						</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swCrossCurrencyMethod/fpml:cashSettlementReferenceBanks">
							<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swCrossCurrencyMethod/fpml:cashSettlementReferenceBanks"/>
						</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision">Agreed on exercise</xsl:when>
						<xsl:otherwise/>
					</xsl:choose>
				</xsl:if>
				<xsl:if test="$productType='CapFloor'">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision//fpml:cashSettlementReferenceBanks">
							<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision//fpml:cashSettlementReferenceBanks"/>
						</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision">Agreed on exercise</xsl:when>
						<xsl:otherwise/>
					</xsl:choose>
				</xsl:if>
			</BreakReferenceBanks>
			<BreakQuotation>
				<xsl:if test="$productType='IRS' or $productType='ZCInflationSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS' or $productType='OIS'">
					<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision//fpml:cashSettlement//fpml:quotationRateType">
						<xsl:choose>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision//fpml:cashSettlement//fpml:quotationRateType[.='Mid']">Mid</xsl:when>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision//fpml:cashSettlement//fpml:quotationRateType[.='Bid']">Bid</xsl:when>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision//fpml:cashSettlement//fpml:quotationRateType[.='Ask']">Ask</xsl:when>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:earlyTerminationProvision//fpml:cashSettlement//fpml:quotationRateType[.='ExercisingPartyPays']">Exercising Party Pays</xsl:when>
						</xsl:choose>
					</xsl:if>
				</xsl:if>
				<xsl:if test="$productType='CapFloor'">
					<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision//fpml:cashSettlement//fpml:quotationRateType">
						<xsl:choose>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision//fpml:cashSettlement//fpml:quotationRateType[.='Mid']">Mid</xsl:when>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision//fpml:cashSettlement//fpml:quotationRateType[.='Bid']">Bid</xsl:when>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision//fpml:cashSettlement//fpml:quotationRateType[.='Ask']">Ask</xsl:when>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:earlyTerminationProvision//fpml:cashSettlement//fpml:quotationRateType[.='ExercisingPartyPays']">Exercising Party Pays</xsl:when>
						</xsl:choose>
					</xsl:if>
				</xsl:if>
				<xsl:if test="$productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swCrossCurrencyMethod">
						<xsl:choose>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swCrossCurrencyMethod//fpml:quotationRateType[.='Mid']">Mid</xsl:when>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swCrossCurrencyMethod//fpml:quotationRateType[.='Bid']">Bid</xsl:when>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swCrossCurrencyMethod//fpml:quotationRateType[.='Ask']">Ask</xsl:when>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swCrossCurrencyMethod//fpml:quotationRateType[.='ExercisingPartyPays']">Exercising Party Pays</xsl:when>
						</xsl:choose>
					</xsl:if>
				</xsl:if>
			</BreakQuotation>
			<ExchangeUnderlying>
				<xsl:if test="$productType='IRS' or $productType='ZCInflationSwap'">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade//fpml:swIrsParameters/fpml:swAssociatedBonds">true</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swAssociatedBonds">true</xsl:when>
						<xsl:otherwise>false</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</ExchangeUnderlying>
			<SwapSpread>
				<xsl:if test="$productType='IRS' or $productType='ZCInflationSwap'">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade//fpml:swIrsParameters/fpml:swAssociatedBonds/fpml:swNegotiatedSpreadRate">
							<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swIrsParameters/fpml:swAssociatedBonds/fpml:swNegotiatedSpreadRate"/>
						</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swAssociatedBonds/fpml:swNegotiatedSpreadRate">
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swAssociatedBonds/fpml:swNegotiatedSpreadRate"/>
						</xsl:when>
					</xsl:choose>
				</xsl:if>
			</SwapSpread>
			<BondId1>
				<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swIrsParameters/fpml:swAssociatedBonds/fpml:swBondDetails[position()=1]/fpml:swBondId"/>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swAssociatedBonds/fpml:swBondDetails[position()=1]/fpml:swBondId"/>
			</BondId1>
			<BondName1>
				<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swIrsParameters/fpml:swAssociatedBonds/fpml:swBondDetails[position()=1]/fpml:swBondName"/>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swAssociatedBonds/fpml:swBondDetails[position()=1]/fpml:swBondName"/>
			</BondName1>
			<BondAmount1>
				<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swIrsParameters/fpml:swAssociatedBonds/fpml:swBondDetails[position()=1]/fpml:swBondFaceAmount"/>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swAssociatedBonds/fpml:swBondDetails[position()=1]/fpml:swBondFaceAmount"/>
			</BondAmount1>
			<BondPrice1>
				<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swIrsParameters/fpml:swAssociatedBonds/fpml:swBondDetails[position()=1]/fpml:swBondPrice"/>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swAssociatedBonds/fpml:swBondDetails[position()=1]/fpml:swBondPrice"/>
			</BondPrice1>
			<BondId2>
				<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swIrsParameters/fpml:swAssociatedBonds/fpml:swBondDetails[position()=2]/fpml:swBondId"/>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swAssociatedBonds/fpml:swBondDetails[position()=2]/fpml:swBondId"/>
			</BondId2>
			<BondName2>
				<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swIrsParameters/fpml:swAssociatedBonds/fpml:swBondDetails[position()=2]/fpml:swBondName"/>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swAssociatedBonds/fpml:swBondDetails[position()=2]/fpml:swBondName"/>
			</BondName2>
			<BondAmount2>
				<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swIrsParameters/fpml:swAssociatedBonds/fpml:swBondDetails[position()=2]/fpml:swBondFaceAmount"/>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swAssociatedBonds/fpml:swBondDetails[position()=2]/fpml:swBondFaceAmount"/>
			</BondAmount2>
			<BondPrice2>
				<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swIrsParameters/fpml:swAssociatedBonds/fpml:swBondDetails[position()=2]/fpml:swBondPrice"/>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swAssociatedBonds/fpml:swBondDetails[position()=2]/fpml:swBondPrice"/>
			</BondPrice2>
			<StubAt>
				<xsl:if test="$productType='IRS' or $productType='OIS' or $productType='ZCInflationSwap' or $productType='Swaption' or $productType='CapFloor' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swStub[1]/fpml:swStubPosition">
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swStub[1]/fpml:swStubPosition"/>
						</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade//fpml:swStubPosition">
							<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swStubPosition"/>
						</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream/fpml:calculationPeriodDates/fpml:stubPeriodType">
							<xsl:call-template name="formatStubAt">
								<xsl:with-param name="stubAt" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream/fpml:calculationPeriodDates/fpml:stubPeriodType)"/>
							</xsl:call-template>
						</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodDates/fpml:stubPeriodType">
							<xsl:call-template name="formatStubAt">
								<xsl:with-param name="stubAt" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodDates/fpml:stubPeriodType)"/>
							</xsl:call-template>
						</xsl:when>
						<xsl:otherwise>Start</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</StubAt>
			<FixedStub>
				<xsl:choose>
					<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade//fpml:swFixedStubLength and (($productType='IRS') or ($productType='Swaption') or ($productType='OIS') or ($productType='Single Currency Basis Swap'))">
						<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swFixedStubLength"/>
					</xsl:when>
					<xsl:when test="$productType='IRS' or $productType='OIS' or $productType='ZCInflationSwap' or $productType='Swaption' or $productType='Cross Currency IRS'">
						<xsl:choose>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swStub[1]/fpml:swStubLength[@href=$fixedLegId]">
								<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swStub[1]/fpml:swStubLength[@href=$fixedLegId]"/>
							</xsl:when>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodDates/fpml:stubPeriodType">
								<xsl:call-template name="formatStubLen">
									<xsl:with-param name="stubLen" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodDates/fpml:stubPeriodType)"/>
								</xsl:call-template>
							</xsl:when>
							<xsl:otherwise>Short</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
				</xsl:choose>
			</FixedStub>
			<FloatStub>
				<xsl:choose>
					<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade//fpml:swFloatStubLength and (($productType='IRS') or ($productType='Swaption') or ($productType='OIS') or ($productType='Single Currency Basis Swap'))">
						<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swFloatStubLength"/>
					</xsl:when>
					<xsl:when test="$productType='IRS' or $productType='OIS' or $productType='ZCInflationSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
						<xsl:choose>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swStub[1]/fpml:swStubLength[@href=$floatingLegId]">
								<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swStub[1]/fpml:swStubLength[@href=$floatingLegId]"/>
							</xsl:when>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:stubPeriodType">
								<xsl:call-template name="formatStubLen">
									<xsl:with-param name="stubLen" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:stubPeriodType)"/>
								</xsl:call-template>
							</xsl:when>
							<xsl:otherwise>Short</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:choose>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swStub/fpml:swStubLength">
								<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swStub/fpml:swStubLength"/>
							</xsl:when>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodDates/fpml:stubPeriodType">
								<xsl:call-template name="formatStubLen">
									<xsl:with-param name="stubLen" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodDates/fpml:stubPeriodType)"/>
								</xsl:call-template>
							</xsl:when>
							<xsl:otherwise>Short</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
				</xsl:choose>
			</FloatStub>
			<FloatStub_2>
				<xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swStub/fpml:swStubLength[@href=$floatingLeg2]">
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swStub/fpml:swStubLength[@href=$floatingLeg2]"/>
						</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodDates/fpml:stubPeriodType">
							<xsl:call-template name="formatStubLen">
								<xsl:with-param name="stubLen" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodDates/fpml:stubPeriodType)"/>
							</xsl:call-template>
						</xsl:when>
						<xsl:otherwise>Short</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</FloatStub_2>
			<FrontAndBackStubs>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swStub[2]">true</xsl:if>
			</FrontAndBackStubs>
			<FixedBackStub>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swStub[2]/fpml:swStubLength[@href=$fixedLegId]"/>
			</FixedBackStub>
			<FloatBackStub>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swStub[2]/fpml:swStubLength[@href=$floatingLegId]"/>
			</FloatBackStub>
			<BackStubIndexTenor1>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swStub[2]">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:finalStub/fpml:floatingRate[1]/fpml:indexTenor/fpml:periodMultiplier"/>
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:finalStub/fpml:floatingRate[1]/fpml:indexTenor/fpml:period"/>
				</xsl:if>
			</BackStubIndexTenor1>
			<BackStubIndexTenor2>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swStub[2]">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:finalStub/fpml:floatingRate[2]/fpml:indexTenor/fpml:periodMultiplier"/>
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:finalStub/fpml:floatingRate[2]/fpml:indexTenor/fpml:period"/>
				</xsl:if>
			</BackStubIndexTenor2>
			<BackStubLinearInterpolation>
				<xsl:if test="$productType='IRS' and /fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:initialStub and /fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:finalStub and /fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:finalStub/fpml:floatingRate[1]">
						<xsl:value-of select="string(boolean(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:finalStub/fpml:floatingRate[2]))"/>
				</xsl:if>
			</BackStubLinearInterpolation>
			<BackStubInitialInterpIndex>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swStub[2] and /fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:finalStub/fpml:floatingRate[2] and (/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:finalStub/fpml:floatingRate[1]/fpml:floatingRateIndex!=/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:finalStub/fpml:floatingRate[2]/fpml:floatingRateIndex)">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:stubCalculationPeriodAmount/fpml:finalStub/fpml:floatingRate[1]/fpml:floatingRateIndex"/>
				</xsl:if>
			</BackStubInitialInterpIndex>
			<FirstFixedRegPdStartDate>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodDates/fpml:firstRegularPeriodStartDate">
					<xsl:call-template name="formatDate">
						<xsl:with-param name="date" select="string(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodDates/fpml:firstRegularPeriodStartDate)"/>
					</xsl:call-template>
				</xsl:if>
			</FirstFixedRegPdStartDate>
			<FirstFloatRegPdStartDate>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:firstRegularPeriodStartDate">
					<xsl:call-template name="formatDate">
						<xsl:with-param name="date" select="string(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:firstRegularPeriodStartDate)"/>
					</xsl:call-template>
				</xsl:if>
			</FirstFloatRegPdStartDate>
			<LastFixedRegPdEndDate>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodDates/fpml:lastRegularPeriodEndDate">
					<xsl:call-template name="formatDate">
						<xsl:with-param name="date" select="string(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodDates/fpml:lastRegularPeriodEndDate)"/>
					</xsl:call-template>
				</xsl:if>
			</LastFixedRegPdEndDate>
			<LastFloatRegPdEndDate>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:lastRegularPeriodEndDate">
					<xsl:call-template name="formatDate">
						<xsl:with-param name="date" select="string(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:lastRegularPeriodEndDate)"/>
					</xsl:call-template>
				</xsl:if>
			</LastFloatRegPdEndDate>
			<MasterAgreement>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:masterAgreement/fpml:masterAgreementType"/>
			</MasterAgreement>
			<ManualConfirm>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swManualConfirmationRequired"/>
			</ManualConfirm>
			<NovationExecution>
        <xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swNovationExecution"/>
      </NovationExecution>
			<ExclFromClearing>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swClearingNotRequired"/>
			</ExclFromClearing>
			<!-- reverse true/false is intentional -->
			<NonStdSettlInst>
				<xsl:choose>
					<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swStandardSettlementInstructions[.='true']">false</xsl:when>
					<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swStandardSettlementInstructions[.='false']">true</xsl:when>
				</xsl:choose>
			</NonStdSettlInst>
			<Normalised>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swNormalised"/>
			</Normalised>
			<DataMigrationId>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swDataMigrationId"/>
			</DataMigrationId>
			<NormalisedStubLength>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swNormalised/@stubLength"/>
			</NormalisedStubLength>
			<ClientClearing>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swClientClearing"/>
			</ClientClearing>
			<AutoSendForClearing>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swAutoSendForClearing"/>
			</AutoSendForClearing>
            <!-- CB SSD Reporting-->
            <CBClearedTimestamp>
                <xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swCBClearedTimestamp"/>
            </CBClearedTimestamp>
            <CBTradeType>
                <xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swCBTradeType"/>
            </CBTradeType>
			<!-- mandatory clearing -->
			<JFSAMandatoryClearingIndicator>
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swMandatoryClearing[fpml:swJurisdiction='JFSA']/fpml:swMandatoryClearingIndicator"/>
			</JFSAMandatoryClearingIndicator>
			<CFTCMandatoryClearingIndicator>
				<xsl:choose>
					<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swMandatoryClearing[fpml:swJurisdiction='DoddFrank']/fpml:swMandatoryClearingIndicator">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swMandatoryClearing[fpml:swJurisdiction='DoddFrank']/fpml:swMandatoryClearingIndicator"/>
					</xsl:when>
					<xsl:when test="/fpml:SWDML/fpml:swTradeEventReportingDetails/fpml:swReportingRegimeInformation[fpml:swJurisdiction/text()='DoddFrank']/fpml:swMandatoryClearingIndicator">
						<xsl:value-of select="/fpml:SWDML/fpml:swTradeEventReportingDetails/fpml:swReportingRegimeInformation[fpml:swJurisdiction/text()='DoddFrank']/fpml:swMandatoryClearingIndicator"/>
					</xsl:when>
				</xsl:choose>
			</CFTCMandatoryClearingIndicator>
			<CFTCClearingExemptIndicator1PartyId>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:party[@id=/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swMandatoryClearing[fpml:swJurisdiction='DoddFrank']/fpml:swPartyExemption[1]/fpml:swPartyReference/@href]/fpml:partyId"/>
			</CFTCClearingExemptIndicator1PartyId>
			<CFTCClearingExemptIndicator1Value>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swMandatoryClearing[fpml:swJurisdiction='DoddFrank']/fpml:swPartyExemption[1]/fpml:swExemption"/>
			</CFTCClearingExemptIndicator1Value>
			<CFTCClearingExemptIndicator2PartyId>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:party[@id=/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swMandatoryClearing[fpml:swJurisdiction='DoddFrank']/fpml:swPartyExemption[2]/fpml:swPartyReference/@href]/fpml:partyId"/>
			</CFTCClearingExemptIndicator2PartyId>
			<CFTCClearingExemptIndicator2Value>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swMandatoryClearing[fpml:swJurisdiction='DoddFrank']/fpml:swPartyExemption[2]/fpml:swExemption"/>
			</CFTCClearingExemptIndicator2Value>
			<CFTCInterAffiliateExemption>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swMandatoryClearing[fpml:swJurisdiction='DoddFrank']/fpml:swInterAffiliateExemption"/>
			</CFTCInterAffiliateExemption>
			<NewNovatedCFTCMandatoryClearingIndicator>
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:swMandatoryClearingNewNovatedTrade[fpml:swJurisdiction='DoddFrank']/fpml:swMandatoryClearingIndicator"/>
			</NewNovatedCFTCMandatoryClearingIndicator>
			<NewNovatedCFTCClearingExemptIndicator1PartyId>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:party[@id=/fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:swMandatoryClearingNewNovatedTrade[fpml:swJurisdiction='DoddFrank']/fpml:swPartyExemption[1]/fpml:swPartyReference/@href]/fpml:partyId"/>
			</NewNovatedCFTCClearingExemptIndicator1PartyId>
			<NewNovatedCFTCClearingExemptIndicator1Value>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:swMandatoryClearingNewNovatedTrade[fpml:swJurisdiction='DoddFrank']/fpml:swPartyExemption[1]/fpml:swExemption"/>
			</NewNovatedCFTCClearingExemptIndicator1Value>
			<NewNovatedCFTCClearingExemptIndicator2PartyId>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:party[@id=/fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:swMandatoryClearingNewNovatedTrade[fpml:swJurisdiction='DoddFrank']/fpml:swPartyExemption[2]/fpml:swPartyReference/@href]/fpml:partyId"/>
			</NewNovatedCFTCClearingExemptIndicator2PartyId>
			<NewNovatedCFTCClearingExemptIndicator2Value>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:swMandatoryClearingNewNovatedTrade[fpml:swJurisdiction='DoddFrank']/fpml:swPartyExemption[2]/fpml:swExemption"/>
			</NewNovatedCFTCClearingExemptIndicator2Value>
			<NewNovatedCFTCInterAffiliateExemption>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:swMandatoryClearingNewNovatedTrade[fpml:swJurisdiction='DoddFrank']/fpml:swInterAffiliateExemption"/>
			</NewNovatedCFTCInterAffiliateExemption>
			<PBEBTradeCFTCMandatoryClearingIndicator>
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swGiveUp/fpml:swInterDealerTransaction/fpml:swMandatoryClearing[fpml:swJurisdiction='DoddFrank']/fpml:swMandatoryClearingIndicator"/>
			</PBEBTradeCFTCMandatoryClearingIndicator>
            <PBEBTradeJFSAMandatoryClearingIndicator>
                    <xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swGiveUp/fpml:swInterDealerTransaction/fpml:swMandatoryClearing[fpml:swJurisdiction='JFSA']/fpml:swMandatoryClearingIndicator"/>
            </PBEBTradeJFSAMandatoryClearingIndicator>
			<PBEBTradeCFTCClearingExemptIndicator1PartyId>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:party[@id=/fpml:SWDML/fpml:swLongFormTrade/fpml:swGiveUp/fpml:swInterDealerTransaction/fpml:swMandatoryClearing[fpml:swJurisdiction='DoddFrank']/fpml:swPartyExemption[1]/fpml:swPartyReference/@href]/fpml:partyId"/>
			</PBEBTradeCFTCClearingExemptIndicator1PartyId>
			<PBEBTradeCFTCClearingExemptIndicator1Value>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swGiveUp/fpml:swInterDealerTransaction/fpml:swMandatoryClearing[fpml:swJurisdiction='DoddFrank']/fpml:swPartyExemption[1]/fpml:swExemption"/>
			</PBEBTradeCFTCClearingExemptIndicator1Value>
			<PBEBTradeCFTCClearingExemptIndicator2PartyId>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:party[@id=/fpml:SWDML/fpml:swLongFormTrade/fpml:swGiveUp/fpml:swInterDealerTransaction/fpml:swMandatoryClearing[fpml:swJurisdiction='DoddFrank']/fpml:swPartyExemption[2]/fpml:swPartyReference/@href]/fpml:partyId"/>
			</PBEBTradeCFTCClearingExemptIndicator2PartyId>
			<PBEBTradeCFTCClearingExemptIndicator2Value>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swGiveUp/fpml:swInterDealerTransaction/fpml:swMandatoryClearing[fpml:swJurisdiction='DoddFrank']/fpml:swPartyExemption[2]/fpml:swExemption"/>
			</PBEBTradeCFTCClearingExemptIndicator2Value>
			<PBEBTradeCFTCInterAffiliateExemption>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swGiveUp/fpml:swInterDealerTransaction/fpml:swMandatoryClearing[fpml:swJurisdiction='DoddFrank']/fpml:swInterAffiliateExemption"/>
			</PBEBTradeCFTCInterAffiliateExemption>
			<PBClientTradeCFTCMandatoryClearingIndicator>
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swGiveUp/fpml:swCustomerTransaction/fpml:swMandatoryClearing[fpml:swJurisdiction='DoddFrank']/fpml:swMandatoryClearingIndicator"/>
			</PBClientTradeCFTCMandatoryClearingIndicator>
            <PBClientTradeJFSAMandatoryClearingIndicator>
                    <xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swGiveUp/fpml:swCustomerTransaction/fpml:swMandatoryClearing[fpml:swJurisdiction='JFSA']/fpml:swMandatoryClearingIndicator"/>
            </PBClientTradeJFSAMandatoryClearingIndicator>
			<PBClientTradeCFTCClearingExemptIndicator1PartyId>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:party[@id=/fpml:SWDML/fpml:swLongFormTrade/fpml:swGiveUp/fpml:swCustomerTransaction/fpml:swMandatoryClearing[fpml:swJurisdiction='DoddFrank']/fpml:swPartyExemption[1]/fpml:swPartyReference/@href]/fpml:partyId"/>
			</PBClientTradeCFTCClearingExemptIndicator1PartyId>
			<PBClientTradeCFTCClearingExemptIndicator1Value>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swGiveUp/fpml:swCustomerTransaction/fpml:swMandatoryClearing[fpml:swJurisdiction='DoddFrank']/fpml:swPartyExemption[1]/fpml:swExemption"/>
			</PBClientTradeCFTCClearingExemptIndicator1Value>
			<PBClientTradeCFTCClearingExemptIndicator2PartyId>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:party[@id=/fpml:SWDML/fpml:swLongFormTrade/fpml:swGiveUp/fpml:swCustomerTransaction/fpml:swMandatoryClearing[fpml:swJurisdiction='DoddFrank']/fpml:swPartyExemption[2]/fpml:swPartyReference/@href]/fpml:partyId"/>
			</PBClientTradeCFTCClearingExemptIndicator2PartyId>
			<PBClientTradeCFTCClearingExemptIndicator2Value>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swGiveUp/fpml:swCustomerTransaction/fpml:swMandatoryClearing[fpml:swJurisdiction='DoddFrank']/fpml:swPartyExemption[2]/fpml:swExemption"/>
			</PBClientTradeCFTCClearingExemptIndicator2Value>
			<PBClientTradeCFTCInterAffiliateExemption>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swGiveUp/fpml:swCustomerTransaction/fpml:swMandatoryClearing[fpml:swJurisdiction='DoddFrank']/fpml:swInterAffiliateExemption"/>
			</PBClientTradeCFTCInterAffiliateExemption>
			<!-- mandatory clearing -->
			<ClearingHouseId>
				<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade/fpml:swClearingHouse/fpml:partyId"/>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swClearingHouse/fpml:partyId"/>
			</ClearingHouseId>
			<ClearingBrokerId>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swClearingBroker/fpml:partyId"/>
			</ClearingBrokerId>
			<BackLoadingFlag>
				<xsl:choose>
					<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swBackLoadingFlag">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swBackLoadingFlag"/>
					</xsl:when>
					<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade/fpml:swBackLoadingFlag">
						<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade/fpml:swBackLoadingFlag"/>
					</xsl:when>
					<xsl:otherwise>false</xsl:otherwise>
				</xsl:choose>
			</BackLoadingFlag>
			<!-- Novation changes - Novation flag, Novation specific fields and Novation Fee (as an AddPay) -->
			<Novation>
				<xsl:value-of select="string(boolean(/fpml:SWDML/fpml:swLongFormTrade//fpml:novation))"/>
			</Novation>
			<xsl:variable name="tradeNotional">
				<xsl:choose>
					<xsl:when test="$productType='IRS' or $productType='OIS' or $productType='Swaption'">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:initialValue"/>
					</xsl:when>
					<xsl:when test="$productType='FRA'">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:fra/fpml:notional/fpml:amount"/>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:initialValue"/>
					</xsl:when>
				</xsl:choose>
			</xsl:variable>
			<xsl:variable name="novatedAmount">
				<xsl:choose>
					<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:novatedAmount/fpml:amount">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:novatedAmount/fpml:amount"/>
					</xsl:when>
					<xsl:otherwise>
						<xsl:value-of select="$tradeNotional"/>
					</xsl:otherwise>
				</xsl:choose>
			</xsl:variable>
			<PartialNovation>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade//fpml:novation/fpml:swPartialNovationIndicator">
					<xsl:value-of select="string(boolean(/fpml:SWDML/fpml:swLongFormTrade//fpml:novation/fpml:swPartialNovationIndicator = 'true'))"/>
				</xsl:if>
			</PartialNovation>
			<FourWayNovation>
				<xsl:choose>
					<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:novation">
						<xsl:value-of select="string(boolean(/fpml:SWDML/fpml:swLongFormTrade//fpml:novation/fpml:otherRemainingParty))"/>
					</xsl:when>
					<xsl:otherwise/>
				</xsl:choose>
			</FourWayNovation>
			<NovationTradeDate>
				<xsl:choose>
					<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:novation">
						<xsl:call-template name="formatDate">
							<xsl:with-param name="date" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:novation/fpml:novationTradeDate)"/>
						</xsl:call-template>
					</xsl:when>
					<xsl:otherwise/>
				</xsl:choose>
			</NovationTradeDate>
			<NovationDate>
				<xsl:choose>
					<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:novation">
						<xsl:call-template name="formatDate">
							<xsl:with-param name="date" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:novation/fpml:novationDate)"/>
						</xsl:call-template>
					</xsl:when>
					<xsl:otherwise/>
				</xsl:choose>
			</NovationDate>
			<NovatedAmount>
				<xsl:value-of select="$novatedAmount"/>
			</NovatedAmount>
			<!-- NovatedAmount_2 on Single Currency IRS is for partial novation of fixed amount -->
			<NovatedAmount_2>
				<xsl:if test="$productType = 'Offline Trade Rates' or (($productType = 'Cross Currency Basis Swap' or $productType = 'Cross Currency IRS') and /fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:swNovatedAmount/fpml:amount != 0) or ($productType = 'IRS' and /fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodAmount/fpml:knownAmountSchedule)">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:swNovatedAmount/fpml:amount"/>
				</xsl:if>
			</NovatedAmount_2>
			<NovatedCurrency>
				<xsl:if test="$productType = 'Offline Trade Rates' or $productType = 'Cross Currency Basis Swap' or $productType = 'Cross Currency IRS'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:novatedAmount/fpml:currency"/>
				</xsl:if>
			</NovatedCurrency>
			<NovatedCurrency_2>
				<xsl:if test="$productType = 'Offline Trade Rates' or $productType = 'Cross Currency Basis Swap' or $productType = 'Cross Currency IRS'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:swNovatedAmount/fpml:currency"/>
				</xsl:if>
			</NovatedCurrency_2>
			<NovatedFV>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade/fpml:novation and $productType='IRS' and $currency='BRL'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:swNovatedFV/amount"/>
				</xsl:if>
			</NovatedFV>
			<FullFirstCalculationPeriod>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:novation/fpml:fullFirstCalculationPeriod"/>
			</FullFirstCalculationPeriod>
			<NonReliance>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade//fpml:novation">
					<xsl:value-of select="string(boolean(/fpml:SWDML/fpml:swLongFormTrade//fpml:novation/fpml:nonReliance))"/>
				</xsl:if>
			</NonReliance>
			<PreserveEarlyTerminationProvision>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade/fpml:novation">
					<xsl:value-of select="string(boolean(/fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:swPreserveEarlyTerminationProvision = 'true'))"/>
				</xsl:if>
			</PreserveEarlyTerminationProvision>
			<CopyPremiumToNewTrade>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade/fpml:novation and $productType='Swaption'">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:swCopyPremiumToNewTrade = 'true'">true</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:swCopyPremiumToNewTrade = 'false'">false</xsl:when>
						<xsl:otherwise/>
					</xsl:choose>
				</xsl:if>
			</CopyPremiumToNewTrade>
			<IntendedClearingHouse>
				<xsl:if test="$productType='IRS' or $productType='Single Currency Basis Swap' or $productType='FRA' or $productType='OIS'">
				    <xsl:choose>
				        <xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:novation ">
				            <xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:swBilateralClearingHouse/fpml:partyId"/>
                </xsl:when>
				    		<xsl:otherwise>
        				    <xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade/fpml:swClearingHouse/fpml:partyId"/>
				            <xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swClearingHouse/fpml:partyId"/>
				    		</xsl:otherwise>
				    </xsl:choose>
				</xsl:if>
			</IntendedClearingHouse>		
			<!-- End of Novation specific elements -->
			<!-- Additional Payments -->
			<!-- for Independent Amount -->
			<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:collateral/fpml:independentAmount">
				<AdditionalPayment>
					<PaymentDirectionA>
						<xsl:variable name="payer" select="string(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:collateral/fpml:independentAmount/fpml:payerPartyReference/@href)"/>
						<!-- For Novations partyA is always the Outgoing Party (i.e. the Transferor) so this is still true -->
						<xsl:choose>
							<xsl:when test="string($payer)=string($partyA)">Pay</xsl:when>
							<xsl:otherwise>Rec</xsl:otherwise>
						</xsl:choose>
					</PaymentDirectionA>
					<Reason>Independent Amount</Reason>
					<Currency>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:collateral/fpml:independentAmount/fpml:paymentDetail/fpml:paymentAmount/fpml:currency"/>
					</Currency>
					<Amount>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:collateral/fpml:independentAmount/fpml:paymentDetail/fpml:paymentAmount/fpml:amount"/>
					</Amount>
					<Date>
						<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:collateral/fpml:independentAmount/fpml:paymentDetail/fpml:adjustablePaymentDate/fpml:unadjustedDate">
							<xsl:call-template name="formatDate">
								<xsl:with-param name="date" select="string(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:collateral/fpml:independentAmount/fpml:paymentDetail/fpml:adjustablePaymentDate/fpml:unadjustedDate)"/>
							</xsl:call-template>
						</xsl:if>
					</Date>
					<Convention>
						<xsl:value-of select="substring(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:collateral/fpml:independentAmount/fpml:paymentDetail/fpml:adjustablePaymentDate/fpml:dateAdjustments/fpml:businessDayConvention,1,4)"/>
					</Convention>
					<Holidays>
						<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:collateral/fpml:independentAmount/fpml:paymentDetail/fpml:adjustablePaymentDate/fpml:dateAdjustments/fpml:businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</Holidays>
					<LegalEntity>
						<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade//fpml:novation">
							<xsl:choose>
								<xsl:when test="$partyE = $partyA">
									<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML//fpml:party[@id=$partyF]/fpml:partyId"/>
								</xsl:when>
								<xsl:otherwise>
									<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML//fpml:party[@id=$partyE]/fpml:partyId"/>
								</xsl:otherwise>
							</xsl:choose>
						</xsl:if>
					</LegalEntity>
				</AdditionalPayment>
			</xsl:if>
			<xsl:choose>
				<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade and $productType='FRA'">
					<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:additionalPayment"/>
				</xsl:when>
				<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade and ($productType='CapFloor' or $productType='IRS' or $productType='OIS' or $productType='ZCInflationSwap' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS')">
					<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:additionalPayment"/>
					<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:capFloor/fpml:additionalPayment"/>
					<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:additionalPayment"/>
				</xsl:when>
			</xsl:choose>
			<!-- Novation Fee <payment> element is the same as the additionalPayment structure, however the paymenType is fixed to "Novation" -->
			<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade//fpml:novation/fpml:payment">
				<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:novation/fpml:payment"/>
			</xsl:if>
			<!-- Swaption specific elements -->
			<OptionStyle>
				<xsl:if test="$productType='Swaption'">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swaption/fpml:europeanExercise">European</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade//fpml:swSwaptionParameters/fpml:swEuropeanExercise">European</xsl:when>
						<xsl:otherwise>!!!</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</OptionStyle>
			<OptionType>
				<xsl:choose>
					<xsl:when test="$productType='CapFloor'">
						<xsl:choose>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:capRateSchedule  and /fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:floorRateSchedule">Cap Floor Straddle</xsl:when>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:capRateSchedule">Cap</xsl:when>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:floorRateSchedule">Floor</xsl:when>
						</xsl:choose>
						<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade/fpml:swCapFloorParameters/fpml:swOptionType"/>
					</xsl:when>
					<xsl:when test="$productType='Swaption'">
						<xsl:variable name="fixedPayer">
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:payerPartyReference/@href"/>
							<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swSwaptionParameters/fpml:swFixedAmounts/fpml:payerPartyReference/@href"/>
						</xsl:variable>
						<xsl:variable name="floatingPayer">
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:payerPartyReference/@href"/>
							<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swSwaptionParameters/fpml:swFixedAmounts/fpml:receiverPartyReference/@href"/>
						</xsl:variable>
						<xsl:variable name="swaptionBuyer">
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swaption/fpml:buyerPartyReference/@href"/>
							<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swSwaptionParameters/fpml:buyerPartyReference/@href"/>
						</xsl:variable>
						<xsl:variable name="straddle">
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swaption/fpml:swaptionStraddle"/>
							<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swSwaptionParameters/fpml:swaptionStraddle"/>
						</xsl:variable>
						<xsl:choose>
							<xsl:when test="$straddle='true'">Straddle</xsl:when>
							<xsl:when test="$swaptionBuyer=$fixedPayer">Payers</xsl:when>
							<xsl:when test="$swaptionBuyer=$floatingPayer">Receivers</xsl:when>
							<xsl:otherwise>!!!</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
				</xsl:choose>
			</OptionType>
			<OptionExpirationDate>
				<xsl:if test="$productType='Swaption'">
					<xsl:call-template name="formatDate">
						<xsl:with-param name="date">
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swaption/fpml:europeanExercise/fpml:expirationDate/fpml:adjustableDate/fpml:unadjustedDate"/>
							<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swSwaptionParameters/fpml:swEuropeanExercise/fpml:swExpirationDate"/>
						</xsl:with-param>
					</xsl:call-template>
				</xsl:if>
			</OptionExpirationDate>
			<OptionExpirationDateConvention>
				<xsl:if test="$productType='Swaption'">
					<xsl:value-of select="substring(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swaption/fpml:europeanExercise/fpml:expirationDate/fpml:adjustableDate/fpml:dateAdjustments/fpml:businessDayConvention,1,4)"/>
				</xsl:if>
			</OptionExpirationDateConvention>
			<OptionHolidayCenters>
				<xsl:if test="$productType='Swaption'">
					<xsl:if test="$productType='Swaption'">
						<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swaption/fpml:europeanExercise/fpml:expirationDate/fpml:adjustableDate/fpml:dateAdjustments/fpml:businessCenters">
							<xsl:sort select="."/>
						</xsl:apply-templates>
					</xsl:if>
				</xsl:if>
			</OptionHolidayCenters>
			<OptionEarliestTime>
				<xsl:if test="$productType='Swaption'">
					<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade">
						<xsl:call-template name="formatTime">
							<xsl:with-param name="time" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swaption/fpml:europeanExercise/fpml:earliestExerciseTime/fpml:hourMinuteTime)"/>
						</xsl:call-template>
					</xsl:if>
				</xsl:if>
			</OptionEarliestTime>
			<OptionEarliestTimeHolidayCentre/>
			<OptionExpiryTime>
				<xsl:if test="$productType='Swaption'">
					<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade">
						<xsl:call-template name="formatTime">
							<xsl:with-param name="time" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swaption/fpml:europeanExercise/fpml:expirationTime/fpml:hourMinuteTime)"/>
						</xsl:call-template>
					</xsl:if>
				</xsl:if>
			</OptionExpiryTime>
			<OptionExpiryTimeHolidayCentre/>
			<OptionSpecificExpiryTime/>
			<OptionLocation>
				<xsl:if test="$productType='Swaption'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swaption/fpml:europeanExercise/fpml:expirationTime/fpml:businessCenter"/>
				</xsl:if>
			</OptionLocation>
			<OptionCalcAgent>
				<xsl:if test="$productType='Swaption'">
					<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade">
						<xsl:choose>
							<xsl:when test="count(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swaption/fpml:calculationAgent/fpml:calculationAgentPartyReference) = 2">Joint</xsl:when>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swaption/fpml:calculationAgent/fpml:calculationAgentPartyReference/@href = /fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swaption/fpml:buyerPartyReference/@href">Buyer</xsl:when>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swaption/fpml:calculationAgent/fpml:calculationAgentPartyReference/@href = /fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swaption/fpml:sellerPartyReference/@href">Seller</xsl:when>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swaption/fpml:calculationAgent/fpml:calculationAgentParty[.='AsSpecifiedInMasterAgreement']">As Specified in Master Agreement</xsl:when>
							<xsl:otherwise>???</xsl:otherwise>
						</xsl:choose>
					</xsl:if>
				</xsl:if>
			</OptionCalcAgent>
			<OptionAutomaticExercise>
				<xsl:if test="$productType='Swaption'">
					<xsl:value-of select="string(boolean(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swaption/fpml:exerciseProcedure/fpml:automaticExercise))"/>
				</xsl:if>
			</OptionAutomaticExercise>
			<OptionThreshold>
				<xsl:if test="$productType='Swaption'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swaption/fpml:exerciseProcedure/fpml:automaticExercise/fpml:thresholdRate"/>
				</xsl:if>
			</OptionThreshold>
			<ManualExercise>
				<xsl:if test="$productType='Swaption'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swaption/fpml:exerciseProcedure/fpml:manualExercise/fpml:fallbackExercise"/>
				</xsl:if>
			</ManualExercise>
			<OptionWrittenExerciseConf>
				<xsl:if test="$productType='Swaption'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swaption/fpml:exerciseProcedure/fpml:followUpConfirmation"/>
				</xsl:if>
			</OptionWrittenExerciseConf>
			<PremiumAmount>
				<xsl:choose>
					<xsl:when test="$productType='CapFloor'">
						<xsl:choose>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:premium">
								<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:premium/fpml:paymentAmount/fpml:amount"/>
							</xsl:when>
							<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade/fpml:swCapFloorParameters/fpml:swPremium">
								<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade/fpml:swCapFloorParameters/fpml:swPremium/fpml:paymentAmount/fpml:amount"/>
							</xsl:when>
							<xsl:otherwise>0</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:when test="$productType='Swaption'">
						<xsl:choose>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swaption/fpml:premium">
								<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swaption/fpml:premium/fpml:paymentAmount/fpml:amount"/>
							</xsl:when>
							<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade/fpml:swSwaptionParameters/fpml:swPremium">
								<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade/fpml:swSwaptionParameters/fpml:swPremium/fpml:paymentAmount/fpml:amount"/>
							</xsl:when>
							<xsl:otherwise>0</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
				</xsl:choose>
			</PremiumAmount>
			<PremiumCurrency>
				<xsl:if test="$productType='Swaption'">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade//fpml:swSwaptionParameters/fpml:swPremium">
							<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swSwaptionParameters/fpml:swPremium/fpml:paymentAmount/fpml:currency"/>
						</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swaption/fpml:premium">
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swaption/fpml:premium/fpml:paymentAmount/fpml:currency"/>
						</xsl:when>
					</xsl:choose>
				</xsl:if>
			</PremiumCurrency>
			<PremiumPaymentDate>
				<xsl:choose>
					<xsl:when test="$productType='Swaption'">
						<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swaption/fpml:premium/fpml:paymentDate/fpml:unadjustedDate">
							<xsl:call-template name="formatDate">
								<xsl:with-param name="date" select="string(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swaption/fpml:premium/fpml:paymentDate/fpml:unadjustedDate)"/>
							</xsl:call-template>
						</xsl:if>
						<xsl:if test="/fpml:SWDML/fpml:swShortFormTrade/fpml:swSwaptionParameters/fpml:swPremium/fpml:swPaymentDate">
							<xsl:call-template name="formatDate">
								<xsl:with-param name="date" select="string(/fpml:SWDML/fpml:swShortFormTrade/fpml:swSwaptionParameters/fpml:swPremium/fpml:swPaymentDate)"/>
							</xsl:call-template>
						</xsl:if>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:premium/fpml:paymentDate/fpml:unadjustedDate">
							<xsl:call-template name="formatDate">
								<xsl:with-param name="date" select="string(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:premium/fpml:paymentDate/fpml:unadjustedDate)"/>
							</xsl:call-template>
						</xsl:if>
						<xsl:if test="/fpml:SWDML/fpml:swShortFormTrade//fpml:swPremium/fpml:swPaymentDate">
							<xsl:call-template name="formatDate">
								<xsl:with-param name="date" select="string(/fpml:SWDML/fpml:swShortFormTrade//fpml:swPremium/fpml:swPaymentDate)"/>
							</xsl:call-template>
						</xsl:if>
					</xsl:when>
				</xsl:choose>
			</PremiumPaymentDate>
			<PremiumHolidayCentres>
				<xsl:if test="$productType='Swaption'">
					<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swaption/fpml:premium/fpml:paymentDate/fpml:dateAdjustments/fpml:businessCenters">
						<xsl:sort select="."/>
					</xsl:apply-templates>
				</xsl:if>
			</PremiumHolidayCentres>
			<Strike>
				<xsl:choose>
					<xsl:when test="$productType='Swaption'">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:fixedRateSchedule/fpml:initialValue"/>
						<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade/fpml:swSwaptionParameters/fpml:fixedRate"/>
					</xsl:when>
					<xsl:when test="$productType='CapFloor'">
						<xsl:choose>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:capRateSchedule">
								<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:capRateSchedule/fpml:initialValue"/>
							</xsl:when>
							<xsl:otherwise>
								<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:floorRateSchedule/fpml:initialValue"/>
							</xsl:otherwise>
						</xsl:choose>
						<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade/fpml:swCapFloorParameters/fpml:swStrikeRate"/>
					</xsl:when>
				</xsl:choose>
			</Strike>
			<StrikeCurrency/>
			<StrikePercentage/>
			<StrikeDate/>
			<OptionSettlement>
				<xsl:if test="$productType='Swaption'">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swaption/fpml:cashSettlement">Cash</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade//fpml:swSwaptionParameters/fpml:swCashSettlement[.='true']">Cash</xsl:when>
						<xsl:otherwise>Physical</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</OptionSettlement>
			<OptionCashSettlementValuationTime>
				<xsl:if test="$productType='Swaption'">
					<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swaption/fpml:cashSettlement/fpml:cashSettlementValuationTime/fpml:hourMinuteTime">
						<xsl:call-template name="formatTime">
							<xsl:with-param name="time" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swaption/fpml:cashSettlement/fpml:cashSettlementValuationTime/fpml:hourMinuteTime)"/>
						</xsl:call-template>
					</xsl:if>
				</xsl:if>
			</OptionCashSettlementValuationTime>
			<OptionSpecificValuationTime/>
			<OptionCashSettlementValuationDate>
				<xsl:if test="$productType='Swaption'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swaption/fpml:cashSettlement/fpml:cashSettlementValuationDate/fpml:periodMultiplier"/>
				</xsl:if>
			</OptionCashSettlementValuationDate>
			<OptionCashSettlementPaymentDate>
				<xsl:if test="$productType='Swaption'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swaption/fpml:cashSettlement/fpml:cashSettlementPaymentDate/fpml:relativeDate/fpml:periodMultiplier"/>
				</xsl:if>
			</OptionCashSettlementPaymentDate>
			<OptionCashSettlementMethod>
				<xsl:if test="$productType='Swaption'">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swaption/fpml:cashSettlement/fpml:cashPriceMethod">Cash Price</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swaption/fpml:cashSettlement/fpml:cashPriceAlternateMethod">Cash Price - Alternate Method</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swaption/fpml:cashSettlement/fpml:parYieldCurveAdjustedMethod ">Par Yield Curve - Adjusted</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swaption/fpml:cashSettlement/fpml:zeroCouponYieldAdjustedMethod ">Zero Coupon Yield - Adjusted</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swaption/fpml:cashSettlement/fpml:parYieldCurveUnadjustedMethod ">Par Yield Curve - Unadjusted</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swCollateralizedCashPrice">Collateralized Cash Price</xsl:when>
					</xsl:choose>
				</xsl:if>
			</OptionCashSettlementMethod>
			<OptionCashSettlementQuotationRate>
				<xsl:if test="$productType='Swaption'">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swCollateralizedCashPrice">
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swCollateralizedCashPrice/fpml:quotationRateType"/>
						</xsl:when>
						<xsl:otherwise>
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swaption/fpml:cashSettlement//fpml:quotationRateType"/>
						</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</OptionCashSettlementQuotationRate>
			<OptionCashSettlementRateSource>
				<xsl:if test="$productType='Swaption'">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swCollateralizedCashPrice/fpml:settlementRateSource/fpml:informationSource/fpml:rateSourcePage">
							<xsl:variable name="pageString" select="' Page '"/>
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swCollateralizedCashPrice/fpml:settlementRateSource/fpml:informationSource/fpml:rateSource"/>
							<xsl:value-of select="$pageString"/>
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swCollateralizedCashPrice/fpml:settlementRateSource/fpml:informationSource/fpml:rateSourcePage"/>
						</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swCollateralizedCashPrice/fpml:settlementRateSource/fpml:informationSource/fpml:rateSource[.='ISDA']">ISDA Source</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swaption/fpml:cashSettlement//fpml:settlementRateSource/fpml:informationSource/fpml:rateSourcePage">
							<xsl:variable name="pageString" select="' Page '"/>
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swaption/fpml:cashSettlement//fpml:settlementRateSource/fpml:informationSource/fpml:rateSource"/>
							<xsl:value-of select="$pageString"/>
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swaption/fpml:cashSettlement//fpml:settlementRateSource/fpml:informationSource/fpml:rateSourcePage"/>
						</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swaption/fpml:cashSettlement//fpml:settlementRateSource/fpml:informationSource/fpml:rateSource[.='ISDA']">ISDA Source</xsl:when>
						<xsl:otherwise>Reference Banks</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</OptionCashSettlementRateSource>
			<OptionCashSettlementReferenceBanks>
				<xsl:if test="$productType='Swaption'">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swCollateralizedCashPrice/fpml:settlementRateSource/fpml:cashSettlementReferenceBanks">
							<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swCollateralizedCashPrice/fpml:settlementRateSource/fpml:cashSettlementReferenceBanks"/>
						</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swaption/fpml:cashSettlement//fpml:cashSettlementReferenceBanks">
							<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swaption/fpml:cashSettlement//fpml:cashSettlementReferenceBanks"/>
						</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swaption/fpml:cashSettlement">Agreed on exercise</xsl:when>
						<xsl:otherwise/>
					</xsl:choose>
				</xsl:if>
			</OptionCashSettlementReferenceBanks>
			<ClearedPhysicalSettlement>
				<xsl:choose>
					<xsl:when test="$productType='Swaption'">
						<xsl:value-of select="string(boolean(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swClearedPhysicalSettlement = 'true'))"/>
					</xsl:when>
					<xsl:otherwise/>
				</xsl:choose>
			</ClearedPhysicalSettlement>
			<xsl:variable name="swClearingTakeup" select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swClearingTakeup"/>
			<ClearingTakeupClientId>
				<xsl:value-of select="$swClearingTakeup/fpml:swClient/fpml:partyId"/>
			</ClearingTakeupClientId>
			<ClearingTakeupClientName>
				<xsl:value-of select="$swClearingTakeup/fpml:swClient/fpml:partyName"/>
			</ClearingTakeupClientName>
			<ClearingTakeupClientTradeId>
				<xsl:value-of select="$swClearingTakeup/fpml:swClient/fpml:tradeId"/>
			</ClearingTakeupClientTradeId>
			<ClearingTakeupExecSrcId>
				<xsl:value-of select="$swClearingTakeup/fpml:swExecutionSource/fpml:partyId"/>
			</ClearingTakeupExecSrcId>
			<ClearingTakeupExecSrcName>
				<xsl:value-of select="$swClearingTakeup/fpml:swExecutionSource/fpml:partyName"/>
			</ClearingTakeupExecSrcName>
			<ClearingTakeupExecSrcTradeId>
				<xsl:value-of select="$swClearingTakeup/fpml:swExecutionSource/fpml:tradeId"/>
			</ClearingTakeupExecSrcTradeId>
			<ClearingTakeupCorrelationId>
				<xsl:value-of select="$swClearingTakeup/fpml:swCorrelationId"/>
			</ClearingTakeupCorrelationId>
			<ClearingTakeupClearingHouseTradeId>
				<xsl:value-of select="$swClearingTakeup/fpml:swClearingHouseTradeId"/>
			</ClearingTakeupClearingHouseTradeId>
			<ClearingTakeupOriginatingEvent>
				<xsl:value-of select="$swClearingTakeup/fpml:swOriginatingEvent"/>
			</ClearingTakeupOriginatingEvent>
			<ClearingTakeupBlockTradeId>
				<xsl:value-of select="$swClearingTakeup/fpml:swBlockTradeId"/>
			</ClearingTakeupBlockTradeId>
			<xsl:for-each select="$swAssociatedTrades/fpml:swAssociatedTrade">
                            <xsl:call-template name="tx:SWDMLTrade.AssociatedTrade">
                                <xsl:with-param name="AssociatedTradeId" select="normalize-space(.)"/> 
                                <xsl:with-param name="RelationshipType" select="@name"/>
                            </xsl:call-template>
			</xsl:for-each>
			<!-- CDS Index elements -->
			<DocsType>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:documentation/fpml:masterConfirmation/fpml:masterConfirmationType"/>
			</DocsType>
			<DocsSubType/>
			<!-- There will be one or more Contractual definitions tags generated by the template if the contractualDefinitions elelment has been specified-->
			<ContractualDefinitions>
				<xsl:if test="$productType='IRS' or $productType='OIS' or $productType='CapFloor' or $productType='ZCInflationSwap' or $productType='Swaption' or $productType='FRA' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
					<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation"/>
				</xsl:if>
			</ContractualDefinitions>
			<ContractualSupplement/>
			<CanadianSupplement/>
			<ExchangeTradedContractNearest/>
			<RestructuringCreditEvent/>
			<CalculationAgentCity/>
			<RefEntName/>
			<RefEntStdId/>
			<REROPairStdId/>
			<RefOblRERole/>
			<RefOblSecurityIdType/>
			<RefOblSecurityId/>
			<BloombergID/>
			<RefOblMaturity/>
			<RefOblCoupon/>
			<RefOblPrimaryObligor/>
			<BorrowerNames/>
			<FacilityType/>
			<CreditAgreementDate/>
			<IsSecuredList/>
			<ObligationCategory/>
			<DesignatedPriority/>
			<CreditDateAdjustments>
				<Convention/>
				<Holidays/>
			</CreditDateAdjustments>
			<OptionalEarlyTermination/>
			<ReferencePrice/>
			<ReferencePolicy/>
			<PaymentDelay/>
			<StepUpProvision/>
			<WACCapInterestProvision/>
			<InterestShortfallCapIndicator/>
			<InterestShortfallCompounding/>
			<InterestShortfallCapBasis/>
			<InterestShortfallRateSource/>
			<MortgagePaymentFrequency/>
			<MortgageFinalMaturity/>
			<MortgageOriginalAmount/>
			<MortgageInitialFactor/>
			<MortgageSector/>
			<MortgageInsurer/>
			<IndexName>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:indexReferenceInformation/fpml:indexName"/>
			</IndexName>
			<IndexId>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:indexReferenceInformation/fpml:indexId"/>
			</IndexId>
			<IndexAnnexDate>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:indexReferenceInformation/fpml:indexAnnexDate"/>
			</IndexAnnexDate>
			<IndexTradedRate/>
			<UpfrontFee>
				<xsl:value-of select="string(boolean(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:feeLeg/fpml:initialPayment))"/>
			</UpfrontFee>
			<UpfrontFeeAmount>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:feeLeg/fpml:initialPayment/fpml:paymentAmount/fpml:amount"/>
			</UpfrontFeeAmount>
			<UpfrontFeeDate/>
			<UpfrontFeePayer>
				<xsl:value-of select="substring-after(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:creditDefaultSwap/fpml:feeLeg/fpml:initialPayment/fpml:payerPartyReference/@href,'party')"/>
			</UpfrontFeePayer>
			<AttachmentPoint/>
			<ExhaustionPoint/>
			<PublicationDate/>
			<MasterAgreementDate/>
                        <MasterAgreementVersion/>
			<AmendmentTradeDate/>
			<!-- Brokerage -->
			<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:otherPartyPayment"/>
			<!--Non-deliverable-->
			<SettlementCurrency>
				<xsl:choose>
					<xsl:when test="$productType='IRS' or $productType='OIS' or $productType='Swaption' or $productType='Cross Currency IRS'">
						<xsl:choose>
							<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade//fpml:swSettlementProvision/fpml:swSettlementCurrency">
								<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swSettlementProvision/fpml:swSettlementCurrency"/>
							</xsl:when>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swSettlementProvision/fpml:swSettlementCurrency and $referenceCurrency='BRL'">
								<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swSettlementProvision/fpml:swSettlementCurrency"/>
							</xsl:when>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:settlementProvision/fpml:settlementCurrency">
								<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:settlementProvision/fpml:settlementCurrency"/>
							</xsl:when>
						</xsl:choose>
					</xsl:when>
					<xsl:when test="$productType='Cross Currency Basis Swap'">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:settlementProvision/fpml:settlementCurrency"/>
					</xsl:when>
				</xsl:choose>
			</SettlementCurrency>
			<ReferenceCurrency>
				<xsl:choose>
					<xsl:when test="$productType='IRS' or $productType='OIS' or $productType='Swaption' or $productType='Cross Currency IRS'">
						<xsl:choose>
							<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade//fpml:swSettlementProvision/fpml:swNonDeliverableSettlement/fpml:swReferenceCurrency">
								<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swSettlementProvision/fpml:swNonDeliverableSettlement/fpml:swReferenceCurrency"/>
							</xsl:when>
							<xsl:when test="$referenceCurrency='BRL'">
								<xsl:value-of select="$referenceCurrency"/>
							</xsl:when>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:referenceCurrency">
								<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:referenceCurrency"/>
							</xsl:when>
						</xsl:choose>
					</xsl:when>
					<xsl:when test="$productType='Cross Currency Basis Swap'">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:referenceCurrency"/>
					</xsl:when>
				</xsl:choose>
			</ReferenceCurrency>
			<SettlementRateOption>
				<xsl:choose>
					<xsl:when test="$productType='IRS' or $productType='OIS' or $productType='Swaption' or $productType='Cross Currency IRS'">
						<xsl:choose>
							<xsl:when test="/fpml:SWDML/fpml:swShortFormTrade//fpml:swSettlementProvision/fpml:swNonDeliverableSettlement/fpml:swSettlementRateOption">
								<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:swSettlementProvision/fpml:swNonDeliverableSettlement/fpml:swSettlementRateOption"/>
							</xsl:when>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swSettlementProvision/fpml:swNonDeliverableSettlement/fpml:swSettlementRateOption and $referenceCurrency='BRL'">
								<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swSettlementProvision/fpml:swNonDeliverableSettlement/fpml:swSettlementRateOption"/>
							</xsl:when>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:settlementRateOption">
								<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:settlementRateOption"/>
							</xsl:when>
						</xsl:choose>
					</xsl:when>
					<xsl:when test="$productType='Cross Currency Basis Swap'">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:settlementRateOption"/>
					</xsl:when>
				</xsl:choose>
			</SettlementRateOption>
			<NonDeliverable>
				<xsl:if test="$productType='IRS'">
					<xsl:value-of select="/fpml:SWDML/fpml:swShortFormTrade//fpml:nonDeliverable"/>
				</xsl:if>
			</NonDeliverable>
			<FxFixingDate>
				<FxFixingAdjustableDate/>
				<FxFixingPeriod>
					<xsl:choose>
						<xsl:when test="$productType='IRS' or $productType='OIS' or $productType='Swaption' or $productType='Cross Currency IRS'">
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:fxFixingDate/fpml:periodMultiplier"/>
						</xsl:when>
						<xsl:when test="$productType='Cross Currency Basis Swap'">
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:fxFixingDate/fpml:periodMultiplier"/>
						</xsl:when>
					</xsl:choose>
				</FxFixingPeriod>
				<FxFixingDayConvention>
					<xsl:choose>
						<xsl:when test="$productType='IRS' or $productType='OIS' or $productType='Swaption' or $productType='Cross Currency IRS'">
							<xsl:value-of select="substring(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:fxFixingDate/fpml:businessDayConvention,1,4)"/>
						</xsl:when>
						<xsl:when test="$productType='Cross Currency Basis Swap'">
							<xsl:value-of select="substring(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:fxFixingDate/fpml:businessDayConvention,1,4)"/>
						</xsl:when>
					</xsl:choose>
				</FxFixingDayConvention>
				<FxFixingCentres>
					<xsl:choose>
						<xsl:when test="$productType='IRS' or $productType='OIS' or $productType='Swaption' or $productType='Cross Currency IRS'">
							<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:fxFixingDate/fpml:businessCenters">
								<xsl:sort select="."/>
							</xsl:apply-templates>
						</xsl:when>
						<xsl:when test="$productType='Cross Currency Basis Swap'">
							<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:fxFixingDate/fpml:businessCenters">
								<xsl:sort select="."/>
							</xsl:apply-templates>
						</xsl:when>
					</xsl:choose>
				</FxFixingCentres>
			</FxFixingDate>
			<!--Non-deliverable for leg 2 for Cross currency products-->
			<SettlementCurrency_2>
				<xsl:choose>
					<xsl:when test="$productType='Cross Currency IRS'">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:settlementProvision/fpml:settlementCurrency"/>
					</xsl:when>
					<xsl:when test="$productType='Cross Currency Basis Swap'">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:settlementProvision/fpml:settlementCurrency"/>
					</xsl:when>
				</xsl:choose>
			</SettlementCurrency_2>
			<ReferenceCurrency_2>
				<xsl:choose>
					<xsl:when test="$productType='Cross Currency IRS'">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:referenceCurrency"/>
					</xsl:when>
					<xsl:when test="$productType='Cross Currency Basis Swap'">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:referenceCurrency"/>
					</xsl:when>
				</xsl:choose>
			</ReferenceCurrency_2>
			<SettlementRateOption_2>
				<xsl:choose>
					<xsl:when test="$productType='Cross Currency IRS'">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:settlementRateOption"/>
					</xsl:when>
					<xsl:when test="$productType='Cross Currency Basis Swap'">
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:settlementRateOption"/>
					</xsl:when>
				</xsl:choose>
			</SettlementRateOption_2>
			<FxFixingDate_2>
				<FxFixingPeriod_2>
					<xsl:choose>
						<xsl:when test="$productType='Cross Currency IRS'">
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:fxFixingDate/fpml:periodMultiplier"/>
						</xsl:when>
						<xsl:when test="$productType='Cross Currency Basis Swap'">
							<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:fxFixingDate/fpml:periodMultiplier"/>
						</xsl:when>
					</xsl:choose>
				</FxFixingPeriod_2>
				<FxFixingDayConvention_2>
					<xsl:choose>
						<xsl:when test="$productType='Cross Currency IRS'">
							<xsl:value-of select="substring(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:fxFixingDate/fpml:businessDayConvention,1,4)"/>
						</xsl:when>
						<xsl:when test="$productType='Cross Currency Basis Swap'">
							<xsl:value-of select="substring(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:fxFixingDate/fpml:businessDayConvention,1,4)"/>
						</xsl:when>
					</xsl:choose>
				</FxFixingDayConvention_2>
				<FxFixingCentres_2>
					<xsl:choose>
						<xsl:when test="$productType='Cross Currency IRS'">
							<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:fxFixingDate/fpml:businessCenters">
								<xsl:sort select="."/>
							</xsl:apply-templates>
						</xsl:when>
						<xsl:when test="$productType='Cross Currency Basis Swap'">
							<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:settlementProvision/fpml:nonDeliverableSettlement/fpml:fxFixingDate/fpml:businessCenters">
								<xsl:sort select="."/>
							</xsl:apply-templates>
						</xsl:when>
					</xsl:choose>
				</FxFixingCentres_2>
			</FxFixingDate_2>
			<OutsideNovationTradeDate>
				<xsl:if test="$productType='IRS'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swOutsideNovation/fpml:novationTradeDate"/>
				</xsl:if>
			</OutsideNovationTradeDate>
			<OutsideNovationNovationDate>
				<xsl:if test="$productType='IRS'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swOutsideNovation/fpml:novationDate"/>
				</xsl:if>
			</OutsideNovationNovationDate>
			<OutsideNovationOutgoingParty>
				<xsl:if test="$productType='IRS'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swOutsideNovation/fpml:swTransferor/fpml:partyId"/>
				</xsl:if>
			</OutsideNovationOutgoingParty>
			<OutsideNovationIncomingParty>
				<xsl:if test="$productType='IRS'">
					<xsl:variable name="incomingParty" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swOutsideNovation/fpml:transferee/@href)"/>
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:party[@id=$incomingParty]/fpml:partyId"/>
				</xsl:if>
			</OutsideNovationIncomingParty>
			<OutsideNovationRemainingParty>
				<xsl:if test="$productType='IRS'">
					<xsl:variable name="remainingParty" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swOutsideNovation/fpml:remainingParty/@href)"/>
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:party[@id=$remainingParty]/fpml:partyId"/>
				</xsl:if>
			</OutsideNovationRemainingParty>
			<OutsideNovationFullFirstCalculationPeriod>
				<xsl:if test="$productType='IRS'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swOutsideNovation/fpml:fullFirstCalculationPeriod"/>
				</xsl:if>
			</OutsideNovationFullFirstCalculationPeriod>
			<CalcAgentA>
				<xsl:if test="$referenceCurrency='BRL'">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:calculationAgent/fpml:calculationAgentParty[.='AsSpecifiedInMasterAgreement']">As Specified in Master Agreement</xsl:when>
						<xsl:when test="count(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:calculationAgent/fpml:calculationAgentPartyReference)=2">Joint</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:calculationAgent/fpml:calculationAgentPartyReference[$partyA]">My Entity</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:calculationAgent/fpml:calculationAgentPartyReference[$partyB]">Other Entity</xsl:when>
					</xsl:choose>
				</xsl:if>
			</CalcAgentA>
			<AmendmentType>
				<xsl:choose>
					<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swAmendmentType='PartialTermination'">Partial Termination</xsl:when>
					<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swAmendmentType='ErrorCorrection'">Error Correction</xsl:when>
					<xsl:otherwise>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swAmendmentType"/>
					</xsl:otherwise>
				</xsl:choose>
			</AmendmentType>
			<CancellationType>
				<xsl:choose>
					<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swCancellationType='BookedInError'">Booked in Error</xsl:when>
					<xsl:otherwise>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swCancellationType"/>
					</xsl:otherwise>
				</xsl:choose>
			</CancellationType>
			<!-- Tags for Offline Trade Rates product -->
			<OfflineLeg1>
				<xsl:if test="$productType = 'Offline Trade Rates'">
					<xsl:variable name="OfflineProdType" select="string(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swOfflineProductType)"/>
					<xsl:choose>
						<xsl:when test="$offlinefloatingLeg=1">Float</xsl:when>
						<xsl:when test="$offlinefixedLeg=1">Fixed</xsl:when>
						<xsl:when test="$OfflineProdType='FRA' or $OfflineProdType='Cap' or $OfflineProdType='Floor' or $OfflineProdType='Swaption'">Fixed</xsl:when>
						<xsl:otherwise>Unknown</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</OfflineLeg1>
			<OfflineLeg2>
				<xsl:if test="$productType = 'Offline Trade Rates'">
					<xsl:choose>
						<xsl:when test="$offlinefloatingLeg2=2">Float</xsl:when>
						<xsl:when test="$offlinefixedLeg2=2">Fixed</xsl:when>
						<xsl:otherwise>Unknown</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</OfflineLeg2>
			<OfflineSpread>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swSpread/fpml:spread"/>
			</OfflineSpread>
			<OfflineSpreadLeg>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swSpread/fpml:swSpreadLeg"/>
			</OfflineSpreadLeg>
			<OfflineSpreadParty>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swSpread/fpml:payerPartyReference/@href"/>
			</OfflineSpreadParty>
			<!-- Set Rec or Buy direction from the perspective of the originating party, i.e. variable partyA -->
			<OfflineSpreadDirection>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swSpread/fpml:payerPartyReference">
					<xsl:variable name="payer" select="string(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swSpread/fpml:payerPartyReference/@href)"/>
					<xsl:choose>
						<xsl:when test="string($payer)=string($partyA)">Pay</xsl:when>
						<xsl:otherwise>Rec</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</OfflineSpreadDirection>
			<OfflineAdditionalDetails>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swAdditionalDetails"/>
			</OfflineAdditionalDetails>
			<OfflineOrigRef>
				<xsl:if test="$productType='Offline Trade Rates'">
					<xsl:for-each select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swOriginalTradeReferences//fpml:swOriginalTradeReference">
						<xsl:if test="fpml:partyReference/@href = /fpml:SWDML//fpml:swOriginatorPartyReference/@href">
							<!-- originator party -->
							<xsl:value-of select="fpml:swTradeReference"/>
						</xsl:if>
					</xsl:for-each>
				</xsl:if>
			</OfflineOrigRef>
			<OfflineOrigRef_2>
				<xsl:if test="$productType='Offline Trade Rates'">
					<xsl:for-each select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swOriginalTradeReferences//fpml:swOriginalTradeReference">
						<xsl:if test="fpml:partyReference/@href != /fpml:SWDML//fpml:swOriginatorPartyReference/@href">
							<xsl:value-of select="fpml:swTradeReference"/>
						</xsl:if>
					</xsl:for-each>
				</xsl:if>
			</OfflineOrigRef_2>
			<OfflineTradeDesk>
				<xsl:if test="$productType='Offline Trade Rates'">
					<xsl:for-each select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swOriginalTradeReferences//fpml:swOriginalTradeReference">
						<xsl:if test="fpml:partyReference/@href = /fpml:SWDML//fpml:swOriginatorPartyReference/@href">
							<!-- originator party -->
							<xsl:value-of select="fpml:swTradeDesk"/>
						</xsl:if>
					</xsl:for-each>
				</xsl:if>
			</OfflineTradeDesk>
			<OfflineTradeDesk_2>
				<xsl:if test="$productType='Offline Trade Rates'">
					<xsl:for-each select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swOriginalTradeReferences//fpml:swOriginalTradeReference">
						<xsl:if test="fpml:partyReference/@href != /fpml:SWDML//fpml:swOriginatorPartyReference/@href">
							<xsl:value-of select="fpml:swTradeDesk"/>
						</xsl:if>
					</xsl:for-each>
				</xsl:if>
			</OfflineTradeDesk_2>
			<OfflineProductType>
				<xsl:if test="$productType='Offline Trade Rates'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swOfflineProductType"/>
				</xsl:if>
			</OfflineProductType>
			<OfflineExpirationDate>
				<xsl:if test="$productType='Offline Trade Rates'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:expirationDate"/>
				</xsl:if>
			</OfflineExpirationDate>
			<OfflineOptionType>
				<xsl:if test="$productType='Offline Trade Rates'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swOfflineTrade/fpml:swOptionType"/>
				</xsl:if>
			</OfflineOptionType>
			<!-- dummy equity tags-->
			<EquityRic/>
			<OptionQuantity/>
			<OptionNumberOfShares/>
			<Price/>
			<PricePerOptionCurrency/>
			<ExchangeLookAlike/>
			<AdjustmentMethod/>
			<MasterConfirmationDate/>
			<Multiplier/>
			<OptionExchange/>
			<RelatedExchange/>
			<DefaultSettlementMethod/>
			<SettlementPriceDefaultElectionMethod/>
			<DesignatedContract/>
			<FxDeterminationMethod/>
			<SWFXRateSource/>
			<SWFXRateSourcePage/>
			<SWFXHourMinuteTime/>
			<SWFXBusinessCenter/>
			<SettlementMethodElectionDate/>
			<SettlementMethodElectingParty/>
			<SettlementDateOffset/>
			<SettlementType/>
			<MultipleExchangeIndexAnnex/>
			<ComponentSecurityIndexAnnex/>
			<LocalJurisdiction/>
			<OptionHedgingDisruption/>
			<OptionLossOfStockBorrow/>
			<OptionMaximumStockLoanRate/>
			<OptionIncreasedCostOfStockBorrow/>
			<OptionInitialStockLoanRate/>
			<OptionIncreasedCostOfHedging/>
			<OptionForeignOwnershipEvent/>
			<OptionEntitlement/>
			<ReferencePriceSource/>
			<ReferencePricePage/>
			<ReferencePriceTime/>
			<ReferencePriceCity/>
			<MinimumNumberOfOptions/>
			<IntegralMultiple/>
			<MaximumNumberOfOptions/>
			<ExerciseCommencementDate/>
			<BermudaExerciseDates>
				<BermudaExerciseDate/>
			</BermudaExerciseDates>
			<BermudaFrequency/>
			<BermudaFirstDate/>
			<BermudaFinalDate/>
			<LatestExerciseTimeMethod/>
			<LatestExerciseSpecificTime/>
			<DcCurrency/>
			<DcDelta/>
			<DcEventTypeA/>
			<DcExchange/>
			<DcExpiryDate/>
			<DcFuturesCode/>
			<DcOffshoreCross/>
			<DcOffshoreCrossLocation/>
			<DcPrice/>
			<DcQuantity/>
			<DcRequired/>
			<DcRic/>
			<DcDescription/>
			<AveragingInOut/>
			<AveragingDateTimes>
				<AveragingDate/>
			</AveragingDateTimes>
			<MarketDisruption/>
			<AveragingFrequency/>
			<AveragingStartDate/>
			<AveragingEndDate/>
			<AveragingBusinessDayConvention/>
			<ReferenceFXRate/>
			<HedgeLevel/>
			<Basis/>
			<ImpliedLevel/>
			<PremiumPercent/>
			<StrikePercent/>
			<BaseNotional/>
			<BaseNotionalCurrency/>
			<!-- DIVIDEND SWAP dummy tags-->
			<BreakOutTrade/>
			<SplitCollateral/>
			<OpenUnits/>
			<DeclaredCashDividendPercentage/>
			<DeclaredCashEquivalentDividendPercentage/>
			<DividendPayer/>
			<DividendReceiver/>
			<DividendPeriods>
				<DividendPeriod>
					<DividendPeriodId/>
					<UnadjustedStartDate/>
					<UnadjustedEndDate/>
					<PaymentDateReference/>
					<FixedStrike/>
					<DividendValuationDateReference/>
					<DividendValuationDate/>
				</DividendPeriod>
			</DividendPeriods>
			<SpecialDividends/>
			<MaterialDividend/>
			<FixedPayer/>
			<FixedReceiver/>
			<FixedPeriods>
				<FixedPayment>
					<DivSwapFixedAmount/>
					<DivSwapFixedDateOffset/>
					<DivSwapFixedDateRelativeTo/>
				</FixedPayment>
			</FixedPeriods>
			<!-- FIELDS INTRODUCED FOR EQUITY CLIQUET OPTIONS BEGIN HERE -->
			<!-- FIELDS INTRODUCED FOR EQUITY SPREAD OPTIONS BEGIN HERE -->
			<EquityAveragingObservations>
				<EquityAveragingObservation>
					<EquityAveragingDate/>
					<EquityAveragingWeight/>
				</EquityAveragingObservation>
			</EquityAveragingObservations>
			<EquityInitialSpot/>
			<EquityCap/>
			<EquityCapPercentage/>
			<EquityFloor/>
			<EquityFloorPercentage/>
			<!-- FIELDS INTRODUCED FOR EQUITY SPREAD OPTIONS END HERE -->
			<EquityNotional/>
			<EquityNotionalCurrency/>
			<EquityFrequency/>
			<EquityValuationMethod/>
			<EquityFrequencyConvention/>
			<EquityFreqFirstDate/>
			<EquityFreqFinalDate/>
			<EquityFreqRoll/>
			<EquityListedValuationDates>
				<EquityListedValuationDate/>
			</EquityListedValuationDates>
			<EquityListedDatesConvention/>
			<!-- FIELDS INTRODUCED FOR EQUITY CLIQUET OPTIONS END HERE -->
			<!-- STRATEGIES dummy tags-->
			<StrategyType/>
			<StrategyDeltaLeg/>
			<StrategyDeltaQuantity/>
			<StrategyComments/>
			<StrategyLegs>
				<StrategyLeg>
					<SlDirectionA/>
					<SlLegId/>
					<SlExpirationDate/>
					<SlNumberOfOptions/>
					<SlOptionType/>
					<SlPayAmount/>
					<SlPricePerOptionAmount/>
					<SlStrikePrice/>
					<SlFwdStrikePercentage/>
					<SlFwdStrikeDate/>
					<SlPremiumPercent/>
					<SlStrikePercent/>
					<SlBaseNotional/>
				</StrategyLeg>
			</StrategyLegs>
			<VegaNotional/>
			<ExpectedN/>
			<ExpectedNOverride/>
			<VarianceAmount/>
			<VarianceStrikePrice/>
			<VolatilityStrikePrice/>
			<VarianceCapIndicator/>
			<VarianceCapFactor/>
			<TotalVarianceCap/>
			<TotalVolatilityCap/>
			<ObservationStartDate/>
			<ValuationDate/>
			<InitialSharePriceOrIndexLevel/>
			<ClosingSharePriceOrClosingIndexLevelIndicator/>
			<FuturesPriceValuation/>
			<AllDividends/>
			<SettlementCurrencyVegaNotional/>
			<VegaFxRate/>
			<HolidayDates/>
			<!--DISPERSION DUMMY TAGS-->
			<DispLegs>
				<DispLeg>
					<DispLegId/>
					<DispLegVersionId/>
					<DispLegPayer/>
					<DispLegReceiver/>
					<DispEquityRic/>
					<DispEquityRelEx/>
					<DispVegaNotional/>
					<DispExpectedN/>
					<DispSettlementDateOffset/>
					<DispVarianceAmount/>
					<DispShareVarCurrency/>
					<DispVarianceStrikePrice/>
					<DispVarianceCapIndicator/>
					<DispVarianceCapFactor/>
					<DispVegaNotionalAmount/>
					<DispObservationStartDate/>
					<DispValuationDate/>
					<DispInitialLevel/>
					<DispClosingLevelIndicator/>
					<DispFuturesPriceValuation/>
					<DispAllDividends/>
				</DispLeg>
			</DispLegs>
			<DispLegsSW>
				<DispLegSW>
					<DispCorrespondingLeg/>
					<DispVolatilityStrikePrice/>
					<DispHolidayDates/>
					<DispExpectedNOverride/>
					<DispShareWeight/>
				</DispLegSW>
			</DispLegsSW>
			<!-- BEGIN: FIELDS INTRODUCED FOR EQUITY SWAP -->
			<BulletIndicator/>
			<DocsSelection/>
			<NovationReporting>
				<Novated/>
				<NewNovated/>
			</NovationReporting>
			<InterestLegDrivenIndicator/>
			<EquityFrontStub/>
			<EquityEndStub/>
			<InterestFrontStub/>
			<InterestEndStub/>
			<FixedRateIndicator/>
			<EswFixingDateOffset/>
			<DividendPaymentDates/>
			<DividendPaymentOffset/>
			<DividendPercentage/>
			<DividendReinvestment/>
			<EswDeclaredCashDividendPercentage/>
			<EswDeclaredCashEquivalentDividendPercentage/>
			<EswDividendSettlementCurrency/>
			<EswNonCashDividendTreatment/>
			<EswDividendComposition/>
			<EswSpecialDividends/>
			<EswDividendValuationOffset/>
			<EswDividendValuationFrequency/>
			<EswDividendInitialValuation/>
			<EswDividendFinalValuation/>
			<EswDividendValuationDay/>
			<EswDividendValuationCustomDatesInterim>
				<EswDividendValuationCustomDateInterim/>
			</EswDividendValuationCustomDatesInterim>
			<EswDividendValuationCustomDateFinal/>
			<ExitReason>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swExitReason"/>
			</ExitReason>
			<!-- Using <TransactionDate> for Rates products to represent the date that an Amendment is agreed -->
			<TransactionDate>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swModificationTradeDate">
					<xsl:call-template name="formatDate">
						<xsl:with-param name="date" select="string(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swModificationTradeDate)"/>
					</xsl:call-template>
				</xsl:if>
			</TransactionDate>
			<!-- Using <EffectiveDate> for Rates products to represent Amendments' Effective Date -->
			<EffectiveDate>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swModificationEffectiveDate">
					<xsl:call-template name="formatDate">
						<xsl:with-param name="date" select="string(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swModificationEffectiveDate)"/>
					</xsl:call-template>
				</xsl:if>
			</EffectiveDate>
			<EquityHolidayCentres/>
			<OtherValuationBusinessCenters/>
			<EswFuturesPriceValuation/>
			<EswFpvFinalPriceElectionFallback/>
			<EswDesignatedMaturity/>
            <EswEquityValConvention/>
			<EswInterestFloatConvention/>
			<EswInterestFloatDayBasis/>
			<EswInterestFloatingRateIndex/>
			<EswInterestFixedRate/>
			<EswInterestSpreadOverIndex/>
			<EswLocalJurisdiction/>
			<EswReferencePriceSource/>
			<EswReferencePricePage/>
			<EswReferencePriceTime/>
			<EswReferencePriceCity/>
			<EswNotionalAmount/>
			<EswNotionalCurrency/>
			<EswOpenUnits/>
			<FeeIn/>
			<FeeInOutIndicator/>
			<FeeOut/>
			<FinalPriceDefaultElection/>
			<FinalValuationDate/>
			<FullyFundedAmount/>
			<FullyFundedIndicator/>
			<InitialPrice/>
            <InitialPriceElection/>
			<EquityNotionalReset/>
			<EswReferenceInitialPrice/>
			<EswReferenceFXRate/>
			<PaymentDateOffset/>
			<PaymentFrequency/>
			<EswFixingHolidayCentres/>
			<EswPaymentHolidayCentres/>
			<ReturnType/>
			<Synthetic/>
			<TerminationDate/>
			<ValuationDay/>
			<PaymentDay/>
			<ValuationFrequency/>
			<ValuationStartDate/>
			<EswSchedulingMethod/>
			<EswValuationDates/>
			<EswFixingDates/>
			<EswInterestLegPaymentDates/>
			<EswEquityLegPaymentDates/>
			<EswCompoundingDates/>
			<EswCompoundingMethod/>
			<EswCompoundingFrequency/>
			<EswInterpolationMethod/>
			<EswInterpolationPeriod/>
			<EswAveragingDatesIndicator/>
			<EswADTVIndicator/>
			<EswLimitationPercentage/>
			<EswLimitationPeriod/>
			<EswStockLoanRateIndicator/>
			<EswMaximumStockLoanRate/>
			<EswInitialStockLoanRate/>
			<EswOptionalEarlyTermination/>
			<EswBreakFundingRecovery/>
			<EswBreakFeeElection/>
			<EswBreakFeeRate/>
			<EswFinalPriceFee/>
			<EswEarlyFinalValuationDateElection/>
			<EswEarlyTerminationElectingParty/>
			<EswInsolvencyFiling/>
			<EswLossOfStockBorrow/>
			<EswIncreasedCostOfStockBorrow/>
			<EswBulletCompoundingSpread/>
			<EswSpecifiedExchange/>
			<!-- END: FIELDS INTRODUCED FOR EQUITY SWAP -->
			<!-- BEGIN: FIELDS INTRODUCED FOR CREDIT C=C -->
			<NCCreditProductType/>
			<NCIndivTradeSummary>
				<NCIndivNCMId/>
				<NCIndivMWId/>
				<NCIndivORFundId/>
				<NCIndivORFund/>
				<NCIndivRPFundId/>
				<NCIndivRPFund/>
				<NCIndivEEFundId/>
				<NCIndivEEFund/>
				<NCIndivNotionalAmount/>
				<NCIndivNotionalCurrency/>
				<NCIndivFeeAmount/>
				<NCIndivFeeCurrency/>
				<NCIndivStatus/>
			</NCIndivTradeSummary>
			<NCNovationBlockID/>
			<NCNCMID/>
			<NCRPOldTRN/>
			<NCCEqualsCEligible/>
			<NCSummaryLinkID/>
			<NCORFundId/>
			<NCORFundName/>
			<NCRPFundId/>
			<NCRPFundName/>
			<NCEEFundId/>
			<NCEEFundName/>
			<NCRecoveryFactor/>
			<NCFixedSettlement/>
			<NCSwaptionDocsType/>
			<NCAdditionalMatrixProvision/>
			<NCSwaptionPublicationDate/>
			<NCOptionDirectionA/>
			<!-- END: FIELDS INTRODUCED FOR CREDIT C=C -->
			<EquityBackLoadingFlag/>
			<MigrationReferences>
				<MigrationReference>
					<MigrationIDParty/>
					<MigrationID/>
				</MigrationReference>
			</MigrationReferences>
			<Rule15A-6/>
			<HedgingParty>
				<HedgingPartyOccurrence/>
			</HedgingParty>
			<DeterminingParty>
				<DeterminingPartyOccurrence/>
			</DeterminingParty>
			<CalculationAgent>
				<CalculationAgentOccurrence/>
			</CalculationAgent>
			<IndependentAmount2>
				<Payer/>
				<Currency/>
				<Amount/>
			</IndependentAmount2>
			<NotionalFutureValue>
				<xsl:if test="$referenceCurrency='BRL'">
					<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swFutureValue/fpml:swNotionalFutureValue/fpml:amount"/>
				</xsl:if>
			</NotionalFutureValue>
			<NotionalSchedule>
				<xsl:if test="$productType='IRS'">
					<!-- Fixed Leg -->
					<xsl:for-each select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:step">
						<xsl:call-template name="formatNotionalSchedule">
							<xsl:with-param name="position" select="string(position())"/>
							<xsl:with-param name="leg" select="string($fixedLeg)"/>
						</xsl:call-template>
					</xsl:for-each>
					<!-- if NOT the above and fixedRateSchedule exists, do a "for each step" there -->
					<xsl:if test="not(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:step)">
						<xsl:for-each select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:fixedRateSchedule/fpml:step">
							<xsl:call-template name="formatNotionalSchedule">
								<xsl:with-param name="position" select="string(position())"/>
								<xsl:with-param name="leg" select="string($fixedLeg)"/>
							</xsl:call-template>
						</xsl:for-each>
					</xsl:if>
				</xsl:if>
				<!-- Floating Leg -->
				<xsl:if test="$productType='IRS' or $productType='Single Currency Basis Swap'">
					<xsl:for-each select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:step">
						<xsl:call-template name="formatNotionalSchedule">
							<xsl:with-param name="position" select="string(position())"/>
							<xsl:with-param name="leg" select="string($floatingLeg)"/>
						</xsl:call-template>
					</xsl:for-each>
					<!-- if NOT the above and spreadSchedule exists, do a "for each step" there -->
					<xsl:if test="not(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:step)">
						<xsl:for-each select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:spreadSchedule/fpml:step">
							<xsl:call-template name="formatNotionalSchedule">
								<xsl:with-param name="position" select="string(position())"/>
								<xsl:with-param name="leg" select="string($floatingLeg)"/>
							</xsl:call-template>
						</xsl:for-each>
					</xsl:if>
				</xsl:if>
				<!-- Floating Leg 2-->
				<xsl:if test="$productType='Single Currency Basis Swap'">
					<xsl:for-each select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:step">
						<xsl:call-template name="formatNotionalSchedule">
							<xsl:with-param name="position" select="string(position())"/>
							<xsl:with-param name="leg" select="string($floatingLeg2)"/>
						</xsl:call-template>
					</xsl:for-each>
					<!-- if NOT the above and spreadSchedule exists, do a "for each step" there -->
					<xsl:if test="not(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:step)">
						<xsl:for-each select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:spreadSchedule/fpml:step">
							<xsl:call-template name="formatNotionalSchedule">
								<xsl:with-param name="position" select="string(position())"/>
								<xsl:with-param name="leg" select="string($floatingLeg2)"/>
							</xsl:call-template>
						</xsl:for-each>
					</xsl:if>
				</xsl:if>
			</NotionalSchedule>
			<SendForPublishing/>
			<SubscriberId/>
			<ModifiedEquityDelivery/>
			<SettledEntityMatrixSource/>
			<SettledEntityMatrixDate/>
			<AdditionalTerms/>
			<NovationInitiatedBy>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade/fpml:novation">
					<xsl:choose>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:swNovationInitiatorReference/@href = /fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:transferor/@href">Transferor</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:swNovationInitiatorReference/@href = /fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:transferee/@href">Transferee</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:swNovationInitiatorReference/@href = /fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:remainingParty/@href">RemainingParty</xsl:when>
						<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:swNovationInitiatorReference/@href = /fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:otherRemainingParty/@href">RemainingParty</xsl:when>
						<xsl:otherwise>Transferor</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</NovationInitiatedBy>
			<ReportingData>
				<PriorUSI/>
				<UPI/>
			</ReportingData>
			<!-- Start DF Fields -->
			<!-- New call-template (template is in included .xsl) -->
			<xsl:call-template name="outputCommonReportingFields">
				<xsl:with-param name="reportingData" select="$reportingData"/>
			</xsl:call-template>
			<!-- End DF Fields -->
            <!-- Mid Market Price Fields -->
            <!-- if the mid market price has no children then we are blanking it all -->
            <xsl:for-each select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swBusinessConductDetails/fpml:swMidMarketPrice">
              <xsl:choose>
                <xsl:when test="fpml:swUnit | fpml:swAmount | fpml:swCurrency">
                  <!-- Got children - use values. -->
                  <MidMarketPriceType>
                    <xsl:value-of select="fpml:swUnit"/>
                  </MidMarketPriceType>
                  <MidMarketPriceValue>
                    <xsl:value-of select="fpml:swAmount"/>
                  </MidMarketPriceValue>
                  <xsl:choose>
                    <xsl:when test="fpml:swUnit='Price'">
                      <MidMarketPriceCurrency>
                        <xsl:value-of select="fpml:swCurrency"/>
                      </MidMarketPriceCurrency>
                    </xsl:when>
                    <xsl:otherwise>
                      <IntentToBlankMidMarketCurrency>true</IntentToBlankMidMarketCurrency>
                    </xsl:otherwise>
                  </xsl:choose>
                </xsl:when>
                <xsl:otherwise>
                  <IntentToBlankMidMarketPrice>true</IntentToBlankMidMarketPrice>
                </xsl:otherwise>
              </xsl:choose>
            </xsl:for-each>
            <!-- Novation Fee MMP -->
            <xsl:for-each select="/fpml:SWDML/fpml:swLongFormTrade/fpml:novation/fpml:swBusinessConductDetails/fpml:swMidMarketPrice">
              <xsl:choose>
                <xsl:when test="fpml:swUnit | fpml:swAmount | fpml:swCurrency">
                  <!-- Got children - use values. -->
                  <NovationFeeMidMarketPriceType>
                    <xsl:value-of select="fpml:swUnit"/>
                  </NovationFeeMidMarketPriceType>
                  <NovationFeeMidMarketPriceValue>
                    <xsl:value-of select="fpml:swAmount"/>
                  </NovationFeeMidMarketPriceValue>
                  <xsl:choose>
                    <xsl:when test="fpml:swUnit='Price'">
                      <NovationFeeMidMarketPriceCurrency>
                        <xsl:value-of select="fpml:swCurrency"/>
                      </NovationFeeMidMarketPriceCurrency>
                    </xsl:when>
                    <xsl:otherwise>
                      <NovationFeeIntentToBlankMidMarketCurrency>true</NovationFeeIntentToBlankMidMarketCurrency>
                    </xsl:otherwise>
                  </xsl:choose>
                </xsl:when>
                <xsl:otherwise>
                  <NovationFeeIntentToBlankMidMarketPrice>true</NovationFeeIntentToBlankMidMarketPrice>
                </xsl:otherwise>
              </xsl:choose>
            </xsl:for-each>

            <!-- mid market -->
			<!-- End Mid Market Price Fields -->
			<!--- GENERIC PRODUCTS -->
			<DFEmbeddedOptionType/>
			<GenProdPrimaryAssetClass/>
      			<GenProdSecondaryAssetClass/>
			<ProductId/>
			<OptionDirectionA/>
			<OptionPremium/>
			<OptionPremiumCurrency/>
			<OptionStrike/>
			<OptionStrikeType/>
			<FirstExerciseDate/>
			<FloatingDayCountConvention/>
			<DayCountConvention/>
			<GenProdUnderlyer>
				<UnderlyerType/>
				<UnderlyerDescription/>
				<UnderlyerDirectionA/>
				<UnderlyerFixedRate/>
				<UnderlyerIDCode/>
				<UnderlyerIDType/>
				<UnderlyerReferenceCurrency/>
				<UnderlyerFXCurrency/>
			</GenProdUnderlyer>
			<GenProdNotional>
				<NotionalCurrency/>
				<NotionalUnit/>
				<Notional/>
			</GenProdNotional>
			<ResetFrequency/>
			<DayCountFraction>
				<Schema/>
				<Fraction/>
			</DayCountFraction>
			<!--- END GENERIC PRODUCTS -->
			
			<!--- CLEARING OUTSIDE MW -->
			<ClearingOutsideMW>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swClearingOutsideMW"/>
			</ClearingOutsideMW>
			<ClearingOutsideMWStatus>
				<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swClearingOutsideMWStatus"/>
			</ClearingOutsideMWStatus>
			<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swClearingDetails"/>

        </SWDMLTrade>
	</xsl:template>
	
	<xsl:template match="fpml:swClearingDetails">
		<ClearingDetails>
			<ClearingStatus>
				<xsl:value-of select="fpml:swClearingStatus"/>
			</ClearingStatus>
			<ClearingHouseTradeID>
				<xsl:value-of select="fpml:swClearingHouseTradeID"/>
			</ClearingHouseTradeID>
			<ClearingHouseUpfrontFeeSettlementDate>
				<xsl:value-of select="fpml:swClearingHouseUpfrontFeeSettlementDate"/>
			</ClearingHouseUpfrontFeeSettlementDate>
			<ClearingHousePreferredISIN>
				<xsl:value-of select="fpml:swClearingHousePreferredISIN"/>
			</ClearingHousePreferredISIN>
			<ClearedTimestamp>
				<xsl:value-of select="fpml:swClearedTimestamp"/>
			</ClearedTimestamp>
			<ClearedUSINamespace>
				<xsl:value-of select="fpml:swClearedUSI/fpml:swIssuer"/>
			</ClearedUSINamespace>
			<ClearedUSI>
				<xsl:value-of select="fpml:swClearedUSI/fpml:swTradeId"/>
			</ClearedUSI>
			<ClearedUTINamespace>
				<xsl:value-of select="fpml:swClearedUTI/fpml:swIssuer"/>
			</ClearedUTINamespace>
			<ClearedUTI>
				<xsl:value-of select="fpml:swClearedUTI/fpml:swTradeId"/>
			</ClearedUTI>
		</ClearingDetails>
	</xsl:template>
	
	<xsl:template name="formatNotionalSchedule">
		<xsl:param name="position"/>
		<xsl:param name="leg"/>
		<xsl:choose>
			<xsl:when test="$leg=$floatingLeg">
				<FloatLegNotionalStep>
					<FloatRollDates>
						<xsl:choose>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$leg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:step[position()= $position]/fpml:stepDate">
								<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$leg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:step[position()= $position]/fpml:stepDate"/>
							</xsl:when>
							<xsl:otherwise>
								<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$leg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:spreadSchedule/fpml:step[position()= $position]/fpml:stepDate"/>
							</xsl:otherwise>
						</xsl:choose>
					</FloatRollDates>
					<FloatNotionals>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$leg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:step[position()= $position]/fpml:stepValue"/>
					</FloatNotionals>
					<FloatSpreads>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$leg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:spreadSchedule/fpml:step[position()= $position]/fpml:stepValue"/>
					</FloatSpreads>
				</FloatLegNotionalStep>
			</xsl:when>
			<xsl:when test="$leg=$floatingLeg2">
				<FloatLegNotionalStep2>
					<FloatRollDates2>
						<xsl:choose>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$leg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:step[position()= $position]/fpml:stepDate">
								<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$leg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:step[position()= $position]/fpml:stepDate"/>
							</xsl:when>
							<xsl:otherwise>
								<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$leg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:spreadSchedule/fpml:step[position()= $position]/fpml:stepDate"/>
							</xsl:otherwise>
						</xsl:choose>
					</FloatRollDates2>
					<FloatNotionals2>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$leg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:step[position()= $position]/fpml:stepValue"/>
					</FloatNotionals2>
					<FloatSpreads2>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$leg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:spreadSchedule/fpml:step[position()= $position]/fpml:stepValue"/>
					</FloatSpreads2>
				</FloatLegNotionalStep2>
			</xsl:when>
			<xsl:when test="$leg=$fixedLeg">
				<FixedLegNotionalStep>
					<FixedPaymentDates>
						<xsl:choose>
							<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$leg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:step[position()= $position]/fpml:stepDate">
								<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$leg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:step[position()= $position]/fpml:stepDate"/>
							</xsl:when>
							<xsl:otherwise>
								<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$leg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:fixedRateSchedule/fpml:step[position()= $position]/fpml:stepDate"/>
							</xsl:otherwise>
						</xsl:choose>
					</FixedPaymentDates>
					<FixedNotionals>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$leg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:step[position()= $position]/fpml:stepValue"/>
					</FixedNotionals>
					<FixedRates>
						<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$leg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:fixedRateSchedule/fpml:step[position()= $position]/fpml:stepValue"/>
					</FixedRates>
				</FixedLegNotionalStep>
			</xsl:when>
		</xsl:choose>
	</xsl:template>
	<xsl:template match="fpml:businessCenters">
		<xsl:for-each select="fpml:businessCenter">
			<xsl:value-of select="."/>
			<xsl:if test="../fpml:businessCenter[last()]!=.">; </xsl:if>
		</xsl:for-each>
	</xsl:template>
	<xsl:template match="fpml:cashSettlementReferenceBanks">
		<xsl:for-each select="fpml:referenceBank">
			<xsl:value-of select="fpml:referenceBankId"/>
			<xsl:if test="../fpml:referenceBank[last()]!=.">; </xsl:if>
		</xsl:for-each>
	</xsl:template>
	<xsl:template match="fpml:additionalPayment|fpml:payment">
		<AdditionalPayment>
			<PaymentDirectionA>
				<xsl:variable name="payer" select="string(fpml:payerPartyReference/@href)"/>
				<!-- Standard Additional Payment -->
				<!-- For Novations partyA is always the Outgoing Party (i.e. the Transferor) so this is still true -->
				<xsl:choose>
					<xsl:when test="string($payer)=string($partyA)">Pay</xsl:when>
					<xsl:otherwise>Rec</xsl:otherwise>
				</xsl:choose>
			</PaymentDirectionA>
			<Reason>
				<xsl:choose>
					<xsl:when test="$productType = 'Offline Trade Rates' and ../fpml:payment">NovationConsent</xsl:when>
					<xsl:when test="../fpml:novation/fpml:payment">
						<xsl:choose>
							<xsl:when test="../fpml:novation/fpml:payment/fpml:paymentType='Novation Notional Exchange'">Novation Notional Exchange</xsl:when>
							<xsl:otherwise>Novation</xsl:otherwise>
						</xsl:choose>
					</xsl:when>
					<xsl:otherwise>
						<xsl:value-of select="fpml:paymentType"/>
					</xsl:otherwise>
				</xsl:choose>
			</Reason>
			<Currency>
				<xsl:value-of select="fpml:paymentAmount/fpml:currency"/>
			</Currency>
			<Amount>
				<xsl:value-of select="fpml:paymentAmount/fpml:amount"/>
			</Amount>
			<Date>
				<xsl:if test="fpml:paymentDate">
					<xsl:call-template name="formatDate">
						<xsl:with-param name="date" select="string(fpml:paymentDate/fpml:unadjustedDate)"/>
					</xsl:call-template>
				</xsl:if>
			</Date>
			<Convention>
				<xsl:value-of select="substring(fpml:paymentDate/fpml:dateAdjustments/fpml:businessDayConvention,1,4)"/>
			</Convention>
			<Holidays>
				<xsl:apply-templates select="fpml:paymentDate/fpml:dateAdjustments/fpml:businessCenters"/>
			</Holidays>
			<LegalEntity>
				<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade//fpml:novation">
					<xsl:choose>
						<xsl:when test="$productType = 'Offline Trade Rates'">
							<xsl:choose>
								<xsl:when test="$partyE = $partyA">
									<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swOfflineTrade//fpml:party[@id=$partyF]/fpml:partyId"/>
								</xsl:when>
								<xsl:otherwise>
									<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swOfflineTrade//fpml:party[@id=$partyE]/fpml:partyId"/>
								</xsl:otherwise>
							</xsl:choose>
						</xsl:when>
						<xsl:otherwise>
							<xsl:choose>
								<xsl:when test="$partyE = $partyA">
									<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML//fpml:party[@id=$partyF]/fpml:partyId"/>
								</xsl:when>
								<xsl:otherwise>
									<xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML//fpml:party[@id=$partyE]/fpml:partyId"/>
								</xsl:otherwise>
							</xsl:choose>
						</xsl:otherwise>
					</xsl:choose>
				</xsl:if>
			</LegalEntity>
		</AdditionalPayment>
	</xsl:template>
	<xsl:template match="fpml:documentation">
		<xsl:for-each select="fpml:contractualDefinitions">
			<xsl:apply-templates select="."/>
			<xsl:if test="../fpml:contractualDefinitions[last()]!=.">; </xsl:if>
		</xsl:for-each>
	</xsl:template>
	<xsl:template name="formatDate">
		<xsl:param name="date"/>
		<xsl:variable name="month" select="string(substring($date,6,2))"/>
		<xsl:value-of select="substring($date,9,2)"/>-<xsl:choose>
			<xsl:when test="$month='01'">Jan</xsl:when>
			<xsl:when test="$month='02'">Feb</xsl:when>
			<xsl:when test="$month='03'">Mar</xsl:when>
			<xsl:when test="$month='04'">Apr</xsl:when>
			<xsl:when test="$month='05'">May</xsl:when>
			<xsl:when test="$month='06'">Jun</xsl:when>
			<xsl:when test="$month='07'">Jul</xsl:when>
			<xsl:when test="$month='08'">Aug</xsl:when>
			<xsl:when test="$month='09'">Sep</xsl:when>
			<xsl:when test="$month='10'">Oct</xsl:when>
			<xsl:when test="$month='11'">Nov</xsl:when>
			<xsl:when test="$month='12'">Dec</xsl:when>
			<xsl:otherwise>???</xsl:otherwise>
		</xsl:choose>-<xsl:value-of select="substring($date,1,4)"/>
	</xsl:template>
	<xsl:template name="formatTime">
		<xsl:param name="time"/>
		<xsl:choose>
			<xsl:when test="$time='00:00:00'">12midnight</xsl:when>
			<xsl:when test="$time='01:00:00'">1am</xsl:when>
			<xsl:when test="$time='02:00:00'">2am</xsl:when>
			<xsl:when test="$time='03:00:00'">3am</xsl:when>
			<xsl:when test="$time='04:00:00'">4am</xsl:when>
			<xsl:when test="$time='05:00:00'">5am</xsl:when>
			<xsl:when test="$time='06:00:00'">6am</xsl:when>
			<xsl:when test="$time='07:00:00'">7am</xsl:when>
			<xsl:when test="$time='08:00:00'">8am</xsl:when>
			<xsl:when test="$time='09:00:00'">9am</xsl:when>
			<xsl:when test="$time='09:30:00'">9:30am</xsl:when>
			<xsl:when test="$time='09:55:00'">9:55am</xsl:when>
			<xsl:when test="$time='10:00:00'">10am</xsl:when>
			<xsl:when test="$time='10:30:00'">10:30am</xsl:when>
			<xsl:when test="$time='11:00:00'">11am</xsl:when>
			<xsl:when test="$time='11:10:00'">11:10am</xsl:when>
			<xsl:when test="$time='11:15:00'">11:15am</xsl:when>
			<xsl:when test="$time='11:30:00'">11:30am</xsl:when>
			<xsl:when test="$time='11:40:00'">11:40am</xsl:when>
			<xsl:when test="$time='12:00:00'">12noon</xsl:when>
			<xsl:when test="$time='12:10:00'">12:10pm</xsl:when>
			<xsl:when test="$time='12:15:00'">12:15pm</xsl:when>
			<xsl:when test="$time='12:30:00'">12:30pm</xsl:when>
			<xsl:when test="$time='12:40:00'">12:40pm</xsl:when>
			<xsl:when test="$time='13:00:00'">1pm</xsl:when>
			<xsl:when test="$time='13:15:00'">1:15pm</xsl:when>
			<xsl:when test="$time='13:30:00'">1:30pm</xsl:when>
			<xsl:when test="$time='14:00:00'">2pm</xsl:when>
			<xsl:when test="$time='14:10:00'">2:10pm</xsl:when>
			<xsl:when test="$time='14:15:00'">2:15pm</xsl:when>
			<xsl:when test="$time='14:30:00'">2:30pm</xsl:when>
			<xsl:when test="$time='14:45:00'">2:45pm</xsl:when>
			<xsl:when test="$time='15:00:00'">3pm</xsl:when>
			<xsl:when test="$time='15:15:00'">3:15pm</xsl:when>
			<xsl:when test="$time='15:30:00'">3:30pm</xsl:when>
			<xsl:when test="$time='16:00:00'">4pm</xsl:when>
			<xsl:when test="$time='16:30:00'">4:30pm</xsl:when>
			<xsl:when test="$time='17:00:00'">5pm</xsl:when>
			<xsl:when test="$time='18:00:00'">6pm</xsl:when>
			<xsl:when test="$time='19:00:00'">7pm</xsl:when>
			<xsl:when test="$time='20:00:00'">8pm</xsl:when>
			<xsl:when test="$time='21:00:00'">9pm</xsl:when>
			<xsl:when test="$time='22:00:00'">10pm</xsl:when>
			<xsl:when test="$time='23:00:00'">11pm</xsl:when>
			<xsl:otherwise>???</xsl:otherwise>
		</xsl:choose>
	</xsl:template>
	<xsl:template name="calculateTenor">
		<xsl:param name="startDate"/>
		<xsl:param name="endDate"/>
		<xsl:variable name="startDateMonth" select="string(number(substring($startDate,6,2)))"/>
		<xsl:variable name="endDateMonth" select="string(number(substring($endDate,6,2)))"/>
		<xsl:variable name="startDateYear" select="string(number(substring($startDate,1,4)))"/>
		<xsl:variable name="endDateYear" select="string(number(substring($endDate,1,4)))"/>
		<xsl:variable name="tenorMultiplier" select="string((($endDateYear - $startDateYear)*12) + ($endDateMonth - $startDateMonth))"/>
		<!-- Set to a minimum of 1-month -->
		<xsl:choose>
			<xsl:when test="$tenorMultiplier &gt; 1">
				<xsl:value-of select="concat($tenorMultiplier,'M')"/>
			</xsl:when>
			<xsl:otherwise>1M</xsl:otherwise>
		</xsl:choose>
	</xsl:template>
	<xsl:template name="fpml:swAllocations">
		<xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swAllocations/fpml:swAllocation"/>
	</xsl:template>
	<xsl:template match="fpml:swAllocation">
		<Allocation>
			<xsl:variable name="directionRev">
				<xsl:choose>
					<xsl:when test="@directionReversed">
						<xsl:value-of select="@directionReversed"/>
					</xsl:when>
					<xsl:otherwise>
						<xsl:value-of select="'false'"/>
					</xsl:otherwise>
				</xsl:choose>
			</xsl:variable>
			<DirectionReversed>
				<xsl:value-of select="$directionRev"/>
			</DirectionReversed>
			<xsl:choose>
				<!--This determines party reference types. If it is OIS/IRS, then Payer/Receiver, or if any other product, then Buyer/seller-->
				<xsl:when test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swAllocations/fpml:swAllocation/fpml:payerPartyReference">
					<xsl:variable name="PayerRef" select="string(fpml:payerPartyReference/@href)"/>
					<xsl:variable name="ReceiverRef" select="string(fpml:receiverPartyReference/@href)"/>
					<xsl:variable name="PayerBIC" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:party[@id=$PayerRef]/fpml:partyId)"/>
					<xsl:variable name="ReceiverBIC" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:party[@id=$ReceiverRef]/fpml:partyId)"/>
					<Payer>
						<xsl:value-of select="$PayerBIC"/>
					</Payer>
					<Receiver>
						<xsl:value-of select="$ReceiverBIC"/>
					</Receiver>
				</xsl:when>
				<xsl:otherwise>
					<xsl:variable name="BuyerRef" select="string(fpml:buyerPartyReference/@href)"/>
					<xsl:variable name="SellerRef" select="string(fpml:sellerPartyReference/@href)"/>
					<xsl:variable name="BuyerBIC" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:party[@id=$BuyerRef]/fpml:partyId)"/>
					<xsl:variable name="SellerBIC" select="string(/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:FpML/fpml:party[@id=$SellerRef]/fpml:partyId)"/>
					<Buyer>
						<xsl:value-of select="$BuyerBIC"/>
					</Buyer>
					<Seller>
						<xsl:value-of select="$SellerBIC"/>
					</Seller>
				</xsl:otherwise>
			</xsl:choose>
			<xsl:variable name="amount" select="string(fpml:allocatedNotional/fpml:amount)"/>
			<Amount>
				<xsl:value-of select="$amount"/>
			</Amount>
			<IAExpected>
				<xsl:value-of select="fpml:swIAExpected"/>
			</IAExpected>
			<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swAllocations/fpml:swAllocation/fpml:independentAmount">
				<xsl:apply-templates select="fpml:independentAmount"/>
			</xsl:if>
			<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swAllocations/fpml:swAllocation/fpml:additionalPayment">
				<xsl:call-template name="AllocationAdditionalPayment"/>
			</xsl:if>
			<xsl:if test="fpml:swPrivateTradeId">
				<xsl:apply-templates select="fpml:swPrivateTradeId"/>
			</xsl:if>
			<xsl:if test="fpml:swSalesCredit">
				<xsl:apply-templates select="fpml:swSalesCredit"/>
			</xsl:if>
			<xsl:if test="fpml:swAdditionalField">
				<xsl:apply-templates select="fpml:swAdditionalField"/>
			</xsl:if>
			<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade//fpml:swAllocations/fpml:swAllocation/fpml:swClearingBroker/fpml:partyId">
				<xsl:variable name="clearingbroker" select="string(fpml:swClearingBroker/fpml:partyId)"/>
				<ClearingBrokerId>
					<xsl:value-of select="$clearingbroker"/>
				</ClearingBrokerId>
			</xsl:if>
			<xsl:if test="/fpml:SWDML/fpml:swLongFormTrade/fpml:swAllocations/fpml:swAllocation/fpml:swNettingString">
				<xsl:variable name="nettingstring" select="string(fpml:swNettingString)"/>
				<NettingString>
					<xsl:value-of select="$nettingstring"/>
				</NettingString>
			</xsl:if>
			<xsl:if test="fpml:swAllocationReportingDetails/fpml:swObligatoryReporting">
				<ObligatoryReporting>
					<xsl:value-of select="fpml:swAllocationReportingDetails/fpml:swObligatoryReporting"/>
				</ObligatoryReporting>
			</xsl:if>
			<xsl:if test="fpml:swAllocationReportingDetails/fpml:swReportingCounterpartyReference/@href">
				<xsl:variable name="rcp" select="string(fpml:swAllocationReportingDetails/fpml:swReportingCounterpartyReference/@href)"/>
				<xsl:variable name="rcpBIC" select="string(/fpml:SWDML/fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML//fpml:party[@id=$rcp]/fpml:partyId)"/>
				<ReportingCounterparty>
					<xsl:value-of select="$rcpBIC"/>
				</ReportingCounterparty>
			</xsl:if>
			<xsl:if test="fpml:swAllocationReportingDetails[count(fpml:swJurisdiction)=0 or fpml:swJurisdiction='DoddFrank']/fpml:swUniqueTransactionId/fpml:swIssuer">
				<xsl:variable name="usinamespace" select="string(fpml:swAllocationReportingDetails/fpml:swUniqueTransactionId/fpml:swIssuer)"/>
				<USINamespace>
					<xsl:value-of select="$usinamespace"/>
				</USINamespace>
			</xsl:if>
			<xsl:if test="fpml:swAllocationReportingDetails[count(fpml:swJurisdiction)=0 or fpml:swJurisdiction='DoddFrank']/fpml:swUniqueTransactionId/fpml:swTradeId">
				<xsl:variable name="usi" select="string(fpml:swAllocationReportingDetails/fpml:swUniqueTransactionId/fpml:swTradeId)"/>
				<USI>
					<xsl:value-of select="$usi"/>
				</USI>
			</xsl:if>
            <xsl:if test="fpml:swAllocationReportingDetails[fpml:swJurisdiction='ESMA']/fpml:swUniqueTransactionId/fpml:swIssuer">
                <xsl:variable name="esutinamespace" select="string(fpml:swAllocationReportingDetails[fpml:swJurisdiction='ESMA']/fpml:swUniqueTransactionId/fpml:swIssuer)"/>
                <ESMAUTINamespace>
                    <xsl:value-of select="$esutinamespace"/>
                </ESMAUTINamespace>
                <ESMAIntentToBlankUTINamespace>
                    <xsl:choose>
                        <!-- check node is present and normalized node is blank-->
                        <xsl:when test="fpml:swAllocationReportingDetails[fpml:swJurisdiction='ESMA']/fpml:swUniqueTransactionId/fpml:swIssuer and $esutinamespace ='' ">
                            <xsl:value-of select="'true'"/>
                        </xsl:when>
                        <xsl:otherwise>
                            <xsl:value-of select="'false'"/>
                        </xsl:otherwise>
                    </xsl:choose>
                </ESMAIntentToBlankUTINamespace>
            </xsl:if>
            <xsl:if test="fpml:swAllocationReportingDetails[fpml:swJurisdiction='ESMA']/fpml:swUniqueTransactionId/fpml:swTradeId">
                <xsl:variable name="esuti" select="string(fpml:swAllocationReportingDetails[fpml:swJurisdiction='ESMA']/fpml:swUniqueTransactionId/fpml:swTradeId)"/>
                <ESMAUTI>
                    <xsl:value-of select="$esuti"/>
                </ESMAUTI>
                <ESMAIntentToBlankUTI>
                    <xsl:choose>
                        <!-- check node is present and normalized node is blank-->
                        <xsl:when test="fpml:swAllocationReportingDetails[fpml:swJurisdiction='ESMA']/fpml:swUniqueTransactionId/fpml:swTradeId and $esuti ='' ">
                            <xsl:value-of select="'true'"/>
                        </xsl:when>
                        <xsl:otherwise>
                            <xsl:value-of select="'false'"/>
                        </xsl:otherwise>
                    </xsl:choose>
                </ESMAIntentToBlankUTI>
            </xsl:if>
            <xsl:if test="fpml:swAllocationReportingDetails[fpml:swJurisdiction='JFSA']/fpml:swUniqueTransactionId/fpml:swIssuer">
                <xsl:variable name="jfutinamespace" select="string(fpml:swAllocationReportingDetails[fpml:swJurisdiction='JFSA']/fpml:swUniqueTransactionId/fpml:swIssuer)"/>
                <JFSAUTINamespace>
                    <xsl:value-of select="$jfutinamespace"/>
                </JFSAUTINamespace>
                <JFSAIntentToBlankUTINamespace>
                    <xsl:choose>
                        <!-- check node is present and normalized node is blank-->
                        <xsl:when test="fpml:swAllocationReportingDetails[fpml:swJurisdiction='JFSA']/fpml:swUniqueTransactionId/fpml:swIssuer and $jfutinamespace ='' ">
                            <xsl:value-of select="'true'"/>
                        </xsl:when>
                        <xsl:otherwise>
                            <xsl:value-of select="'false'"/>
                        </xsl:otherwise>
                    </xsl:choose>
                </JFSAIntentToBlankUTINamespace>
            </xsl:if>
            <xsl:if test="fpml:swAllocationReportingDetails[fpml:swJurisdiction='JFSA']/fpml:swUniqueTransactionId/fpml:swTradeId">
                <xsl:variable name="jfuti" select="string(fpml:swAllocationReportingDetails[fpml:swJurisdiction='JFSA']/fpml:swUniqueTransactionId/fpml:swTradeId)"/>
                <JFSAUTI>
                    <xsl:value-of select="$jfuti"/>
                </JFSAUTI>
                <JFSAIntentToBlankUTI>
                    <xsl:choose>
                        <!-- check node is present and normalized node is blank-->
                        <xsl:when test="fpml:swAllocationReportingDetails[fpml:swJurisdiction='JFSA']/fpml:swUniqueTransactionId/fpml:swTradeId and $jfuti ='' ">
                            <xsl:value-of select="'true'"/>
                        </xsl:when>
                        <xsl:otherwise>
                            <xsl:value-of select="'false'"/>
                        </xsl:otherwise>
                    </xsl:choose>
                </JFSAIntentToBlankUTI>
            </xsl:if>
            <xsl:if test="fpml:swAllocationReportingDetails[fpml:swJurisdiction='HKMA']/fpml:swUniqueTransactionId/fpml:swIssuer">
                <xsl:variable name="hkutinamespace" select="string(fpml:swAllocationReportingDetails[fpml:swJurisdiction='HKMA']/fpml:swUniqueTransactionId/fpml:swIssuer)"/>
                <HKMIUTINamespace>
                    <xsl:value-of select="$hkutinamespace"/>
                </HKMIUTINamespace>
                <HKMAIntentToBlankUTINamespace>
                    <xsl:choose>
                        <!-- check node is present and normalized node is blank-->
                        <xsl:when test="fpml:swAllocationReportingDetails[fpml:swJurisdiction='HKMA']/fpml:swUniqueTransactionId/fpml:swIssuer and $hkutinamespace ='' ">
                            <xsl:value-of select="'true'"/>
                        </xsl:when>
                        <xsl:otherwise>
                            <xsl:value-of select="'false'"/>
                        </xsl:otherwise>
                    </xsl:choose>
                </HKMAIntentToBlankUTINamespace>
            </xsl:if>
            <xsl:if test="fpml:swAllocationReportingDetails[fpml:swJurisdiction='HKMA']/fpml:swUniqueTransactionId/fpml:swTradeId">
                <xsl:variable name="hkuti" select="string(fpml:swAllocationReportingDetails[fpml:swJurisdiction='HKMA']/fpml:swUniqueTransactionId/fpml:swTradeId)"/>
                <HKMIUTI>
                    <xsl:value-of select="$hkuti"/>
                </HKMIUTI>
                <HKMAIntentToBlankUTI>
                    <xsl:choose>
                        <!-- check node is present and normalized node is blank-->
                        <xsl:when test="fpml:swAllocationReportingDetails[fpml:swJurisdiction='HKMA']/fpml:swUniqueTransactionId/fpml:swTradeId and $hkuti ='' ">
                            <xsl:value-of select="'true'"/>
                        </xsl:when>
                        <xsl:otherwise>
                            <xsl:value-of select="'false'"/>
                        </xsl:otherwise>
                    </xsl:choose>
                </HKMAIntentToBlankUTI>
            </xsl:if>
            <xsl:apply-templates select="/fpml:SWDML/fpml:swLongFormTrade/fpml:swAllocations/fpml:swAllocation/fpml:swClearingDetails"/>
		</Allocation>
	</xsl:template>
	<xsl:template match="fpml:independentAmount">
		<IndependentAmount>
			<xsl:variable name="amount" select="string(fpml:paymentDetail/fpml:paymentAmount/fpml:amount)"/>
			<Amount>
				<xsl:value-of select="$amount"/>
			</Amount>
		</IndependentAmount>
	</xsl:template>
	<xsl:template name="AllocationAdditionalPayment">
		<xsl:for-each select="fpml:additionalPayment">
			<AllocAdditionalPayment>
				<AddPaySequence>
					<xsl:value-of select="@seq"/>
				</AddPaySequence>
				<xsl:variable name="directionRev">
					<xsl:choose>
						<xsl:when test="@directionReversed">
							<xsl:value-of select="'true'"/>
						</xsl:when>
						<xsl:otherwise>
							<xsl:value-of select="'false'"/>
						</xsl:otherwise>
					</xsl:choose>
				</xsl:variable>
				<DirectionReversed>
					<xsl:value-of select="$directionRev"/>
				</DirectionReversed>
				<xsl:variable name="amount" select="string(fpml:paymentAmount/fpml:amount)"/>
				<Amount>
					<xsl:value-of select="$amount"/>
				</Amount>
			</AllocAdditionalPayment>
		</xsl:for-each>
	</xsl:template>
	<xsl:template match="fpml:swPrivateTradeId">
		<InternalTradeId>
			<xsl:variable name="value" select="string(.)"/>
			<xsl:value-of select="$value"/>
		</InternalTradeId>
	</xsl:template>
	<xsl:template match="fpml:swSalesCredit">
		<SalesCredit>
			<xsl:variable name="amount" select="string(.)"/>
			<xsl:value-of select="$amount"/>
		</SalesCredit>
	</xsl:template>
	<xsl:template match="fpml:swAdditionalField">
		<AdditionalField>
			<xsl:variable name="name" select="string(@fieldName)"/>
			<xsl:variable name="sequence" select="string(@sequence)"/>
			<xsl:variable name="value" select="string(.)"/>
			<Name>
				<xsl:value-of select="$name"/>
			</Name>
			<Sequence>
				<xsl:value-of select="$sequence"/>
			</Sequence>
			<Value>
				<xsl:value-of select="$value"/>
			</Value>
		</AdditionalField>
	</xsl:template>
	<xsl:template name="formatStubAt">
		<xsl:param name="stubAt"/>
		<xsl:variable name="pos">
			<xsl:choose>
				<xsl:when test="starts-with($stubAt,'Short')">
					<xsl:value-of select="substring-after($stubAt,'Short')"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="substring-after($stubAt,'Long')"/>
				</xsl:otherwise>
			</xsl:choose>
		</xsl:variable>
		<xsl:choose>
			<xsl:when test="$pos='Initial'">Start</xsl:when>
			<xsl:when test="$pos='Final'">End</xsl:when>
			<xsl:otherwise>???</xsl:otherwise>
		</xsl:choose>
	</xsl:template>
	<xsl:template name="formatStubLen">
		<xsl:param name="stubLen"/>
		<xsl:choose>
			<xsl:when test="starts-with($stubLen,'Short')">Short</xsl:when>
			<xsl:when test="starts-with($stubLen,'Long')">Long</xsl:when>
			<xsl:otherwise>???</xsl:otherwise>
		</xsl:choose>
	</xsl:template>
</xsl:stylesheet>
