<?xml version="1.0"?>
<xsl:stylesheet xmlns:xsl="http://www.w3.org/1999/XSL/Transform"
                xmlns:fpml="http://www.fpml.org/2010/FpML-4-9"
                xmlns:common="http://exslt.org/common"
                exclude-result-prefixes="fpml common" version="1.0">
  <xsl:import href="swdml-extract-reporting.xsl"/> <!-- import new shared reporting stylesheet -->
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
    <xsl:apply-templates select="fpml:SWDML" mode="get-reporting-data"/>
  </xsl:template>

  <!-- this match is used by xsltproc and Xalan -->
  <xsl:template match="/fpml:SWDML[function-available('common:node-set')]" mode="get-reporting-data">
    <xsl:apply-templates select="."><xsl:with-param name="reportingData" select="common:node-set($reportingData.rtf)"/></xsl:apply-templates>
  </xsl:template>

  <!-- this match is used by xmlspy -->
  <xsl:template match="/fpml:SWDML[not(function-available('common:node-set'))]" mode="get-reporting-data">
    <xsl:apply-templates select="."><xsl:with-param name="reportingData" select="$reportingData.rtf"/></xsl:apply-templates>
  </xsl:template>

  <!-- Supports SWDML 4-9 (CDS Index, Matrix and Master) only -->
  <!-- partyA is set equal to the originator party id-->
  <!-- For Novations assuming the Originator is the Outgoing party so
         ignore transferor -->
  <xsl:variable name="swLongFormTrade" select="/fpml:SWDML/fpml:swLongFormTrade"/>
  <xsl:variable name="swShortFormTrade" select="/fpml:SWDML/fpml:swShortFormTrade"/>
  <xsl:variable name="swStructuredTradeDetails" select="$swLongFormTrade/fpml:swStructuredTradeDetails"/>
  <xsl:variable name="productType" select="$swStructuredTradeDetails/fpml:swProductType"/>
  <xsl:variable name="FpML" select="$swStructuredTradeDetails/fpml:FpML"/>
  <xsl:variable name="swExtendedTradeDetails" select="$swStructuredTradeDetails/fpml:swExtendedTradeDetails"/>
  <xsl:variable name="swTradeHeader" select="$swExtendedTradeDetails/fpml:swTradeHeader"/>
  <xsl:variable name="trade" select="$FpML/fpml:trade"/>
  <xsl:variable name="party" select="$FpML/fpml:party"/>
  <xsl:variable name="tradeHeader" select="$trade/fpml:tradeHeader"/>
  <xsl:variable name="documentation" select="$trade/fpml:documentation"/>
  <xsl:variable name="creditDefaultSwap" select="$trade/fpml:creditDefaultSwap"/>
  <xsl:variable name="feeLeg" select="$creditDefaultSwap/fpml:feeLeg"/>
  <xsl:variable name="generalTerms" select="$creditDefaultSwap/fpml:generalTerms"/>
  <xsl:variable name="protectionTerms" select="$creditDefaultSwap/fpml:protectionTerms"/>
  <xsl:variable name="cashSettlementTerms" select="$creditDefaultSwap/fpml:cashSettlementTerms"/>
  <xsl:variable name="periodicPayment" select="$feeLeg/fpml:periodicPayment"/>
  <xsl:variable name="indexReferenceInformation" select="$generalTerms/fpml:indexReferenceInformation"/>
  <xsl:variable name="effectiveDate" select="$generalTerms/fpml:effectiveDate"/>
  <xsl:variable name="referenceInformation" select="$generalTerms/fpml:referenceInformation"/>
  <xsl:variable name="floatingAmountEvents" select="$protectionTerms/fpml:floatingAmountEvents"/>
  <xsl:variable name="referenceObligation" select="$referenceInformation/fpml:referenceObligation"/>
  <xsl:variable name="bond" select="$referenceObligation/fpml:bond"/>
  <xsl:variable name="loan" select="$referenceObligation/fpml:loan"/>
  <xsl:variable name="mortgage" select="$referenceObligation/fpml:mortgage"/>
  <!-- Often we don't care whether we're looking at a bond, a loan or
         a mortgage. -->
  <xsl:variable name="underlyer" select="$bond | $loan | $mortgage"/>
  <xsl:variable name="underlyerInstrumentId" select="$underlyer/fpml:instrumentId"/>
  <xsl:variable name="partyA">
    <xsl:choose>
      <xsl:when test="$swLongFormTrade/fpml:novation">
        <!-- Novation - Set PartyA to Outgoing, so same as template -->
        <xsl:value-of select="/fpml:SWDML//fpml:transferor/@href"/>
      </xsl:when>
      <xsl:otherwise>
        <xsl:value-of select="/fpml:SWDML//fpml:swOriginatorPartyReference/@href"/>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:variable>
  <xsl:variable name="partyB">
    <xsl:choose>
      <xsl:when test="$swLongFormTrade/fpml:swAllocations or                              $swLongFormTrade/fpml:swGiveUp">
        <!-- If Allocation Block Trade or Prime Broker Primary Trade, Get Party B from within the trade itself-->
        <xsl:value-of select="$tradeHeader/fpml:partyTradeIdentifier/fpml:partyReference/@href[. != $partyA]"/>
      </xsl:when>
      <xsl:when test="$swLongFormTrade/fpml:novation">
        <!-- Novation - Set PartyB to Incoming, so same as template -->
        <xsl:value-of select="/fpml:SWDML//fpml:transferee/@href"/>
      </xsl:when>
      <xsl:otherwise>
        <!-- The following assumes there are only 2 party elements which is a safe assumption, i.e. the counterparty is the party not identified as the originator-->
        <xsl:value-of select="$FpML//fpml:party[@id!=$partyA]/@id"/>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:variable>
  <xsl:variable name="partyC">
    <xsl:choose>
      <xsl:when test="$swLongFormTrade//fpml:swGiveUp">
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
      <xsl:when test="$swLongFormTrade//fpml:novation">
        <!-- Novation - Set PartyC to Remaining, so same as template -->
        <xsl:value-of select="/fpml:SWDML//fpml:remainingParty/@href"/>
      </xsl:when>
    </xsl:choose>
  </xsl:variable>
  <xsl:variable name="partyD">
    <xsl:choose>
      <xsl:when test="$swLongFormTrade//fpml:swGiveUp">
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
    <xsl:if test="/fpml:SWDML//fpml:swLongFormTrade//fpml:novation/fpml:payment">
      <!-- Novation - set PartyE to the receiver party reference for the payment  -->
      <xsl:value-of select="/fpml:SWDML//fpml:receiverPartyReference/@href"/>
    </xsl:if>
  </xsl:variable>
  <xsl:variable name="partyF">
    <xsl:if test="/fpml:SWDML//fpml:swLongFormTrade//fpml:novation/fpml:payment">
      <!-- Novation - set PartyF to the payer party reference for the payment  -->
      <xsl:value-of select="/fpml:SWDML//fpml:payerPartyReference/@href"/>
    </xsl:if>
  </xsl:variable>
  <xsl:variable name="partyG">
    <xsl:if test="$swLongFormTrade//fpml:swGiveUp">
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
    <SWDMLTrade version="4-9">
      <SWDMLVersion>
        <xsl:value-of select="@version"/>
      </SWDMLVersion>
      <ShortFormInput>
        <xsl:choose>
          <xsl:when test="$swShortFormTrade">true</xsl:when>
          <xsl:when test="$swLongFormTrade">false</xsl:when>
          <xsl:otherwise>???</xsl:otherwise>
        </xsl:choose>
      </ShortFormInput>
      <ProductType>
        <xsl:value-of select="$productType"/>
      </ProductType>
      <ProductSubType/>
      <ParticipantSupplement/>
      <ConditionPrecedentBondId/>
      <ConditionPrecedentBondMaturity/>
      <AllocatedTrade>
        <xsl:value-of select="boolean($swLongFormTrade/fpml:swAllocations)"/>
      </AllocatedTrade>
      <!-- Calls Allocations Templates if it is an Allocated Block Trade-->
      <xsl:if test="$swLongFormTrade//fpml:swAllocations">
        <xsl:call-template name="fpml:swAllocations"/>
      </xsl:if>
      <PrimeBrokerTrade>
        <xsl:value-of select="boolean($swLongFormTrade/fpml:swGiveUp)"/>
      </PrimeBrokerTrade>
      <ReversePrimeBrokerLegalEntities>
        <!-- This determines whether or not the Prime Broker
                     Legal entites mapping needs to be swapped, by
                     checking which is the originator party-->
        <xsl:if test="$swLongFormTrade//fpml:swGiveUp">
          <xsl:choose>
            <xsl:when test="starts-with(/fpml:SWDML//fpml:swCustomerTransaction/fpml:swCustomer/@href,'#')">
              <xsl:value-of select="boolean(/fpml:SWDML//fpml:swCustomerTransaction/fpml:swCustomer/@href = $partyA)"/>
            </xsl:when>
            <xsl:otherwise>
              <xsl:value-of select="boolean(string(/fpml:SWDML//fpml:swCustomerTransaction/fpml:swCustomer/@href) = $partyA)"/>
            </xsl:otherwise>
          </xsl:choose>
        </xsl:if>
      </ReversePrimeBrokerLegalEntities>
      <PartyAId>
        <xsl:if test="$swLongFormTrade//fpml:swGiveUp or                               $swLongFormTrade//fpml:novation">
          <xsl:attribute name="id">
            <xsl:value-of select="$partyA"/>
          </xsl:attribute>
        </xsl:if>
        <xsl:value-of select="$party[@id=$partyA]/fpml:partyId"/>
      </PartyAId>
      <PartyBId>
        <xsl:if test="$swLongFormTrade//fpml:swGiveUp or                                $swLongFormTrade//fpml:novation">
          <xsl:attribute name="id">
            <xsl:value-of select="$partyB"/>
          </xsl:attribute>
        </xsl:if>
        <xsl:value-of select="$party[@id=$partyB]/fpml:partyId"/>
      </PartyBId>
      <PartyCId>
        <xsl:if test="$swLongFormTrade//fpml:swGiveUp or                                $swLongFormTrade//fpml:novation">
          <xsl:attribute name="id">
            <xsl:value-of select="$partyC"/>
          </xsl:attribute>
        </xsl:if>
        <xsl:value-of select="$party[@id=$partyC]/fpml:partyId"/>
      </PartyCId>
      <PartyDId>
        <xsl:if test="$swLongFormTrade//fpml:swGiveUp or                               $swLongFormTrade//fpml:novation">
          <xsl:if test="$partyD!=''">
            <xsl:attribute name="id">
              <xsl:value-of select="$partyD"/>
            </xsl:attribute>
            <xsl:value-of select="$party[@id=$partyD]/fpml:partyId"/>
          </xsl:if>
        </xsl:if>
      </PartyDId>
      <PartyGId>
        <xsl:if test="$swLongFormTrade//fpml:swGiveUp">
          <xsl:if test="$partyG!=''">
            <xsl:attribute name="id">
              <xsl:value-of select="$partyG"/>
            </xsl:attribute>
            <xsl:value-of select="$party[@id=$partyG]/fpml:partyId"/>
          </xsl:if>
        </xsl:if>
      </PartyGId>
      <Interoperable/>
      <ExternalInteropabilityId/>
      <InteropNettingString/>
      <DirectionA>
        <xsl:choose>
          <xsl:when test="$generalTerms/fpml:buyerPartyReference/@href = $partyA">Buy</xsl:when>
          <xsl:otherwise>Sell</xsl:otherwise>
        </xsl:choose>
      </DirectionA>
      <TradeDate>
        <xsl:call-template name="formatDate">
          <xsl:with-param name="date" select="$tradeHeader/fpml:tradeDate"/>
        </xsl:call-template>
      </TradeDate>
      <StartDateTenor/>
      <EndDateTenor/>
      <StartDateDay/>
      <Tenor>
        <xsl:choose>
          <!-- if CDS Index product and the effectiveDate is not specified in the FpML then set Tenor to default value of 5Y -->
          <xsl:when test="$productType='CDS Index' and                                     not($effectiveDate/fpml:unadjustedDate)">5Y</xsl:when>
          <xsl:when test="$productType='CDS Index' and                                      $effectiveDate/fpml:unadjustedDate">
            <xsl:variable name="effDateYear" select="substring($effectiveDate/fpml:unadjustedDate, 1, 4)"/>
            <xsl:variable name="termDateYear" select="substring($generalTerms/fpml:scheduledTerminationDate/fpml:adjustableDate/fpml:unadjustedDate, 1, 4)"/>
            <xsl:variable name="effDateMonth" select="substring($effectiveDate/fpml:unadjustedDate, 6, 2)"/>
            <xsl:variable name="termDateMonth" select="substring($generalTerms/fpml:scheduledTerminationDate/fpml:adjustableDate/fpml:unadjustedDate, 6, 2)"/>
            <xsl:variable name="termInMonths" select="string(                                               (                                               (number($termDateYear) -                                                number($effDateYear)) * 12) +                                                number($termDateMonth) -                                               number($effDateMonth))"/>
            <!-- The standard CDX index terms are 1,2,3,4,5,7 and 10 years. Round down to the nearest term -->
            <xsl:choose>
              <xsl:when test="number($termInMonths)&gt;=120">10Y</xsl:when>
              <xsl:when test="number($termInMonths)&gt;=84">7Y</xsl:when>
              <xsl:when test="number($termInMonths)&gt;=60">5Y</xsl:when>
              <xsl:when test="number($termInMonths)&gt;=48">4Y</xsl:when>
              <xsl:when test="number($termInMonths)&gt;=36">3Y</xsl:when>
              <xsl:when test="number($termInMonths)&gt;=24">2Y</xsl:when>
              <xsl:otherwise>1Y</xsl:otherwise>
            </xsl:choose>
          </xsl:when>
          <xsl:otherwise>
            <xsl:call-template name="calculateTenor">
              <xsl:with-param name="startDate" select="$effectiveDate/fpml:unadjustedDate"/>
              <xsl:with-param name="endDate" select="$generalTerms/fpml:scheduledTerminationDate/fpml:adjustableDate/fpml:unadjustedDate"/>
            </xsl:call-template>
          </xsl:otherwise>
        </xsl:choose>
      </Tenor>
      <StartDate>
        <xsl:call-template name="formatDate">
          <xsl:with-param name="date" select="$effectiveDate/fpml:unadjustedDate"/>
        </xsl:call-template>
      </StartDate>
      <FirstFixedPeriodStartDate/>
      <FirstFloatPeriodStartDate/>
      <FirstFloatPeriodStartDate_2/>
      <EndDate>
        <xsl:variable name="endDate">
          <xsl:call-template name="formatDate">
            <xsl:with-param name="date" select="$generalTerms/fpml:scheduledTerminationDate/fpml:adjustableDate/fpml:unadjustedDate"/>
          </xsl:call-template>
        </xsl:variable>
        <xsl:value-of select="$endDate"/>
      </EndDate>
      <FixedPaymentFreq>
        <xsl:if test="$productType='CDS' or                                $productType='CDS Matrix' or                               $productType='CDS Master'">
          <xsl:for-each select="$periodicPayment/fpml:paymentFrequency">
            <xsl:value-of select="concat(fpml:periodMultiplier, fpml:period)"/>
          </xsl:for-each>
        </xsl:if>
      </FixedPaymentFreq>
      <FixedPaymentFreq_2/>
      <FloatPaymentFreq/>
      <FloatPaymentFreq_2/>
      <FloatRollFreq/>
      <FloatRollFreq_2/>
      <RollsType>
        <xsl:if test="$productType='CDS' or $productType='CDS Matrix' or $productType='CDS Master'">
          <xsl:variable name="rollConvention" select="$periodicPayment/fpml:rollConvention"/>
          <xsl:variable name="termDateMMDD" select="substring($generalTerms/fpml:scheduledTerminationDate/fpml:adjustableDate/fpml:unadjustedDate,6,5)"/>
          <xsl:choose>
            <xsl:when test="($rollConvention='20' and ($termDateMMDD='03-20' or $termDateMMDD='06-20' or $termDateMMDD='09-20' or $termDateMMDD='12-20') and not($periodicPayment/fpml:lastRegularPaymentDate)) or not($periodicPayment)">Standard</xsl:when>
            <xsl:otherwise>Custom</xsl:otherwise>
          </xsl:choose>
        </xsl:if>
      </RollsType>
      <RollsMethod/>
      <RollDay>
        <xsl:if test="$productType='CDS' or $productType='CDS Matrix' or $productType='CDS Master'">
          <xsl:value-of select="$periodicPayment/fpml:rollConvention"/>
        </xsl:if>
      </RollDay>
      <MonthEndRolls>
        <xsl:if test="$productType='CDS' or $productType='CDS Matrix' or $productType='CDS Master'">
          <xsl:variable name="rollConvention" select="$periodicPayment/fpml:rollConvention"/>
          <xsl:value-of select="boolean($rollConvention='EOM')"/>
        </xsl:if>
      </MonthEndRolls>
      <FirstPeriodStartDate>
        <xsl:if test="($productType='CDS Matrix' or $productType='CDS Master') and $periodicPayment/fpml:firstPeriodStartDate">
          <xsl:call-template name="formatDate">
            <xsl:with-param name="date" select="$periodicPayment/fpml:firstPeriodStartDate"/>
          </xsl:call-template>
        </xsl:if>
      </FirstPeriodStartDate>
      <FirstPaymentDate>
        <xsl:if test="($productType='CDS' or $productType='CDS Matrix' or $productType='CDS Master') and $periodicPayment/fpml:firstPaymentDate">
          <xsl:call-template name="formatDate">
            <xsl:with-param name="date" select="$periodicPayment/fpml:firstPaymentDate"/>
          </xsl:call-template>
        </xsl:if>
      </FirstPaymentDate>
      <LastRegularPaymentDate>
        <xsl:if test="($productType='CDS' or $productType='CDS Matrix' or $productType='CDS Master') and $periodicPayment/fpml:lastRegularPaymentDate">
          <xsl:call-template name="formatDate">
            <xsl:with-param name="date" select="$periodicPayment/fpml:lastRegularPaymentDate"/>
          </xsl:call-template>
        </xsl:if>
      </LastRegularPaymentDate>
      <FixedRate>
        <xsl:value-of select="$periodicPayment/                                         fpml:fixedAmountCalculation/                                         fpml:fixedRate"/>
      </FixedRate>
      <FixedRate_2/>
      <initialPoints>
          <xsl:if test="($productType='CDS Matrix' and $swTradeHeader/fpml:swClientClearing = 'true') or $productType='CDS Master'">
          <xsl:value-of select="$feeLeg/fpml:initialPoints"/>
        </xsl:if>
      </initialPoints>
      <quotationStyle>
          <xsl:if test="($productType='CDS Matrix' and $swTradeHeader/fpml:swClientClearing = 'true') or $productType='CDS Master'">
          <xsl:value-of select="$feeLeg/fpml:quotationStyle"/>
        </xsl:if>
      </quotationStyle>
      <RecoveryRate>
        <xsl:if test="$productType='CDS Matrix'">
          <xsl:value-of select="$cashSettlementTerms/fpml:recoveryFactor"/>
        </xsl:if>
      </RecoveryRate>
      <FixedSettlement>
        <xsl:if test="$productType='CDS Matrix'">
          <xsl:value-of select="$cashSettlementTerms/fpml:fixedSettlement"/>
        </xsl:if>
      </FixedSettlement>
      <Currency>
        <xsl:if test="$productType='CDS' or $productType='CDS Matrix' or $productType='CDS Index' or $productType='CDS Master'">
          <xsl:value-of select="$protectionTerms/fpml:calculationAmount/fpml:currency"/>
        </xsl:if>
      </Currency>
      <Currency_2/>
      <Notional>
        <xsl:if test="$productType='CDS' or $productType='CDS Matrix' or $productType='CDS Index' or $productType='CDS Master'">
          <xsl:value-of select="$protectionTerms/fpml:calculationAmount/fpml:amount"/>
        </xsl:if>
      </Notional>
      <Notional_2/>
      <InitialNotional/>
      <FixedAmount/>
      <FixedAmountCurrency/>
      <FixedDayBasis/>
      <FloatDayBasis/>
      <FloatDayBasis_2/>
      <FixedConvention/>
      <FixedCalcPeriodDatesConvention/>
      <FixedTerminationDateConvention/>
      <FloatConvention/>
      <FloatCalcPeriodDatesConvention/>
      <FloatTerminationDateConvention/>
      <FloatConvention_2/>
      <FloatTerminationDateConvention_2/>
      <FloatingRateIndex/>
      <FloatingRateIndex_2/>
      <InflationLag/>
      <IndexSource/>
      <InterpolationMethod/>
      <InitialIndexLevel/>
      <RelatedBond/>
      <IndexTenor1/>
      <IndexTenor1_2/>
      <LinearInterpolation/>
      <LinearInterpolation_2/>
      <IndexTenor2/>
      <IndexTenor2_2/>
      <InitialInterpolationIndex/>
      <InitialInterpolationIndex_2/>
      <SpreadOverIndex/>
      <SpreadOverIndex_2/>
      <FirstFixingRate/>
      <FirstFixingRate_2/>
      <FixingDaysOffset/>
      <FixingDaysOffset_2/>
      <FixingHolidayCentres/>
      <FixingHolidayCentres_2/>
      <ResetInArrears/>
      <ResetInArrears_2/>
      <FirstFixingDifferent/>
      <FirstFixingDifferent_2/>
      <FirstFixingDaysOffset/>
      <FirstFixingDaysOffset_2/>
      <FirstFixingHolidayCentres/>
      <FirstFixingHolidayCentres_2/>
      <PaymentHolidayCentres/>
      <PaymentHolidayCentres_2/>
      <PaymentLag/>
      <PaymentLag_2/>
      <RollHolidayCentres/>
      <RollHolidayCentres_2/>
      <AdjustFixedStartDate/>
      <AdjustFloatStartDate/>
      <AdjustFloatStartDate_2/>
      <AdjustRollEnd/>
      <AdjustFloatRollEnd/>
			<AdjustFloatRollEnd_2/>
      <AdjustFixedFinalRollEnd/>
      <AdjustFinalRollEnd/>
      <AdjustFinalRollEnd_2/>
      <CompoundingMethod/>
      <CompoundingMethod_2/>
      <AveragingMethod/>
      <AveragingMethod_2/>
      <FloatingRateMultiplier/>
      <FloatingRateMultiplier_2/>
      <DesignatedMaturity/>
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
      <CalculationPeriodDays/>
      <FraDiscounting/>
      <HasBreak/>
      <BreakFromSwap/>
      <BreakOverride/>
      <BreakCalculationMethod/>
      <BreakFirstDateTenor/>
      <BreakFrequency/>
      <BreakOptionA/>
      <BreakDate/>
      <BreakExpirationDate/>
      <BreakEarliestTime/>
      <BreakLatestTime/>
      <BreakCalcAgentA/>
      <BreakExpiryTime/>
      <BreakCashSettleCcy/>
      <BreakLocation/>
      <BreakHolidayCentre/>
      <BreakSettlement/>
      <BreakValuationDate/>
      <BreakValuationTime/>
      <BreakSource/>
      <BreakReferenceBanks/>
      <BreakQuotation/>
      <ExchangeUnderlying/>
      <SwapSpread/>
      <BondId1/>
      <BondName1/>
      <BondAmount1/>
      <BondPrice1/>
      <BondId2/>
      <BondName2/>
      <BondAmount2/>
      <BondPrice2/>
      <StubAt>
        <xsl:if test="$productType='CDS' or $productType='CDS Matrix' or $productType='CDS Master'">
          <xsl:choose>
            <xsl:when test="$periodicPayment/fpml:lastRegularPaymentDate">End</xsl:when>
            <xsl:otherwise>Start</xsl:otherwise>
          </xsl:choose>
        </xsl:if>
      </StubAt>
      <FixedStub/>
      <FloatStub/>
      <FloatStub_2/>
      <FrontAndBackStubs/>
      <FixedBackStub/>
      <FloatBackStub/>
      <BackStubIndexTenor1/>
      <BackStubIndexTenor2/>
      <BackStubLinearInterpolation/>
      <BackStubInitialInterpIndex/>
      <FirstFixedRegPdStartDate/>
      <FirstFloatRegPdStartDate/>
      <LastFixedRegPdEndDate/>
      <LastFloatRegPdEndDate/>
      <MasterAgreement>
        <xsl:value-of select="$documentation/fpml:masterAgreement/fpml:masterAgreementType"/>
      </MasterAgreement>
      <ManualConfirm>
        <xsl:value-of select="$swTradeHeader/fpml:swManualConfirmationRequired"/>
      </ManualConfirm>
      <NovationExecution>
        <xsl:value-of select="$swTradeHeader/fpml:swNovationExecution"/>
      </NovationExecution>
      <ExclFromClearing>
        <xsl:value-of select="$swTradeHeader/fpml:swClearingNotRequired"/>
      </ExclFromClearing>
      <NonStdSettlInst/>
      <Normalised/>
      <DataMigrationId/>
      <NormalisedStubLength/>
      <ClientClearing>
        <xsl:value-of select="$swTradeHeader/fpml:swClientClearing"/>
      </ClientClearing>
      <AutoSendForClearing>
        <xsl:value-of select="$swTradeHeader/fpml:swAutoSendForClearing"/>
      </AutoSendForClearing>
      <!-- CB SSD Reporting-->
      <CBClearedTimestamp>
          <xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swCBClearedTimestamp"/>
      </CBClearedTimestamp>
      <CBTradeType>
          <xsl:value-of select="/fpml:SWDML/fpml:swLongFormTrade//fpml:swStructuredTradeDetails/fpml:swExtendedTradeDetails/fpml:swTradeHeader/fpml:swCBTradeType"/>
      </CBTradeType>
			<!-- mandatory clearing -->
			<JFSAMandatoryClearingIndicator/>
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
        <xsl:value-of select="$swTradeHeader/fpml:swClearingHouse/fpml:partyId"/>
      </ClearingHouseId>
      <ClearingBrokerId>
        <xsl:value-of select="$swTradeHeader/fpml:swClearingBroker/fpml:partyId"/>
      </ClearingBrokerId>
      <xsl:if test="$productType='CDS Index' or $productType='CDS Matrix' or $productType='CDS Master'">
        <OriginatingEvent>
          <xsl:value-of select="$swTradeHeader/fpml:swOriginatingEvent"/>
        </OriginatingEvent>
        <OriginatingTradeId>
          <xsl:value-of select="$swTradeHeader/fpml:swOriginatingTradeId"/>
        </OriginatingTradeId>
      </xsl:if>  
	  <BackLoadingFlag/>
      <Novation>
        <xsl:value-of select="boolean($swLongFormTrade//fpml:novation)"/>
      </Novation>
      <xsl:variable name="tradeNotional" select="$protectionTerms/fpml:calculationAmount/fpml:amount"/>
      <xsl:variable name="novatedAmount">
        <xsl:choose>
          <xsl:when test="$swLongFormTrade/fpml:novation/fpml:novatedAmount/fpml:amount">
            <xsl:value-of select="$swLongFormTrade/fpml:novation/fpml:novatedAmount/fpml:amount"/>
          </xsl:when>
          <xsl:otherwise>
            <xsl:value-of select="$tradeNotional"/>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:variable>
      <PartialNovation>
        <xsl:if test="$swLongFormTrade//fpml:novation/fpml:swPartialNovationIndicator">
          <xsl:value-of select="boolean($swLongFormTrade//fpml:novation/fpml:swPartialNovationIndicator = 'true')"/>
        </xsl:if>
      </PartialNovation>
      <FourWayNovation>
        <xsl:choose>
          <xsl:when test="$swLongFormTrade//fpml:novation">
            <xsl:value-of select="boolean($swLongFormTrade//fpml:novation/fpml:otherRemainingParty)"/>
          </xsl:when>
          <xsl:otherwise/>
        </xsl:choose>
      </FourWayNovation>
      <NovationTradeDate>
        <xsl:choose>
          <xsl:when test="$swLongFormTrade//fpml:novation">
            <xsl:call-template name="formatDate">
              <xsl:with-param name="date" select="$swLongFormTrade//fpml:novation/fpml:novationTradeDate"/>
            </xsl:call-template>
          </xsl:when>
          <xsl:otherwise/>
        </xsl:choose>
      </NovationTradeDate>
      <NovationDate>
        <xsl:choose>
          <xsl:when test="$swLongFormTrade//fpml:novation">
            <xsl:call-template name="formatDate">
              <xsl:with-param name="date" select="$swLongFormTrade//fpml:novation/fpml:novationDate"/>
            </xsl:call-template>
          </xsl:when>
          <xsl:otherwise/>
        </xsl:choose>
      </NovationDate>
      <NovatedAmount>
        <xsl:value-of select="$novatedAmount"/>
      </NovatedAmount>
      <NovatedAmount_2/>
      <NovatedCurrency/>
      <NovatedCurrency_2/>
      <NovatedFV/>
      <FullFirstCalculationPeriod>
        <xsl:value-of select="$swLongFormTrade//fpml:novation/fpml:fullFirstCalculationPeriod"/>
      </FullFirstCalculationPeriod>
      <NonReliance>
        <xsl:if test="$swLongFormTrade//fpml:novation">
          <xsl:value-of select="boolean($swLongFormTrade//fpml:novation/fpml:nonReliance)"/>
        </xsl:if>
      </NonReliance>
      <PreserveEarlyTerminationProvision/>
      <CopyPremiumToNewTrade/>
      <IntendedClearingHouse>
        <xsl:if test="$productType='CDS Index' or $productType='CDS Matrix'">
          <xsl:value-of select="$swTradeHeader/fpml:swClearingHouse/fpml:partyId"/>
        </xsl:if>  
      </IntendedClearingHouse> 
      <!-- Additional Payments -->
      <xsl:if test="$swLongFormTrade and $productType='CDS Index'">
        <xsl:apply-templates select="$swExtendedTradeDetails/fpml:additionalPayment"/>
      </xsl:if>
      <!-- Novation Fee <payment> element is the same as the additionalPayment structure, however the paymenType is fixed to "Novation" -->
      <xsl:if test="$swLongFormTrade/fpml:novation/fpml:payment">
        <xsl:apply-templates select="$swLongFormTrade/fpml:novation/fpml:payment"/>
      </xsl:if>
      <OptionStyle/>
      <OptionType/>
      <OptionExpirationDate/>
      <OptionExpirationDateConvention/>
      <OptionHolidayCenters/>
      <OptionEarliestTime/>
      <OptionEarliestTimeHolidayCentre/>
      <OptionExpiryTime/>
      <OptionExpiryTimeHolidayCentre/>
      <OptionSpecificExpiryTime/>
      <OptionLocation/>
      <OptionCalcAgent/>
      <OptionAutomaticExercise/>
      <OptionThreshold/>
      <ManualExercise/>
      <OptionWrittenExerciseConf/>
      <PremiumAmount/>
      <PremiumCurrency/>
      <PremiumPaymentDate/>
      <PremiumHolidayCentres/>
      <Strike/>
      <StrikeCurrency/>
      <StrikePercentage/>
      <StrikeDate/>
      <OptionSettlement/>
      <OptionCashSettlementValuationTime/>
      <OptionSpecificValuationTime/>
      <OptionCashSettlementValuationDate/>
      <OptionCashSettlementPaymentDate/>
      <OptionCashSettlementMethod/>
      <OptionCashSettlementQuotationRate/>
      <OptionCashSettlementRateSource/>
      <OptionCashSettlementReferenceBanks/>
      <ClearedPhysicalSettlement/>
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
      <!-- CDS elements -->
      <DocsType>
        <xsl:if test="$productType='CDS' or $productType='CDS Index'">
          <xsl:choose>
            <xsl:when test="$documentation/fpml:masterConfirmation/fpml:masterConfirmationType">
              <xsl:value-of select="$documentation/fpml:masterConfirmation/fpml:masterConfirmationType"/>
            </xsl:when>
            <xsl:when test="$documentation/fpml:contractualTermsSupplement/fpml:type">
              <xsl:value-of select="$documentation/fpml:contractualTermsSupplement/fpml:type"/>
            </xsl:when>
            <xsl:otherwise>???</xsl:otherwise>
          </xsl:choose>
        </xsl:if>
        <xsl:if test="$productType='CDS Master'">
          <xsl:variable name="docsType" select="string($documentation/fpml:masterConfirmation/fpml:masterConfirmationType)"/>
          <xsl:choose>
            <xsl:when test="$docsType='ISDA2003StandardCreditNorthAmerican'">Standard North American Corporate</xsl:when>
            <xsl:when test="$docsType='ISDA2003CreditNorthAmerican'">North American Corporate</xsl:when>
            <xsl:when test="$docsType='ISDA2003CreditEuropean'">European Corporate</xsl:when>
            <xsl:when test="$docsType='ISDA2003StandardCreditEuropean'">Standard European Corporate</xsl:when>
            <xsl:when test="$docsType='ISDA2003CreditAustraliaNewZealand'">Australia and New Zealand Corporate</xsl:when>
            <xsl:when test="$docsType='ISDA2003StandardCreditAustraliaNewZealand'">Standard Australia and New Zealand Corporate</xsl:when>
            <xsl:when test="$docsType='ISDA2003CreditJapan'">Japan Corporate</xsl:when>
            <xsl:when test="$docsType='ISDA2003StandardCreditJapan'">Standard Japan Corporate</xsl:when>
            <xsl:when test="$docsType='ISDA2003CreditSingapore'">Singapore Corporate</xsl:when>
            <xsl:when test="$docsType='ISDA2003StandardCreditSingapore'">Standard Singapore Corporate</xsl:when>
            <xsl:when test="$docsType='ISDA2003CreditAsia'">Asia Corporate</xsl:when>
            <xsl:when test="$docsType='ISDA2003StandardCreditAsia'">Standard Asia Corporate</xsl:when>
            <xsl:when test="$docsType='ISDA2004CreditSovereignAsia'">Asia Sovereign</xsl:when>
            <xsl:when test="$docsType='ISDA2004StandardCreditSovereignAsia'">Standard Asia Sovereign</xsl:when>
            <xsl:when test="$docsType='ISDA2004CreditSovereignEmergingEuropeanAndMiddleEastern'">Emerging European and Middle Eastern Sovereign</xsl:when>
            <xsl:when test="$docsType='ISDA2004StandardCreditSovereignEmergingEuropeanAndMiddleEastern'">Standard Emerging European and Middle Eastern Sovereign</xsl:when>
            <xsl:when test="$docsType='ISDA2004CreditSovereignJapan'">Japan Sovereign</xsl:when>
            <xsl:when test="$docsType='ISDA2004StandardCreditSovereignJapan'">Standard Japan Sovereign</xsl:when>
            <xsl:when test="$docsType='ISDA2004CreditSovereignLatinAmerican'">Latin America Sovereign</xsl:when>
            <xsl:when test="$docsType='ISDA2004StandardCreditSovereignLatinAmerican'">Standard Latin America Sovereign</xsl:when>
            <xsl:when test="$docsType='ISDA2004CreditSovereignWesternEuropean'">Western European Sovereign</xsl:when>
            <xsl:when test="$docsType='ISDA2004StandardCreditSovereignWesternEuropean'">Standard Western European Sovereign</xsl:when>
            <xsl:when test="$docsType='StandardUSMunicipalFullFaithAndCredit'">Standard US Municipal Full Faith And Credit</xsl:when>
            <xsl:when test="$docsType='StandardUSMunicipalGeneralFund'">Standard US Municipal General Fund</xsl:when>
            <xsl:when test="$docsType='StandardUSMunicipalRevenue'">Standard US Municipal Revenue</xsl:when>
            <xsl:otherwise>
              <xsl:value-of select="$docsType"/>
            </xsl:otherwise>
          </xsl:choose>
        </xsl:if>
        <xsl:if test="$productType='CDS Matrix'">
          <xsl:variable name="docsType" select="string($documentation/fpml:contractualMatrix/fpml:matrixTerm)"/>
          <xsl:choose>
            <xsl:when test="$docsType='StandardNorthAmericanCorporate'">Standard North American Corporate</xsl:when>
            <xsl:when test="$docsType='NorthAmericanCorporate'">North American Corporate</xsl:when>
            <xsl:when test="$docsType='EuropeanCorporate'">European Corporate</xsl:when>
            <xsl:when test="$docsType='StandardEuropeanCorporate'">Standard European Corporate</xsl:when>
            <xsl:when test="$docsType='AustraliaCorporate'">Australia Corporate</xsl:when>
            <xsl:when test="$docsType='StandardAustraliaCorporate'">Standard Australia Corporate</xsl:when>
            <xsl:when test="$docsType='NewZealandCorporate'">New Zealand Corporate</xsl:when>
            <xsl:when test="$docsType='StandardNewZealandCorporate'">Standard New Zealand Corporate</xsl:when>
            <xsl:when test="$docsType='JapanCorporate'">Japan Corporate</xsl:when>
            <xsl:when test="$docsType='StandardJapanCorporate'">Standard Japan Corporate</xsl:when>
            <xsl:when test="$docsType='SingaporeCorporate'">Singapore Corporate</xsl:when>
            <xsl:when test="$docsType='StandardSingaporeCorporate'">Standard Singapore Corporate</xsl:when>
            <xsl:when test="$docsType='AsiaCorporate'">Asia Corporate</xsl:when>
            <xsl:when test="$docsType='StandardAsiaCorporate'">Standard Asia Corporate</xsl:when>
            <xsl:when test="$docsType='SubordinatedEuropeanInsuranceCorporate'">Subordinated European Insurance Corporate</xsl:when>
            <xsl:when test="$docsType='StandardSubordinatedEuropeanInsuranceCorporate'">Standard Subordinated European Insurance Corporate</xsl:when>
            <xsl:when test="$docsType='EmergingEuropeanCorporate'">Emerging European Corporate</xsl:when>
            <xsl:when test="$docsType='StandardEmergingEuropeanCorporate'">Standard Emerging European Corporate</xsl:when>
            <xsl:when test="$docsType='EmergingEuropeanCorporateLPN'">Emerging European Corporate LPN</xsl:when>
            <xsl:when test="$docsType='StandardEmergingEuropeanCorporateLPN'">Standard Emerging European Corporate LPN</xsl:when>
            <xsl:when test="$docsType='LatinAmericaCorporate'">Latin America Corporate</xsl:when>
            <xsl:when test="$docsType='LatinAmericaCorporateBond'">Latin America Corporate B</xsl:when>
            <xsl:when test="$docsType='StandardLatinAmericaCorporateBond'">Standard Latin America Corporate B</xsl:when>
            <xsl:when test="$docsType='LatinAmericaCorporateBondOrLoan'">Latin America Corporate BL</xsl:when>
            <xsl:when test="$docsType='StandardLatinAmericaCorporateBondOrLoan'">Standard Latin America Corporate BL</xsl:when>
            <xsl:when test="$docsType='AsiaSovereign'">Asia Sovereign</xsl:when>
            <xsl:when test="$docsType='StandardAsiaSovereign'">Standard Asia Sovereign</xsl:when>
            <xsl:when test="$docsType='EmergingEuropeanAndMiddleEasternSovereign'">Emerging European and Middle Eastern Sovereign</xsl:when>
            <xsl:when test="$docsType='StandardEmergingEuropeanAndMiddleEasternSovereign'">Standard Emerging European and Middle Eastern Sovereign</xsl:when>
            <xsl:when test="$docsType='JapanSovereign'">Japan Sovereign</xsl:when>
            <xsl:when test="$docsType='StandardJapanSovereign'">Standard Japan Sovereign</xsl:when>
            <xsl:when test="$docsType='AustraliaSovereign'">Australia Sovereign</xsl:when>
            <xsl:when test="$docsType='StandardAustraliaSovereign'">Standard Australia Sovereign</xsl:when>
            <xsl:when test="$docsType='NewZealandSovereign'">New Zealand Sovereign</xsl:when>
            <xsl:when test="$docsType='StandardNewZealandSovereign'">Standard New Zealand Sovereign</xsl:when>
            <xsl:when test="$docsType='SingaporeSovereign'">Singapore Sovereign</xsl:when>
            <xsl:when test="$docsType='StandardSingaporeSovereign'">Standard Singapore Sovereign</xsl:when>
            <xsl:when test="$docsType='LatinAmericaSovereign'">Latin America Sovereign</xsl:when>
            <xsl:when test="$docsType='StandardLatinAmericaSovereign'">Standard Latin America Sovereign</xsl:when>
            <xsl:when test="$docsType='WesternEuropeanSovereign'">Western European Sovereign</xsl:when>
            <xsl:when test="$docsType='StandardWesternEuropeanSovereign'">Standard Western European Sovereign</xsl:when>
            <xsl:when test="$docsType='StandardUSMunicipalFullFaithAndCredit'">Standard US Municipal Full Faith And Credit</xsl:when>
            <xsl:when test="$docsType='StandardUSMunicipalGeneralFund'">Standard US Municipal General Fund</xsl:when>
            <xsl:when test="$docsType='StandardUSMunicipalRevenue'">Standard US Municipal Revenue</xsl:when>
            <xsl:when test="$docsType='USMunicipalFullFaithAndCredit'">US Municipal Full Faith And Credit</xsl:when>
            <xsl:when test="$docsType='USMunicipalGeneralFund'">US Municipal General Fund</xsl:when>
            <xsl:when test="$docsType='USMunicipalRevenue'">US Municipal Revenue</xsl:when>
            <xsl:when test="$docsType='SukukCorporate'">Sukuk Corporate</xsl:when>
            <xsl:when test="$docsType='StandardSukukCorporate'">Standard Sukuk Corporate</xsl:when>
            <xsl:when test="$docsType='SukukSovereign'">Sukuk Sovereign</xsl:when>
            <xsl:when test="$docsType='StandardSukukSovereign'">Standard Sukuk Sovereign</xsl:when>
            <xsl:otherwise>
              <xsl:value-of select="$docsType"/>
            </xsl:otherwise>
          </xsl:choose>
        </xsl:if>
      </DocsType>
      <DocsSubType/>
      <ContractualDefinitions/>
      <ContractualSupplement>
        <xsl:variable name="contrSupp" select="$documentation/fpml:contractualSupplement"/>
        <xsl:choose>
          <xsl:when test="count($contrSupp) = 0"/>
          <xsl:when test="count($contrSupp) = 1">
            <xsl:value-of select="$contrSupp"/>
          </xsl:when>
          <xsl:otherwise>
            <xsl:for-each select="$contrSupp">
              <xsl:value-of select="concat(., ';')"/>
            </xsl:for-each>
          </xsl:otherwise>
        </xsl:choose>
      </ContractualSupplement>
      <CanadianSupplement/>
      <ExchangeTradedContractNearest/>
      <RestructuringCreditEvent>
        <xsl:if test="$productType='CDS Matrix' or $productType='CDS Master'">
          <xsl:value-of select="boolean($protectionTerms/fpml:creditEvents/fpml:restructuring)"/>
        </xsl:if>
      </RestructuringCreditEvent>
      <CalculationAgentCity>
        <!-- Do we really case what the coding scheme is - that's a job for validation. -->
        <xsl:value-of select="$trade/fpml:calculationAgentBusinessCenter"/>
      </CalculationAgentCity>
      <RefEntName>
        <xsl:if test="$productType='CDS' or $productType='CDS Matrix' or $productType='CDS Master'">
          <xsl:value-of select="$referenceInformation/fpml:referenceEntity/fpml:entityName"/>
        </xsl:if>
      </RefEntName>
      <RefEntStdId>
        <xsl:if test="$productType='CDS' or $productType='CDS Matrix' or $productType='CDS Master'">
          <!-- Validation stylesheet tests for correct Scheme URI so we can assume it's a RED entity code in the entityId field -->
          <xsl:variable name="entityCLIP" select="string($referenceInformation/fpml:referenceEntity/fpml:entityId)"/>
          <xsl:value-of select="translate($entityCLIP,'abcdefghijklmnopqrstuvwxyz','ABCDEFGHIJKLMNOPQRSTUVWXYZ')"/>
        </xsl:if>
      </RefEntStdId>
      <REROPairStdId>
        <xsl:if test="$productType='CDS' or $productType='CDS Matrix' or $productType='CDS Master'">
          <xsl:variable name="pairCLIP" select="string($bond/fpml:instrumentId[@instrumentIdScheme='http://www.fpml.org/spec/2003/instrument-id-RED-pair-1-0'])"/>
          <xsl:value-of select="translate($pairCLIP,'abcdefghijklmnopqrstuvwxyz','ABCDEFGHIJKLMNOPQRSTUVWXYZ')"/>
        </xsl:if>
      </REROPairStdId>
      <RefOblRERole>
        <xsl:if test="$productType='CDS' or $productType='CDS Matrix' or $productType='CDS Master'">
          <xsl:choose>
            <xsl:when test="$referenceObligation/fpml:primaryObligorReference">I</xsl:when>
            <xsl:when test="$referenceObligation/fpml:guarantorReference">G</xsl:when>
            <xsl:otherwise/>
          </xsl:choose>
        </xsl:if>
      </RefOblRERole>
      <xsl:variable name="isin" select="$underlyerInstrumentId[@instrumentIdScheme='http://www.fpml.org/spec/2002/instrument-id-ISIN-1-0']"/>
      <xsl:variable name="cusip" select="$underlyerInstrumentId[@instrumentIdScheme='http://www.fpml.org/spec/2002/instrument-id-CUSIP-1-0']"/>
      <RefOblSecurityIdType>
        <xsl:if test="$referenceObligation and                                ($productType='CDS' or                               $productType='CDS Matrix' or                                $productType='CDS Master')">
          <xsl:choose>
            <!-- select ISIN if present. If ISIN is not present select CUSIP -->
            <xsl:when test="$isin">ISIN</xsl:when>
            <xsl:when test="$cusip">CUSIP</xsl:when>
            <!--            <xsl:otherwise>???</xsl:otherwise> -->
          </xsl:choose>
        </xsl:if>
      </RefOblSecurityIdType>
      <RefOblSecurityId>
        <xsl:if test="$referenceObligation">
          <xsl:choose>
            <!-- Capture the ISIN -->
            <xsl:when test="$isin">
              <xsl:value-of select="translate($isin,'abcdefghijklmnopqrstuvwxyz','ABCDEFGHIJKLMNOPQRSTUVWXYZ')"/>
            </xsl:when>
            <!-- Capture the CUSIP -->
            <xsl:when test="$cusip">
              <xsl:value-of select="translate($cusip,'abcdefghijklmnopqrstuvwxyz','ABCDEFGHIJKLMNOPQRSTUVWXYZ')"/>
            </xsl:when>
            <!--            <xsl:otherwise>???</xsl:otherwise> -->
          </xsl:choose>
        </xsl:if>
      </RefOblSecurityId>
      <BloombergID>
        <xsl:choose>
          <xsl:when test="$underlyerInstrumentId[@instrumentIdScheme='http://www.fpml.org/spec/2002/instrument-id-Bloomberg']">
            <xsl:value-of select="$underlyerInstrumentId[@instrumentIdScheme='http://www.fpml.org/spec/2002/instrument-id-Bloomberg']"/>
          </xsl:when>
          <xsl:when test="$referenceInformation/fpml:referenceEntity/fpml:entityId[@entityIdScheme='http://www.fpml.org/spec/2003/entity-id-Bloomberg']">
            <xsl:value-of select="$referenceInformation/fpml:referenceEntity/fpml:entityId[@entityIdScheme='http://www.fpml.org/spec/2003/entity-id-Bloomberg']"/>
          </xsl:when>
        </xsl:choose>
      </BloombergID>
      <RefOblMaturity>
        <xsl:if test="$referenceObligation and                                ($productType='CDS' or                                $productType='CDS Matrix' or                               $productType='CDS Master')">
          <xsl:choose>
            <xsl:when test="$bond/fpml:maturity">
              <xsl:call-template name="formatDate">
                <xsl:with-param name="date" select="$bond/fpml:maturity"/>
              </xsl:call-template>
            </xsl:when>
            <xsl:otherwise/>
          </xsl:choose>
        </xsl:if>
      </RefOblMaturity>
      <RefOblCoupon>
        <xsl:if test="($productType='CDS' or $productType='CDS Matrix' or $productType='CDS Master') and $referenceObligation">
          <xsl:value-of select="$bond/fpml:couponRate"/>
        </xsl:if>
      </RefOblCoupon>
      <RefOblPrimaryObligor>
        <xsl:if test="($productType='CDS' or $productType='CDS Matrix' or $productType='CDS Master') and $referenceObligation">
          <xsl:value-of select="$referenceObligation/fpml:primaryObligor/fpml:entityName"/>
        </xsl:if>
      </RefOblPrimaryObligor>
      <BorrowerNames>
        <xsl:for-each select="$loan/fpml:borrower">
          <xsl:value-of select="fpml:entityName"/>
          <xsl:if test="position()!=count(../fpml:borrower)">; </xsl:if>
        </xsl:for-each>
      </BorrowerNames>
      <FacilityType>
        <xsl:value-of select="$loan/fpml:facilityType"/>
      </FacilityType>
      <CreditAgreementDate>
        <xsl:value-of select="$loan/fpml:creditAgreementDate"/>
      </CreditAgreementDate>
      <IsSecuredList>
        <xsl:value-of select="$referenceInformation/fpml:securedList"/>
      </IsSecuredList>
      <ObligationCategory>
        <xsl:value-of select="$protectionTerms/fpml:obligations/fpml:category"/>
      </ObligationCategory>
      <DesignatedPriority>
        <xsl:value-of select="$protectionTerms/fpml:obligations/fpml:designatedPriority"/>
      </DesignatedPriority>
      <CreditDateAdjustments>
        <Convention>
          <xsl:value-of select="$trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:dateAdjustments/fpml:businessDayConvention"/>
        </Convention>
        <Holidays>
          <xsl:apply-templates select="$trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:dateAdjustments/fpml:businessCenters"/>
        </Holidays>
      </CreditDateAdjustments>
      <OptionalEarlyTermination>
        <xsl:variable name="additionalTerm" select="string($trade//fpml:creditDefaultSwap/fpml:generalTerms/fpml:additionalTerm)"/>
        <xsl:value-of select="boolean($additionalTerm='OptionalEarlyTermination')"/>
      </OptionalEarlyTermination>
      <ReferencePrice>
        <xsl:value-of select="$referenceInformation/fpml:referencePrice"/>
      </ReferencePrice>
      <ReferencePolicy>
        <xsl:value-of select="boolean($referenceInformation/fpml:referencePolicy)"/>
      </ReferencePolicy>
      <PaymentDelay>
        <xsl:value-of select="$feeLeg/fpml:paymentDelay"/>
      </PaymentDelay>
      <StepUpProvision>
        <xsl:value-of select="boolean($floatingAmountEvents/fpml:floatingAmountProvisions/fpml:stepUpProvision)"/>
      </StepUpProvision>
      <WACCapInterestProvision>
        <xsl:value-of select="boolean($floatingAmountEvents/fpml:floatingAmountProvisions/fpml:WACCapInterestProvision)"/>
      </WACCapInterestProvision>
      <InterestShortfallCapIndicator>
        <xsl:value-of select="boolean($floatingAmountEvents/fpml:interestShortfall)"/>
      </InterestShortfallCapIndicator>
      <InterestShortfallCompounding>
        <xsl:value-of select="$floatingAmountEvents/fpml:interestShortfall/fpml:compounding"/>
      </InterestShortfallCompounding>
      <InterestShortfallCapBasis>
        <xsl:value-of select="$floatingAmountEvents/fpml:interestShortfall/fpml:interestShortfallCap"/>
      </InterestShortfallCapBasis>
      <InterestShortfallRateSource>
        <xsl:value-of select="$floatingAmountEvents/fpml:interestShortfall/fpml:rateSource"/>
      </InterestShortfallRateSource>
      <MortgagePaymentFrequency>
        <xsl:value-of select="$mortgage/fpml:paymentFrequency/fpml:periodMultiplier"/>
        <xsl:value-of select="$mortgage/fpml:paymentFrequency/fpml:period"/>
      </MortgagePaymentFrequency>
      <MortgageFinalMaturity>
        <xsl:value-of select="$mortgage/fpml:maturity"/>
      </MortgageFinalMaturity>
      <MortgageOriginalAmount>
        <xsl:value-of select="$mortgage/fpml:originalPrincipalAmount"/>
      </MortgageOriginalAmount>
      <MortgageInitialFactor>
        <xsl:value-of select="$mortgage/fpml:pool/fpml:initialFactor"/>
      </MortgageInitialFactor>
      <MortgageSector>
        <xsl:value-of select="$mortgage/fpml:sector"/>
      </MortgageSector>
      <MortgageInsurer>
        <xsl:value-of select="$mortgage/fpml:insurer/fpml:entityName"/>
      </MortgageInsurer>
      <IndexName>
        <xsl:value-of select="$indexReferenceInformation/fpml:indexName"/>
      </IndexName>
      <IndexId>
        <xsl:value-of select="$indexReferenceInformation/fpml:indexId"/>
      </IndexId>
      <IndexAnnexDate>
        <xsl:value-of select="$indexReferenceInformation/fpml:indexAnnexDate"/>
      </IndexAnnexDate>
      <IndexTradedRate>
        <xsl:if test="($productType='CDS Matrix' and $swTradeHeader/fpml:swClientClearing = 'true') or $productType='CDS Index' or $productType='CDS Master'">
          <xsl:value-of select="$feeLeg/fpml:marketFixedRate"/>
        </xsl:if>
      </IndexTradedRate>
      <UpfrontFee>
        <xsl:value-of select="boolean($feeLeg/fpml:initialPayment)"/>
      </UpfrontFee>
      <UpfrontFeeAmount>
        <xsl:value-of select="$feeLeg/fpml:initialPayment/fpml:paymentAmount/fpml:amount"/>
      </UpfrontFeeAmount>
      <UpfrontFeeDate>
        <xsl:for-each select="$feeLeg/fpml:initialPayment/fpml:adjustablePaymentDate[$productType='CDS Master' or $productType='CDS Matrix' or $productType='CDS Index']">
          <xsl:call-template name="formatDate"/>
        </xsl:for-each>
      </UpfrontFeeDate>
      <UpfrontFeePayer>
        <xsl:if test="$feeLeg/fpml:initialPayment">
          <xsl:variable name="payer" select="string($feeLeg/fpml:initialPayment/fpml:payerPartyReference/@href)"/>
          <xsl:choose>
            <xsl:when test="$payer=$partyA">A</xsl:when>
            <xsl:when test="$payer=$partyB">B</xsl:when>
            <xsl:otherwise>???</xsl:otherwise>
          </xsl:choose>
        </xsl:if>
      </UpfrontFeePayer>
      <AttachmentPoint>
        <xsl:value-of select="$indexReferenceInformation/fpml:tranche/fpml:attachmentPoint"/>
      </AttachmentPoint>
      <ExhaustionPoint>
        <xsl:value-of select="$indexReferenceInformation/fpml:tranche/fpml:exhaustionPoint"/>
      </ExhaustionPoint>
      <PublicationDate>
        <xsl:value-of select="$documentation/fpml:contractualTermsSupplement/fpml:publicationDate"/>
      </PublicationDate>
      <MasterAgreementDate>
        <xsl:value-of select="$documentation/fpml:masterAgreement/fpml:masterAgreementDate"/>
      </MasterAgreementDate>
      <MasterAgreementVersion/>
      <AmendmentTradeDate>
        <xsl:value-of select="$swTradeHeader/fpml:swAmendmentTradeDate"/>
      </AmendmentTradeDate>
      <SettlementCurrency/>
      <ReferenceCurrency/>
      <SettlementRateOption/>
      <NonDeliverable/>
      <FxFixingDate>
        <FxFixingAdjustableDate/>
        <FxFixingPeriod/>
        <FxFixingDayConvention/>
        <FxFixingCentres/>
      </FxFixingDate>
      <SettlementCurrency_2/>
      <ReferenceCurrency_2/>
      <SettlementRateOption_2/>
      <FxFixingDate_2>
        <FxFixingPeriod_2/>
        <FxFixingDayConvention_2/>
        <FxFixingCentres_2/>
      </FxFixingDate_2>
      <OutsideNovationTradeDate/>
      <OutsideNovationNovationDate/>
      <OutsideNovationOutgoingParty/>
      <OutsideNovationIncomingParty/>
      <OutsideNovationRemainingParty/>
      <OutsideNovationFullFirstCalculationPeriod/>
      <xsl:variable name="calcAgentRef" select="string($trade//fpml:calculationAgent/fpml:calculationAgentPartyReference/@href)"/>
      <xsl:variable name="buyerPartyRef" select="string($generalTerms/fpml:buyerPartyReference/@href)"/>
      <CalcAgentA>
        <xsl:choose>
          <xsl:when test="$productType='CDS Matrix'">
            <xsl:choose>
              <xsl:when test="$trade/fpml:calculationAgent/fpml:calculationAgentParty[.='AsSpecifiedInMasterAgreement']">As Specified in Master Agreement</xsl:when>
              <xsl:when test="$calcAgentRef=$buyerPartyRef">Buyer</xsl:when>
              <xsl:otherwise>Seller</xsl:otherwise>
            </xsl:choose>
          </xsl:when>
          <xsl:when test="$productType='CDS Index'">
            <xsl:choose>
              <xsl:when test="$trade/fpml:calculationAgent/fpml:calculationAgentParty[.='AsSpecifiedInMasterAgreement']">As Specified in Master Agreement</xsl:when>
              <xsl:when test="$calcAgentRef=$buyerPartyRef">Buy</xsl:when>
              <xsl:otherwise>Sell</xsl:otherwise>
            </xsl:choose>
          </xsl:when>
        </xsl:choose>
      </CalcAgentA>
      <AmendmentType/>
      <CancellationType/>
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
      <!-- dummy equity tags-->
      <EquityRic/>
      <OptionQuantity/>
      <OptionNumberOfShares/>
      <Price/>
      <PricePerOptionCurrency/>
      <ExchangeLookAlike/>
      <AdjustmentMethod/>
      <!-- MasterConfirmationDate is also used for CDS Index and CDS Master confirmed under MCA instead of STS -->
      <MasterConfirmationDate>
        <xsl:value-of select="$documentation/fpml:masterConfirmation/fpml:masterConfirmationDate"/>
      </MasterConfirmationDate>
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
      <AveragingDateTimes/>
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
      <FixedPeriods/>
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
      <ExitReason/>
      <TransactionDate/>
      <EffectiveDate>
        <xsl:choose>
          <xsl:when test="$swTradeHeader/fpml:swAmendmentEffectiveDate">
            <xsl:value-of select="$swTradeHeader/fpml:swAmendmentEffectiveDate"/>
          </xsl:when>
          <xsl:when test="$swTradeHeader/fpml:swCancellationEffectiveDate">
            <xsl:value-of select="$swTradeHeader/fpml:swCancellationEffectiveDate"/>
          </xsl:when>
          <xsl:otherwise/>
        </xsl:choose>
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
      <NCNovationBlockID>
        <xsl:value-of select="$swExtendedTradeDetails/fpml:swInternalTradeDetails/fpml:swNovationBlockID"/>
      </NCNovationBlockID>
      <NCNCMID>
        <xsl:value-of select="$swExtendedTradeDetails/fpml:swInternalTradeDetails/fpml:tradeId[@tradeIdScheme='NovationConsentId']"/>
      </NCNCMID>
      <NCRPOldTRN/>
      <NCCEqualsCEligible>
        <xsl:value-of select="$swExtendedTradeDetails/fpml:swInternalTradeDetails/fpml:ConsentConfirmationEligible"/>
      </NCCEqualsCEligible>
      <NCSummaryLinkID>
        <xsl:value-of select="$swExtendedTradeDetails/fpml:swInternalTradeDetails/fpml:swSummaryLinkId"/>
      </NCSummaryLinkID>
      <NCORFundId>
        <xsl:if test="fpml:swLongFormTrade//fpml:novation">
          <xsl:value-of select="$party[@id=$partyA]/fpml:account/fpml:accountId"/>
        </xsl:if>
      </NCORFundId>
      <NCORFundName>
        <xsl:if test="fpml:swLongFormTrade//fpml:novation">
          <xsl:value-of select="$party[@id=$partyA]/fpml:account/fpml:accountName"/>
        </xsl:if>
      </NCORFundName>
      <NCRPFundId>
        <xsl:if test="fpml:swLongFormTrade//fpml:novation">
          <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:party[@id=$partyC]/fpml:account/fpml:accountId"/>
        </xsl:if>
      </NCRPFundId>
      <NCRPFundName>
        <xsl:if test="fpml:swLongFormTrade//fpml:novation">
          <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:party[@id=$partyC]/fpml:account/fpml:accountName"/>
        </xsl:if>
      </NCRPFundName>
      <NCEEFundId>
        <xsl:if test="fpml:swLongFormTrade//fpml:novation">
          <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:party[@id=$partyB]/fpml:account/fpml:accountId"/>
        </xsl:if>
      </NCEEFundId>
      <NCEEFundName>
        <xsl:if test="fpml:swLongFormTrade//fpml:novation">
          <xsl:value-of select="fpml:swLongFormTrade/fpml:swStructuredTradeDetails/fpml:FpML/fpml:party[@id=$partyB]/fpml:account/fpml:accountName"/>
        </xsl:if>
      </NCEEFundName>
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
        <Payer>
          <xsl:variable name="payer">
            <xsl:value-of select="fpml:swShortFormTrade/fpml:swIndependentAmount/fpml:payerPartyReference/@href"/>
            <xsl:value-of select="$trade/fpml:collateral/fpml:independentAmount/fpml:payerPartyReference/@href"/>
          </xsl:variable>
          <xsl:choose>
            <xsl:when test="$payer=$partyA">A</xsl:when>
            <xsl:when test="$payer=$partyB">B</xsl:when>
          </xsl:choose>
        </Payer>
        <Currency>
          <xsl:value-of select="fpml:swShortFormTrade/fpml:swIndependentAmount/fpml:paymentAmount/fpml:currency"/>
          <xsl:value-of select="$trade/fpml:collateral/fpml:independentAmount/fpml:paymentDetail/fpml:paymentAmount/fpml:currency"/>
        </Currency>
        <Amount>
          <xsl:value-of select="fpml:swShortFormTrade/fpml:swIndependentAmount/fpml:paymentAmount/fpml:amount"/>
          <xsl:value-of select="$trade/fpml:collateral/fpml:independentAmount/fpml:paymentDetail/fpml:paymentAmount/fpml:amount"/>
        </Amount>
        <!--
                    <IndependentAmountPercentage/>
                -->
        <Date>
          <xsl:value-of select="$trade/fpml:collateral/fpml:independentAmount/fpml:paymentDetail/fpml:adjustablePaymentDate/fpml:unadjustedDate"/>
        </Date>
        <Convention>
          <xsl:value-of select="substring($trade/fpml:collateral/fpml:independentAmount/fpml:paymentDetail/fpml:adjustablePaymentDate/fpml:dateAdjustments/fpml:businessDayConvention,1,4)"/>
        </Convention>
        <Holidays>
          <xsl:apply-templates select="$trade/fpml:collateral/fpml:independentAmount/fpml:paymentDetail/fpml:adjustablePaymentDate/fpml:dateAdjustments/fpml:businessCenters"/>
        </Holidays>
      </IndependentAmount2>
      <NotionalFutureValue/>
      <NotionalSchedule/>
      <SendForPublishing>
        <xsl:value-of select="$swTradeHeader/fpml:swPublishingDetail/fpml:swSendForPublishing"/>
      </SendForPublishing>
      <SubscriberId>
        <xsl:value-of select="$swTradeHeader/fpml:swSubscriber/fpml:partyId"/>
      </SubscriberId>
      <ModifiedEquityDelivery>
        <xsl:value-of select="boolean($generalTerms/fpml:modifiedEquityDelivery)"/>
      </ModifiedEquityDelivery>
      <SettledEntityMatrixSource>
        <xsl:value-of select="$indexReferenceInformation/fpml:settledEntityMatrix/fpml:matrixSource"/>
      </SettledEntityMatrixSource>
      <SettledEntityMatrixDate>
        <xsl:call-template name="formatDate">
          <xsl:with-param name="date" select="$indexReferenceInformation/fpml:settledEntityMatrix/fpml:publicationDate"/>
        </xsl:call-template>
      </SettledEntityMatrixDate>
      <AdditionalTerms>
        <xsl:value-of select="$generalTerms/fpml:additionalTerm[                                                                           @additionalTermScheme = 'http://derivserv.dtcc.com/coding-scheme/additional-term']"/>
      </AdditionalTerms>
      <NovationInitiatedBy/>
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
      <!-- mid market -->
	  <!-- End Mid Market Price Fields -->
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
  
  <xsl:template match="fpml:documentation">
    <xsl:for-each select="fpml:contractualDefinitions">
      <xsl:apply-templates select="."/>
      <xsl:if test="../fpml:contractualDefinitions[last()]!=.">; </xsl:if>
    </xsl:for-each>
  </xsl:template>
  <xsl:template name="months">
    <month num="01">Jan</month>
    <month num="02">Feb</month>
    <month num="03">Mar</month>
    <month num="04">Apr</month>
    <month num="05">May</month>
    <month num="06">Jun</month>
    <month num="07">Jul</month>
    <month num="08">Aug</month>
    <month num="09">Sep</month>
    <month num="10">Oct</month>
    <month num="11">Nov</month>
    <month num="12">Dec</month>
  </xsl:template>
  <xsl:variable name="months" select="document('')/xsl:stylesheet/xsl:template[@name='months']/*"/>
  <xsl:template name="formatDate">
    <xsl:param name="date" select="."/>
    <xsl:if test="$date">
      <xsl:value-of select="concat(                     substring($date, 9, 2), '-',                       $months[@num = substring($date, 6, 2)], '-',                       substring($date, 1, 4))"/>
    </xsl:if>
  </xsl:template>
  <xsl:template name="fpml:swAllocations">
    <xsl:apply-templates select="$swLongFormTrade//fpml:swAllocations/fpml:swAllocation"/>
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
        <!--This determines party reference types.-->
        <xsl:when test="$swLongFormTrade//fpml:swAllocations/fpml:swAllocation/fpml:payerPartyReference">
          <xsl:variable name="PayerRef" select="string(fpml:payerPartyReference/@href)"/>
          <xsl:variable name="ReceiverRef" select="string(fpml:receiverPartyReference/@href)"/>
          <xsl:variable name="PayerBIC" select="string($party[@id=$PayerRef]/fpml:partyId)"/>
          <xsl:variable name="ReceiverBIC" select="string($party[@id=$ReceiverRef]/fpml:partyId)"/>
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
          <xsl:variable name="BuyerBIC" select="string($party[@id=$BuyerRef]/fpml:partyId)"/>
          <xsl:variable name="SellerBIC" select="string($party[@id=$SellerRef]/fpml:partyId)"/>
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
      <xsl:if test="$swLongFormTrade//fpml:swAllocations/fpml:swAllocation/fpml:independentAmount">
        <xsl:apply-templates select="fpml:independentAmount"/>
      </xsl:if>
      <!--
                <xsl:choose>
                <xsl:when test="fpml:swAllocationIndependentAmountPercentage">
                <xsl:apply-templates select="fpml:swAllocationIndependentAmountPercentage"/>
                </xsl:when>
                </xsl:choose>
            -->
      <xsl:if test="$swLongFormTrade/fpml:swAllocations/fpml:swAllocation/fpml:additionalPayment">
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
      <xsl:if test="$swLongFormTrade//fpml:swAllocations/fpml:swAllocation/fpml:swClearingBroker/fpml:partyId">
        <xsl:variable name="clearingbroker" select="string(fpml:swClearingBroker/fpml:partyId)"/>
        <ClearingBrokerId>
          <xsl:value-of select="$clearingbroker"/>
        </ClearingBrokerId>
      </xsl:if>
      <xsl:if test="$swLongFormTrade/fpml:swAllocations/fpml:swAllocation/fpml:swNettingString">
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
  <!--
	<xsl:template match="fpml:swAllocationIndependentAmountPercentage">
        <AllocationIndependentAmountPercentage>
        <xsl:value-of select="//fpml:swLongFormTrade/fpml:swAllocations/fpml:swAllocation/fpml:swAllocationIndependentAmountPercentage"/>
        </AllocationIndependentAmountPercentage>
	</xsl:template>
    -->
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
          <xsl:when test="../fpml:payment">Novation</xsl:when>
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
            <xsl:with-param name="date" select="fpml:paymentDate/fpml:unadjustedDate"/>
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
        <xsl:if test="$swLongFormTrade//fpml:novation">
          <xsl:choose>
            <xsl:when test="$partyE = $partyA">
              <xsl:value-of select="$FpML//fpml:party[@id=$partyF]/fpml:partyId"/>
            </xsl:when>
            <xsl:otherwise>
              <xsl:value-of select="$FpML//fpml:party[@id=$partyE]/fpml:partyId"/>
            </xsl:otherwise>
          </xsl:choose>
        </xsl:if>
      </LegalEntity>
    </AdditionalPayment>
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
  <xsl:template match="fpml:businessCenters">
    <xsl:for-each select="fpml:businessCenter">
      <xsl:value-of select="."/>
      <xsl:if test="../fpml:businessCenter[last()]!=.">; </xsl:if>
    </xsl:for-each>
  </xsl:template>
  <xsl:template name="calculateTenor">
    <xsl:param name="startDate"/>
    <xsl:param name="endDate"/>
    <xsl:variable name="startDateMonth" select="string(number(substring($startDate,6,2)))"/>
    <xsl:variable name="endDateMonth" select="string(number(substring($endDate,6,2)))"/>
    <xsl:variable name="startDateYear" select="string(number(substring($startDate,1,4)))"/>
    <xsl:variable name="endDateYear" select="string(number(substring($endDate,1,4)))"/>
    <xsl:variable name="startDateDay" select="string(number(substring($startDate,9,2)))"/>
    <xsl:variable name="endDateDay" select="string(number(substring($endDate,9,2)))"/>
    <xsl:variable name="rollConvention" select="string($periodicPayment/fpml:rollConvention)"/>
    <xsl:variable name="termDateMMDD" select="string(substring($generalTerms/fpml:scheduledTerminationDate/fpml:adjustableDate/fpml:unadjustedDate,6,5))"/>
    <xsl:variable name="rollType">
      <xsl:choose>
        <xsl:when test="($rollConvention='20' and ($termDateMMDD='03-20' or $termDateMMDD='06-20' or $termDateMMDD='09-20' or $termDateMMDD='12-20') and not($periodicPayment/fpml:lastRegularPaymentDate)) or not($periodicPayment)">Standard</xsl:when>
        <xsl:otherwise>Custom</xsl:otherwise>
      </xsl:choose>
    </xsl:variable>
    <xsl:variable name="tenorMultiplier">
      <xsl:choose>
        <xsl:when test="$startDateDay &gt; $endDateDay">
          <!-- [NOTE] Adjust the tenor to consider days - If the difference in days is not a full month, adjust the tenor by -1 month -->
          <xsl:value-of select="((($endDateYear - $startDateYear)*12) + ($endDateMonth - $startDateMonth)-1)"/>
        </xsl:when>
        <xsl:otherwise>
          <xsl:value-of select="(($endDateYear - $startDateYear)*12) + ($endDateMonth - $startDateMonth)"/>
        </xsl:otherwise>
      </xsl:choose>
    </xsl:variable>
    <xsl:variable name="remainder" select="string($tenorMultiplier mod 3)"/>
    <xsl:variable name="tenorMultiplier_RoundOff" select="string($tenorMultiplier - $remainder)"/>
    <!-- [NOTE] Set to a minimum of 0-month -->
    <xsl:choose>
      <xsl:when test="$tenorMultiplier_RoundOff &gt;= 1">
        <xsl:value-of select="concat($tenorMultiplier_RoundOff,'M')"/>
      </xsl:when>
      <xsl:otherwise>0M</xsl:otherwise>
    </xsl:choose>
  </xsl:template>
</xsl:stylesheet>
