<?xml version="1.0" ?>
<xsl:stylesheet xmlns:xsl="http://www.w3.org/1999/XSL/Transform"  xmlns:fpml="http://www.fpml.org/2003/FpML-4-0" exclude-result-prefixes="fpml" version="1.0">

<!-- Supports SWBML 4-0 (CDS) only -->

<!-- v2.10: Initial version to support SWBML 4.0. CDS only -->
<!-- v2.11: Added validation for calculationAgentBusinessCenter -->
<!-- v2.12: Added validation for entityId element value length when it contains a RED entity identifier-->
<!-- v2.12: Added validation for instrumentId element value length when it contains a RED pair identifier-->
<!-- v2.12: Check that ISDA2003CreditMonolineInsurers contractualSupplement value is specified if and only if swbConfirmationType contains NorthAmericaMonolineInsurer-->
<!-- v2.13: Corrected test for presence of linkId element-->
<!-- v2.14: Remove isValidConfirmationType check. This validation is already performed in the Schema-->
<!-- v2.15: Added 'AFB/FBF' as valid master agreement type-->

<!-- v3.00 Initial version for R3.0. Functionally equivalent to v2.15-->

<!-- v3.01: Remove paymentAmount/currency isValidCurrency validation. Allow this validation to be performed by the PDF -->

<!-- v.3.02: Added swbBrokerLegId (PE) -->

<xsl:variable name="version">
  <xsl:value-of select="/fpml:SWBML/@version"/>
</xsl:variable>

<xsl:variable name="productType">
  <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbProductType"/>
</xsl:variable>

<xsl:variable name="FpMLVersion">
  <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/@version"/>
</xsl:variable>

<xsl:variable name="tradeCurrency">
  <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=1]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:currency"/>
  <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:currency"/>
  <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:protectionTerms/fpml:calculationAmount/fpml:currency"/>
</xsl:variable>


<xsl:template match="fpml:SWBML">
  <xsl:variable name="newContext">In <xsl:value-of select="local-name()"/></xsl:variable>

  <results version="1.0">

      <!--<xsl:value-of select="$newContext"/>-->
      <!--Test for invalid version attribute-->
      <xsl:if test="not($version='4-0')">
        <error><context><xsl:value-of select="$newContext"/></context><text>*** Invalid version attribute. Value = '<xsl:value-of select="$version"/>'.</text></error>
      </xsl:if>

      <xsl:apply-templates select="fpml:swbHeader">
        <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
      </xsl:apply-templates>

      <xsl:apply-templates select="fpml:swbStructuredTradeDetails">
        <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
      </xsl:apply-templates>

  </results>
</xsl:template>


<xsl:template match="fpml:swbHeader">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->

  <!--Test that there are two swbRecipient child elements-->
  <xsl:if test="count(fpml:swbRecipient) != 2">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected number of swbRecipient child elements encountered. Exactly 2 expected (<xsl:value-of select="count(fpml:swbRecipient)"/> found).</text></error>
  </xsl:if>

  <!--Test that swbRecipient/partyReference/@href values are not the same-->
  <xsl:variable name="href1"><xsl:value-of select="fpml:swbRecipient[1]/fpml:partyReference/@href"/></xsl:variable>
  <xsl:variable name="href2"><xsl:value-of select="fpml:swbRecipient[2]/fpml:partyReference/@href"/></xsl:variable>
  <xsl:if test="$href1=$href2"><error><context><xsl:value-of select="$newContext"/></context><text>*** swbRecipient[1]/partyReference/@href and swbRecipient[2]/partyReference/@href values are the same.</text></error></xsl:if>

  <!--Test for empty swbBrokerTradeId-->
  <xsl:variable name="swbBrokerTradeId"><xsl:value-of select="fpml:swbBrokerTradeId"/></xsl:variable>
  <xsl:if test="$swbBrokerTradeId=''"><error><context><xsl:value-of select="$newContext"/></context><text>*** Empty swbBrokerTradeId element.</text></error></xsl:if>

  <!--Test that swbBrokerTradeId string length does not exceed 40 characters-->
  <xsl:if test="string-length($swbBrokerTradeId) &gt; 40"><error><context><xsl:value-of select="$newContext"/></context><text>*** Invalid swbBrokerTradeId element value length. Exceeded max length of 40 characters.</text></error></xsl:if>
  
  <xsl:if test="fpml:swbBrokerLegId">

    <!--Test for empty swbBrokerLegId-->
    <xsl:variable name="swbBrokerLegId"><xsl:value-of select="fpml:swbBrokerLegId"/></xsl:variable>
    <xsl:if test="$swbBrokerLegId=''">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** Empty swbBrokerLegId element.</text></error>
     </xsl:if>
  
    <!--Test that swbBrokerLegId string length does not exceed 20 characters-->
    <xsl:if test="string-length($swbBrokerLegId) &gt; 20">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** Invalid swbBrokerLegId element value length. Exceeded max length of 20 characters.</text></error>
    </xsl:if>
  
  </xsl:if>

  <!--Test for empty swbBrokerTradeVersionId-->
  <xsl:variable name="swbBrokerTradeVersionId"><xsl:value-of select="fpml:swbBrokerTradeVersionId"/></xsl:variable>
  <xsl:if test="$swbBrokerTradeVersionId=''"><error><context><xsl:value-of select="$newContext"/></context><text>*** Empty swbBrokerTradeVersionId element.</text></error></xsl:if>

  <!--Test that swbBrokerTradeVersionId string length does not exceed 40 characters-->
  <xsl:if test="string-length($swbBrokerTradeVersionId) &gt; 40"><error><context><xsl:value-of select="$newContext"/></context><text>*** Invalid swbBrokerTradeVersionId string length. Exceeded max length of 40 characters.</text></error></xsl:if>

  <!--Test for empty swbTradeSource-->
  <xsl:variable name="swbTradeSource"><xsl:value-of select="fpml:swbTradeSource"/></xsl:variable>
  <xsl:if test="$swbTradeSource=''"><error><context><xsl:value-of select="$newContext"/></context><text>*** Empty swbTradeSource element.</text></error></xsl:if>

  <xsl:apply-templates select="fpml:swbRecipient">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>

</xsl:template>


<xsl:template match="fpml:swbRecipient">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>]</xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->

  <!--Test for empty swbRecipient/@id value-->
  <xsl:variable name="id"><xsl:value-of select="./@id"/></xsl:variable>
  <xsl:choose>
    <xsl:when test="$id != ''"/>
    <xsl:otherwise><error><context><xsl:value-of select="$newContext"/></context><text>*** Empty swbRecipient/@id attribute.</text></error></xsl:otherwise>
  </xsl:choose>

  <!--Test that swbRecipient/@id does not contain space characters-->
  <xsl:if test="contains($id,' ')"><error><context><xsl:value-of select="$newContext"/></context><text>*** Invalid swbRecipient/@id value. Space characters are not allowed. Value = '<xsl:value-of select="$id"/>'.</text></error></xsl:if>

  <!--Test that swbRecipient/@id string length does not exceed 40 characters-->
  <xsl:if test="string-length($id) &gt; 40"><error><context><xsl:value-of select="$newContext"/></context><text>*** Invalid swbRecipient/@id attribute value length. Exceeded max length of 40 characters.</text></error></xsl:if>

  <!--Test that partyReference/@href is equal to //FpML/trade/creditDefaultSwap/generalTerms/buyerPartyReference/@href or //FpML/trade/creditDefaultSwap/generalTerms/sellerPartyReference/@href if product type is 'CDS'-->
  <xsl:if test="$productType = 'CDS'">
    <xsl:choose>
      <xsl:when test="fpml:partyReference/@href=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:buyerPartyReference/@href"/>
      <xsl:when test="fpml:partyReference/@href=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:sellerPartyReference/@href"/>
      <xsl:otherwise>
        <error><context><xsl:value-of select="$newContext"/></context><text>*** Invalid partyReference/@href attribute value. Value = '<xsl:value-of select='fpml:partyReference/@href'/>'.</text></error>
      </xsl:otherwise>        
    </xsl:choose>
  </xsl:if>

