<?xml version="1.0"?>
<xsl:stylesheet xmlns:xsl="http://www.w3.org/1999/XSL/Transform"
                xmlns:common="http://exslt.org/common"
                exclude-result-prefixes="common" version="1.0">
  <xsl:import href="swdml-extract-reporting.xsl"/> 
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
  <!-- This variable is here to work around an odd bug in xsltproc
       where two two distinct nodes in this XSL end up being given the
       same id and this messes up the stylesheet optimisation.
  -->
  <xsl:variable name="swGiveUp" select="/SWDML/swLongFormTrade/swGiveUp"/>
  <xsl:variable name="reportingData.rtf">
      <xsl:apply-templates select="/SWDML/swTradeEventReportingDetails/node()" 
                           mode="mapReportingData"/>
      <productType>
          <xsl:value-of select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/swProductType)"/>
      </productType>
      <partyRoles>
          <transferor>
              <xsl:value-of select="/SWDML/swLongFormTrade/novation/transferor/@href"/>
          </transferor>
          <transferee>
              <xsl:value-of select="/SWDML/swLongFormTrade/novation/transferee/@href"/>
          </transferee>
          <remainingParty>
              <xsl:value-of select="/SWDML/swLongFormTrade/novation/remainingParty/@href"/>
          </remainingParty>
		<otherRemainingParty>
                    <xsl:value-of select="/SWDML/swLongFormTrade/novation/otherRemainingParty/@href"/>
                </otherRemainingParty>
		<primeBrokerA>
                    <xsl:value-of select="$swGiveUp/swInterDealerTransaction/swPrimeBroker/@href"/>
                </primeBrokerA>
        	<primeBrokerB>
                    <xsl:value-of select="$swGiveUp/swCustomerTransaction/swPrimeBroker/@href"/>
                </primeBrokerB>
	</partyRoles>    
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
    <xsl:apply-templates select="SWDML" mode="get-reporting-data"/>
  </xsl:template>

  <!-- this match is used by xsltproc and Xalan -->
  <xsl:template match="/SWDML[function-available('common:node-set')]" mode="get-reporting-data">
    <xsl:apply-templates select="."><xsl:with-param name="reportingData" select="common:node-set($reportingData.rtf)"/></xsl:apply-templates>
  </xsl:template>

  <!-- this match is used by xmlspy -->
  <xsl:template match="/SWDML[not(function-available('common:node-set'))]" mode="get-reporting-data">
    <xsl:apply-templates select="."><xsl:with-param name="reportingData" select="$reportingData.rtf"/></xsl:apply-templates>
  </xsl:template>