</xsl:template>


<xsl:template match="fpml:swbStructuredTradeDetails">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->

  <!--Test for empty or invalid swbProductType-->
  <xsl:call-template name="isValidProductType">
    <xsl:with-param name="elementName">swbProductType</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="fpml:swbProductType"/></xsl:with-param>
    <xsl:with-param name="testNumber"></xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>

  <xsl:apply-templates select="fpml:FpML">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>

  <xsl:apply-templates select="fpml:swbExtendedTradeDetails">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>

</xsl:template>


<xsl:template match="fpml:FpML">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->

  <!--Test for invalid version attribute-->
  <xsl:if test="not($FpMLVersion='4-0')">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Invalid version attribute. Value = '<xsl:value-of select="$FpMLVersion"/>'.</text></error>
  </xsl:if>

  <!--Test that there are three or four party child elements-->
  <xsl:if test="not(count(fpml:party)=3 or count(fpml:party)=4)">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected number of party child elements encountered. 3 or 4 expected (<xsl:value-of select="count(fpml:party)"/> found).</text></error>
  </xsl:if>

  <xsl:apply-templates select="fpml:trade">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>

  <!--Test that portfolio element is not present-->
  <xsl:if test="fpml:portfolio">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected portfolio element encountered in this context.</text></error>
  </xsl:if>

  <xsl:apply-templates select="fpml:party">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>

</xsl:template>


<xsl:template match="fpml:trade">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->

    <!--Test that there are zero, one or two otherPartyPayment child elements-->
      <xsl:if test="count(otherPartyPayment) &gt; 2">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Unexpected number of otherPartyPayment child elements encountered. 0 to 2 expected.</text>
        </error>
      </xsl:if>

  <!--Test that when two otherPartyPayment child elements are present payerPartyReference is different on each-->
  <xsl:if test="fpml:otherPartyPayment[2]">
    <xsl:variable name="href1"><xsl:value-of select="fpml:otherPartyPayment[1]/fpml:payerPartyReference/@href"/></xsl:variable>
    <xsl:variable name="href2"><xsl:value-of select="fpml:otherPartyPayment[2]/fpml:payerPartyReference/@href"/></xsl:variable>
    <xsl:if test="$href1=$href2">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** otherPartyPayment[1]/payerPartyReference/@href and otherPartyPayment[2]/payerPartyReference/@href must not be the same.</text></error>
    </xsl:if>
  </xsl:if>

  <xsl:apply-templates select="fpml:tradeHeader">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>

  <!--Test that creditDefaultSwap element is present if product type is 'CDS'-->
  <xsl:if test="$productType='CDS'">
    <xsl:if test="not(fpml:creditDefaultSwap)">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** Missing creditDefaultSwap element. Element must be present if product type is 'CDS'.</text></error>
    </xsl:if>
  </xsl:if>

  <xsl:apply-templates select="fpml:creditDefaultSwap">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>
  
  <xsl:apply-templates select="fpml:otherPartyPayment">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>

  <!--Test that calculationAgent element is not present-->
  <xsl:if test="fpml:calculationAgent">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected calculationAgent element encountered in this context.</text></error>
  </xsl:if>

  <!--Test for invalid calculationAgentBusinessCenter if present-->
  <xsl:if test="fpml:calculationAgentBusinessCenter">
    <xsl:call-template name="isValidBusinessCenter">
      <xsl:with-param name="elementName">calculationAgentBusinessCenter</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="fpml:calculationAgentBusinessCenter"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>

  <xsl:apply-templates select="fpml:documentation">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>

  <!--Test that brokerPartyReference element is present-->
  <xsl:if test="not(fpml:brokerPartyReference)">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Missing brokerPartyReference element.</text></error>
  </xsl:if>

  <xsl:apply-templates select="fpml:brokerPartyReference">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>

  <!--Test that governingLaw element is not present-->
  <xsl:if test="fpml:governingLaw">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected governingLaw element encountered in this context.</text></error>
  </xsl:if>

</xsl:template>


<xsl:template match="fpml:brokerPartyReference">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>]</xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->

  <!--Test that brokerPartyReference/@href value has a corresponding //FpML/party/@id value-->
  <xsl:variable name="broker"><xsl:value-of select="@href"/></xsl:variable>
  <xsl:if test="not(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=$broker])">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** The brokerPartyReference/@href value does not match an //FpML/party/@id value for any party. Value = '<xsl:value-of select="$broker"/>'.</text></error>
  </xsl:if>
  
  <!--Test that brokerPartyReference/@href is not equal to //FpML/trade/creditDefaultSwap/generalTerms/buyerPartyReference/@href or //FpML/trade/creditDefaultSwap/generalTerms/sellerPartyReference/@href if product type is 'CDS'-->
  <xsl:if test="$productType='CDS'">
    <xsl:choose>
      <xsl:when test="$broker=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:buyerPartyReference/@href">
        <error><context><xsl:value-of select="$newContext"/></context><text>*** Invalid brokerPartyReference/@href attribute value. Value = '<xsl:value-of select='$broker'/>'.</text></error>
      </xsl:when>      
      <xsl:when test="$broker=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:sellerPartyReference/@href">
        <error><context><xsl:value-of select="$newContext"/></context><text>*** Invalid brokerPartyReference/@href attribute value. Value = '<xsl:value-of select='$broker'/>'.</text></error>
      </xsl:when>
      <xsl:otherwise/>        
    </xsl:choose>
  </xsl:if>  

</xsl:template>


<xsl:template match="fpml:documentation">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->

  <!--Test that contractualDefinitions is equal to 'ISDA2003Credit' if product type is 'CDS'-->
  <xsl:if test="$productType='CDS'">
    <xsl:variable name="contractualDefinitions"><xsl:value-of select="fpml:contractualDefinitions"/></xsl:variable>
    <xsl:if test="$contractualDefinitions != 'ISDA2003Credit'">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** contractualDefinitions must equal 'ISDA2003Credit' if product type is 'CDS'.  Value = '<xsl:value-of select="$contractualDefinitions"/>'.</text></error>
    </xsl:if>
  </xsl:if>

  <xsl:apply-templates select="fpml:masterAgreement">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>

  <!--Test that masterConfirmation element is not present-->
  <xsl:if test="fpml:masterConfirmation">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected masterConfirmation element encountered in this context.</text></error>
  </xsl:if>

  <xsl:apply-templates select="fpml:contractualSupplement">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>

  <!--Test that ISDA2003CreditMonolineInsurers contractual supplement is specified if swbConfirmationType contains 'NorthAmericaMonolineInsurer'-->
  <xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbConfirmationType = 'NorthAmericaMonolineInsurer'">
    <xsl:if test="not(fpml:contractualSupplement[.='ISDA2003CreditMonolineInsurers'])">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** A contractualSupplement element containing 'ISDA2003CreditMonolineInsurers' must be present if swbConfirmationType contains 'NorthAmericaMonolineInsurer'.</text></error>      
    </xsl:if>
  </xsl:if>

  <!--Test that ISDA2003CreditMonolineInsurers contractual supplement is only specified if swbConfirmationType contains 'NorthAmericaMonolineInsurer' -->
  <xsl:if test="fpml:contractualSupplement[.='ISDA2003CreditMonolineInsurers']">
    <xsl:if test="not(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbConfirmationType = 'NorthAmericaMonolineInsurer')">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** A contractualSupplement element containing 'ISDA2003CreditMonolineInsurers' must only be present if swbConfirmationType contains 'NorthAmericaMonolineInsurer'.</text></error>          
    </xsl:if>
  </xsl:if>

  <!--Test that creditSupportDocument element is not present-->
  <xsl:if test="fpml:creditSupportDocument">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected creditSupportDocument element encountered in this context.</text></error>
  </xsl:if>

</xsl:template>


<xsl:template match="fpml:contractualSupplement">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>]</xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->

  <!--Test for empty or invalid contractualSupplement-->
  <xsl:choose>
    <xsl:when test=".='ISDA2003CreditMay2003'"/>
    <xsl:when test=".='ISDA2003CreditMonolineInsurers'"/>
    <xsl:otherwise>
      <error><context><xsl:value-of select="$newContext"/></context><text>*** contractualSupplement element value is invalid. Value = '<xsl:value-of select="."/>'.</text></error>
    </xsl:otherwise>  
  </xsl:choose>  

</xsl:template>


<xsl:template match="fpml:masterAgreement">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->

  <!--Test for missing or unrecognised masterAgreementTypeScheme attribute-->
  <xsl:variable name="masterAgreementTypeScheme"><xsl:value-of select="fpml:masterAgreementType/@masterAgreementTypeScheme"/></xsl:variable>
  <xsl:if test="$masterAgreementTypeScheme != 'http://www.swapswire.com/spec/2001/master-agreement-type-1-0'">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Missing or unrecognised masterAgreementType/@masterAgreementTypeScheme attribute. Value = '<xsl:value-of select="$masterAgreementTypeScheme"/>'.</text></error>
  </xsl:if>

  <!--Test for empty or invalid masterAgreementType-->
  <xsl:call-template name="isValidMasterAgreementType">
    <xsl:with-param name="elementName">masterAgreementType</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="fpml:masterAgreementType"/></xsl:with-param>
    <xsl:with-param name="testNumber"></xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>

  <!--Test that masterAgreementDate element is not present-->
  <xsl:if test="fpml:masterAgreementDate">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected masterAgreementDate element encountered in this context.</text></error>
  </xsl:if>

</xsl:template>


<xsl:template match="fpml:swbExtendedTradeDetails">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->

  <xsl:apply-templates select="fpml:swbProductTerm">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>

  <!--Test for empty swbMessageText element if present-->
  <xsl:if test="fpml:swbMessageText">
    <xsl:if test="fpml:swbMessageText=''">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** Empty swbMessageText element.</text></error>
    </xsl:if>
  </xsl:if>

  <!--Test that swbMessageText string length does not exceed 200 characters-->
  <xsl:variable name="messageText"><xsl:value-of select="fpml:swbMessageText"/></xsl:variable>
  <xsl:if test="string-length($messageText) &gt; 200"><error><context><xsl:value-of select="$newContext"/></context><text>*** Invalid swbMessageText string length. Exceeded max length of 200 characters.</text></error></xsl:if>

</xsl:template>


<xsl:template match="fpml:swbProductTerm">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->

  <!--Test that period is equal to 'W', 'M' or 'Y'-->
  <xsl:variable name="period"><xsl:value-of select="fpml:period"/></xsl:variable>
  <xsl:if test="not($period='W' or $period='M' or $period='Y')"><error><context><xsl:value-of select="$newContext"/></context><text>*** period must be equal to 'W', 'M' or 'Y'. Value = '<xsl:value-of select="$period"/>'</text></error></xsl:if>

  <!--Test that if period is equal to 'W' product type is 'OIS'-->
  <xsl:if test="$period='W'">
    <xsl:if test="not($productType='OIS')">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** period can only be in expressed in weeks (W) if product type is 'OIS'.</text></error>
    </xsl:if>
  </xsl:if>

  <xsl:variable name="periodMultiplier"><xsl:value-of select="fpml:periodMultiplier"/></xsl:variable>

  <!--Test that if period is equal to 'W' periodMultiplier is integer in the range 1 to 3-->
  <xsl:if test="$period='W'">
    <xsl:call-template name="isValidIntegerNumber">
      <xsl:with-param name="elementName">periodMultiplier</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="$periodMultiplier"/></xsl:with-param>
      <xsl:with-param name="minIncl">1</xsl:with-param>
      <xsl:with-param name="maxIncl">3</xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>

  <!--Test that if period is equal to 'M' periodMultiplier is integer in the range 1 to 11999-->
  <xsl:if test="$period='M'">
    <xsl:call-template name="isValidIntegerNumber">
      <xsl:with-param name="elementName">periodMultiplier</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="$periodMultiplier"/></xsl:with-param>
      <xsl:with-param name="minIncl">1</xsl:with-param>
      <xsl:with-param name="maxIncl">11999</xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>

  <!--Test that if period is equal to 'Y' periodMultiplier is integer in the range 1 to 999-->
  <xsl:if test="$period='Y'">
    <xsl:call-template name="isValidIntegerNumber">
      <xsl:with-param name="elementName">periodMultiplier</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="$periodMultiplier"/></xsl:with-param>
      <xsl:with-param name="minIncl">1</xsl:with-param>
      <xsl:with-param name="maxIncl">999</xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>

</xsl:template>


<xsl:template match="fpml:tradeHeader">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->

  <!--Test that there are two partyTradeIdentifier child elements-->
  <xsl:if test="count(fpml:partyTradeIdentifier) != 2"><error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected number of partyTradeIdentifier child elements encountered. Exactly 2 expected.</text></error></xsl:if>

  <xsl:apply-templates select="fpml:partyTradeIdentifier">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>

  <xsl:apply-templates select="fpml:partyTradeInformation">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>

</xsl:template>


<xsl:template match="fpml:partyTradeIdentifier">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>]</xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->

  <!--Test that partyReference/@href is equal to //FpML/trade/creditDefaultSwap/generalTerms/buyerPartyReference/@href or //FpML/trade/creditDefaultSwap/generalTerms/sellerPartyReference/@href if product type is 'CDS'-->
  <xsl:if test="$productType = 'CDS'">
    <xsl:choose>
      <xsl:when test="fpml:partyReference/@href=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:buyerPartyReference/@href"/>
      <xsl:when test="fpml:partyReference/@href=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:sellerPartyReference/@href"/>
      <xsl:otherwise>
        <error><context><xsl:value-of select="$newContext"/></context><text>*** Invalid partyReference/@href attribute value. Value = '<xsl:value-of select='fpml:partyReference/@href'/>'.</text></error>
      </xsl:otherwise>        
    </xsl:choose>
  </xsl:if>

  <!--Test for missing or empty tradeId/@tradeIdScheme attribute-->
  <xsl:variable name="tradeIdScheme"><xsl:value-of select="fpml:tradeId/@tradeIdScheme"/></xsl:variable>
  <xsl:if test="$tradeIdScheme=''">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Missing or empty tradeId/@tradeIdScheme attribute.</text></error>
  </xsl:if>

  <!--Test for empty tradeId-->
  <xsl:variable name="tradeId"><xsl:value-of select="fpml:tradeId"/></xsl:variable>
  <xsl:if test="$tradeId=''"><error><context><xsl:value-of select="$newContext"/></context><text>*** Empty tradeId element.</text></error></xsl:if>

  <!--Test that linkId element is not present-->
  <xsl:if test="fpml:linkId">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected linkId element encountered in this context.</text></error>
  </xsl:if>

</xsl:template>


<xsl:template match="fpml:partyTradeInformation">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>]</xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->

  <!--Test that partyReference/@href is equal to //FpML/trade/creditDefaultSwap/generalTerms/buyerPartyReference/@href or //FpML/trade/creditDefaultSwap/generalTerms/sellerPartyReference/@href if product type is 'CDS'-->
  <xsl:if test="$productType = 'CDS'">
    <xsl:choose>
      <xsl:when test="fpml:partyReference/@href=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:buyerPartyReference/@href"/>
      <xsl:when test="fpml:partyReference/@href=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:sellerPartyReference/@href"/>
      <xsl:otherwise>
        <error><context><xsl:value-of select="$newContext"/></context><text>*** Invalid partyReference/@href attribute value. Value = '<xsl:value-of select='fpml:partyReference/@href'/>'.</text></error>
      </xsl:otherwise>        
    </xsl:choose>
  </xsl:if>

  <!--Test for empty trader element if present-->
  <xsl:if test="fpml:trader">
    <xsl:if test="fpml:trader=''">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** Empty trader element.</text></error>
    </xsl:if>
  </xsl:if>