<!-- end of DF Reporting functions -->
  
  <xsl:variable name="floatingLeg">
    <xsl:choose>
      <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[1]/resetDates">1</xsl:when>
      <xsl:otherwise>2</xsl:otherwise>
    </xsl:choose>
  </xsl:variable>
  <xsl:variable name="floatingLegId" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/@id)"/>
  <xsl:variable name="fixedLeg">
    <xsl:choose>
      <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[1]/resetDates">2</xsl:when>
      <xsl:otherwise>1</xsl:otherwise>
    </xsl:choose>
  </xsl:variable>
  <xsl:variable name="fixedLegId" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$fixedLeg]/@id)"/>
  <!-- partyA is set equal to the originator party id-->
  <!-- For Novations assuming the Originator is the Outgoing party so ignore transferor -->
  <xsl:variable name="partyA">
    <xsl:choose>
      <xsl:when test="/SWDML/swLongFormTrade/novation">
        <!-- Novation - Set PartyA to Outgoing, so same as template -->
        <xsl:value-of select="substring-after(/SWDML//transferor/@href,'#')"/>
      </xsl:when>
      <xsl:when test="starts-with(/SWDML//swOriginatorPartyReference/@href,'#')">
        <xsl:value-of select="substring-after(/SWDML//swOriginatorPartyReference/@href,'#')"/>
      </xsl:when>
      <xsl:otherwise>
        <xsl:value-of select="/SWDML//swOriginatorPartyReference/@href"/>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:variable>
  <xsl:variable name="partyB">
    <xsl:choose>
      <xsl:when test="(/SWDML/swLongFormTrade/swAllocations or /SWDML/swLongFormTrade/swGiveUp)">
        <!-- If Allocation Block Trade or Prime Broker Primary Trade, Get Party B from within the trade itself-->
        <xsl:for-each select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/tradeHeader/partyTradeIdentifier">
          <xsl:variable name="party">
            <xsl:choose>
              <xsl:when test="starts-with(partyReference/@href,'#')">
                <xsl:value-of select="substring-after(partyReference/@href,'#')"/>
              </xsl:when>
              <xsl:otherwise>
                <xsl:value-of select="partyReference/@href"/>
              </xsl:otherwise>
            </xsl:choose>
          </xsl:variable>
          <xsl:if test="$party!=$partyA">
            <xsl:value-of select="$party"/>
          </xsl:if>
        </xsl:for-each>
      </xsl:when>
      <xsl:when test="/SWDML/swLongFormTrade/novation">
        <!-- Novation - Set PartyB to Incoming, so same as template -->
        <xsl:value-of select="substring-after(/SWDML//transferee/@href,'#')"/>
      </xsl:when>
      <xsl:otherwise>
        <!-- The following assumes there are only 2 party elements which is a safe assumption, i.e. the counterparty is the party not identified as the originator-->
        <xsl:value-of select="/SWDML/swShortFormTrade//party[@id!=$partyA]/@id"/>
        <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML//party[@id!=$partyA]/@id"/>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:variable>
  <xsl:variable name="partyC">
    <xsl:choose>
      <xsl:when test="/SWDML/swLongFormTrade/swGiveUp">
        <!-- Get PartyC from the Prime Broker swGiveUp structure-->
        <xsl:choose>
          <xsl:when test="starts-with(/SWDML//swInterDealerTransaction/swPrimeBroker/@href,'#')">
            <xsl:value-of select="substring-after(/SWDML//swInterDealerTransaction/swPrimeBroker/@href,'#')"/>
          </xsl:when>
          <xsl:otherwise>
            <xsl:value-of select="/SWDML//swInterDealerTransaction/swPrimeBroker/@href"/>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
      <xsl:when test="/SWDML/swLongFormTrade/novation">
        <!-- Novation - Set PartyC to Remaining, so same as template -->
        <xsl:value-of select="substring-after(/SWDML//remainingParty/@href,'#')"/>
      </xsl:when>
    </xsl:choose>
  </xsl:variable>
  <xsl:variable name="partyD">
    <xsl:choose>
      <xsl:when test="/SWDML/swLongFormTrade/swGiveUp">
        <!-- Get PartyD from the Prime Broker swGiveUp structure-->
        <xsl:choose>
          <xsl:when test="starts-with(/SWDML//swCustomerTransaction/swPrimeBroker/@href,'#')">
            <xsl:value-of select="substring-after(/SWDML//swCustomerTransaction/swPrimeBroker/@href,'#')"/>
          </xsl:when>
          <xsl:otherwise>
            <xsl:value-of select="/SWDML//swCustomerTransaction/swPrimeBroker/@href"/>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
      <xsl:when test="/SWDML/swLongFormTrade/novation">
        <!-- Novation - set PartyD to Other Remaining (option) -->
        <xsl:if test="starts-with(/SWDML//otherRemainingParty/@href,'#')">
          <xsl:value-of select="substring-after(/SWDML//otherRemainingParty/@href,'#')"/>
        </xsl:if>
      </xsl:when>
    </xsl:choose>
  </xsl:variable>
  <xsl:variable name="partyE">
    <xsl:choose>
      <xsl:when test="/SWDML/swLongFormTrade/novation/payment">
        <!-- Novation - set PartyE to the receiver party reference for the payment  -->
        <xsl:if test="starts-with(/SWDML//receiverPartyReference/@href,'#')">
          <xsl:value-of select="substring-after(/SWDML//receiverPartyReference/@href,'#')"/>
        </xsl:if>
      </xsl:when>
      <xsl:otherwise>
        <xsl:value-of select="/SWDML//receiverPartyReference/@href"/>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:variable>
  <xsl:variable name="partyF">
    <xsl:choose>
      <xsl:when test="/SWDML/swLongFormTrade/novation/payment">
        <!-- Novation - set PartyF to the payer party reference for the payment  -->
        <xsl:if test="starts-with(/SWDML//payerPartyReference/@href,'#')">
          <xsl:value-of select="substring-after(/SWDML//payerPartyReference/@href,'#')"/>
        </xsl:if>
      </xsl:when>
      <xsl:otherwise>
        <xsl:value-of select="/SWDML//payerPartyReference/@href"/>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:variable>
  <xsl:variable name="partyG">
    <xsl:if test="/SWDML/swLongFormTrade/swGiveUp">
      <!-- Get PartyG from the ExecutingDealerCustomer swGiveUp structure - Alternate LE-->
      <xsl:choose>
        <xsl:when test="starts-with(/SWDML//swExecutingDealerCustomerTransaction/swExecutingDealer/@href,'#')">
          <xsl:value-of select="substring-after(/SWDML//swExecutingDealerCustomerTransaction/swExecutingDealer/@href,'#')"/>
        </xsl:when>
        <xsl:otherwise>
          <xsl:value-of select="/SWDML//swExecutingDealerCustomerTransaction/swExecutingDealer/@href"/>
        </xsl:otherwise>
      </xsl:choose>
    </xsl:if>
  </xsl:variable>
  <xsl:variable name="productType">
    <xsl:choose>
      <xsl:when test="/SWDML/swShortFormTrade">
        <xsl:choose>
          <xsl:when test="/SWDML/swShortFormTrade/swCapFloorParameters">CapFloor</xsl:when>
          <xsl:when test="/SWDML/swShortFormTrade/swFraParameters">FRA</xsl:when>
          <xsl:when test="/SWDML/swShortFormTrade/swOisParameters">OIS</xsl:when>
          <xsl:when test="/SWDML/swShortFormTrade/swIrsParameters">IRS</xsl:when>
          <xsl:when test="/SWDML/swShortFormTrade/swSwaptionParameters">Swaption</xsl:when>
          <xsl:otherwise>???</xsl:otherwise>
        </xsl:choose>
      </xsl:when>
      <xsl:when test="/SWDML/swLongFormTrade">
        <xsl:choose>
          <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails[swProductType='SingleCurrencyInterestRateSwap']">IRS</xsl:when>
          <xsl:otherwise>
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swProductType"/>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
    </xsl:choose>
  </xsl:variable>
  <xsl:variable name="currency">
    <xsl:choose>
      <xsl:when test="$productType='IRS' or $productType='OIS' or $productType='Swaption'">
        <xsl:value-of select="/SWDML/swShortFormTrade//notional/currency"/>
        <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodAmount/calculation/notionalSchedule/notionalStepSchedule/currency"/>
      </xsl:when>
      <xsl:when test="$productType='FRA'">
        <xsl:value-of select="/SWDML/swShortFormTrade/swFraParameters/notional/currency"/>
        <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/fra/notional/currency"/>
      </xsl:when>
      <xsl:when test="$productType='CapFloor'">
        <xsl:value-of select="/SWDML/swShortFormTrade//notional/currency"/>
        <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodAmount/calculation/notionalSchedule/notionalStepSchedule/currency"/>
      </xsl:when>
      <xsl:when test="$productType='CDS Index'">
        <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/creditDefaultSwap/protectionTerms/calculationAmount/currency"/>
      </xsl:when>
    </xsl:choose>
  </xsl:variable>
  <xsl:variable name="referenceCurrency">
    <xsl:if test="$productType='IRS' or $productType='OIS' or $productType='Swaption'">
      <xsl:choose>
        <xsl:when test="/SWDML/swShortFormTrade//swSettlementProvision/swNonDeliverableSettlement/swReferenceCurrency">
          <xsl:value-of select="/SWDML/swShortFormTrade//swSettlementProvision/swNonDeliverableSettlement/swReferenceCurrency"/>
        </xsl:when>
        <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swSettlementProvision/swNonDeliverableSettlement/swReferenceCurrency">
          <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swSettlementProvision/swNonDeliverableSettlement/swReferenceCurrency"/>
        </xsl:when>
      </xsl:choose>
    </xsl:if>
  </xsl:variable>
  <xsl:template match="SWDML">
    <xsl:param name="reportingData"/>
    <SWDMLTrade version="1-0">
      <SWDMLVersion>
        <xsl:value-of select="/SWDML/@version"/>
      </SWDMLVersion>
      <ShortFormInput>
        <xsl:choose>
          <xsl:when test="/SWDML/swShortFormTrade">true</xsl:when>
          <xsl:when test="/SWDML/swLongFormTrade">false</xsl:when>
          <xsl:otherwise>???</xsl:otherwise>
        </xsl:choose>
      </ShortFormInput>
      <ProductType>
        <xsl:choose>
          <xsl:when test="$productType='IRS'">Single Currency Interest Rate Swap</xsl:when>
          <xsl:otherwise>
            <xsl:value-of select="$productType"/>
          </xsl:otherwise>
        </xsl:choose>
      </ProductType>
      <ProductSubType>
        <xsl:if test="/SWDML/swShortFormTrade and $productType='IRS'">
          <xsl:value-of select="         /SWDML/swShortFormTrade/swIrsParameters/swProductSubType"/>
        </xsl:if>
      </ProductSubType>
      <ParticipantSupplement>
        <xsl:if test="/SWDML/swLongFormTrade/swStructuredTradeDetails/swParticipantSupplement">
          <xsl:value-of select="swLongFormTrade/swStructuredTradeDetails/swParticipantSupplement"/>
        </xsl:if>
        <xsl:if test="/SWDML/swShortFormTrade/swParticipantSupplement">
          <xsl:value-of select="swShortFormTrade/swParticipantSupplement"/>
        </xsl:if>
      </ParticipantSupplement>
      <ConditionPrecedentBondId>
        <xsl:value-of select="/SWDML/swShortFormTrade//additionalTerms/conditionPrecedentBond/instrumentId"/>
        <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swap/additionalTerms/conditionPrecedentBond/instrumentId"/>
      </ConditionPrecedentBondId>
      <ConditionPrecedentBondMaturity>
        <xsl:variable name="bondMaturityDate">
          <xsl:value-of select="/SWDML/swShortFormTrade//additionalTerms/conditionPrecedentBond/maturity"/>
          <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swap/additionalTerms/conditionPrecedentBond/maturity"/>
        </xsl:variable>
        <xsl:if test="not($bondMaturityDate='')">
          <xsl:call-template name="formatDate">
            <xsl:with-param name="date" select="string($bondMaturityDate)"/>
          </xsl:call-template>
        </xsl:if>
      </ConditionPrecedentBondMaturity>
      <AllocatedTrade>
        <xsl:value-of select="string(boolean(/SWDML/swLongFormTrade/swAllocations))"/>
      </AllocatedTrade>
      <!-- Calls Allocations Templates if it is an Allocated Block Trade-->
      <xsl:if test="/SWDML/swLongFormTrade/swAllocations">
        <xsl:call-template name="swAllocations"/>
      </xsl:if>
      <PrimeBrokerTrade>
        <xsl:value-of select="string(boolean(/SWDML/swLongFormTrade/swGiveUp))"/>
      </PrimeBrokerTrade>
      <ReversePrimeBrokerLegalEntities>
        <!-- This determines whether or not the Prime Broker Legal entites mapping needs to be swapped, by checking which is the originator party-->
        <xsl:if test="/SWDML/swLongFormTrade/swGiveUp">
          <xsl:choose>
            <xsl:when test="starts-with(/SWDML//swCustomerTransaction/swCustomer/@href,'#')">
              <xsl:value-of select="string(boolean(substring-after(/SWDML//swCustomerTransaction/swCustomer/@href,'#')=string($partyA)))"/>
            </xsl:when>
            <xsl:otherwise>
              <xsl:value-of select="string(boolean(string(/SWDML//swCustomerTransaction/swCustomer/@href)=string($partyA)))"/>
            </xsl:otherwise>
          </xsl:choose>
        </xsl:if>
      </ReversePrimeBrokerLegalEntities>
      <PartyAId>
        <xsl:if test="(/SWDML/swLongFormTrade/swGiveUp or /SWDML/swLongFormTrade/novation)">
          <xsl:attribute name="id">
            <xsl:value-of select="$partyA"/>
          </xsl:attribute>
        </xsl:if>
        <xsl:value-of select="/SWDML/swShortFormTrade//party[@id=$partyA]/partyId"/>
        <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML//party[@id=$partyA]/partyId"/>
      </PartyAId>
      <PartyBId>
        <xsl:if test="(/SWDML/swLongFormTrade/swGiveUp or /SWDML/swLongFormTrade/novation)">
          <xsl:attribute name="id">
            <xsl:value-of select="$partyB"/>
          </xsl:attribute>
        </xsl:if>
        <xsl:value-of select="/SWDML/swShortFormTrade//party[@id=$partyB]/partyId"/>
        <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML//party[@id=$partyB]/partyId"/>
      </PartyBId>
      <PartyCId>
        <xsl:if test="(/SWDML/swLongFormTrade/swGiveUp or /SWDML/swLongFormTrade/novation)">
          <xsl:attribute name="id">
            <xsl:value-of select="$partyC"/>
          </xsl:attribute>
          <xsl:value-of select="/SWDML/swShortFormTrade//party[@id=$partyC]/partyId"/>
          <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML//party[@id=$partyC]/partyId"/>
        </xsl:if>
      </PartyCId>
      <PartyDId>
        <xsl:if test="(/SWDML/swLongFormTrade/swGiveUp or /SWDML/swLongFormTrade/novation)">
          <xsl:if test="$partyD!=''">
            <xsl:attribute name="id">
              <xsl:value-of select="$partyD"/>
            </xsl:attribute>
            <xsl:value-of select="/SWDML/swShortFormTrade//party[@id=$partyD]/partyId"/>
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML//party[@id=$partyD]/partyId"/>
          </xsl:if>
        </xsl:if>
      </PartyDId>
      <PartyGId>
        <xsl:if test="(/SWDML/swLongFormTrade/swGiveUp)">
          <xsl:if test="$partyG!=''">
            <xsl:attribute name="id">
              <xsl:value-of select="$partyG"/>
            </xsl:attribute>
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML//party[@id=$partyG]/partyId"/>
          </xsl:if>
        </xsl:if>
      </PartyGId>
      <Interoperable>
        <xsl:if test="$productType='IRS' or $productType='Swaption'">
          <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swTradeHeader/swInteroperable"/>
        </xsl:if>
      </Interoperable>
      <!--Display ExternalInteropabilityId if Clearing House name contains VCON-->
      <ExternalInteropabilityId>
          <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swTradeHeader/swExternalInteropabilityId"/>
      </ExternalInteropabilityId>
      <InteropNettingString>
          <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swTradeHeader/swInteropNettingString"/>
      </InteropNettingString>
      <!-- Set pay/rec or buy/sell direction from the perspective of the originating party, i.e. variable partyA -->
      <DirectionA>
        <xsl:choose>
          <xsl:when test="$productType='CapFloor'">
            <!-- cap/floor floating stream receiver is fixed rate payer (option buyer) -->
            <xsl:variable name="buyer">
              <!-- cap/floor floating stream receiver is fixed rate payer (option buyer) -->
              <xsl:value-of select="/SWDML/swShortFormTrade//swFixedAmounts/receiverPartyReference/@href"/>
              <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/receiverPartyReference/@href"/>
            </xsl:variable>
            <xsl:choose>
              <xsl:when test="substring-after($buyer,'#')=string($partyA)">Buy</xsl:when>
              <xsl:otherwise>Sell</xsl:otherwise>
            </xsl:choose>
          </xsl:when>
          <xsl:when test="$productType='IRS' or $productType='OIS'">
            <xsl:variable name="fixedPayer">
              <xsl:value-of select="/SWDML/swShortFormTrade//swFixedAmounts/payerPartyReference/@href"/>
              <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$fixedLeg]/payerPartyReference/@href"/>
            </xsl:variable>
            <xsl:choose>
              <xsl:when test="substring-after($fixedPayer,'#')=string($partyA)">Pay</xsl:when>
              <xsl:otherwise>Rec</xsl:otherwise>
            </xsl:choose>
          </xsl:when>
          <xsl:when test="$productType='Swaption'">
            <xsl:variable name="buyer">
              <xsl:value-of select="/SWDML/swShortFormTrade/swSwaptionParameters/buyerPartyReference/@href"/>
              <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/buyerPartyReference/@href"/>
            </xsl:variable>
            <xsl:choose>
              <xsl:when test="substring-after($buyer,'#')=string($partyA)">Buy</xsl:when>
              <xsl:otherwise>Sell</xsl:otherwise>
            </xsl:choose>
          </xsl:when>
          <xsl:when test="$productType='FRA'">
            <xsl:variable name="buyer">
              <xsl:value-of select="/SWDML/swShortFormTrade/swFraParameters/buyerPartyReference/@href"/>
              <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/fra/buyerPartyReference/@href"/>
            </xsl:variable>
            <xsl:choose>
              <xsl:when test="substring-after($buyer,'#')=string($partyA)">Buy</xsl:when>
              <xsl:otherwise>Sell</xsl:otherwise>
            </xsl:choose>
          </xsl:when>
          <xsl:when test="$productType='CDS Index'">
            <xsl:choose>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/creditDefaultSwap/generalTerms/buyerPartyReference/@href=string($partyA)">Buy</xsl:when>
              <xsl:otherwise>Sell</xsl:otherwise>
            </xsl:choose>
          </xsl:when>
        </xsl:choose>
      </DirectionA>
      <TradeDate>
        <xsl:call-template name="formatDate">
          <xsl:with-param name="date">
            <xsl:value-of select="/SWDML/swShortFormTrade//tradeDate"/>
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/tradeHeader/tradeDate"/>
          </xsl:with-param>
        </xsl:call-template>
      </TradeDate>
      <StartDateTenor>
        <xsl:value-of select="/SWDML/swShortFormTrade/swFraParameters/swEffectiveDateTenor/periodMultiplier"/>
        <xsl:value-of select="/SWDML/swShortFormTrade/swFraParameters/swEffectiveDateTenor/period"/>
      </StartDateTenor>
      <EndDateTenor>
        <xsl:value-of select="/SWDML/swShortFormTrade/swFraParameters/swTerminationDateTenor/periodMultiplier"/>
        <xsl:value-of select="/SWDML/swShortFormTrade/swFraParameters/swTerminationDateTenor/period"/>
      </EndDateTenor>
      <StartDateDay>
        <xsl:if test="/SWDML/swShortFormTrade and $productType='FRA'">
          <xsl:choose>
            <xsl:when test="/SWDML/swShortFormTrade/swFraParameters/rollConvention">
              <xsl:value-of select="/SWDML/swShortFormTrade/swFraParameters/rollConvention"/>
            </xsl:when>
            <xsl:otherwise>spot</xsl:otherwise>
          </xsl:choose>
        </xsl:if>
      </StartDateDay>
      <Tenor>
        <xsl:if test="$productType='IRS' or $productType='OIS' or $productType='Swaption' or $productType='CapFloor'">
          <xsl:choose>
            <xsl:when test="/SWDML/swShortFormTrade">
              <xsl:value-of select="/SWDML/swShortFormTrade//swSwapTermTenor/periodMultiplier"/>
              <xsl:value-of select="/SWDML/swShortFormTrade//swSwapTermTenor/period"/>
            </xsl:when>
            <xsl:otherwise>
              <xsl:call-template name="calculateTenor">
                <xsl:with-param name="startDate">
                  <xsl:choose>
                    <xsl:when test="$productType='CapFloor'">
                      <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodDates/effectiveDate/unadjustedDate"/>
                    </xsl:when>
                    <xsl:otherwise>
                      <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/effectiveDate/unadjustedDate"/>
                    </xsl:otherwise>
                  </xsl:choose>
                </xsl:with-param>
                <xsl:with-param name="endDate">
                  <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/terminationDate/unadjustedDate"/>
                  <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodDates/terminationDate/unadjustedDate"/>
                </xsl:with-param>
              </xsl:call-template>
            </xsl:otherwise>
          </xsl:choose>
        </xsl:if>
      </Tenor>
      <StartDate>
        <xsl:variable name="startDate">
          <xsl:choose>
            <xsl:when test="$productType='IRS' or $productType='Swaption'">
              <!-- test that long form IRS and fixed and floating legs have same start date -->
              <xsl:variable name="fixedStartDate" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$fixedLeg]/calculationPeriodDates/effectiveDate/unadjustedDate)"/>
              <xsl:variable name="floatStartDate" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/effectiveDate/unadjustedDate)"/>
              <xsl:if test="/SWDML/swLongFormTrade and ($fixedStartDate = $floatStartDate)">
                <xsl:call-template name="formatDate">
                  <xsl:with-param name="date" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/effectiveDate/unadjustedDate)"/>
                </xsl:call-template>
              </xsl:if>
              <xsl:if test="/SWDML/swShortFormTrade//adjustedEffectiveDate">
                <xsl:call-template name="formatDate">
                  <xsl:with-param name="date" select="string(/SWDML/swShortFormTrade//adjustedEffectiveDate)"/>
                </xsl:call-template>
              </xsl:if>
            </xsl:when>
            <xsl:when test="$productType='OIS'">
              <xsl:if test="/SWDML/swLongFormTrade or /SWDML/swShortFormTrade//adjustedEffectiveDate">
                <xsl:call-template name="formatDate">
                  <xsl:with-param name="date">
                    <xsl:value-of select="/SWDML/swShortFormTrade//adjustedEffectiveDate"/>
                    <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/effectiveDate/unadjustedDate"/>
                  </xsl:with-param>
                </xsl:call-template>
              </xsl:if>
            </xsl:when>
            <xsl:when test="$productType='FRA'">
              <xsl:if test="/SWDML/swLongFormTrade">
                <xsl:call-template name="formatDate">
                  <xsl:with-param name="date" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/fra/adjustedEffectiveDate)"/>
                </xsl:call-template>
              </xsl:if>
            </xsl:when>
            <xsl:when test="$productType='CapFloor'">
              <xsl:if test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodDates/effectiveDate/unadjustedDate">
                <xsl:call-template name="formatDate">
                  <xsl:with-param name="date" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodDates/effectiveDate/unadjustedDate)"/>
                </xsl:call-template>
              </xsl:if>
              <xsl:if test="/SWDML/swShortFormTrade//adjustedEffectiveDate">
                <xsl:call-template name="formatDate">
                  <xsl:with-param name="date" select="string(/SWDML/swShortFormTrade//adjustedEffectiveDate)"/>
                </xsl:call-template>
              </xsl:if>
            </xsl:when>
            <xsl:when test="$productType='CDS Index'">
              <xsl:call-template name="formatDate">
                <xsl:with-param name="date" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/creditDefaultSwap/generalTerms/effectiveDate/unadjustedDate)"/>
              </xsl:call-template>
            </xsl:when>
          </xsl:choose>
        </xsl:variable>
        <xsl:value-of select="$startDate"/>
      </StartDate>
      <FirstFixedPeriodStartDate>
        <xsl:variable name="firstFixedPeriodStartDate">
          <xsl:if test="$productType='IRS' or $productType='Swaption'">
            <xsl:variable name="fixedStartDate" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$fixedLeg]/calculationPeriodDates/effectiveDate/unadjustedDate)"/>
            <xsl:variable name="floatStartDate" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/effectiveDate/unadjustedDate)"/>
            <xsl:if test="/SWDML/swLongFormTrade and ($fixedStartDate != $floatStartDate)">
              <xsl:call-template name="formatDate">
                <xsl:with-param name="date" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$fixedLeg]/calculationPeriodDates/effectiveDate/unadjustedDate)"/>
              </xsl:call-template>
            </xsl:if>
          </xsl:if>
        </xsl:variable>
        <xsl:value-of select="$firstFixedPeriodStartDate"/>
      </FirstFixedPeriodStartDate>
      <FirstFloatPeriodStartDate>
        <xsl:variable name="firstFloatPeriodStartDate">
          <xsl:if test="$productType='IRS' or $productType='Swaption'">
            <xsl:variable name="fixedStartDate" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$fixedLeg]/calculationPeriodDates/effectiveDate/unadjustedDate)"/>
            <xsl:variable name="floatStartDate" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/effectiveDate/unadjustedDate)"/>
            <xsl:if test="/SWDML/swLongFormTrade and ($fixedStartDate != $floatStartDate)">
              <xsl:call-template name="formatDate">
                <xsl:with-param name="date" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/effectiveDate/unadjustedDate)"/>
              </xsl:call-template>
            </xsl:if>
          </xsl:if>
        </xsl:variable>
        <xsl:value-of select="$firstFloatPeriodStartDate"/>
      </FirstFloatPeriodStartDate>
      <FirstFloatPeriodStartDate_2/>
      <EndDate>
        <xsl:variable name="endDate">
          <xsl:choose>
            <xsl:when test="$productType='IRS' or $productType='OIS' or $productType='Swaption'">
              <xsl:if test="/SWDML/swLongFormTrade or /SWDML/swShortFormTrade//swUnadjustedTerminationDate">
                <xsl:call-template name="formatDate">
                  <xsl:with-param name="date">
                    <xsl:value-of select="/SWDML/swShortFormTrade//swUnadjustedTerminationDate"/>
                    <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/terminationDate/unadjustedDate"/>
                  </xsl:with-param>
                </xsl:call-template>
              </xsl:if>
            </xsl:when>
            <xsl:when test="$productType='FRA'">
              <xsl:if test="/SWDML/swLongFormTrade">
                <xsl:call-template name="formatDate">
                  <xsl:with-param name="date" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/fra/adjustedTerminationDate)"/>
                </xsl:call-template>
              </xsl:if>
            </xsl:when>
            <xsl:when test="$productType='CapFloor'">
              <xsl:if test="/SWDML/swLongFormTrade or /SWDML/swShortFormTrade//swUnadjustedTerminationDate">
                <xsl:call-template name="formatDate">
                  <xsl:with-param name="date">
                    <xsl:value-of select="/SWDML/swShortFormTrade//swUnadjustedTerminationDate"/>
                    <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodDates/terminationDate/unadjustedDate"/>
                  </xsl:with-param>
                </xsl:call-template>
              </xsl:if>
            </xsl:when>
            <xsl:when test="$productType='CDS Index'">
              <xsl:call-template name="formatDate">
                <xsl:with-param name="date" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/creditDefaultSwap/generalTerms/scheduledTerminationDate/adjustableDate/unadjustedDate)"/>
              </xsl:call-template>
            </xsl:when>
          </xsl:choose>
        </xsl:variable>
        <xsl:value-of select="$endDate"/>
      </EndDate>
      <FixedPaymentFreq>
        <xsl:choose>
          <xsl:when test="/SWDML/swShortFormTrade and (($productType='IRS') or ($productType='Swaption'))">
            <xsl:value-of select="/SWDML/swShortFormTrade//swFixedPaymentFrequency/periodMultiplier"/>
            <xsl:value-of select="/SWDML/swShortFormTrade//swFixedPaymentFrequency/period"/>
          </xsl:when>
          <xsl:when test="$productType='IRS' or $productType='OIS' or $productType='Swaption'">
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$fixedLeg]/paymentDates/paymentFrequency/periodMultiplier"/>
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$fixedLeg]/paymentDates/paymentFrequency/period"/>
          </xsl:when>
        </xsl:choose>
      </FixedPaymentFreq>
      <FixedPaymentFreq_2/>
      <FloatPaymentFreq>
        <xsl:choose>
          <xsl:when test="/SWDML/swShortFormTrade and (($productType='IRS') or ($productType='Swaption'))">
            <xsl:value-of select="/SWDML/swShortFormTrade//swFloatPaymentFrequency/periodMultiplier"/>
            <xsl:value-of select="/SWDML/swShortFormTrade//swFloatPaymentFrequency/period"/>
          </xsl:when>
          <xsl:when test="$productType='IRS' or $productType='OIS' or $productType = 'Swaption'">
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/paymentDates/paymentFrequency/periodMultiplier"/>
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/paymentDates/paymentFrequency/period"/>
          </xsl:when>
          <xsl:when test="$productType='CapFloor'">
            <xsl:value-of select="/SWDML/swShortFormTrade//paymentFrequency/periodMultiplier"/>
            <xsl:value-of select="/SWDML/swShortFormTrade//paymentFrequency/period"/>
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/paymentDates/paymentFrequency/periodMultiplier"/>
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/paymentDates/paymentFrequency/period"/>
          </xsl:when>
        </xsl:choose>
      </FloatPaymentFreq>
      <FloatPaymentFreq_2/>
      <FloatRollFreq>
        <!-- Since Roll Freq is read only on template for OIS no need to populate this element for OIS -->
        <xsl:choose>
          <xsl:when test="/SWDML/swShortFormTrade and (($productType='IRS') or ($productType='Swaption'))">
            <xsl:value-of select="/SWDML/swShortFormTrade//swRollFrequency/periodMultiplier"/>
            <xsl:value-of select="/SWDML/swShortFormTrade//swRollFrequency/period"/>
          </xsl:when>
          <xsl:when test="$productType='IRS' or $productType = 'Swaption'">
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/calculationPeriodFrequency/periodMultiplier"/>
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/calculationPeriodFrequency/period"/>
          </xsl:when>
          <xsl:when test="$productType='CapFloor'">
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodDates/calculationPeriodFrequency/periodMultiplier"/>
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodDates/calculationPeriodFrequency/period"/>
          </xsl:when>
        </xsl:choose>
      </FloatRollFreq>
      <FloatRollFreq_2/>
      <RollsType>
        <xsl:choose>
          <xsl:when test="$productType='IRS' or $productType='OIS' or $productType='Swaption'">
            <xsl:variable name="rollConvention">
              <xsl:value-of select="/SWDML/swShortFormTrade//rollConvention"/>
              <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/calculationPeriodFrequency/rollConvention"/>
            </xsl:variable>
            <xsl:choose>
              <xsl:when test="starts-with($rollConvention,'IMM')">IMM</xsl:when>
              <xsl:otherwise>Standard</xsl:otherwise>
            </xsl:choose>
          </xsl:when>
          <xsl:when test="$productType='CapFloor'">
            <xsl:variable name="rollConvention">
              <xsl:value-of select="/SWDML/swShortFormTrade//rollConvention"/>
              <xsl:value-of select=" /SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodDates/calculationPeriodFrequency/rollConvention"/>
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
            <xsl:value-of select="/SWDML/swShortFormTrade//rollConvention"/>
            <xsl:value-of select="/SWDML/swLongFormTrade//swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/calculationPeriodFrequency/rollConvention"/>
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
        <xsl:if test="$productType='IRS' or $productType='OIS' or $productType='Swaption' or $productType='CapFloor'">
          <xsl:choose>
            <xsl:when test="$productType='CapFloor'">
              <xsl:variable name="rollConvention">
                <xsl:value-of select="/SWDML/swShortFormTrade//rollConvention"/>
                <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodDates/calculationPeriodFrequency/rollConvention"/>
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
                <xsl:value-of select="/SWDML/swShortFormTrade//rollConvention"/>
                <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/calculationPeriodFrequency/rollConvention"/>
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
        <xsl:if test="$productType='IRS' or $productType='OIS' or $productType='Swaption' or $productType='CapFloor'">
          <xsl:variable name="rollConvention">
            <xsl:value-of select="/SWDML/swShortFormTrade//rollConvention"/>
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/calculationPeriodFrequency/rollConvention"/>
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodDates/calculationPeriodFrequency/rollConvention"/>
          </xsl:variable>
          <xsl:value-of select="string(boolean($rollConvention='EOM'))"/>
        </xsl:if>
      </MonthEndRolls>
      <FirstPeriodStartDate/>
      <FirstPaymentDate/>
      <LastRegularPaymentDate/>
      <FixedRate>
        <xsl:choose>
          <xsl:when test="$productType='IRS' or $productType='OIS' or $productType='Swaption'">
            <xsl:value-of select="/SWDML/swShortFormTrade//fixedRate"/>
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$fixedLeg]/calculationPeriodAmount/calculation/fixedRateSchedule/initialValue"/>
          </xsl:when>
          <xsl:when test="$productType='FRA'">
            <xsl:value-of select="/SWDML/swShortFormTrade/swFraParameters/fixedRate"/>
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/fra/fixedRate"/>
          </xsl:when>
          <xsl:when test="$productType='CDS Index'">
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/creditDefaultSwap/feeLeg/periodicPayment/fixedAmountCalculation/fixedRate"/>
          </xsl:when>
        </xsl:choose>
      </FixedRate>
      <FixedRate_2/>
      <initialPoints/>
      <quotationStyle/>
      <RecoveryRate/>
      <FixedSettlement/>
      <Currency>
        <xsl:value-of select="$currency"/>
      </Currency>
      <Currency_2/>
      <Notional>
        <xsl:choose>
          <xsl:when test="$productType='IRS' or $productType='OIS' or $productType='Swaption'">
            <xsl:value-of select="/SWDML/swShortFormTrade//notional/amount"/>
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodAmount/calculation/notionalSchedule/notionalStepSchedule/initialValue"/>
          </xsl:when>
          <xsl:when test="$productType='FRA'">
            <xsl:value-of select="/SWDML/swShortFormTrade/swFraParameters/notional/amount"/>
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/fra/notional/amount"/>
          </xsl:when>
          <xsl:when test="$productType='CapFloor'">
            <xsl:value-of select="/SWDML/swShortFormTrade//notional/amount"/>
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodAmount/calculation/notionalSchedule/notionalStepSchedule/initialValue"/>
          </xsl:when>
          <xsl:when test="$productType='CDS Index'">
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/creditDefaultSwap/protectionTerms/calculationAmount/amount"/>
          </xsl:when>
        </xsl:choose>
      </Notional>
      <Notional_2/>
      <InitialNotional/>
      <FixedAmount>
        <xsl:choose>
          <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$fixedLeg]/calculationPeriodAmount/knownAmountSchedule">
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$fixedLeg]/calculationPeriodAmount/knownAmountSchedule/initialValue"/>
          </xsl:when>
          <xsl:when test="/SWDML/swShortFormTrade and $productType='IRS'">
            <xsl:value-of select="/SWDML/swShortFormTrade//fixedAmount"/>
          </xsl:when>
        </xsl:choose>
      </FixedAmount>
      <FixedAmountCurrency>
        <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$fixedLeg]/calculationPeriodAmount/knownAmountSchedule/currency"/>
      </FixedAmountCurrency>
      <FixedDayBasis>
        <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$fixedLeg]/calculationPeriodAmount/calculation/dayCountFraction"/>
      </FixedDayBasis>
      <FloatDayBasis>
        <xsl:choose>
          <xsl:when test="$productType='IRS' or $productType='OIS' or $productType='Swaption'">
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodAmount/calculation/dayCountFraction"/>
          </xsl:when>
          <xsl:when test="$productType='FRA'">
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/fra/dayCountFraction"/>
          </xsl:when>
          <xsl:when test="$productType='CapFloor'">
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodAmount/calculation/dayCountFraction"/>
          </xsl:when>
        </xsl:choose>
      </FloatDayBasis>
      <FloatDayBasis_2/>
      <FixedConvention>
        <xsl:value-of select="substring(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$fixedLeg]/paymentDates/paymentDatesAdjustments/businessDayConvention,1,4)"/>
      </FixedConvention>
      <FixedCalcPeriodDatesConvention>
        <xsl:if test="$productType='OIS'">
          <xsl:value-of select="substring(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$fixedLeg]/calculationPeriodDates/ calculationPeriodDatesAdjustments/ businessDayConvention,1,4)"/>
        </xsl:if>
      </FixedCalcPeriodDatesConvention>
      <FixedTerminationDateConvention>
        <xsl:if test="$productType='IRS' or $productType='OIS' or $productType='Swaption'">
          <xsl:value-of select=" substring(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$fixedLeg]/calculationPeriodDates/terminationDate/dateAdjustments/businessDayConvention,1,4)"/>
        </xsl:if>
      </FixedTerminationDateConvention>
      <FloatConvention>
        <xsl:choose>
          <xsl:when test="$productType='IRS' or $productType='OIS' or $productType='Swaption'">
            <xsl:value-of select="substring(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/paymentDates/paymentDatesAdjustments/businessDayConvention,1,4)"/>
          </xsl:when>
          <xsl:when test="$productType='FRA'">
            <xsl:value-of select="substring(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/fra/paymentDate/dateAdjustments/businessDayConvention,1,4)"/>
          </xsl:when>
          <xsl:when test="$productType='CapFloor'">
            <xsl:value-of select="substring(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/paymentDates/paymentDatesAdjustments/businessDayConvention,1,4)"/>
          </xsl:when>
        </xsl:choose>
      </FloatConvention>
      <FloatCalcPeriodDatesConvention>
        <xsl:if test="$productType='OIS'">
          <xsl:value-of select="substring(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/ calculationPeriodDatesAdjustments/businessDayConvention,1,4)"/>
        </xsl:if>
      </FloatCalcPeriodDatesConvention>
      <FloatTerminationDateConvention>
        <xsl:if test="$productType='IRS' or $productType='OIS' or $productType='Swaption'">
          <xsl:value-of select=" substring(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/terminationDate/dateAdjustments/businessDayConvention,1,4)"/>
        </xsl:if>
      </FloatTerminationDateConvention>
      <FloatConvention_2/>
      <FloatTerminationDateConvention_2/>
      <FloatingRateIndex>
        <xsl:choose>
          <xsl:when test="$productType='IRS' or $productType='OIS' or $productType='Swaption'">
            <xsl:value-of select="/SWDML/swShortFormTrade//floatingRateIndex"/>
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodAmount/calculation/floatingRateCalculation/floatingRateIndex"/>
          </xsl:when>
          <xsl:when test="$productType='FRA'">
            <xsl:value-of select="/SWDML/swShortFormTrade/swFraParameters/floatingRateIndex"/>
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/fra/floatingRateIndex"/>
          </xsl:when>
          <xsl:when test="$productType='CapFloor'">
            <xsl:value-of select="/SWDML/swShortFormTrade//floatingRateIndex"/>
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodAmount/calculation/floatingRateCalculation/floatingRateIndex"/>
          </xsl:when>
        </xsl:choose>
      </FloatingRateIndex>
      <FloatingRateIndex_2/>
      <InflationLag/>
      <IndexSource/>
      <InterpolationMethod/>
      <InitialIndexLevel/>
      <RelatedBond/>
      <IndexTenor1>
        <xsl:choose>
		  <xsl:when test="$productType='IRS' and /SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/initialStub and /SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/finalStub">
				<xsl:value-of select="/SWDML/swLongFormTrade//swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/initialStub/floatingRate[1]/indexTenor/periodMultiplier"/>
				<xsl:value-of select="/SWDML/swLongFormTrade//swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/initialStub/floatingRate[1]/indexTenor/period"/>
		  </xsl:when>
          <xsl:when test="/SWDML/swShortFormTrade and (($productType='IRS') or ($productType='Swaption'))">
            <xsl:value-of select="/SWDML/swShortFormTrade//swStubIndexTenor[1]/periodMultiplier"/>
            <xsl:value-of select="/SWDML/swShortFormTrade//swStubIndexTenor[1]/period"/>
          </xsl:when>
          <xsl:when test="$productType='FRA'">
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/fra/indexTenor[1]/periodMultiplier"/>
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/fra/indexTenor[1]/period"/>
          </xsl:when>
          <xsl:when test="$productType='CapFloor'">
            <xsl:value-of select="/SWDML/swShortFormTrade//indexTenor/periodMultiplier"/>
            <xsl:value-of select="/SWDML/swShortFormTrade//indexTenor/period"/>
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodAmount/calculation/floatingRateCalculation/indexTenor/periodMultiplier"/>
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodAmount/calculation/floatingRateCalculation/indexTenor/period"/>
          </xsl:when>
          <xsl:when test="$productType='IRS' or $productType='Swaption'">
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount//floatingRate[1]/indexTenor/periodMultiplier"/>
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount//floatingRate[1]/indexTenor/period"/>
          </xsl:when>
        </xsl:choose>
      </IndexTenor1>
      <IndexTenor1_2/>
      <LinearInterpolation>
        <xsl:choose>
          <xsl:when test="/SWDML/swLongFormTrade and $productType='FRA'">
            <xsl:value-of select="string(boolean(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/fra/indexTenor[2]))"/>
          </xsl:when>
		  <xsl:when test="$productType='IRS' and /SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/initialStub and /SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/finalStub and /SWDML/swLongFormTrade//swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/initialStub/floatingRate[1]">
			<xsl:value-of select="string(boolean(/SWDML/swLongFormTrade//swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/initialStub/floatingRate[2]))"/>
		  </xsl:when>
          <xsl:when test="($productType='IRS' or $productType='Swaption') and /SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount//floatingRate[1]">
            <xsl:value-of select="string(boolean(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount//floatingRate[2]))"/>
          </xsl:when>
        </xsl:choose>
      </LinearInterpolation>
      <LinearInterpolation_2/>
      <IndexTenor2>
        <xsl:choose>
          <xsl:when test="/SWDML/swShortFormTrade and (($productType='IRS') or ($productType='Swaption'))">
            <xsl:value-of select="/SWDML/swShortFormTrade//swStubIndexTenor[2]/periodMultiplier"/>
            <xsl:value-of select="/SWDML/swShortFormTrade//swStubIndexTenor[2]/period"/>
          </xsl:when>
          <xsl:when test="$productType='FRA'">
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/fra/indexTenor[2]/periodMultiplier"/>
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/fra/indexTenor[2]/period"/>
          </xsl:when>
		  <xsl:when test="$productType='IRS' and /SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/initialStub and /SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/finalStub">
				<xsl:value-of select="/SWDML/swLongFormTrade//swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/initialStub/floatingRate[2]/indexTenor/periodMultiplier"/>
				<xsl:value-of select="/SWDML/swLongFormTrade//swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/initialStub/floatingRate[2]/indexTenor/period"/>
		  </xsl:when>
          <xsl:when test="$productType='IRS' or $productType='Swaption'">
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount//floatingRate[2]/indexTenor/periodMultiplier"/>
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount//floatingRate[2]/indexTenor/period"/>
          </xsl:when>
        </xsl:choose>
      </IndexTenor2>
      <IndexTenor2_2/>
      <InitialInterpolationIndex>
		<xsl:choose>
			<xsl:when test="/SWDML/swShortFormTrade//swStubFloatingRateIndex[2] and /SWDML/swShortFormTrade//swStubFloatingRateIndex[1] != /SWDML/swShortFormTrade//swStubFloatingRateIndex[2] and (($productType='IRS') or ($productType='Swaption'))">
				<xsl:value-of select="/SWDML/swShortFormTrade//swStubFloatingRateIndex[1]"/>
			</xsl:when>
			<xsl:when test="$productType='CapFloor' and count(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream[$floatingLeg]/stubCalculationPeriodAmount//floatingRate)=2 and /SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream[$floatingLeg]/stubCalculationPeriodAmount//floatingRate[1]/floatingRateIndex != /SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream[$floatingLeg]/stubCalculationPeriodAmount//floatingRate[2]/floatingRateIndex">
				<xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream[$floatingLeg]/stubCalculationPeriodAmount//floatingRate[1]/floatingRateIndex"/>			
			</xsl:when>
			<xsl:when test="$productType='IRS' and /SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/initialStub and /SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/finalStub and count(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/initialStub/floatingRate)=2 and /SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/initialStub/floatingRate[1]/floatingRateIndex != /SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/initialStub/floatingRate[2]/floatingRateIndex">
				<xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/initialStub/floatingRate[1]/floatingRateIndex"/>
			</xsl:when>
			<xsl:when test="($productType='IRS' or $productType='Swaption') and count(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[$floatingLeg]/stubCalculationPeriodAmount//floatingRate)=2 and /SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[$floatingLeg]/stubCalculationPeriodAmount//floatingRate[1]/floatingRateIndex != /SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[$floatingLeg]/stubCalculationPeriodAmount//floatingRate[2]/floatingRateIndex">
				<xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[$floatingLeg]/stubCalculationPeriodAmount//floatingRate[1]/floatingRateIndex"/>			
			</xsl:when>
		</xsl:choose>
      </InitialInterpolationIndex>
      <InitialInterpolationIndex_2/>
      <SpreadOverIndex>
        <xsl:if test="/SWDML/swLongFormTrade and ($productType='IRS' or $productType='CapFloor' or $productType='Swaption')">
          <!-- not applicable for OIS -->
          <xsl:choose>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodAmount/calculation/floatingRateCalculation/spreadSchedule/initialValue">
              <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodAmount/calculation/floatingRateCalculation/spreadSchedule/initialValue"/>
            </xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodAmount/calculation/floatingRateCalculation/spreadSchedule/initialValue">
              <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodAmount/calculation/floatingRateCalculation/spreadSchedule/initialValue"/>
            </xsl:when>
            <xsl:otherwise>0</xsl:otherwise>
          </xsl:choose>
        </xsl:if>
      </SpreadOverIndex>
      <SpreadOverIndex_2/>
      <FirstFixingRate>
        <xsl:if test="$productType='IRS' or $productType='Swaption'">
          <!-- not applicable for OIS -->
          <!-- stubRate if present takes precedence over initialRate -->
          <xsl:choose>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/initialStub/stubRate">
              <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/initialStub/stubRate"/>
            </xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodAmount/calculation/floatingRateCalculation/initialRate">
              <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodAmount/calculation/floatingRateCalculation/initialRate"/>
            </xsl:when>
            <xsl:when test="/SWDML/swShortFormTrade/swIrsParameters/initialRate">
              <xsl:value-of select="/SWDML/swShortFormTrade/swIrsParameters/initialRate"/>
            </xsl:when>
          </xsl:choose>
        </xsl:if>
      </FirstFixingRate>
      <FirstFixingRate_2/>
      <FixingDaysOffset>
        <xsl:choose>
          <xsl:when test="$productType='IRS' or $productType='OIS' or $productType='Swaption'">
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/resetDates/fixingDates/periodMultiplier"/>
          </xsl:when>
          <xsl:when test="$productType='FRA'">
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/fra/fixingDateOffset/periodMultiplier"/>
          </xsl:when>
          <xsl:when test="$productType='CapFloor'">
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/resetDates/fixingDates/periodMultiplier"/>
          </xsl:when>
        </xsl:choose>
      </FixingDaysOffset>
      <FixingDaysOffset_2/>
      <FixingHolidayCentres>
        <xsl:choose>
          <xsl:when test="$productType='IRS' or $productType='OIS' or $productType='Swaption'">
            <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/resetDates/fixingDates/businessCenters">
              <xsl:sort select="."/>
            </xsl:apply-templates>
          </xsl:when>
          <xsl:when test="$productType='FRA'">
            <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/fra/fixingDateOffset/businessCenters">
              <xsl:sort select="."/>
            </xsl:apply-templates>
          </xsl:when>
          <xsl:when test="$productType='CapFloor'">
            <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/resetDates/fixingDates/businessCenters">
              <xsl:sort select="."/>
            </xsl:apply-templates>
          </xsl:when>
        </xsl:choose>
      </FixingHolidayCentres>
      <FixingHolidayCentres_2/>
      <ResetInArrears>
        <xsl:choose>
          <xsl:when test="/SWDML/swLongFormTrade and ($productType='IRS' or $productType='Swaption')">
            <xsl:value-of select="string(boolean(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/resetDates[resetRelativeTo='CalculationPeriodEndDate']))"/>
          </xsl:when>
          <xsl:when test="/SWDML/swLongFormTrade and $productType='CapFloor'">
            <xsl:value-of select="string(boolean(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/resetDates[resetRelativeTo='CalculationPeriodEndDate']))"/>
          </xsl:when>
        </xsl:choose>
      </ResetInArrears>
      <ResetInArrears_2/>
      <FirstFixingDifferent>
        <xsl:if test="/SWDML/swLongFormTrade and $productType='IRS' or $productType='Swaption'">
          <xsl:value-of select="string(boolean(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/resetDates/initialFixingDate))"/>
        </xsl:if>
      </FirstFixingDifferent>
      <FirstFixingDifferent_2/>
      <FirstFixingDaysOffset>
        <xsl:if test="$productType='IRS' or $productType='Swaption'">
          <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/resetDates/initialFixingDate/periodMultiplier"/>
        </xsl:if>
      </FirstFixingDaysOffset>
      <FirstFixingDaysOffset_2/>
      <FirstFixingHolidayCentres>
        <xsl:if test="$productType='IRS' or $productType='Swaption'">
          <xsl:if test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/resetDates/initialFixingDate">
            <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/resetDates/initialFixingDate/businessCenters">
              <xsl:sort select="."/>
            </xsl:apply-templates>
          </xsl:if>
        </xsl:if>
      </FirstFixingHolidayCentres>
      <FirstFixingHolidayCentres_2/>
      <PaymentHolidayCentres>
        <xsl:choose>
          <xsl:when test="$productType='IRS' or $productType='OIS' or $productType='Swaption'">
            <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/paymentDates/paymentDatesAdjustments/businessCenters">
              <xsl:sort select="."/>
            </xsl:apply-templates>
          </xsl:when>
          <xsl:when test="$productType='FRA'">
            <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/fra/paymentDate/dateAdjustments/businessCenters">
              <xsl:sort select="."/>
            </xsl:apply-templates>
          </xsl:when>
          <xsl:when test="$productType='CapFloor'">
            <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/paymentDates/paymentDatesAdjustments/businessCenters">
              <xsl:sort select="."/>
            </xsl:apply-templates>
          </xsl:when>
        </xsl:choose>
      </PaymentHolidayCentres>
      <PaymentHolidayCentres_2>
		<xsl:if test="$productType='IRS'">
            <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$fixedLeg]/paymentDates/paymentDatesAdjustments/businessCenters">
              <xsl:sort select="."/>
            </xsl:apply-templates>
		</xsl:if>
      </PaymentHolidayCentres_2>
      <PaymentLag>
        <xsl:if test="/SWDML/swLongFormTrade">
          <xsl:if test="$productType='IRS' or $productType='OIS' or $productType='Swaption' or $productType='CapFloor'">
            <xsl:choose>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/paymentDates/paymentDaysOffset">
                <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/paymentDates/paymentDaysOffset/periodMultiplier"/>
              </xsl:when>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/paymentDates/paymentDaysOffset">
                <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/paymentDates/paymentDaysOffset/periodMultiplier"/>
              </xsl:when>
              <xsl:otherwise>0</xsl:otherwise>
            </xsl:choose>
          </xsl:if>
        </xsl:if>
      </PaymentLag>
      <PaymentLag_2/>
      <RollHolidayCentres>
        <xsl:choose>
          <xsl:when test="$productType='IRS' or $productType='OIS' or $productType='Swaption'">
                  <xsl:choose>
              <xsl:when test="/SWDML/swLongFormTrade//swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/calculationPeriodDatesAdjustments/businessDayConvention != 'NONE'">
                <xsl:apply-templates select="/SWDML/swLongFormTrade//swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/calculationPeriodDatesAdjustments/businessCenters">
                <xsl:sort select="."/>
                </xsl:apply-templates>
              </xsl:when>
              <xsl:when test="/SWDML/swLongFormTrade//swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/terminationDate/dateAdjustments/businessDayConvention != 'NONE'">
             <xsl:apply-templates select="/SWDML/swLongFormTrade//swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/terminationDate/dateAdjustments/businessCenters">
            <xsl:sort select="."/>
            </xsl:apply-templates>
            </xsl:when>  
            <xsl:otherwise>
            <xsl:apply-templates select="/SWDML/swLongFormTrade//swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/effectiveDate/dateAdjustments/businessCenters">
            <xsl:sort select="."/>
            </xsl:apply-templates>
            </xsl:otherwise>   
            </xsl:choose>
          </xsl:when>
          <xsl:when test="$productType='CapFloor'">
            <xsl:choose>
              <xsl:when test="/SWDML/swLongFormTrade//swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodDates/calculationPeriodDatesAdjustments/businessDayConvention = 'NONE'">
                <xsl:apply-templates select="/SWDML/swLongFormTrade//swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/paymentDates/paymentDatesAdjustments/businessCenters">
                  <xsl:sort select="."/>
                </xsl:apply-templates>
              </xsl:when>
              <xsl:otherwise>
                <xsl:apply-templates select="/SWDML/swLongFormTrade//swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodDates/calculationPeriodDatesAdjustments/businessCenters">
                  <xsl:sort select="."/>
                </xsl:apply-templates>
              </xsl:otherwise>
            </xsl:choose>
          </xsl:when>
        </xsl:choose>
      </RollHolidayCentres>
      <RollHolidayCentres_2>
      <xsl:if test="$productType='IRS'">
        <xsl:apply-templates select="/SWDML/swLongFormTrade//swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$fixedLeg]/calculationPeriodDates/calculationPeriodDatesAdjustments/businessCenters">
			<xsl:sort select="."/>
        </xsl:apply-templates>
      </xsl:if>
      </RollHolidayCentres_2>
      <AdjustFixedStartDate>
        <xsl:if test="/SWDML/swLongFormTrade">
          <xsl:if test="$productType='IRS' or $productType='OIS' or $productType='Swaption'">
            <xsl:variable name="effDateBusDayConv" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$fixedLeg]/calculationPeriodDates/effectiveDate/dateAdjustments/businessDayConvention)"/>
            <xsl:choose>
              <xsl:when test="$effDateBusDayConv='NONE'">false</xsl:when>
              <xsl:otherwise>true</xsl:otherwise>
            </xsl:choose>
          </xsl:if>
        </xsl:if>
      </AdjustFixedStartDate>
      <AdjustFloatStartDate>
        <xsl:if test="/SWDML/swLongFormTrade">
          <xsl:choose>
            <xsl:when test="$productType='IRS' or $productType='OIS' or $productType='Swaption'">
              <xsl:variable name="effDateBusDayConv" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/effectiveDate/dateAdjustments/businessDayConvention)"/>
              <xsl:choose>
                <xsl:when test="$effDateBusDayConv='NONE'">false</xsl:when>
                <xsl:otherwise>true</xsl:otherwise>
              </xsl:choose>
            </xsl:when>
            <xsl:when test="$productType='CapFloor'">
              <xsl:variable name="effDateBusDayConv" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodDates/effectiveDate/dateAdjustments/businessDayConvention)"/>
              <xsl:choose>
                <xsl:when test="$effDateBusDayConv='NONE'">false</xsl:when>
                <xsl:otherwise>true</xsl:otherwise>
              </xsl:choose>
            </xsl:when>
          </xsl:choose>
        </xsl:if>
      </AdjustFloatStartDate>
      <AdjustFloatStartDate_2/>
      <AdjustRollEnd>
        <xsl:if test="/SWDML/swLongFormTrade">
          <xsl:if test="$productType='IRS' or $productType='OIS' or $productType='Swaption'">
            <xsl:variable name="fixedCalcPeriodBusDayConv" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$fixedLeg]/calculationPeriodDates/calculationPeriodDatesAdjustments/businessDayConvention)"/>
            <xsl:choose>
              <xsl:when test="$fixedCalcPeriodBusDayConv='NONE'">false</xsl:when>
              <xsl:otherwise>true</xsl:otherwise>
            </xsl:choose>
          </xsl:if>
        </xsl:if>
      </AdjustRollEnd>
      <AdjustFloatRollEnd>
        <xsl:choose>
          <xsl:when test="$productType='IRS' or $productType='OIS' or $productType='Swaption'">
            <xsl:choose>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/calculationPeriodDatesAdjustments/businessDayConvention = 'NONE'">false</xsl:when>
              <xsl:otherwise>true</xsl:otherwise>
            </xsl:choose>
          </xsl:when>
          <xsl:when test="$productType='CapFloor'">
            <xsl:choose>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodDates/calculationPeriodDatesAdjustments/businessDayConvention = 'NONE'">false</xsl:when>
              <xsl:otherwise>true</xsl:otherwise>
            </xsl:choose>
          </xsl:when>
        </xsl:choose>
      </AdjustFloatRollEnd>
       <AdjustFloatRollEnd_2/>
      <AdjustFixedFinalRollEnd>
        <xsl:if test="/SWDML/swLongFormTrade">
          <xsl:if test="$productType='IRS' or $productType='OIS' or $productType='Swaption'">
            <xsl:variable name="termDateBusDayConv" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$fixedLeg]/calculationPeriodDates/terminationDate/dateAdjustments/businessDayConvention)"/>
            <xsl:choose>
              <xsl:when test="$termDateBusDayConv='NONE'">false</xsl:when>
              <xsl:otherwise>true</xsl:otherwise>
            </xsl:choose>
          </xsl:if>
        </xsl:if>
      </AdjustFixedFinalRollEnd>
      <AdjustFinalRollEnd>
        <xsl:if test="/SWDML/swLongFormTrade">
          <xsl:choose>
            <xsl:when test="$productType='IRS' or $productType='OIS' or $productType='Swaption'">
              <xsl:variable name="termDateBusDayConv" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/terminationDate/dateAdjustments/businessDayConvention)"/>
              <xsl:choose>
                <xsl:when test="$termDateBusDayConv='NONE'">false</xsl:when>
                <xsl:otherwise>true</xsl:otherwise>
              </xsl:choose>
            </xsl:when>
            <xsl:when test="$productType='CapFloor'">
              <xsl:variable name="termDateBusDayConv" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodDates/terminationDate/dateAdjustments/businessDayConvention)"/>
              <xsl:choose>
                <xsl:when test="$termDateBusDayConv='NONE'">false</xsl:when>
                <xsl:otherwise>true</xsl:otherwise>
              </xsl:choose>
            </xsl:when>
          </xsl:choose>
        </xsl:if>
      </AdjustFinalRollEnd>
      <AdjustFinalRollEnd_2/>
      <CompoundingMethod>
        <xsl:if test="/SWDML/swLongFormTrade">
          <xsl:choose>
            <xsl:when test="$productType='IRS' or $productType='Swaption'">
              <!-- not applicable for OIS -->
              <xsl:variable name="compoundingMethod" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodAmount/calculation/compoundingMethod)"/>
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
              <xsl:variable name="compoundingMethod" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodAmount/calculation/compoundingMethod)"/>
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
          </xsl:choose>
        </xsl:if>
        <xsl:if test="/SWDML/swShortFormTrade and (($productType='IRS') or ($productType='Swaption'))">
          <xsl:variable name="compoundingMethod" select="string(/SWDML/swShortFormTrade//swCompoundingMethod)"/>
          <xsl:choose>
            <xsl:when test="$compoundingMethod='Flat'">F</xsl:when>
            <!-- Flat -->
            <xsl:when test="$compoundingMethod='Straight'">S</xsl:when>
            <!-- Straight -->
            <xsl:when test="$compoundingMethod='SpreadExclusive'">E</xsl:when>
            <!-- Spread Exclusive -->
            <xsl:when test="$compoundingMethod='None'">N</xsl:when>
            <!--xsl:otherwise>N</xsl:otherwise-->
            <!--Bugzilla 46843 - If compoundingMethod not provided in short form, set to N when roll frequency = floating payment frequency-->
            <xsl:otherwise>
              <xsl:if test="/SWDML/swShortFormTrade//swFloatPaymentFrequency and /SWDML/swShortFormTrade//swRollFrequency">
                <xsl:if test="(/SWDML/swShortFormTrade//swFloatPaymentFrequency/periodMultiplier=/SWDML/swShortFormTrade//swRollFrequency/periodMultiplier) and (/SWDML/swShortFormTrade//swFloatPaymentFrequency/period=/SWDML/swShortFormTrade//swRollFrequency/period)">N</xsl:if>
              </xsl:if>
            </xsl:otherwise>
          </xsl:choose>
        </xsl:if>
      </CompoundingMethod>
      <CompoundingMethod_2/>
      <AveragingMethod/>
      <AveragingMethod_2/>
      <FloatingRateMultiplier/>
      <FloatingRateMultiplier_2/>
      <DesignatedMaturity>
        <xsl:if test="$productType='IRS'">
          <xsl:value-of select="/SWDML/swLongFormTrade//swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodAmount/calculation/floatingRateCalculation/indexTenor/periodMultiplier"/>
          <xsl:value-of select="/SWDML/swLongFormTrade//swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodAmount/calculation/floatingRateCalculation/indexTenor/period"/>
        </xsl:if>
      </DesignatedMaturity>
      <DesignatedMaturity_2/>
      <ResetFreq/>
      <ResetFreq_2/>
      <WeeklyRollConvention/>
      <WeeklyRollConvention_2/>
      <RateCutOffDays/>
      <RateCutOffDays_2/>
      <InitialExchange/>
      <FinalExchange/>
      <MarkToMarket/>
      <IntermediateExchange/>
      <MTMRateSource/>
      <MTMRateSourcePage/>
      <MTMFixingDate/>
      <MTMFixingHolidayCentres/>
      <MTMFixingTime/>
      <MTMLocation/>
      <MTMCutoffTime/>
      <CalculationPeriodDays>
        <xsl:choose>
          <xsl:when test="$productType='FRA'">
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/fra/calculationPeriodNumberOfDays"/>
          </xsl:when>
          <xsl:when test="$productType='IRS' and $referenceCurrency='BRL'">
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swFutureValue/calculationPeriodNumberOfDays"/>
          </xsl:when>
        </xsl:choose>
      </CalculationPeriodDays>
      <FraDiscounting>
        <xsl:if test="$productType='FRA'">
          <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/fra/fraDiscounting"/>
        </xsl:if>
      </FraDiscounting>
      <HasBreak>
        <xsl:if test="$productType='IRS' or $productType='Swaption' or $productType='CapFloor' or $productType='OIS'">
          <xsl:choose>
            <xsl:when test="/SWDML/swShortFormTrade//swEarlyTerminationProvision">true</xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swEarlyTerminationProvision">true</xsl:when>
            <xsl:otherwise>false</xsl:otherwise>
          </xsl:choose>
        </xsl:if>
      </HasBreak>
      <BreakFromSwap>
        <xsl:if test="$productType='IRS' or $productType='Swaption' or $productType='CapFloor'  or $productType='OIS'">
          <xsl:choose>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swEarlyTerminationProvision/swBreakFirstDate[@offsetFromSwapEffectiveDate='true']">true</xsl:when>
            <xsl:when test="/SWDML/swShortFormTrade//swEarlyTerminationProvision/swBreakFirstDate[@offsetFromSwapEffectiveDate='true']">true</xsl:when>
            <xsl:otherwise>false</xsl:otherwise>
          </xsl:choose>
        </xsl:if>
      </BreakFromSwap>
      <BreakOverride>
        <xsl:if test="$productType='IRS' or $productType='Swaption' or $productType='CapFloor' or $productType='OIS'">
          <xsl:choose>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swEarlyTerminationProvision/swBreakOverrideFirstDate">true</xsl:when>
            <xsl:when test="/SWDML/swShortFormTrade//swEarlyTerminationProvision/swBreakOverrideFirstDate">true</xsl:when>
            <xsl:otherwise>false</xsl:otherwise>
          </xsl:choose>
        </xsl:if>
      </BreakOverride>
      <BreakCalculationMethod>
        <xsl:if test="$productType='IRS' or $productType='Swaption' or $productType='CapFloor' or $productType='OIS'">
          <xsl:choose>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swEarlyTerminationProvision/swBreakCalculationMethod='Adjust To Coupon Dates'">Adjusted</xsl:when>
            <xsl:when test="/SWDML/swShortFormTrade//swEarlyTerminationProvision/swBreakCalculationMethod='Adjust To Coupon Dates'">Adjusted</xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swEarlyTerminationProvision/swBreakCalculationMethod='Straight Calendar Dates'">Unadjusted</xsl:when>
            <xsl:when test="/SWDML/swShortFormTrade//swEarlyTerminationProvision/swBreakCalculationMethod='Straight Calendar Dates'">Unadjusted</xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade//swEarlyTerminationProvision/swBreakCalculationMethod='ISDA Standard Method'">Standard</xsl:when>
            <xsl:when test="/SWDML/swShortFormTrade//swEarlyTerminationProvision/swBreakCalculationMethod='ISDA Standard Method'">Standard</xsl:when>
            <xsl:otherwise>Standard</xsl:otherwise>
          </xsl:choose>
        </xsl:if>
      </BreakCalculationMethod>
      <BreakFirstDateTenor>
        <xsl:if test="$productType='IRS' or $productType='Swaption' or $productType='CapFloor' or $productType='OIS'">
          <xsl:choose>
            <xsl:when test="/SWDML/swShortFormTrade//swEarlyTerminationProvision/swBreakFirstDate">
              <xsl:value-of select="/SWDML/swShortFormTrade//swEarlyTerminationProvision/swBreakFirstDate/periodMultiplier"/>
              <xsl:value-of select="/SWDML/swShortFormTrade//swEarlyTerminationProvision/swBreakFirstDate/period"/>
            </xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swEarlyTerminationProvision/swBreakFirstDate">
              <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swEarlyTerminationProvision/swBreakFirstDate/periodMultiplier"/>
              <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swEarlyTerminationProvision/swBreakFirstDate/period"/>
            </xsl:when>
          </xsl:choose>
        </xsl:if>
      </BreakFirstDateTenor>
      <BreakFrequency>
        <xsl:if test="$productType='IRS' or $productType='Swaption' or $productType='CapFloor' or $productType='OIS'">
          <xsl:choose>
            <xsl:when test="/SWDML/swShortFormTrade//swEarlyTerminationProvision/swBreakFrequency">
              <xsl:value-of select="/SWDML/swShortFormTrade//swEarlyTerminationProvision/swBreakFrequency/periodMultiplier"/>
              <xsl:value-of select="/SWDML/swShortFormTrade//swEarlyTerminationProvision/swBreakFrequency/period"/>
            </xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swEarlyTerminationProvision/swBreakFrequency">
              <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swEarlyTerminationProvision/swBreakFrequency/periodMultiplier"/>
              <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swEarlyTerminationProvision/swBreakFrequency/period"/>
            </xsl:when>
          </xsl:choose>
        </xsl:if>
      </BreakFrequency>
      <!-- OM = Optional - Mutual; M = Mandatory; OUM = Optional - Unilateral My Option; OUO = Optional - Unilateral Other Party Option -->
      <BreakOptionA>
        <xsl:if test="$productType='IRS' or $productType='Swaption' or $productType='OIS'">
          <xsl:choose>
            <xsl:when test="/SWDML/swShortFormTrade//swEarlyTerminationProvision">OM</xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision/mandatoryEarlyTermination">M</xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision/optionalEarlyTermination">
              <xsl:choose>
                <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision/optionalEarlyTermination/singlePartyOption/buyerPartyReference[@href=concat('#',$partyA)]">OUM</xsl:when>
                <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision/optionalEarlyTermination/singlePartyOption/buyerPartyReference[@href=concat('#',$partyB)]">OUO</xsl:when>
                <xsl:otherwise>OM</xsl:otherwise>
              </xsl:choose>
            </xsl:when>
          </xsl:choose>
        </xsl:if>
        <xsl:if test="$productType='CapFloor'">
          <xsl:choose>
            <xsl:when test="/SWDML/swShortFormTrade//swEarlyTerminationProvision">OM</xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision/mandatoryEarlyTermination">M</xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision/optionalEarlyTermination">
              <xsl:choose>
                <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision/optionalEarlyTermination/singlePartyOption/buyerPartyReference[@href=concat('#',$partyA)]">OUM</xsl:when>
                <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision/optionalEarlyTermination/singlePartyOption/buyerPartyReference[@href=concat('#',$partyB)]">OUO</xsl:when>
                <xsl:otherwise>OM</xsl:otherwise>
              </xsl:choose>
            </xsl:when>
          </xsl:choose>
        </xsl:if>
      </BreakOptionA>
      <BreakDate>
        <xsl:if test="$productType='IRS' or $productType='Swaption' or $productType='OIS'">
          <xsl:if test="/SWDML/swShortFormTrade//swEarlyTerminationProvision/swBreakOverrideFirstDate">
            <xsl:call-template name="formatDate">
              <xsl:with-param name="date" select="string(/SWDML/swShortFormTrade//swEarlyTerminationProvision/swBreakOverrideFirstDate)"/>
            </xsl:call-template>
          </xsl:if>
          <xsl:choose>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision">
              <xsl:call-template name="formatDate">
                <xsl:with-param name="date">
                  <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision/mandatoryEarlyTermination/mandatoryEarlyTerminationDate/unadjustedDate"/>
                  <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision/optionalEarlyTermination/cashSettlement/cashSettlementPaymentDate/adjustableDates/unadjustedDate[1]"/>
                  <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision/optionalEarlyTermination/cashSettlement/cashSettlementPaymentDate/businessDateRange/unadjustedFirstDate"/>
                </xsl:with-param>
              </xsl:call-template>
            </xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swEarlyTerminationProvision/swBreakOverrideFirstDate">
              <xsl:call-template name="formatDate">
                <xsl:with-param name="date">
                  <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swEarlyTerminationProvision/swBreakOverrideFirstDate"/>
                </xsl:with-param>
              </xsl:call-template>
            </xsl:when>
          </xsl:choose>
        </xsl:if>
        <xsl:if test="$productType='CapFloor'">
          <xsl:if test="/SWDML/swShortFormTrade//swEarlyTerminationProvision/swBreakOverrideFirstDate">
            <xsl:call-template name="formatDate">
              <xsl:with-param name="date" select="string(/SWDML/swShortFormTrade//swEarlyTerminationProvision/swBreakOverrideFirstDate)"/>
            </xsl:call-template>
          </xsl:if>
          <xsl:choose>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision">
              <xsl:call-template name="formatDate">
                <xsl:with-param name="date">
                  <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision/mandatoryEarlyTermination/mandatoryEarlyTerminationDate/unadjustedDate"/>
                  <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision/optionalEarlyTermination/cashSettlement/cashSettlementPaymentDate/adjustableDates/unadjustedDate[1]"/>
                  <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision/optionalEarlyTermination/cashSettlement/cashSettlementPaymentDate/businessDateRange/unadjustedFirstDate"/>
                </xsl:with-param>
              </xsl:call-template>
            </xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swEarlyTerminationProvision/swBreakOverrideFirstDate">
              <xsl:call-template name="formatDate">
                <xsl:with-param name="date">
                  <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swEarlyTerminationProvision/swBreakOverrideFirstDate"/>
                </xsl:with-param>
              </xsl:call-template>
            </xsl:when>
          </xsl:choose>
        </xsl:if>
      </BreakDate>
      <BreakExpirationDate>
        <xsl:if test="$productType='IRS' or $productType='Swaption' or $productType='OIS'">
          <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision/optionalEarlyTermination//expirationDate/relativeDate/periodMultiplier"/>
          <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision/optionalEarlyTermination/bermudaExercise/bermudaExerciseDates/relativeDates/periodMultiplier"/>
        </xsl:if>
        <xsl:if test="$productType='CapFloor'">
          <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision/optionalEarlyTermination//expirationDate/relativeDate/periodMultiplier"/>
          <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision/optionalEarlyTermination/bermudaExercise/bermudaExerciseDates/relativeDates/periodMultiplier"/>
        </xsl:if>
      </BreakExpirationDate>
      <BreakEarliestTime>
        <xsl:if test="$productType='IRS' or $productType='Swaption' or $productType='OIS'">
          <xsl:if test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision/optionalEarlyTermination">
            <xsl:call-template name="formatTime">
              <xsl:with-param name="time" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision/optionalEarlyTermination//earliestExerciseTime/hourMinuteTime)"/>
            </xsl:call-template>
          </xsl:if>
        </xsl:if>
        <xsl:if test="$productType='CapFloor'">
          <xsl:if test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision/optionalEarlyTermination">
            <xsl:call-template name="formatTime">
              <xsl:with-param name="time" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision/optionalEarlyTermination//earliestExerciseTime/hourMinuteTime)"/>
            </xsl:call-template>
          </xsl:if>
        </xsl:if>
      </BreakEarliestTime>
      <BreakLatestTime/>
      <BreakCalcAgentA>
        <xsl:if test="$productType='IRS' or $productType='Swaption' or $productType='OIS'">
          <xsl:choose>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision/mandatoryEarlyTermination">
              <xsl:choose>
                <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision/mandatoryEarlyTermination/calculationAgent/calculationAgentParty[.='AsSpecifiedInMasterAgreement']">As Specified in Master Agreement</xsl:when>
                <xsl:when test="count(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision/mandatoryEarlyTermination/calculationAgent/calculationAgentPartyReference)=2">Joint</xsl:when>
                <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision/mandatoryEarlyTermination/calculationAgent/calculationAgentPartyReference[@href=concat('#',$partyA)]">My Entity</xsl:when>
                <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision/mandatoryEarlyTermination/calculationAgent/calculationAgentPartyReference[@href=concat('#',$partyB)]">Other Entity</xsl:when>
              </xsl:choose>
            </xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision/optionalEarlyTermination">
              <xsl:choose>
                <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision/optionalEarlyTermination/calculationAgent/calculationAgentParty[.='AsSpecifiedInMasterAgreement']">As Specified in Master Agreement</xsl:when>
                <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision/optionalEarlyTermination/calculationAgent/calculationAgentParty[.='NonExercisingParty']">Non-Exercising Party</xsl:when>
                <xsl:when test="count(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision/optionalEarlyTermination/calculationAgent/calculationAgentPartyReference)=2">Joint</xsl:when>
                <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision/optionalEarlyTermination/calculationAgent/calculationAgentPartyReference[@href=concat('#',$partyA)]">My Entity</xsl:when>
                <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision/optionalEarlyTermination/calculationAgent/calculationAgentPartyReference[@href=concat('#',$partyB)]">Other Entity</xsl:when>
              </xsl:choose>
            </xsl:when>
          </xsl:choose>
        </xsl:if>
        <xsl:if test="$productType='CapFloor'">
          <xsl:choose>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision/mandatoryEarlyTermination">
              <xsl:choose>
                <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision/mandatoryEarlyTermination/calculationAgent/calculationAgentParty[.='AsSpecifiedInMasterAgreement']">As Specified in Master Agreement</xsl:when>
                <xsl:when test="count(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision/mandatoryEarlyTermination/calculationAgent/calculationAgentPartyReference)=2">Joint</xsl:when>
                <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision/mandatoryEarlyTermination/calculationAgent/calculationAgentPartyReference[@href=concat('#',$partyA)]">My Entity</xsl:when>
                <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision/mandatoryEarlyTermination/calculationAgent/calculationAgentPartyReference[@href=concat('#',$partyB)]">Other Entity</xsl:when>
              </xsl:choose>
            </xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision/optionalEarlyTermination">
              <xsl:choose>
                <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision/optionalEarlyTermination/calculationAgent/calculationAgentParty[.='AsSpecifiedInMasterAgreement']">As Specified in Master Agreement</xsl:when>
                <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision/optionalEarlyTermination/calculationAgent/calculationAgentParty[.='NonExercisingParty']">Non-Exercising Party</xsl:when>
                <xsl:when test="count(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision/optionalEarlyTermination/calculationAgent/calculationAgentPartyReference)=2">Joint</xsl:when>
                <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision/optionalEarlyTermination/calculationAgent/calculationAgentPartyReference[@href=concat('#',$partyA)]">My Entity</xsl:when>
                <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision/optionalEarlyTermination/calculationAgent/calculationAgentPartyReference[@href=concat('#',$partyB)]">Other Entity</xsl:when>
              </xsl:choose>
            </xsl:when>
          </xsl:choose>
        </xsl:if>
      </BreakCalcAgentA>
      <BreakExpiryTime>
        <xsl:if test="$productType='IRS' or $productType='Swaption' or $productType='OIS'">
          <xsl:if test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision/optionalEarlyTermination">
            <xsl:call-template name="formatTime">
              <xsl:with-param name="time" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision/optionalEarlyTermination//expirationTime/hourMinuteTime)"/>
            </xsl:call-template>
          </xsl:if>
        </xsl:if>
        <xsl:if test="$productType='CapFloor'">
          <xsl:if test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision/optionalEarlyTermination">
            <xsl:call-template name="formatTime">
              <xsl:with-param name="time" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision/optionalEarlyTermination//expirationTime/hourMinuteTime)"/>
            </xsl:call-template>
          </xsl:if>
        </xsl:if>
      </BreakExpiryTime>
      <BreakCashSettleCcy/>
      <BreakLocation>
        <xsl:if test="$productType='IRS' or $productType='Swaption' or $productType='OIS'">
          <xsl:choose>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision/optionalEarlyTermination">
              <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision/optionalEarlyTermination//earliestExerciseTime/businessCenter"/>
            </xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision/mandatoryEarlyTermination">
              <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision/mandatoryEarlyTermination/cashSettlement/cashSettlementValuationTime/businessCenter"/>
            </xsl:when>
          </xsl:choose>
        </xsl:if>
        <xsl:if test="$productType='CapFloor'">
          <xsl:choose>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision/optionalEarlyTermination">
              <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision/optionalEarlyTermination//earliestExerciseTime/businessCenter"/>
            </xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision/mandatoryEarlyTermination">
              <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision/mandatoryEarlyTermination/cashSettlement/cashSettlementValuationTime/businessCenter"/>
            </xsl:when>
          </xsl:choose>
        </xsl:if>
      </BreakLocation>
      <BreakHolidayCentre>
        <xsl:if test="$productType='IRS' or $productType='Swaption' or $productType='OIS'">
          <xsl:choose>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision/optionalEarlyTermination">
              <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision/optionalEarlyTermination/europeanExercise/expirationDate/relativeDate/businessCenters"/>
              <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision/optionalEarlyTermination/bermudaExercise/bermudaExerciseDates/relativeDates/businessCenters"/>
              <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision/optionalEarlyTermination/americanExercise/expirationDate/relativeDate/businessCenters"/>
            </xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision/mandatoryEarlyTermination">
              <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision/mandatoryEarlyTermination/cashSettlement/cashSettlementValuationDate/businessCenters"/>
            </xsl:when>
          </xsl:choose>
        </xsl:if>
        <xsl:if test="$productType='CapFloor'">
          <xsl:choose>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision/optionalEarlyTermination">
              <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision/optionalEarlyTermination/europeanExercise/expirationDate/relativeDate/businessCenters"/>
              <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision/optionalEarlyTermination/bermudaExercise/bermudaExerciseDates/relativeDates/businessCenters"/>
              <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision/optionalEarlyTermination/americanExercise/expirationDate/relativeDate/businessCenters"/>
            </xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision/mandatoryEarlyTermination">
              <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision/mandatoryEarlyTermination/cashSettlement/cashSettlementValuationDate/businessCenters"/>
            </xsl:when>
          </xsl:choose>
        </xsl:if>
      </BreakHolidayCentre>
      <BreakSettlement>
        <xsl:if test="$productType='IRS' or $productType='Swaption' or $productType='OIS'">
          <xsl:if test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision//cashSettlement">
            <xsl:choose>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision//cashSettlement/cashPriceMethod">Cash Price</xsl:when>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision//cashSettlement/cashPriceAlternateMethod">Cash Price - Alternate Method</xsl:when>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision//cashSettlement/parYieldCurveAdjustedMethod">Par Yield Curve - Adjusted</xsl:when>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision//cashSettlement/zeroCouponYieldAdjustedMethod">Zero Coupon Yield - Adjusted</xsl:when>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision//cashSettlement/parYieldCurveUnadjustedMethod">Par Yield Curve - Unadjusted</xsl:when>
            </xsl:choose>
          </xsl:if>
        </xsl:if>
        <xsl:if test="$productType='CapFloor'">
          <xsl:if test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision//cashSettlement">
            <xsl:choose>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision//cashSettlement/cashPriceMethod">Cash Price</xsl:when>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision//cashSettlement/cashPriceAlternateMethod">Cash Price - Alternate Method</xsl:when>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision//cashSettlement/parYieldCurveAdjustedMethod">Par Yield Curve - Adjusted</xsl:when>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision//cashSettlement/zeroCouponYieldAdjustedMethod">Zero Coupon Yield - Adjusted</xsl:when>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision//cashSettlement/parYieldCurveUnadjustedMethod">Par Yield Curve - Unadjusted</xsl:when>
            </xsl:choose>
          </xsl:if>
        </xsl:if>
      </BreakSettlement>
      <BreakValuationDate>
        <xsl:if test="$productType='IRS' or $productType='Swaption' or $productType='OIS'">
          <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision//cashSettlementValuationDate/periodMultiplier"/>
        </xsl:if>
        <xsl:if test="$productType='CapFloor'">
          <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision//cashSettlementValuationDate/periodMultiplier"/>
        </xsl:if>
      </BreakValuationDate>
      <BreakValuationTime>
        <xsl:if test="$productType='IRS' or $productType='Swaption' or $productType='OIS'">
          <xsl:if test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision//cashSettlement">
            <xsl:call-template name="formatTime">
              <xsl:with-param name="time" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision//cashSettlement/cashSettlementValuationTime/hourMinuteTime)"/>
            </xsl:call-template>
          </xsl:if>
        </xsl:if>
        <xsl:if test="$productType='CapFloor'">
          <xsl:if test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision//cashSettlement">
            <xsl:call-template name="formatTime">
              <xsl:with-param name="time" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision//cashSettlement/cashSettlementValuationTime/hourMinuteTime)"/>
            </xsl:call-template>
          </xsl:if>
        </xsl:if>
      </BreakValuationTime>
      <BreakSource>
        <xsl:if test="$productType='IRS' or $productType='Swaption' or $productType='OIS'">
          <xsl:if test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision//cashSettlement">
            <xsl:choose>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision//cashSettlement//settlementRateSource/informationSource/rateSourcePage">
                <xsl:variable name="pageString" select="' Page '"/>
                <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision//cashSettlement//settlementRateSource/informationSource/rateSource"/>
                <xsl:value-of select="$pageString"/>
                <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision//cashSettlement//settlementRateSource/informationSource/rateSourcePage"/>
              </xsl:when>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision//cashSettlement//settlementRateSource/informationSource/rateSource[.='ISDA']">ISDA Source</xsl:when>
              <xsl:otherwise>Reference Banks</xsl:otherwise>
            </xsl:choose>
          </xsl:if>
        </xsl:if>
        <xsl:if test="$productType='CapFloor'">
          <xsl:if test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision//cashSettlement">
            <xsl:choose>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision//cashSettlement//settlementRateSource/informationSource/rateSourcePage">
                <xsl:variable name="pageString" select="' Page '"/>
                <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision//cashSettlement//settlementRateSource/informationSource/rateSource"/>
                <xsl:value-of select="$pageString"/>
                <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision//cashSettlement//settlementRateSource/informationSource/rateSourcePage"/>
              </xsl:when>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision//cashSettlement//settlementRateSource/informationSource/rateSource[.='ISDA']">ISDA Source</xsl:when>
              <xsl:otherwise>Reference Banks</xsl:otherwise>
            </xsl:choose>
          </xsl:if>
        </xsl:if>
      </BreakSource>
      <BreakReferenceBanks>
        <xsl:if test="$productType='IRS' or $productType='Swaption' or $productType='OIS'">
          <xsl:choose>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision//cashSettlementReferenceBanks">
              <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision//cashSettlementReferenceBanks"/>
            </xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision">Agreed on exercise</xsl:when>
            <xsl:otherwise/>
          </xsl:choose>
        </xsl:if>
        <xsl:if test="$productType='CapFloor'">
          <xsl:choose>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision//cashSettlementReferenceBanks">
              <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision//cashSettlementReferenceBanks"/>
            </xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision">Agreed on exercise</xsl:when>
            <xsl:otherwise/>
          </xsl:choose>
        </xsl:if>
      </BreakReferenceBanks>
      <BreakQuotation>
        <xsl:if test="$productType='IRS' or $productType='Swaption' or $productType='OIS'">
          <xsl:if test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision//cashSettlement//quotationRateType">
            <xsl:choose>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision//cashSettlement//quotationRateType[.='Mid']">Mid</xsl:when>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision//cashSettlement//quotationRateType[.='Bid']">Bid</xsl:when>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision//cashSettlement//quotationRateType[.='Ask']">Ask</xsl:when>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/earlyTerminationProvision//cashSettlement//quotationRateType[.='ExercisingPartyPays']">Exercising Party Pays</xsl:when>
            </xsl:choose>
          </xsl:if>
        </xsl:if>
        <xsl:if test="$productType='CapFloor'">
          <xsl:if test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision//cashSettlement//quotationRateType">
            <xsl:choose>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision//cashSettlement//quotationRateType[.='Mid']">Mid</xsl:when>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision//cashSettlement//quotationRateType[.='Bid']">Bid</xsl:when>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision//cashSettlement//quotationRateType[.='Ask']">Ask</xsl:when>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/earlyTerminationProvision//cashSettlement//quotationRateType[.='ExercisingPartyPays']">Exercising Party Pays</xsl:when>
            </xsl:choose>
          </xsl:if>
        </xsl:if>
      </BreakQuotation>
      <ExchangeUnderlying>
        <xsl:if test="$productType='IRS'">
          <xsl:choose>
            <xsl:when test="/SWDML/swShortFormTrade/swIrsParameters/swAssociatedBonds">true</xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swAssociatedBonds">true</xsl:when>
            <xsl:otherwise>false</xsl:otherwise>
          </xsl:choose>
        </xsl:if>
      </ExchangeUnderlying>
      <SwapSpread>
        <xsl:if test="$productType='IRS'">
          <xsl:choose>
            <xsl:when test="/SWDML/swShortFormTrade/swIrsParameters/swAssociatedBonds/swNegotiatedSpreadRate">
              <xsl:value-of select="/SWDML/swShortFormTrade/swIrsParameters/swAssociatedBonds/swNegotiatedSpreadRate"/>
            </xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swAssociatedBonds/swNegotiatedSpreadRate">
              <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swAssociatedBonds/swNegotiatedSpreadRate"/>
            </xsl:when>
          </xsl:choose>
        </xsl:if>
      </SwapSpread>
      <BondId1>
        <xsl:value-of select="/SWDML/swShortFormTrade/swIrsParameters/swAssociatedBonds/swBondDetails[position()=1]/swBondId"/>
        <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swAssociatedBonds/swBondDetails[position()=1]/swBondId"/>
      </BondId1>
      <BondName1>
        <xsl:value-of select="/SWDML/swShortFormTrade/swIrsParameters/swAssociatedBonds/swBondDetails[position()=1]/swBondName"/>
        <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swAssociatedBonds/swBondDetails[position()=1]/swBondName"/>
      </BondName1>
      <BondAmount1>
        <xsl:value-of select="/SWDML/swShortFormTrade/swIrsParameters/swAssociatedBonds/swBondDetails[position()=1]/swBondFaceAmount"/>
        <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swAssociatedBonds/swBondDetails[position()=1]/swBondFaceAmount"/>
      </BondAmount1>
      <BondPrice1>
        <xsl:value-of select="/SWDML/swShortFormTrade/swIrsParameters/swAssociatedBonds/swBondDetails[position()=1]/swBondPrice"/>
        <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swAssociatedBonds/swBondDetails[position()=1]/swBondPrice"/>
      </BondPrice1>
      <BondId2>
        <xsl:value-of select="/SWDML/swShortFormTrade/swIrsParameters/swAssociatedBonds/swBondDetails[position()=2]/swBondId"/>
        <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swAssociatedBonds/swBondDetails[position()=2]/swBondId"/>
      </BondId2>
      <BondName2>
        <xsl:value-of select="/SWDML/swShortFormTrade/swIrsParameters/swAssociatedBonds/swBondDetails[position()=2]/swBondName"/>
        <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swAssociatedBonds/swBondDetails[position()=2]/swBondName"/>
      </BondName2>
      <BondAmount2>
        <xsl:value-of select="/SWDML/swShortFormTrade/swIrsParameters/swAssociatedBonds/swBondDetails[position()=2]/swBondFaceAmount"/>
        <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swAssociatedBonds/swBondDetails[position()=2]/swBondFaceAmount"/>
      </BondAmount2>
      <BondPrice2>
        <xsl:value-of select="/SWDML/swShortFormTrade/swIrsParameters/swAssociatedBonds/swBondDetails[position()=2]/swBondPrice"/>
        <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swAssociatedBonds/swBondDetails[position()=2]/swBondPrice"/>
      </BondPrice2>
      <StubAt>
        <xsl:if test="$productType='IRS' or $productType='OIS' or $productType='Swaption' or $productType='CapFloor'">
          <xsl:choose>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swStub[1]/swStubPosition">
              <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swStub[1]/swStubPosition"/>
            </xsl:when>
            <xsl:when test="/SWDML/swShortFormTrade//swStubPosition">
              <xsl:value-of select="/SWDML/swShortFormTrade//swStubPosition"/>
            </xsl:when>
            <xsl:otherwise>Start</xsl:otherwise>
          </xsl:choose>
        </xsl:if>
      </StubAt>
      <FixedStub>
        <xsl:choose>
          <xsl:when test="/SWDML/swShortFormTrade//swFixedStubLength and (($productType='IRS') or ($productType='Swaption'))">
            <xsl:value-of select="/SWDML/swShortFormTrade//swFixedStubLength"/>
          </xsl:when>
          <xsl:when test="$productType='IRS' or $productType='OIS' or $productType='Swaption'">
            <xsl:choose>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swStub[1]/swStubLength[@href=concat('#',$fixedLegId)]">
                <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swStub[1]/swStubLength[@href=concat('#',$fixedLegId)]"/>
              </xsl:when>
              <xsl:otherwise>Short</xsl:otherwise>
            </xsl:choose>
          </xsl:when>
        </xsl:choose>
      </FixedStub>
      <FloatStub>
        <xsl:choose>
          <xsl:when test="/SWDML/swShortFormTrade//swFloatStubLength and (($productType='IRS') or ($productType='Swaption'))">
            <xsl:value-of select="/SWDML/swShortFormTrade//swFloatStubLength"/>
          </xsl:when>
          <xsl:when test="$productType='IRS' or $productType='OIS' or $productType='Swaption'">
            <xsl:choose>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swStub[1]/swStubLength[@href=concat('#',$floatingLegId)]">
                <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swStub[1]/swStubLength[@href=concat('#',$floatingLegId)]"/>
              </xsl:when>
              <xsl:otherwise>Short</xsl:otherwise>
            </xsl:choose>
          </xsl:when>
          <xsl:when test="$productType='CapFloor'">
            <xsl:choose>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swStub/swStubLength">
                <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swStub/swStubLength"/>
              </xsl:when>
              <xsl:otherwise>Short</xsl:otherwise>
            </xsl:choose>
          </xsl:when>
        </xsl:choose>
      </FloatStub>
      <FloatStub_2/>
	  <FrontAndBackStubs>
		<xsl:if test="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swStub[2]">true</xsl:if>
	  </FrontAndBackStubs>
	  <FixedBackStub>
		<xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swStub[2]/swStubLength[@href=concat('#',$fixedLegId)]"/>
	  </FixedBackStub>
	  <FloatBackStub>
		<xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swStub[2]/swStubLength[@href=concat('#',$floatingLegId)]"/>
	  </FloatBackStub>
	  <BackStubIndexTenor1>
		<xsl:if test="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swStub[2]">
			<xsl:value-of select="/SWDML/swLongFormTrade//swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/finalStub/floatingRate[1]/indexTenor/periodMultiplier"/>
			<xsl:value-of select="/SWDML/swLongFormTrade//swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/finalStub/floatingRate[1]/indexTenor/period"/>
		</xsl:if>
	  </BackStubIndexTenor1>
	  <BackStubIndexTenor2>
		<xsl:if test="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swStub[2]">
			<xsl:value-of select="/SWDML/swLongFormTrade//swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/finalStub/floatingRate[2]/indexTenor/periodMultiplier"/>
			<xsl:value-of select="/SWDML/swLongFormTrade//swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/finalStub/floatingRate[2]/indexTenor/period"/>
		</xsl:if>
	  </BackStubIndexTenor2>
	  <BackStubLinearInterpolation>
		<xsl:if test="$productType='IRS' and /SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/initialStub and /SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/finalStub and /SWDML/swLongFormTrade//swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/finalStub/floatingRate[1]">
				<xsl:value-of select="string(boolean(/SWDML/swLongFormTrade//swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/finalStub/floatingRate[2]))"/>
		</xsl:if>
	  </BackStubLinearInterpolation>
	  <BackStubInitialInterpIndex>
		<xsl:if test="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swStub[2] and /SWDML/swLongFormTrade//swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/finalStub/floatingRate[2] and (/SWDML/swLongFormTrade//swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/finalStub/floatingRate[1]/floatingRateIndex!=/SWDML/swLongFormTrade//swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/finalStub/floatingRate[2]/floatingRateIndex)">
			<xsl:value-of select="/SWDML/swLongFormTrade//swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/stubCalculationPeriodAmount/finalStub/floatingRate[1]/floatingRateIndex"/>
		</xsl:if>
	  </BackStubInitialInterpIndex>
	  <FirstFixedRegPdStartDate>
		<xsl:if test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$fixedLeg]/calculationPeriodDates/firstRegularPeriodStartDate">
			<xsl:call-template name="formatDate">
				<xsl:with-param name="date" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$fixedLeg]/calculationPeriodDates/firstRegularPeriodStartDate)"/>
			</xsl:call-template>
		</xsl:if>
	  </FirstFixedRegPdStartDate>
	  <FirstFloatRegPdStartDate>
		<xsl:if test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/firstRegularPeriodStartDate">
			<xsl:call-template name="formatDate">
				<xsl:with-param name="date" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/firstRegularPeriodStartDate)"/>
			</xsl:call-template>
		</xsl:if>
	  </FirstFloatRegPdStartDate>
	  <LastFixedRegPdEndDate>
		<xsl:if test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$fixedLeg]/calculationPeriodDates/lastRegularPeriodEndDate">
			<xsl:call-template name="formatDate">
				<xsl:with-param name="date" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$fixedLeg]/calculationPeriodDates/lastRegularPeriodEndDate)"/>
			</xsl:call-template>
		</xsl:if>
	  </LastFixedRegPdEndDate>
	  <LastFloatRegPdEndDate>
		<xsl:if test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/lastRegularPeriodEndDate">
			<xsl:call-template name="formatDate">
				<xsl:with-param name="date" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodDates/lastRegularPeriodEndDate)"/>
			</xsl:call-template>
		</xsl:if>
	  </LastFloatRegPdEndDate>
      <MasterAgreement>
        <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swTradeHeader/swMasterAgreementType"/>
      </MasterAgreement>
      <ManualConfirm>
        <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swTradeHeader/swManualConfirmationRequired"/>
      </ManualConfirm>
      <NovationExecution>
        <xsl:value-of select="/SWDML/swLongFormTrade//swStructuredTradeDetails/swExtendedTradeDetails/swTradeHeader/swNovationExecution"/>
      </NovationExecution>
      <ExclFromClearing>
        <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swTradeHeader/swClearingNotRequired"/>
      </ExclFromClearing>
      <!-- reverse true/false is intentional -->
      <NonStdSettlInst>
        <xsl:choose>
          <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swTradeHeader/swStandardSettlementInstructions[.='true']">false</xsl:when>
          <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swTradeHeader/swStandardSettlementInstructions[.='false']">true</xsl:when>
        </xsl:choose>
      </NonStdSettlInst>
      <Normalised>
        <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swTradeHeader/swNormalised"/>
      </Normalised>
      <DataMigrationId>
        <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swTradeHeader/swDataMigrationId"/>
      </DataMigrationId>
      <NormalisedStubLength>
        <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swTradeHeader/swNormalised/@stubLength"/>
      </NormalisedStubLength>
      <ClientClearing>
        <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swTradeHeader/swClientClearing"/>
      </ClientClearing>
      <AutoSendForClearing>
        <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swTradeHeader/swAutoSendForClearing"/>
      </AutoSendForClearing>
      <!-- CB SSD Reporting-->
      <CBClearedTimestamp>
        <xsl:value-of select="/SWDML/swLongFormTrade//swStructuredTradeDetails/swExtendedTradeDetails/swTradeHeader/swCBClearedTimestamp"/>
      </CBClearedTimestamp>
      <CBTradeType>
        <xsl:value-of select="/SWDML/swLongFormTrade//swStructuredTradeDetails/swExtendedTradeDetails/swTradeHeader/swCBTradeType"/>
      </CBTradeType>
			<!-- mandatory clearing -->
			<JFSAMandatoryClearingIndicator>
					<xsl:value-of select="/SWDML/swLongFormTrade//swStructuredTradeDetails/swExtendedTradeDetails/swTradeHeader/swMandatoryClearing[swJurisdiction='JFSA']/swMandatoryClearingIndicator"/>
			</JFSAMandatoryClearingIndicator>
			<CFTCMandatoryClearingIndicator>
				<xsl:choose>
					<xsl:when test="/SWDML/swLongFormTrade//swStructuredTradeDetails/swExtendedTradeDetails/swTradeHeader/swMandatoryClearing[swJurisdiction='DoddFrank']/swMandatoryClearingIndicator">
						<xsl:value-of select="/SWDML/swLongFormTrade//swStructuredTradeDetails/swExtendedTradeDetails/swTradeHeader/swMandatoryClearing[swJurisdiction='DoddFrank']/swMandatoryClearingIndicator"/>
					</xsl:when>
					<xsl:when test="/SWDML/swTradeEventReportingDetails/swReportingRegimeInformation[swJurisdiction/text()='DoddFrank']/swMandatoryClearingIndicator">
						<xsl:value-of select="/SWDML/swTradeEventReportingDetails/swReportingRegimeInformation[swJurisdiction/text()='DoddFrank']/swMandatoryClearingIndicator"/>
					</xsl:when>
				</xsl:choose>
			</CFTCMandatoryClearingIndicator>
			<CFTCClearingExemptIndicator1PartyId>
				<xsl:value-of select="/SWDML/swLongFormTrade//swStructuredTradeDetails/FpML/trade/party[@id=substring-after(/SWDML/swLongFormTrade//swStructuredTradeDetails/swExtendedTradeDetails/swTradeHeader/swMandatoryClearing[swJurisdiction='DoddFrank']/swPartyExemption[1]/swPartyReference/@href,'#')]/partyId"/>
			</CFTCClearingExemptIndicator1PartyId>
			<CFTCClearingExemptIndicator1Value>
				<xsl:value-of select="/SWDML/swLongFormTrade//swStructuredTradeDetails/swExtendedTradeDetails/swTradeHeader/swMandatoryClearing[swJurisdiction='DoddFrank']/swPartyExemption[1]/swExemption"/>
			</CFTCClearingExemptIndicator1Value>
			<CFTCClearingExemptIndicator2PartyId>
				<xsl:value-of select="/SWDML/swLongFormTrade//swStructuredTradeDetails/FpML/trade/party[@id=substring-after(/SWDML/swLongFormTrade//swStructuredTradeDetails/swExtendedTradeDetails/swTradeHeader/swMandatoryClearing[swJurisdiction='DoddFrank']/swPartyExemption[2]/swPartyReference/@href,'#')]/partyId"/>
			</CFTCClearingExemptIndicator2PartyId>
			<CFTCClearingExemptIndicator2Value>
				<xsl:value-of select="/SWDML/swLongFormTrade//swStructuredTradeDetails/swExtendedTradeDetails/swTradeHeader/swMandatoryClearing[swJurisdiction='DoddFrank']/swPartyExemption[2]/swExemption"/>
			</CFTCClearingExemptIndicator2Value>
			<CFTCInterAffiliateExemption>
				<xsl:value-of select="/SWDML/swLongFormTrade//swStructuredTradeDetails/swExtendedTradeDetails/swTradeHeader/swMandatoryClearing[swJurisdiction='DoddFrank']/swInterAffiliateExemption"/>
			</CFTCInterAffiliateExemption>
			<NewNovatedCFTCMandatoryClearingIndicator>
					<xsl:value-of select="/SWDML/swLongFormTrade/novation/swMandatoryClearingNewNovatedTrade[swJurisdiction='DoddFrank']/swMandatoryClearingIndicator"/>
			</NewNovatedCFTCMandatoryClearingIndicator>
			<NewNovatedCFTCClearingExemptIndicator1PartyId>
				<xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/party[@id=substring-after(/SWDML/swLongFormTrade/novation/swMandatoryClearingNewNovatedTrade[swJurisdiction='DoddFrank']/swPartyExemption[1]/swPartyReference/@href,'#')]/partyId"/>
			</NewNovatedCFTCClearingExemptIndicator1PartyId>
			<NewNovatedCFTCClearingExemptIndicator1Value>
				<xsl:value-of select="/SWDML/swLongFormTrade/novation/swMandatoryClearingNewNovatedTrade[swJurisdiction='DoddFrank']/swPartyExemption[1]/swExemption"/>
			</NewNovatedCFTCClearingExemptIndicator1Value>
			<NewNovatedCFTCClearingExemptIndicator2PartyId>
				<xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/party[@id=substring-after(/SWDML/swLongFormTrade/novation/swMandatoryClearingNewNovatedTrade[swJurisdiction='DoddFrank']/swPartyExemption[2]/swPartyReference/@href,'#')]/partyId"/>
			</NewNovatedCFTCClearingExemptIndicator2PartyId>
			<NewNovatedCFTCClearingExemptIndicator2Value>
				<xsl:value-of select="/SWDML/swLongFormTrade/novation/swMandatoryClearingNewNovatedTrade[swJurisdiction='DoddFrank']/swPartyExemption[2]/swExemption"/>
			</NewNovatedCFTCClearingExemptIndicator2Value>
			<NewNovatedCFTCInterAffiliateExemption>
				<xsl:value-of select="/SWDML/swLongFormTrade/novation/swMandatoryClearingNewNovatedTrade[swJurisdiction='DoddFrank']/swInterAffiliateExemption"/>
			</NewNovatedCFTCInterAffiliateExemption>
			<PBEBTradeCFTCMandatoryClearingIndicator>
					<xsl:value-of select="/SWDML/swLongFormTrade/swGiveUp/swInterDealerTransaction/swMandatoryClearing[swJurisdiction='DoddFrank']/swMandatoryClearingIndicator"/>
			</PBEBTradeCFTCMandatoryClearingIndicator>
            <PBEBTradeJFSAMandatoryClearingIndicator>
                    <xsl:value-of select="/SWDML/swLongFormTrade/swGiveUp/swInterDealerTransaction/swMandatoryClearing[swJurisdiction='JFSA']/swMandatoryClearingIndicator"/>
            </PBEBTradeJFSAMandatoryClearingIndicator>
			<PBEBTradeCFTCClearingExemptIndicator1PartyId>
				<xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/party[@id=substring-after(/SWDML/swLongFormTrade/swGiveUp/swInterDealerTransaction/swMandatoryClearing[swJurisdiction='DoddFrank']/swPartyExemption[1]/swPartyReference/@href,'#')]/partyId"/>
			</PBEBTradeCFTCClearingExemptIndicator1PartyId>
			<PBEBTradeCFTCClearingExemptIndicator1Value>
				<xsl:value-of select="/SWDML/swLongFormTrade/swGiveUp/swInterDealerTransaction/swMandatoryClearing[swJurisdiction='DoddFrank']/swPartyExemption[1]/swExemption"/>
			</PBEBTradeCFTCClearingExemptIndicator1Value>
			<PBEBTradeCFTCClearingExemptIndicator2PartyId>
				<xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/party[@id=substring-after(/SWDML/swLongFormTrade/swGiveUp/swInterDealerTransaction/swMandatoryClearing[swJurisdiction='DoddFrank']/swPartyExemption[2]/swPartyReference/@href,'#')]/partyId"/>
			</PBEBTradeCFTCClearingExemptIndicator2PartyId>
			<PBEBTradeCFTCClearingExemptIndicator2Value>
				<xsl:value-of select="/SWDML/swLongFormTrade/swGiveUp/swInterDealerTransaction/swMandatoryClearing[swJurisdiction='DoddFrank']/swPartyExemption[2]/swExemption"/>
			</PBEBTradeCFTCClearingExemptIndicator2Value>
			<PBEBTradeCFTCInterAffiliateExemption>
				<xsl:value-of select="/SWDML/swLongFormTrade/swGiveUp/swInterDealerTransaction/swMandatoryClearing[swJurisdiction='DoddFrank']/swInterAffiliateExemption"/>
			</PBEBTradeCFTCInterAffiliateExemption>
			<PBClientTradeCFTCMandatoryClearingIndicator>
					<xsl:value-of select="/SWDML/swLongFormTrade/swGiveUp/swCustomerTransaction/swMandatoryClearing[swJurisdiction='DoddFrank']/swMandatoryClearingIndicator"/>
			</PBClientTradeCFTCMandatoryClearingIndicator>
            <PBClientTradeJFSAMandatoryClearingIndicator>
                    <xsl:value-of select="/SWDML/swLongFormTrade/swGiveUp/swCustomerTransaction/swMandatoryClearing[swJurisdiction='JFSA']/swMandatoryClearingIndicator"/>
            </PBClientTradeJFSAMandatoryClearingIndicator>
			<PBClientTradeCFTCClearingExemptIndicator1PartyId>
				<xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/party[@id=substring-after(/SWDML/swLongFormTrade/swGiveUp/swCustomerTransaction/swMandatoryClearing[swJurisdiction='DoddFrank']/swPartyExemption[1]/swPartyReference/@href,'#')]/partyId"/>
			</PBClientTradeCFTCClearingExemptIndicator1PartyId>
			<PBClientTradeCFTCClearingExemptIndicator1Value>
				<xsl:value-of select="/SWDML/swLongFormTrade/swGiveUp/swCustomerTransaction/swMandatoryClearing[swJurisdiction='DoddFrank']/swPartyExemption[1]/swExemption"/>
			</PBClientTradeCFTCClearingExemptIndicator1Value>
			<PBClientTradeCFTCClearingExemptIndicator2PartyId>
				<xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/party[@id=substring-after(/SWDML/swLongFormTrade/swGiveUp/swCustomerTransaction/swMandatoryClearing[swJurisdiction='DoddFrank']/swPartyExemption[2]/swPartyReference/@href,'#')]/partyId"/>
			</PBClientTradeCFTCClearingExemptIndicator2PartyId>
			<PBClientTradeCFTCClearingExemptIndicator2Value>
				<xsl:value-of select="/SWDML/swLongFormTrade/swGiveUp/swCustomerTransaction/swMandatoryClearing[swJurisdiction='DoddFrank']/swPartyExemption[2]/swExemption"/>
			</PBClientTradeCFTCClearingExemptIndicator2Value>
			<PBClientTradeCFTCInterAffiliateExemption>
				<xsl:value-of select="/SWDML/swLongFormTrade/swGiveUp/swCustomerTransaction/swMandatoryClearing[swJurisdiction='DoddFrank']/swInterAffiliateExemption"/>
			</PBClientTradeCFTCInterAffiliateExemption>
			<!-- mandatory clearing -->
      <ClearingHouseId>
		<xsl:value-of select="/SWDML/swShortFormTrade/swClearingHouse/partyId"/>
        <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swTradeHeader/swClearingHouse/partyId"/>
      </ClearingHouseId>
      <ClearingBrokerId>
        <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swTradeHeader/swClearingBroker/partyId"/>
      </ClearingBrokerId>
	  <BackLoadingFlag>
		<xsl:choose>
			<xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swTradeHeader/swBackLoadingFlag">
				<xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swTradeHeader/swBackLoadingFlag"/>
			</xsl:when>			
			<xsl:when test="/SWDML/swShortFormTrade/swBackLoadingFlag">
				<xsl:value-of select="/SWDML/swShortFormTrade/swBackLoadingFlag"/>
			</xsl:when>
			<xsl:otherwise>false</xsl:otherwise>
		</xsl:choose>
	  </BackLoadingFlag>
      <!-- Novation changes - Novation flag, Novation specific fields and Novation Fee (as an AddPay) -->
      <Novation>
        <xsl:value-of select="string(boolean(/SWDML/swLongFormTrade/novation))"/>
      </Novation>
      <xsl:variable name="tradeNotional">
        <xsl:choose>
          <xsl:when test="$productType='IRS' or $productType='OIS' or $productType='Swaption'">
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodAmount/calculation/notionalSchedule/notionalStepSchedule/initialValue"/>
          </xsl:when>
          <xsl:when test="$productType='FRA'">
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/fra/notional/amount"/>
          </xsl:when>
          <xsl:when test="$productType='CapFloor'">
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodAmount/calculation/notionalSchedule/notionalStepSchedule/initialValue"/>
          </xsl:when>
        </xsl:choose>
      </xsl:variable>
      <xsl:variable name="novatedAmount">
        <xsl:choose>
          <xsl:when test="/SWDML/swLongFormTrade/novation/novatedAmount/amount">
            <xsl:value-of select="/SWDML/swLongFormTrade/novation/novatedAmount/amount"/>
          </xsl:when>
          <xsl:otherwise>
            <xsl:value-of select="$tradeNotional"/>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:variable>
      <PartialNovation>
        <xsl:if test="/SWDML/swLongFormTrade//novation/swPartialNovationIndicator">
          <xsl:value-of select="string(boolean(/SWDML/swLongFormTrade/novation/swPartialNovationIndicator = 'true'))"/>
        </xsl:if>
      </PartialNovation>
      <FourWayNovation>
        <xsl:choose>
          <xsl:when test="/SWDML/swLongFormTrade/novation">
            <xsl:value-of select="string(boolean(/SWDML/swLongFormTrade/novation/otherRemainingParty))"/>
          </xsl:when>
          <xsl:otherwise/>
        </xsl:choose>
      </FourWayNovation>
      <NovationTradeDate>
        <xsl:choose>
          <xsl:when test="/SWDML/swLongFormTrade/novation">
            <xsl:call-template name="formatDate">
              <xsl:with-param name="date" select="string(/SWDML/swLongFormTrade/novation/novationTradeDate)"/>
            </xsl:call-template>
          </xsl:when>
          <xsl:otherwise/>
        </xsl:choose>
      </NovationTradeDate>
      <NovationDate>
        <xsl:choose>
          <xsl:when test="/SWDML/swLongFormTrade/novation">
            <xsl:call-template name="formatDate">
              <xsl:with-param name="date" select="string(/SWDML/swLongFormTrade/novation/novationDate)"/>
            </xsl:call-template>
          </xsl:when>
          <xsl:otherwise/>
        </xsl:choose>
      </NovationDate>
      <NovatedAmount>
        <xsl:value-of select="$novatedAmount"/>
      </NovatedAmount>
      <NovatedAmount_2>
        <xsl:if test="$productType = 'IRS' and /SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$fixedLeg]/calculationPeriodAmount/knownAmountSchedule">
          <xsl:value-of select="/SWDML/swLongFormTrade/novation/swNovatedAmount/amount"/>
        </xsl:if>
      </NovatedAmount_2>
      <NovatedCurrency/>
      <NovatedCurrency_2/>
      <NovatedFV>
        <xsl:if test="/SWDML/swLongFormTrade/novation and $productType='IRS' and $currency='BRL'">
          <xsl:value-of select="/SWDML/swLongFormTrade/novation/swNovatedFV/amount"/>
        </xsl:if>
      </NovatedFV>
      <FullFirstCalculationPeriod>
        <xsl:value-of select="/SWDML/swLongFormTrade/novation/fullFirstCalculationPeriod"/>
      </FullFirstCalculationPeriod>
      <NonReliance>
        <xsl:if test="/SWDML/swLongFormTrade/novation">
          <xsl:value-of select="string(boolean(/SWDML/swLongFormTrade/novation/nonReliance))"/>
        </xsl:if>
      </NonReliance>
      <PreserveEarlyTerminationProvision>
        <xsl:if test="/SWDML/swLongFormTrade/novation">
          <xsl:value-of select="string(boolean(/SWDML/swLongFormTrade/novation/swPreserveEarlyTerminationProvision = 'true'))"/>
        </xsl:if>
      </PreserveEarlyTerminationProvision>
      <CopyPremiumToNewTrade>
        <xsl:if test="/SWDML/swLongFormTrade/novation and $productType='Swaption'">
          <xsl:choose>
            <xsl:when test="/SWDML/swLongFormTrade/novation/swCopyPremiumToNewTrade = 'true'">true</xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade/novation/swCopyPremiumToNewTrade = 'false'">false</xsl:when>
            <xsl:otherwise/>
          </xsl:choose>
        </xsl:if>
      </CopyPremiumToNewTrade>
      <IntendedClearingHouse>
				<xsl:if test="$productType='IRS' or $productType='Single Currency Basis Swap' or $productType='FRA' or $productType='OIS' or $productType='CDS Index' or $productType='CDS Matrix'">
				    <xsl:choose>
				        <xsl:when test="/SWDML/swLongFormTrade/novation">
				            <xsl:value-of select="/SWDML/swLongFormTrade/novation/swBilateralClearingHouse/partyId"/>
                </xsl:when>
				    		<xsl:otherwise>
        				    <xsl:value-of select="/SWDML/swShortFormTrade/swClearingHouse/partyId"/>
				            <xsl:value-of select="/SWDML/swLongFormTrade//swStructuredTradeDetails/swExtendedTradeDetails/swTradeHeader/swClearingHouse/partyId"/>
				    		</xsl:otherwise>
				    </xsl:choose>
				</xsl:if>
      </IntendedClearingHouse>         
      <!-- End of Novation specific elements -->
      <!-- Additional Payments -->
      <xsl:choose>
        <xsl:when test="/SWDML/swLongFormTrade and $productType='FRA'">
          <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/additionalPayment"/>
        </xsl:when>
        <xsl:when test="/SWDML/swLongFormTrade and ($productType='IRS' or $productType='OIS' or $productType='Swaption'  or $productType='CapFloor' )">
          <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swap/additionalPayment"/>
          <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/additionalPayment"/>
          <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/additionalPayment"/>
        </xsl:when>
      </xsl:choose>
      <!-- Novation Fee <payment> element is the same as the additionalPayment structure, however the paymenType is fixed to "Novation" -->
      <xsl:if test="/SWDML/swLongFormTrade/novation/payment">
        <xsl:apply-templates select="/SWDML/swLongFormTrade/novation/payment"/>
      </xsl:if>
      <!-- Swaption specific elements -->
      <OptionStyle>
        <xsl:if test="$productType='Swaption'">
          <xsl:choose>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/europeanExercise">European</xsl:when>
            <xsl:when test="/SWDML/swShortFormTrade/swSwaptionParameters/swEuropeanExercise">European</xsl:when>
            <xsl:otherwise>!!!</xsl:otherwise>
          </xsl:choose>
        </xsl:if>
      </OptionStyle>
      <OptionType>
        <xsl:choose>
          <xsl:when test="$productType='CapFloor'">
            <xsl:choose>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodAmount/calculation/floatingRateCalculation/capRateSchedule  and /SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodAmount/calculation/floatingRateCalculation/floorRateSchedule">Cap Floor Straddle</xsl:when>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodAmount/calculation/floatingRateCalculation/capRateSchedule">Cap</xsl:when>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodAmount/calculation/floatingRateCalculation/floorRateSchedule">Floor</xsl:when>
            </xsl:choose>
            <xsl:value-of select="/SWDML/swShortFormTrade/swCapFloorParameters/swOptionType"/>
          </xsl:when>
          <xsl:when test="$productType='Swaption'">
            <xsl:variable name="fixedPayer">
              <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$fixedLeg]/payerPartyReference/@href"/>
              <xsl:value-of select="/SWDML/swShortFormTrade/swSwaptionParameters/swFixedAmounts/payerPartyReference/@href"/>
            </xsl:variable>
            <xsl:variable name="floatingPayer">
              <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/payerPartyReference/@href"/>
              <xsl:value-of select="/SWDML/swShortFormTrade/swSwaptionParameters/swFixedAmounts/receiverPartyReference/@href"/>
            </xsl:variable>
            <xsl:variable name="swaptionBuyer">
              <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/buyerPartyReference/@href"/>
              <xsl:value-of select="/SWDML/swShortFormTrade/swSwaptionParameters/buyerPartyReference/@href"/>
            </xsl:variable>
            <xsl:variable name="straddle">
              <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/swaptionStraddle"/>
              <xsl:value-of select="/SWDML/swShortFormTrade/swSwaptionParameters/swaptionStraddle"/>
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
              <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/europeanExercise/expirationDate/adjustableDate/unadjustedDate"/>
              <xsl:value-of select="/SWDML/swShortFormTrade/swSwaptionParameters/swEuropeanExercise/swExpirationDate"/>
            </xsl:with-param>
          </xsl:call-template>
        </xsl:if>
      </OptionExpirationDate>
      <OptionExpirationDateConvention>
        <xsl:if test="$productType='Swaption'">
          <xsl:value-of select="substring(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/europeanExercise/expirationDate/adjustableDate/dateAdjustments/businessDayConvention,1,4)"/>
        </xsl:if>
      </OptionExpirationDateConvention>
      <OptionHolidayCenters>
        <xsl:if test="$productType='Swaption'">
          <xsl:if test="$productType='Swaption'">
            <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/europeanExercise/expirationDate/adjustableDate/dateAdjustments/businessCenters">
              <xsl:sort select="."/>
            </xsl:apply-templates>
          </xsl:if>
        </xsl:if>
      </OptionHolidayCenters>
      <OptionEarliestTime>
        <xsl:if test="$productType='Swaption'">
          <xsl:if test="/SWDML/swLongFormTrade">
            <xsl:call-template name="formatTime">
              <xsl:with-param name="time" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/europeanExercise/earliestExerciseTime/hourMinuteTime)"/>
            </xsl:call-template>
          </xsl:if>
        </xsl:if>
      </OptionEarliestTime>
      <OptionEarliestTimeHolidayCentre/>
      <OptionExpiryTime>
        <xsl:if test="$productType='Swaption'">
          <xsl:if test="/SWDML/swLongFormTrade">
            <xsl:call-template name="formatTime">
              <xsl:with-param name="time" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/europeanExercise/expirationTime/hourMinuteTime)"/>
            </xsl:call-template>
          </xsl:if>
        </xsl:if>
      </OptionExpiryTime>
      <OptionExpiryTimeHolidayCentre/>
      <OptionSpecificExpiryTime/>
      <OptionLocation>
        <xsl:if test="$productType='Swaption'">
          <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/europeanExercise/expirationTime/businessCenter"/>
        </xsl:if>
      </OptionLocation>
      <OptionCalcAgent>
        <xsl:if test="$productType='Swaption'">
          <xsl:if test="/SWDML/swLongFormTrade">
            <xsl:choose>
              <xsl:when test="count(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/calculationAgentPartyReference) = 2">Joint</xsl:when>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/calculationAgentPartyReference/@href = /SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/buyerPartyReference/@href">Buyer</xsl:when>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/calculationAgentPartyReference/@href = /SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/sellerPartyReference/@href">Seller</xsl:when>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/calculationAgent/calculationAgentParty[.='AsSpecifiedInMasterAgreement']">As Specified in Master Agreement</xsl:when>
              <xsl:otherwise>???</xsl:otherwise>
            </xsl:choose>
          </xsl:if>
        </xsl:if>
      </OptionCalcAgent>
      <OptionAutomaticExercise>
        <xsl:if test="$productType='Swaption'">
          <xsl:value-of select="string(boolean(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/exerciseProcedure/automaticExercise))"/>
        </xsl:if>
      </OptionAutomaticExercise>
      <OptionThreshold>
        <xsl:if test="$productType='Swaption'">
          <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/exerciseProcedure/automaticExercise/thresholdRate"/>
        </xsl:if>
      </OptionThreshold>
      <ManualExercise>
        <xsl:if test="$productType='Swaption'">
          <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/exerciseProcedure/manualExercise/fallbackExercise"/>
        </xsl:if>
      </ManualExercise>
      <OptionWrittenExerciseConf>
        <xsl:if test="$productType='Swaption'">
          <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/exerciseProcedure/followUpConfirmation"/>
        </xsl:if>
      </OptionWrittenExerciseConf>
      <PremiumAmount>
        <xsl:choose>
          <xsl:when test="$productType='CapFloor'">
            <xsl:choose>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/additionalPayment[paymentType = 'Premium']">
                <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/additionalPayment[paymentType = 'Premium']/paymentAmount/amount"/>
              </xsl:when>
              <xsl:when test="/SWDML/swShortFormTrade/swCapFloorParameters/swPremium">
                <xsl:value-of select="/SWDML/swShortFormTrade/swCapFloorParameters/swPremium/paymentAmount/amount"/>
              </xsl:when>
              <xsl:otherwise>0</xsl:otherwise>
            </xsl:choose>
          </xsl:when>
          <xsl:when test="$productType='Swaption'">
            <xsl:choose>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/premium">
                <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/premium/paymentAmount/amount"/>
              </xsl:when>
              <xsl:when test="/SWDML/swShortFormTrade/swSwaptionParameters/swPremium">
                <xsl:value-of select="/SWDML/swShortFormTrade/swSwaptionParameters/swPremium/paymentAmount/amount"/>
              </xsl:when>
              <xsl:otherwise>0</xsl:otherwise>
            </xsl:choose>
          </xsl:when>
        </xsl:choose>
      </PremiumAmount>
      <PremiumCurrency>
        <xsl:if test="$productType='Swaption'">
          <xsl:choose>
            <xsl:when test="/SWDML/swShortFormTrade/swSwaptionParameters/swPremium">
              <xsl:value-of select="/SWDML/swShortFormTrade/swSwaptionParameters/swPremium/paymentAmount/currency"/>
            </xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/premium">
              <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/premium/paymentAmount/currency"/>
            </xsl:when>
          </xsl:choose>
        </xsl:if>
      </PremiumCurrency>
      <PremiumPaymentDate>
        <xsl:choose>
          <xsl:when test="$productType='Swaption'">
            <xsl:if test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/premium/paymentDate/unadjustedDate">
              <xsl:call-template name="formatDate">
                <xsl:with-param name="date" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/premium/paymentDate/unadjustedDate)"/>
              </xsl:call-template>
            </xsl:if>
            <xsl:if test="/SWDML/swShortFormTrade//swPremium/swPaymentDate">
              <xsl:call-template name="formatDate">
                <xsl:with-param name="date" select="string(/SWDML/swShortFormTrade//swPremium/swPaymentDate)"/>
              </xsl:call-template>
            </xsl:if>
          </xsl:when>
          <xsl:when test="$productType='CapFloor'">
            <xsl:if test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/additionalPayment[1]">
              <xsl:call-template name="formatDate">
                <xsl:with-param name="date" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/additionalPayment[1]/paymentDate/unadjustedDate)"/>
              </xsl:call-template>
            </xsl:if>
            <xsl:if test="/SWDML/swShortFormTrade//swPremium/swPaymentDate">
              <xsl:call-template name="formatDate">
                <xsl:with-param name="date" select="string(/SWDML/swShortFormTrade//swPremium/swPaymentDate)"/>
              </xsl:call-template>
            </xsl:if>
          </xsl:when>
        </xsl:choose>
      </PremiumPaymentDate>
      <PremiumHolidayCentres>
        <xsl:if test="$productType='Swaption'">
          <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/premium/paymentDate/dateAdjustments/businessCenters">
            <xsl:sort select="."/>
          </xsl:apply-templates>
        </xsl:if>
      </PremiumHolidayCentres>
      <Strike>
        <xsl:choose>
          <xsl:when test="$productType='Swaption'">
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$fixedLeg]/calculationPeriodAmount/calculation/fixedRateSchedule/initialValue"/>
            <xsl:value-of select="/SWDML/swShortFormTrade/swSwaptionParameters/fixedRate"/>
          </xsl:when>
          <xsl:when test="$productType='CapFloor'">
            <xsl:choose>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodAmount/calculation/floatingRateCalculation/capRateSchedule">
                <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodAmount/calculation/floatingRateCalculation/capRateSchedule/initialValue"/>
              </xsl:when>
              <xsl:otherwise>
                <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/capFloor/capFloorStream/calculationPeriodAmount/calculation/floatingRateCalculation/floorRateSchedule/initialValue"/>
              </xsl:otherwise>
            </xsl:choose>
            <xsl:value-of select="/SWDML/swShortFormTrade/swCapFloorParameters/swStrikeRate"/>
          </xsl:when>
        </xsl:choose>
      </Strike>
      <StrikeCurrency/>
      <StrikePercentage/>
      <StrikeDate/>
      <OptionSettlement>
        <xsl:if test="$productType='Swaption'">
          <xsl:choose>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/cashSettlement">Cash</xsl:when>
            <xsl:when test="/SWDML/swShortFormTrade/swSwaptionParameters/swCashSettlement[.='true']">Cash</xsl:when>
            <xsl:otherwise>Physical</xsl:otherwise>
          </xsl:choose>
        </xsl:if>
      </OptionSettlement>
      <OptionCashSettlementValuationTime>
        <xsl:if test="$productType='Swaption'">
          <xsl:if test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/cashSettlement/cashSettlementValuationTime/hourMinuteTime">
            <xsl:call-template name="formatTime">
              <xsl:with-param name="time" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/cashSettlement/cashSettlementValuationTime/hourMinuteTime)"/>
            </xsl:call-template>
          </xsl:if>
        </xsl:if>
      </OptionCashSettlementValuationTime>
      <OptionSpecificValuationTime/>
      <OptionCashSettlementValuationDate>
        <xsl:if test="$productType='Swaption'">
          <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/cashSettlement/cashSettlementValuationDate/periodMultiplier"/>
        </xsl:if>
      </OptionCashSettlementValuationDate>
      <OptionCashSettlementPaymentDate>
        <xsl:if test="$productType='Swaption'">
          <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/cashSettlement/cashSettlementPaymentDate/relativeDate/periodMultiplier"/>
        </xsl:if>
      </OptionCashSettlementPaymentDate>
      <OptionCashSettlementMethod>
        <xsl:if test="$productType='Swaption'">
          <xsl:choose>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/cashSettlement/cashPriceMethod">Cash Price</xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/cashSettlement/cashPriceAlternateMethod">Cash Price - Alternate Method</xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/cashSettlement/parYieldCurveAdjustedMethod ">Par Yield Curve - Adjusted</xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/cashSettlement/zeroCouponYieldAdjustedMethod ">Zero Coupon Yield - Adjusted</xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/cashSettlement/parYieldCurveUnadjustedMethod ">Par Yield Curve - Unadjusted</xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swCollateralizedCashPrice">Collateralized Cash Price</xsl:when>
          </xsl:choose>
        </xsl:if>
      </OptionCashSettlementMethod>
      <OptionCashSettlementQuotationRate>
        <xsl:choose>
          <xsl:when test="$productType='Swaption' and /SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swCollateralizedCashPrice">
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swCollateralizedCashPrice/quotationRateType"/>
          </xsl:when>
          <xsl:when test="$productType='Swaption'">
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/cashSettlement//quotationRateType"/>
          </xsl:when>
        </xsl:choose>
      </OptionCashSettlementQuotationRate>
      <OptionCashSettlementRateSource>
        <xsl:if test="$productType='Swaption'">
          <xsl:choose>
            <xsl:when test="/SWDML/swLongFormTrade//swStructuredTradeDetails/swExtendedTradeDetails/swCollateralizedCashPrice/settlementRateSource/informationSource/rateSourcePage">
              <xsl:variable name="pageString" select="' Page '"/>
              <xsl:value-of select="/SWDML/swLongFormTrade//swStructuredTradeDetails/swExtendedTradeDetails/swCollateralizedCashPrice/settlementRateSource/informationSource/rateSource"/>
              <xsl:value-of select="$pageString"/>
              <xsl:value-of select="/SWDML/swLongFormTrade//swStructuredTradeDetails/swExtendedTradeDetails/swCollateralizedCashPrice/settlementRateSource/informationSource/rateSourcePage"/>
            </xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade//swStructuredTradeDetails/swExtendedTradeDetails/swCollateralizedCashPrice/settlementRateSource/informationSource/rateSource[.='ISDA']">ISDA Source</xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/cashSettlement//settlementRateSource/informationSource/rateSourcePage">
              <xsl:variable name="pageString" select="' Page '"/>
              <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/cashSettlement//settlementRateSource/informationSource/rateSource"/>
              <xsl:value-of select="$pageString"/>
              <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/cashSettlement//settlementRateSource/informationSource/rateSourcePage"/>
            </xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/cashSettlement//settlementRateSource/informationSource/rateSource[.='ISDA']">ISDA Source</xsl:when>
            <xsl:otherwise>Reference Banks</xsl:otherwise>
          </xsl:choose>
        </xsl:if>
      </OptionCashSettlementRateSource>
      <OptionCashSettlementReferenceBanks>
        <xsl:if test="$productType='Swaption'">
          <xsl:choose>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swCollateralizedCashPrice/settlementRateSource/cashSettlementReferenceBanks">
              <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swCollateralizedCashPrice/settlementRateSource/cashSettlementReferenceBanks"/>
            </xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swaption/cashSettlement//cashSettlementReferenceBanks">
              <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swaption/cashSettlement//cashSettlementReferenceBanks"/>
            </xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/swaption/cashSettlement">Agreed on exercise</xsl:when>
            <xsl:otherwise/>
          </xsl:choose>
        </xsl:if>
      </OptionCashSettlementReferenceBanks>
      <ClearedPhysicalSettlement>
        <xsl:choose>
          <xsl:when test="$productType='Swaption'">
            <xsl:value-of select="string(boolean(/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swTradeHeader/swClearedPhysicalSettlement = 'true'))"/>
          </xsl:when>
          <xsl:otherwise/>
        </xsl:choose>
      </ClearedPhysicalSettlement>
      <xsl:variable name="swClearingTakeup"
                    select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swTradeHeader/swClearingTakeup"/>
      <ClearingTakeupClientId>
        <xsl:value-of select="$swClearingTakeup/swClient/partyId"/>
      </ClearingTakeupClientId>
      <ClearingTakeupClientName>
        <xsl:value-of select="$swClearingTakeup/swClient/partyName"/>
      </ClearingTakeupClientName>
      <ClearingTakeupClientTradeId>
        <xsl:value-of select="$swClearingTakeup/swClient/tradeId"/>
      </ClearingTakeupClientTradeId>
      <ClearingTakeupExecSrcId>
        <xsl:value-of select="$swClearingTakeup/swExecutionSource/partyId"/>
      </ClearingTakeupExecSrcId>
      <ClearingTakeupExecSrcName>
        <xsl:value-of select="$swClearingTakeup/swExecutionSource/partyName"/>
      </ClearingTakeupExecSrcName>
      <ClearingTakeupExecSrcTradeId>
        <xsl:value-of select="$swClearingTakeup/swExecutionSource/tradeId"/>
      </ClearingTakeupExecSrcTradeId>
      <ClearingTakeupCorrelationId>
        <xsl:value-of select="$swClearingTakeup/swCorrelationId"/>
      </ClearingTakeupCorrelationId>
      <ClearingTakeupClearingHouseTradeId>
        <xsl:value-of select="$swClearingTakeup/swClearingHouseTradeId"/>
      </ClearingTakeupClearingHouseTradeId>
      <ClearingTakeupOriginatingEvent>
        <xsl:value-of select="$swClearingTakeup/swOriginatingEvent"/>
      </ClearingTakeupOriginatingEvent>
      <ClearingTakeupBlockTradeId>
        <xsl:value-of select="$swClearingTakeup/swBlockTradeId"/>
      </ClearingTakeupBlockTradeId>
      <!-- CDS Index elements -->
      <DocsType>
        <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/documentation/masterConfirmation/masterConfirmationType"/>
      </DocsType>
      <DocsSubType/>
      <!-- JE - this is no longer CDS only-->
      <ContractualDefinitions>
        <!-- check trade type is OIS, IRS, Swaption, CapFloor or FRA-->
        <xsl:if test="$productType='IRS' or $productType='OIS' or $productType='CapFloor' or $productType='Swaption' or $productType='FRA'">
          <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swTradeHeader/swContractualDefinitions"/>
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
        <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/creditDefaultSwap/generalTerms/indexReferenceInformation/indexName"/>
      </IndexName>
      <IndexId>
        <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/creditDefaultSwap/generalTerms/indexReferenceInformation/indexId"/>
      </IndexId>
      <IndexAnnexDate>
        <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/creditDefaultSwap/generalTerms/indexReferenceInformation/indexAnnexDate"/>
      </IndexAnnexDate>
      <IndexTradedRate/>
      <UpfrontFee>
        <xsl:value-of select="string(boolean(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/creditDefaultSwap/feeLeg/initialPayment))"/>
      </UpfrontFee>
      <UpfrontFeeAmount>
        <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/creditDefaultSwap/feeLeg/initialPayment/paymentAmount/amount"/>
      </UpfrontFeeAmount>
      <UpfrontFeeDate/>
      <UpfrontFeePayer>
        <xsl:value-of select="substring-after(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/creditDefaultSwap/feeLeg/initialPayment/payerPartyReference/@href,'party')"/>
      </UpfrontFeePayer>
      <AttachmentPoint/>
      <ExhaustionPoint/>
      <PublicationDate/>
      <MasterAgreementDate/>
      <MasterAgreementVersion/>
      <AmendmentTradeDate/>
      <!-- Brokerage -->
      <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/otherPartyPayment"/>
      <!--Non-deliverable-->
      <SettlementCurrency>
        <xsl:if test="$productType='IRS' or $productType='OIS' or $productType='Swaption'">
          <xsl:choose>
            <xsl:when test="/SWDML/swShortFormTrade//swSettlementProvision/swSettlementCurrency">
              <xsl:value-of select="/SWDML/swShortFormTrade//swSettlementProvision/swSettlementCurrency"/>
            </xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swSettlementProvision/swSettlementCurrency">
              <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swSettlementProvision/swSettlementCurrency"/>
            </xsl:when>
          </xsl:choose>
        </xsl:if>
      </SettlementCurrency>
      <ReferenceCurrency>
        <xsl:value-of select="$referenceCurrency"/>
      </ReferenceCurrency>
      <SettlementRateOption>
        <xsl:if test="$productType='IRS' or $productType='OIS' or $productType='Swaption'">
          <xsl:choose>
            <xsl:when test="/SWDML/swShortFormTrade//swSettlementProvision/swNonDeliverableSettlement/swSettlementRateOption">
              <xsl:value-of select="/SWDML/swShortFormTrade//swSettlementProvision/swNonDeliverableSettlement/swSettlementRateOption"/>
            </xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swSettlementProvision/swNonDeliverableSettlement/swSettlementRateOption">
              <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swSettlementProvision/swNonDeliverableSettlement/swSettlementRateOption"/>
            </xsl:when>
          </xsl:choose>
        </xsl:if>
      </SettlementRateOption>
      <NonDeliverable>
        <xsl:if test="$productType='IRS'">
          <xsl:value-of select="/SWDML/swShortFormTrade//nonDeliverable"/>
        </xsl:if>
      </NonDeliverable>
      <FxFixingDate>
        <FxFixingAdjustableDate>
          <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swSettlementProvision/swNonDeliverableSettlement/swFxFixingSchedule/unadjustedDate"/>
        </FxFixingAdjustableDate>
        <FxFixingPeriod>
          <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swSettlementProvision/swNonDeliverableSettlement/swFxFixingDate/periodMultiplier"/>
        </FxFixingPeriod>
        <FxFixingDayConvention>
          <xsl:if test="$productType='IRS' or $productType='OIS'">
            <xsl:value-of select="substring(/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swSettlementProvision/swNonDeliverableSettlement//businessDayConvention,1,4)"/>
          </xsl:if>
        </FxFixingDayConvention>
        <FxFixingCentres>
          <xsl:if test="$productType='IRS' or $productType='OIS'">
            <xsl:apply-templates select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swSettlementProvision/swNonDeliverableSettlement//businessCenters">
              <xsl:sort select="."/>
            </xsl:apply-templates>
          </xsl:if>
        </FxFixingCentres>
      </FxFixingDate>
      <!--Non-Deliverable_2 elements for Cross Currency Rates products-->
      <SettlementCurrency_2/>
      <ReferenceCurrency_2/>
      <SettlementRateOption_2/>
      <FxFixingDate_2>
        <FxFixingPeriod_2/>
        <FxFixingDayConvention_2/>
        <FxFixingCentres_2/>
      </FxFixingDate_2>
      <OutsideNovationTradeDate>
        <xsl:if test="$productType='IRS'">
          <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swOutsideNovation/novationTradeDate"/>
        </xsl:if>
      </OutsideNovationTradeDate>
      <OutsideNovationNovationDate>
        <xsl:if test="$productType='IRS'">
          <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swOutsideNovation/novationDate"/>
        </xsl:if>
      </OutsideNovationNovationDate>
      <OutsideNovationOutgoingParty>
        <xsl:if test="$productType='IRS'">
          <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swOutsideNovation/swTransferor/partyId"/>
        </xsl:if>
      </OutsideNovationOutgoingParty>
      <OutsideNovationIncomingParty>
        <xsl:if test="$productType='IRS'">
          <xsl:variable name="incomingParty" select="string(substring-after(/SWDML/swLongFormTrade//swStructuredTradeDetails/swExtendedTradeDetails/swOutsideNovation/transferee/@href,'#'))"/>
          <xsl:value-of select="/SWDML/swLongFormTrade//party[@id=$incomingParty]/partyId"/>
        </xsl:if>
      </OutsideNovationIncomingParty>
      <OutsideNovationRemainingParty>
        <xsl:if test="$productType='IRS'">
          <xsl:variable name="remainingParty" select="string(substring-after(/SWDML/swLongFormTrade//swStructuredTradeDetails/swExtendedTradeDetails/swOutsideNovation/remainingParty/@href,'#'))"/>
          <xsl:value-of select="/SWDML/swLongFormTrade//party[@id=$remainingParty]/partyId"/>
        </xsl:if>
      </OutsideNovationRemainingParty>
      <OutsideNovationFullFirstCalculationPeriod>
        <xsl:if test="$productType='IRS'">
          <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swOutsideNovation/fullFirstCalculationPeriod"/>
        </xsl:if>
      </OutsideNovationFullFirstCalculationPeriod>
      <CalcAgentA>
        <xsl:if test="$referenceCurrency='BRL'">
          <xsl:choose>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/calculationAgent/calculationAgentParty[.='AsSpecifiedInMasterAgreement']">As Specified in Master Agreement</xsl:when>
            <xsl:when test="count(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/calculationAgent/calculationAgentPartyReference)=2">Joint</xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/calculationAgent/calculationAgentPartyReference[@href=concat('#',$partyA)]">My Entity</xsl:when>
            <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/calculationAgent/calculationAgentPartyReference[@href=concat('#',$partyB)]">Other Entity</xsl:when>
          </xsl:choose>
        </xsl:if>
      </CalcAgentA>
      <AmendmentType>
        <xsl:choose>
          <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swAmendmentType='PartialTermination'">Partial Termination</xsl:when>
          <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swAmendmentType='ErrorCorrection'">Error Correction</xsl:when>
          <xsl:otherwise>
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swAmendmentType"/>
          </xsl:otherwise>
        </xsl:choose>
      </AmendmentType>
      <CancellationType>
        <xsl:choose>
          <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swCancellationType='BookedInError'">Booked in Error</xsl:when>
          <xsl:otherwise>
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swCancellationType"/>
          </xsl:otherwise>
        </xsl:choose>
      </CancellationType>
      <OfflineLeg1/>
      <OfflineLeg2/>
      <OfflineSpread/>
      <OfflineSpreadLeg/>
      <OfflineSpreadParty/>
      <OfflineSpreadDirection/>
      <OfflineAdditionalDetails/>
      <OfflineOrigRef/>
      <OfflineOrigRef_2/>
      <OfflineTradeDesk/>
      <OfflineTradeDesk_2/>
      <OfflineProductType/>
      <OfflineExpirationDate/>
      <OfflineOptionType/>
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
        <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swExitReason"/>
      </ExitReason>
      <!-- Using <TransactionDate> for Rates products to represent the date that an Amendment is agreed -->
      <TransactionDate>
        <xsl:if test="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swModificationTradeDate">
          <xsl:call-template name="formatDate">
            <xsl:with-param name="date" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swModificationTradeDate)"/>
          </xsl:call-template>
        </xsl:if>
      </TransactionDate>
      <!-- Using <EffectiveDate> for Rates products to represent Amendments' Effective Date -->
      <EffectiveDate>
        <xsl:if test="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swModificationEffectiveDate">
          <xsl:call-template name="formatDate">
            <xsl:with-param name="date" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swModificationEffectiveDate)"/>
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
        <!--   		<IndependentAmountPercentage/> -->
      </IndependentAmount2>
      <NotionalFutureValue>
        <xsl:if test="$referenceCurrency='BRL'">
          <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swExtendedTradeDetails/swFutureValue/swNotionalFutureValue/amount"/>
        </xsl:if>
      </NotionalFutureValue>
      <NotionalSchedule>
        <xsl:if test="$productType='IRS'">
          <!-- Fixed Leg -->
          <xsl:for-each select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$fixedLeg]/calculationPeriodAmount/calculation/notionalSchedule/notionalStepSchedule/step">
            <xsl:call-template name="formatNotionalSchedule">
              <xsl:with-param name="position" select="string(position())"/>
              <xsl:with-param name="leg" select="string($fixedLeg)"/>
            </xsl:call-template>
          </xsl:for-each>
          <!-- if NOT the above and fixedRateSchedule exists, do a "for each step" there -->
          <xsl:if test="not(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$fixedLeg]/calculationPeriodAmount/calculation/notionalSchedule/notionalStepSchedule/step)">
            <xsl:for-each select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$fixedLeg]/calculationPeriodAmount/calculation/fixedRateSchedule/step">
              <xsl:call-template name="formatNotionalSchedule">
                <xsl:with-param name="position" select="string(position())"/>
                <xsl:with-param name="leg" select="string($fixedLeg)"/>
              </xsl:call-template>
            </xsl:for-each>
          </xsl:if>
          <!-- Floating Leg -->
          <xsl:for-each select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodAmount/calculation/notionalSchedule/notionalStepSchedule/step">
            <xsl:call-template name="formatNotionalSchedule">
              <xsl:with-param name="position" select="string(position())"/>
              <xsl:with-param name="leg" select="string($floatingLeg)"/>
            </xsl:call-template>
          </xsl:for-each>
          <!-- if NOT the above and spreadSchedule exists, do a "for each step" there -->
          <xsl:if test="not(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodAmount/calculation/notionalSchedule/notionalStepSchedule/step)">
            <xsl:for-each select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$floatingLeg]/calculationPeriodAmount/calculation/floatingRateCalculation/spreadSchedule/step">
              <xsl:call-template name="formatNotionalSchedule">
                <xsl:with-param name="position" select="string(position())"/>
                <xsl:with-param name="leg" select="string($floatingLeg)"/>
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
		  <xsl:if test="/SWDML/swLongFormTrade/novation">
			  <xsl:choose>
				<xsl:when test="/SWDML/swLongFormTrade/novation/swNovationInitiatorReference/@href = /SWDML/swLongFormTrade/novation/transferor/@href">Transferor</xsl:when>
				<xsl:when test="/SWDML/swLongFormTrade/novation/swNovationInitiatorReference/@href = /SWDML/swLongFormTrade/novation/transferee/@href">Transferee</xsl:when>
				<xsl:when test="/SWDML/swLongFormTrade/novation/swNovationInitiatorReference/@href = /SWDML/swLongFormTrade/novation/remainingParty/@href">RemainingParty</xsl:when>
				<xsl:when test="/SWDML/swLongFormTrade/novation/swNovationInitiatorReference/@href = /SWDML/swLongFormTrade/novation/otherRemainingParty/@href">RemainingParty</xsl:when>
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
      <xsl:for-each select="/SWDML/swLongFormTrade/swStructuredTradeDetails/swBusinessConductDetails/swMidMarketPrice">
        <xsl:choose>
          <xsl:when test="swUnit | swAmount | swCurrency">
            <!-- Got children - use values. -->
            <MidMarketPriceType>
              <xsl:value-of select="swUnit"/>
            </MidMarketPriceType>
            <MidMarketPriceValue>
              <xsl:value-of select="swAmount"/>
            </MidMarketPriceValue>
            <xsl:choose>
              <xsl:when test="swUnit='Price'">
                <MidMarketPriceCurrency>
                  <xsl:value-of select="swCurrency"/>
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
      <!-- mid market -->
	  <!-- End Mid Market Price Fields -->
      <!-- Novation Fee MMP -->
      <xsl:for-each select="/SWDML/swLongFormTrade/novation/swBusinessConductDetails/swMidMarketPrice">
        <xsl:choose>
          <xsl:when test="swUnit | swAmount | swCurrency">
            <!-- Got children - use values. -->
            <NovationFeeMidMarketPriceType>
              <xsl:value-of select="swUnit"/>
            </NovationFeeMidMarketPriceType>
            <NovationFeeMidMarketPriceValue>
              <xsl:value-of select="swAmount"/>
            </NovationFeeMidMarketPriceValue>
            <xsl:choose>
              <xsl:when test="swUnit='Price'">
                <NovationFeeMidMarketPriceCurrency>
                  <xsl:value-of select="swCurrency"/>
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
  </SWDMLTrade>
  </xsl:template>
  <xsl:template name="formatNotionalSchedule">
    <xsl:param name="position"/>
    <xsl:param name="leg"/>
    <xsl:choose>
      <xsl:when test="$leg=$floatingLeg">
        <FloatLegNotionalStep>
          <FloatRollDates>
            <xsl:choose>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$leg]/calculationPeriodAmount/calculation/notionalSchedule/notionalStepSchedule/step[position()= $position]/stepDate">
                <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$leg]/calculationPeriodAmount/calculation/notionalSchedule/notionalStepSchedule/step[position()= $position]/stepDate"/>
              </xsl:when>
              <xsl:otherwise>
                <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$leg]/calculationPeriodAmount/calculation/floatingRateCalculation/spreadSchedule/step[position()= $position]/stepDate"/>
              </xsl:otherwise>
            </xsl:choose>
          </FloatRollDates>
          <FloatNotionals>
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$leg]/calculationPeriodAmount/calculation/notionalSchedule/notionalStepSchedule/step[position()= $position]/stepValue"/>
          </FloatNotionals>
          <FloatSpreads>
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$leg]/calculationPeriodAmount/calculation/floatingRateCalculation/spreadSchedule/step[position()= $position]/stepValue"/>
          </FloatSpreads>
        </FloatLegNotionalStep>
      </xsl:when>
      <xsl:when test="$leg=$fixedLeg">
        <FixedLegNotionalStep>
          <FixedPaymentDates>
            <xsl:choose>
              <xsl:when test="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$leg]/calculationPeriodAmount/calculation/notionalSchedule/notionalStepSchedule/step[position()= $position]/stepDate">
                <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$leg]/calculationPeriodAmount/calculation/notionalSchedule/notionalStepSchedule/step[position()= $position]/stepDate"/>
              </xsl:when>
              <xsl:otherwise>
                <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$leg]/calculationPeriodAmount/calculation/fixedRateSchedule/step[position()= $position]/stepDate"/>
              </xsl:otherwise>
            </xsl:choose>
          </FixedPaymentDates>
          <FixedNotionals>
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$leg]/calculationPeriodAmount/calculation/notionalSchedule/notionalStepSchedule/step[position()= $position]/stepValue"/>
          </FixedNotionals>
          <FixedRates>
            <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade//swap/swapStream[position()=$leg]/calculationPeriodAmount/calculation/fixedRateSchedule/step[position()= $position]/stepValue"/>
          </FixedRates>
        </FixedLegNotionalStep>
      </xsl:when>
    </xsl:choose>
  </xsl:template>
  <xsl:template match="businessCenters">
    <xsl:for-each select="businessCenter">
      <xsl:value-of select="."/>
      <xsl:if test="../businessCenter[last()]!=.">; </xsl:if>
    </xsl:for-each>
  </xsl:template>
  <xsl:template match="cashSettlementReferenceBanks">
    <xsl:for-each select="referenceBank">
      <xsl:value-of select="referenceBankId"/>
      <xsl:if test="../referenceBank[last()]!=.">; </xsl:if>
    </xsl:for-each>
  </xsl:template>
  <xsl:template match="additionalPayment|payment">
    <xsl:choose>
      <xsl:when test="$productType='CapFloor' and paymentType='Premium'"/>
      <xsl:otherwise>
        <AdditionalPayment>
          <PaymentDirectionA>
            <xsl:variable name="payer" select="string(payerPartyReference/@href)"/>
            <!-- Standard Additional Payment -->
            <!-- For Novations partyA is always the Outgoing Party (i.e. the Transferor) so this is still true -->
            <xsl:choose>
              <xsl:when test="substring-after($payer,'#')=string($partyA)">Pay</xsl:when>
              <xsl:otherwise>Rec</xsl:otherwise>
            </xsl:choose>
          </PaymentDirectionA>
          <Reason>
            <xsl:choose>
              <xsl:when test="../payment">Novation</xsl:when>
              <xsl:otherwise>
                <xsl:value-of select="paymentType"/>
              </xsl:otherwise>
            </xsl:choose>
          </Reason>
          <Currency>
            <xsl:value-of select="paymentAmount/currency"/>
          </Currency>
          <Amount>
            <xsl:value-of select="paymentAmount/amount"/>
          </Amount>
          <Date>
            <xsl:if test="paymentDate">
              <xsl:call-template name="formatDate">
                <xsl:with-param name="date" select="string(paymentDate/unadjustedDate)"/>
              </xsl:call-template>
            </xsl:if>
          </Date>
          <Convention>
            <xsl:value-of select="substring(paymentDate/dateAdjustments/businessDayConvention,1,4)"/>
          </Convention>
          <Holidays>
            <xsl:apply-templates select="paymentDate/dateAdjustments/businessCenters"/>
          </Holidays>
          <LegalEntity>
            <xsl:if test="/SWDML/swLongFormTrade/novation">
              <xsl:choose>
                <xsl:when test="$partyE = $partyA">
                  <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML//party[@id=$partyF]/partyId"/>
                </xsl:when>
                <xsl:otherwise>
                  <xsl:value-of select="/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML//party[@id=$partyE]/partyId"/>
                </xsl:otherwise>
              </xsl:choose>
            </xsl:if>
          </LegalEntity>
        </AdditionalPayment>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:template>
  <xsl:template name="formatDate"><xsl:param name="date"/><xsl:variable name="month" select="string(substring($date,6,2))"/><xsl:value-of select="substring($date,9,2)"/>-<xsl:choose><xsl:when test="$month='01'">Jan</xsl:when><xsl:when test="$month='02'">Feb</xsl:when><xsl:when test="$month='03'">Mar</xsl:when><xsl:when test="$month='04'">Apr</xsl:when><xsl:when test="$month='05'">May</xsl:when><xsl:when test="$month='06'">Jun</xsl:when><xsl:when test="$month='07'">Jul</xsl:when><xsl:when test="$month='08'">Aug</xsl:when><xsl:when test="$month='09'">Sep</xsl:when><xsl:when test="$month='10'">Oct</xsl:when><xsl:when test="$month='11'">Nov</xsl:when><xsl:when test="$month='12'">Dec</xsl:when><xsl:otherwise>???</xsl:otherwise></xsl:choose>-<xsl:value-of select="substring($date,1,4)"/></xsl:template>
  <xsl:template name="formatTime">
    <xsl:param name="time"/>
    <xsl:choose>
      <xsl:when test="$time='09:00:00'">9am</xsl:when>
      <xsl:when test="$time='09:30:00'">9:30am</xsl:when>
      <xsl:when test="$time='11:00:00'">11am</xsl:when>
      <xsl:when test="$time='11:15:00'">11:15am</xsl:when>
      <xsl:when test="$time='11:30:00'">11:30am</xsl:when>
      <xsl:when test="$time='12:00:00'">12noon</xsl:when>
      <xsl:when test="$time='15:00:00'">3pm</xsl:when>
      <xsl:when test="$time='15:30:00'">3:30pm</xsl:when>
      <xsl:when test="$time='00:00:00'">12midnight</xsl:when>
      <xsl:when test="$time='01:00:00'">1am</xsl:when>
      <xsl:when test="$time='02:00:00'">2am</xsl:when>
      <xsl:when test="$time='03:00:00'">3am</xsl:when>
      <xsl:when test="$time='04:00:00'">4am</xsl:when>
      <xsl:when test="$time='05:00:00'">5am</xsl:when>
      <xsl:when test="$time='06:00:00'">6am</xsl:when>
      <xsl:when test="$time='07:00:00'">7am</xsl:when>
      <xsl:when test="$time='08:00:00'">8am</xsl:when>
      <xsl:when test="$time='10:00:00'">10am</xsl:when>
      <xsl:when test="$time='10:30:00'">10:30am</xsl:when>
      <xsl:when test="$time='12:30:00'">12:30pm</xsl:when>
      <xsl:when test="$time='13:00:00'">1pm</xsl:when>
      <xsl:when test="$time='13:30:00'">1:30pm</xsl:when>
      <xsl:when test="$time='14:00:00'">2pm</xsl:when>
      <xsl:when test="$time='14:30:00'">2:30pm</xsl:when>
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
  <xsl:template name="swAllocations">
    <xsl:apply-templates select="/SWDML/swLongFormTrade/swAllocations/swAllocation"/>
  </xsl:template>
  <xsl:template match="swAllocation">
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
        <xsl:when test="/SWDML/swLongFormTrade/swAllocations/swAllocation/payerPartyReference">
          <xsl:variable name="PayerRef">
            <xsl:choose>
              <xsl:when test="starts-with(payerPartyReference/@href,'#')">
                <xsl:value-of select="substring-after(payerPartyReference/@href,'#')"/>
              </xsl:when>
              <xsl:otherwise>
                <xsl:value-of select="payerPartyReference/@href"/>
              </xsl:otherwise>
            </xsl:choose>
          </xsl:variable>
          <xsl:variable name="ReceiverRef">
            <xsl:choose>
              <xsl:when test="starts-with(receiverPartyReference/@href,'#')">
                <xsl:value-of select="substring-after(receiverPartyReference/@href,'#')"/>
              </xsl:when>
              <xsl:otherwise>
                <xsl:value-of select="receiverPartyReference/@href"/>
              </xsl:otherwise>
            </xsl:choose>
          </xsl:variable>
          <xsl:variable name="PayerBIC" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML//party[@id=$PayerRef]/partyId)"/>
          <xsl:variable name="ReceiverBIC" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML//party[@id=$ReceiverRef]/partyId)"/>
          <Payer>
            <xsl:value-of select="$PayerBIC"/>
          </Payer>
          <Receiver>
            <xsl:value-of select="$ReceiverBIC"/>
          </Receiver>
        </xsl:when>
        <xsl:otherwise>
          <xsl:variable name="BuyerRef">
            <xsl:choose>
              <xsl:when test="starts-with(buyerPartyReference/@href,'#')">
                <xsl:value-of select="substring-after(buyerPartyReference/@href,'#')"/>
              </xsl:when>
              <xsl:otherwise>
                <xsl:value-of select="buyerPartyReference/@href"/>
              </xsl:otherwise>
            </xsl:choose>
          </xsl:variable>
          <xsl:variable name="SellerRef">
            <xsl:choose>
              <xsl:when test="starts-with(sellerPartyReference/@href,'#')">
                <xsl:value-of select="substring-after(sellerPartyReference/@href,'#')"/>
              </xsl:when>
              <xsl:otherwise>
                <xsl:value-of select="sellerPartyReference/@href"/>
              </xsl:otherwise>
            </xsl:choose>
          </xsl:variable>
          <xsl:variable name="BuyerBIC" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML//party[@id=$BuyerRef]/partyId)"/>
          <xsl:variable name="SellerBIC" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML//party[@id=$SellerRef]/partyId)"/>
          <Buyer>
            <xsl:value-of select="$BuyerBIC"/>
          </Buyer>
          <Seller>
            <xsl:value-of select="$SellerBIC"/>
          </Seller>
        </xsl:otherwise>
      </xsl:choose>
      <xsl:variable name="amount" select="string(allocatedNotional/amount)"/>
      <Amount>
        <xsl:value-of select="$amount"/>
      </Amount>
      <IAExpected>
        <xsl:value-of select="swIAExpected"/>
      </IAExpected>
      <xsl:if test="independentAmount">
        <xsl:apply-templates select="independentAmount"/>
      </xsl:if>
      <!--
			<xsl:choose>
				<xsl:when test="swAllocationIndependentAmountPercentage">
					<xsl:apply-templates select="swAllocationIndependentAmountPercentage"/>
				</xsl:when>
			</xsl:choose>
			-->
      <xsl:if test="additionalPayment">
        <xsl:call-template name="AllocationAdditionalPayment"/>
      </xsl:if>
      <xsl:if test="swPrivateTradeId">
        <xsl:apply-templates select="swPrivateTradeId"/>
      </xsl:if>
      <xsl:if test="swSalesCredit">
        <xsl:apply-templates select="swSalesCredit"/>
      </xsl:if>
      <xsl:if test="swAdditionalField">
        <xsl:apply-templates select="swAdditionalField"/>
      </xsl:if>
      <xsl:if test="/SWDML/swLongFormTrade/swAllocations/swAllocation/swClearingBroker/partyId">
        <xsl:variable name="clearingbroker" select="string(swClearingBroker/partyId)"/>
        <ClearingBrokerId>
          <xsl:value-of select="$clearingbroker"/>
        </ClearingBrokerId>
      </xsl:if>
      <xsl:if test="/SWDML/swLongFormTrade/swAllocations/swAllocation/swNettingString">
        <xsl:variable name="nettingstring" select="string(swNettingString)"/>
        <NettingString>
          <xsl:value-of select="$nettingstring"/>
        </NettingString>
      </xsl:if>
	<xsl:if test="swAllocationReportingDetails/swObligatoryReporting">
		<ObligatoryReporting>
			<xsl:value-of select="swAllocationReportingDetails/swObligatoryReporting"/>
		</ObligatoryReporting>
	</xsl:if>
	<xsl:if test="swAllocationReportingDetails/swReportingCounterpartyReference/@href">
		<xsl:variable name="rcp" select="substring-after(swAllocationReportingDetails/swReportingCounterpartyReference/@href, '#')"/>
		<xsl:variable name="rcpBIC" select="string(/SWDML/swLongFormTrade/swStructuredTradeDetails/FpML/trade/party[@id=$rcp]/partyId)"/>
		<ReportingCounterparty>
			<xsl:value-of select="$rcpBIC"/>
		</ReportingCounterparty>
	</xsl:if>
	<xsl:if test="swAllocationReportingDetails/swUniqueTransactionId/swIssuer">
		<xsl:variable name="usinamespace" select="string(swAllocationReportingDetails/swUniqueTransactionId/swIssuer)"/>
		<USINamespace>
			<xsl:value-of select="$usinamespace"/>
		</USINamespace>
	</xsl:if>
	<xsl:if test="swAllocationReportingDetails/swUniqueTransactionId/swTradeId">
		<xsl:variable name="usi" select="string(swAllocationReportingDetails/swUniqueTransactionId/swTradeId)"/>
		<USI>
			<xsl:value-of select="$usi"/>
		</USI>
	</xsl:if>
        <xsl:if test="swAllocationReportingDetails[swJurisdiction='ESMA']/swUniqueTransactionId/swIssuer">
            <xsl:variable name="esutinamespace" select="string(swAllocationReportingDetails[swJurisdiction='ESMA']/swUniqueTransactionId/swIssuer)"/>
            <ESMAUTINamespace>
                <xsl:value-of select="$esutinamespace"/>
            </ESMAUTINamespace>
            <ESMAIntentToBlankUTINamespace>
                <xsl:choose>
                    <!-- check node is present and normalized node is blank-->
                    <xsl:when test="swAllocationReportingDetails[swJurisdiction='ESMA']/swUniqueTransactionId/swIssuer and $esutinamespace ='' ">
                        <xsl:value-of select="'true'"/>
                    </xsl:when>
                    <xsl:otherwise>
                        <xsl:value-of select="'false'"/>
                    </xsl:otherwise>
                </xsl:choose>
            </ESMAIntentToBlankUTINamespace>
        </xsl:if>
        <xsl:if test="swAllocationReportingDetails[swJurisdiction='ESMA']/swUniqueTransactionId/swTradeId">
            <xsl:variable name="esuti" select="string(swAllocationReportingDetails[swJurisdiction='ESMA']/swUniqueTransactionId/swTradeId)"/>
            <ESMAUTI>
                <xsl:value-of select="$esuti"/>
            </ESMAUTI>
            <ESMAIntentToBlankUTI>
                <xsl:choose>
                    <!-- check node is present and normalized node is blank-->
                    <xsl:when test="swAllocationReportingDetails[swJurisdiction='ESMA']/swUniqueTransactionId/swTradeId and $esuti ='' ">
                        <xsl:value-of select="'true'"/>
                    </xsl:when>
                    <xsl:otherwise>
                        <xsl:value-of select="'false'"/>
                    </xsl:otherwise>
                </xsl:choose>
            </ESMAIntentToBlankUTI>
        </xsl:if>
        <xsl:if test="swAllocationReportingDetails[swJurisdiction='JFSA']/swUniqueTransactionId/swIssuer">
            <xsl:variable name="jfutinamespace" select="string(swAllocationReportingDetails[swJurisdiction='JFSA']/swUniqueTransactionId/swIssuer)"/>
            <JFSAUTINamespace>
                <xsl:value-of select="$jfutinamespace"/>
            </JFSAUTINamespace>
            <JFSAIntentToBlankUTINamespace>
                <xsl:choose>
                    <!-- check node is present and normalized node is blank-->
                    <xsl:when test="swAllocationReportingDetails[swJurisdiction='JFSA']/swUniqueTransactionId/swIssuer and $jfutinamespace ='' ">
                        <xsl:value-of select="'true'"/>
                    </xsl:when>
                    <xsl:otherwise>
                        <xsl:value-of select="'false'"/>
                    </xsl:otherwise>
                </xsl:choose>
            </JFSAIntentToBlankUTINamespace>
        </xsl:if>
        <xsl:if test="swAllocationReportingDetails[swJurisdiction='JFSA']/swUniqueTransactionId/swTradeId">
            <xsl:variable name="jfuti" select="string(swAllocationReportingDetails[swJurisdiction='JFSA']/swUniqueTransactionId/swTradeId)"/>
            <JFSAUTI>
                <xsl:value-of select="$jfuti"/>
            </JFSAUTI>
            <JFSAIntentToBlankUTI>
                <xsl:choose>
                    <!-- check node is present and normalized node is blank-->
                    <xsl:when test="swAllocationReportingDetails[swJurisdiction='JFSA']/swUniqueTransactionId/swTradeId and $jfuti ='' ">
                        <xsl:value-of select="'true'"/>
                    </xsl:when>
                    <xsl:otherwise>
                        <xsl:value-of select="'false'"/>
                    </xsl:otherwise>
                </xsl:choose>
            </JFSAIntentToBlankUTI>
        </xsl:if>
        <xsl:if test="swAllocationReportingDetails[swJurisdiction='HKMA']/swUniqueTransactionId/swIssuer">
            <xsl:variable name="hkutinamespace" select="string(swAllocationReportingDetails[swJurisdiction='HKMA']/swUniqueTransactionId/swIssuer)"/>
            <HKMIUTINamespace>
                <xsl:value-of select="$hkutinamespace"/>
            </HKMIUTINamespace>
            <HKMAIntentToBlankUTINamespace>
                <xsl:choose>
                    <!-- check node is present and normalized node is blank-->
                    <xsl:when test="swAllocationReportingDetails[swJurisdiction='HKMA']/swUniqueTransactionId/swIssuer and $hkutinamespace ='' ">
                        <xsl:value-of select="'true'"/>
                    </xsl:when>
                    <xsl:otherwise>
                        <xsl:value-of select="'false'"/>
                    </xsl:otherwise>
                </xsl:choose>
            </HKMAIntentToBlankUTINamespace>
        </xsl:if>
        <xsl:if test="swAllocationReportingDetails[swJurisdiction='HKMA']/swUniqueTransactionId/swTradeId">
            <xsl:variable name="hkuti" select="string(swAllocationReportingDetails[swJurisdiction='HKMA']/swUniqueTransactionId/swTradeId)"/>
            <HKMIUTI>
                <xsl:value-of select="$hkuti"/>
            </HKMIUTI>
            <HKMAIntentToBlankUTI>
                <xsl:choose>
                    <!-- check node is present and normalized node is blank-->
                    <xsl:when test="swAllocationReportingDetails[swJurisdiction='HKMA']/swUniqueTransactionId/swTradeId and $hkuti ='' ">
                        <xsl:value-of select="'true'"/>
                    </xsl:when>
                    <xsl:otherwise>
                        <xsl:value-of select="'false'"/>
                    </xsl:otherwise>
                </xsl:choose>
            </HKMAIntentToBlankUTI>
        </xsl:if>
    </Allocation>
  </xsl:template>
  <xsl:template match="independentAmount">
    <IndependentAmount>
      <xsl:variable name="amount" select="string(paymentDetail/paymentAmount/amount)"/>
      <Amount>
        <xsl:value-of select="$amount"/>
      </Amount>
    </IndependentAmount>
  </xsl:template>
  <!--
	<xsl:template match="swAllocationIndependentAmountPercentage">
		<AllocationIndependentAmountPercentage>
			<xsl:value-of select="swLongFormTrade/swAllocations/swAllocation/swAllocationIndependentAmountPercentage"/>
		</AllocationIndependentAmountPercentage>
	</xsl:template>
	-->
  <xsl:template name="AllocationAdditionalPayment">
    <xsl:for-each select="additionalPayment">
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
        <xsl:variable name="amount" select="string(paymentAmount/amount)"/>
        <Amount>
          <xsl:value-of select="$amount"/>
        </Amount>
      </AllocAdditionalPayment>
    </xsl:for-each>
  </xsl:template>
  <xsl:template match="swPrivateTradeId">
    <InternalTradeId>
      <xsl:variable name="value" select="string(.)"/>
      <xsl:value-of select="$value"/>
    </InternalTradeId>
  </xsl:template>
  <xsl:template match="swSalesCredit">
    <SalesCredit>
      <xsl:variable name="amount" select="string(.)"/>
      <xsl:value-of select="$amount"/>
    </SalesCredit>
  </xsl:template>
  <xsl:template match="swAdditionalField">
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
</xsl:stylesheet>