</xsl:template>


<xsl:template match="adjustableDate">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->

  <xsl:apply-templates select="dateAdjustments">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>  

</xsl:template>


<xsl:template match="fpml:party">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>]</xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->

  <!--Test for missing partyId-->
  <xsl:if test="not(fpml:partyId)"><error><context><xsl:value-of select="$newContext"/></context><text>*** Missing partyId element.</text></error></xsl:if>

  <!--Test for empty partyName if present-->
  <xsl:variable name="partyName"><xsl:value-of select="fpml:partyName"/></xsl:variable>
  <xsl:if test="fpml:partyName">
    <xsl:if test="$partyName=''"><error><context><xsl:value-of select="$newContext"/></context><text>*** Empty partyName element.</text></error></xsl:if>
  </xsl:if>

  <!--Test that partyName string length does not exceed 200 characters-->
  <xsl:if test="string-length($partyName) &gt; 200"><error><context><xsl:value-of select="$newContext"/></context><text>*** Invalid partyName string length. Exceeded max length of 200 characters.</text></error></xsl:if>

</xsl:template>


<xsl:template match="fpml:otherPartyPayment">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>]</xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->

  <!--Test that payerPartyReference/@href is equal to //FpML/trade/creditDefaultSwap/generalTerms/buyerPartyReference/@href or //FpML/trade/creditDefaultSwap/generalTerms/sellerPartyReference/@href if product type is 'CDS'-->
  <xsl:if test="$productType='CDS'">
    <xsl:choose>
      <xsl:when test="fpml:payerPartyReference/@href=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:buyerPartyReference/@href"/>
      <xsl:when test="fpml:payerPartyReference/@href=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:sellerPartyReference/@href"/>
      <xsl:otherwise>
        <error><context><xsl:value-of select="$newContext"/></context><text>*** Invalid payerPartyReference/@href attribute value. Value = '<xsl:value-of select='fpml:payerPartyReference/@href'/>'.</text></error>
      </xsl:otherwise>        
    </xsl:choose>
  </xsl:if>

  <!--Test that receiverPartyReference/@href is not equal to //FpML/trade/creditDefaultSwap/generalTerms/buyerPartyReference/@href or //FpML/trade/creditDefaultSwap/generalTerms/sellerPartyReference/@href if product type is 'CDS'-->
  <xsl:if test="$productType='CDS'">
    <xsl:choose>
      <xsl:when test="fpml:receiverPartyReference/@href=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:buyerPartyReference/@href">
        <error><context><xsl:value-of select="$newContext"/></context><text>*** Invalid receiverPartyReference/@href attribute value. Value = '<xsl:value-of select='fpml:receiverPartyReference/@href'/>'.</text></error>
      </xsl:when>      
      <xsl:when test="fpml:receiverPartyReference/@href=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:sellerPartyReference/@href">
        <error><context><xsl:value-of select="$newContext"/></context><text>*** Invalid receiverPartyReference/@href attribute value. Value = '<xsl:value-of select='fpml:receiverPartyReference/@href'/>'.</text></error>
      </xsl:when>
      <xsl:otherwise/>        
    </xsl:choose>
  </xsl:if>

  <!--Test that payerPartyReference/@href and receiverPartyReference/@href are not the same-->
  <xsl:variable name="href1"><xsl:value-of select="fpml:payerPartyReference/@href"/></xsl:variable>
  <xsl:variable name="href2"><xsl:value-of select="fpml:receiverPartyReference/@href"/></xsl:variable>  
  <xsl:if test="$href1=$href2"><error><context><xsl:value-of select="$newContext"/></context><text>*** payerPartyReference/@href and receiverPartyReference/@href values are the same.</text></error></xsl:if>

  <!--Test that receiverPartyReference/@href value has a corresponding //FpML/party/@id value-->
  <xsl:if test="not(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=$href2])">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** The receiverPartyReference/@href value does not match an //FpML/party/@id value for any party. Value = '<xsl:value-of select="$href2"/>'.</text></error>
  </xsl:if>

  <xsl:apply-templates select="fpml:paymentAmount">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>

  <!--Test that paymentDate element is not present-->
  <xsl:if test="fpml:paymentDate">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected paymentDate element encountered in this context. Not expected for brokerage payment.</text></error>
  </xsl:if>
  
  <!--Test that adjustedPaymentDate element is not present-->
  <xsl:if test="fpml:adjustedPaymentDate">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected adjustedPaymentDate element encountered in this context. Not expected for brokerage payment.</text></error>
  </xsl:if>
  
  <!--Test that paymentType element is not present-->
  <xsl:if test="fpml:paymentType">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected paymentType element encountered in this context. Not expected for brokerage payment.</text></error>
  </xsl:if>

  <!--Test that settlementInformation element is not present-->
  <xsl:if test="fpml:settlementInformation">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected settlementInformation element encountered in this context. Not expected for brokerage payment.</text></error>
  </xsl:if>

</xsl:template>


<xsl:template match="fpml:creditDefaultSwap">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->

  <xsl:apply-templates select="fpml:generalTerms">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>

  <xsl:apply-templates select="fpml:feeLeg">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>
  
  <xsl:apply-templates select="fpml:protectionTerms">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>  
  
  <!--Test that physicalSettlementTerms element is not present-->
  <xsl:if test="fpml:physicalSettlementTerms">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected physicalSettlementTerms element encountered in this context.</text></error>
  </xsl:if>
  
  <!--Test that cashSettlementTerms element is not present-->
  <xsl:if test="fpml:cashSettlementTerms">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected cashSettlementTerms element encountered in this context.</text></error>
  </xsl:if>

</xsl:template>


<xsl:template match="fpml:generalTerms">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->

  <xsl:apply-templates select="fpml:effectiveDate">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>  

  <xsl:apply-templates select="fpml:scheduledTerminationDate">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>  

  <!--Test that sellerPartyReference/@href value has a corresponding //FpML/party/@id value-->
  <xsl:variable name="seller"><xsl:value-of select="fpml:sellerPartyReference/@href"/></xsl:variable>
  <xsl:if test="not(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=$seller])">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** The sellerPartyReference/@href value does not match an //FpML/party/@id value for any party. Value = '<xsl:value-of select="$seller"/>'.</text></error>
  </xsl:if>

  <!--Test that buyerPartyReference/@href value has a corresponding //FpML/party/@id value-->
  <xsl:variable name="buyer"><xsl:value-of select="fpml:buyerPartyReference/@href"/></xsl:variable>
  <xsl:if test="not(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=$buyer])">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** The buyerPartyReference/@href value does not match an //FpML/party/@id value for any party. Value = '<xsl:value-of select="$buyer"/>'.</text></error>
  </xsl:if>

  <!--Test that buyerPartyReference/@href and sellerPartyReference/@href are not the same-->
  <xsl:if test="$buyer=$seller"><error><context><xsl:value-of select="$newContext"/></context><text>*** buyerPartyReference/@href and sellerPartyReference/@href values are the same.</text></error></xsl:if>

  <!--Test that dateAdjustments element is not present-->
  <xsl:if test="fpml:dateAdjustments">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected dateAdjustments element encountered in this context.</text></error>
  </xsl:if>

  <xsl:apply-templates select="fpml:referenceInformation">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>  

</xsl:template>


<xsl:template match="fpml:feeLeg">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->

  <!--Test that there is zero or one singlePayment element-->
  <xsl:if test="not(count(fpml:singlePayment)=0 or count(fpml:singlePayment)=1)">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected number of singlePayment child elements encountered. 0 or 1 expected (<xsl:value-of select="count(fpml:singlePayment)"/> found).</text></error>
  </xsl:if>

  <xsl:apply-templates select="fpml:singlePayment">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>

  <xsl:apply-templates select="fpml:periodicPayment">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>

</xsl:template>


<xsl:template match="fpml:singlePayment">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>]</xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->

  <!--Test that adjustedPaymentDate element is not present-->
  <xsl:if test="fpml:adjustedPaymentDate">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected adjustedPaymentDate element encountered in this context.</text></error>
  </xsl:if>

  <!-- Test that fixedAmount/currency is equal to //FpML/trade/creditDefaultSwap/protectionTerms/calculationAmount/currency-->
  <xsl:if test="fpml:fixedAmount/fpml:currency != $tradeCurrency">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** fixedAmount/currency must equal //FpML/trade/creditDefaultSwap/protectionTerms/calculationAmount/currency.</text></error>
  </xsl:if>
  
  <xsl:apply-templates select="fpml:fixedAmount">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>

</xsl:template>


<xsl:template match="fpml:calculationAmount|fpml:fixedAmount">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->

  <!--Test for empty or invalid currency-->
  <xsl:call-template name="isValidCurrency">
    <xsl:with-param name="elementName">currency</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="fpml:currency"/></xsl:with-param>
    <xsl:with-param name="testNumber"></xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>

  <!--Test that amount is a valid number and in the range 0.01 to 3999999999999.99-->
  <xsl:call-template name="isValidNumber">
    <xsl:with-param name="elementName">amount</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="fpml:amount"/></xsl:with-param>
    <xsl:with-param name="minIncl">0.01</xsl:with-param>
    <xsl:with-param name="maxIncl">3999999999999.99</xsl:with-param>
    <xsl:with-param name="maxDecs">2</xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>

</xsl:template>

<xsl:template match="fpml:paymentAmount">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->

  <!--Test that amount is a valid number and in the range 0.00 to 999999999999.99-->
  <xsl:call-template name="isValidNumber">
    <xsl:with-param name="elementName">amount</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="fpml:amount"/></xsl:with-param>
    <xsl:with-param name="minIncl">0.00</xsl:with-param>
    <xsl:with-param name="maxIncl">999999999999.99</xsl:with-param>
    <xsl:with-param name="maxDecs">2</xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>

</xsl:template>


<xsl:template match="fpml:periodicPayment">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->

  <xsl:apply-templates select="fpml:paymentFrequency">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>

  <!--Test for empty or invalid rollConvention-->
  <xsl:call-template name="isValidRollConvention">
    <xsl:with-param name="elementName">rollConvention</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="fpml:rollConvention"/></xsl:with-param>
    <xsl:with-param name="testNumber"></xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>

  <!--Test that fixedAmount element is not present-->
  <xsl:if test="fpml:fixedAmount">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected fixedAmount element encountered in this context.</text></error>
  </xsl:if>
  
  <xsl:apply-templates select="fpml:fixedAmountCalculation">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>

  <!--Test that adjustedPaymentDates element is not present-->
  <xsl:if test="fpml:adjustedPaymentDates">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected adjustedPaymentDates element encountered in this context.</text></error>       
  </xsl:if>  

</xsl:template>


<xsl:template match="fpml:paymentFrequency">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->

  <xsl:variable name="freq"><xsl:value-of select="fpml:periodMultiplier"/><xsl:value-of select="fpml:period"/></xsl:variable>
  <!--Test that paymentFrequency is equal to 1M, 3M, 6M or 1Y if product type is 'SingleCurrencyInterestRateSwap', 'CapFloor', 'Swaption' or 'CDS' -->
  <xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='CapFloor' or $productType='Swaption' or $productType='CDS'">
    <xsl:choose>
      <xsl:when test="$freq='1M'"/>
      <xsl:when test="$freq='3M'"/>
      <xsl:when test="$freq='6M'"/>
      <xsl:when test="$freq='1Y'"/>
      <xsl:otherwise><error><context><xsl:value-of select="$newContext"/></context><text>*** paymentFrequency must be equal to 1M, 3M, 6M or 1Y if product type is 'SingleCurrencyInterestRateSwap', 'CapFloor', 'Swaption' or 'CDS'. Value = '<xsl:value-of select="$freq"/>'.</text></error></xsl:otherwise>
    </xsl:choose>
  </xsl:if>

</xsl:template>


<xsl:template match="fpml:fixedAmountCalculation">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->

  <!--Test that calculationAmount element is not present-->
  <xsl:if test="fpml:calculationAmount">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected calculationAmount element encountered in this context.</text></error>       
  </xsl:if>

  <!--Test that fixedRate is a valid number and in the range 0.00000001 to 9.99999999-->
  <xsl:call-template name="isValidNumber">
    <xsl:with-param name="elementName">fixedRate</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="fpml:fixedRate"/></xsl:with-param>
    <xsl:with-param name="minIncl">0.00000001</xsl:with-param>
    <xsl:with-param name="maxIncl">9.99999999</xsl:with-param>
    <xsl:with-param name="maxDecs">8</xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>

  <!--Test that dayCountFraction element is not present-->
  <xsl:if test="fpml:dayCountFraction">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected dayCountFraction element encountered in this context.</text></error>       
  </xsl:if>
  
</xsl:template>


<xsl:template match="fpml:protectionTerms">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->

  <xsl:apply-templates select="fpml:calculationAmount">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>

  <xsl:apply-templates select="fpml:creditEvents">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>

  <!--Test that obligations element is not present-->
  <xsl:if test="fpml:obligations">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected obligations element encountered in this context.</text></error>       
  </xsl:if>  

</xsl:template>


<xsl:template match="fpml:creditEvents">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->

  <!--Test that bankruptcy element is not present-->
  <xsl:if test="fpml:bankruptcy">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected bankruptcy element encountered in this context.</text></error>  
  </xsl:if>
  
  <!--Test that failureToPay element is not present-->
  <xsl:if test="fpml:failureToPay">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected failureToPay element encountered in this context.</text></error>
  </xsl:if>
  
  <!--Test that obligationDefault element is not present-->
  <xsl:if test="fpml:obligationDefault">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected obligationDefault element encountered in this context.</text></error>
  </xsl:if>
  
  <!--Test that obligationAcceleration element is not present-->
  <xsl:if test="fpml:obligationAcceleration">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected obligationAcceleration element encountered in this context.</text></error>
  </xsl:if>
  
  <!--Test that repudiationMoratorium element is not present-->
  <xsl:if test="fpml:repudiationMoratorium">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected repudiationMoratorium element encountered in this context.</text></error>
  </xsl:if>
  
  <xsl:apply-templates select="fpml:restructuring">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>
  
  <!--Test that defaultRequirement element is not present-->
  <xsl:if test="fpml:defaultRequirement">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected defaultRequirement element encountered in this context.</text></error>
  </xsl:if>
  
  <!--Test that creditEventNotice element is not present-->
  <xsl:if test="fpml:creditEventNotice">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected creditEventNotice element encountered in this context.</text></error>
  </xsl:if>

</xsl:template>


<xsl:template match="fpml:restructuring">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->
  
  <!--Test for empty or invalid restructuringType-->
  <xsl:call-template name="isValidRestructuringType">
    <xsl:with-param name="elementName">restructuringType</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="fpml:restructuringType"/></xsl:with-param>
    <xsl:with-param name="testNumber"></xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>
  
  <!--Test that multipleHolderObligation element is not present-->
  <xsl:if test="fpml:multipleHolderObligation">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected multipleHolderObligation element encountered in this context.</text></error>
  </xsl:if>
  
  <!--Test that multipleCreditEventNotices element is not present-->
  <xsl:if test="fpml:multipleCreditEventNotices">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected multipleCreditEventNotices element encountered in this context.</text></error>
  </xsl:if>
  
</xsl:template>


<xsl:template match="fpml:effectiveDate|fpml:scheduledTerminationDate/fpml:adjustableDate">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->

  <!--Test that dateAdjustments element is not present if product type is 'CDS'-->
  <!--Test that dateAdjustmentsReference element is not present if product type is 'CDS'-->
  <xsl:if test="$productType='CDS'">
    <xsl:if test="fpml:dateAdjustments">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected dateAdjustments element encountered in this context.</text></error>
    </xsl:if>
    <xsl:if test="fpml:dateAdjustmentsReference">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected dateAdjustmentsReference element encountered in this context.</text></error>
    </xsl:if>
  </xsl:if> 

</xsl:template>

<xsl:template match="fpml:scheduledTerminationDate">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->

  <xsl:apply-templates select="fpml:adjustableDate">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>  

</xsl:template>


<xsl:template match="fpml:referenceInformation">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->

  <xsl:apply-templates select="fpml:referenceEntity">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>

  <xsl:apply-templates select="fpml:referenceObligation">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>

  <!--Test that allGuarantees element is not present-->
  <xsl:if test="fpml:allGuarantees">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected allGuarantees element encountered in this context.</text></error>
  </xsl:if>

  <!--Test that referencePrice element is not present-->
  <xsl:if test="fpml:referencePrice">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected referencePrice element encountered in this context.</text></error>
  </xsl:if>

</xsl:template>


<xsl:template match="fpml:referenceEntity">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->

  <!--Test for empty entityName-->
  <xsl:variable name="entityName"><xsl:value-of select="fpml:entityName"/></xsl:variable>
  <xsl:if test="$entityName=''">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Empty entityName element.</text></error>
  </xsl:if>

  <!--Test for missing or unrecognised entityIdScheme attribute if entityId element is present-->
  <!--Test for entityId element value length of 6 characters if entityId is present-->
  <xsl:if test="fpml:entityId">
    <xsl:variable name="entityIdScheme"><xsl:value-of select="fpml:entityId/@entityIdScheme"/></xsl:variable>
    <xsl:if test="$entityIdScheme != 'http://www.fpml.org/spec/2003/entity-id-RED-1-0'">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** Missing or unrecognised entityId/@entityIdScheme attribute. Value = '<xsl:value-of select="$entityIdScheme"/>'.</text></error>
    </xsl:if>
    
    <xsl:if test="string-length(fpml:entityId) != 6">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** Invalid entityId element value length. RED entity identifier must be 6 characters. Value = '<xsl:value-of select="fpml:entityId"/>'.</text></error>
    </xsl:if>
  </xsl:if>
  

</xsl:template>


<xsl:template match="fpml:referenceObligation">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->

  <xsl:apply-templates select="fpml:bond">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>

  <!--Test that convertibleBond element is not present-->
  <xsl:if test="fpml:convertibleBond">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected convertibleBond element encountered in this context.</text></error>
  </xsl:if>

  <!--Test that primaryObligorReference and guarantorReference elements are not both present-->
  <xsl:if test="fpml:primaryObligorReference and fpml:guarantorReference">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** primaryObligorReference and guarantorReference elements must not both be present.</text></error>
  </xsl:if>

  <!--Test that primaryObligor element is only present if guarantorReference element is present-->
  <xsl:if test="fpml:primaryObligor">
    <xsl:if test="not(fpml:guarantorReference)">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** primaryObligor element must only be present if guarantorReference element is present.</text></error>    
    </xsl:if>  
  </xsl:if>

  <xsl:apply-templates select="fpml:primaryObligor">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>

  <!--Test that primaryObligorReference/@href, if present, is equal to //FpML/trade/creditDefaultSwap/generalTerms/referenceInformation/referenceEntity/@id-->
  <xsl:if test="fpml:primaryObligorReference">
    <xsl:if test="not(fpml:primaryObligorReference/@href=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceEntity/@id)">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** primaryObligorReference/@href must equal //FpML/trade/creditDefaultSwap/generalTerms/referenceInformation/referenceEntity/@id.</text></error>
    </xsl:if>
  </xsl:if>

  <!--Test that guarantorReference/@href, if present, is equal to //FpML/trade/creditDefaultSwap/generalTerms/referenceInformation/referenceEntity/@id-->
  <xsl:if test="fpml:guarantorReference">
    <xsl:if test="not(fpml:guarantorReference/@href=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:creditDefaultSwap/fpml:generalTerms/fpml:referenceInformation/fpml:referenceEntity/@id)">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** guarantorReference/@href must equal //FpML/trade/creditDefaultSwap/generalTerms/referenceInformation/referenceEntity/@id.</text></error>
    </xsl:if>
  </xsl:if>

  <!--Test that guarantor element is not present-->
  <xsl:if test="fpml:guarantor">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected guarantor element encountered in this context.</text></error>
  </xsl:if>

</xsl:template>


<xsl:template match="fpml:bond">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->

  <xsl:apply-templates select="fpml:instrumentId">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>

  <!--Test that ISIN or CUSIP instrumentId is present-->
  <xsl:choose>
    <xsl:when test="fpml:instrumentId[@instrumentIdScheme='http://www.fpml.org/spec/2002/instrument-id-ISIN-1-0']"/>
    <xsl:when test="fpml:instrumentId[@instrumentIdScheme='http://www.fpml.org/spec/2002/instrument-id-CUSIP-1-0']"/>    
    <xsl:otherwise>
      <error><context><xsl:value-of select="$newContext"/></context><text>*** ISIN or CUSIP instrumentId must be present.</text></error>
    </xsl:otherwise>  
  </xsl:choose>

  <!--Test that RED pair identifier (passed in instrumentId element), if present, is of required 9 character length-->
  <xsl:if test="fpml:instrumentId[@instrumentIdScheme='http://www.fpml.org/spec/2003/instrument-id-RED-pair-1-0']">
    <xsl:variable name="redPairId"><xsl:value-of select="fpml:instrumentId[@instrumentIdScheme='http://www.fpml.org/spec/2003/instrument-id-RED-pair-1-0']"/></xsl:variable>
    <xsl:if test="string-length($redPairId) != 9">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** Invalid instrumentId[@instrumentIdScheme='http://www.fpml.org/spec/2003/instrument-id-RED-pair-1-0'] element value length. RED pair identifier must be 9 characters. Value = '<xsl:value-of select="$redPairId"/>'.</text></error>
    </xsl:if>
  </xsl:if>

  <!--Test that description element is not present-->
  <xsl:if test="fpml:description">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected description element encountered in this context.</text></error>
  </xsl:if>

  <!--Test that currency element is not present-->
  <xsl:if test="fpml:currency">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected currency element encountered in this context.</text></error>
  </xsl:if>

  <!--Test that exchangeId element is not present-->
  <xsl:if test="fpml:exchangeId">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected exchangeId element encountered in this context.</text></error>
  </xsl:if>
  
  <!--Test that clearanceSystem element is not present-->
  <xsl:if test="fpml:clearanceSystem">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected clearanceSystem element encountered in this context.</text></error>
  </xsl:if>
  
  <!--Test that relatedExchangeId element is not present-->
  <xsl:if test="fpml:relatedExchangeId">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected relatedExchangeId element encountered in this context.</text></error>
  </xsl:if>
  
  <!--Test that issuerName element is not present-->
  <xsl:if test="fpml:issuerName">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected issuerName element encountered in this context.</text></error>
  </xsl:if>
  
  <!--Test that parValue element is not present-->
  <xsl:if test="fpml:parValue">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected parValue element encountered in this context.</text></error>
  </xsl:if>
  
  <!--Test that faceAmount element is not present-->
  <xsl:if test="fpml:faceAmount">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected faceAmount element encountered in this context.</text></error>
  </xsl:if>
  
</xsl:template>

<xsl:template match="fpml:instrumentId">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>]</xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->

  <!--Test that instrumentId contains a valid instrumentIdScheme attribute value-->
  <xsl:choose>
    <xsl:when test="@instrumentIdScheme='http://www.fpml.org/spec/2002/instrument-id-ISIN-1-0'"/>
    <xsl:when test="@instrumentIdScheme='http://www.fpml.org/spec/2002/instrument-id-CUSIP-1-0'"/>
    <xsl:when test="@instrumentIdScheme='http://www.fpml.org/spec/2003/instrument-id-RED-pair-1-0'"/>
    <xsl:otherwise>
      <error><context><xsl:value-of select="$newContext"/></context><text>*** @instrumentIdScheme value is invalid. Value = '<xsl:value-of select="@instrumentIdScheme"/>'.</text></error>
    </xsl:otherwise>  
  </xsl:choose>  

</xsl:template>


<xsl:template match="fpml:primaryObligor">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->

  <!--Test for empty entityName-->
  <xsl:variable name="entityName"><xsl:value-of select="fpml:entityName"/></xsl:variable>
  <xsl:if test="$entityName=''">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Empty entityName element.</text></error>
  </xsl:if>

</xsl:template>















<xsl:template name="isValidBoolean">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>
  <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> element. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>

  <xsl:choose>
    <xsl:when test="$elementValue='true'"/>
    <xsl:when test="$elementValue='false'"/>
    <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
  </xsl:choose>
</xsl:template>


<xsl:template name="isValidBusinessCenter">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>
  <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> element. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>

  <xsl:choose>
    <xsl:when test="$elementValue='BEBR'"/>
    <xsl:when test="$elementValue='CHZU'"/>
    <xsl:when test="$elementValue='CATO'"/>
    <xsl:when test="$elementValue='DKCO'"/>
    <xsl:when test="$elementValue='EUTA'"/>
    <xsl:when test="$elementValue='FRPA'"/>
    <xsl:when test="$elementValue='GBLO'"/>
    <xsl:when test="$elementValue='JPTO'"/>
    <xsl:when test="$elementValue='NOOS'"/>
    <xsl:when test="$elementValue='SEST'"/>
    <xsl:when test="$elementValue='USNY'"/>

    <xsl:when test="$elementValue='ARBA'"/>
    <xsl:when test="$elementValue='ATVI'"/>
    <xsl:when test="$elementValue='AUME'"/>
    <xsl:when test="$elementValue='AUSY'"/>
    <xsl:when test="$elementValue='BRSP'"/>
    <xsl:when test="$elementValue='CAMO'"/>
    <xsl:when test="$elementValue='CHGE'"/>
    <xsl:when test="$elementValue='CLSA'"/>
    <xsl:when test="$elementValue='CNBE'"/>
    <xsl:when test="$elementValue='CZPR'"/>
    <xsl:when test="$elementValue='DEFR'"/>
    <xsl:when test="$elementValue='EETA'"/>
    <xsl:when test="$elementValue='ESMA'"/>
    <xsl:when test="$elementValue='FIHE'"/>
    <xsl:when test="$elementValue='GRAT'"/>
    <xsl:when test="$elementValue='HKHK'"/>
    <xsl:when test="$elementValue='HUBU'"/>
    <xsl:when test="$elementValue='IDJA'"/>
    <xsl:when test="$elementValue='ILTA'"/>
    <xsl:when test="$elementValue='ITMI'"/>
    <xsl:when test="$elementValue='ITRO'"/>
    <xsl:when test="$elementValue='KRSE'"/>
    <xsl:when test="$elementValue='LBBE'"/>
    <xsl:when test="$elementValue='LULU'"/>
    <xsl:when test="$elementValue='MXMC'"/>
    <xsl:when test="$elementValue='MYKL'"/>
    <xsl:when test="$elementValue='NLAM'"/>
    <xsl:when test="$elementValue='NZAU'"/>
    <xsl:when test="$elementValue='NZWE'"/>
    <xsl:when test="$elementValue='PAPC'"/>
    <xsl:when test="$elementValue='PHMA'"/>
    <xsl:when test="$elementValue='PLWA'"/>
    <xsl:when test="$elementValue='RUMO'"/>
    <xsl:when test="$elementValue='SARI'"/>
    <xsl:when test="$elementValue='SGSI'"/>
    <xsl:when test="$elementValue='SKBR'"/>
    <xsl:when test="$elementValue='THBA'"/>
    <xsl:when test="$elementValue='TRAN'"/>
    <xsl:when test="$elementValue='TWTA'"/>
    <xsl:when test="$elementValue='USCH'"/>
    <xsl:when test="$elementValue='USLA'"/>
    <xsl:when test="$elementValue='ZAJO'"/>
    <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
  </xsl:choose>

</xsl:template>


<xsl:template name="isValidCurrency">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>
  <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> element. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>

  <xsl:choose>
    <xsl:when test="$productType='CDS'">
      <xsl:choose>
        <xsl:when test="$elementValue='CHF'"/>
        <xsl:when test="$elementValue='EUR'"/>
        <xsl:when test="$elementValue='GBP'"/>
        <xsl:when test="$elementValue='JPY'"/>
        <xsl:when test="$elementValue='USD'"/>
        <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
      </xsl:choose>      
    </xsl:when>      
    <xsl:otherwise>
      <xsl:choose>
        <xsl:when test="$elementValue='CAD'"/>
        <xsl:when test="$elementValue='CHF'"/>
        <xsl:when test="$elementValue='DKK'"/>
        <xsl:when test="$elementValue='EUR'"/>
        <xsl:when test="$elementValue='GBP'"/>
        <xsl:when test="$elementValue='JPY'"/>
        <xsl:when test="$elementValue='NOK'"/>
        <xsl:when test="$elementValue='SEK'"/>
        <xsl:when test="$elementValue='USD'"/>
        <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
      </xsl:choose>    
    </xsl:otherwise>
  </xsl:choose>
</xsl:template>


<xsl:template name="isValidMasterAgreementType">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>
  <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> element. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>

  <xsl:choose>
    <xsl:when test="$productType='CDS'">
      <xsl:choose>
        <xsl:when test="$elementValue='ISDA'"/>
        <xsl:when test="$elementValue='AFB/FBF'"/>
        <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
      </xsl:choose>
    </xsl:when>
  </xsl:choose>
</xsl:template>


<xsl:template name="isValidNumber">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="minIncl"/>
  <xsl:param name="maxIncl"/>
  <xsl:param name="maxDecs"/>
  <xsl:param name="context"/>

  <xsl:choose>
    <xsl:when test="string(number($elementValue)) !='NaN' and not(contains($elementValue,' ')) and not(contains($elementValue,'e'))">
      <xsl:if test="number($elementValue) &lt; $minIncl or number($elementValue) &gt; $maxIncl">
        <error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$elementName"/> is outside allowable range; minIncl=<xsl:value-of select="$minIncl"/>, maxIncl=<xsl:value-of select="$maxIncl"/>. Value = '<xsl:value-of select="$elementValue"/>'.</text></error>
      </xsl:if>
    </xsl:when>
    <xsl:otherwise>
      <error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$elementName"/> is not a valid number. Value = '<xsl:value-of select="$elementValue"/>'.</text></error>
    </xsl:otherwise>
  </xsl:choose>

  <xsl:if test="string-length(substring-after($elementValue,'.')) &gt; $maxDecs"><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$elementName"/> has too many decimal places; maxDecs=<xsl:value-of select="$maxDecs"/>. Value = '<xsl:value-of select="$elementValue"/>'.</text></error></xsl:if>

</xsl:template>


<xsl:template name="isValidIntegerNumber">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="minIncl"/>
  <xsl:param name="maxIncl"/>
  <xsl:param name="context"/>

  <xsl:choose>
    <xsl:when test="string(number($elementValue)) != 'NaN' and not(contains($elementValue,'.')) and not(contains($elementValue,' '))">
      <xsl:if test="number($elementValue) &lt; $minIncl or number($elementValue) &gt; $maxIncl">
        <error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$elementName"/> is outside allowable range; minIncl=<xsl:value-of select="$minIncl"/>, maxIncl=<xsl:value-of select="$maxIncl"/>. Value = '<xsl:value-of select="$elementValue"/>'.</text></error>
      </xsl:if>
    </xsl:when>
    <xsl:otherwise>
      <error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$elementName"/> is not a valid integer number. Value = '<xsl:value-of select="$elementValue"/>'.</text></error>
    </xsl:otherwise>
  </xsl:choose>

</xsl:template>


<xsl:template name="isValidPeriod">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>
  <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> element for product type of '<xsl:value-of select="$productType"/>'. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>

  <xsl:if test="not($productType='OIS')">
    <xsl:choose>
      <xsl:when test="$elementValue='D'"/>
      <xsl:when test="$elementValue='M'"/>
      <xsl:when test="$elementValue='Y'"/>
      <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
    </xsl:choose>
  </xsl:if>

  <xsl:if test="$productType='OIS'">
    <xsl:choose>
      <xsl:when test="$elementValue='D'"/>
      <xsl:when test="$elementValue='M'"/>
      <xsl:when test="$elementValue='Y'"/>
      <xsl:when test="$elementValue='T'"/>
      <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
    </xsl:choose>
  </xsl:if>

</xsl:template>


<xsl:template name="isValidPeriodMultiplier">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>
  <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> element. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>

  <xsl:choose>
    <xsl:when test="not(contains($elementValue,'.'))">
      <xsl:if test="string(number($elementValue)) ='NaN'">
        <error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error>
      </xsl:if>
    </xsl:when>
    <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
  </xsl:choose>
</xsl:template>


<xsl:template name="isValidProductType">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>

  <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> element when SWBML version = "<xsl:value-of select="$version"/>". Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
  <xsl:if test="$version='4-0'">
    <xsl:choose>
      <xsl:when test="$elementValue='CDS'"/>
      <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
    </xsl:choose>
  </xsl:if>

</xsl:template>

<xsl:template name="isValidRestructuringType">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>
  <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> element. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>

  <xsl:choose>
    <xsl:when test="$elementValue='R'"/>
    <xsl:when test="$elementValue='ModR'"/>
    <xsl:when test="$elementValue='ModModR'"/>
    <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
  </xsl:choose>
</xsl:template>

<xsl:template name="isValidRollConvention">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>

  <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> element for product type of '<xsl:value-of select="$productType"/>'. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>

  <xsl:choose>
      <xsl:when test="$productType='CDS'">
      <xsl:choose>
        <xsl:when test="$elementValue='EOM'"/>
        <xsl:when test="$elementValue='1'"/>
        <xsl:when test="$elementValue='2'"/>
        <xsl:when test="$elementValue='3'"/>
        <xsl:when test="$elementValue='4'"/>
        <xsl:when test="$elementValue='5'"/>
        <xsl:when test="$elementValue='6'"/>
        <xsl:when test="$elementValue='7'"/>
        <xsl:when test="$elementValue='8'"/>
        <xsl:when test="$elementValue='9'"/>
        <xsl:when test="$elementValue='10'"/>
        <xsl:when test="$elementValue='11'"/>
        <xsl:when test="$elementValue='12'"/>
        <xsl:when test="$elementValue='13'"/>
        <xsl:when test="$elementValue='14'"/>
        <xsl:when test="$elementValue='15'"/>
        <xsl:when test="$elementValue='16'"/>
        <xsl:when test="$elementValue='17'"/>
        <xsl:when test="$elementValue='18'"/>
        <xsl:when test="$elementValue='19'"/>
        <xsl:when test="$elementValue='20'"/>
        <xsl:when test="$elementValue='21'"/>
        <xsl:when test="$elementValue='22'"/>
        <xsl:when test="$elementValue='23'"/>
        <xsl:when test="$elementValue='24'"/>
        <xsl:when test="$elementValue='25'"/>
        <xsl:when test="$elementValue='26'"/>
        <xsl:when test="$elementValue='27'"/>
        <xsl:when test="$elementValue='28'"/>
        <xsl:when test="$elementValue='29'"/>
        <xsl:when test="$elementValue='30'"/>
        <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
      </xsl:choose>
    </xsl:when>
    <xsl:when test="$productType='OIS'">
      <xsl:choose>
        <xsl:when test="$elementValue='NONE'"/>
        <xsl:when test="$elementValue='EOM'"/>
        <xsl:when test="$elementValue='1'"/>
        <xsl:when test="$elementValue='2'"/>
        <xsl:when test="$elementValue='3'"/>
        <xsl:when test="$elementValue='4'"/>
        <xsl:when test="$elementValue='5'"/>
        <xsl:when test="$elementValue='6'"/>
        <xsl:when test="$elementValue='7'"/>
        <xsl:when test="$elementValue='8'"/>
        <xsl:when test="$elementValue='9'"/>
        <xsl:when test="$elementValue='10'"/>
        <xsl:when test="$elementValue='11'"/>
        <xsl:when test="$elementValue='12'"/>
        <xsl:when test="$elementValue='13'"/>
        <xsl:when test="$elementValue='14'"/>
        <xsl:when test="$elementValue='15'"/>
        <xsl:when test="$elementValue='16'"/>
        <xsl:when test="$elementValue='17'"/>
        <xsl:when test="$elementValue='18'"/>
        <xsl:when test="$elementValue='19'"/>
        <xsl:when test="$elementValue='20'"/>
        <xsl:when test="$elementValue='21'"/>
        <xsl:when test="$elementValue='22'"/>
        <xsl:when test="$elementValue='23'"/>
        <xsl:when test="$elementValue='24'"/>
        <xsl:when test="$elementValue='25'"/>
        <xsl:when test="$elementValue='26'"/>
        <xsl:when test="$elementValue='27'"/>
        <xsl:when test="$elementValue='28'"/>
        <xsl:when test="$elementValue='29'"/>
        <xsl:when test="$elementValue='30'"/>
        <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
      </xsl:choose>
    </xsl:when>
    <xsl:when test="not($productType='OIS')">
      <xsl:choose>
        <xsl:when test="$elementValue='EOM'"/>
        <xsl:when test="$elementValue='IMM'"/>
        <xsl:when test="$elementValue='1'"/>
        <xsl:when test="$elementValue='2'"/>
        <xsl:when test="$elementValue='3'"/>
        <xsl:when test="$elementValue='4'"/>
        <xsl:when test="$elementValue='5'"/>
        <xsl:when test="$elementValue='6'"/>
        <xsl:when test="$elementValue='7'"/>
        <xsl:when test="$elementValue='8'"/>
        <xsl:when test="$elementValue='9'"/>
        <xsl:when test="$elementValue='10'"/>
        <xsl:when test="$elementValue='11'"/>
        <xsl:when test="$elementValue='12'"/>
        <xsl:when test="$elementValue='13'"/>
        <xsl:when test="$elementValue='14'"/>
        <xsl:when test="$elementValue='15'"/>
        <xsl:when test="$elementValue='16'"/>
        <xsl:when test="$elementValue='17'"/>
        <xsl:when test="$elementValue='18'"/>
        <xsl:when test="$elementValue='19'"/>
        <xsl:when test="$elementValue='20'"/>
        <xsl:when test="$elementValue='21'"/>
        <xsl:when test="$elementValue='22'"/>
        <xsl:when test="$elementValue='23'"/>
        <xsl:when test="$elementValue='24'"/>
        <xsl:when test="$elementValue='25'"/>
        <xsl:when test="$elementValue='26'"/>
        <xsl:when test="$elementValue='27'"/>
        <xsl:when test="$elementValue='28'"/>
        <xsl:when test="$elementValue='29'"/>
        <xsl:when test="$elementValue='30'"/>
        <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
      </xsl:choose>
    </xsl:when>
  </xsl:choose>

</xsl:template>

</xsl:stylesheet>