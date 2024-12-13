<?xml version="1.0"?>
<xsl:stylesheet xmlns:xsl="http://www.w3.org/1999/XSL/Transform" xmlns:fpml="http://www.fpml.org/2005/FpML-4-2" xmlns:common="http://exslt.org/common" exclude-result-prefixes="fpml common" version="1.0">
  <xsl:import href="CrossAssetValidation.xsl"/>
  <xsl:import href="swbml-validation-reporting.xsl"/>
  <xsl:variable name="version">
    <xsl:value-of select="/fpml:SWBML/@version"/>
  </xsl:variable>
  <xsl:variable name="assetClass">Rates</xsl:variable>
  <xsl:variable name="productType">
    <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbProductType"/>
  </xsl:variable>
  <xsl:variable name="FpMLVersion">
    <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/@version"/>
  </xsl:variable>
  <!-- Adding variables for broker Allocation checks. by ANgelo, 20/04/2009. Changes START here-->
  <xsl:variable name="isAllocatedTrade">
    <xsl:choose>
      <xsl:when test="/fpml:SWBML//fpml:swbAllocations">1</xsl:when>
      <xsl:otherwise>0</xsl:otherwise>
    </xsl:choose>
  </xsl:variable>
  <xsl:variable name="isEmptyBlockTrade">
    <xsl:choose>
      <xsl:when test="/fpml:SWBML//fpml:swbBlockTrade">1</xsl:when>
      <xsl:otherwise>0</xsl:otherwise>
    </xsl:choose>
  </xsl:variable>
  <xsl:variable name="blockIndependentAmountCurrency">
    <xsl:if test="/fpml:SWBML//fpml:swbStructuredTradeDetails//fpml:collateral">
      <xsl:value-of select="/fpml:SWBML//fpml:swbStructuredTradeDetails//fpml:collateral/fpml:independentAmount/fpml:paymentDetail/fpml:paymentAmount/fpml:currency"/>
    </xsl:if>
  </xsl:variable>
  <!-- Adding variables for broker Allocation checks. by ANgelo, 20/04/2009. Changes END here-->
  <xsl:variable name="isPrimeBrokerTrade">
    <xsl:choose>
      <xsl:when test="/fpml:SWBML/fpml:swbGiveUp">1</xsl:when>
      <xsl:otherwise>0</xsl:otherwise>
    </xsl:choose>
  </xsl:variable>
  <xsl:variable name="fixedLeg">
    <xsl:choose>
      <xsl:when test="$productType='ZC Inflation Swap'">
        <xsl:choose>
          <xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=1]/fpml:calculationPeriodAmount/fpml:calculation/fpml:inflationRateCalculation">2</xsl:when>
          <xsl:otherwise>1</xsl:otherwise>
        </xsl:choose>
      </xsl:when>
      <xsl:otherwise>
        <xsl:choose>
          <xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=1]/fpml:resetDates">2</xsl:when>
          <xsl:otherwise>1</xsl:otherwise>
        </xsl:choose>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:variable>
  <xsl:variable name="floatingLeg">
    <xsl:choose>
      <xsl:when test="$productType='ZC Inflation Swap'">
        <xsl:choose>
          <xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=1]/fpml:calculationPeriodAmount/fpml:calculation/fpml:inflationRateCalculation">1</xsl:when>
          <xsl:otherwise>2</xsl:otherwise>
        </xsl:choose>
      </xsl:when>
      <xsl:when test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
        <xsl:choose>
          <xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[1][@id='floatingLeg']">1</xsl:when>
          <xsl:otherwise>2</xsl:otherwise>
        </xsl:choose>
      </xsl:when>
      <xsl:otherwise>
        <xsl:choose>
          <xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=1]/fpml:resetDates">1</xsl:when>
          <xsl:otherwise>2</xsl:otherwise>
        </xsl:choose>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:variable>
  <xsl:variable name="floatingLeg2">
    <xsl:choose>
      <!-- Occurs in Single Currency Basis Swap or Cross Currency Basis Swap products-->
      <xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[1][@id='floatingLeg2']">1</xsl:when>
      <xsl:otherwise>2</xsl:otherwise>
    </xsl:choose>
  </xsl:variable>
  <xsl:variable name="tradeCurrency">
    <xsl:choose>
      <xsl:when test="$productType='Cross Currency IRS'">
        <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:currency"/>
      </xsl:when>
      <xsl:otherwise>
        <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:currency"/>
        <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:capFloor/fpml:capFloorStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:currency"/>
        <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:fra/fpml:notional/fpml:currency"/>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:variable>
  <xsl:variable name="MarkToMarket">
    <!--only for Cross Currency Basis Swap-->
    <xsl:choose>
      <xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:fxLinkedNotionalSchedule">true</xsl:when>
      <xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:fxLinkedNotionalSchedule">true</xsl:when>
      <xsl:otherwise>false</xsl:otherwise>
    </xsl:choose>
  </xsl:variable>
  <xsl:variable name="tradeCurrency2">
    <!--only for Cross Currency IRS-->
    <xsl:choose>
      <xsl:when test="$productType='Cross Currency IRS'">
        <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:currency"/>
        <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:fxLinkedNotionalSchedule/fpml:varyingNotionalCurrency"/>
      </xsl:when>
      <xsl:otherwise>
        <!--only for Cross Currency Basis Swap-->
        <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:currency"/>
        <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:fxLinkedNotionalSchedule/fpml:varyingNotionalCurrency"/>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:variable>
  <xsl:variable name="fixedPaymentFreq">
    <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:paymentDates/fpml:paymentFrequency/fpml:periodMultiplier"/>
    <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:paymentDates/fpml:paymentFrequency/fpml:period"/>
  </xsl:variable>
  <xsl:variable name="floatPaymentFreq">
    <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:paymentDates/fpml:paymentFrequency/fpml:periodMultiplier"/>
    <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:paymentDates/fpml:paymentFrequency/fpml:period"/>
  </xsl:variable>
  <xsl:variable name="interestRateSwapType">
    <xsl:choose>
      <xsl:when test="($productType='SingleCurrencyInterestRateSwap' and $fixedPaymentFreq = '1T' and /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodAmount/fpml:knownAmountSchedule and /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation )">
        <xsl:value-of select="'zeroCouponInterestRateSwapWithFixedAmount'"/>
      </xsl:when>
      <xsl:when test="($productType='SingleCurrencyInterestRateSwap' and $fixedPaymentFreq = '1T' and /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation and /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodAmount/fpml:calculation)">
        <xsl:value-of select="'zeroCouponInterestRateSwapWithFixedNotional'"/>
      </xsl:when>
      <xsl:otherwise>
        <xsl:value-of select="'someOtherInterestRateProduct'"/>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:variable>
  <xsl:variable name="interestRateSwapFloatingLegType">
    <xsl:choose>
      <xsl:when test="($productType='SingleCurrencyInterestRateSwap' and $floatPaymentFreq = '1T' )">
        <xsl:value-of select="'zeroCouponInterestRateSwapFloatingLeg'"/>
      </xsl:when>
      <xsl:otherwise>
        <xsl:value-of select="'aNonZCIRSFloatingLeg'"/>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:variable>
  <xsl:variable name="isZeroCouponInterestRateSwap">
    <xsl:choose>
      <xsl:when test="($interestRateSwapType='zeroCouponInterestRateSwapWithFixedAmount' or $interestRateSwapType='zeroCouponInterestRateSwapWithFixedNotional')">
        <xsl:value-of select="'true'"/>
      </xsl:when>
      <xsl:otherwise>
        <xsl:value-of select="'false'"/>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:variable>
  <xsl:variable name="reportingData.rtf">
    <xsl:apply-templates select="/fpml:SWBML/fpml:swbTradeEventReportingDetails" mode="mapReportingData"/>
    <xsl:apply-templates select="/fpml:SWBML/fpml:swbPrivatePartyTradeEventReportingDetails" mode="mapReportingData"/>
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
    <xsl:apply-templates select="fpml:SWBML" mode="get-reporting-data"/>
  </xsl:template>
  <!-- this match is used by xsltproc and Xalan -->
  <xsl:template match="/fpml:SWBML[function-available('common:node-set')]" mode="get-reporting-data">
    <xsl:apply-templates select=".">
      <xsl:with-param name="reportingData" select="common:node-set($reportingData.rtf)"/>
    </xsl:apply-templates>
  </xsl:template>
  <!-- this match is used by xmlspy -->
  <xsl:template match="/fpml:SWBML[not(function-available('common:node-set'))]" mode="get-reporting-data">
    <xsl:apply-templates select=".">
      <xsl:with-param name="reportingData" select="$reportingData.rtf"/>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:SWBML">
    <xsl:param name="reportingData"/>
    <xsl:variable name="newContext">In <xsl:value-of select="local-name()"/>
		</xsl:variable>
    <results version="1.0">
      <!--Test for invalid version attribute-->
      <xsl:if test="not($version='4-2')">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Invalid version attribute. Value = '<xsl:value-of select="$version"/>'.</text>
        </error>
      </xsl:if>
      <xsl:apply-templates select="fpml:swbHeader">
        <xsl:with-param name="context">
          <xsl:value-of select="$newContext"/>
        </xsl:with-param>
      </xsl:apply-templates>
      <xsl:apply-templates select="fpml:swbGiveUp">
        <xsl:with-param name="context">
          <xsl:value-of select="$newContext"/>
        </xsl:with-param>
      </xsl:apply-templates>
      <!-- Adding Validations call for broker Allocation API submissions. by ANgelo, 20/04/2009. Changes START here-->
      <xsl:apply-templates select="fpml:swbAllocations">
        <xsl:with-param name="context">
          <xsl:value-of select="$newContext"/>
        </xsl:with-param>
      </xsl:apply-templates>
      <!-- Adding Validations call for broker Allocation API submissions. by ANgelo, 20/04/2009. Changes END here-->
      <xsl:apply-templates select="fpml:swbStructuredTradeDetails">
        <xsl:with-param name="context">
          <xsl:value-of select="$newContext"/>
        </xsl:with-param>
      </xsl:apply-templates>
      <!-- Adding Validations call for Regulatory Reporting by JH-->
      <xsl:call-template name="swbTradeEventReportingDetails">
        <xsl:with-param name="context">
          <xsl:value-of select="$newContext"/>
        </xsl:with-param>
        <xsl:with-param name="reportingData" select="$reportingData"/>
      </xsl:call-template>
    </results>
  </xsl:template>
  <xsl:template match="fpml:swbHeader">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test that fpml:swbRecipient/partyReference/@href values are not the same-->
    <xsl:variable name="href1">
      <xsl:value-of select="fpml:swbRecipient[1]/fpml:partyReference/@href"/>
    </xsl:variable>
    <xsl:variable name="href2">
      <xsl:value-of select="fpml:swbRecipient[2]/fpml:partyReference/@href"/>
    </xsl:variable>
    <xsl:if test="$href1=$href2">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** swbRecipient[1]/partyReference/@href and swbRecipient[2]/partyReference/@href values must not be the same.</text>
      </error>
    </xsl:if>
    <!--Test for empty or missing swbBrokerTradeId-->
    <xsl:variable name="swbBrokerTradeId">
      <xsl:value-of select="fpml:swbBrokerTradeId"/>
    </xsl:variable>
    <xsl:if test="$swbBrokerTradeId=''">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Empty or missing swbBrokerTradeId.</text>
      </error>
    </xsl:if>
    <!--Test that swbBrokerTradeId string length does not exceed 40 characters-->
    <xsl:if test="string-length($swbBrokerTradeId) &gt; 40">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Invalid swbBrokerTradeId string length. Exceeded max length of 40 characters.</text>
      </error>
    </xsl:if>
    <xsl:if test="fpml:swbBrokerLegId">
      <xsl:variable name="swbBrokerLegId">
        <xsl:value-of select="fpml:swbBrokerLegId"/>
      </xsl:variable>
      <!--Test for empty swbBrokerLegId-->
      <xsl:if test="$swbBrokerLegId=''">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Empty swbBrokerLegId element.</text>
        </error>
      </xsl:if>
      <!--Test that swbBrokerLegId string length does not exceed 20 characters-->
      <xsl:if test="string-length($swbBrokerLegId) &gt; 20">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Invalid swbBrokerLegId element value length. Exceeded max length of 20 characters.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test for empty or missing swbTradeSource -->
    <xsl:variable name="swbTradeSource">
      <xsl:value-of select="fpml:swbTradeSource"/>
    </xsl:variable>
    <xsl:if test="$swbTradeSource=''">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Empty or missing swbTradeSource.</text>
      </error>
    </xsl:if>
    <xsl:apply-templates select="fpml:swbRecipient">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:swbRecipient">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>]</xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test that fpml:swbRecipient/@id does not contain space characters-->
    <xsl:variable name="id">
      <xsl:value-of select="./@id"/>
    </xsl:variable>
    <xsl:if test="contains($id,' ')">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Invalid swbRecipient/@id value. Space characters are not allowed. Value = '<xsl:value-of select="$id"/>'.</text>
      </error>
    </xsl:if>
    <!--Test that fpml:swbRecipient/@id string length does not exceed 40 characters-->
    <xsl:if test="string-length($id) &gt; 40">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Invalid swbRecipient/@id string length. Exceeded max length of 40 characters.</text>
      </error>
    </xsl:if>
    <!--Test for partyReference/@href value of 'partyA' or 'partyB'-->
    <xsl:variable name="href">
      <xsl:value-of select="fpml:partyReference/@href"/>
    </xsl:variable>
    <xsl:choose>
      <xsl:when test="$href='partyA'"/>
      <xsl:when test="$href='partyB'"/>
      <xsl:when test="$href='partyC'"/>
      <xsl:when test="$href='partyD'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Missing or invalid partyReference/@href value. Value = '<xsl:value-of select="$href"/>'.</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
    <!--Test for empty swbUserName element if present-->
    <xsl:if test="fpml:swbUserName[.='']">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Empty swbUserName.</text>
      </error>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:swbGiveUp">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <xsl:variable name="hrefC">
      <xsl:value-of select="fpml:swbCustomerTransaction/fpml:swbCustomer/@href"/>
    </xsl:variable>
    <xsl:variable name="hrefD">
      <xsl:value-of select="fpml:swbInterDealerTransaction/fpml:swbExecutingDealer/@href"/>
    </xsl:variable>
    <xsl:variable name="hrefCPB">
      <xsl:value-of select="fpml:swbCustomerTransaction/fpml:swbPrimeBroker/@href"/>
    </xsl:variable>
    <xsl:variable name="hrefDPB">
      <xsl:value-of select="fpml:swbInterDealerTransaction/fpml:swbPrimeBroker/@href"/>
    </xsl:variable>
    <xsl:variable name="hrefG">
      <xsl:value-of select="fpml:swbExecutingDealerCustomerTransaction/fpml:swbExecutingDealer/@href"/>
    </xsl:variable>
    <!-- Test that Executing Dealer is set to 'partyA' and Customer is set to 'partyB' -->
    <xsl:if test="$hrefD != 'partyA'">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>***  Invalid party reference specified for Executing Dealer. Expecting 'partyA'. Value = '<xsl:value-of select="$hrefD"/>'.***.</text>
      </error>
    </xsl:if>
    <xsl:if test="$hrefC != 'partyB'">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>***  Invalid party reference specified for Customer. Expecting 'partyB'. Value = '<xsl:value-of select="$hrefC"/>'.***.</text>
      </error>
    </xsl:if>
    <!-- Test for PB supported products -->
    <xsl:if test="not($productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Single Currency Basis Swap' or $productType='FRA') and ($isPrimeBrokerTrade='1')">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>***  Broker submission of prime brokered trades is only supported for IRS, OIS, FRA and Single Currency Basis Swap  products***.</text>
      </error>
    </xsl:if>
    <!--Test that swbExecutingDealerCustomerTransaction/swbExecutingDealer/@href and swbInterDealerTransaction/swbExecutingDealer/@href values are not the same-->
    <xsl:if test="$hrefG=$hrefD">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** swbExecutingDealerCustomerTransaction/swbExecutingDealer/@href and swbInterDealerTransaction/swbExecutingDealer/@href values must not be the same.</text>
      </error>
    </xsl:if>
    <!--Test that swbExecutingDealerCustomerTransaction/swbExecutingDealer/@href and swbCustomerTransaction/:swbCustomer/@href values are not the same-->
    <xsl:if test="$hrefG=$hrefC">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** swbExecutingDealerCustomerTransaction/swbExecutingDealer/@href and swbCustomerTransaction/swbCustomer/@href values must not be the same.</text>
      </error>
    </xsl:if>
    <!--Test that swbExecutingDealerCustomerTransaction/swbExecutingDealer/@href and swbCustomerTransaction/swbPrimeBroker/@href values are not the same-->
    <xsl:if test="$hrefG=$hrefCPB">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** swbExecutingDealerCustomerTransaction/swbExecutingDealer/@href and swbCustomerTransaction/swbPrimeBroker/@href values must not be the same.</text>
      </error>
    </xsl:if>
    <!--Test that swbExecutingDealerCustomerTransaction/swbExecutingDealer/@href and swbInterDealerTransaction/swbPrimeBroker/@href values are not the same-->
    <xsl:if test="$hrefG=$hrefDPB">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** swbExecutingDealerCustomerTransaction/swbExecutingDealer/@href and swbInterDealerTransaction/swbPrimeBroker/@href values must not be the same.</text>
      </error>
    </xsl:if>
    <!--Test that swbExecutingDealerCustomerTransaction/swbExecutingDealer/@href references a //fpml:FpML/fpml:party/@id-->
    <xsl:if test="fpml:swbExecutingDealerCustomerTransaction">
      <xsl:if test="not(//fpml:FpML/fpml:party[@id=$hrefG])">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** swbExecutingDealerCustomerTransaction/swbExecutingDealer/@href does not reference a valid FpML/trade/party/@id. Value = '<xsl:value-of select="$hrefG"/>'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that swbCustomerTransaction/swbCustomer/@href and swbInterDealerTransaction/swbExecutingDealer/@href values are not the same-->
    <xsl:if test="$hrefC=$hrefD">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** swbCustomerTransaction/swbCustomer/@href and swbInterDealerTransaction/swbExecutingDealer/@href values must not be the same.</text>
      </error>
    </xsl:if>
    <!--Test that swbCustomerTransaction/swbCustomer/@href and swbCustomerTransaction/swbPrimeBroker/@href values are not the same-->
    <xsl:if test="$hrefC=$hrefCPB">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** swbCustomerTransaction/swbCustomer/@href and swbCustomerTransaction/swbPrimeBroker/@href values must not be the same.</text>
      </error>
    </xsl:if>
    <!--Test that swbInterDealerTransaction/swbExecutingDealer/@href and swbCustomerTransaction/swbPrimeBroker/@href values are not the same-->
    <xsl:if test="$hrefD=$hrefCPB">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** swbInterDealerTransaction/swbExecutingDealer/@href and swbCustomerTransaction/swbPrimeBroker/@href values must not be the same.</text>
      </error>
    </xsl:if>
    <!--Test that swbInterDealerTransaction/swbExecutingDealer/@href and swbInterDealerTransaction/swbPrimeBroker/@href values are not the same-->
    <xsl:if test="$hrefD=$hrefDPB">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** swbInterDealerTransaction/swbExecutingDealer/@href and swbInterDealerTransaction/swbPrimeBroker/@href values must not be the same.</text>
      </error>
    </xsl:if>
    <!--Test that swbCustomerTransaction/swbCustomer/@href and swbInterDealerTransaction/swbPrimeBroker/@href values are not the same-->
    <xsl:if test="$hrefC=$hrefDPB">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** swbCustomerTransaction/swbCustomer/@href and swbInterDealerTransaction/swbPrimeBroker/@href values must not be the same.</text>
      </error>
    </xsl:if>
    <!--Test that swCustomerTransaction/swCustomer/@href references a //fpml:FpML/fpml:party/@id-->
    <xsl:if test="not(//fpml:FpML/fpml:party[@id=$hrefC])">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** swbCustomerTransaction/swbCustomer/@href does not reference a valid FpML/trade/party/@id. Value = '<xsl:value-of select="$hrefC"/>'.</text>
      </error>
    </xsl:if>
    <!--Test that swbCustomerTransaction/swbPrimeBroker/@href references a //fpml:FpML/fpml:party/@id-->
    <xsl:if test="not(//fpml:FpML/fpml:party[@id=$hrefCPB])">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** swbCustomerTransaction/swbPrimeBroker/@href does not reference a valid FpML/trade/party/@id. Value = '<xsl:value-of select="$hrefCPB"/>'.</text>
      </error>
    </xsl:if>
    <!--Test that swbInterDealerTransaction/swbExecutingDealer/@href references a //fpml:FpML/fpml:party/@id-->
    <xsl:if test="not(//fpml:FpML/fpml:party[@id=$hrefD])">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** swbInterDealerTransaction/swbExecutingDealer/@href does not reference a valid FpML/trade/party/@id. Value = '<xsl:value-of select="$hrefD"/>'.</text>
      </error>
    </xsl:if>
    <!--Test that swbInterDealerTransaction/swbPrimeBroker/@href references a //fpml:FpML/fpml:party/@id-->
    <xsl:if test="not(//fpml:FpML/fpml:party[@id=$hrefDPB])">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** swbInterDealerTransaction/swbPrimeBroker/@href does not reference a valid /FpML/trade/party/@id. Value = '<xsl:value-of select="$hrefDPB"/>'.</text>
      </error>
    </xsl:if>
    <!--Test that swbInterDealerTransaction/swbExecutingDealer/@href is a payer or receiver on swap if product type is 'SingleCurrencyInterestRateSwap', 'OIS' or 'Single Currency Basis Swap'-->
    <!--Test that swbCustomerTransaction/swbCustomer/@href is a payer or receiver on swap if product type is 'SingleCurrencyInterestRateSwap', 'OIS' or 'Single Currency Basis Swap'-->
    <xsl:if test="$productType = 'OIS' or $productType = 'SingleCurrencyInterestRateSwap' or $productType='Single Currency Basis Swap'">
      <xsl:if test="($hrefD != //fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:payerPartyReference/@href) and ($hrefD != //fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:receiverPartyReference/@href)">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** swbInterDealerTransaction/swbExecutingDealer/@href must be a payer or receiver on swap if product type is 'SingleCurrencyInterestRateSwap', 'OIS' or 'Single Currency Basis Swap'.</text>
        </error>
      </xsl:if>
      <xsl:if test="($hrefC != //fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:receiverPartyReference/@href) and ($hrefC != //fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:payerPartyReference/@href)">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** swbCustomerTransaction/swbCustomer/@href must be a payer or receiver on swap if product type is 'SingleCurrencyInterestRateSwap', 'OIS' or 'Single Currency Basis Swap'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that ./swEarlyTerminationProvision element is not present if product type is 'IRS' or 'Single Currency Basis Swap'-->
    <xsl:if test="$productType = 'SingleCurrencyInterestRateSwap' or $productType='Single Currency Basis Swap' or $productType = 'OIS'">
      <xsl:if test=".//fpml:swEarlyTerminationProvision">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** ./swEarlyTerminationProvision must not be specified in a Primary Prime Brokered Trade.</text>
        </error>
      </xsl:if>
    </xsl:if>
  </xsl:template>
  <!-- ___________________Adding Validations code for broker Allocation API submissions. by ANgelo, 20/04/2009. Changes START here_________________________________-->
  <xsl:template match="fpml:swbAllocations">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!-- Test to validate that EmptyBlockTrade tag is not present when full allocation splits are being submitted-->
    <xsl:if test="($isAllocatedTrade='1') and ($isEmptyBlockTrade='1')">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Validation 1 BROKEN: Message contains tags that are mutually exclusive: swbBlockTrade and swbAllocations. Please revise and resubmit***.</text>
      </error>
    </xsl:if>
    <!-- Test to validate that Allocation CB and Block CB are not present at the same time on same trade.-->
    <xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbPartyClearingBroker and /fpml:SWBML/fpml:swbAllocations/fpml:swbAllocation/fpml:swbPartyClearingBroker">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Both Allocated CB and Block CB should not be present at the same time***.</text>
      </error>
    </xsl:if>
    <!-- Test to validate that Block CB is not present on Allocated trade.-->
    <xsl:if test="($isAllocatedTrade='1') and /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbPartyClearingBroker">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Block CB should not be present on an Allocated trade***.</text>
      </error>
    </xsl:if>
    <!-- Test to validate that Broker allocations are only allowed for IRS product-->
    <xsl:if test="not($productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Single Currency Basis Swap' or $productType='FRA') and ($isAllocatedTrade='1')">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>***  Validation 2 BROKEN: Broker submission of allocated trades is only supported for IRS, OIS, FRA and Single Currency Basis Swap products***.</text>
      </error>
    </xsl:if>
    <xsl:apply-templates select="fpml:swbAllocation">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:swbAllocation">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>]
		</xsl:variable>
    <xsl:variable name="reportingAllocationData.rtf">
      <xsl:apply-templates select="fpml:swbAllocationReportingDetails/node()" mode="mapReportingData"/>
    </xsl:variable>
    <!--Test that swStreamReference element if present refers to the first leg of the deal-->
    <xsl:choose>
      <xsl:when test="$productType = 'Single Currency Basis Swap' ">
        <xsl:if test="fpml:swbStreamReference and not(fpml:swbStreamReference/@href='floatingLeg')">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** swbStreamReference must reference first floating leg ***</text>
          </error>
        </xsl:if>
      </xsl:when>
      <xsl:otherwise>
        <xsl:if test="fpml:swbStreamReference and not(fpml:swbStreamReference/@href='fixedLeg')">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** swbStreamReference must reference fixed leg ***</text>
          </error>
        </xsl:if>
      </xsl:otherwise>
    </xsl:choose>
    <xsl:if test="$productType = 'OIS' or $productType = 'SingleCurrencyInterestRateSwap' or $productType='Single Currency Basis Swap'">
      <xsl:if test="not(fpml:swbStreamReference)">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** swbStreamReference must be present if product type is 'SingleCurrencyInterestRateSwap', OIS or Single Currency Basis Swap.</text>
        </error>
      </xsl:if>
      <xsl:variable name="payerPartyRef">
        <xsl:value-of select="fpml:payerPartyReference/@href"/>
      </xsl:variable>
      <xsl:variable name="receiverPartyRef">
        <xsl:value-of select="fpml:receiverPartyReference/@href"/>
      </xsl:variable>
      <!--Test that fpml:payerPartyReference/@href and receiverPartyReference/@href values are not the same-->
      <xsl:if test="$payerPartyRef=$receiverPartyRef">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Validation 4a BROKEN: fpml:payerPartyReference/@href and receiverPartyReference/@href values must not be the same.</text>
        </error>
      </xsl:if>
      <!--Test that fpml:payerPartyReference/@href references a //fpml:FpML/fpml:party/@id-->
      <xsl:if test="not(//fpml:FpML/fpml:party[@id=$payerPartyRef])">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Validation 4b BROKEN: fpml:payerPartyReference/@href does not reference a valid FpML/trade/party/@id. Value = '<xsl:value-of select="$payerPartyRef"/>'.</text>
        </error>
      </xsl:if>
      <!--Test that receiverPartyReference/@href references a //fpml:FpML/fpml:party/@id-->
      <xsl:if test="not(//fpml:FpML/fpml:party[@id=$receiverPartyRef])">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Validation 4c BROKEN: receiverPartyReference/@href does not reference a valid FpML/trade/party/@id. Value = '<xsl:value-of select="$receiverPartyRef"/>'.</text>
        </error>
      </xsl:if>
      <!--Test that partyId (legal entity) referenced by fpml:payerPartyReference/@href is not equal to partyId (legal entity) referenced by receiverPartyReference/@href-->
      <xsl:variable name="payerPartyId">
        <xsl:value-of select="//fpml:FpML/fpml:party[@id=$payerPartyRef]/fpml:partyId"/>
      </xsl:variable>
      <xsl:variable name="receiverPartyId">
        <xsl:value-of select="//fpml:FpML/fpml:party[@id=$receiverPartyRef]/fpml:partyId"/>
      </xsl:variable>
      <xsl:if test="$payerPartyId=$receiverPartyId">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Validation 4d BROKEN: partyId (legal entity) referenced by payerPartyReference/@href must not equal partyId (legal entity) referenced by receiverPartyReference/@href.</text>
        </error>
      </xsl:if>
      <xsl:if test="fpml:swbPartyNettingString[2]">
        <xsl:variable name="NettingParty">
          <xsl:value-of select="fpml:swbPartyNettingString[1]/fpml:partyReference/@href"/>
        </xsl:variable>
        <xsl:variable name="NettingParty2">
          <xsl:value-of select="fpml:swbPartyNettingString[2]/fpml:partyReference/@href"/>
        </xsl:variable>
        <xsl:if test="$NettingParty = $NettingParty2">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** Duplicate Allocation partyReference/@href for nettng String is not allowed.</text>
          </error>
        </xsl:if>
        <xsl:if test="($NettingParty != $payerPartyRef) and ($NettingParty != $receiverPartyRef)">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** Allocation partyReference/@href for nettng String does not reference the Payer / Receiver party reference.</text>
          </error>
        </xsl:if>
        <xsl:if test="($NettingParty2 != $payerPartyRef) and ($NettingParty2 != $receiverPartyRef)">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** Allocation partyReference/@href for nettng String does not reference the Payer / Receiver party reference.</text>
          </error>
        </xsl:if>
      </xsl:if>
	  <xsl:if test="fpml:swbPartyCreditAcceptanceToken[2]">
			<xsl:variable name="CreditAcceptanceParty">
				<xsl:value-of select="fpml:swbPartyCreditAcceptanceToken[1]/fpml:partyReference/@href"/>
			</xsl:variable>
			<xsl:variable name="CreditAcceptanceParty2">
				<xsl:value-of select="fpml:swbPartyCreditAcceptanceToken[2]/fpml:partyReference/@href"/>
			</xsl:variable>
			<xsl:if test="$CreditAcceptanceParty = $CreditAcceptanceParty2">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Duplicate Allocation partyReference/@href for credit acceptance token is not allowed.</text>
				</error>
			</xsl:if>
			<xsl:if test="($CreditAcceptanceParty != $payerPartyRef) and ($CreditAcceptanceParty != $receiverPartyRef)">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Allocation partyReference/@href for credit acceptance token does not reference the Buyer / Seller party reference.</text>
				</error>
			</xsl:if>
			<xsl:if test="($CreditAcceptanceParty2 != $payerPartyRef) and ($CreditAcceptanceParty2 != $receiverPartyRef)">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Allocation partyReference/@href for credit acceptance token does not reference the Buyer / Seller party reference.</text>
				</error>
			</xsl:if>
	  </xsl:if>
      <!-- allocatedNotional VALIDATIONS template-->
      <xsl:apply-templates select="fpml:allocatedNotional">
        <xsl:with-param name="context">
          <xsl:value-of select="$newContext"/>
        </xsl:with-param>
      </xsl:apply-templates>
      <!-- independentAmountl VALIDATIONS template-->
      <xsl:apply-templates select="fpml:independentAmount">
        <xsl:with-param name="context">
          <xsl:value-of select="$newContext"/>
        </xsl:with-param>
        <xsl:with-param name="allocPartyA">
          <xsl:value-of select="$payerPartyRef"/>
        </xsl:with-param>
        <xsl:with-param name="allocPartyB">
          <xsl:value-of select="$receiverPartyRef"/>
        </xsl:with-param>
      </xsl:apply-templates>
    </xsl:if>
    <!--Test that fpml:buyerPartyReference element is present if product type is 'FRA''-->
    <xsl:if test="$productType = 'FRA'">
      <xsl:if test="not(fpml:buyerPartyReference)">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>***buyerPartyReference must be present if product type is 'FRA''.</text>
        </error>
      </xsl:if>
      <xsl:variable name="buyerPartyRef">
        <xsl:value-of select="fpml:buyerPartyReference/@href"/>
      </xsl:variable>
      <xsl:variable name="sellerPartyRef">
        <xsl:value-of select="fpml:sellerPartyReference/@href"/>
      </xsl:variable>
      <!--Test that fpml:buyerPartyReference/@href and fpml:sellerPartyReference/@href values are not the same-->
      <xsl:if test="$buyerPartyRef=$sellerPartyRef">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>***buyerPartyReference/@href and sellerPartyReference/@href values must not be the same.</text>
        </error>
      </xsl:if>
      <!--Test that fpml:buyerPartyReference/@href references a //fpml:FpML/fpml:party/@id-->
      <xsl:if test="not(//fpml:FpML/fpml:party[@id=$buyerPartyRef])">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>***buyerPartyReference/@href does not reference a valid /FpML/trade/party/@id. Value = '<xsl:value-of select="$buyerPartyRef"/>'.</text>
        </error>
      </xsl:if>
      <!--Test that fpml:sellerPartyReference/@href references a //fpml:FpML/fpml:party/@id-->
      <xsl:if test="not(//fpml:FpML/fpml:party[@id=$sellerPartyRef])">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>***sellerPartyReference/@href does not reference a valid /FpML/trade/party/@id. Value = '<xsl:value-of select="$sellerPartyRef"/>'.</text>
        </error>
      </xsl:if>
      <xsl:variable name="buyerPartyId">
        <xsl:value-of select="//fpml:FpML/fpml:party[@id=$buyerPartyRef]/fpml:partyId"/>
      </xsl:variable>
      <xsl:variable name="sellerPartyId">
        <xsl:value-of select="//fpml:FpML/fpml:party[@id=$sellerPartyRef]/fpml:partyId"/>
      </xsl:variable>
      <!--Test that partyId (legal entity) referenced by fpml:buyerPartyReference/@href is not equal to partyId (legal entity) referenced by fpml:sellerPartyReference/@href-->
      <xsl:if test="$buyerPartyId=$sellerPartyId">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** partyId (legal entity) referenced by buyerPartyReference/@href must not equal partyId (legal entity) referenced by sellerPartyReference/@href.</text>
        </error>
      </xsl:if>
      <xsl:if test="fpml:swbPartyNettingString[2]">
        <xsl:variable name="NettingParty">
          <xsl:value-of select="fpml:swbPartyNettingString[1]/fpml:partyReference/@href"/>
        </xsl:variable>
        <xsl:variable name="NettingParty2">
          <xsl:value-of select="fpml:swbPartyNettingString[2]/fpml:partyReference/@href"/>
        </xsl:variable>
        <xsl:if test="$NettingParty = $NettingParty2">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** Duplicate Allocation partyReference/@href for nettng String is not allowed.</text>
          </error>
        </xsl:if>
        <xsl:if test="($NettingParty != $buyerPartyRef) and ($NettingParty != $sellerPartyRef)">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** Allocation partyReference/@href for nettng String does not reference the Buyer / Seller party reference.</text>
          </error>
        </xsl:if>
        <xsl:if test="($NettingParty2 != $buyerPartyRef) and ($NettingParty2 != $sellerPartyRef)">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** Allocation partyReference/@href for nettng String does not reference the Buyer / Seller party reference.</text>
          </error>
        </xsl:if>
      </xsl:if>
	  <xsl:if test="fpml:swbPartyCreditAcceptanceToken[2]">
			<xsl:variable name="CreditAcceptanceParty">
				<xsl:value-of select="fpml:swbPartyCreditAcceptanceToken[1]/fpml:partyReference/@href"/>
			</xsl:variable>
			<xsl:variable name="CreditAcceptanceParty2">
				<xsl:value-of select="fpml:swbPartyCreditAcceptanceToken[2]/fpml:partyReference/@href"/>
			</xsl:variable>
			<xsl:if test="$CreditAcceptanceParty = $CreditAcceptanceParty2">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Duplicate Allocation partyReference/@href for credit acceptance token is not allowed.</text>
				</error>
			</xsl:if>
			<xsl:if test="($CreditAcceptanceParty != $buyerPartyRef) and ($CreditAcceptanceParty != $sellerPartyRef)">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Allocation partyReference/@href for credit acceptance token does not reference the Buyer / Seller party reference.</text>
				</error>
			</xsl:if>
			<xsl:if test="($CreditAcceptanceParty2 != $buyerPartyRef) and ($CreditAcceptanceParty2 != $sellerPartyRef)">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Allocation partyReference/@href for credit acceptance token does not reference the Buyer / Seller party reference.</text>
				</error>
			</xsl:if>
	</xsl:if>
      <!-- allocatedNotional VALIDATIONS template-->
      <xsl:apply-templates select="fpml:allocatedNotional">
        <xsl:with-param name="context">
          <xsl:value-of select="$newContext"/>
        </xsl:with-param>
      </xsl:apply-templates>
      <xsl:apply-templates select="fpml:independentAmount">
        <xsl:with-param name="context">
          <xsl:value-of select="$newContext"/>
        </xsl:with-param>
        <xsl:with-param name="allocPartyA">
          <xsl:value-of select="$buyerPartyRef"/>
        </xsl:with-param>
        <xsl:with-param name="allocPartyB">
          <xsl:value-of select="$sellerPartyRef"/>
        </xsl:with-param>
      </xsl:apply-templates>
    </xsl:if>
    <!--Test that swbBrokerTradeId string length does not exceed 200 characters-->
    <xsl:variable name="messageText">
      <xsl:value-of select="fpml:swbBrokerTradeId"/>
    </xsl:variable>
    <xsl:if test="string-length($messageText) &gt; 200">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Invalid swbBrokerTradeId string length. Exceeded max length of 200 characters.</text>
      </error>
    </xsl:if>

    <!--/xsl:if-->
    <!-- Start DF Fields -->
    <!-- New call-template (template is in included .xsl) -->
    <xsl:choose>
      <xsl:when test="function-available('common:node-set')">
        <xsl:call-template name="swbAllocationReportingDetails">
          <xsl:with-param name="reportingAllocationData" select="common:node-set($reportingAllocationData.rtf)"/>
        </xsl:call-template>
      </xsl:when>
      <xsl:otherwise>
        <xsl:call-template name="swbAllocationReportingDetails">
          <xsl:with-param name="reportingAllocationData" select="$reportingAllocationData.rtf"/>
        </xsl:call-template>
      </xsl:otherwise>
    </xsl:choose>
    <!-- End DF Fields -->
  </xsl:template>
  <!--End of Allocation template-->
  <!--Test that there aren't more additionalPayment child elements in swbAllocation than in the block trade-->
  <!--xsl:if test="($blockAdditionalPaymentCount=2 and $isBlockIndependentAmountPresent='true' and $AddPayNumber>1) or ($blockAdditionalPaymentCount=1 and $isBlockIndependentAmountPresent='true' and $AddPayNumber>0) or ($blockAdditionalPaymentCount=1 and $isBlockIndependentAmountPresent!='true' and $AddPayNumber>1) or ($blockAdditionalPaymentCount=0 and $AddPayNumber>0)">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** There must not be more additionalPayment child elements in swbAllocation than in the block trade.</text>
			</error>
		</xsl:if-->
  <!--xsl:if test="$productType = 'OIS' or $productType = 'IRS' or $productType='Single Currency Basis Swap' or $productType='ZCInflationSwap' or $productType='Cross Currency Basis Swap'"-->
  <!--Test that swbStreamReference element is present if product type is 'SingleCurrencyInterestRateSwap', 'OIS or 'Single Currency Basis Swap', 'ZC Inflation Swap' or 'Cross Currency Basis Swap'-->
  <xsl:template match="fpml:allocatedNotional">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <xsl:variable name="allocatedNotionalCurrency">
      <xsl:value-of select="fpml:currency"/>
    </xsl:variable>
    <!--Test for empty or invalid currency-->
    <xsl:call-template name="isValidCurrency">
      <xsl:with-param name="elementName">currency</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:currency"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that allocatedNotional/fpml:currency is equal to the block trade currency-->
    <xsl:if test="$allocatedNotionalCurrency != $tradeCurrency">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Validation 6 BROKEN: allocatedNotional/currency must be the same as the block notional currency within an allocated trade. Value = '<xsl:value-of select="$allocatedNotionalCurrency"/>'.</text>
      </error>
    </xsl:if>
    <!--Test that amount is a valid number and in the range 0.01 to 3999999999999.99-->
    <xsl:variable name="amount">
      <xsl:value-of select="fpml:amount"/>
    </xsl:variable>
    <xsl:call-template name="isValidNumber">
      <xsl:with-param name="elementName">amount</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="$amount"/>
      </xsl:with-param>
      <xsl:with-param name="minIncl">0.01</xsl:with-param>
      <xsl:with-param name="maxIncl">3999999999999.99</xsl:with-param>
      <xsl:with-param name="maxDecs">2</xsl:with-param>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
  </xsl:template>
  <!-- independentAmount VALIDATIONS template-->
  <xsl:template match="fpml:independentAmount">
    <xsl:param name="context"/>
    <xsl:param name="allocPartyA"/>
    <xsl:param name="allocPartyB"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <xsl:variable name="payerPartyRef">
      <xsl:value-of select="fpml:payerPartyReference/@href"/>
    </xsl:variable>
    <xsl:variable name="receiverPartyRef">
      <xsl:value-of select="fpml:receiverPartyReference/@href"/>
    </xsl:variable>
    <!--Test that fpml:payerPartyReference/@href and receiverPartyReference/@href values are not the same-->
    <xsl:if test="$payerPartyRef=$receiverPartyRef">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Validation 9a BROKEN: payerPartyReference/@href and receiverPartyReference/@href values must not be the same.</text>
      </error>
    </xsl:if>
    <!--Test that fpml:payerPartyReference/@href references one of the parties to the allocation-->
    <xsl:if test="$payerPartyRef!=$allocPartyA and $payerPartyRef!=$allocPartyB">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Validation 9b BROKEN: payerPartyReference/@href must reference one of the parties to the allocation.</text>
      </error>
    </xsl:if>
    <!--Test that receiverPartyReference/@href references one of the parties to the allocation-->
    <xsl:if test="$receiverPartyRef!=$allocPartyA and $receiverPartyRef!=$allocPartyB">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Validation 9c BROKEN: receiverPartyReference/@href must reference one of the parties to the allocation.</text>
      </error>
    </xsl:if>
    <xsl:apply-templates select="fpml:paymentDetail">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:paymentDetail">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <xsl:apply-templates select="fpml:paymentAmount">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:paymentAmount">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <xsl:variable name="IA_paymentCurrency">
      <xsl:value-of select="fpml:currency"/>
    </xsl:variable>
    <!--Test for empty or invalid currency-->
    <xsl:call-template name="isValidCurrency">
      <xsl:with-param name="elementName">currency</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:currency"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that IAcurrency is equal to the block IA currency-->
    <!-- Relax/revert this validation after consultation with product. Allow brokers to exclude block IA details when specifying split IA -->
    <!--<xsl:variable name="currency">
			<xsl:value-of select="fpml:currency"/>
		</xsl:variable>
		<xsl:if test="not(ancestor::fpml:collateral)">
			<xsl:if test="$currency!=$blockIndependentAmountCurrency">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Validation  BROKEN: PaymentDetail/PaymentAmount/currency must be the same as the block collateral currency within an allocated trade. Value = '<xsl:value-of select="$currency"/>'.</text>
				</error>
			</xsl:if>
		</xsl:if>-->
    <!--Test that amount is a valid number and in the range 0 to 3999999999999.99-->
    <xsl:variable name="amount">
      <xsl:value-of select="fpml:amount"/>
    </xsl:variable>
    <xsl:call-template name="isValidNumber">
      <xsl:with-param name="elementName">amount</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="$amount"/>
      </xsl:with-param>
      <!-- Change to allow zero amount for IA - Bug 30904 - by ANgelo, 25/08/2009. Change STARTs HERE-->
      <xsl:with-param name="minIncl">0</xsl:with-param>
      <!-- Change to allow zero amount for IA - Bug 30904 - by ANgelo, 25/08/2009. Change END HERE-->
      <xsl:with-param name="maxIncl">3999999999999.99</xsl:with-param>
      <xsl:with-param name="maxDecs">2</xsl:with-param>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
  </xsl:template>
  <!-- Independent Amount VALIDATIONS template-->
  <!-- ___________________Adding Validations code for broker Allocation API submissions. by ANgelo, 20/04/2009. Changes END here_________________________________-->
  <xsl:template match="fpml:swbStructuredTradeDetails">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for empty or invalid swbProductType-->
    <xsl:call-template name="isValidProductType">
      <xsl:with-param name="elementName">swbProductType</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:swbProductType"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test for missing swbExtendedTradeDetails-->
    <xsl:if test="not(fpml:swbExtendedTradeDetails)">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Missing swbExtendedTradeDetails.</text>
      </error>
    </xsl:if>
    <xsl:apply-templates select="fpml:FpML">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:swbExtendedTradeDetails">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <!-- Template for validating Business Conduct Details-->
    <xsl:apply-templates select="fpml:swbBusinessConductDetails">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:FpML">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for missing or invalid version attribute-->
    <xsl:if test="not($FpMLVersion='4-2')">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Missing or invalid version attribute. Value = '<xsl:value-of select="$FpMLVersion"/>'.</text>
      </error>
    </xsl:if>
    <xsl:apply-templates select="fpml:trade">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <!-- If not Allocations and not PrimeBrokered then test that there are 3 or 4 party child elements -->
    <xsl:if test="$isAllocatedTrade=0 and $isPrimeBrokerTrade=0">
      <xsl:if test="(not(count(fpml:party)=3 or count(fpml:party)=4))">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Unexpected number of party child elements encountered. 3 or 4 expected.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!-- If PrimeBrokered or Allocations then test that there are 3 or more party child elements -->
    <xsl:if test="$isAllocatedTrade=1 or $isPrimeBrokerTrade=1">
      <xsl:if test="not(count(fpml:party) &gt;2)">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Unexpected number of party child elements encountered. 3 or more expected.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <xsl:apply-templates select="fpml:party">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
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
    <!--Test that if two otherPartyPayment child elements are present payerPartyReference is different on each-->
    <xsl:if test="fpml:otherPartyPayment[2]">
      <xsl:variable name="href1">
        <xsl:value-of select="fpml:otherPartyPayment[1]/fpml:payerPartyReference/@href"/>
      </xsl:variable>
      <xsl:variable name="href2">
        <xsl:value-of select="fpml:otherPartyPayment[2]/fpml:payerPartyReference/@href"/>
      </xsl:variable>
      <xsl:if test="$href1=$href2">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** otherPartyPayment[1]/payerPartyReference/@href and otherPartyPayment[2]/payerPartyReference/@href must not be the same.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <xsl:apply-templates select="fpml:tradeHeader">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:capFloor">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:fra">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:swap">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:swaption">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:otherPartyPayment">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:calculationAgent">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:documentation">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:swbExtendedTradeDetails">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!-- Test to make sure client clearing is only applicable for trilateral trades e.g. a PB trade-->
    <!-- Need to relax client clearing to only trilateral workflow as we now support bilateral workflow-->
    <!--<xsl:if test="$isPrimeBrokerTrade = '0'">  
		   <xsl:if test="fpml:swbTradeHeader/fpml:swbAutoSendForClearing = 'true'">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Auto send for clearing trades only supported for trilateral workflow.</text>
				</error>
		   </xsl:if>
		   <xsl:if test="fpml:swbTradeHeader/fpml:swbClientClearing = 'true'">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Client clearing trades are only supported for trilateral workflow.</text>
				</error>
		   </xsl:if>
		   <xsl:if test="fpml:swbTradeHeader/fpml:swbClearingHouse/fpml:partyId">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** Clearing house details may only be submitted for trilateral workflow.</text>
				</error>
		   </xsl:if>
		</xsl:if>-->
    <!-- If its a bilateral client clearing deal then ensure the EB and Client party hrefs are submitted-->
    <!-- mandatory clearing -->
    <xsl:apply-templates select="node()/fpml:swbMandatoryClearing">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:if test="fpml:swbTradeHeader/fpml:swbClientClearing='true' and $isPrimeBrokerTrade='0'">
      <xsl:if test="not(fpml:swbTradeHeader//fpml:swbExecutingBroker)">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Missing Executing Broker href element for a bilateral client clearing deal.</text>
        </error>
      </xsl:if>
      <xsl:if test="not(fpml:swbTradeHeader/fpml:swbClearingClient)">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Missing Clearing Client href element for a bilateral client clearing deal.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--If Netting Strings are submitted, test that partyReference/@href references a //fpml:FpML/fpml:party/@id-->
    <xsl:if test="fpml:swbTradeHeader/fpml:swbPartyNettingString">
      <xsl:variable name="NettingParty">
        <xsl:value-of select="fpml:swbTradeHeader/fpml:swbPartyNettingString/fpml:partyReference/@href"/>
      </xsl:variable>
      <xsl:if test="not(//fpml:FpML/fpml:party[@id=$NettingParty])">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** partyReference/@href for nettng String does not reference a valid FpML/party/@id.</text>
        </error>
      </xsl:if>
    </xsl:if>
	<xsl:if test="fpml:swbTradeHeader/fpml:swbPartyCreditAcceptanceToken">
		<xsl:variable name="CreditAcceptanceParty">
			<xsl:value-of select="fpml:swbTradeHeader/fpml:swbPartyCreditAcceptanceToken/fpml:partyReference/@href"/>
		</xsl:variable>
		<xsl:if test="not(//fpml:FpML/fpml:party[@id=$CreditAcceptanceParty])">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** partyReference/@href for credit acceptance token does not reference a valid FpML//party/@id.</text>
				</error>
		</xsl:if>
	</xsl:if>
    <!--If Display LE is specified only for one party on the trade-->
    <xsl:if test="fpml:swbTradeHeader/fpml:swbDisplayPartyLegalEntity">
      <xsl:if test="not(count(fpml:swbTradeHeader/fpml:swbDisplayPartyLegalEntity)=0 or  count(fpml:swbTradeHeader/fpml:swbDisplayPartyLegalEntity)=1)">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>Clearing anonymity can be specified for only one side on the trade.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that swbClearedPhysicalSettlement is only present for Physically Settled Swaptions under ISDA 2006 or later and has a value of 'true'. -->
    <xsl:if test="fpml:swbTradeHeader/fpml:swbClearedPhysicalSettlement">
      <xsl:choose>
        <xsl:when test="not($productType='Swaption')">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** swbClearedPhysicalSettlement should only be present if product type is 'Swaption'.</text>
          </error>
        </xsl:when>
        <xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:swaption/fpml:cashSettlement">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** swbClearedPhysicalSettlement should not be present when cash settlement method specified.</text>
          </error>
        </xsl:when>
        <xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:contractualDefinitions='ISDA2000'">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** swbClearedPhysicalSettlement is not valid under stated swbContractualDefinitions.  Value = '<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:contractualDefinitions"/>'.</text>
          </error>
        </xsl:when>
        <xsl:when test="fpml:swbTradeHeader/fpml:swbClearedPhysicalSettlement !='true'">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** swbClearedPhysicalSettlement must be set to 'true' if present.  Value = '<xsl:value-of select="fpml:swbTradeHeader/fpml:swbClearedPhysicalSettlement"/>'.</text>
          </error>
        </xsl:when>
      </xsl:choose>
    </xsl:if>
    <!--Test for missing swbProductTerm if swbProductType is not equal to 'FRA'-->
    <xsl:if test="not(fpml:swbProductTerm) and not($productType='FRA')">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Missing swbProductTerm.</text>
      </error>
    </xsl:if>
    <!--Test that swbProductTerm is not present if product type is 'FRA'-->
    <xsl:if test="$productType='FRA'">
      <xsl:if test="fpml:swbProductTerm">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** swbProductTerm must not be present if product type is 'FRA'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <xsl:apply-templates select="fpml:swbProductTerm">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <!--Test for empty swbMessageText element if present-->
    <xsl:if test="fpml:swbMessageText">
      <xsl:if test="fpml:swbMessageText=''">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Empty swbMessageText.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that swbMessageText string length does not exceed 200 characters-->
    <xsl:variable name="messageText">
      <xsl:value-of select="fpml:swbMessageText"/>
    </xsl:variable>
    <xsl:if test="string-length($messageText) &gt; 200">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Invalid swbMessageText string length. Exceeded max length of 200 characters.</text>
      </error>
    </xsl:if>
    <!--Test that swbStubPosition is not present if product type is 'FRA'-->
    <xsl:if test="$productType='FRA'">
      <xsl:if test="fpml:swbStubPosition">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** swbStubPosition must not be present if product type is 'FRA'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <xsl:choose>
      <xsl:when test="fpml:swbFrontAndBackStubs">
        <!--Test that swbStubPosition is not 'End' if swbFrontAndBackStubs is present.-->
        <xsl:if test="fpml:swbStubPosition='End'">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** swbStubPosition must be 'Start' if front and back stubs apply.</text>
          </error>
        </xsl:if>
      </xsl:when>
      <xsl:otherwise>
        <xsl:choose>
          <!--Test that swbStubPosition is not 'End' if initial stub specified in FpML and swbFrontAndBackStubs is not present.-->
          <xsl:when test="fpml:swbStubPosition='End'">
            <xsl:if test="(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream/fpml:stubCalculationPeriodAmount/fpml:initialStub or /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:capFloor/fpml:capFloorStream/fpml:stubCalculationPeriodAmount/fpml:initialStub)">
              <error>
                <context>
                  <xsl:value-of select="$newContext"/>
                </context>
                <text>*** swbStubPosition value of 'End' is inconsistent with presence of floating leg /stubCalculationPeriodAmount/initialStub element</text>
              </error>
            </xsl:if>
          </xsl:when>
          <xsl:otherwise>
            <!--Test that swbStubPosition is not 'Start' or missing if final stub specified in FpML and swbFrontAndBackStubs is not present.-->
            <xsl:if test= "(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream/fpml:stubCalculationPeriodAmount/fpml:finalStub or /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:capFloor/fpml:capFloorStream/fpml:stubCalculationPeriodAmount/fpml:finalStub) and fpml:swbStubPosition = 'Start'">
              <error>
                <context>
                  <xsl:value-of select="$newContext"/>
                </context>
                <text>*** swbStubPosition value of '<xsl:value-of select="fpml:swbStubPosition"/>' is inconsistent with presence of floating leg /stubCalculationPeriodAmount/finalStub element</text>
              </error>
            </xsl:if>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:otherwise>
    </xsl:choose>
    <!--Test that swbNoStubLinearInterpolation is not present if stub details explicitly specified in FpML-->
    <xsl:if test="fpml:swbNoStubLinearInterpolation and (/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[@id='floatingLeg']/fpml:stubCalculationPeriodAmount or /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[@id='floatingLeg2']/fpml:stubCalculationPeriodAmount or  /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:capFloor/fpml:capFloorStream[@id='floatingLeg']/fpml:stubCalculationPeriodAmount)">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** swbNoStubLinearInterpolation element and floating leg /stubCalculationPeriodAmount element cannot both be present.</text>
      </error>
    </xsl:if>
    <!--Test that swbStubLength is not present if product type is 'FRA'-->
    <xsl:if test="$productType='FRA'">
      <xsl:if test="fpml:swbStubLength">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** swbStubLength must not be present if product type is 'FRA' or 'CapFloor'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that swbStubLength values are correct and reference valid legs-->
    <xsl:apply-templates select="fpml:swbStubLength">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <!--Test that, if there are 2 swbStubLength values, that they reference different legs-->
    <xsl:if test="count(fpml:swbStubLength)=2">
      <xsl:variable name="href1">
        <xsl:value-of select="fpml:swbStubLength[1]/@href"/>
      </xsl:variable>
      <xsl:variable name="href2">
        <xsl:value-of select="fpml:swbStubLength[2]/@href"/>
      </xsl:variable>
      <xsl:if test="$href1=$href2">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** swbStubLength[1]/@href and swbStubLength[2]/@href values must not be the same.</text>
        </error>
      </xsl:if>
      <!--Test that productType is not CapFloor if 2 swbStubLength elements are specified -->
      <xsl:if test="$productType='CapFloor'">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** A maximum of 1 swbStubLength value can be specified if product type is 'CapFloor'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that swbFrontAndBackStubs/swbNoStubLinearInterpolation is not present if back stub details explicitly specified in FpML-->
    <xsl:if test="fpml:swbFrontAndBackStubs/fpml:swbNoStubLinearInterpolation and (/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[@id='floatingLeg']/fpml:stubCalculationPeriodAmount/fpml:finalStub or /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[@id='floatingLeg2']/fpml:stubCalculationPeriodAmount/fpml:finalStub or /fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:capFloor/fpml:capFloorStream[@id='floatingLeg']/fpml:stubCalculationPeriodAmount/fpml:finalStub)">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** swbFrontAndBackStubs/swbNoStubLinearInterpolation element and floating leg /stubCalculationPeriodAmount element cannot both be present.</text>
      </error>
    </xsl:if>
    <!--Test that swbEarlyTerminationProvision is not present if product type is 'FRA'-->
    <xsl:if test="$productType='FRA'">
      <xsl:if test="fpml:swbEarlyTerminationProvision">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** swbEarlyTerminationProvision must not be present if product type is  'FRA'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <xsl:apply-templates select="fpml:swbEarlyTerminationProvision">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <!--Test that swbAssociatedBonds is not present if product type is 'OIS', 'FRA', 'CapFloor', 'Swaption' or 'Single Currency Basis Swap' or 'Cross Currency Basis Swap'-->
    <xsl:if test="$productType='OIS' or $productType='FRA' or $productType='CapFloor' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
      <xsl:if test="fpml:swbAssociatedBonds">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** swbAssociatedBonds must not be present if product type is 'OIS', 'FRA', 'CapFloor', 'Swaption',  'Single Currency Basis Swap' or 'Cross Currency Basis Swap' or 'Cross Currency IRS'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that swbAssociatedBonds is only present if trade currency is equal to 'USD' or 'CAD'-->
    <xsl:if test="fpml:swbAssociatedBonds">
      <xsl:if test="not($tradeCurrency = 'USD' or $tradeCurrency = 'CAD')">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** swbAssociatedBonds should only be present if trade currency is equal to 'USD' or 'CAD'. Value = '<xsl:value-of select="$tradeCurrency"/>'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <xsl:apply-templates select="fpml:swbAssociatedBonds">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <!--Test that swbAssociatedFuture is only present if product type is 'SingleCurrencyInterestRateSwap'-->
    <xsl:if test="fpml:swbAssociatedFuture">
      <xsl:if test="not($productType='SingleCurrencyInterestRateSwap')">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** swbAssociatedFuture should only be present if product type is 'SingleCurrencyInterestRateSwap'. Value = '<xsl:value-of select="$productType"/>' .</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that swbAssociatedFuture is only present if trade currency is equal to 'EUR' or 'CHF' or 'GBP'-->
    <xsl:if test="fpml:swbAssociatedFuture">
      <xsl:if test="not($tradeCurrency = 'EUR' or $tradeCurrency = 'CHF' or $tradeCurrency = 'GBP' or $tradeCurrency = 'AUD')">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** swbAssociatedFuture should only be present if trade currency is equal to 'EUR' or 'CHF' or 'GBP'. Value = '<xsl:value-of select="$tradeCurrency"/>'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that there are not more than two swbAssociatedFuture elements per party-->
    <xsl:choose>
      <xsl:when test="count(fpml:swbAssociatedFuture[@href='partyA']) &gt; 2">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** No more than two swbAssociatedFuture child elements allowed per party. 'partyA' has <xsl:value-of select="count(fpml:swbAssociatedFuture[@href='partyA'])"/>.</text>
        </error>
      </xsl:when>
      <xsl:when test="count(fpml:swbAssociatedFuture[@href='partyB']) &gt; 2">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** No more than two swbAssociatedFuture child elements allowed per party. 'partyB' has <xsl:value-of select="count(fpml:swbAssociatedFuture[@href='partyB'])"/>.</text>
        </error>
      </xsl:when>
    </xsl:choose>
    <xsl:apply-templates select="fpml:swbAssociatedFuture">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <!--Test that swbFutureValue is only present for product type of 'SingleCurrencyInterestRateSwap' and currency of 'BRL'-->
    <xsl:if test="fpml:swbFutureValue">
      <xsl:if test="not($productType='SingleCurrencyInterestRateSwap' and $tradeCurrency='BRL')">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** swbFutureValue should only be present if product type is 'IRS' and currency is 'BRL''. Values are '<xsl:value-of select="$productType"/>', '<xsl:value-of select="$tradeCurrency"/>'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <xsl:apply-templates select="fpml:swbSettlementProvision">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:swbFutureValue">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <!-- check that swFxCutoffTime is present only if its Mark-to-Market Xxcy Basis Swap -->
    <xsl:if test="fpml:swbFxCutoffTime">
      <xsl:if test="not($productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS')">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** swbFxCutoffTime should only be present if product type is 'Cross Currency Basis Swap' or 'Cross Currency IRS' and MarkToMarket is True.</text>
        </error>
      </xsl:if>
      <xsl:if test="$MarkToMarket!='true' and ($productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS')">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** swbFxCutoffTime should only be present if product type is 'Cross Currency Basis Swap' or 'Cross Currency IRS' and MarkToMarket is True.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <xsl:apply-templates select="fpml:swbFxCutoffTime">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <!-- tests for swbCollateralizedCashPrice-->
    <xsl:if test="fpml:swbCollateralizedCashPrice">
      <xsl:choose>
        <!-- check that swbCollateralizedCashPrice is only present if Swaption-->
        <xsl:when test="not($productType='Swaption')">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** swbCollateralizedCashPrice should only be present if product type is 'Swaption'.</text>
          </error>
        </xsl:when>
        <!-- check that swbCollateralizedCashPrice is not used against ISDA 2000 contractual definitions-->
        <xsl:when test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:contractualDefinitions='ISDA2000'">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** swbCollateralizedCashPrice is not valid under stated swbContractualDefinitions.  Value = '<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:documentation/fpml:contractualDefinitions"/>'.</text>
          </error>
        </xsl:when>
        <!-- if it is valid to use swbCollateralizedCashPrice, check elements within it-->
        <xsl:otherwise>
          <xsl:apply-templates select="fpml:swbCollateralizedCashPrice">
            <xsl:with-param name="context">
              <xsl:value-of select="$newContext"/>
            </xsl:with-param>
          </xsl:apply-templates>
        </xsl:otherwise>
      </xsl:choose>
    </xsl:if>
    <!--Test that swbMandatoryClearingIndicator, if present, is equal to 'true' or 'false'-->
    <xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails//fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbMandatoryClearing/fpml:swbMandatoryClearingIndicator">
      <xsl:call-template name="isValidBoolean">
        <xsl:with-param name="elementName">swbMandatoryClearingIndicator</xsl:with-param>
        <xsl:with-param name="elementValue">
          <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails//fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbMandatoryClearing/fpml:swbMandatoryClearingIndicator"/>
        </xsl:with-param>
        <xsl:with-param name="testNumber"/>
        <xsl:with-param name="context">
          <xsl:value-of select="$newContext"/>
        </xsl:with-param>
      </xsl:call-template>
    </xsl:if>
    <!--Test that if swbMandatoryClearingIndicator is present then swJurisdiction needs to be provided-->
    <xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails//fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbMandatoryClearing/fpml:swbMandatoryClearingIndicator">
      <xsl:variable name="Jurisdiciton">
        <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails//fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbMandatoryClearing/fpml:swbJurisdiction"/>
      </xsl:variable>
      <xsl:if test="$Jurisdiciton=''">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** You must provide a Jurisdiction (swbMandatoryClearing/swbJurisdiction) when specifying a value in swbMandatoryClearing/swbMandatoryClearingIndicator</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that if swbJurisdiction is set to 'JFSA' then swbManadatoryClearingIndicator should only be set if we have an IRS and Currency = JPY and Floating Rate Index = JPY-LIBOR-BBA and (if rolls type = IMM then IMM Float Roll Freq in list (3m;6m) else Float Roll Freq in list (3m;6m) OR a Basis Swap and Currency = JPY and Floating Rate Index = JPY-LIBOR-BBA and Floating Rate Index 2 = JPY-LIBOR-BBA and Designated Maturity in list (3m;6m) and Designated Maturity 2 in list (3m;6m)-->
    <xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails//fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbMandatoryClearing/fpml:swbJurisdiction">
      <xsl:variable name="Jurisdiciton">
        <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails//fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbMandatoryClearing/fpml:swbJurisdiction"/>
      </xsl:variable>
      <!-- commented out to support CFTC and other jurisdictions. Remove this block soon!
			<xsl:if test="$Jurisdiciton!='JFSA'">
				<error>
					<context>
						<xsl:value-of select="$newContext"/>
					</context>
					<text>*** JFSA is the only supported value for swbTradeHeader/swbMandatoryClearing/swbJurisdiction</text>
				</error>
			</xsl:if>
            -->
      <xsl:if test="$Jurisdiciton='JFSA'">
        <xsl:variable name="MandatoryClearingIndicator">
          <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails//fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbMandatoryClearing/fpml:swbMandatoryClearingIndicator"/>
        </xsl:variable>
        <xsl:if test="$productType='SingleCurrencyInterestRateSwap'">
          <xsl:variable name="floatingRateIndex">
            <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails//fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:floatingRateIndex"/>
          </xsl:variable>
          <xsl:variable name="FloatingRollFreq">
            <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails//fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:periodMultiplier"/>
            <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails//fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:period"/>
          </xsl:variable>
          <xsl:if test="($MandatoryClearingIndicator='true' or $MandatoryClearingIndicator='false') and $productType='SingleCurrencyInterestRateSwap'">
            <xsl:if test="not($productType='SingleCurrencyInterestRateSwap' and $tradeCurrency='JPY' and $floatingRateIndex='JPY-LIBOR-BBA' and ($FloatingRollFreq='3M' or $FloatingRollFreq='6M') )">
              <error>
                <context>
                  <xsl:value-of select="$newContext"/>
                </context>
                <text>*** For JFSA, swbMandatoryClearingIndicator can only be set for an IRS (Single Currency Interest Rate Swap) where the trade currency is JPY, Floating Rate Index is JPY-LIBOR-BBA and the Floating Roll Frequency is either 3M or 6M</text>
              </error>
            </xsl:if>
          </xsl:if>
        </xsl:if>
        <xsl:if test="$productType='Single Currency Basis Swap'">
          <xsl:variable name="floatingRateIndex1">
            <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails//fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:floatingRateIndex"/>
          </xsl:variable>
          <xsl:variable name="floatingRateIndex2">
            <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails//fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:floatingRateIndex"/>
          </xsl:variable>
          <xsl:variable name="DesignatedMaturity1">
            <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails//fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:indexTenor/fpml:periodMultiplier"/>
            <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails//fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:indexTenor/fpml:period"/>
          </xsl:variable>
          <xsl:variable name="DesignatedMaturity2">
            <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails//fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:indexTenor/fpml:periodMultiplier"/>
            <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails//fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:indexTenor/fpml:period"/>
          </xsl:variable>
          <xsl:if test="($MandatoryClearingIndicator='true' or $MandatoryClearingIndicator='false') and $productType='Single Currency Basis Swap'">
            <xsl:if test="not($productType='Single Currency Basis Swap' and $tradeCurrency='JPY' and $floatingRateIndex1='JPY-LIBOR-BBA' and $floatingRateIndex2='JPY-LIBOR-BBA' and ($DesignatedMaturity1='3M' or $DesignatedMaturity1='6M') and ($DesignatedMaturity2='3M' or $DesignatedMaturity2='6M'))">
              <error>
                <context>
                  <xsl:value-of select="$newContext"/>
                </context>
                <text>*** For JFSA, swbMandatoryClearingIndicator can only be set for a Single Currency Basis Swap where the trade currency is JPY, Floating Rate Index 1 is JPY-LIBOR-BBA, Floating Rate Index 2 is JPY-LIBOR-BBA, Designated Maturity 1 is either 3M or 6M and Designated Maturity 2 is either 3M or 6M</text>
              </error>
            </xsl:if>
          </xsl:if>
        </xsl:if>
      </xsl:if>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:swbSettlementProvision">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test that the swSettlementCurrency is equal to USD -->
    <xsl:if test="not(fpml:swbSettlementCurrency = 'USD')">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** swbSettlementCurrency must be equal to 'USD'. Value = '<xsl:value-of select="fpml:swbSettlementCurrency"/>'.</text>
      </error>
    </xsl:if>
    <xsl:apply-templates select="fpml:swbNonDeliverableSettlement">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:swbNonDeliverableSettlement">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test that swbReferenceCurrency is present and it is a valid non-deliverable currency-->
    <xsl:call-template name="isValidNonDeliverableCurrency">
      <xsl:with-param name="elementName">swbReferenceCurrency</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:swbReferenceCurrency"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that swbReferenceCurrency is equal to trade currency -->
    <xsl:if test="$tradeCurrency != fpml:swbReferenceCurrency">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** swbReferenceCurrency value of '<xsl:value-of select="fpml:swbReferenceCurrency"/>' must equal Trade Currency of '<xsl:value-of select="$tradeCurrency"/>'.</text>
      </error>
    </xsl:if>
    <!--The swFxFixingDate structure is redundant for non delivereables because it is catered for in FpML 4.2 and above -->
    <xsl:if test="fpml:swbFxFixingSchedule and fpml:swReferenceCurrency!='BRL'">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** swFxFixingSchedule must not be given when swReferenceCurrency value is not 'BRL'.</text>
      </error>
    </xsl:if>
    <xsl:apply-templates select="fpml:swbFxFixingSchedule">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:swbFxFixingSchedule">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <xsl:call-template name="isValidDate">
      <xsl:with-param name="elementName">unadjustedDate</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:unadjustedDate"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!-- call this template for swbFxFixingSchedule/dateAdjustments to validate the dateAdjustments -->
    <xsl:for-each select="fpml:dateAdjustments">
      <xsl:call-template name="isValidNonDeliverableDateAdjustments">
        <xsl:with-param name="context">
          <xsl:value-of select="$newContext"/>
        </xsl:with-param>
      </xsl:call-template>
    </xsl:for-each>
  </xsl:template>
  <xsl:template name="isValidNonDeliverableDateAdjustments">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--Test for empty or invalid businessDayConvention-->
    <xsl:call-template name="isValidBusinessDayConvention">
      <xsl:with-param name="elementName">businessDayConvention</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:businessDayConvention"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>   
    <!--Test that businessCentersReference is not present-->
    <xsl:if test="fpml:businessCentersReference">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Unexpected element businessCentersReference encountered.</text>
      </error>
    </xsl:if>
    <!--Test that businessCenters are present if businessDayConvention is not equal to 'NONE'-->
    <xsl:if test="businessDayConvention!='NONE'">
      <xsl:if test="not(fpml:businessCenters)">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Missing businessCenters. Needed when businessDayConvention not equal to 'NONE'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that businessCenters are present if dayType is equal to 'Business'-->
    <xsl:if test="fpml:dayType='Business'">
      <xsl:if test="not(fpml:businessCenters)">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Missing businessCenters. Needed when dayType is equal to 'Business'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <xsl:apply-templates select="fpml:businessCenters">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:swbNotionalFutureValue">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <xsl:variable name="href">
      <xsl:value-of select="@href"/>
    </xsl:variable>
    <xsl:variable name="id">
      <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/@id"/>
    </xsl:variable>
    <xsl:if test="($href!=$id)">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Missing or invalid swbNotionalFutureValue/@href value. Value is not equal to ../calculationPeriodAmount/calculation/notionalSchedule/@id. Value of href = '<xsl:value-of select="$href"/>' and id value is '<xsl:value-of select="$id"/>'.</text>
      </error>
    </xsl:if>
    <xsl:variable name="notionalFutureValueCurrency">
      <xsl:value-of select="fpml:currency"/>
    </xsl:variable>
    <!--Test that allocatedNotional/currency is equal to the block trade currency-->
    <xsl:if test="$notionalFutureValueCurrency != $tradeCurrency">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** swbNotionalFutureValue/currency must be the same as the trade currency. Value = '<xsl:value-of select="$notionalFutureValueCurrency"/>'.</text>
      </error>
    </xsl:if>
    <!--Test for empty or invalid currency-->
    <xsl:call-template name="isValidCurrency">
      <xsl:with-param name="elementName">currency</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:currency"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that amount is a valid number and in the range 0.01 to 3999999999999.99-->
    <xsl:variable name="amount">
      <xsl:value-of select="fpml:amount"/>
    </xsl:variable>
    <xsl:call-template name="isValidNumber">
      <xsl:with-param name="elementName">amount</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="$amount"/>
      </xsl:with-param>
      <xsl:with-param name="minIncl">0.01</xsl:with-param>
      <xsl:with-param name="maxIncl">3999999999999.99</xsl:with-param>
      <xsl:with-param name="maxDecs">2</xsl:with-param>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
  </xsl:template>
  <xsl:template match="fpml:swbFutureValue">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test that amount is a valid number and in the range 1 to 3999999999999 -->
    <xsl:variable name="calculationPeriodNumberOfDays">
      <xsl:value-of select="fpml:calculationPeriodNumberOfDays"/>
    </xsl:variable>
    <xsl:call-template name="isValidNumber">
      <xsl:with-param name="elementName">calculationPeriodNumberOfDays</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="$calculationPeriodNumberOfDays"/>
      </xsl:with-param>
      <xsl:with-param name="minIncl">1</xsl:with-param>
      <xsl:with-param name="maxIncl">3999999999999</xsl:with-param>
      <xsl:with-param name="maxDecs">0</xsl:with-param>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <xsl:apply-templates select="fpml:swbNotionalFutureValue">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:swbFxCutoffTime">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for empty or invalid hourMinuteTime-->
    <xsl:call-template name="isValidTime">
      <xsl:with-param name="elementName">hourMinuteTime</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:hourMinuteTime"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
  </xsl:template>
  <xsl:template match="fpml:swbCollateralizedCashPrice">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <xsl:apply-templates select="fpml:settlementRateSource">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <!--Test for empty or invalid quotationRateType-->
    <xsl:call-template name="isValidQuotationRateType">
      <xsl:with-param name="elementName">quotationRateType</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:quotationRateType"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that a quotationRateType element value of 'ExercisingPartyPays' does not occur for a mandatory early termination-->
    <xsl:if test="ancestor::fpml:mandatoryEarlyTermination">
      <xsl:if test="fpml:quotationRateType='fpml:ExercisingPartyPays'">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** A quotationRateType value of 'ExercisingPartyPays' is not allowed for a mandatory early termination.</text>
        </error>
      </xsl:if>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:swbProductTerm">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test that period is equal to 'W', 'M' or 'Y'-->
    <xsl:variable name="period">
      <xsl:value-of select="fpml:period"/>
    </xsl:variable>
    <xsl:if test="not($period='W' or $period='M' or $period='Y')">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** period must be equal to 'W', 'M' or 'Y'. Value = '<xsl:value-of select="$period"/>'</text>
      </error>
    </xsl:if>
    <!--Test that if period is equal to 'W' product type is 'OIS'-->
    <xsl:if test="$period='W'">
      <xsl:if test="not($productType='OIS')">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** period can only be in expressed in weeks (W) if product type is 'OIS'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that if period is equal to 'W' periodMultiplier is integer in the range 1 to 3-->
    <xsl:if test="$period='W'">
      <xsl:variable name="periodMultiplier">
        <xsl:value-of select="fpml:periodMultiplier"/>
      </xsl:variable>
      <xsl:call-template name="isValidIntegerNumber">
        <xsl:with-param name="elementName">periodMultiplier</xsl:with-param>
        <xsl:with-param name="elementValue">
          <xsl:value-of select="$periodMultiplier"/>
        </xsl:with-param>
        <xsl:with-param name="minIncl">1</xsl:with-param>
        <xsl:with-param name="maxIncl">3</xsl:with-param>
        <xsl:with-param name="context">
          <xsl:value-of select="$newContext"/>
        </xsl:with-param>
      </xsl:call-template>
    </xsl:if>
    <!--Test that if period is equal to 'M' periodMultiplier is integer in the range 1 to 11999-->
    <xsl:if test="$period='M'">
      <xsl:variable name="periodMultiplier">
        <xsl:value-of select="fpml:periodMultiplier"/>
      </xsl:variable>
      <xsl:call-template name="isValidIntegerNumber">
        <xsl:with-param name="elementName">periodMultiplier</xsl:with-param>
        <xsl:with-param name="elementValue">
          <xsl:value-of select="$periodMultiplier"/>
        </xsl:with-param>
        <xsl:with-param name="minIncl">1</xsl:with-param>
        <xsl:with-param name="maxIncl">11999</xsl:with-param>
        <xsl:with-param name="context">
          <xsl:value-of select="$newContext"/>
        </xsl:with-param>
      </xsl:call-template>
    </xsl:if>
    <!--Test that if period is equal to 'Y' periodMultiplier is integer in the range 1 to 999-->
    <xsl:if test="$period='Y'">
      <xsl:variable name="periodMultiplier">
        <xsl:value-of select="fpml:periodMultiplier"/>
      </xsl:variable>
      <xsl:call-template name="isValidIntegerNumber">
        <xsl:with-param name="elementName">periodMultiplier</xsl:with-param>
        <xsl:with-param name="elementValue">
          <xsl:value-of select="$periodMultiplier"/>
        </xsl:with-param>
        <xsl:with-param name="minIncl">1</xsl:with-param>
        <xsl:with-param name="maxIncl">999</xsl:with-param>
        <xsl:with-param name="context">
          <xsl:value-of select="$newContext"/>
        </xsl:with-param>
      </xsl:call-template>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:swbEarlyTerminationProvision">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <xsl:apply-templates select="fpml:swbMandatoryEarlyTerminationDate">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:swbOptionalEarlyTermination">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:swbMandatoryEarlyTerminationDate">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test that period is equal to 'Y' or 'M'-->
    <xsl:variable name="period">
      <xsl:value-of select="fpml:period"/>
    </xsl:variable>
    <xsl:if test="not($period='Y') and not($period='M') and not($period='D')">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** period must be equal to 'Y' or 'M' or 'D'. Value = '<xsl:value-of select="$period"/>'</text>
      </error>
    </xsl:if>
    <!--Test that swbMandatoryEarlyTerminationDate is equal to  6M, 1Y, 2Y, 3Y, 4Y, 5Y, 6Y, 7Y, 8Y, 9Y, 10Y, 11Y, 12Y, 15Y, 20Y, 25Y or 30Y-->
    <xsl:variable name="freq">
      <xsl:value-of select="fpml:periodMultiplier"/>
      <xsl:value-of select="fpml:period"/>
    </xsl:variable>
    <xsl:choose>
      <xsl:when test="$freq='1D'"/>
      <xsl:when test="$freq='6M'"/>
      <xsl:when test="$freq='1Y'"/>
      <xsl:when test="$freq='2Y'"/>
      <xsl:when test="$freq='3Y'"/>
      <xsl:when test="$freq='4Y'"/>
      <xsl:when test="$freq='5Y'"/>
      <xsl:when test="$freq='6Y'"/>
      <xsl:when test="$freq='7Y'"/>
      <xsl:when test="$freq='8Y'"/>
      <xsl:when test="$freq='9Y'"/>
      <xsl:when test="$freq='10Y'"/>
      <xsl:when test="$freq='11Y'"/>
      <xsl:when test="$freq='12Y'"/>
      <xsl:when test="$freq='15Y'"/>
      <xsl:when test="$freq='20Y'"/>
      <xsl:when test="$freq='25Y'"/>
      <xsl:when test="$freq='30Y'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$context"/>
          </context>
          <text>*** swbMandatoryEarlyTerminationDate must be equal to  1D, 6M, 1Y, 2Y, 3Y, 4Y, 5Y, 6Y, 7Y, 8Y, 9Y, 10Y, 11Y, 12Y, 15Y, 20Y, 25Y or 30Y. Value = '<xsl:value-of select="$freq"/>'.</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:template>
  <xsl:template match="fpml:unadjustedDate">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>]</xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for empty or invalid unadjustedDate-->
    <xsl:call-template name="isValidDate">
      <xsl:with-param name="elementName">unadjustedDate</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="."/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
  </xsl:template>
  <xsl:template match="fpml:swbOptionalEarlyTermination">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/ <xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <xsl:apply-templates select="fpml:swbOptionalEarlyTerminationDate">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:swbOptionalEarlyTerminationFrequency">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:swbOptionalEarlyTerminationDate">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/ <xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test that period is equal to 'Y' or 'M'-->
    <xsl:variable name="period">
      <xsl:value-of select="fpml:period"/>
    </xsl:variable>
    <xsl:if test="not($period='Y') and not($period='M') and not($period='D')">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** period must be equal to 'Y' or 'M' or 'D'. Value = '<xsl:value-of select="$period"/>'</text>
      </error>
    </xsl:if>
    <!--Test that swbOptionalEarlyTerminationDate is equal to 6M, 1Y, 2Y, 3Y, 4Y, 5Y, 6Y, 7Y, 8Y, 9Y, 10Y, 11Y, 12Y, 15Y, 20Y, 25Y or 30Y-->
    <xsl:variable name="freq">
      <xsl:value-of select="fpml:periodMultiplier"/>
      <xsl:value-of select="fpml:period"/>
    </xsl:variable>
    <xsl:choose>
      <xsl:when test="$freq='1D'"/>
      <xsl:when test="$freq='6M'"/>
      <xsl:when test="$freq='1Y'"/>
      <xsl:when test="$freq='2Y'"/>
      <xsl:when test="$freq='3Y'"/>
      <xsl:when test="$freq='4Y'"/>
      <xsl:when test="$freq='5Y'"/>
      <xsl:when test="$freq='6Y'"/>
      <xsl:when test="$freq='7Y'"/>
      <xsl:when test="$freq='8Y'"/>
      <xsl:when test="$freq='9Y'"/>
      <xsl:when test="$freq='10Y'"/>
      <xsl:when test="$freq='11Y'"/>
      <xsl:when test="$freq='12Y'"/>
      <xsl:when test="$freq='15Y'"/>
      <xsl:when test="$freq='20Y'"/>
      <xsl:when test="$freq='25Y'"/>
      <xsl:when test="$freq='30Y'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** swbOptionalEarlyTerminationDate must be equal to 1D, 6M, 1Y, 2Y, 3Y, 4Y, 5Y, 6Y, 7Y, 8Y, 9Y, 10Y, 11Y, 12Y, 15Y, 20Y, 25Y or 30Y. Value = '<xsl:value-of select="$freq"/>'.</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:template>
  <xsl:template match="fpml:swbOptionalEarlyTerminationFrequency">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/ <xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for empty or invalid period-->
    <xsl:call-template name="isValidPeriod">
      <xsl:with-param name="elementName">period</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:period"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that swbOptionalEarlyTerminationFrequency is equal to 1D, 1M, 3M, 6M, 1Y, 2Y, 3Y, 4Y, 5Y, 6Y, 7Y, 8Y, 9Y or 10Y-->
    <xsl:variable name="freq">
      <xsl:value-of select="fpml:periodMultiplier"/>
      <xsl:value-of select="fpml:period"/>
    </xsl:variable>
    <xsl:choose>
      <xsl:when test="$freq='1D'"/>
      <xsl:when test="$freq='1M'"/>
      <xsl:when test="$freq='3M'"/>
      <xsl:when test="$freq='6M'"/>
      <xsl:when test="$freq='1Y'"/>
      <xsl:when test="$freq='2Y'"/>
      <xsl:when test="$freq='3Y'"/>
      <xsl:when test="$freq='4Y'"/>
      <xsl:when test="$freq='5Y'"/>
      <xsl:when test="$freq='6Y'"/>
      <xsl:when test="$freq='7Y'"/>
      <xsl:when test="$freq='8Y'"/>
      <xsl:when test="$freq='9Y'"/>
      <xsl:when test="$freq='10Y'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** swbOptionalEarlyTerminationFrequency must be equal to 1D, 1M, 3M, 6M, 1Y, 2Y, 3Y, 4Y, 5Y, 6Y, 7Y, 8Y, 9Y or 10Y. Value = '<xsl:value-of select="$freq"/>'.</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:template>
  <xsl:template match="fpml:swbAssociatedBonds">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test that swbExchangeBonds is equal to 'true'-->
    <xsl:if test="fpml:swbExchangeBonds!='true'">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** swbExchangeBonds must be equal to 'true'.</text>
      </error>
    </xsl:if>
    <!--Test that swbNegotiatedSpreadRate, if present, is a valid number and in the range -0.0999999 to 0.0999999-->
    <xsl:if test="fpml:swbNegotiatedSpreadRate">
      <xsl:variable name="swbNegotiatedSpreadRate">
        <xsl:value-of select="fpml:swbNegotiatedSpreadRate"/>
      </xsl:variable>
      <xsl:call-template name="isValidNumber">
        <xsl:with-param name="elementName">swbNegotiatedSpreadRate</xsl:with-param>
        <xsl:with-param name="elementValue">
          <xsl:value-of select="$swbNegotiatedSpreadRate"/>
        </xsl:with-param>
        <xsl:with-param name="minIncl">-0.0999999</xsl:with-param>
        <xsl:with-param name="maxIncl">0.0999999</xsl:with-param>
        <xsl:with-param name="maxDecs">7</xsl:with-param>
        <xsl:with-param name="context">
          <xsl:value-of select="$newContext"/>
        </xsl:with-param>
      </xsl:call-template>
    </xsl:if>
    <xsl:apply-templates select="fpml:swbBondDetails">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:swbAssociatedFuture">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>]</xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for swbAssociatedFuture/@href value of 'partyA' or 'partyB'-->
    <xsl:variable name="href1">
      <xsl:value-of select="./@href"/>
    </xsl:variable>
    <xsl:choose>
      <xsl:when test="$href1='partyA'"/>
      <xsl:when test="$href1='partyB'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Missing or invalid swbAssociatedFuture/@href value. Value = '<xsl:value-of select="$href1"/>'.</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
    <!--Test for empty or invalid swbFutureName-->
    <xsl:call-template name="isValidFuture">
      <xsl:with-param name="elementName">swbFutureName</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:swbFutureName"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that swbQuantity is a valid number and in the range 0 to 999999999-->
    <xsl:call-template name="isValidIntegerNumber">
      <xsl:with-param name="elementName">swbQuantity</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:swbQuantity"/>
      </xsl:with-param>
      <xsl:with-param name="minIncl">0</xsl:with-param>
      <xsl:with-param name="maxIncl">999999999</xsl:with-param>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <xsl:choose>
      <xsl:when test="$tradeCurrency = 'AUD'">
        <xsl:if test="fpml:swbDescription =''">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>***swbDescription cannot be empty when currency is AUD.</text>
          </error>
        </xsl:if>
        <xsl:if test="fpml:swbFutureName = 'Bill' and not(fpml:swbDescription[.='Mar' or .='Jun' or .='Sep' or .='Dec'])">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>***swbDescription must be either Mar, Jun, Sep or Dec when swbFutureName is Bill.</text>
          </error>
        </xsl:if>
        <xsl:if test="fpml:swbFutureName = 'Bond' and not(fpml:swbDescription[.='3 year' or .='10 year'])">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>***swbDescription must be either 3 year or 10 year when swbFutureName is Bond.</text>
          </error>
        </xsl:if>
      </xsl:when>
      <xsl:otherwise>
        <!--Test for empty or invalid swbMaturity-->
        <xsl:call-template name="isValidDate">
          <xsl:with-param name="elementName">swbMaturity</xsl:with-param>
          <xsl:with-param name="elementValue">
            <xsl:value-of select="fpml:swbMaturity"/>
          </xsl:with-param>
          <xsl:with-param name="testNumber"/>
          <xsl:with-param name="context">
            <xsl:value-of select="$newContext"/>
          </xsl:with-param>
        </xsl:call-template>
      </xsl:otherwise>
    </xsl:choose>
    <!--Test that swbPrice is a valid number and in the range 0.001 to 999999999.999 when swbFutureName is 'Schatz' or 'Bobl'-->
    <!--Test that swbPrice is a valid number and in the range 0.01 to 999999999.99 when swbFutureName is not 'Schatz' or 'Bobl'-->
    <xsl:choose>
      <xsl:when test="fpml:swbFutureName = 'Schatz' or fpml:swbFutureName = 'Bobl'">
        <xsl:call-template name="isValidNumber">
          <xsl:with-param name="elementName">swbPrice</xsl:with-param>
          <xsl:with-param name="elementValue">
            <xsl:value-of select="fpml:swbPrice"/>
          </xsl:with-param>
          <xsl:with-param name="minIncl">0.01</xsl:with-param>
          <xsl:with-param name="maxIncl">999999999.99</xsl:with-param>
          <xsl:with-param name="maxDecs">2</xsl:with-param>
          <xsl:with-param name="context">
            <xsl:value-of select="$newContext"/>
          </xsl:with-param>
        </xsl:call-template>
      </xsl:when>
      <xsl:when test="$tradeCurrency = 'AUD'">
        <xsl:call-template name="isValidNumber">
          <xsl:with-param name="elementName">swbPrice</xsl:with-param>
          <xsl:with-param name="elementValue">
            <xsl:value-of select="fpml:swbPrice"/>
          </xsl:with-param>
          <xsl:with-param name="minIncl">0.001</xsl:with-param>
          <xsl:with-param name="maxIncl">999999999.999</xsl:with-param>
          <xsl:with-param name="maxDecs">3</xsl:with-param>
          <xsl:with-param name="context">
            <xsl:value-of select="$newContext"/>
          </xsl:with-param>
        </xsl:call-template>
      </xsl:when>
      <xsl:otherwise>
        <xsl:call-template name="isValidNumber">
          <xsl:with-param name="elementName">swbPrice</xsl:with-param>
          <xsl:with-param name="elementValue">
            <xsl:value-of select="fpml:swbPrice"/>
          </xsl:with-param>
          <xsl:with-param name="minIncl">0.01</xsl:with-param>
          <xsl:with-param name="maxIncl">999999999.99</xsl:with-param>
          <xsl:with-param name="maxDecs">2</xsl:with-param>
          <xsl:with-param name="context">
            <xsl:value-of select="$newContext"/>
          </xsl:with-param>
        </xsl:call-template>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:template>
  <xsl:template match="fpml:swbBondDetails">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>]</xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for empty swbBondName-->
    <xsl:variable name="swbBondName">
      <xsl:value-of select="fpml:swbBondName"/>
    </xsl:variable>
    <xsl:if test="$swbBondName =''">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Empty swbBondName.</text>
      </error>
    </xsl:if>
    <!--Test that swbBondName string length does not exceed 40 characters-->
    <xsl:if test="string-length($swbBondName) &gt; 40">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Invalid swbBondName string length. Exceeded max length of 40 characters.</text>
      </error>
    </xsl:if>
    <!--Test that swbBondFaceAmount is a valid number and in the range 1 to 999999999999-->
    <xsl:variable name="swbBondFaceAmount">
      <xsl:value-of select="fpml:swbBondFaceAmount"/>
    </xsl:variable>
    <xsl:call-template name="isValidIntegerNumber">
      <xsl:with-param name="elementName">swbBondFaceAmount</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="$swbBondFaceAmount"/>
      </xsl:with-param>
      <xsl:with-param name="minIncl">1</xsl:with-param>
      <xsl:with-param name="maxIncl">999999999999</xsl:with-param>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that swbPriceType is equal to 'F128' if trade currency is equal to 'USD'-->
    <xsl:variable name="swbPriceType">
      <xsl:value-of select="fpml:swbPriceType"/>
    </xsl:variable>
    <xsl:if test="$tradeCurrency ='USD'">
      <xsl:if test="$swbPriceType !='F128'">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** swbPriceType must be equal to 'F128' if trade currency is equal to 'USD'. Value = '<xsl:value-of select="$swbPriceType"/>'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that swbPriceType is equal to 'D5' if trade currency is equal to 'CAD'-->
    <xsl:if test="$tradeCurrency ='CAD'">
      <xsl:if test="$swbPriceType !='D5'">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** swbPriceType must be equal to 'D5' if trade currency is equal to 'CAD'. Value = '<xsl:value-of select="$swbPriceType"/>'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test for valid swbBondPrice format if swbPriceType is equal to 'F128'-->
    <xsl:variable name="swbBondPrice">
      <xsl:value-of select="fpml:swbBondPrice"/>
    </xsl:variable>
    <xsl:if test="$swbPriceType='F128'">
      <xsl:choose>
        <xsl:when test="not($swbBondPrice='')">
          <xsl:choose>
            <xsl:when test="contains($swbBondPrice,'-')">
              <xsl:call-template name="isValidIntegerNumber2">
                <xsl:with-param name="elementName">swbBondPrice</xsl:with-param>
                <xsl:with-param name="elementValue">
                  <xsl:value-of select="substring-before($swbBondPrice,'-')"/>
                </xsl:with-param>
                <xsl:with-param name="minIncl">0</xsl:with-param>
                <xsl:with-param name="maxIncl">999</xsl:with-param>
                <xsl:with-param name="maxDigits">3</xsl:with-param>
                <xsl:with-param name="context">
                  <xsl:value-of select="$newContext"/>
                </xsl:with-param>
              </xsl:call-template>
              <xsl:call-template name="isValid32nd">
                <xsl:with-param name="elementName">swbBondPrice</xsl:with-param>
                <xsl:with-param name="elementValue">
                  <xsl:value-of select="substring(substring-after($swbBondPrice,'-'),1,2)"/>
                </xsl:with-param>
                <xsl:with-param name="testNumber"/>
                <xsl:with-param name="context">
                  <xsl:value-of select="$newContext"/>
                </xsl:with-param>
              </xsl:call-template>
              <xsl:call-template name="isValid128th">
                <xsl:with-param name="elementName">swbBondPrice</xsl:with-param>
                <xsl:with-param name="elementValue">
                  <xsl:value-of select="substring(substring-after($swbBondPrice,'-'),3)"/>
                </xsl:with-param>
                <xsl:with-param name="testNumber"/>
                <xsl:with-param name="context">
                  <xsl:value-of select="$newContext"/>
                </xsl:with-param>
              </xsl:call-template>
            </xsl:when>
            <xsl:otherwise>
              <error>
                <context>
                  <xsl:value-of select="$newContext"/>
                </context>
                <text>*** If swbBondPrice is equal to 'F128' swbBondPrice must contain '-' fractional separator. Value = '<xsl:value-of select="$swbBondPrice"/>'.</text>
              </error>
            </xsl:otherwise>
          </xsl:choose>
        </xsl:when>
        <xsl:otherwise>
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** Empty swbBondPrice.</text>
          </error>
        </xsl:otherwise>
      </xsl:choose>
    </xsl:if>
    <!--Test for valid swbBondPrice format if swbPriceType is equal to 'D5'-->
    <xsl:if test="$swbPriceType='D5'">
      <xsl:call-template name="isValidNumber2">
        <xsl:with-param name="elementName">swbBondPrice</xsl:with-param>
        <xsl:with-param name="elementValue">
          <xsl:value-of select="$swbBondPrice"/>
        </xsl:with-param>
        <xsl:with-param name="minIncl">0</xsl:with-param>
        <xsl:with-param name="maxIncl">999.99999</xsl:with-param>
        <xsl:with-param name="maxDecs">5</xsl:with-param>
        <xsl:with-param name="context">
          <xsl:value-of select="$newContext"/>
        </xsl:with-param>
      </xsl:call-template>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:tradeHeader">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test that there are two partyTradeIdentifier child elements-->
    <xsl:if test="count(fpml:partyTradeIdentifier)!=2">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Unexpected number of partyTradeIdentifier child elements encountered. Exactly 2 expected.</text>
      </error>
    </xsl:if>
    <!--Test for empty or invalid tradeDate-->
    <xsl:call-template name="isValidDate">
      <xsl:with-param name="elementName">tradeDate</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:tradeDate"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <xsl:apply-templates select="fpml:partyTradeIdentifier">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:partyTradeIdentifier">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>]</xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for partyReference/@href value of 'partyA' or 'partyB'-->
    <xsl:variable name="href">
      <xsl:value-of select="fpml:partyReference/@href"/>
    </xsl:variable>
    <xsl:choose>
      <xsl:when test="$href='partyA'"/>
      <xsl:when test="$href='partyB'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Missing or invalid partyReference/@href value. Value = '<xsl:value-of select="$href"/>'.</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
    <!--Test for empty tradeId-->
    <xsl:variable name="tradeId">
      <xsl:value-of select="fpml:tradeId"/>
    </xsl:variable>
    <xsl:if test="$tradeId=''">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Empty tradeId.</text>
      </error>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:product">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <xsl:apply-templates select="fpml:swap">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:fra">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:swap">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test that /SWBML/swbStructuredTradeDetails/swbProductType is equal to 'SingleCurrencyInterestRateSwap', 'OIS' or 'Swaption', 'ZC Inflation Swap', 'Single Currency Basis Swap' or 'Cross Currency Basis Swap' or 'Cross Currency IRS'-->
    <xsl:if test="not($productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='ZC Inflation Swap' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS')">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** /SWBML/swbStructuredTradeDetails/swbProductType must be equal to 'SingleCurrencyInterestRateSwap', 'OIS' or 'Swaption', 'ZC Inflation Swap',  'Single Currency Basis Swap' or 'Cross Currency Basis Swap' or 'Cross Currency IRS' if swap element is present.</text>
      </error>
    </xsl:if>
    <!--Test that there are two swapStream child elements-->
    <xsl:if test="count(fpml:swapStream)!=2">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Unexpected number of swapStream child elements encountered. Exactly 2 expected.</text>
      </error>
    </xsl:if>
    <!-- Test that one swapStream is identified as fixed leg  if the product type is not 'Single Currency Basis Swap' or 'Cross Currency Basis Swap'-->
    <xsl:if test="not($productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap')">
      <xsl:if test="not(fpml:swapStream[@id='fixedLeg'])">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** One swapStream must have a swapStream/@id attribute value of 'fixedLeg'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!-- Test that one swapStream is identified as floating leg -->
    <xsl:if test="not(fpml:swapStream[@id='floatingLeg'])">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** One swapStream must have a swapStream/@id attribute value of 'floatingLeg'.</text>
      </error>
    </xsl:if>
    <!-- Test that one swapStream is identified as floatingLeg2 when product type  is 'Single Currency Basis Swap'  or 'Cross Currency Basis Swap'-->
    <xsl:if test="($productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap')">
      <xsl:if test="not(fpml:swapStream[@id='floatingLeg2'])">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** One swapStream must have a swapStream/@id attribute value of 'floatingLeg2' when product type = 'Single Currency Basis Swap' or 'Cross Currency Basis Swap'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!-- Test that swapStream[@id='floatingLeg'] contains resetDates element for 'SingleCurrencyInterestRateSwap', 'OIS', 'Swaption', 'Single Currency Basis Swap' or 'Cross Currency Basis Swap' or 'Cross Currency IRS' but is not present for 'ZC Inflation Swap' -->
    <xsl:choose>
      <xsl:when test="($productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS')">
        <xsl:if test="not(fpml:swapStream[@id='floatingLeg']/fpml:resetDates)">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** The floatingLeg swapStream is missing the resetDates element.</text>
          </error>
        </xsl:if>
      </xsl:when>
      <xsl:when test="($productType='ZC Inflation Swap')">
        <xsl:if test="(fpml:swapStream[@id='floatingLeg']/fpml:resetDates)">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** The floatingLeg swapStream should not contain the resetDates element for 'ZC Inflation Swap'.</text>
          </error>
        </xsl:if>
      </xsl:when>
    </xsl:choose>
    <!-- Test that swapStream[@id='floatingLeg2'] contains resetDates element for 'Single Currency Basis Swap' or 'Cross Currency Basis Swap'-->
    <xsl:choose>
      <xsl:when test="($productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap')">
        <xsl:if test="not(fpml:swapStream[@id='floatingLeg2']/fpml:resetDates)">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** The 'floatingLeg2' swapStream is missing the resetDates element.</text>
          </error>
        </xsl:if>
      </xsl:when>
    </xsl:choose>
    <!--Test that swapStream[@id='floatingLeg'] contains calculationPeriodAmount/calculation/floatingRateCalculation for 'SingleCurrencyInterestRateSwap', 'OIS',  'Swaption', 'Single Currency Basis Swap' or 'Cross Currency Basis Swap' or 'Cross Currency IRS' but is not present for 'ZC Inflation Swap' -->
    <xsl:if test="not($productType='ZC Inflation Swap')">
      <xsl:if test="not(fpml:swapStream[@id='floatingLeg']/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation)">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** The floatingLeg swapStream is missing calculationPeriodAmount/calculation/floatingRateCalculation element.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that swapStream[@id='floatingLeg2'] contains calculationPeriodAmount/calculation/floatingRateCalculation for 'Single Currency Basis Swap' or 'Cross Currency Basis Swap'-->
    <xsl:if test="($productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap')">
      <xsl:if test="not(fpml:swapStream[@id='floatingLeg2']/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation)">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** The floatingLeg2 swapStream is missing calculationPeriodAmount/calculation/floatingRateCalculation element.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that swapStream[@id='floatingLeg'] of an ZC Inflation Swap contains calculationPeriodAmount/calculation/inflationRateCalculation-->
    <xsl:if test="($productType='ZC Inflation Swap')">
      <xsl:if test="not(fpml:swapStream[@id='floatingLeg']/fpml:calculationPeriodAmount/fpml:calculation/fpml:inflationRateCalculation)">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** The floating swapStream of an ZC Inflation Swap is missing the calculationPeriodAmount/calculation/inflationRateCalculation element.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that swapStream[@id='fixedLeg'] doesn't contain resetDates element-->
    <xsl:if test="fpml:swapStream[@id='fixedLeg']/fpml:resetDates">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** The fixed swapStream should not contain a resetDates element.</text>
      </error>
    </xsl:if>
    <!--Test that swapStream[@id='fixedLeg'] contains calculationPeriodAmount/calculation/fixedRateSchedule for 'SingleCurrencyInterestRateSwap' (except Zero Coupon IRS with fixed amount or 'Cross Currency IRS'), 'OIS' or 'Swaption'-->
    <xsl:if test="$interestRateSwapType != 'zeroCouponInterestRateSwapWithFixedAmount' and not($productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap')">
      <xsl:if test="not(fpml:swapStream[@id='fixedLeg']/fpml:calculationPeriodAmount/fpml:calculation/fpml:fixedRateSchedule)">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** The fixed swapStream is missing the calculationPeriodAmount/calculation/fixedRateSchedule element.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that swapStream[@id='fixedLeg'] does not contain calculationPeriodAmount/knownAmountSchedule for 'SingleCurrencyInterestRateSwap' and Zero Coupon IRS with fixed Notional-->
    <xsl:if test="$interestRateSwapType = 'zeroCouponInterestRateSwapWithFixedNotional'">
      <xsl:if test="fpml:swapStream[@id='fixedLeg']/fpml:calculationPeriodAmount/fpml:knownAmountSchedule">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** The fixed swapStream is missing the knownAmountSchedule element.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that swapStream[@id='fixedLeg'] doesn't contain calculationPeriodAmount/calculation for 'SingleCurrencyInterestRateSwap' (and Zero Coupon IRS with fixed amount)-->
    <xsl:if test="$interestRateSwapType = 'zeroCouponInterestRateSwapWithFixedAmount'">
      <xsl:if test="fpml:swapStream[@id='fixedLeg']/fpml:calculationPeriodAmount/fpml:calculation">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** The fixed swapStream should not contain the calculationPeriodAmount/calculation element for the product 'SingleCurrencyInterestRateSwap' (and Zero Coupon IRS with fixed amount).</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that stream 1 payer is stream 2 receiver-->
    <xsl:variable name="stream1Payer">
      <xsl:value-of select="fpml:swapStream[position()=1]/fpml:payerPartyReference/@href"/>
    </xsl:variable>
    <xsl:variable name="stream2Receiver">
      <xsl:value-of select="fpml:swapStream[position()=2]/fpml:receiverPartyReference/@href"/>
    </xsl:variable>
    <xsl:if test="$stream1Payer != $stream2Receiver">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** swapStream[1] payer party is not swapStream[2] receiver party.</text>
      </error>
    </xsl:if>
    <!--Test that stream 1 receiver is stream 2 payer-->
    <xsl:variable name="stream1Receiver">
      <xsl:value-of select="fpml:swapStream[position()=1]/fpml:receiverPartyReference/@href"/>
    </xsl:variable>
    <xsl:variable name="stream2Payer">
      <xsl:value-of select="fpml:swapStream[position()=2]/fpml:payerPartyReference/@href"/>
    </xsl:variable>
    <xsl:if test="$stream1Receiver != $stream2Payer">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** swapStream[1] receiver party is not swapStream[2] payer party.</text>
      </error>
    </xsl:if>
    <!--Test that stream 1 and stream 2 effectiveDate match-->
    <xsl:variable name="effectiveDate1">
      <xsl:value-of select="fpml:swapStream[position()=1]/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:unadjustedDate"/>
    </xsl:variable>
    <xsl:variable name="effectiveDate2">
      <xsl:value-of select="fpml:swapStream[position()=2]/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:unadjustedDate"/>
    </xsl:variable>
    <xsl:if test="$effectiveDate1!= $effectiveDate2">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** swapStream[1] and swapStream[2] effectiveDate do not match.</text>
      </error>
    </xsl:if>
    <!--Test that stream 1 and stream 2 paymentDates/paymentDatesAdjustments/businessDayConvention equal 'FOLLOWING' if product type is 'SingleCurrencyInterestRateSwap' or 'Swaption' and trade currency is 'MXN'-->
    <xsl:variable name="payBusDayConv1">
      <xsl:value-of select="fpml:swapStream[position()=1]/fpml:paymentDates/fpml:paymentDatesAdjustments/fpml:businessDayConvention"/>
    </xsl:variable>
    <xsl:variable name="payBusDayConv2">
      <xsl:value-of select="fpml:swapStream[position()=2]/fpml:paymentDates/fpml:paymentDatesAdjustments/fpml:businessDayConvention"/>
    </xsl:variable>
    <xsl:if test="($productType = 'SingleCurrencyInterestRateSwap' or $productType = 'Swaption') and $tradeCurrency = 'MXN'">
      <xsl:if test="($payBusDayConv1 != 'FOLLOWING') or ($payBusDayConv2 != 'FOLLOWING')">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** swapStream[1] and swapStream[2] paymentDates/paymentDatesAdjustments/businessDayConvention must equal 'FOLLOWING' if product type is 'SingleCurrencyInterestRateSwap' or 'Swaption' and trade currency is 'MXN'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that stream 1 and stream 2 terminationDate match-->
    <xsl:variable name="terminationDate1">
      <xsl:value-of select="fpml:swapStream[position()=1]/fpml:calculationPeriodDates/fpml:terminationDate/fpml:unadjustedDate"/>
    </xsl:variable>
    <xsl:variable name="terminationDate2">
      <xsl:value-of select="fpml:swapStream[position()=2]/fpml:calculationPeriodDates/fpml:terminationDate/fpml:unadjustedDate"/>
    </xsl:variable>
    <xsl:if test="$terminationDate1!= $terminationDate2">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** swapStream[1] and swapStream[2] terminationDate do not match.</text>
      </error>
    </xsl:if>
    <!--Test that tradeDate is less than or equal to effectiveDate-->
    <!--xsl:variable name="tradeDate">
			<xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:tradeHeader/fpml:tradeDate"/>
		</xsl:variable>
		<xsl:variable name="effDate">
			<xsl:value-of select="number(concat(substring($effectiveDate1,1,4),substring($effectiveDate1,6,2),substring($effectiveDate1,9,2)))"/>
		</xsl:variable>
		<xsl:variable name="trdDate">
			<xsl:value-of select="number(concat(substring($tradeDate,1,4),substring($tradeDate,6,2),substring($tradeDate,9,2)))"/>
		</xsl:variable>
		<xsl:if test="$trdDate &gt; $effDate">
			<error>
				<context>
					<xsl:value-of select="$newContext"/>
				</context>
				<text>*** The tradeDate must be less than or equal to the effectiveDate.</text>
			</error>
		</xsl:if-->
    <!--Test that stream 1 and stream 2 rollConvention match for 'SingleCurrencyInterestRateSwap' (except Zero Coupon IRS), 'OIS' or 'Swaption' but not 'Single Currency Basis Swap' or 'Cross Currency Basis Swap' or 'Cross Currency IRS'-->
    <xsl:variable name="rollConvention1">
      <xsl:value-of select="fpml:swapStream[position()=1]/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:rollConvention"/>
    </xsl:variable>
    <xsl:variable name="rollConvention2">
      <xsl:value-of select="fpml:swapStream[position()=2]/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:rollConvention"/>
    </xsl:variable>
    <xsl:if test="(($isZeroCouponInterestRateSwap != 'true') and ($productType!='Single Currency Basis Swap') and ($productType!='Cross Currency Basis Swap') and ($productType!='Cross Currency IRS'))">
      <xsl:if test="$rollConvention1 != $rollConvention2">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** swapStream[1] and swapStream[2] rollConvention do not match.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that stream 1 and stream 2 notional match for 'SingleCurrencyInterestRateSwap' (except Zero Coupon IRS with fixed Amount), 'OIS', 'Swaption' or 'Single Currency Basis Swap' or 'Cross Currency IRS'-->
    <xsl:variable name="notional1">
      <xsl:value-of select="fpml:swapStream[position()=1]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:initialValue"/>
    </xsl:variable>
    <xsl:variable name="notional2">
      <xsl:value-of select="fpml:swapStream[position()=2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:initialValue"/>
    </xsl:variable>
    <xsl:if test="(($interestRateSwapType != 'zeroCouponInterestRateSwapWithFixedAmount') and ($productType!='Cross Currency Basis Swap') and ($productType!='Cross Currency IRS'))">
      <xsl:if test="$notional1!= $notional2">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** swapStream[1] and swapStream[2] notional do not match.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that fixedLeg stream fixed amount and floatingLeg stream notional do not match for Zero Coupon Interest Rate Swap with fixed amount-->
    <xsl:variable name="notional">
      <xsl:value-of select="fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:initialValue"/>
    </xsl:variable>
    <xsl:variable name="fixedAmount">
      <xsl:value-of select="fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodAmount/fpml:knownAmountSchedule/fpml:initialValue"/>
    </xsl:variable>
    <xsl:if test="($interestRateSwapType = 'zeroCouponInterestRateSwapWithFixedAmount')">
      <xsl:if test="$notional= $fixedAmount">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** fixedLeg fixed amount and floatingLeg notional match.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that stream 1 and stream 2 currency match for 'SingleCurrencyInterestRateSwap' (except Zero Coupon IRS with fixed amount), 'OIS', 'Swaption' or 'Single Currency Basis Swap' or 'Cross Currency IRS'-->
    <xsl:variable name="currency1">
      <xsl:value-of select="fpml:swapStream[position()=1]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:currency"/>
    </xsl:variable>
    <xsl:variable name="currency2">
      <xsl:value-of select="fpml:swapStream[position()=2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:currency"/>
    </xsl:variable>
    <xsl:if test="($interestRateSwapType != 'zeroCouponInterestRateSwapWithFixedAmount' and $productType!='Cross Currency Basis Swap' and $productType!='Cross Currency IRS')">
      <xsl:if test="$currency1!= $currency2">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** swapStream[1] and swapStream[2] currency do not match.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that stream1 floatingRateIndex is valid for stream 1 currency when productType='Cross Currency Basis Swap'-->
    <xsl:if test="$productType='Cross Currency Basis Swap'">
      <xsl:variable name="floatingRateIndexCurrency">
        <xsl:value-of select="substring(fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:floatingRateIndex,1,3)"/>
      </xsl:variable>
      <xsl:if test="$tradeCurrency != $floatingRateIndexCurrency">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** floatingRateIndex value of '<xsl:value-of select="fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:floatingRateIndex"/>' is not valid for trade currency of '<xsl:value-of select="$tradeCurrency"/>'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that stream2 floatingRateIndex is valid for stream 2 currency when productType='Cross Currency Basis Swap'-->
    <xsl:choose>
      <xsl:when test="$productType='Cross Currency Basis Swap'">
        <xsl:variable name="floatingRateIndexCurrency2">
          <xsl:value-of select="substring(fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:floatingRateIndex,1,3)"/>
        </xsl:variable>
        <xsl:if test="$tradeCurrency2 != $floatingRateIndexCurrency2">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** floatingRateIndex value of '<xsl:value-of select="fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:floatingRateIndex"/>' is not valid for trade currency of '<xsl:value-of select="$tradeCurrency2"/>'.</text>
          </error>
        </xsl:if>
      </xsl:when>
      <!--Test that  floatingRateIndex is valid for stream 2 currency when productType='Cross Currency IRS'-->
      <xsl:when test="$productType='Cross Currency IRS'">
        <xsl:variable name="floatingRateIndexCurrency">
          <xsl:value-of select="substring(fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:floatingRateIndex,1,3)"/>
        </xsl:variable>
        <xsl:if test="$tradeCurrency2 != $floatingRateIndexCurrency">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** floatingRateIndex value of '<xsl:value-of select="fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:floatingRateIndex"/>' is not valid for trade currency of '<xsl:value-of select="$tradeCurrency2"/>'.</text>
          </error>
        </xsl:if>
      </xsl:when>
    </xsl:choose>
    <!--Test that stream 1 and stream 2 currency match for Zero Coupon Interest Rate Swap with fixed amount-->
    <xsl:variable name="floatingLegCurrency">
      <xsl:value-of select="fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:currency"/>
    </xsl:variable>
    <xsl:variable name="fixedLegCurrency">
      <xsl:value-of select="fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodAmount/fpml:knownAmountSchedule/fpml:currency"/>
    </xsl:variable>
    <xsl:if test="$interestRateSwapType = 'zeroCouponInterestRateSwapWithFixedAmount'">
      <xsl:if test="$floatingLegCurrency!= $fixedLegCurrency">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** swapStream[1] and swapStream[2] currency do not match.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that stream 1 and stream 2 paymentDaysOffset match if present (except for 'Single Currency Basis Swap' and 'Cross Currency Basis Swap' or 'Cross Currency IRS')-->
    <xsl:variable name="paymentLag1">
      <xsl:value-of select="fpml:swapStream[position()=1]/fpml:paymentDates/fpml:paymentDaysOffset/fpml:periodMultiplier"/>
    </xsl:variable>
    <xsl:variable name="paymentLag2">
      <xsl:value-of select="fpml:swapStream[position()=2]/fpml:paymentDates/fpml:paymentDaysOffset/fpml:periodMultiplier"/>
    </xsl:variable>
    <xsl:if test="($productType!='Single Currency Basis Swap' and $productType!='Cross Currency Basis Swap' and $productType!='Cross Currency IRS')">
      <xsl:if test="$paymentLag1!= $paymentLag2">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** swapStream[1] and swapStream[2] paymentDaysOffset do not match.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that stream 1 and stream 2 paymentDates/paymentDatesAdjustments/businessCenters match (except for 'Single Currency Basis Swap' and 'Cross Currency Basis Swap' or 'Cross Currency IRS')-->
    <xsl:variable name="busCenters5">
      <xsl:for-each select="fpml:swapStream[position()=1]/fpml:paymentDates/fpml:paymentDatesAdjustments/fpml:businessCenters/fpml:businessCenter">
        <xsl:sort select="."/>
        <xsl:value-of select="."/>
      </xsl:for-each>
    </xsl:variable>
    <xsl:variable name="busCenters6">
      <xsl:for-each select="fpml:swapStream[position()=2]/fpml:paymentDates/fpml:paymentDatesAdjustments/fpml:businessCenters/fpml:businessCenter">
        <xsl:sort select="."/>
        <xsl:value-of select="."/>
      </xsl:for-each>
    </xsl:variable>
    <xsl:if test="not($productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS' or $productType='SingleCurrencyInterestRateSwap')">
      <xsl:if test="$busCenters5!= $busCenters6">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** swapStream[1] and swapStream[2] paymentDates/paymentDatesAdjustments/businessCenters do not match.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that swapStream[@id='fixedLeg'] calculationPeriodDates/calculationPeriodDatesAdjustments/businessDayConvention is set to 'NONE' for a ZC IRS-->
    <xsl:variable name="fixedLegAdjustment">
      <xsl:value-of select="fpml:swapStream[@id='fixedLeg']/fpml:calculationPeriodDates/fpml:calculationPeriodDatesAdjustments/fpml:businessDayConvention"/>
    </xsl:variable>
    <xsl:if test="$isZeroCouponInterestRateSwap = 'true' and $fixedLegAdjustment != 'NONE' and $currency1 != 'CLP'">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** fixedLeg calculationPeriodDates/calculationPeriodDatesAdjustments/businessDayConvention for a ZC IRS must be set to 'NONE'.  Value = <xsl:value-of select="$fixedLegAdjustment"/>
				</text>
      </error>
    </xsl:if>
    <!--Test that stream 1 and stream 2 calculationPeriodDates/calculationPeriodDatesAdjustments/businessCenters match if fixed stream is not specified as no-adjustment-->
    <xsl:variable name="fixedAdjustment">
      <xsl:value-of select="fpml:swapStream[@id='fixedLeg']/fpml:calculationPeriodDates/fpml:calculationPeriodDatesAdjustments/fpml:businessDayConvention"/>
    </xsl:variable>
    <xsl:if test="$fixedAdjustment != 'NONE'">
      <xsl:variable name="busCenters7">
        <xsl:for-each select="fpml:swapStream[position()=1]/fpml:calculationPeriodDates/fpml:calculationPeriodDatesAdjustments/fpml:businessCenters/fpml:businessCenter">
          <xsl:sort select="."/>
          <xsl:value-of select="."/>
        </xsl:for-each>
      </xsl:variable>
      <xsl:variable name="busCenters8">
        <xsl:for-each select="fpml:swapStream[position()=2]/fpml:calculationPeriodDates/fpml:calculationPeriodDatesAdjustments/fpml:businessCenters/fpml:businessCenter">
          <xsl:sort select="."/>
          <xsl:value-of select="."/>
        </xsl:for-each>
      </xsl:variable>
      <xsl:if test="$busCenters7!= $busCenters8 and $productType!='Single Currency Basis Swap' and $productType!='Cross Currency Basis Swap' and $productType!='Cross Currency IRS' and fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDatesAdjustments/fpml:businessDayConvention!='NONE' and fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodDatesAdjustments/fpml:businessDayConvention!='NONE'">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** swapStream[1] and swapStream[2] calculationPeriodDates/calculationPeriodDatesAdjustments/businessCenters do not match.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <xsl:variable name="periodMultiplier1">
      <xsl:value-of select="fpml:swapStream[@id='floatingLeg']/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:periodMultiplier"/>
    </xsl:variable>
    <xsl:variable name="periodMultiplier2">
      <xsl:value-of select="fpml:swapStream[@id='floatingLeg']/fpml:resetDates/fpml:resetFrequency/fpml:periodMultiplier"/>
    </xsl:variable>
    <xsl:variable name="periodMultiplier3">
      <xsl:value-of select="fpml:swapStream[@id='floatingLeg']/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:indexTenor/fpml:periodMultiplier"/>
    </xsl:variable>
    <xsl:variable name="periodMultiplier6">
      <xsl:value-of select="fpml:swapStream[@id='floatingLeg']/fpml:paymentDates/fpml:paymentFrequency/fpml:periodMultiplier"/>
    </xsl:variable>
    <xsl:variable name="periodMultiplier4">
      <xsl:value-of select="fpml:swapStream[@id='fixedLeg']/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:periodMultiplier"/>
    </xsl:variable>
    <xsl:variable name="periodMultiplier5">
      <xsl:value-of select="fpml:swapStream[@id='fixedLeg']/fpml:paymentDates/fpml:paymentFrequency/fpml:periodMultiplier"/>
    </xsl:variable>
    <xsl:variable name="period1">
      <xsl:value-of select="fpml:swapStream[@id='floatingLeg']/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:period"/>
    </xsl:variable>
    <xsl:variable name="period2">
      <xsl:value-of select="fpml:swapStream[@id='floatingLeg']/fpml:resetDates/fpml:resetFrequency/fpml:period"/>
    </xsl:variable>
    <xsl:variable name="period3">
      <xsl:value-of select="fpml:swapStream[@id='floatingLeg']/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:indexTenor/fpml:period"/>
    </xsl:variable>
    <xsl:variable name="period6">
      <xsl:value-of select="fpml:swapStream[@id='floatingLeg']/fpml:paymentDates/fpml:paymentFrequency/fpml:period"/>
    </xsl:variable>
    <xsl:variable name="period4">
      <xsl:value-of select="fpml:swapStream[@id='fixedLeg']/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:period"/>
    </xsl:variable>
    <xsl:variable name="period5">
      <xsl:value-of select="fpml:swapStream[@id='fixedLeg']/fpml:paymentDates/fpml:paymentFrequency/fpml:period"/>
    </xsl:variable>
    <!--Test that swapStream[@id='floatingLeg'] calculationPeriodFrequency, resetFrequency and indexTenor match if product type is 'SingleCurrencyInterestRateSwap' without a Zero Coupon floating leg or 'Swaption'-->
    <xsl:if test="($productType='SingleCurrencyInterestRateSwap' or $productType='Swaption') and not($interestRateSwapFloatingLegType='zeroCouponInterestRateSwapFloatingLeg')">
      <xsl:if test="not(($periodMultiplier1 = $periodMultiplier2) and ($periodMultiplier1 = $periodMultiplier3))">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** The floating swapStream calculationPeriodFrequency, resetFrequency and indexTenor do not match.</text>
        </error>
      </xsl:if>
      <xsl:if test="not(($period1 = $period2) and ($period1 = $period3))">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** The floating stream calculationPeriodFrequency, resetFrequency and indexTenor do not match.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that swapStream[@id='floatingLeg'] calculationPeriodFrequency and resetFrequency match if product type is 'OIS'-->
    <xsl:if test="$productType='OIS'">
      <xsl:if test="not($periodMultiplier1 = $periodMultiplier2) or not($period1 = $period2)">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** The floating swapStream calculationPeriodFrequency and resetFrequency do not match. They must match if product type is 'OIS'</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that stream 1 and stream 2 paymentFrequency match if product type is 'OIS'-->
    <xsl:if test="$productType='OIS'or $productType='ZC Inflation Swap'">
      <xsl:if test="not($periodMultiplier6 = $periodMultiplier5)">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** swapStream[1] and swapStream[2] paymentFrequency do not match. They must match if product type is 'OIS' or 'ZC Inflation Swap.</text>
        </error>
      </xsl:if>
      <xsl:if test="not($period6 = $period5)">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>***  swapStream[1] and swapStream[2] paymentFrequency do not match. They must match if product type is 'OIS' or 'ZC Inflation Swap'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that swapStream[@id='fixedLeg'] calculationPeriodDates/calculationPeriodFrequency and paymentDates/paymentFrequency match for 'SingleCurrencyInterestRateSwap', 'OIS' or 'Swaption' but not for 'ZC Inflation Swap' -->
    <xsl:if test="not($productType='ZC Inflation Swap')">
      <xsl:if test="not($periodMultiplier4 = $periodMultiplier5)">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** The fixed swapStream calculationPeriodFrequency/periodMultiplier and paymentFrequency/periodMultiplier do not match.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <xsl:if test="not($period4 = $period5)">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** The fixed swapStream calculationPeriodFrequency/period and paymentFrequency/period  do not match.</text>
      </error>
    </xsl:if>
    <!--Test that swapStream[@id='floatingLeg'] calculationPeriodDatesAdjustments/businessDayConvention, paymentDatesAdjustments/businessDayConvention and resetDatesAdjustments/businessDayConvention match for 'SingleCurrencyInterestRateSwap', 'OIS' or 'Swaption' but not for 'ZC Inflation Swap' -->
    <xsl:variable name="businessDayConvention1">
      <xsl:value-of select="fpml:swapStream[@id='floatingLeg']/fpml:calculationPeriodDates/fpml:calculationPeriodDatesAdjustments/fpml:businessDayConvention"/>
    </xsl:variable>
    <xsl:variable name="businessDayConvention2">
      <xsl:value-of select="fpml:swapStream[@id='floatingLeg']/fpml:paymentDates/fpml:paymentDatesAdjustments/fpml:businessDayConvention"/>
    </xsl:variable>
    <xsl:variable name="businessDayConvention3">
      <xsl:value-of select="fpml:swapStream[@id='floatingLeg']/fpml:resetDates/fpml:resetDatesAdjustments/fpml:businessDayConvention"/>
    </xsl:variable>
    <xsl:if test="not($productType='ZC Inflation Swap')">
      <xsl:choose>
        <xsl:when test="$productType='OIS' and $businessDayConvention3 != 'NONE'">
          <!-- CalculationPeriodDatesAdjustments/businessDayConvention can be different for an OIS or when using unadjusted float period end dates-->
          <xsl:if test="not($businessDayConvention2 = $businessDayConvention3)">
            <error>
              <context>
                <xsl:value-of select="$newContext"/>
              </context>
              <text>*** The floating swapStream paymentDatesAdjustments/businessDayConvention and resetDatesAdjustments/businessDayConvention do not match.</text>
            </error>
          </xsl:if>
        </xsl:when>
        <xsl:when test="$businessDayConvention1 = 'NONE' and $tradeCurrency !='BRL'">
          <xsl:if test="$businessDayConvention3 != 'NONE'">
            <error>
              <context>
                <xsl:value-of select="$newContext"/>
              </context>
              <text>*** The floating swapStream calculationPeriodDatesAdjustments/businessDayConvention and resetDatesAdjustments/businessDayConvention do not match.</text>
            </error>
          </xsl:if>
        </xsl:when>
        <xsl:otherwise>
          <xsl:if test="not(($businessDayConvention1 = $businessDayConvention2) and ($businessDayConvention1 = $businessDayConvention3)) and  ($tradeCurrency != 'BRL')">
            <error>
              <context>
                <xsl:value-of select="$newContext"/>
              </context>
              <text>*** The floating swapStream calculationPeriodDatesAdjustments/businessDayConvention, paymentDatesAdjustments/businessDayConvention and resetDatesAdjustments/businessDayConvention do not match.</text>
            </error>
          </xsl:if>
        </xsl:otherwise>
      </xsl:choose>
    </xsl:if>
    <!--Test that swapStream[@id='floatingLeg'] calculationPeriodDates/calculationPeriodFrequency and paymentDates/paymentFrequency combination is valid-->
    <xsl:variable name="floatCalcPayFreqCombo">
      <xsl:value-of select="fpml:swapStream[@id='floatingLeg']/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:periodMultiplier"/>
      <xsl:value-of select="fpml:swapStream[@id='floatingLeg']/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:period"/>
      <xsl:value-of select="fpml:swapStream[@id='floatingLeg']/fpml:paymentDates/fpml:paymentFrequency/fpml:periodMultiplier"/>
      <xsl:value-of select="fpml:swapStream[@id='floatingLeg']/fpml:paymentDates/fpml:paymentFrequency/fpml:period"/>
    </xsl:variable>
    <!--Test that swapStream[@id='floatingLeg'] calculationPeriodDates/calculationPeriodFrequency and paymentDates/paymentFrequency combination is valid for non Zero Coupon floating legs-->
    <xsl:if test="($productType='SingleCurrencyInterestRateSwap' or $productType='Swaption') and not($interestRateSwapFloatingLegType='zeroCouponInterestRateSwapFloatingLeg')">
      <xsl:choose>
        <xsl:when test="$tradeCurrency='CNY' and $floatCalcPayFreqCombo='1W1M'"/>
        <xsl:when test="$tradeCurrency='CNY' and $floatCalcPayFreqCombo='1W3M'"/>
        <xsl:when test="$tradeCurrency='CNY' and $floatCalcPayFreqCombo='1W6M'"/>
        <xsl:when test="$tradeCurrency='CNY' and $floatCalcPayFreqCombo='1W1Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='28D28D'"/>
        <xsl:when test="$floatCalcPayFreqCombo='1M1M'"/>
        <xsl:when test="$floatCalcPayFreqCombo='1M3M'"/>
        <xsl:when test="$floatCalcPayFreqCombo='1M6M'"/>
        <xsl:when test="$floatCalcPayFreqCombo='1M1Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='3M3M'"/>
        <xsl:when test="$floatCalcPayFreqCombo='3M6M'"/>
        <xsl:when test="$floatCalcPayFreqCombo='3M1Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='6M6M'"/>
        <xsl:when test="$floatCalcPayFreqCombo='6M1Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='1Y1Y'"/>
        <xsl:otherwise>
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** The floating swapStream calculationPeriodDates/calculationPeriodFrequency and paymentDates/paymentFrequency combination is invalid for a product type of 'SingleCurrencyInterestRateSwap' or 'Swaption'.</text>
          </error>
        </xsl:otherwise>
      </xsl:choose>
    </xsl:if>
    <!--Test that swapStream[@id='floatingLeg'] calculationPeriodDates/calculationPeriodFrequency and paymentDates/paymentFrequency combination is valid for Zero Coupon floating leg-->
    <xsl:if test="($productType='SingleCurrencyInterestRateSwap' or $productType='Swaption') and ($interestRateSwapFloatingLegType='zeroCouponInterestRateSwapFloatingLeg')">
      <xsl:choose>
        <xsl:when test="$floatCalcPayFreqCombo='28D1T'"/>
        <xsl:when test="$floatCalcPayFreqCombo='1M1T'"/>
        <xsl:when test="$floatCalcPayFreqCombo='3M1T'"/>
        <xsl:when test="$floatCalcPayFreqCombo='6M1T'"/>
        <xsl:when test="$floatCalcPayFreqCombo='1Y1T'"/>
        <xsl:when test="$floatCalcPayFreqCombo='1T1T' and $tradeCurrency = 'CLP'"/>
        <xsl:when test="$tradeCurrency = 'BRL'">
          <xsl:if test="$floatCalcPayFreqCombo!='1T1T'">
            <error>
              <context>
                <xsl:value-of select="$newContext"/>
              </context>
              <text>*** The floating swapStream calculationPeriodDates/calculationPeriodFrequency and paymentDates/paymentFrequency combination is invalid for a product type of 'SingleCurrencyInterestRateSwap' of currency 'BRL'.</text>
            </error>
          </xsl:if>
        </xsl:when>
        <xsl:otherwise>
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** The floating swapStream calculationPeriodDates/calculationPeriodFrequency and paymentDates/paymentFrequency combination is invalid for a product type of 'SingleCurrencyInterestRateSwap' with a Zero Coupon floating leg.</text>
          </error>
        </xsl:otherwise>
      </xsl:choose>
    </xsl:if>
    <xsl:if test="$productType='OIS'">
      <xsl:choose>
        <xsl:when test="$floatCalcPayFreqCombo='1M1M'"/>
        <xsl:when test="$floatCalcPayFreqCombo='3M3M'"/>
        <xsl:when test="$floatCalcPayFreqCombo='6M6M'"/>
        <xsl:when test="$floatCalcPayFreqCombo='1Y1Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='1T1T'"/>
        <xsl:otherwise>
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** The floating swapStream calculationPeriodDates/calculationPeriodFrequency and paymentDates/paymentFrequency combination is invalid for a product type of 'OIS'.</text>
          </error>
        </xsl:otherwise>
      </xsl:choose>
    </xsl:if>
    <xsl:if test="$productType='ZC Inflation Swap'">
      <xsl:choose>
        <xsl:when test="$floatCalcPayFreqCombo='1Y1Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='2Y2Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='3Y3Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='4Y4Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='5Y5Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='6Y6Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='7Y7Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='8Y8Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='9Y9Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='10Y10Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='11Y11Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='12Y12Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='13Y13Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='14Y14Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='15Y15Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='16Y16Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='17Y17Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='18Y18Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='19Y19Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='20Y20Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='21Y21Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='22Y22Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='23Y23Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='24Y24Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='25Y25Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='26Y26Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='27Y27Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='28Y28Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='29Y29Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='30Y30Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='31Y31Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='32Y32Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='33Y33Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='34Y34Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='35Y35Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='36Y36Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='37Y37Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='38Y38Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='39Y39Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='40Y40Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='41Y41Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='42Y42Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='43Y43Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='44Y44Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='45Y45Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='46Y46Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='47Y47Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='48Y48Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='49Y49Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='50Y50Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='51Y51Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='52Y52Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='53Y53Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='54Y54Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='55Y55Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='56Y56Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='57Y57Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='58Y58Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='59Y59Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='60Y60Y'"/>
        <xsl:otherwise>
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** The floating swapStream calculationPeriodDates/calculationPeriodFrequency and paymentDates/paymentFrequency combination is invalid for a product type of 'ZC Inflation Swap'.</text>
          </error>
        </xsl:otherwise>
      </xsl:choose>
    </xsl:if>
    <xsl:if test="$productType='Single Currency Basis Swap'">
      <xsl:choose>
        <xsl:when test="$floatCalcPayFreqCombo='1M1M'"/>
        <xsl:when test="$floatCalcPayFreqCombo='1M3M'"/>
        <xsl:when test="$floatCalcPayFreqCombo='1M6M'"/>
        <xsl:when test="$floatCalcPayFreqCombo='1M1Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='3M3M'"/>
        <xsl:when test="$floatCalcPayFreqCombo='3M6M'"/>
        <xsl:when test="$floatCalcPayFreqCombo='3M1Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='6M6M'"/>
        <xsl:when test="$floatCalcPayFreqCombo='6M1Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='1Y1Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='1T1T'"/>
        <xsl:otherwise>
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** The floating swapStream calculationPeriodDates/calculationPeriodFrequency and paymentDates/paymentFrequency combination is invalid for a product type of 'Single Currency Basis Swap'.</text>
          </error>
        </xsl:otherwise>
      </xsl:choose>
    </xsl:if>
    <xsl:if test="$productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
      <xsl:choose>
        <xsl:when test="$floatCalcPayFreqCombo='28D28D'"/>
        <xsl:when test="$floatCalcPayFreqCombo='1M1M'"/>
        <xsl:when test="$floatCalcPayFreqCombo='1M3M'"/>
        <xsl:when test="$floatCalcPayFreqCombo='1M6M'"/>
        <xsl:when test="$floatCalcPayFreqCombo='1M1Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='3M3M'"/>
        <xsl:when test="$floatCalcPayFreqCombo='3M6M'"/>
        <xsl:when test="$floatCalcPayFreqCombo='3M1Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='6M6M'"/>
        <xsl:when test="$floatCalcPayFreqCombo='6M1Y'"/>
        <xsl:when test="$floatCalcPayFreqCombo='1Y1Y'"/>
        <xsl:otherwise>
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** The floating swapStream calculationPeriodDates/calculationPeriodFrequency and paymentDates/paymentFrequency combination is invalid for a product type of 'Cross Currency Basis Swap' or.</text>
          </error>
        </xsl:otherwise>
      </xsl:choose>
    </xsl:if>
    <!--Test that swapStream[@id='floatingLeg2'] calculationPeriodDates/calculationPeriodFrequency and paymentDates/paymentFrequency combination is valid for product type of 'SingleCurrency Basis Swap' or 'Cross Currency Basis Swap'-->
    <xsl:if test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
      <xsl:variable name="float2CalcPayFreqCombo">
        <xsl:value-of select="fpml:swapStream[@id='floatingLeg2']/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:periodMultiplier"/>
        <xsl:value-of select="fpml:swapStream[@id='floatingLeg2']/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:period"/>
        <xsl:value-of select="fpml:swapStream[@id='floatingLeg2']/fpml:paymentDates/fpml:paymentFrequency/fpml:periodMultiplier"/>
        <xsl:value-of select="fpml:swapStream[@id='floatingLeg2']/fpml:paymentDates/fpml:paymentFrequency/fpml:period"/>
      </xsl:variable>
      <xsl:if test="$productType='Single Currency Basis Swap'">
        <xsl:choose>
          <xsl:when test="$float2CalcPayFreqCombo='1M1M'"/>
          <xsl:when test="$float2CalcPayFreqCombo='1M3M'"/>
          <xsl:when test="$float2CalcPayFreqCombo='1M6M'"/>
          <xsl:when test="$float2CalcPayFreqCombo='1M1Y'"/>
          <xsl:when test="$float2CalcPayFreqCombo='3M3M'"/>
          <xsl:when test="$float2CalcPayFreqCombo='3M6M'"/>
          <xsl:when test="$float2CalcPayFreqCombo='3M1Y'"/>
          <xsl:when test="$float2CalcPayFreqCombo='6M6M'"/>
          <xsl:when test="$float2CalcPayFreqCombo='6M1Y'"/>
          <xsl:when test="$float2CalcPayFreqCombo='1Y1Y'"/>
          <xsl:when test="$float2CalcPayFreqCombo='1T1T'"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$newContext"/>
              </context>
              <text>*** The floatingLeg2 swapStream calculationPeriodDates/calculationPeriodFrequency and paymentDates/paymentFrequency combination is invalid for a product type of 'Single Currency Basis Swap'.</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:if>
      <xsl:if test="$productType='Cross Currency Basis Swap'">
        <xsl:choose>
          <xsl:when test="$float2CalcPayFreqCombo='28D28D'"/>
          <xsl:when test="$float2CalcPayFreqCombo='1M1M'"/>
          <xsl:when test="$float2CalcPayFreqCombo='1M3M'"/>
          <xsl:when test="$float2CalcPayFreqCombo='1M6M'"/>
          <xsl:when test="$float2CalcPayFreqCombo='1M1Y'"/>
          <xsl:when test="$float2CalcPayFreqCombo='3M3M'"/>
          <xsl:when test="$float2CalcPayFreqCombo='3M6M'"/>
          <xsl:when test="$float2CalcPayFreqCombo='3M1Y'"/>
          <xsl:when test="$float2CalcPayFreqCombo='6M6M'"/>
          <xsl:when test="$float2CalcPayFreqCombo='6M1Y'"/>
          <xsl:when test="$float2CalcPayFreqCombo='1Y1Y'"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$newContext"/>
              </context>
              <text>*** The floatingLeg2 swapStream calculationPeriodDates/calculationPeriodFrequency and paymentDates/paymentFrequency combination is invalid for a product type of 'Cross Currency Basis Swap'.</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:if>
    </xsl:if>
    <xsl:variable name="floatCalcFreq">
      <xsl:value-of select="fpml:swapStream[@id='floatingLeg']/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:periodMultiplier"/>
      <xsl:value-of select="fpml:swapStream[@id='floatingLeg']/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:period"/>
    </xsl:variable>
    <xsl:choose>
      <xsl:when test="$productType='Single Currency Basis Swap'">
        <!--Test that swapStream[@id='floatingLeg'] calculationPeriodFrequency is equal to 1M, 3M, 6M or 1Y if product type is 'Single Currency Basis Swap'-->
        <xsl:choose>
          <xsl:when test="$floatCalcFreq='1M'"/>
          <xsl:when test="$floatCalcFreq='3M'"/>
          <xsl:when test="$floatCalcFreq='6M'"/>
          <xsl:when test="$floatCalcFreq='1Y'"/>
          <xsl:when test="$floatCalcFreq='1T'"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$newContext"/>
              </context>
              <text>*** The floatingLeg swapStream calculationPeriodFrequency must be equal to 1M, 3M, 6M, 1Y or 1T if product type is 'Single Currency Basis Swap'( 1T is supported only for OIS Indices). Value = '<xsl:value-of select="$floatCalcFreq"/>'.</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
      <xsl:when test="$productType='CapFloor'or $productType='Swaption'">
        <!--Test that swapStream[@id='floatingLeg'] calculationPeriodFrequency is equal to 28D, 1M, 3M, 6M, or 1Y if product type is  'CapFloor' or 'Swaption'-->
        <xsl:choose>
          <xsl:when test="$floatCalcFreq='1W' and $tradeCurrency='CNY'"/>
          <xsl:when test="$floatCalcFreq='28D'"/>
          <xsl:when test="$floatCalcFreq='1M'"/>
          <xsl:when test="$floatCalcFreq='3M'"/>
          <xsl:when test="$floatCalcFreq='6M'"/>
          <xsl:when test="$floatCalcFreq='1Y'"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$newContext"/>
              </context>
              <text>*** The floating swapStream calculationPeriodFrequency must be equal to 28D, 1M, 3M, 6M or 1Y if product type is 'CapFloor' or 'Swaption'. Value = '<xsl:value-of select="$floatCalcFreq"/>'.</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
      <xsl:when test="$productType='SingleCurrencyInterestRateSwap'">
        <!--Test that swapStream[@id='floatingLeg'] calculationPeriodFrequency is equal to 28D, 1M, 3M, 6M, 1Y or 1T if product type is 'SingleCurrencyInterestRateSwap'-->
        <xsl:choose>
          <xsl:when test="$floatCalcFreq='1W' and $tradeCurrency='CNY'"/>
          <xsl:when test="$floatCalcFreq='28D'"/>
          <xsl:when test="$floatCalcFreq='1M'"/>
          <xsl:when test="$floatCalcFreq='3M'"/>
          <xsl:when test="$floatCalcFreq='6M'"/>
          <xsl:when test="$floatCalcFreq='1Y'"/>
          <xsl:when test="$floatCalcFreq='1T'"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$newContext"/>
              </context>
              <text>*** The floating swapStream calculationPeriodFrequency must be equal to 28D, 1M, 3M, 6M, 1Y or 1T if product type is 'SingleCurrencyInterestRateSwap'. Value = '<xsl:value-of select="$floatCalcFreq"/>'.</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
      <xsl:when test="$productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
        <xsl:choose>
          <xsl:when test="$floatCalcFreq='28D'"/>
          <xsl:when test="$floatCalcFreq='1M'"/>
          <xsl:when test="$floatCalcFreq='3M'"/>
          <xsl:when test="$floatCalcFreq='6M'"/>
          <xsl:when test="$floatCalcFreq='1Y'"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$newContext"/>
              </context>
              <text>*** The floating swapStream calculationPeriodFrequency must be equal to 28D, 1M, 3M, 6M or 1Y if product type is 'Cross Currency Basis Swap' or 'Cross Currency IRS'. Value = '<xsl:value-of select="$floatCalcFreq"/>'.</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
    </xsl:choose>
    <xsl:variable name="floatCalcFreq2">
      <xsl:value-of select="fpml:swapStream[@id='floatingLeg2']/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:periodMultiplier"/>
      <xsl:value-of select="fpml:swapStream[@id='floatingLeg2']/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:period"/>
    </xsl:variable>
    <!--Test that swapStream[@id='floatingLeg2'] calculationPeriodFrequency is equal to 1M, 3M, 6M or 1Y if product type is 'Single Currency Basis Swap'-->
    <xsl:if test="$productType='Single Currency Basis Swap'">
      <xsl:choose>
        <xsl:when test="$floatCalcFreq2='1M'"/>
        <xsl:when test="$floatCalcFreq2='3M'"/>
        <xsl:when test="$floatCalcFreq2='6M'"/>
        <xsl:when test="$floatCalcFreq2='1Y'"/>
        <xsl:when test="$floatCalcFreq2='1T'"/>
        <xsl:otherwise>
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** The floatingLeg2 swapStream calculationPeriodFrequency must be equal to 1M, 3M, 6M, 1Y or 1T if product type is 'Single Currency Basis Swap'( 1T is supported only for OIS Indices). Value = '<xsl:value-of select="$floatCalcFreq2"/>'.</text>
          </error>
        </xsl:otherwise>
      </xsl:choose>
    </xsl:if>
    <!--Test that swapStream[@id='floatingLeg2'] calculationPeriodFrequency is equal to 28D, 1M, 3M, 6M or 1Y if product type is 'Cross Currency Basis Swap'-->
    <xsl:if test="$productType='Cross Currency Basis Swap'">
      <xsl:choose>
        <xsl:when test="$floatCalcFreq2='28D'"/>
        <xsl:when test="$floatCalcFreq2='1M'"/>
        <xsl:when test="$floatCalcFreq2='3M'"/>
        <xsl:when test="$floatCalcFreq2='6M'"/>
        <xsl:when test="$floatCalcFreq2='1Y'"/>
        <xsl:otherwise>
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** The floatingLeg2 swapStream calculationPeriodFrequency must be equal to 28D, 1M, 3M, 6M or 1Y if product type is 'Cross Currency Basis Swap'. Value = '<xsl:value-of select="$floatCalcFreq2"/>'.</text>
          </error>
        </xsl:otherwise>
      </xsl:choose>
    </xsl:if>
    <xsl:variable name="fixedCalcFreq">
      <xsl:value-of select="fpml:swapStream[@id='fixedLeg']/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:periodMultiplier"/>
      <xsl:value-of select="fpml:swapStream[@id='fixedLeg']/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:period"/>
    </xsl:variable>
    <!--Test that swapStream[@id='fixedLeg'] calculationPeriodFrequency is equal to 28D, 1M, 3M, 6M or 1Y if product type is 'SingleCurrencyInterestRateSwap' (except Zero Coupon IRS), 'CapFloor' or 'Swaption-->
    <xsl:choose>
      <xsl:when test="$isZeroCouponInterestRateSwap != 'true'">
        <xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='CapFloor'or $productType='Swaption'">
          <xsl:choose>
            <xsl:when test="$fixedCalcFreq='28D'"/>
            <xsl:when test="$fixedCalcFreq='1M'"/>
            <xsl:when test="$fixedCalcFreq='3M'"/>
            <xsl:when test="$fixedCalcFreq='6M'"/>
            <xsl:when test="$fixedCalcFreq='1Y'"/>
            <xsl:otherwise>
              <error>
                <context>
                  <xsl:value-of select="$newContext"/>
                </context>
                <text>*** The fixed swapStream calculationPeriodFrequency must be equal to 28D, 1M, 3M, 6M or 1Y if product type is 'SingleCurrencyInterestRateSwap' (except Zero Coupon IRS), 'CapFloor' or 'Swaption'. Value = '<xsl:value-of select="$fixedCalcFreq"/>'.</text>
              </error>
            </xsl:otherwise>
          </xsl:choose>
        </xsl:if>
        <xsl:if test="$productType='Cross Currency IRS'">
          <xsl:choose>
            <xsl:when test="$fixedCalcFreq='28D'"/>
            <xsl:when test="$fixedCalcFreq='1M'"/>
            <xsl:when test="$fixedCalcFreq='3M'"/>
            <xsl:when test="$fixedCalcFreq='6M'"/>
            <xsl:when test="$fixedCalcFreq='1Y'"/>
            <xsl:otherwise>
              <error>
                <context>
                  <xsl:value-of select="$newContext"/>
                </context>
                <text>*** The fixed swapStream calculationPeriodFrequency must be equal to 28D, 1M, 3M, 6M or 1Y if product type is 'Cross Currency IRS'. Value = '<xsl:value-of select="$fixedCalcFreq"/>'.</text>
              </error>
            </xsl:otherwise>
          </xsl:choose>
        </xsl:if>
        <xsl:if test="$productType='ZC Inflation Swap'">
          <xsl:choose>
            <xsl:when test="$fixedCalcFreq='1Y'"/>
            <xsl:otherwise>
              <error>
                <context>
                  <xsl:value-of select="$newContext"/>
                </context>
                <text>*** The fixed swapStream calculationPeriodFrequency must be equal to 1Y if product type is 'ZC Inflation Swap'. Value = '<xsl:value-of select="$fixedCalcFreq"/>'.</text>
              </error>
            </xsl:otherwise>
          </xsl:choose>
        </xsl:if>
      </xsl:when>
      <xsl:when test="$isZeroCouponInterestRateSwap = 'true'">
        <xsl:if test="$productType='SingleCurrencyInterestRateSwap'">
          <xsl:choose>
            <xsl:when test="$fixedCalcFreq='1T'"/>
            <xsl:otherwise>
              <error>
                <context>
                  <xsl:value-of select="$newContext"/>
                </context>
                <text>*** The fixed swapStream calculationPeriodFrequency must be equal to 1T if product type is 'SingleCurrencyInterestRateSwap' and a Zero Coupon IRS. Value = '<xsl:value-of select="$fixedCalcFreq"/>'.</text>
              </error>
            </xsl:otherwise>
          </xsl:choose>
        </xsl:if>
      </xsl:when>
    </xsl:choose>
    <xsl:variable name="floatPayFreq">
      <xsl:value-of select="fpml:swapStream[@id='floatingLeg']/fpml:paymentDates/fpml:paymentFrequency/fpml:periodMultiplier"/>
      <xsl:value-of select="fpml:swapStream[@id='floatingLeg']/fpml:paymentDates/fpml:paymentFrequency/fpml:period"/>
    </xsl:variable>
    <xsl:choose>
      <xsl:when test="$productType='Single Currency Basis Swap'">
        <!--Test that swapStream[@id='floatingLeg'] paymentFrequency is equal to 1M, 3M, 6M or 1Y if product type is 'Single Currency Basis Swap'-->
        <xsl:choose>
          <xsl:when test="$floatPayFreq='1M'"/>
          <xsl:when test="$floatPayFreq='3M'"/>
          <xsl:when test="$floatPayFreq='6M'"/>
          <xsl:when test="$floatPayFreq='1Y'"/>
          <xsl:when test="$floatPayFreq='1T'"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$newContext"/>
              </context>
              <text>*** The floatingLeg swapStream paymentFrequency must be equal to 1M, 3M, 6M, 1Y or 1T if product type is 'Single Currency Basis Swap'(1T is supported only for OIS Indices). Value = '<xsl:value-of select="$floatPayFreq"/>'.</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
      <xsl:when test="$productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
        <!--Test that swapStream[@id='floatingLeg'] paymentFrequency is equal to 28D, 1M, 3M, 6M or 1Y if product type is 'Cross Currency Basis Swap' or 'Cross Currency IRS'-->
        <xsl:choose>
          <xsl:when test="$floatPayFreq='28D'"/>
          <xsl:when test="$floatPayFreq='1M'"/>
          <xsl:when test="$floatPayFreq='3M'"/>
          <xsl:when test="$floatPayFreq='6M'"/>
          <xsl:when test="$floatPayFreq='1Y'"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$newContext"/>
              </context>
              <text>*** The floating swapStream paymentFrequency must be equal to 28D, 1M, 3M, 6M or 1Y if product type is 'Cross Currency Basis Swap'. Value = '<xsl:value-of select="$floatPayFreq"/>'.</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
      <!--Test that swapStream[@id='floatingLeg'] paymentFrequency is equal to 28D, 1M, 3M, 6M or 1Y if product type is 'CapFloor' or 'Swaption-->
      <xsl:when test="$productType='CapFloor'or $productType='Swaption'">
        <xsl:choose>
          <xsl:when test="$floatPayFreq='28D'"/>
          <xsl:when test="$floatPayFreq='1M'"/>
          <xsl:when test="$floatPayFreq='3M'"/>
          <xsl:when test="$floatPayFreq='6M'"/>
          <xsl:when test="$floatPayFreq='1Y'"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$newContext"/>
              </context>
              <text>*** The floating swapStream paymentFrequency must be equal to 28D, 1M, 3M, 6M or 1Y if product type is 'CapFloor' or 'Swaption'. Value = '<xsl:value-of select="$floatPayFreq"/>'.</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
      <!--Test that swapStream[@id='floatingLeg'] paymentFrequency is equal to 28D, 1M, 3M, 6M, 1Y or 1T if product type is 'SingleCurrencyInterestRateSwap'-->
      <xsl:when test="$productType='SingleCurrencyInterestRateSwap'">
        <xsl:choose>
          <xsl:when test="$floatPayFreq='28D'"/>
          <xsl:when test="$floatPayFreq='1M'"/>
          <xsl:when test="$floatPayFreq='3M'"/>
          <xsl:when test="$floatPayFreq='6M'"/>
          <xsl:when test="$floatPayFreq='1Y'"/>
          <xsl:when test="$floatPayFreq='1T'"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$newContext"/>
              </context>
              <text>*** The floating swapStream paymentFrequency must be equal to 28D, 1M, 3M, 6M, 1Y or 1T if product type is 'SingleCurrencyInterestRateSwap'. Value = '<xsl:value-of select="$floatPayFreq"/>'.</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
    </xsl:choose>
    <xsl:variable name="floatPayFreq2">
      <xsl:value-of select="fpml:swapStream[@id='floatingLeg2']/fpml:paymentDates/fpml:paymentFrequency/fpml:periodMultiplier"/>
      <xsl:value-of select="fpml:swapStream[@id='floatingLeg2']/fpml:paymentDates/fpml:paymentFrequency/fpml:period"/>
    </xsl:variable>
    <!--Test that swapStream[@id='floatingLeg2'] paymentFrequency is equal to 1M, 3M, 6M or 1Y if product type is 'Single Currency Basis Swap'-->
    <xsl:if test="$productType='Single Currency Basis Swap'">
      <xsl:choose>
        <xsl:when test="$floatPayFreq2='1M'"/>
        <xsl:when test="$floatPayFreq2='3M'"/>
        <xsl:when test="$floatPayFreq2='6M'"/>
        <xsl:when test="$floatPayFreq2='1Y'"/>
        <xsl:when test="$floatPayFreq2='1T'"/>
        <xsl:otherwise>
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** The floatingLeg2 swapStream paymentFrequency must be equal to 1M, 3M, 6M, 1Y or 1T if product type is 'Single Currency Basis Swap'(1T is supported only for OIS Indices). Value = '<xsl:value-of select="$floatPayFreq2"/>'.</text>
          </error>
        </xsl:otherwise>
      </xsl:choose>
    </xsl:if>
    <!--Test that swapStream[@id='floatingLeg2'] paymentFrequency is equal to 28D, 1M, 3M, 6M or 1Y if product type is 'Cross Currency Basis Swap'-->
    <xsl:if test="$productType='Cross Currency Basis Swap'">
      <xsl:choose>
        <xsl:when test="$floatPayFreq2='28D'"/>
        <xsl:when test="$floatPayFreq2='1M'"/>
        <xsl:when test="$floatPayFreq2='3M'"/>
        <xsl:when test="$floatPayFreq2='6M'"/>
        <xsl:when test="$floatPayFreq2='1Y'"/>
        <xsl:otherwise>
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** The floatingLeg2 swapStream paymentFrequency must be equal to 28D, 1M, 3M, 6M or 1Y if product type is 'Cross Currency Basis Swap'. Value = '<xsl:value-of select="$floatPayFreq2"/>'.</text>
          </error>
        </xsl:otherwise>
      </xsl:choose>
    </xsl:if>
    <xsl:variable name="fixedPayFreq">
      <xsl:value-of select="fpml:swapStream[@id='fixedLeg']/fpml:paymentDates/fpml:paymentFrequency/fpml:periodMultiplier"/>
      <xsl:value-of select="fpml:swapStream[@id='fixedLeg']/fpml:paymentDates/fpml:paymentFrequency/fpml:period"/>
    </xsl:variable>
    <!--Test that swapStream[@id='fixedLeg'] paymentFrequency is equal to 28D, 1M, 3M, 6M or 1Y if product type is 'SingleCurrencyInterestRateSwap' (except Zero Coupon IRS), 'CapFloor' or 'Swaption' -->
    <xsl:choose>
      <xsl:when test="$isZeroCouponInterestRateSwap != 'true'">
        <xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='CapFloor' or $productType='Swaption' or $productType='Cross Currency IRS'">
          <xsl:choose>
            <xsl:when test="$fixedPayFreq='28D'"/>
            <xsl:when test="$fixedPayFreq='1M'"/>
            <xsl:when test="$fixedPayFreq='3M'"/>
            <xsl:when test="$fixedPayFreq='6M'"/>
            <xsl:when test="$fixedPayFreq='1Y'"/>
            <xsl:otherwise>
              <error>
                <context>
                  <xsl:value-of select="$newContext"/>
                </context>
                <text>*** The fixed swapstream paymentFrequency must be equal to 28D, 1M, 3M, 6M or 1Y if product type is 'SingleCurrencyInterestRateSwap' (except Zero Coupon IRS), 'CapFloor' or 'Swaption' or 'Cross Currency IRS'. Value = '<xsl:value-of select="$fixedPayFreq"/>'.</text>
              </error>
            </xsl:otherwise>
          </xsl:choose>
        </xsl:if>
      </xsl:when>
      <xsl:when test="$isZeroCouponInterestRateSwap = 'true'">
        <xsl:if test="$productType='SingleCurrencyInterestRateSwap'">
          <xsl:choose>
            <xsl:when test="$fixedPayFreq='1T'"/>
            <xsl:otherwise>
              <error>
                <context>
                  <xsl:value-of select="$newContext"/>
                </context>
                <text>*** The fixed swapStream paymentFrequency must be equal to 1T if product type is 'SingleCurrencyInterestRateSwap' and a Zero Coupon IRS. Value = '<xsl:value-of select="$fixedPayFreq"/>'.</text>
              </error>
            </xsl:otherwise>
          </xsl:choose>
        </xsl:if>
      </xsl:when>
    </xsl:choose>
    <!--Test that /SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbStubPosition, if present, is equal to 'Start' for IMM rolls if product type is not 'Single Currency Interest Rate Swap'-->
    <xsl:variable name="rollConvention">
      <xsl:value-of select="fpml:swapStream[@id='floatingLeg']/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:rollConvention"/>
    </xsl:variable>
    <xsl:if test="starts-with($rollConvention,'IMM') and $productType!='SingleCurrencyInterestRateSwap'">
      <xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbStubPosition">
        <xsl:variable name="stubPosition">
          <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbStubPosition"/>
        </xsl:variable>
        <xsl:if test="not($stubPosition='Start')">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** /SWBML/swbStructuredTradeDetails/swbExtendedTradeDetails/swbStubPosition, if present, must equal 'Start' for IMM rolls. Value = '<xsl:value-of select="$stubPosition"/>'.</text>
          </error>
        </xsl:if>
      </xsl:if>
    </xsl:if>
     <!--Test that MarkToMarket and Intermediate Exchange have samevalue -->
    <xsl:if test="$productType='Cross Currency Basis Swap'" >
            <xsl:if test="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:principalExchanges/fpml:intermediateExchange">
                <xsl:if test = "$MarkToMarket!=/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:principalExchanges/fpml:intermediateExchange">
                      <error>
                        <context>
                          <xsl:value-of select="$newContext"/>
                        </context>
                        <text>*** Intermediate Exchange must have the same value as Mark-to-Market.</text>
                      </error>
                </xsl:if>
            </xsl:if>
    </xsl:if>
    <xsl:if test="$MarkToMarket='true'">
      <!--When 'Cross Currency IRS' is of type Mark-To-Market, test that fxLinkedNotionalSchedule/constantNotionalScheduleReference/@href value is equal to fixedLeg notionalSchedule/@id value-->
      <xsl:choose>
        <xsl:when test="$productType='Cross Currency IRS'">
          <xsl:variable name="href">
            <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[@id='floatingLeg']/fpml:calculationPeriodAmount/fpml:calculation/fpml:fxLinkedNotionalSchedule/fpml:constantNotionalScheduleReference/@href"/>
          </xsl:variable>
          <xsl:variable name="id">
            <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[@id='fixedLeg']/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/@id"/>
          </xsl:variable>
          <xsl:if test="$href != $id">
            <error>
              <context>
                <xsl:value-of select="$newContext"/>
              </context>
              <text>*** Missing or invalid constantNotionalScheduleReference/@href value. Value is not equal to fpml:swapStream[@id='floatingLeg']/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/@id. Value of href = '<xsl:value-of select="$href"/>' and id = '<xsl:value-of select="$id"/>'.</text>
            </error>
          </xsl:if>
        </xsl:when>
        <xsl:otherwise>
          <!--When Cross Currency Basis Swap is of type Mark-To-Market, test that fxLinkedNotionalSchedule/constantNotionalScheduleReference/@href value is equal to floatingLeg1 notionalSchedule/@id value-->
          <xsl:variable name="href">
            <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[@id='floatingLeg2']/fpml:calculationPeriodAmount/fpml:calculation/fpml:fxLinkedNotionalSchedule/fpml:constantNotionalScheduleReference/@href"/>
          </xsl:variable>
          <xsl:variable name="id">
            <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[@id='floatingLeg']/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/@id"/>
          </xsl:variable>
          <xsl:if test="$href != $id">
            <error>
              <context>
                <xsl:value-of select="$newContext"/>
              </context>
              <text>*** Missing or invalid constantNotionalScheduleReference/@href value. Value is not equal to fpml:swapStream[@id='floatingLeg']/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/@id. Value of href = '<xsl:value-of select="$href"/>' and id = '<xsl:value-of select="$id"/>'.</text>
            </error>
          </xsl:if>
        </xsl:otherwise>
      </xsl:choose>
    </xsl:if>
    <xsl:if test="$productType='SingleCurrencyInterestRateSwap' and //fpml:swbExtendedTradeDetails/fpml:swbFrontAndBackStubs">
      <!--Test that dates for start of regular periods share same day of month as roll day for standard rolls-->
      <xsl:variable name="firstFixedRegularPeriodStartDate">
        <xsl:value-of select="fpml:swapStream[@id='fixedLeg']/fpml:calculationPeriodDates/fpml:firstRegularPeriodStartDate"/>
      </xsl:variable>
      <xsl:variable name="firstFloatRegularPeriodStartDate">
        <xsl:value-of select="fpml:swapStream[@id='floatingLeg']/fpml:calculationPeriodDates/fpml:firstRegularPeriodStartDate"/>
      </xsl:variable>
      <xsl:variable name="firstFixedPaymentDate">
        <xsl:value-of select="fpml:swapStream[@id='fixedLeg']/fpml:paymentDates/fpml:firstPaymentDate"/>
      </xsl:variable>
      <xsl:variable name="firstFloatPaymentDate">
        <xsl:value-of select="fpml:swapStream[@id='floatingLeg']/fpml:paymentDates/fpml:firstPaymentDate"/>
      </xsl:variable>
      <xsl:variable name="lastFixedRegularPeriodEndDate">
        <xsl:value-of select="fpml:swapStream[@id='fixedLeg']/fpml:calculationPeriodDates/fpml:lastRegularPeriodEndDate"/>
      </xsl:variable>
      <xsl:variable name="lastFloatRegularPeriodEndDate">
        <xsl:value-of select="fpml:swapStream[@id='floatingLeg']/fpml:calculationPeriodDates/fpml:lastRegularPeriodEndDate"/>
      </xsl:variable>
      <xsl:variable name="lastFixedRegularPaymentDate">
        <xsl:value-of select="fpml:swapStream[@id='fixedLeg']/fpml:paymentDates/fpml:lastRegularPaymentDate"/>
      </xsl:variable>
      <xsl:variable name="lastFloatRegularPaymentDate">
        <xsl:value-of select="fpml:swapStream[@id='floatingLeg']/fpml:paymentDates/fpml:lastRegularPaymentDate"/>
      </xsl:variable>
      <xsl:if test="$firstFixedRegularPeriodStartDate='' and not($isZeroCouponInterestRateSwap)">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Fixed leg calculationPeriodDates/firstRegularPeriodStartDate must be present for trades with both front and back stubs.</text>
        </error>
      </xsl:if>
      <xsl:if test="$firstFloatRegularPeriodStartDate='' and $interestRateSwapFloatingLegType='aNonZCIRSFloatingLeg'">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Floating leg calculationPeriodDates/firstRegularPeriodStartDate must be present for trades with both front and back stubs.</text>
        </error>
      </xsl:if>
      <xsl:if test="$lastFixedRegularPeriodEndDate='' and not($isZeroCouponInterestRateSwap)">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Fixed leg calculationPeriodDates/lastRegularPeriodEndDate must be present for trades with both front and back stubs.</text>
        </error>
      </xsl:if>
      <xsl:if test="$lastFloatRegularPeriodEndDate='' and $interestRateSwapFloatingLegType='aNonZCIRSFloatingLeg'">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Floating leg calculationPeriodDates/lastRegularPeriodEndDate must be present for trades with both front and back stubs.</text>
        </error>
      </xsl:if>
      <xsl:choose>
        <xsl:when test="starts-with($rollConvention,'IMM')"/>
        <xsl:when test="$rollConvention='EOM'"/>
        <xsl:otherwise>
          <xsl:if test="$firstFixedRegularPeriodStartDate !='' and not($isZeroCouponInterestRateSwap) and number(substring($firstFixedRegularPeriodStartDate,9))!=number($rollConvention)">
            <error>
              <context>
                <xsl:value-of select="$newContext"/>
              </context>
              <text>*** Fixed leg calculationPeriodDates/firstRegularPeriodStartDate must fall on same day of month as rollConvention.  Value = '<xsl:value-of select="$firstFixedRegularPeriodStartDate"/>'.  RollConvention = '<xsl:value-of select="$rollConvention"/>'.</text>
            </error>
          </xsl:if>
          <xsl:if test="$firstFloatRegularPeriodStartDate !='' and $interestRateSwapFloatingLegType='aNonZCIRSFloatingLeg' and number(substring($firstFloatRegularPeriodStartDate,9))!=number($rollConvention)">
            <error>
              <context>
                <xsl:value-of select="$newContext"/>
              </context>
              <text>*** Floating leg calculationPeriodDates/firstRegularPeriodStartDate must fall on same day of month as rollConvention.  Value = '<xsl:value-of select="$firstFloatRegularPeriodStartDate"/>'.  RollConvention = '<xsl:value-of select="$rollConvention"/>'.</text>
            </error>
          </xsl:if>
          <xsl:if test="$firstFixedPaymentDate !='' and not($isZeroCouponInterestRateSwap) and number(substring($firstFixedPaymentDate,9))!=number($rollConvention)">
            <error>
              <context>
                <xsl:value-of select="$newContext"/>
              </context>
              <text>*** Fixed leg paymentDates/firstPaymentDate must fall on same day of month as rollConvention.  Value = '<xsl:value-of select="$firstFixedPaymentDate"/>'.  RollConvention = '<xsl:value-of select="$rollConvention"/>'.</text>
            </error>
          </xsl:if>
          <xsl:if test="$firstFloatPaymentDate !='' and $interestRateSwapFloatingLegType='aNonZCIRSFloatingLeg' and number(substring($firstFloatPaymentDate,9))!=number($rollConvention)">
            <error>
              <context>
                <xsl:value-of select="$newContext"/>
              </context>
              <text>*** Floating leg paymentDates/firstPaymentDate must fall on same day of month as rollConvention.  Value = '<xsl:value-of select="$firstFloatPaymentDate"/>'.  RollConvention = '<xsl:value-of select="$rollConvention"/>'.</text>
            </error>
          </xsl:if>
        </xsl:otherwise>
      </xsl:choose>
      <xsl:if test="fpml:swapStream/fpml:calculationPeriodDates/fpml:stubPeriodType">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** calculationPeriodDates/stubPeriodType must not be present for trades with both front and back stubs.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <xsl:apply-templates select="fpml:swapStream">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:additionalTerms">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <!--Test that additionalPayment is only present in this context if product type is 'SingleCurrencyInterestRateSwap', 'OIS',  'ZC Inflation Swap',  'Single Currency Basis Swap' or 'Cross Currency Basis Swap' 'or Cross Currency IRS'-->
    <!--Test that additionalPayment is only present if SWBML version is not equal to "1-0" or "2-0"-->
    <xsl:if test="additionalPayment">
      <xsl:if test="not($productType='SingleCurrencyInterestRateSwap' or $productType='OIS'or $productType='ZC Inflation Swap' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS')">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** additionalPayment is only allowed in this context if product type is 'SingleCurrencyInterestRateSwap', 'OIS',  'ZC Inflation Swap' or 'Single Currency Basis Swap' or 'Cross Currency Basis Swap' or 'Cross Currency IRS'.</text>
        </error>
      </xsl:if>
      <xsl:if test="$version='1-0' or $version='2-0'">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** additionalPayment is not allowed if SWBML version = "1-0" or "2-0".</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that there are zero to two additionalPayment child elements-->
    <xsl:if test="count(fpml:additionalPayment) &gt; 2">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Unexpected number of additionalPayment child elements encountered. 0 to 2 expected.</text>
      </error>
    </xsl:if>
    <!--Test that there are no additionalPayment child elements that are "Independent Amount" type-->
    <xsl:if test="fpml:additionalPayment[fpml:paymentType = 'Independent Amount']">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** AdditionalPayment\PaymentType "Independent Amount" is not supported in FpML 4-2. Please use Colateral section to enter Independent Amount."</text>
      </error>
    </xsl:if>
    <xsl:apply-templates select="fpml:additionalPayment">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:additionalTerms">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>]</xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <xsl:variable name="instrumentId">
      <xsl:value-of select="fpml:bondReference/fpml:bond/fpml:instrumentId"/>
    </xsl:variable>
    <!--Test that for productType 'ZC Inflation Swap' instrumentId string length does not exceed 12 characters-->
    <xsl:if test="$productType='ZC Inflation Swap'">
      <xsl:if test="string-length($instrumentId) &gt; 12">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Invalid instrumentId string length. Exceeded max length of 12 characters for productType 'ZC Inflation Swap'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <xsl:variable name="conditionPrecedentBond">
      <xsl:value-of select="fpml:bondReference/fpml:conditionPrecedentBond"/>
    </xsl:variable>
    <!--Test that for conditionPrecedentBond is set to 'false'-->
    <xsl:if test="$productType='ZC Inflation Swap'">
      <xsl:if test="$conditionPrecedentBond != 'false'">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** conditionPrecedentBond must be present and equal to 'false'. Value = '<xsl:value-of select="$conditionPrecedentBond"/>'.</text>
        </error>
      </xsl:if>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:additionalPayment">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>]</xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for payerPartyReference/@href value of 'partyA' or 'partyB'-->
    <xsl:variable name="href1">
      <xsl:value-of select="fpml:payerPartyReference/@href"/>
    </xsl:variable>
    <xsl:choose>
      <xsl:when test="$href1='partyA'"/>
      <xsl:when test="$href1='partyB'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Missing or invalid payerPartyReference/@href value. Value = '<xsl:value-of select="$href1"/>'.</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
    <!--Test for receiverPartyReference/@href value of 'partyA' or 'partyB'-->
    <xsl:variable name="href2">
      <xsl:value-of select="fpml:receiverPartyReference/@href"/>
    </xsl:variable>
    <xsl:choose>
      <xsl:when test="$href2='partyA'"/>
      <xsl:when test="$href2='partyB'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Missing or invalid receiverPartyReference/@href value. Value = '<xsl:value-of select="$href2"/>'.</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
    <!--Test that payerPartyReference and receiverPartyReference are not the same-->
    <xsl:if test="$href1=$href2">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** payerPartyReference/@href and receiverPartyReference/@href values must not be the same.</text>
      </error>
    </xsl:if>
    <!--Test for empty or invalid paymentAmount/currency-->
    <xsl:call-template name="isValidCurrency">
      <xsl:with-param name="elementName">paymentAmount/currency</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:paymentAmount/fpml:currency"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that paymentAmount/amount is a valid number and in the range 0.01 to 999999999999.99-->
    <xsl:variable name="amount">
      <xsl:value-of select="fpml:paymentAmount/fpml:amount"/>
    </xsl:variable>
    <xsl:call-template name="isValidNumber">
      <xsl:with-param name="elementName">paymentAmount/amount</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="$amount"/>
      </xsl:with-param>
      <xsl:with-param name="minIncl">0.01</xsl:with-param>
      <xsl:with-param name="maxIncl">999999999999.99</xsl:with-param>
      <xsl:with-param name="maxDecs">2</xsl:with-param>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that paymentAmount/currency is equal to trade currency if product type is 'CapFloor'-->
    <xsl:if test="$productType='CapFloor'">
      <xsl:if test="fpml:paymentAmount/fpml:currency!=../fpml:capFloorStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:currency">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** paymentAmount/currency (premium currency) and ../capFloorStream/calculationPeriodAmount/calculation/notionalSchedule/notionalStepSchedule/currency (cap/floor currency) must be the same if product type is 'CapFloor'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that paymentDate/dateAdjustments/businessDayConvention is equal to 'FOLLOWING' if product type is 'CapFloor'-->
    <xsl:if test="$productType='CapFloor' and fpml:paymentDate/fpml:dateAdjustments[fpml:businessDayConvention!='FOLLOWING']">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** paymentDate/dateAdjustments/businessDayConvention must be equal to 'FOLLOWING' if product type is 'CapFloor'. Value = '<xsl:value-of select="fpml:paymentDate/fpml:dateAdjustments/fpml:businessDayConvention"/>'.</text>
      </error>
    </xsl:if>
    <xsl:variable name="paymentType">
      <xsl:value-of select="fpml:paymentType"/>
    </xsl:variable>
    <!--Test that paymentType string length does not exceed 40 characters-->
    <xsl:if test="string-length($paymentType) &gt; 40">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Invalid paymentType string length. Exceeded max length of 40 characters.</text>
      </error>
    </xsl:if>
    <xsl:variable name="paymentTypeDesc">
      <xsl:value-of select="fpml:paymentType"/>
    </xsl:variable>
    <!--Test for missing paymentDate. Required unless paymentType implies Independent Amount-->
    <xsl:if test="not(fpml:paymentDate) and $paymentTypeDesc != 'Independent Amount'">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Missing paymentDate. Required in this context unless paymentType equals 'Independent Amount'.</text>
      </error>
    </xsl:if>
    <!--Test that paymentDate is not present if paymentType implies Independent Amount-->
    <xsl:if test="fpml:paymentDate and $paymentTypeDesc = 'Independent Amount'">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Unexpected paymentDate. Not allowed if paymentType equals 'Independent Amount'.</text>
      </error>
    </xsl:if>
    <!--Test that paymentDate (paymentDate/unadjustedDate), if present, is greater than or equal to tradeDate-->
    <xsl:if test="fpml:paymentDate">
      <xsl:variable name="tradeDate">
        <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:tradeHeader/fpml:tradeDate"/>
      </xsl:variable>
      <xsl:variable name="trdDate">
        <xsl:value-of select="number(concat(substring($tradeDate,1,4),substring($tradeDate,6,2),substring($tradeDate,9,2)))"/>
      </xsl:variable>
      <xsl:variable name="paymentDate">
        <xsl:value-of select="fpml:paymentDate/fpml:unadjustedDate"/>
      </xsl:variable>
      <xsl:variable name="payDate">
        <xsl:value-of select="number(concat(substring($paymentDate,1,4),substring($paymentDate,6,2),substring($paymentDate,9,2)))"/>
      </xsl:variable>
      <xsl:if test="$payDate &lt; $trdDate">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** The payment date (paymentDate/unadjustedDate) must be greater than or equal to the tradeDate.  Value = '<xsl:value-of select="fpml:paymentDate/fpml:unadjustedDate"/>'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <xsl:apply-templates select="fpml:paymentDate">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:capFloor">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test that /SWBML/swbStructuredTradeDetails/swbProductType is equal to 'CapFloor'-->
    <xsl:if test="not($productType='CapFloor')">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** /SWBML/swbStructuredTradeDetails/swbProductType must be equal to 'CapFloor' if capFloor element is present.</text>
      </error>
    </xsl:if>
    <!--Test that tradeDate is less than or equal to effectiveDate-->
    <xsl:variable name="effectiveDate">
      <xsl:value-of select="fpml:capFloorStream/fpml:calculationPeriodDates/fpml:effectiveDate/fpml:unadjustedDate"/>
    </xsl:variable>
    <xsl:variable name="tradeDate">
      <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:tradeHeader/fpml:tradeDate"/>
    </xsl:variable>
    <xsl:variable name="effDate">
      <xsl:value-of select="number(concat(substring($effectiveDate,1,4),substring($effectiveDate,6,2),substring($effectiveDate,9,2)))"/>
    </xsl:variable>
    <xsl:variable name="trdDate">
      <xsl:value-of select="number(concat(substring($tradeDate,1,4),substring($tradeDate,6,2),substring($tradeDate,9,2)))"/>
    </xsl:variable>
    <xsl:if test="$trdDate &gt; $effDate">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** The tradeDate must be less than or equal to the effectiveDate.</text>
      </error>
    </xsl:if>
    <!--Test that there are zero to two additionalPayment child elements-->
    <xsl:if test="count(fpml:additionalPayment) &gt; 2">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Unexpected number of additionalPayment child elements encountered. 0 to 2 expected.</text>
      </error>
    </xsl:if>
    <xsl:apply-templates select="fpml:capFloorStream">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <!--Test that capFloorStream/payerPartyReference/@href (buyer) is equal to additionalPayment/receiverPartyReference/@href (premium payer)-->
    <!--Test that capFloorStream/receiverPartyReference/@href (seller) is equal to additionalPayment/payerPartyReference/@href (premium receiver)-->
    <xsl:if test="fpml:additionalPayment">
      <xsl:variable name="optionBuyer">
        <xsl:value-of select="fpml:capFloorStream/fpml:receiverPartyReference/@href"/>
      </xsl:variable>
      <xsl:variable name="optionSeller">
        <xsl:value-of select="fpml:capFloorStream/fpml:payerPartyReference/@href"/>
      </xsl:variable>
      <xsl:variable name="premiumPayer">
        <xsl:value-of select="fpml:premium/fpml:payerPartyReference/@href"/>
      </xsl:variable>
      <xsl:variable name="premiumReceiver">
        <xsl:value-of select="fpml:premium/fpml:receiverPartyReference/@href"/>
      </xsl:variable>
      <xsl:if test="$optionBuyer!=$premiumPayer">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** capFloorStream/receiverPartyReference/@href (buyer) and additionalPayment/payerPartyReference/@href (premium payer) values are not the same.</text>
        </error>
      </xsl:if>
      <xsl:if test="$optionSeller!=$premiumReceiver">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** capFloorStream/receiverPartyReference/@href (seller) and additionalPayment/payerPartyReference/@href (premium receiver) values are not the same.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--MWDEV-25776 Test that there are no additionalPayment child elements that are "Premium" type-->
    <xsl:if test="fpml:additionalPayment/fpml:paymentType='Premium'">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** AdditionalPayment\PaymentType "Premium" is not supported in FpML 4-2. Please use Premium section to enter Premium information."</text>
      </error>
    </xsl:if>
    <xsl:apply-templates select="fpml:additionalPayment">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:premium">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:capFloorStream">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for payerPartyReference/@href value of 'partyA' or 'partyB'-->
    <xsl:variable name="href1">
      <xsl:value-of select="fpml:payerPartyReference/@href"/>
    </xsl:variable>
    <xsl:choose>
      <xsl:when test="$href1='partyA'"/>
      <xsl:when test="$href1='partyB'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Missing or invalid payerPartyReference/@href value. Value = '<xsl:value-of select="$href1"/>'.</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
    <!--Test for receiverPartyReference/@href value of 'partyA' or 'partyB'-->
    <xsl:variable name="href2">
      <xsl:value-of select="fpml:receiverPartyReference/@href"/>
    </xsl:variable>
    <xsl:choose>
      <xsl:when test="$href2='partyA'"/>
      <xsl:when test="$href2='partyB'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Missing or invalid receiverPartyReference/@href value. Value = '<xsl:value-of select="$href2"/>'.</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
    <!--Test that payerPartyReference and receiverPartyReference are not the same-->
    <xsl:if test="$href1=$href2">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** payerPartyReference/@href and receiverPartyReference/@href values must not be the same.</text>
      </error>
    </xsl:if>
    <!--Test that calculationPeriodDates/calculationPeriodFrequency and paymentDates/paymentFrequency match-->
    <xsl:variable name="periodMultiplier1">
      <xsl:value-of select="fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:periodMultiplier"/>
    </xsl:variable>
    <xsl:variable name="periodMultiplier2">
      <xsl:value-of select="fpml:paymentDates/fpml:paymentFrequency/fpml:periodMultiplier"/>
    </xsl:variable>
    <xsl:variable name="period1">
      <xsl:value-of select="fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:period"/>
    </xsl:variable>
    <xsl:variable name="period2">
      <xsl:value-of select="fpml:paymentDates/fpml:paymentFrequency/fpml:period"/>
    </xsl:variable>
    <xsl:if test="not($periodMultiplier1 = $periodMultiplier2) or not($period1 = $period2)">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** The calculationPeriodDates/calculationPeriodFrequency and paymentDates/paymentFrequency do not match. They must match because compounding is not allowed if product type is 'CapFloor'.</text>
      </error>
    </xsl:if>
    <!--Test that calculationPeriodDatesAdjustments/businessDayConvention, paymentDatesAdjustments/businessDayConvention and resetDatesAdjustments/businessDayConvention match-->
    <xsl:variable name="businessDayConvention1">
      <xsl:value-of select="fpml:calculationPeriodDates/fpml:calculationPeriodDatesAdjustments/fpml:businessDayConvention"/>
    </xsl:variable>
    <xsl:variable name="businessDayConvention2">
      <xsl:value-of select="fpml:paymentDates/fpml:paymentDatesAdjustments/fpml:businessDayConvention"/>
    </xsl:variable>
    <xsl:variable name="businessDayConvention3">
      <xsl:value-of select="fpml:resetDates/fpml:resetDatesAdjustments/fpml:businessDayConvention"/>
    </xsl:variable>
    <xsl:choose>
      <xsl:when test="$businessDayConvention1 !='NONE'">
        <xsl:if test="not(($businessDayConvention1 = $businessDayConvention2) and ($businessDayConvention1 = $businessDayConvention3))">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** The calculationPeriodDatesAdjustments/businessDayConvention, paymentDatesAdjustments/businessDayConvention and resetDatesAdjustments/businessDayConvention do not match.</text>
          </error>
        </xsl:if>
      </xsl:when>
      <xsl:when test="$businessDayConvention3 !='NONE'">
        <xsl:if test="not($businessDayConvention2 = $businessDayConvention3)">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** The paymentDatesAdjustments/businessDayConvention and resetDatesAdjustments/businessDayConvention do not match.</text>
          </error>
        </xsl:if>
      </xsl:when>
    </xsl:choose>
    <xsl:apply-templates select="fpml:calculationPeriodDates">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <!--Test that paymentDates/paymentDatesAdjustments/businessDayConvention equals 'FOLLOWING' if trade currency is 'MXN'-->
    <xsl:if test="$tradeCurrency = 'MXN'">
      <xsl:if test="$businessDayConvention2 != 'FOLLOWING'">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** paymentDates/paymentDatesAdjustments/businessDayConvention must equal 'FOLLOWING' if trade currency is 'MXN'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <xsl:apply-templates select="fpml:paymentDates">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <!--Test that resetDates element is present within capFloorStream-->
    <xsl:if test="not(fpml:resetDates)">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** resetDates must be present within capFloorStream.</text>
      </error>
    </xsl:if>
    <xsl:apply-templates select="fpml:resetDates">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:calculationPeriodAmount">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:stubCalculationPeriodAmount">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:if test="fpml:settlementProvision">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** settlementProvision should only be present if product type is 'SingleCurrencyInterestRateSwap' or 'OIS'. Value = '<xsl:value-of select="$productType"/>' .</text>
      </error>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:swaption">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test that /SWBML/swbStructuredTradeDetails/swbProductType is equal to 'Swaption'-->
    <xsl:if test="not($productType='Swaption')">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** /SWBML/swbStructuredTradeDetails/swbProductType must be equal to 'Swaption' if swaption element is present.</text>
      </error>
    </xsl:if>
    <!--Test that tradeDate is less than or equal to the expirationDate-->
    <xsl:variable name="tradeDate">
      <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:tradeHeader/fpml:tradeDate"/>
    </xsl:variable>
    <xsl:variable name="expirationDate">
      <xsl:value-of select="fpml:europeanExercise/fpml:expirationDate/fpml:adjustableDate/fpml:unadjustedDate"/>
    </xsl:variable>
    <xsl:variable name="expDate">
      <xsl:value-of select="number(concat(substring($expirationDate,1,4),substring($expirationDate,6,2),substring($expirationDate,9,2)))"/>
    </xsl:variable>
    <xsl:variable name="trdDate">
      <xsl:value-of select="number(concat(substring($tradeDate,1,4),substring($tradeDate,6,2),substring($tradeDate,9,2)))"/>
    </xsl:variable>
    <xsl:if test="$trdDate &gt; $expDate">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** The tradeDate must be less than or equal to the expirationDate.</text>
      </error>
    </xsl:if>
    <!--Test for buyerPartyReference/@href value of 'partyA' or 'partyB'-->
    <xsl:variable name="href1">
      <xsl:value-of select="fpml:buyerPartyReference/@href"/>
    </xsl:variable>
    <xsl:choose>
      <xsl:when test="$href1='partyA'"/>
      <xsl:when test="$href1='partyB'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Missing or invalid buyerPartyReference/@href value. Value = '<xsl:value-of select="$href1"/>'.</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
    <!--Test for sellerPartyReference/@href value of 'partyA' or 'partyB'-->
    <xsl:variable name="href2">
      <xsl:value-of select="fpml:sellerPartyReference/@href"/>
    </xsl:variable>
    <xsl:choose>
      <xsl:when test="$href2='partyA'"/>
      <xsl:when test="$href2='partyB'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Missing or invalid sellerPartyReference/@href value. Value = '<xsl:value-of select="$href2"/>'.</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
    <!--Test that buyerPartyReference and sellerPartyReference are not the same-->
    <xsl:if test="$href1=$href2">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** buyerPartyReference/@href and sellerPartyReference/@href values must not be the same.</text>
      </error>
    </xsl:if>
    <!--Test that premium/payerPartyReference is equal to buyerPartyReference-->
    <!--Test that premium/receiverPartyReference is equal to sellerPartyReference-->
    <xsl:if test="fpml:premium">
      <xsl:variable name="payer">
        <xsl:value-of select="fpml:premium/fpml:payerPartyReference/@href"/>
      </xsl:variable>
      <xsl:variable name="receiver">
        <xsl:value-of select="fpml:premium/fpml:receiverPartyReference/@href"/>
      </xsl:variable>
      <xsl:if test="$href1!=$payer">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** buyerPartyReference/@href (buyer) and premium/payerPartyReference/@href (premium payer) values must be the same.</text>
        </error>
      </xsl:if>
      <xsl:if test="$href2!=$receiver">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** sellerPartyReference/@href (seller) and premium/receiverPartyReference/@href (premium receiver) values must be the same.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that there are zero or one premium child elements-->
    <xsl:if test="count(fpml:premium) &gt; 1">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Unexpected number of premium child elements encountered. 0 or 1 expected.</text>
      </error>
    </xsl:if>
    <xsl:apply-templates select="fpml:premium">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:europeanExercise">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:exerciseProcedure">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <!--Test for empty or invalid swaptionStraddle-->
    <xsl:call-template name="isValidBoolean">
      <xsl:with-param name="elementName">swaptionStraddle</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:swaptionStraddle"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <xsl:apply-templates select="fpml:swap">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:exerciseProcedure">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test presence of automaticExercise element or manualExercise element-->
    <xsl:if test="not(fpml:automaticExercise) and not(fpml:manualExercise)">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Missing automaticExercise or manualExercise element. Required in this context'.</text>
      </error>
    </xsl:if>
    <xsl:apply-templates select="fpml:automaticExercise">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:manualExercise">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:followUpConfirmation">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:automaticExercise">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test that thresholdRate is a valid number and in the range 0 to 9.9999999-->
    <xsl:call-template name="isValidNumber">
      <xsl:with-param name="elementName">thresholdRate</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:thresholdRate"/>
      </xsl:with-param>
      <xsl:with-param name="minIncl">0</xsl:with-param>
      <xsl:with-param name="maxIncl">9.9999999</xsl:with-param>
      <xsl:with-param name="maxDecs">7</xsl:with-param>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
  </xsl:template>
  <xsl:template match="fpml:manualExercise">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for presence of fallbackExercise element and ensure it contains a value of true -->
    <xsl:if test="not(fpml:fallbackExercise)">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Missing fallbackExercise element. Required in this context'.</text>
      </error>
    </xsl:if>
    <xsl:if test="fpml:fallbackExercise!='true'">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** fallbackExercise element must have the value of 'true' in SwapsWire.</text>
      </error>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:followUpConfirmation">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test followUpConfirmation element has a valid boolean-->
    <xsl:call-template name="isValidBoolean">
      <xsl:with-param name="elementName">followUpConfirmation</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="../fpml:followUpConfirmation"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
  </xsl:template>
  <xsl:template match="fpml:premium">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for payerPartyReference/@href value of 'partyA' or 'partyB'-->
    <xsl:variable name="href1">
      <xsl:value-of select="fpml:payerPartyReference/@href"/>
    </xsl:variable>
    <xsl:choose>
      <xsl:when test="$href1='partyA'"/>
      <xsl:when test="$href1='partyB'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Missing or invalid payerPartyReference/@href value. Value = '<xsl:value-of select="$href1"/>'.</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
    <!--Test for receiverPartyReference/@href value of 'partyA' or 'partyB'-->
    <xsl:variable name="href2">
      <xsl:value-of select="fpml:receiverPartyReference/@href"/>
    </xsl:variable>
    <xsl:choose>
      <xsl:when test="$href2='partyA'"/>
      <xsl:when test="$href2='partyB'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Missing or invalid receiverPartyReference/@href value. Value = '<xsl:value-of select="$href2"/>'.</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
    <!--Test that payerPartyReference and receiverPartyReference are not the same-->
    <xsl:if test="$href1=$href2">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** payerPartyReference/@href and receiverPartyReference/@href values must not be the same.</text>
      </error>
    </xsl:if>
    <!--Test for empty or invalid paymentAmount/currency-->
    <xsl:call-template name="isValidCurrency">
      <xsl:with-param name="elementName">paymentAmount/currency</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:paymentAmount/fpml:currency"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <xsl:choose>
      <xsl:when test="$productType='CapFloor'">
        <xsl:if test="fpml:paymentAmount/fpml:currency!=../fpml:capFloorStream/fpml:calculationPeriodAmount/fpml:calculation/fpml:notionalSchedule/fpml:notionalStepSchedule/fpml:currency">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** paymentAmount/currency (premium currency) and ../capFloor/capFloorStream/calculationPeriodAmount/calculation/notionalSchedule/notionalStepSchedule/currency must be the same.</text>
          </error>
        </xsl:if>
      </xsl:when>
      <!--DO NOT Test that paymentAmount/currency is equal to underlying swap currency. Inapplicable for non-deliverable currencies -->
    </xsl:choose>
    <!--Test that payment/amount is a valid number and in the range 0.01 to 3999999999999.99-->
    <xsl:variable name="amount">
      <xsl:value-of select="fpml:paymentAmount/fpml:amount"/>
    </xsl:variable>
    <xsl:call-template name="isValidNumber">
      <xsl:with-param name="elementName">paymentAmount/amount</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="$amount"/>
      </xsl:with-param>
      <xsl:with-param name="minIncl">0.01</xsl:with-param>
      <xsl:with-param name="maxIncl">3999999999999.99</xsl:with-param>
      <xsl:with-param name="maxDecs">2</xsl:with-param>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that paymentDate/dateAdjustments/businessDayConvention is equal to 'FOLLOWING'-->
    <xsl:if test="fpml:paymentDate/fpml:dateAdjustments[fpml:businessDayConvention!='FOLLOWING']">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** paymentDate/dateAdjustments/businessDayConvention must be equal to 'FOLLOWING'. Value = '<xsl:value-of select="fpml:paymentDate/fpml:dateAdjustments/fpml:businessDayConvention"/>'</text>
      </error>
    </xsl:if>
    <!--Test that premium payment date (paymentDate/unadjustedDate) is greater than or equal to tradeDate-->
    <xsl:variable name="tradeDate">
      <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade/fpml:tradeHeader/fpml:tradeDate"/>
    </xsl:variable>
    <xsl:variable name="paymentDate">
      <xsl:value-of select="fpml:paymentDate/fpml:unadjustedDate"/>
    </xsl:variable>
    <xsl:variable name="trdDate">
      <xsl:value-of select="number(concat(substring($tradeDate,1,4),substring($tradeDate,6,2),substring($tradeDate,9,2)))"/>
    </xsl:variable>
    <xsl:variable name="payDate">
      <xsl:value-of select="number(concat(substring($paymentDate,1,4),substring($paymentDate,6,2),substring($paymentDate,9,2)))"/>
    </xsl:variable>
    <xsl:if test="$payDate &lt; $trdDate">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** The premium payment date (paymentDate/unadjustedDate) must be greater than or equal to the tradeDate.  Value = '<xsl:value-of select="fpml:paymentDate/fpml:unadjustedDate"/>'.</text>
      </error>
    </xsl:if>
    <xsl:apply-templates select="fpml:paymentDate">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <!--Test for empty or invalid premium payment business centers -->
    <xsl:call-template name="isValidBusinessCenter">
      <xsl:with-param name="elementName">businessCenter</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:paymentDate/fpml:dateAdjustments/fpml:businessCenters/fpml:businessCenter"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="assetClass">
        <xsl:value-of select="$assetClass"/>
      </xsl:with-param>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that paymentDate/dateAdjustments/businessDayConvention is equal to 'FOLLOWING' if product type is 'CapFloor'-->
    <xsl:if test="$productType='CapFloor' and fpml:paymentDate/fpml:dateAdjustments[businessDayConvention!='FOLLOWING']">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** paymentDate/dateAdjustments/businessDayConvention must be equal to 'FOLLOWING' if product type is 'CapFloor'. Value = '<xsl:value-of select="paymentDate/dateAdjustments/businessDayConvention"/>'.</text>
      </error>
    </xsl:if>
    <xsl:variable name="premiumPaymentBusCenters">
      <xsl:for-each select="fpml:paymentDate/fpml:dateAdjustments/fpml:businessCenters/fpml:businessCenter">
        <xsl:sort select="."/>
        <xsl:value-of select="."/>
      </xsl:for-each>
    </xsl:variable>
    <xsl:choose>
      <xsl:when test="$productType='CapFloor'">
        <xsl:variable name="capFloorPaymentBusCenters">
          <xsl:for-each select="../fpml:capFloorStream/fpml:paymentDates/fpml:paymentDatesAdjustments/fpml:businessCenters/fpml:businessCenter">
            <xsl:sort select="."/>
            <xsl:value-of select="."/>
          </xsl:for-each>
        </xsl:variable>
        <xsl:if test="$premiumPaymentBusCenters != $capFloorPaymentBusCenters">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** paymentDate/dateAdjustments/businessCenters (premium payment business centers) must be the same as the payment business centers on the cap/floor  (../capFloorStream/paymentDates/paymentDatesAdjustments/businessCenters) if product type is 'CapFloor'.</text>
          </error>
        </xsl:if>
      </xsl:when>
    </xsl:choose>
  </xsl:template>
  <xsl:template match="fpml:europeanExercise">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <xsl:apply-templates select="fpml:expirationDate">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:earliestExerciseTime">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:expirationTime">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <!--Test that earliestExerciseTime/businessCenter is equal to expirationTime/businessCenter-->
    <xsl:if test="fpml:earliestExerciseTime/businessCenter != fpml:expirationTime/businessCenter">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** earliestExerciseTime/businessCenter must equal expirationTime/businessCenter.</text>
      </error>
    </xsl:if>
    <!--Test that earliestExerciseTime/hourMinuteTime is less than expirationTime/hourMinuteTime-->
    <xsl:variable name="earliest">
      <xsl:value-of select="concat(substring(fpml:earliestExerciseTime/fpml:hourMinuteTime,1,2),substring(fpml:earliestExerciseTime/fpml:hourMinuteTime,4,2),substring(fpml:earliestExerciseTime/fpml:hourMinuteTime,7,2))"/>
    </xsl:variable>
    <xsl:variable name="expiration">
      <xsl:value-of select="concat(substring(fpml:expirationTime/fpml:hourMinuteTime,1,2),substring(fpml:expirationTime/fpml:hourMinuteTime,4,2),substring(fpml:expirationTime/fpml:hourMinuteTime,7,2))"/>
    </xsl:variable>
    <xsl:if test="not($earliest &lt; $expiration)">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** earliestExerciseTime/hourMinuteTime (<xsl:value-of select="earliestExerciseTime/hourMinuteTime"/>) must be less than expirationTime/hourMinuteTime (<xsl:value-of select="fpml:expirationTime/fpml:hourMinuteTime"/>).</text>
      </error>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:expirationDate">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test that adjustableDate/dateAdjustments/businessDayConvention is equal to 'FOLLOWING' or 'PRECEDING' or 'MODFOLLOWING'-->
    <xsl:if test="fpml:adjustableDate/fpml:dateAdjustments[fpml:businessDayConvention!=('FOLLOWING' or 'MODFOLLOWING' or 'PRECEDING')]">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** adjustableDate/dateAdjustments/businessDayConvention must be equal to 'FOLLOWING'.</text>
      </error>
    </xsl:if>
    <xsl:apply-templates select="fpml:adjustableDate">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:adjustableDate">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for empty or invalid unadjustedDate-->
    <xsl:call-template name="isValidDate">
      <xsl:with-param name="elementName">unadjustedDate</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:unadjustedDate"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <xsl:apply-templates select="fpml:dateAdjustments">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:earliestExerciseTime">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for empty or invalid hourMinuteTime-->
    <xsl:call-template name="isValidTime">
      <xsl:with-param name="elementName">hourMinuteTime</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:hourMinuteTime"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test for empty or invalid businessCenter-->
    <xsl:call-template name="isValidBusinessCenter">
      <xsl:with-param name="elementName">businessCenter</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:businessCenter"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="assetClass">
        <xsl:value-of select="$assetClass"/>
      </xsl:with-param>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that businessCenter is not equal to 'EUTA' (not a true location)-->
    <xsl:variable name="businessCenter">
      <xsl:value-of select="fpml:businessCenter"/>
    </xsl:variable>
    <xsl:if test="$businessCenter='EUTA'">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** A time businessCenter must not be equal to 'EUTA'.</text>
      </error>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:expirationTime">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for empty or invalid hourMinuteTime-->
    <xsl:call-template name="isValidTime">
      <xsl:with-param name="elementName">hourMinuteTime</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:hourMinuteTime"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test for empty or invalid businessCenter-->
    <xsl:call-template name="isValidBusinessCenter">
      <xsl:with-param name="elementName">businessCenter</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:businessCenter"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="assetClass">
        <xsl:value-of select="$assetClass"/>
      </xsl:with-param>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that businessCenter is not equal to 'EUTA' (not a true location)-->
    <xsl:variable name="businessCenter">
      <xsl:value-of select="fpml:businessCenter"/>
    </xsl:variable>
    <xsl:if test="$businessCenter='EUTA'">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** A time businessCenter must not be equal to 'EUTA'.</text>
      </error>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:swapStream">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>]</xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for payerPartyReference/@href value of 'partyA' or 'partyB'-->
    <xsl:variable name="href1">
      <xsl:value-of select="fpml:payerPartyReference/@href"/>
    </xsl:variable>
    <xsl:choose>
      <xsl:when test="$href1='partyA'"/>
      <xsl:when test="$href1='partyB'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Missing or invalid payerPartyReference/@href value. Value = '<xsl:value-of select="$href1"/>'.</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
    <!--Test for receiverPartyReference/@href value of 'partyA' or 'partyB'-->
    <xsl:variable name="href2">
      <xsl:value-of select="fpml:receiverPartyReference/@href"/>
    </xsl:variable>
    <xsl:choose>
      <xsl:when test="$href2='partyA'"/>
      <xsl:when test="$href2='partyB'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Missing or invalid receiverPartyReference/@href value. Value = '<xsl:value-of select="$href2"/>'.</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
    <!--Test that payerPartyReference and receiverPartyReference are not the same-->
    <xsl:if test="$href1=$href2">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** payerPartyReference/@href and receiverPartyReference/@href values must not be the same.</text>
      </error>
    </xsl:if>
    <xsl:apply-templates select="fpml:calculationPeriodDates">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:paymentDates">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:resetDates">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:calculationPeriodAmount">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:stubCalculationPeriodAmount">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <!-- settlementProvision should only be present on fixedLeg-->
    <xsl:if test="(fpml:settlementProvision and ($productType = 'IRS' or $productType = 'OIS' or $productType ='Swaption') and  position()!=$fixedLeg)">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** settlementProvision should only be specified on the fixed leg of a non deliverable trade for IRS,OIS Swaption.</text>
      </error>
    </xsl:if>
    <xsl:apply-templates select="fpml:settlementProvision">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:party">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>]</xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for missing partyId-->
    <xsl:if test="not(fpml:partyId)">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Missing partyId.</text>
      </error>
    </xsl:if>
    <!--Test for empty partyName if present-->
    <xsl:variable name="partyName">
      <xsl:value-of select="fpml:partyName"/>
    </xsl:variable>
    <xsl:if test="fpml:partyName">
      <xsl:if test="$partyName=''">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Empty partyName.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that partyName string length does not exceed 200 characters-->
    <xsl:if test="string-length($partyName) &gt; 200">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Invalid partyName string length. Exceeded max length of 200 characters.</text>
      </error>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:calculationPeriodDates">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for missing or empty calculationPeriodDates/@id value-->
    <xsl:variable name="id">
      <xsl:value-of select="./@id"/>
    </xsl:variable>
    <xsl:if test="$id = ''">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Missing or empty calculationPeriodDates/@id value.</text>
      </error>
    </xsl:if>
    <!--Test that terminationDate is greater than effectiveDate-->
    <xsl:variable name="effectiveDate">
      <xsl:value-of select="fpml:effectiveDate/fpml:unadjustedDate"/>
    </xsl:variable>
    <xsl:variable name="terminationDate">
      <xsl:value-of select="fpml:terminationDate/fpml:unadjustedDate"/>
    </xsl:variable>
    <xsl:variable name="effDate">
      <xsl:value-of select="number(concat(substring($effectiveDate,1,4),substring($effectiveDate,6,2),substring($effectiveDate,9,2)))"/>
    </xsl:variable>
    <xsl:variable name="termDate">
      <xsl:value-of select="number(concat(substring($terminationDate,1,4),substring($terminationDate,6,2),substring($terminationDate,9,2)))"/>
    </xsl:variable>
    <xsl:if test="$effDate &gt;= $termDate">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** The terminationDate must be greater than the effectiveDate.</text>
      </error>
    </xsl:if>
    <xsl:apply-templates select="fpml:effectiveDate">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:terminationDate">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:calculationPeriodDatesAdjustments">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:if test="fpml:firstRegularPeriodStartDate">
      <xsl:call-template name="isValidDate">
        <xsl:with-param name="elementName">firstRegularPeriodStartDate</xsl:with-param>
        <xsl:with-param name="elementValue">
          <xsl:value-of select="fpml:firstRegularPeriodStartDate"/>
        </xsl:with-param>
        <xsl:with-param name="testNumber"/>
        <xsl:with-param name="context">
          <xsl:value-of select="$newContext"/>
        </xsl:with-param>
      </xsl:call-template>
    </xsl:if>
    <xsl:if test="fpml:lastRegularPeriodEndDate">
      <xsl:call-template name="isValidDate">
        <xsl:with-param name="elementName">lastRegularPeriodEndDate</xsl:with-param>
        <xsl:with-param name="elementValue">
          <xsl:value-of select="fpml:lastRegularPeriodEndDate"/>
        </xsl:with-param>
        <xsl:with-param name="testNumber"/>
        <xsl:with-param name="context">
          <xsl:value-of select="$newContext"/>
        </xsl:with-param>
      </xsl:call-template>
    </xsl:if>
    <!--Test that stubPeriodType is not in conflict with stubCalculationPeriodAmount initialStub|finalStub element if present-->
    <xsl:choose>
      <xsl:when test="(fpml:stubPeriodType='InitialShort' or fpml:stubPeriodType='InitialLong') and ../fpml:stubCalculationPeriodAmount/fpml:finalStub">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** stubPeriodType value of '<xsl:value-of select="fpml:StubPeriodType"/>' is inconsistent with presence of ../stubCalculationPeriodAmount/finalStub element.</text>
        </error>
      </xsl:when>
      <xsl:when test="(fpml:stubPeriodType='FinalShort' or fpml:stubPeriodType='FinalLong') and ../fpml:stubCalculationPeriodAmount/fpml:initialStub">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** stubPeriodType value of '<xsl:value-of select="fpml:StubPeriodType"/>' is inconsistent with presence of ../stubCalculationPeriodAmount/initialStub element.</text>
        </error>
      </xsl:when>
    </xsl:choose>
    <xsl:apply-templates select="fpml:calculationPeriodFrequency">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:effectiveDate">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for empty or invalid unadjustedDate-->
    <xsl:call-template name="isValidDate">
      <xsl:with-param name="elementName">unadjustedDate</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:unadjustedDate"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <xsl:apply-templates select="fpml:dateAdjustments">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <!--Test that if /dateAdjustments/businessDayConvention is not equal to 'NONE' that it equals the ../../paymentDates/paymentDatesAdjustments/businessDayConvention if product type-->
    <xsl:if test="//fpml:swap">
      <xsl:variable name="businessDayConvention1">
        <xsl:value-of select="fpml:dateAdjustments/fpml:businessDayConvention"/>
      </xsl:variable>
      <xsl:if test="$businessDayConvention1!='NONE'">
        <xsl:variable name="businessDayConvention2">
          <xsl:value-of select="../../fpml:paymentDates/fpml:paymentDatesAdjustments/fpml:businessDayConvention"/>
        </xsl:variable>
        <xsl:if test="$businessDayConvention1!=$businessDayConvention2">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>***  If not equal to 'NONE' dateAdjustments/businessDayConvention must equal ../../paymentDates/paymentDatesAdjustments/businessDayConvention.</text>
          </error>
        </xsl:if>
      </xsl:if>
    </xsl:if>
    <!--Test that if /dateAdjustments/businessDayConvention is not equal to 'NONE' that /dateAdjustments/businessCenters equals floating leg calculationPeriodDates/calculationPeriodDatesAdjustments/businessCenters if product type is 'SingleCurrencyInterestRateSwap', 'OIS', 'Single Currency Basis Swap' or 'Cross Currency Basis Swap' or 'Cross Currency Basis Swap'-->
    <xsl:if test="//fpml:swap and not($productType='ZC Inflation Swap')">
      <xsl:variable name="businessDayConvention1">
        <xsl:value-of select="fpml:dateAdjustments/fpml:businessDayConvention"/>
      </xsl:variable>
      <xsl:variable name="businessDayConvention2">
        <xsl:value-of select="//fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDatesAdjustments/fpml:businessDayConvention"/>
      </xsl:variable>
      <xsl:variable name="businessDayConvention3">
        <xsl:value-of select="//fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodDatesAdjustments/fpml:businessDayConvention"/>
      </xsl:variable>
      <xsl:if test="$businessDayConvention1!='NONE' and $businessDayConvention2!='NONE' and $businessDayConvention3!='NONE'">
        <xsl:variable name="busCenters1">
          <xsl:for-each select="fpml:dateAdjustments/fpml:businessCenters/fpml:businessCenter">
            <xsl:sort select="."/>
            <xsl:value-of select="."/>
          </xsl:for-each>
        </xsl:variable>
        <xsl:variable name="busCenters2">
          <xsl:choose>
            <xsl:when test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap'">
              <xsl:for-each select="../fpml:calculationPeriodDatesAdjustments/fpml:businessCenters/fpml:businessCenter">
                <xsl:sort select="."/>
                <xsl:value-of select="."/>
              </xsl:for-each>
            </xsl:when>
            <xsl:otherwise>
              <xsl:for-each select="//fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:calculationPeriodDatesAdjustments/fpml:businessCenters/fpml:businessCenter">
                <xsl:sort select="."/>
                <xsl:value-of select="."/>
              </xsl:for-each>
            </xsl:otherwise>
          </xsl:choose>
        </xsl:variable>
        <xsl:if test="$busCenters1!= $busCenters2">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** If dateAdjustments/businessDayConvention is not equal to 'NONE' /dateAdjustments/businessCenters must equal floating leg calculationPeriodDates/calculationPeriodDatesAdjustments/businessCenters.</text>
          </error>
        </xsl:if>
      </xsl:if>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:terminationDate">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <xsl:variable name="businessDayConvention1">
      <xsl:value-of select="fpml:dateAdjustments/fpml:businessDayConvention"/>
    </xsl:variable>
    <xsl:variable name="businessDayConvention2">
      <xsl:value-of select="//fpml:trade//fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:calculationPeriodDatesAdjustments/fpml:businessDayConvention"/>
    </xsl:variable>
    <xsl:variable name="businessDayConvention3">
      <xsl:value-of select="//fpml:trade//fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodDates/fpml:calculationPeriodDatesAdjustments/fpml:businessDayConvention"/>
    </xsl:variable>
    <!--Test that if /dateAdjustments/businessDayConvention is not equal to 'NONE' that /dateAdjustments/businessCenters equals floating leg calculationPeriodDates/calculationPeriodDatesAdjustments/businessCenters if product type is 'SingleCurrencyInterestRateSwap', 'OIS','Swaption',  'Single Currency Basis Swap or 'Cross Currency Basis Swap ' or 'Cross Currency IRS'-->
    <xsl:if test="//fpml:swap and not($productType='ZC Inflation Swap')">
      <xsl:if test="$businessDayConvention1!='NONE' and $businessDayConvention2!='NONE' and $businessDayConvention3!='NONE'">
        <xsl:variable name="busCenters1">
          <xsl:for-each select="fpml:dateAdjustments/fpml:businessCenters/fpml:businessCenter">
            <xsl:sort select="."/>
            <xsl:value-of select="."/>
          </xsl:for-each>
        </xsl:variable>
        <xsl:variable name="busCenters2">
          <xsl:choose>
            <xsl:when test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
              <xsl:for-each select="../fpml:calculationPeriodDatesAdjustments/fpml:businessCenters/fpml:businessCenter">
                <xsl:sort select="."/>
                <xsl:value-of select="."/>
              </xsl:for-each>
            </xsl:when>
            <xsl:otherwise>
              <xsl:for-each select="//fpml:swapStream[@id='floatingLeg']/fpml:calculationPeriodDates/fpml:calculationPeriodDatesAdjustments/fpml:businessCenters/fpml:businessCenter">
                <xsl:sort select="."/>
                <xsl:value-of select="."/>
              </xsl:for-each>
            </xsl:otherwise>
          </xsl:choose>
        </xsl:variable>
        <xsl:if test="$busCenters1!= $busCenters2 and  $productType!='SingleCurrencyInterestRateSwap'">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** If dateAdjustments/businessDayConvention is not equal to 'NONE' /dateAdjustments/businessCenters must equal floating leg calculationPeriodDates/calculationPeriodDatesAdjustments/businessCenters.</text>
          </error>
        </xsl:if>
      </xsl:if>
    </xsl:if>
    <!--Test that if /dateAdjustments/businessDayConvention is not equal to 'NONE' that /dateAdjustments/businessCenters equals floating leg calculationPeriodDates/calculationPeriodDatesAdjustments/businessCenters if product type is 'SingleCurrencyInterestRateSwap', 'OIS' or 'Swaption'-->
    <xsl:if test="//fpml:swap and ($productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS')">
      <xsl:if test="$businessDayConvention1!='NONE' and $businessDayConvention2!='NONE' and $businessDayConvention3!='NONE'">
        <xsl:variable name="busCenters1">
          <xsl:for-each select="fpml:dateAdjustments/fpml:businessCenters/fpml:businessCenter">
            <xsl:sort select="."/>
            <xsl:value-of select="."/>
          </xsl:for-each>
        </xsl:variable>
        <xsl:variable name="busCenters2">
          <xsl:for-each select="../fpml:calculationPeriodDatesAdjustments/fpml:businessCenters/fpml:businessCenter">
            <xsl:sort select="."/>
            <xsl:value-of select="."/>
          </xsl:for-each>
        </xsl:variable>
        <xsl:if test="$busCenters1!= $busCenters2">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** If dateAdjustments/businessDayConvention is not equal to 'NONE' /dateAdjustments/businessCenters must equal same leg calculationPeriodDates/calculationPeriodDatesAdjustments/businessCenters.</text>
          </error>
        </xsl:if>
      </xsl:if>
    </xsl:if>
    <!--Test that if /dateAdjustments/businessDayConvention is not equal to 'NONE' that /dateAdjustments/businessCenters equals ../calculationPeriodDatesAdjustments/businessCenters if product type is 'CapFloor'-->
    <xsl:if test="$productType='CapFloor'">
      <xsl:variable name="capFloorCalcPeriodDatesBusinessDayConvention">
        <xsl:value-of select="//fpml:trade//fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:calculationPeriodDatesAdjustments/fpml:businessDayConvention"/>
      </xsl:variable>
      <xsl:if test="$businessDayConvention1!='NONE' and capFloorCalcPeriodDatesBusinessDayConvention!='NONE'">
        <xsl:variable name="busCenters1">
          <xsl:for-each select="fpml:dateAdjustments/fpml:businessCenters/fpml:businessCenter">
            <xsl:sort select="."/>
            <xsl:value-of select="."/>
          </xsl:for-each>
        </xsl:variable>
        <xsl:variable name="busCenters2">
          <xsl:for-each select="../fpml:calculationPeriodDatesAdjustments/fpml:businessCenters/fpml:businessCenter">
            <xsl:sort select="."/>
            <xsl:value-of select="."/>
          </xsl:for-each>
        </xsl:variable>
        <xsl:if test="$busCenters1!= $busCenters2">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** If dateAdjustments/businessDayConvention is not equal to 'NONE' /dateAdjustments/businessCenters must equal ../calculationPeriodDatesAdjustments/businessCenters if product type is 'CapFloor'.</text>
          </error>
        </xsl:if>
      </xsl:if>
    </xsl:if>
    <!--Test for empty or invalid unadjustedDate-->
    <xsl:call-template name="isValidDate">
      <xsl:with-param name="elementName">unadjustedDate</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:unadjustedDate"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <xsl:apply-templates select="fpml:dateAdjustments">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:calculationPeriodDatesAdjustments">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for empty or invalid businessDayConvention-->
    <xsl:variable name="businessDayConvention">
      <xsl:value-of select="fpml:businessDayConvention"/>
    </xsl:variable>
    <xsl:call-template name="isValidBusinessDayConvention">
      <xsl:with-param name="elementName">businessDayConvention</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="$businessDayConvention"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that businessCentersReference is not present-->
    <xsl:if test="fpml:businessCentersReference">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Unexpected element businessCentersReference encountered.</text>
      </error>
    </xsl:if>
    <!--Test that businessCenters are not present if businessDayConvention is equal to 'NONE'-->
    <xsl:if test="$businessDayConvention='NONE'">
      <xsl:if test="fpml:businessCenters">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Unexpected element businessCenters encountered when businessDayConvention = 'NONE'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that businessCenters are present if businessDayConvention is not equal to 'NONE'-->
    <xsl:if test="$businessDayConvention!='NONE'">
      <xsl:if test="not(fpml:businessCenters)">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Missing businessCenters. Needed when businessDayConvention not equal to 'NONE'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <xsl:apply-templates select="fpml:businessCenters">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:calculationPeriodFrequency">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for empty or invalid period-->
    <xsl:call-template name="isValidPeriod">
      <xsl:with-param name="elementName">period</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:period"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that calculationPeriodFrequency is equal to 1M, 3M, 6M, 1Y or 1T if product type is 'OIS'-->
    <xsl:variable name="freq">
      <xsl:value-of select="fpml:periodMultiplier"/>
      <xsl:value-of select="fpml:period"/>
    </xsl:variable>
    <xsl:if test="$productType='OIS'">
      <xsl:choose>
        <xsl:when test="$freq='1M'"/>
        <xsl:when test="$freq='3M'"/>
        <xsl:when test="$freq='6M'"/>
        <xsl:when test="$freq='1Y'"/>
        <xsl:when test="$freq='1T'"/>
        <xsl:otherwise>
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** calculationPeriodFrequency must be equal to  1M, 3M, 6M,1Y or 1T if product type is 'OIS'. Value = '<xsl:value-of select="$freq"/>'.</text>
          </error>
        </xsl:otherwise>
      </xsl:choose>
    </xsl:if>
    <!--Test for empty or invalid rollConvention-->
    <xsl:call-template name="isValidRollConvention">
      <xsl:with-param name="elementName">rollConvention</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:rollConvention"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that rollConvention is equal to 'NONE' if calculationPeriodFrequency is equal to '1T'. -->
    <xsl:variable name="rollConvention">
      <xsl:value-of select="fpml:rollConvention"/>
    </xsl:variable>
    <xsl:if test="$freq='1T' and $tradeCurrency != 'CLP'">
      <xsl:if test="not($rollConvention='NONE')">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** rollConvention must be equal to 'NONE' if calculationPeriodFrequency is equal to '1T'. Value = '<xsl:value-of select="$rollConvention"/>'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that rollConvention is equal to 'NONE' if product type is 'SingleCurrencyInterestRateSwap', 'Swaption' or 'CapFloor' and trade currency is equal to 'MXN'-->
    <xsl:if test="($productType='SingleCurrencyInterestRateSwap' or $productType='Swaption' or $productType='CapFloor') and $tradeCurrency='MXN'">
      <xsl:if test="not($rollConvention='NONE')">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** rollConvention must be equal to 'NONE' if product type is 'SingleCurrencyInterestRateSwap', 'Swaption' or 'CapFloor' and currency is 'MXN'. Value = '<xsl:value-of select="$rollConvention"/>'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that trade currency is supported for IMM rolls if rollConvention is equal to 'IMM'-->
    <!--Test for valid effective date month if rollConvention is equal to 'IMM'-->
    <!--Test for valid termination date month if rollConvention is equal to 'IMM'-->
    <xsl:if test="starts-with($rollConvention,'IMM')">
      <xsl:variable name="floatFreq">
        <xsl:value-of select="//fpml:swapStream[@id='floatingLeg']/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:periodMultiplier"/>
        <xsl:value-of select="//fpml:swapStream[@id='floatingLeg']/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:period"/>
        <xsl:value-of select="//fpml:capFloorStream/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:periodMultiplier"/>
        <xsl:value-of select="//fpml:capFloorStream/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:period"/>
      </xsl:variable>
      <xsl:call-template name="isValidIMMCurrency">
        <xsl:with-param name="elementName"/>
        <xsl:with-param name="elementValue">
          <xsl:value-of select="$tradeCurrency"/>
        </xsl:with-param>
        <xsl:with-param name="testNumber"/>
        <xsl:with-param name="context">
          <xsl:value-of select="$newContext"/>
        </xsl:with-param>
      </xsl:call-template>
      <xsl:if test="$productType!='SingleCurrencyInterestRateSwap'">
        <!--Skip <effectiveDate> validation for IRS trades -->
        <xsl:call-template name="isValidIMMMonth">
          <xsl:with-param name="elementName">../fpml:effectiveDate/fpml:unadjustedDate</xsl:with-param>
          <xsl:with-param name="elementValue">
            <xsl:value-of select="../fpml:effectiveDate/fpml:unadjustedDate"/>
          </xsl:with-param>
          <xsl:with-param name="calculationPeriodFrequency">
            <xsl:value-of select="$floatFreq"/>
          </xsl:with-param>
          <xsl:with-param name="testNumber"/>
          <xsl:with-param name="context">
            <xsl:value-of select="$newContext"/>
          </xsl:with-param>
        </xsl:call-template>
        <xsl:call-template name="isValidIMMMonth">
          <!--Skip <terminationDate> validation for IRS trades -->
          <xsl:with-param name="elementName">../terminationDate/unadjustedDate</xsl:with-param>
          <xsl:with-param name="elementValue">
            <xsl:value-of select="../fpml:terminationDate/fpml:unadjustedDate"/>
          </xsl:with-param>
          <xsl:with-param name="calculationPeriodFrequency">
            <xsl:value-of select="$floatFreq"/>
          </xsl:with-param>
          <xsl:with-param name="testNumber"/>
          <xsl:with-param name="context">
            <xsl:value-of select="$newContext"/>
          </xsl:with-param>
        </xsl:call-template>
      </xsl:if>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:dateAdjustments">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for empty or invalid businessDayConvention-->
    <xsl:variable name="businessDayConvention">
      <xsl:value-of select="fpml:businessDayConvention"/>
    </xsl:variable>
    <xsl:call-template name="isValidBusinessDayConvention">
      <xsl:with-param name="elementName">businessDayConvention</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="$businessDayConvention"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that businessCentersReference is not present-->
    <xsl:if test="fpml:businessCentersReference">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Unexpected element businessCentersReference encountered.</text>
      </error>
    </xsl:if>
    <!--Test that businessCenters are not present if businessDayConvention is equal to 'NONE'-->
    <xsl:if test="$businessDayConvention='NONE'">
      <xsl:if test="fpml:businessCenters">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Unexpected element businessCenters encountered when businessDayConvention = 'NONE'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that businessCenters are present if businessDayConvention is not equal to 'NONE'-->
    <xsl:if test="$businessDayConvention!='NONE'">
      <xsl:if test="not(fpml:businessCenters)">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Missing businessCenters. Needed when businessDayConvention not equal to 'NONE'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <xsl:apply-templates select="fpml:businessCenters">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:businessCenters">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <xsl:apply-templates select="fpml:businessCenter">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:businessCenter">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>]</xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for empty or invalid businessCenter-->
    <xsl:call-template name="isValidBusinessCenter">
      <xsl:with-param name="elementName">businessCenter</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="."/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="assetClass">
        <xsl:value-of select="$assetClass"/>
      </xsl:with-param>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
  </xsl:template>
  <xsl:template match="fpml:paymentDates">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test that calculationPeriodDatesReference/@href value is equal to ../calculationPeriodDates/@id value-->
    <xsl:variable name="href">
      <xsl:value-of select="fpml:calculationPeriodDatesReference/@href"/>
    </xsl:variable>
    <xsl:variable name="id">
      <xsl:value-of select="../fpml:calculationPeriodDates/@id"/>
    </xsl:variable>
    <xsl:if test="$href!=$id">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Missing or invalid calculationPeriodDatesReference/@href value. Value is not equal to ../calculationPeriodDates/@id. Value of href = '<xsl:value-of select="$href"/>' and id = '<xsl:value-of select="$id"/>'.</text>
      </error>
    </xsl:if>
    <xsl:apply-templates select="fpml:paymentFrequency">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <!--Test for empty or invalid payRelativeTo-->
    <xsl:variable name="payRelativeTo">
      <xsl:value-of select="fpml:payRelativeTo"/>
    </xsl:variable>
    <xsl:call-template name="isValidPayRelativeTo">
      <xsl:with-param name="elementName">payRelativeTo</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="$payRelativeTo"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <xsl:if test="$version='1-0' and paymentDaysOffset">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** paymentDaysOffset must not be present if SWBML version = "1-0".</text>
      </error>
    </xsl:if>
    <xsl:apply-templates select="fpml:paymentDaysOffset">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:paymentDatesAdjustments">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:paymentFrequency">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for empty or invalid period-->
    <xsl:variable name="period">
      <xsl:value-of select="fpml:period"/>
    </xsl:variable>
    <xsl:call-template name="isValidPeriod">
      <xsl:with-param name="elementName">period</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="$period"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <xsl:variable name="freq">
      <xsl:value-of select="fpml:periodMultiplier"/>
      <xsl:value-of select="fpml:period"/>
    </xsl:variable>
    <!--Test that paymentFrequency is equal to 1M, 3M, 6M, 1Y or 1T if product type is 'OIS' -->
    <xsl:if test="$productType='OIS'">
      <xsl:choose>
        <xsl:when test="$freq='1M'"/>
        <xsl:when test="$freq='3M'"/>
        <xsl:when test="$freq='6M'"/>
        <xsl:when test="$freq='1Y'"/>
        <xsl:when test="$freq='1T'"/>
        <xsl:otherwise>
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** paymentFrequency must be equal to 1M, 3M, 6M,1Y or 1T if product type is 'OIS'. Value = '<xsl:value-of select="$freq"/>'.</text>
          </error>
        </xsl:otherwise>
      </xsl:choose>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:paymentDaysOffset">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test that periodMultiplier is not equal to '0'-->
    <xsl:variable name="periodMultiplier">
      <xsl:value-of select="fpml:periodMultiplier"/>
    </xsl:variable>
    <xsl:if test="$periodMultiplier='0'">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** periodMultiplier must not be equal to '0'</text>
      </error>
    </xsl:if>
    <!--Test that period is equal to 'D'-->
    <xsl:variable name="period">
      <xsl:value-of select="fpml:period"/>
    </xsl:variable>
    <xsl:if test="$period!='D'">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** period must be equal to 'D'. Value = '<xsl:value-of select="$period"/>'</text>
      </error>
    </xsl:if>
    <!--Test that dayType is equal to 'Business'-->
    <xsl:variable name="dayType">
      <xsl:value-of select="fpml:dayType"/>
    </xsl:variable>
    <xsl:if test="$dayType!='Business'">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** dayType must be equal to 'Business'. Value = '<xsl:value-of select="$dayType"/>'</text>
      </error>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:paymentDatesAdjustments">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test that businessDayConvention does not equal 'NONE'-->
    <xsl:variable name="businessDayConvention">
      <xsl:value-of select="fpml:businessDayConvention"/>
    </xsl:variable>
    <xsl:if test="$businessDayConvention='NONE'">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** businessDayConvention must not be equal to 'NONE'.</text>
      </error>
    </xsl:if>
    <!--Test for empty or invalid businessDayConvention-->
    <xsl:call-template name="isValidBusinessDayConvention">
      <xsl:with-param name="elementName">businessDayConvention</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="$businessDayConvention"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that businessCentersReference is not present-->
    <xsl:if test="fpml:businessCentersReference">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Unexpected element businessCentersReference encountered.</text>
      </error>
    </xsl:if>
    <!--Test that businessCenters are present if businessDayConvention is not equal to 'NONE'-->
    <xsl:if test="$businessDayConvention!='NONE'">
      <xsl:if test="not(fpml:businessCenters)">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Missing businessCenters. Needed when businessDayConvention not equal to 'NONE'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <xsl:apply-templates select="fpml:businessCenters">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:resetDates">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test that calculationPeriodDatesReference/@href value is equal to ../calculationPeriodDates/@id value-->
    <xsl:variable name="href">
      <xsl:value-of select="fpml:calculationPeriodDatesReference/@href"/>
    </xsl:variable>
    <xsl:variable name="id">
      <xsl:value-of select="../fpml:calculationPeriodDates/@id"/>
    </xsl:variable>
    <xsl:if test="$href!=$id">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Missing or invalid calculationPeriodDatesReference/@href value. Value is not equal to ../calculationPeriodDates/@id. Value of href = '<xsl:value-of select="$href"/>' and id = '<xsl:value-of select="$id"/>'.</text>
      </error>
    </xsl:if>
    <!--Test for empty or missing resetDates/@id value-->
    <xsl:variable name="id2">
      <xsl:value-of select="./@id"/>
    </xsl:variable>
    <xsl:if test="$id2 =''">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Empty or missing resetDates/@id value. Value = '<xsl:value-of select="$id2"/>'.</text>
      </error>
    </xsl:if>
    <!--Test that resetRelativeTo element is not present if Reset Freq = 1D-->
    <xsl:variable name="resetFreq">
      <xsl:value-of select="fpml:resetFrequency/fpml:periodMultiplier"/>
      <xsl:value-of select="fpml:resetFrequency/fpml:period"/>
    </xsl:variable>
    <xsl:if test="fpml:resetRelativeTo">
      <xsl:if test="$resetFreq= '1D'">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Unexpected resetRelativeTo child element encountered. Not allowed if Reset Frequency is daily.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test for empty or invalid resetRelativeTo only if reset freq is not daily-->
    <xsl:if test="$resetFreq!='1D'">
      <xsl:call-template name="isValidResetRelativeTo">
        <xsl:with-param name="elementName">resetRelativeTo</xsl:with-param>
        <xsl:with-param name="elementValue">
          <xsl:value-of select="fpml:resetRelativeTo"/>
        </xsl:with-param>
        <xsl:with-param name="testNumber"/>
        <xsl:with-param name="context">
          <xsl:value-of select="$newContext"/>
        </xsl:with-param>
      </xsl:call-template>
    </xsl:if>
    <!--Test that rateCutOffDaysOffset is only present where resetFreq is daily-->
    <xsl:if test="fpml:rateCutOffDaysOffset">
      <xsl:if test="$resetFreq!='1D'">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Unexpected rateCutOffDays child element encountered. Not allowed unless Reset Frequency is daily.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that initialFixingDate element is not present if FpML version = "1-0"-->
    <xsl:if test="$FpMLVersion='1-0'">
      <xsl:if test="fpml:initialFixingDate">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Unexpected initialFixingDate child element encountered. Not valid in FpML version = "1-0".</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that initialFixingDate element is not present if product type is 'OIS' or 'CapFloor'-->
    <xsl:if test="fpml:initialFixingDate">
      <xsl:if test="$productType='OIS' or $productType='CapFloor'">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Unexpected initialFixingDate child element encountered. Not allowed if product type is 'OIS' or 'CapFloor'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <xsl:apply-templates select="fpml:initialFixingDate">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:fixingDates">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:resetFrequency">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:resetDatesAdjustments">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:rateCutOffDaysOffset">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:initialFixingDate">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test that periodMultiplier is a valid number and in the range -99 to 0-->
    <xsl:variable name="periodMultiplier">
      <xsl:value-of select="fpml:periodMultiplier"/>
    </xsl:variable>
    <xsl:call-template name="isValidIntegerNumber">
      <xsl:with-param name="elementName">periodMultiplier</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="$periodMultiplier"/>
      </xsl:with-param>
      <xsl:with-param name="minIncl">-99</xsl:with-param>
      <xsl:with-param name="maxIncl">0</xsl:with-param>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that period is equal to 'D'-->
    <xsl:variable name="period">
      <xsl:value-of select="fpml:period"/>
    </xsl:variable>
    <xsl:if test="$period!='D'">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** period must be equal to 'D'. Value = '<xsl:value-of select="$period"/>'</text>
      </error>
    </xsl:if>
    <!--Test that dayType is not present if periodMultiplier is equal to '0' and period is equal to 'D'-->
    <!--Test that businessDayConvention is equal to 'PRECEDING' if periodMultiplier is equal to '0' and period is equal to 'D'-->
    <xsl:if test="$periodMultiplier='0' and $period='D'">
      <xsl:if test="fpml:dayType">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** dayType should not be present if periodMultiplier is '0' and period is 'D'.</text>
        </error>
      </xsl:if>
      <xsl:if test="not(fpml:businessDayConvention='PRECEDING')">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** businessDayConvention must equal 'PRECEDING' if periodMultiplier is '0' and period is 'D'. Value = '<xsl:value-of select="fpml:businessDayConvention"/>'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that businessDayConvention is equal to 'NONE' if period is equal to 'D' and periodMultiplier is not equal to '0' and dayType is equal to 'Business'-->
    <xsl:variable name="dayType">
      <xsl:value-of select="fpml:dayType"/>
    </xsl:variable>
    <xsl:if test="$periodMultiplier!='0' and $period='D' and $dayType='Business'">
      <xsl:if test="not(fpml:businessDayConvention='NONE')">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** businessDayConvention must equal 'NONE' if period is equal to 'D' and periodMultiplier is not equal to '0' and dayType is equal to 'Business'. Value = '<xsl:value-of select="fpml:businessDayConvention"/>'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test for empty or invalid dayType-->
    <xsl:if test="not($periodMultiplier='0' and $period='D')">
      <xsl:call-template name="isValidDayType">
        <xsl:with-param name="elementName">dayType</xsl:with-param>
        <xsl:with-param name="elementValue">
          <xsl:value-of select="$dayType"/>
        </xsl:with-param>
        <xsl:with-param name="testNumber"/>
        <xsl:with-param name="context">
          <xsl:value-of select="$newContext"/>
        </xsl:with-param>
      </xsl:call-template>
    </xsl:if>
    <!--Test for empty or invalid businessDayConvention-->
    <xsl:variable name="businessDayConvention">
      <xsl:value-of select="fpml:businessDayConvention"/>
    </xsl:variable>
    <xsl:call-template name="isValidBusinessDayConvention">
      <xsl:with-param name="elementName">businessDayConvention</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="$businessDayConvention"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that businessCentersReference is not present-->
    <xsl:if test="fpml:businessCentersReference">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Unexpected element businessCentersReference encountered.</text>
      </error>
    </xsl:if>
    <!--Test that businessCenters are present if businessDayConvention is not equal to 'NONE'-->
    <xsl:if test="$businessDayConvention!='NONE'">
      <xsl:if test="not(fpml:businessCenters)">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Missing businessCenters. Needed when businessDayConvention not equal to 'NONE'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that businessCenters are present if dayType is equal to 'Business'-->
    <xsl:if test="$dayType='Business'">
      <xsl:if test="not(fpml:businessCenters)">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Missing businessCenters. Needed when dayType is equal to 'Business'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <xsl:apply-templates select="fpml:businessCenters">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <!--Test that dateRelativeTo/@href value is equal to ../../resetDates/@id value-->
    <xsl:variable name="href">
      <xsl:value-of select="fpml:dateRelativeTo/@href"/>
    </xsl:variable>
    <xsl:variable name="id">
      <xsl:value-of select="../../fpml:resetDates/@id"/>
    </xsl:variable>
    <xsl:if test="$href!=$id">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Missing or invalid dateRelativeTo/@href value. Value is not equal to ../../resetDates/@id. Value of href = '<xsl:value-of select="$href"/>' and id = '<xsl:value-of select="$id"/>'.</text>
      </error>
    </xsl:if>
    <!--Test initialFixingDate rules are not the same as those defined by ../fixingDates-->
    <xsl:variable name="initialFixingPeriodMultiplier">
      <xsl:for-each select="periodMultiplier">
        <xsl:sort select="."/>
        <xsl:value-of select="."/>
      </xsl:for-each>
    </xsl:variable>
    <xsl:variable name="fixingPeriodMultiplier">
      <xsl:for-each select="../fpml:fixingDates/fpml:periodMultiplier">
        <xsl:sort select="."/>
        <xsl:value-of select="."/>
      </xsl:for-each>
    </xsl:variable>
    <xsl:variable name="initialFixingBusCenters">
      <xsl:for-each select="fpml:businessCenters/fpml:businessCenter">
        <xsl:sort select="."/>
        <xsl:value-of select="."/>
      </xsl:for-each>
    </xsl:variable>
    <xsl:variable name="fixingBusCenters">
      <xsl:for-each select="../fpml:fixingDates/fpml:businessCenters/fpml:businessCenter">
        <xsl:sort select="."/>
        <xsl:value-of select="."/>
      </xsl:for-each>
    </xsl:variable>
    <xsl:if test="($initialFixingPeriodMultiplier = $fixingPeriodMultiplier) and ($initialFixingBusCenters = $fixingBusCenters)">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** initialFixingDate offset rules must only be included if they are different to those specified in ..\fixingDates. Currently they are specified the same.</text>
      </error>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:fixingDates">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <xsl:variable name="periodMultiplier">
      <xsl:value-of select="fpml:periodMultiplier"/>
    </xsl:variable>
    <xsl:choose>
      <xsl:when test="$tradeCurrency = 'BRL'">
        <!--Test that periodMultiplier is a valid number and in the range -99 to 99-->
        <xsl:call-template name="isValidIntegerNumber">
          <xsl:with-param name="elementName">periodMultiplier</xsl:with-param>
          <xsl:with-param name="elementValue">
            <xsl:value-of select="$periodMultiplier"/>
          </xsl:with-param>
          <xsl:with-param name="minIncl">-99</xsl:with-param>
          <xsl:with-param name="maxIncl">99</xsl:with-param>
          <xsl:with-param name="context">
            <xsl:value-of select="$newContext"/>
          </xsl:with-param>
        </xsl:call-template>
      </xsl:when>
      <xsl:otherwise>
        <!--Test that periodMultiplier is a valid number and in the range -99 to 0-->
        <xsl:call-template name="isValidIntegerNumber">
          <xsl:with-param name="elementName">periodMultiplier</xsl:with-param>
          <xsl:with-param name="elementValue">
            <xsl:value-of select="$periodMultiplier"/>
          </xsl:with-param>
          <xsl:with-param name="minIncl">-99</xsl:with-param>
          <xsl:with-param name="maxIncl">0</xsl:with-param>
          <xsl:with-param name="context">
            <xsl:value-of select="$newContext"/>
          </xsl:with-param>
        </xsl:call-template>
      </xsl:otherwise>
    </xsl:choose>
    <!--Test that period is equal to 'D'-->
    <xsl:variable name="period">
      <xsl:value-of select="fpml:period"/>
    </xsl:variable>
    <xsl:if test="$period!='D'">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** period must be equal to 'D'. Value = '<xsl:value-of select="$period"/>'</text>
      </error>
    </xsl:if>
    <!--Test that dayType is not present if periodMultiplier is equal to '0' and period is equal to 'D'-->
    <!--Test that businessDayConvention is equal to 'PRECEDING' if periodMultiplier is equal to '0' and period is equal to 'D'-->
    <xsl:if test="$periodMultiplier='0' and $period='D'">
      <xsl:if test="fpml:dayType">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** dayType should not be present if periodMultiplier is '0' and period is 'D'.</text>
        </error>
      </xsl:if>
      <xsl:if test="not(fpml:businessDayConvention='PRECEDING')">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** businessDayConvention must equal 'PRECEDING' if periodMultiplier is '0' and period is 'D'. Value = '<xsl:value-of select="fpml:businessDayConvention"/>'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that businessDayConvention is equal to 'NONE' if period is equal to 'D' and periodMultiplier is not equal to '0' and dayType is equal to 'Business'-->
    <xsl:variable name="dayType">
      <xsl:value-of select="fpml:dayType"/>
    </xsl:variable>
    <xsl:if test="$periodMultiplier!='0' and $period='D' and $dayType='Business'">
      <xsl:if test="not(fpml:businessDayConvention='NONE')">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** businessDayConvention must equal 'NONE' if period is equal to 'D' and periodMultiplier is not equal to '0' and dayType is equal to 'Business'. Value = '<xsl:value-of select="fpml:businessDayConvention"/>'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test for empty or invalid dayType-->
    <xsl:if test="not($periodMultiplier='0' and $period='D')">
      <xsl:call-template name="isValidDayType">
        <xsl:with-param name="elementName">dayType</xsl:with-param>
        <xsl:with-param name="elementValue">
          <xsl:value-of select="$dayType"/>
        </xsl:with-param>
        <xsl:with-param name="testNumber"/>
        <xsl:with-param name="context">
          <xsl:value-of select="$newContext"/>
        </xsl:with-param>
      </xsl:call-template>
    </xsl:if>
    <!--Test for empty or invalid businessDayConvention-->
    <xsl:variable name="businessDayConvention">
      <xsl:value-of select="fpml:businessDayConvention"/>
    </xsl:variable>
    <xsl:call-template name="isValidBusinessDayConvention">
      <xsl:with-param name="elementName">businessDayConvention</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="$businessDayConvention"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that businessCentersReference is not present-->
    <xsl:if test="fpml:businessCentersReference">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Unexpected element businessCentersReference encountered.</text>
      </error>
    </xsl:if>
    <!--Test that businessCenters are present if businessDayConvention is not equal to 'NONE'-->
    <xsl:if test="$businessDayConvention!='NONE'">
      <xsl:if test="not(fpml:businessCenters)">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Missing businessCenters. Needed when businessDayConvention not equal to 'NONE'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that businessCenters are present if dayType is equal to 'Business'-->
    <xsl:if test="$dayType='Business'">
      <xsl:if test="not(fpml:businessCenters)">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Missing businessCenters. Needed when dayType is equal to 'Business'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <xsl:apply-templates select="fpml:businessCenters">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <!--Test that dateRelativeTo/@href value is equal to ../../resetDates/@id value-->
    <xsl:variable name="href">
      <xsl:value-of select="fpml:dateRelativeTo/@href"/>
    </xsl:variable>
    <xsl:variable name="id">
      <xsl:value-of select="../../fpml:resetDates/@id"/>
    </xsl:variable>
    <xsl:if test="$href!=$id">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Missing or invalid dateRelativeTo/@href value. Value is not equal to ../../resetDates/@id. Value of href = '<xsl:value-of select="$href"/>' and id = '<xsl:value-of select="$id"/>'.</text>
      </error>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:resetFrequency">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for empty or invalid period-->
    <xsl:call-template name="isValidPeriod">
      <xsl:with-param name="elementName">period</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:period"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <xsl:variable name="freq">
      <xsl:value-of select="fpml:periodMultiplier"/>
      <xsl:value-of select="fpml:period"/>
    </xsl:variable>
    <xsl:choose>
      <!--Test that resetFrequency is equal to 1D, 1W, 1M, 3M, 6M or 1Y if product type is 'Single Currency Basis Swap'-->
      <xsl:when test="$productType='Single Currency Basis Swap'">
        <xsl:choose>
          <xsl:when test="$freq='1D'"/>
          <xsl:when test="$freq='1W'"/>
          <xsl:when test="$freq='1M'"/>
          <xsl:when test="$freq='3M'"/>
          <xsl:when test="$freq='6M'"/>
          <xsl:when test="$freq='1Y'"/>
          <xsl:when test="$freq='1T'"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$newContext"/>
              </context>
              <text>*** resetFrequency must be equal to 1D, 1W, 1M, 3M, 6M 1Y or 1T if product type is 'Single Currency Basis Swap'(1T is only supported for OIS indices). Value = '<xsl:value-of select="$freq"/>'.</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
      <!--Test that resetFrequency is equal to 28D, 1M, 3M, 6M or 1Y if product type is 'SingleCurrencyInterestRateSwap', 'CapFloor', 'Swaption' or 'Cross Currency Basis Swap'-->
      <xsl:when test="$productType='SingleCurrencyInterestRateSwap' or $productType='CapFloor' or $productType='Swaption' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
        <xsl:choose>
          <xsl:when test="$tradeCurrency='BRL'">
            <xsl:if test="$freq!='1D'">
              <error>
                <context>
                  <xsl:value-of select="$newContext"/>
                </context>
                <text>*** resetFrequency must be equal to 1D if product type is 'SingleCurrencyInterestRateSwap' and currency is 'BRL'. Value = '<xsl:value-of select="$freq"/>'.</text>
              </error>
            </xsl:if>
          </xsl:when>
          <xsl:when test="$freq='1W' and $tradeCurrency='CNY'"/>
          <xsl:when test="$freq='28D'"/>
          <xsl:when test="$freq='1M'"/>
          <xsl:when test="$freq='3M'"/>
          <xsl:when test="$freq='6M'"/>
          <xsl:when test="$freq='1Y'"/>
          <xsl:when test="$freq='1T' and $tradeCurrency='CLP'"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$newContext"/>
              </context>
              <text>*** resetFrequency must be equal to 28D, 1M, 3M, 6M or 1Y if product type is 'SingleCurrencyInterestRateSwap', 'CapFloor', 'Swaption' or 'Cross Currency Basis Swap' or $'Cross Currency IRS'. Value = '<xsl:value-of select="$freq"/>'.</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
      <!--Test that resetFrequency is equal to 1M, 3M, 6M, 1Y or 1T if product type is 'OIS'-->
      <xsl:when test="$productType='OIS'">
        <xsl:choose>
          <xsl:when test="$freq='1M'"/>
          <xsl:when test="$freq='3M'"/>
          <xsl:when test="$freq='6M'"/>
          <xsl:when test="$freq='1Y'"/>
          <xsl:when test="$freq='1T'"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$newContext"/>
              </context>
              <text>*** resetFrequency must be equal to 1M, 3M, 6M,1Y or 1T if product type is 'OIS'. Value = '<xsl:value-of select="$freq"/>'.</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
    </xsl:choose>
    <!--Test that if the resetFrequency is equal to '1W' and not currency 'CNY' that the weeklyRollConvention is present-->
    <xsl:if test="$freq='1W'">
      <xsl:if test="$tradeCurrency!='CNY'">
        <xsl:if test="not(fpml:weeklyRollConvention)">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** weeklyRollConvention must be present if resetFrequency='1W'</text>
          </error>
        </xsl:if>
      </xsl:if>
    </xsl:if>
    <!--Test that the weeklyRollConvention is only present where resetFreq='1W' -->
    <xsl:if test="fpml:weeklyRollConvention">
      <xsl:if test="$freq!='1W'">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Unexpected weeklyRollConvention child element encountered. Not allowed unless Reset Frequency is weekly.</text>
        </error>
      </xsl:if>
      <!--Test for invalid weeklyRollConvention-->
      <xsl:call-template name="isValidWeeklyRollConvention">
        <xsl:with-param name="elementName">weeklyRollConvention</xsl:with-param>
        <xsl:with-param name="elementValue">
          <xsl:value-of select="fpml:weeklyRollConvention"/>
        </xsl:with-param>
        <xsl:with-param name="testNumber"/>
        <xsl:with-param name="context">
          <xsl:value-of select="$newContext"/>
        </xsl:with-param>
      </xsl:call-template>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:resetDatesAdjustments">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for empty or invalid businessDayConvention-->
    <xsl:variable name="businessDayConvention">
      <xsl:value-of select="fpml:businessDayConvention"/>
    </xsl:variable>
    <xsl:call-template name="isValidBusinessDayConvention">
      <xsl:with-param name="elementName">businessDayConvention</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="$businessDayConvention"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that businessCentersReference is not present-->
    <xsl:if test="fpml:businessCentersReference">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Unexpected element businessCentersReference encountered.</text>
      </error>
    </xsl:if>
    <!--Test that businessCenters are present if businessDayConvention is not equal to 'NONE'-->
    <xsl:if test="$businessDayConvention!='NONE'">
      <xsl:if test="not(fpml:businessCenters)">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Missing businessCenters. Needed when businessDayConvention not equal to 'NONE'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <xsl:apply-templates select="fpml:businessCenters">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:rateCutOffDaysOffset">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <xsl:variable name="periodMultiplier">
      <xsl:value-of select="fpml:periodMultiplier"/>
    </xsl:variable>
    <!--Test that periodMultiplier is a valid number and in the range -99 to 0-->
    <xsl:call-template name="isValidIntegerNumber">
      <xsl:with-param name="elementName">periodMultiplier</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="$periodMultiplier"/>
      </xsl:with-param>
      <xsl:with-param name="minIncl">-99</xsl:with-param>
      <xsl:with-param name="maxIncl">0</xsl:with-param>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that periodMultiplier is not equal to '0'-->
    <xsl:if test="$periodMultiplier='0'">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** periodMultiplier must not be equal to '0'</text>
      </error>
    </xsl:if>
    <!--Test that period is equal to 'D'-->
    <xsl:variable name="period">
      <xsl:value-of select="fpml:period"/>
    </xsl:variable>
    <xsl:if test="$period!='D'">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** period must be equal to 'D'. Value = '<xsl:value-of select="$period"/>'</text>
      </error>
    </xsl:if>
    <!--Test that dayType is equal to 'Business'-->
    <xsl:variable name="dayType">
      <xsl:value-of select="fpml:dayType"/>
    </xsl:variable>
    <xsl:if test="$dayType!='Business'">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** dayType must be equal to 'Business'. Value = '<xsl:value-of select="$dayType"/>'</text>
      </error>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:calculationPeriodAmount">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <xsl:if test="$interestRateSwapType = 'zeroCouponInterestRateSwapWithFixedAmount'">
      <xsl:apply-templates select="fpml:knownAmountSchedule">
        <xsl:with-param name="context">
          <xsl:value-of select="$newContext"/>
        </xsl:with-param>
      </xsl:apply-templates>
    </xsl:if>
    <xsl:apply-templates select="fpml:calculation">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:knownAmountSchedule">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test that initialValue is a valid number and in the range 0.01 to 3999999999999.99-->
    <xsl:variable name="initialValue">
      <xsl:value-of select="fpml:initialValue"/>
    </xsl:variable>
    <xsl:call-template name="isValidNumber">
      <xsl:with-param name="elementName">initialValue</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="$initialValue"/>
      </xsl:with-param>
      <xsl:with-param name="minIncl">0.01</xsl:with-param>
      <xsl:with-param name="maxIncl">3999999999999.99</xsl:with-param>
      <xsl:with-param name="maxDecs">2</xsl:with-param>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
  </xsl:template>
  <xsl:template match="fpml:calculation">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for empty or invalid dayCountFraction-->
    <xsl:call-template name="isValidDayCountFraction">
      <xsl:with-param name="elementName">dayCountFraction</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:dayCountFraction"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that compoundingMethod is not present if productType is 'OIS' or 'CapFloor'-->
    <!--Test that compoundingMethod is present on floating stream only-->
    <!--Test for empty or invalid compoundingMethod if present-->
    <!-- Test that compoundingMethod of SpreadExclusive is not present under ISDA2000-->
    <xsl:if test="fpml:compoundingMethod">
      <xsl:choose>
        <xsl:when test="($productType='OIS' or $productType='CapFloor')">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** compoundingMethod must not be present if product type is 'CapFloor'.</text>
          </error>
        </xsl:when>
        <xsl:when test="not(../../fpml:resetDates)">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** compoundingMethod must only exist on floating stream.</text>
          </error>
        </xsl:when>
        <xsl:when test="fpml:compoundingMethod = 'SpreadExclusive' and //fpml:documentation/fpml:contractualDefinitions = 'ISDA2000'">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** compoundingMethod of SpreadExclusive not valid under contractual definition of ISDA2000.</text>
          </error>
        </xsl:when>
        <xsl:otherwise>
          <xsl:call-template name="isValidCompoundingMethod">
            <xsl:with-param name="elementName">compoundingMethod</xsl:with-param>
            <xsl:with-param name="elementValue">
              <xsl:value-of select="fpml:compoundingMethod"/>
            </xsl:with-param>
            <xsl:with-param name="testNumber"/>
            <xsl:with-param name="context">
              <xsl:value-of select="$newContext"/>
            </xsl:with-param>
          </xsl:call-template>
        </xsl:otherwise>
      </xsl:choose>
    </xsl:if>
    <!--Test that compoundingMethod is present on floating stream if compounding is implied by different payment and calculation frequencies-->
    <!--Test that compoundingMethod not present on floating stream if compounding is not implied by payment and calculation frequencies-->
    <xsl:if test="not($productType='OIS' or $productType='CapFloor')">
      <xsl:if test="../../fpml:resetDates">
        <xsl:variable name="calcFreq">
          <xsl:value-of select="../../fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:periodMultiplier"/>
          <xsl:value-of select="../../fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:period"/>
        </xsl:variable>
        <xsl:variable name="payFreq">
          <xsl:value-of select="../../fpml:paymentDates/fpml:paymentFrequency/fpml:periodMultiplier"/>
          <xsl:value-of select="../../fpml:paymentDates/fpml:paymentFrequency/fpml:period"/>
        </xsl:variable>
        <xsl:if test="not($calcFreq = $payFreq)">
          <xsl:if test="not(fpml:compoundingMethod)">
            <error>
              <context>
                <xsl:value-of select="$newContext"/>
              </context>
              <text>*** Missing element. compoundingMethod must be present when compounding is implied by different payment and calculation frequencies.</text>
            </error>
          </xsl:if>
        </xsl:if>
        <xsl:if test="$calcFreq = $payFreq and $tradeCurrency != 'CLP'">
          <xsl:if test="fpml:compoundingMethod">
            <error>
              <context>
                <xsl:value-of select="$newContext"/>
              </context>
              <text>*** compoundingMethod must not be present when compounding is not implied by payment and calculation frequencies.</text>
            </error>
          </xsl:if>
        </xsl:if>
      </xsl:if>
    </xsl:if>
    <xsl:apply-templates select="fpml:notionalSchedule">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:if test="($productType='ZC Inflation Swap')">
      <xsl:apply-templates select="fpml:inflationRateCalculation">
        <xsl:with-param name="context">
          <xsl:value-of select="$newContext"/>
        </xsl:with-param>
      </xsl:apply-templates>
    </xsl:if>
    <!--Test that fixedRateSchedule is not present if product type is 'CapFloor'-->
    <xsl:if test="$productType='CapFloor'">
      <xsl:if test="fpml:fixedRateSchedule">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** fixedRateSchedule must not be present if product type is 'CapFloor'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <xsl:apply-templates select="fpml:fixedRateSchedule">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:floatingRateCalculation">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:if test="$MarkToMarket='true'">
      <xsl:apply-templates select="fpml:fxLinkedNotionalSchedule">
        <xsl:with-param name="context">
          <xsl:value-of select="$newContext"/>
        </xsl:with-param>
      </xsl:apply-templates>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:fxLinkedNotionalSchedule">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--When Cross Currency Basis Swap is of type Mark-To-Market, test that if fxLinkedNotionalSchedule/initialValue exists it  is a valid number and in the range 0.01 to 3999999999999.99-->
    <xsl:if test="fpml:initialValue">
      <xsl:variable name="initialValue">
        <xsl:value-of select="fpml:initialValue"/>
      </xsl:variable>
      <xsl:call-template name="isValidNumber">
        <xsl:with-param name="elementName">initialValue</xsl:with-param>
        <xsl:with-param name="elementValue">
          <xsl:value-of select="$initialValue"/>
        </xsl:with-param>
        <xsl:with-param name="minIncl">0.01</xsl:with-param>
        <xsl:with-param name="maxIncl">3999999999999.99</xsl:with-param>
        <xsl:with-param name="maxDecs">2</xsl:with-param>
        <xsl:with-param name="context">
          <xsl:value-of select="$newContext"/>
        </xsl:with-param>
      </xsl:call-template>
    </xsl:if>
    <xsl:call-template name="isValidCurrency">
      <xsl:with-param name="elementName">varyingNotionalCurrency</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:choose>
          <xsl:when test="$productType='Cross Currency IRS'">
            <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[@id='floatingLeg']/fpml:calculationPeriodAmount/fpml:calculation/fpml:fxLinkedNotionalSchedule/fpml:varyingNotionalCurrency"/>
          </xsl:when>
          <xsl:when test="$productType='Cross Currency Basis Swap'">
            <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[@id='floatingLeg2']/fpml:calculationPeriodAmount/fpml:calculation/fpml:fxLinkedNotionalSchedule/fpml:varyingNotionalCurrency"/>
          </xsl:when>
        </xsl:choose>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <xsl:apply-templates select="fpml:varyingNotionalFixingDates">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:fxSpotRateSource">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:varyingNotionalInterimExchangePaymentDates">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:varyingNotionalFixingDates">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test that periodMultiplier is a valid number and in the range -99 to 0-->
    <xsl:variable name="periodMultiplier">
      <xsl:value-of select="fpml:periodMultiplier"/>
    </xsl:variable>
    <xsl:call-template name="isValidIntegerNumber">
      <xsl:with-param name="elementName">periodMultiplier</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="$periodMultiplier"/>
      </xsl:with-param>
      <xsl:with-param name="minIncl">-99</xsl:with-param>
      <xsl:with-param name="maxIncl">0</xsl:with-param>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that period is equal to 'D'-->
    <xsl:variable name="period">
      <xsl:value-of select="fpml:period"/>
    </xsl:variable>
    <xsl:if test="$period!='D'">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** period must be equal to 'D'. Value = '<xsl:value-of select="$period"/>'</text>
      </error>
    </xsl:if>
    <!--Test that businessDayConvention is equal to 'NONE' if period is equal to 'D' and periodMultiplier is not equal to '0' and dayType is equal to 'Business'-->
    <xsl:variable name="dayType">
      <xsl:value-of select="fpml:dayType"/>
    </xsl:variable>
    <xsl:if test="$dayType!='Business'">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** dayType must equal 'Business'. Value = '<xsl:value-of select="fpml:dayType"/>'.</text>
      </error>
    </xsl:if>
    <xsl:if test="fpml:businessDayConvention!='NONE'">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** businessDayConvention must equal 'NONE''. Value = '<xsl:value-of select="fpml:businessDayConvention"/>'.</text>
      </error>
    </xsl:if>
    <!--Test that businessCenters are present if dayType is equal to 'Business'-->
    <xsl:if test="$dayType='Business'">
      <xsl:if test="not(fpml:businessCenters)">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Missing businessCenters. Needed when dayType is equal to 'Business'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <xsl:apply-templates select="fpml:businessCenters">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <!--Test that dateRelativeTo/@href value is equal to ../adjustedEffectiveDate/@id value-->
    <xsl:variable name="href">
      <xsl:value-of select="fpml:dateRelativeTo/@href"/>
    </xsl:variable>
    <xsl:variable name="id">
      <xsl:value-of select="../../../../fpml:resetDates/@id"/>
    </xsl:variable>
    <xsl:if test="$href!=$id">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Missing or invalid dateRelativeTo/@href value. Value is not equal to ../resetDates/@id. Value of href = '<xsl:value-of select="$href"/>' and id = '<xsl:value-of select="$id"/>'.</text>
      </error>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:fxSpotRateSource">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <xsl:if test="not(fpml:primaryRateSource/fpml:rateSource) or string-length(fpml:primaryRateSource/fpml:rateSource) = 0">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** primaryRateSource/rateSource must be present if product type is 'Cross Currency Basis Swap' or 'Cross Currency IRS' and it is a Mark-To-Market Swap.</text>
      </error>
    </xsl:if>
    <xsl:if test="not(fpml:primaryRateSource/fpml:rateSourcePage) or string-length(fpml:primaryRateSource/fpml:rateSourcePage) = 0">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** primaryRateSource/rateSourcePage must be present if product type is 'Cross Currency Basis Swap' or 'Cross Currency IRS' and it is a Mark-To-Market Swap.</text>
      </error>
    </xsl:if>
    <xsl:apply-templates select="fpml:fixingTime">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:fixingTime">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for empty or invalid hourMinuteTime-->
    <xsl:call-template name="isValidTime">
      <xsl:with-param name="elementName">hourMinuteTime</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:hourMinuteTime"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test for empty or invalid businessCenter-->
    <xsl:call-template name="isValidBusinessCenter">
      <xsl:with-param name="elementName">businessCenter</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:businessCenter"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="assetClass">
        <xsl:value-of select="$assetClass"/>
      </xsl:with-param>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
  </xsl:template>
  <xsl:template match="fpml:varyingNotionalInterimExchangePaymentDates">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test that for a Mark-To-Market 'Cross Currency Basis Swap' or 'Cross Currency IRS', the varyingNotionalInterimExchangePaymentDates/periodMultiplier is equal to 0-->
    <xsl:if test="not(fpml:periodMultiplier='0')">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** varyingNotionalInterimExchangePaymentDates/periodMultiplier must be 0 if product type is 'Cross Currency Basis Swap'  or 'Cross Currency IRS'and it is a Mark-To-Market Swap.</text>
      </error>
    </xsl:if>
    <!--Test that for a Mark-To-Market 'Cross Currency Basis Swap' or 'Cross Currency IRS', the varyingNotionalInterim/period is equal to D-->
    <xsl:if test="not(fpml:period='D')">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** varyingNotionalInterimExchangePaymentDates/period must be D if product type is 'Cross Currency Basis Swap' or 'Cross Currency IRS'and it is a Mark-To-Market Swap.</text>
      </error>
    </xsl:if>
    <!--Test that for a Mark-To-Market 'Cross Currency Basis Swap' or 'Cross Currency IRS', the varyingNotionalInterimExchangePaymentDates/businessDayConvention is equal to NONE-->
    <xsl:if test="not(fpml:businessDayConvention='NONE')">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** varyingNotionalInterimExchangePaymentDates/businessDayConvention must be NONE if product type is 'Cross Currency Basis Swap' or 'Cross Currency IRS'and it is a Mark-To-Market Swap.</text>
      </error>
    </xsl:if>
    <!--Test that varyingNotionalInterimExchangePaymentDates/dateRelativeTo/@href value is equal to ../../../../adjustedEffectiveDate/@id value-->
    <xsl:variable name="href">
      <xsl:value-of select="fpml:dateRelativeTo/@href"/>
    </xsl:variable>
    <xsl:variable name="id">
      <xsl:value-of select="../../../../fpml:paymentDates/@id"/>
    </xsl:variable>
    <xsl:if test="$href!=$id">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Missing or invalid dateRelativeTo/@href value. Value is not equal to ../../../../paymentDates/@id. Value of href = '<xsl:value-of select="$href"/>' and id = '<xsl:value-of select="$id"/>'.</text>
      </error>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:notionalSchedule">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <xsl:apply-templates select="fpml:notionalStepSchedule">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:settlementProvision">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test that settlementProvision is only present for product type is IRS or OIS -->
    <xsl:if test="fpml:settlementProvision">
      <xsl:if test="not($productType='SingleCurrencyInterestRateSwap' or $productType='OIS')">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** settlementProvision should only be present if product type is 'SingleCurrencyInterestRateSwap' or 'OIS'. Value = '<xsl:value-of select="$productType"/>' .</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that the settlementCurrency is equal to USD -->
    <xsl:variable name="fpml:settlementCurrency">
      <xsl:value-of select="fpml:settlementCurrency"/>
    </xsl:variable>
    <xsl:if test="not(fpml:settlementCurrency = 'USD')">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** settlementCurrency must be equal to 'USD'. Value = '<xsl:value-of select="settlementCurrency"/>'.</text>
      </error>
    </xsl:if>
    <xsl:apply-templates select="fpml:nonDeliverableSettlement">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:nonDeliverableSettlement">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test that referenceCurrency is present and it is a valid non-deliverable currency-->
    <xsl:call-template name="isValidNonDeliverableCurrency">
      <xsl:with-param name="elementName">fpml:referenceCurrency</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:referenceCurrency"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that referenceCurrency is equal to trade currency -->
    <xsl:if test="not($productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS')">
      <xsl:if test="$tradeCurrency != fpml:referenceCurrency">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** referenceCurrency value of '<xsl:value-of select="fpml:referenceCurrency"/>' must equal Trade Currency of '<xsl:value-of select="$tradeCurrency"/>'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <xsl:apply-templates select="fpml:fxFixingDate">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:fxFixingDate ">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test that periodMultiplier is a valid number and in the range -99 to 0-->
    <xsl:variable name="periodMultiplier">
      <xsl:value-of select="fpml:periodMultiplier"/>
    </xsl:variable>
    <xsl:call-template name="isValidIntegerNumber">
      <xsl:with-param name="elementName">periodMultiplier</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="$periodMultiplier"/>
      </xsl:with-param>
      <xsl:with-param name="minIncl">-99</xsl:with-param>
      <xsl:with-param name="maxIncl">0</xsl:with-param>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that period is equal to 'D'-->
    <xsl:variable name="period">
      <xsl:value-of select="fpml:period"/>
    </xsl:variable>
    <xsl:if test="$period!='D'">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** period must be equal to 'D'. Value = '<xsl:value-of select="$period"/>'</text>
      </error>
    </xsl:if>
    <!--Test that dayType is not present if periodMultiplier is equal to '0' and period is equal to 'D'-->
    <!--Test that businessDayConvention is equal to 'NONE' if periodMultiplier is equal to '0' and period is equal to 'D'-->
    <xsl:if test="$periodMultiplier='0' and $period='D'">
      <xsl:if test="fpml:dayType">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** dayType should not be present if periodMultiplier is '0' and period is 'D'.</text>
        </error>
      </xsl:if>
      <xsl:if test="not(fpml:businessDayConvention='NONE')">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** businessDayConvention must equal 'NONE' if periodMultiplier is '0' and period is 'D'. Value = '<xsl:value-of select="fpml:businessDayConvention"/>'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that businessDayConvention is equal to 'NONE' if period is equal to 'D' and periodMultiplier is not equal to '0' and dayType is equal to 'Business'-->
    <xsl:variable name="dayType">
      <xsl:value-of select="fpml:dayType"/>
    </xsl:variable>
    <xsl:if test="$periodMultiplier!='0' and $period='D' and $dayType='Business'">
      <xsl:if test="not(fpml:businessDayConvention='NONE')">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** businessDayConvention must equal 'NONE' if period is equal to 'D' and periodMultiplier is not equal to '0' and dayType is equal to 'Business'. Value = '<xsl:value-of select="fpml:businessDayConvention"/>'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test for empty or invalid dayType-->
    <xsl:if test="not($periodMultiplier='0' and $period='D')">
      <xsl:call-template name="isValidDayType">
        <xsl:with-param name="elementName">dayType</xsl:with-param>
        <xsl:with-param name="elementValue">
          <xsl:value-of select="$dayType"/>
        </xsl:with-param>
        <xsl:with-param name="testNumber"/>
        <xsl:with-param name="context">
          <xsl:value-of select="$newContext"/>
        </xsl:with-param>
      </xsl:call-template>
    </xsl:if>
    <!--Test for empty or invalid businessDayConvention-->
    <xsl:variable name="businessDayConvention">
      <xsl:value-of select="fpml:businessDayConvention"/>
    </xsl:variable>
    <xsl:call-template name="isValidBusinessDayConvention">
      <xsl:with-param name="elementName">businessDayConvention</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="$businessDayConvention"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that businessCentersReference is not present-->
    <xsl:if test="fpml:businessCentersReference">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Unexpected element businessCentersReference encountered.</text>
      </error>
    </xsl:if>
    <!--Test that businessCenters are present if businessDayConvention is not equal to 'NONE'-->
    <xsl:if test="$businessDayConvention!='NONE'">
      <xsl:if test="not(fpml:businessCenters)">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Missing businessCenters. Needed when businessDayConvention not equal to 'NONE'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that businessCenters are present if dayType is equal to 'Business'-->
    <xsl:if test="$dayType='Business'">
      <xsl:if test="not(fpml:businessCenters)">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Missing businessCenters. Needed when dayType is equal to 'Business'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <xsl:apply-templates select="fpml:businessCenters">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:if test="count(.//fpml:paymentDatesReference[@href])  != 2">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Unexpected number of paymentDatesReference elements encountered. 2 expected.</text>
      </error>
    </xsl:if>
    <xsl:variable name="href1">
      <xsl:value-of select="fpml:dateRelativeToPaymentDates/fpml:paymentDatesReference[position()=1]/@href"/>
    </xsl:variable>
    <xsl:variable name="href2">
      <xsl:value-of select="fpml:dateRelativeToPaymentDates/fpml:paymentDatesReference[position()=2]/@href"/>
    </xsl:variable>
    <xsl:choose>
      <xsl:when test="($tradeCurrency = 'BRL')">
        <!-- BRL non Deliverable -->
        <xsl:variable name="fixedId">
          <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:calculationPeriodDates/fpml:terminationDate/@id"/>
        </xsl:variable>
        <xsl:variable name="floatingId">
          <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:terminationDate/@id"/>
        </xsl:variable>
        <xsl:if test="($href1!=$fixedId) and ($href1!=$floatingId)">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** Missing or invalid paymentDatesReference/@href value. Value is not equal to ../paymentDates/@id. Value of href = &#xFFFD;<xsl:value-of select="$href1"/>' and id values are &#xFFFD;<xsl:value-of select="$fixedId"/>&#xFFFD; and &#xFFFD;<xsl:value-of select="$floatingId"/>&#xFFFD;.</text>
          </error>
        </xsl:if>
        <xsl:if test="($href2!=$fixedId) and ($href2!=$floatingId)">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** Missing or invalid paymentDatesReference/@href value. Value is not equal to ../paymentDates/@id. Value of href = &#xFFFD;<xsl:value-of select="$href2"/>' and id values are &#xFFFD;<xsl:value-of select="$fixedId"/>&#xFFFD; and &#xFFFD;<xsl:value-of select="$floatingId"/>'.</text>
          </error>
        </xsl:if>
      </xsl:when>
      <xsl:otherwise>
        <!-- non BRL non Deliverable -->
        <xsl:variable name="fixedId">
          <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails//fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$fixedLeg]/fpml:paymentDates/@id"/>
        </xsl:variable>
        <xsl:variable name="floatingId">
          <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails//fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:paymentDates/@id"/>
        </xsl:variable>
        <xsl:if test="($href1!=$fixedId) and ($href1!=$floatingId)">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** Missing or invalid paymentDatesReference/@href value. Value is not equal to ../paymentDates/@id. Value of href = &#xFFFD;<xsl:value-of select="$href1"/>' and id values are &#xFFFD;<xsl:value-of select="$fixedId"/>&#xFFFD; and &#xFFFD;<xsl:value-of select="$floatingId"/>&#xFFFD;.</text>
          </error>
        </xsl:if>
        <xsl:if test="($href2!=$fixedId) and ($href2!=$floatingId)">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** Missing or invalid paymentDatesReference/@href value. Value is not equal to ../paymentDates/@id. Value of href = &#xFFFD;<xsl:value-of select="$href2"/>' and id values are &#xFFFD;<xsl:value-of select="$fixedId"/>&#xFFFD; and &#xFFFD;<xsl:value-of select="$floatingId"/>'.</text>
          </error>
        </xsl:if>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:template>
  <xsl:template match="fpml:notionalStepSchedule">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test that initialValue is a valid number and in the range 0.01 to 3999999999999.99-->
    <xsl:variable name="initialValue">
      <xsl:value-of select="fpml:initialValue"/>
    </xsl:variable>
    <xsl:call-template name="isValidNumber">
      <xsl:with-param name="elementName">initialValue</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="$initialValue"/>
      </xsl:with-param>
      <xsl:with-param name="minIncl">0.01</xsl:with-param>
      <xsl:with-param name="maxIncl">3999999999999.99</xsl:with-param>
      <xsl:with-param name="maxDecs">2</xsl:with-param>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test for empty or invalid currency-->
    <xsl:call-template name="isValidCurrency">
      <xsl:with-param name="elementName">currency</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:currency"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
  </xsl:template>
  <xsl:template match="fpml:inflationRateCalculation">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--Test that initialIndexLevel is a valid number and in the range 0.00000 to 1000.000000-->
    <xsl:if test="fpml:fixedRateSchedule">
      <xsl:variable name="initialIndexLevel">
        <xsl:value-of select="fpml:initialIndexLevel"/>
      </xsl:variable>
      <xsl:call-template name="isValidNumber">
        <xsl:with-param name="elementName">initialIndexLevel</xsl:with-param>
        <xsl:with-param name="elementValue">
          <xsl:value-of select="$initialIndexLevel"/>
        </xsl:with-param>
        <xsl:with-param name="minIncl">0.000000</xsl:with-param>
        <xsl:with-param name="maxIncl">1000.000000</xsl:with-param>
        <xsl:with-param name="maxDecs">6</xsl:with-param>
        <xsl:with-param name="context">
          <xsl:value-of select="$newContext"/>
        </xsl:with-param>
      </xsl:call-template>
    </xsl:if>
    <!--Test that inflationLag is equal to 0M, 1M, 2M, 3M, 4M, 5M, 6M, 7M, 8M, 9M, 10M, 11M, 12M, 13M, 14M, 15M, 16M, 17M, 18M, 19M, 20M, 21M, 22M, 23M or 24M -->
    <xsl:variable name="inflationLag">
      <xsl:value-of select="fpml:inflationLag/fpml:periodMultiplier"/>
      <xsl:value-of select="fpml:inflationLag/fpml:period"/>
    </xsl:variable>
    <xsl:choose>
      <xsl:when test="$inflationLag='0M'"/>
      <xsl:when test="$inflationLag='1M'"/>
      <xsl:when test="$inflationLag='2M'"/>
      <xsl:when test="$inflationLag='3M'"/>
      <xsl:when test="$inflationLag='4M'"/>
      <xsl:when test="$inflationLag='5M'"/>
      <xsl:when test="$inflationLag='6M'"/>
      <xsl:when test="$inflationLag='7M'"/>
      <xsl:when test="$inflationLag='8M'"/>
      <xsl:when test="$inflationLag='9M'"/>
      <xsl:when test="$inflationLag='10M'"/>
      <xsl:when test="$inflationLag='11M'"/>
      <xsl:when test="$inflationLag='12M'"/>
      <xsl:when test="$inflationLag='13M'"/>
      <xsl:when test="$inflationLag='14M'"/>
      <xsl:when test="$inflationLag='15M'"/>
      <xsl:when test="$inflationLag='16M'"/>
      <xsl:when test="$inflationLag='17M'"/>
      <xsl:when test="$inflationLag='18M'"/>
      <xsl:when test="$inflationLag='19M'"/>
      <xsl:when test="$inflationLag='20M'"/>
      <xsl:when test="$inflationLag='21M'"/>
      <xsl:when test="$inflationLag='22M'"/>
      <xsl:when test="$inflationLag='23M'"/>
      <xsl:when test="$inflationLag='24M'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** inflationLag must be equal to 0M, 1M, 2M, 3M, 4M, 5M, 6M, 7M, 8M, 9M, 10M, 11M, 12M, 13M, 14M, 15M, 16M, 17M, 18M, 19M, 20M, 21M, 22M, 23M or 24M. Value = '<xsl:value-of select="$inflationLag"/>'.</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
    <!--Test that interpolationMethod is equal to Linear or None -->
    <xsl:variable name="interpolationMethod">
      <xsl:value-of select="fpml:interpolationMethod"/>
    </xsl:variable>
    <xsl:choose>
      <xsl:when test="$interpolationMethod='Linear'"/>
      <xsl:when test="$interpolationMethod='None'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** interpolationMethod must be equal to 'Linear' or 'None'. Value = '<xsl:value-of select="$interpolationMethod"/>'.</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:template>
  <xsl:template match="fpml:fixedRateSchedule">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test that initialValue is a valid number and in the range -9.99999999 to 9.99999999-->
    <xsl:variable name="initialValue">
      <xsl:value-of select="fpml:initialValue"/>
    </xsl:variable>
    <xsl:call-template name="isValidNumber">
      <xsl:with-param name="elementName">initialValue</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="$initialValue"/>
      </xsl:with-param>
      <xsl:with-param name="minIncl">-9.99999999</xsl:with-param>
      <xsl:with-param name="maxIncl">9.99999999</xsl:with-param>
      <xsl:with-param name="maxDecs">8</xsl:with-param>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
  </xsl:template>
  <xsl:template match="fpml:floatingRateCalculation">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for empty or missing floatingRateIndex-->
    <xsl:variable name="floatingRateIndex">
      <xsl:value-of select="fpml:floatingRateIndex"/>
    </xsl:variable>
    <xsl:if test="$floatingRateIndex=''">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Empty or missing floatingRateIndex.</text>
      </error>
    </xsl:if>
    <!--Test that floatingRateIndex is valid for trade currency-->
    <xsl:if test="$tradeCurrency != 'PLN' and not($productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS') ">
      <xsl:variable name="floatingRateIndexCurrency">
        <xsl:value-of select="substring($floatingRateIndex,1,3)"/>
      </xsl:variable>
      <xsl:if test="$tradeCurrency != $floatingRateIndexCurrency">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** floatingRateIndex value of '<xsl:value-of select="$floatingRateIndex"/>' is not valid for trade currency of '<xsl:value-of select="$tradeCurrency"/>'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that initialRate is not present if product type is 'OIS', 'CapFloor' or 'Swaption'-->
    <xsl:if test="$productType='OIS' or $productType='CapFloor' or $productType='Swaption'">
      <xsl:if test="fpml:initialRate">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** initialRate must not be present if product type is 'OIS', 'CapFloor' or 'Swaption'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that initialRate is not present if index is JPY OIS-->
    <xsl:if test="$floatingRateIndex='JPY-TONA-OIS-COMPOUND'">
      <xsl:if test="fpml:initialRate">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** initialRate must not be present if floating rate index is 'JPY-TONA-OIS-COMPOUND'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that initialRate, if present, is a valid number and in the range -9.9999999 to 9.9999999-->
    <xsl:if test="fpml:initialRate">
      <xsl:variable name="initialRate">
        <xsl:value-of select="fpml:initialRate"/>
      </xsl:variable>
      <xsl:call-template name="isValidNumber">
        <xsl:with-param name="elementName">initialRate</xsl:with-param>
        <xsl:with-param name="elementValue">
          <xsl:value-of select="$initialRate"/>
        </xsl:with-param>
        <xsl:with-param name="minIncl">-9.9999999</xsl:with-param>
        <xsl:with-param name="maxIncl">9.9999999</xsl:with-param>
        <xsl:with-param name="maxDecs">7</xsl:with-param>
        <xsl:with-param name="context">
          <xsl:value-of select="$newContext"/>
        </xsl:with-param>
      </xsl:call-template>
    </xsl:if>
    <!--Test that indexTenor is not present if product type is 'OIS'-->
    <xsl:if test="$productType='OIS'">
      <xsl:if test="fpml:indexTenor">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** indexTenor must not be present if product type is 'OIS'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <xsl:apply-templates select="fpml:indexTenor">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <!--Test that spreadSchedule is not present if product type is 'OIS'-->
    <xsl:if test="$productType='OIS'">
      <xsl:if test="fpml:spreadSchedule">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** spreadSchedule must not be present if product type is 'OIS'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that capRateSchedule or floorRateSchedule are only present if product type is 'CapFloor'-->
    <xsl:if test="$productType!='CapFloor'">
      <xsl:if test="fpml:capRateSchedule">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Unexpected capRateSchedule element encountered in this context. capRateSchedule must only be present if product type is 'CapFloor'.</text>
        </error>
      </xsl:if>
      <xsl:if test="fpml:floorRateSchedule">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Unexpected floorRateSchedule element encountered in this context. floorRateSchedule must only be present if product type is 'CapFloor'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that capRateSchedule or floorRateSchedule are present if product type is 'CapFloor'-->
    <xsl:if test="$productType='CapFloor'">
      <xsl:if test="not(fpml:capRateSchedule or fpml:floorRateSchedule)">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Missing element. capRateSchedule or floorRateSchedule must be present if product type is 'CapFloor'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that, where product type is 'CapFloor', if capRateSchedule and floorRateSchedule are both present that they have the same initialValue-->
    <xsl:if test="$productType='CapFloor'">
      <xsl:if test="fpml:capRateSchedule and fpml:floorRateSchedule">
        <xsl:if test="number(fpml:capRateSchedule/fpml:initialValue) != number(fpml:floorRateSchedule/fpml:initialValue)">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** When both capRateSchedule and floorRateSchedule are present they must contain the same data.</text>
          </error>
        </xsl:if>
      </xsl:if>
    </xsl:if>
    <!--Test for empty or invalid averagingMethod if present for Single Currency Basis Swap product-->
    <xsl:if test="$productType='Single Currency Basis Swap'">
      <xsl:if test="fpml:averagingMethod">
        <xsl:call-template name="isValidAveragingMethod">
          <xsl:with-param name="elementName">averagingMethod</xsl:with-param>
          <xsl:with-param name="elementValue">
            <xsl:value-of select="fpml:averagingMethod"/>
          </xsl:with-param>
          <xsl:with-param name="testNumber"/>
          <xsl:with-param name="context">
            <xsl:value-of select="$newContext"/>
          </xsl:with-param>
        </xsl:call-template>
      </xsl:if>
      <!--Test that averagingMethod is present on floating stream if averaging is implied by different calculation and reset frequencies-->
      <!--Test that averagingMethod not present on floating stream if averaging is not implied by calculation and reset frequencies-->
      <xsl:if test="$productType='Single Currency Basis Swap'">
        <xsl:variable name="resetFreq">
          <xsl:value-of select="../../../fpml:resetDates/fpml:resetFrequency/fpml:periodMultiplier"/>
          <xsl:value-of select="../../../fpml:resetDates/fpml:resetFrequency/fpml:period"/>
        </xsl:variable>
        <xsl:variable name="calcFreq">
          <xsl:value-of select="../../../fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:periodMultiplier"/>
          <xsl:value-of select="../../../fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:period"/>
        </xsl:variable>
        <xsl:if test="not($resetFreq = $calcFreq)">
          <xsl:if test="not(fpml:averagingMethod)">
            <error>
              <context>
                <xsl:value-of select="$newContext"/>
              </context>
              <text>*** Missing element. averagingMethod must be present when averaging is implied by different calculation and reset frequencies.</text>
            </error>
          </xsl:if>
        </xsl:if>
        <xsl:if test="$resetFreq = $calcFreq">
          <xsl:if test="fpml:averagingMethod">
            <error>
              <context>
                <xsl:value-of select="$newContext"/>
              </context>
              <text>*** averagingMethod must not be present when averaging is not implied by calculation and reset frequencies.</text>
            </error>
          </xsl:if>
        </xsl:if>
      </xsl:if>
    </xsl:if>
    <xsl:apply-templates select="fpml:capRateSchedule">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:floorRateSchedule">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:spreadSchedule">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:indexTenor">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for empty or invalid period-->
    <xsl:call-template name="isValidPeriod">
      <xsl:with-param name="elementName">period</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:period"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that indexTenor is equal to 28D, 1M, 3M, 6M or 1Y if product type is 'SingleCurrencyInterestRateSwap' or 'Swaption' and parent element is not floatingRate-->
    <xsl:if test="($productType='SingleCurrencyInterestRateSwap' or $productType='Swaption') and not(parent::fpml:floatingRate)">
      <xsl:variable name="indexTenor">
        <xsl:value-of select="fpml:periodMultiplier"/>
        <xsl:value-of select="fpml:period"/>
      </xsl:variable>
      <xsl:choose>
        <xsl:when test="$indexTenor='1W' and $tradeCurrency='CNY'"/>
        <xsl:when test="$indexTenor='28D'"/>
        <xsl:when test="$indexTenor='1M'"/>
        <xsl:when test="$indexTenor='3M'"/>
        <xsl:when test="$indexTenor='6M'"/>
        <xsl:when test="$indexTenor='1Y'"/>
        <xsl:when test="$indexTenor='1T' and $tradeCurrency='CLP'"/>
        <xsl:otherwise>
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** indexTenor must be equal to 28D, 1M, 3M, 6M or 1Y if product type is 'SingleCurrencyInterestRateSwap' or 'Swaption'. Value = '<xsl:value-of select="$indexTenor"/>'.</text>
          </error>
        </xsl:otherwise>
      </xsl:choose>
    </xsl:if>
    <!--Test that where the indexTenor is present, it is equal to 1W, 2W, 1M, 2M, 3M, 4M, 5M, 6M, 7M, 8M, 9M, 10, 11M, 12M  if product type is 'Single Currency Basis Swap'-->
    <xsl:if test="$productType='Single Currency Basis Swap' and not(parent::fpml:floatingRate)">
      <xsl:variable name="indexTenor">
        <xsl:value-of select="fpml:periodMultiplier"/>
        <xsl:value-of select="fpml:period"/>
      </xsl:variable>
      <xsl:choose>
        <xsl:when test="$indexTenor='1W'"/>
        <xsl:when test="$indexTenor='2W'"/>
        <xsl:when test="$indexTenor='1M'"/>
        <xsl:when test="$indexTenor='2M'"/>
        <xsl:when test="$indexTenor='3M'"/>
        <xsl:when test="$indexTenor='4M'"/>
        <xsl:when test="$indexTenor='5M'"/>
        <xsl:when test="$indexTenor='6M'"/>
        <xsl:when test="$indexTenor='7M'"/>
        <xsl:when test="$indexTenor='8M'"/>
        <xsl:when test="$indexTenor='9M'"/>
        <xsl:when test="$indexTenor='10M'"/>
        <xsl:when test="$indexTenor='11M'"/>
        <xsl:when test="$indexTenor='12M'"/>
        <xsl:otherwise>
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** indexTenor must be equal to 1W, 2W, 1M, 2M, 3M, 4M, 5M, 6M, 7M, 8M, 9M, 10, 11M, 12M if product type is 'Basis Swap'. Value = '<xsl:value-of select="$indexTenor"/>'.</text>
          </error>
        </xsl:otherwise>
      </xsl:choose>
    </xsl:if>
    <!--Test that where the indexTenor is present, it is equal to 28D, 1W, 2W, 1M, 2M, 3M, 4M, 5M, 6M, 7M, 8M, 9M, 10, 11M, 12M  if product type is 'Cross Currency Basis Swap'-->
    <xsl:if test="($productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS') and not(parent::fpml:floatingRate)">
      <xsl:variable name="indexTenor">
        <xsl:value-of select="fpml:periodMultiplier"/>
        <xsl:value-of select="fpml:period"/>
      </xsl:variable>
      <xsl:choose>
        <xsl:when test="$indexTenor='28D'"/>
        <xsl:when test="$indexTenor='1W'"/>
        <xsl:when test="$indexTenor='2W'"/>
        <xsl:when test="$indexTenor='1M'"/>
        <xsl:when test="$indexTenor='2M'"/>
        <xsl:when test="$indexTenor='3M'"/>
        <xsl:when test="$indexTenor='4M'"/>
        <xsl:when test="$indexTenor='5M'"/>
        <xsl:when test="$indexTenor='6M'"/>
        <xsl:when test="$indexTenor='7M'"/>
        <xsl:when test="$indexTenor='8M'"/>
        <xsl:when test="$indexTenor='9M'"/>
        <xsl:when test="$indexTenor='10M'"/>
        <xsl:when test="$indexTenor='11M'"/>
        <xsl:when test="$indexTenor='12M'"/>
        <xsl:otherwise>
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** indexTenor must be equal to 28D, 1W, 2W, 1M, 2M, 3M, 4M, 5M, 6M, 7M, 8M, 9M, 10, 11M, 12M if product type is 'Cross Currency products'. Value = '<xsl:value-of select="$indexTenor"/>'.</text>
          </error>
        </xsl:otherwise>
      </xsl:choose>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:capRateSchedule">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test that initialValue is a valid number and in the range 0 to 9.99999999-->
    <xsl:call-template name="isValidNumber">
      <xsl:with-param name="elementName">initialValue</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:initialValue"/>
      </xsl:with-param>
      <xsl:with-param name="minIncl">-9.99999999</xsl:with-param>
      <xsl:with-param name="maxIncl">9.99999999</xsl:with-param>
      <xsl:with-param name="maxDecs">8</xsl:with-param>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that buyer element value is present and equal to 'Receiver'-->
    <xsl:variable name="buyer">
      <xsl:value-of select="fpml:buyer"/>
    </xsl:variable>
    <xsl:if test="$buyer!='Receiver'">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** buyer must be present and equal to 'Receiver'. Value = '<xsl:value-of select="$buyer"/>'.</text>
      </error>
    </xsl:if>
    <!--Test that seller element value is present and equal to 'Payer'-->
    <xsl:variable name="seller">
      <xsl:value-of select="fpml:seller"/>
    </xsl:variable>
    <xsl:if test="$seller!='Payer'">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** seller must be present and equal to 'Payer'. Value = '<xsl:value-of select="$seller"/>'.</text>
      </error>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:floorRateSchedule">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test that initialValue is a valid number and in the range 0 to 9.99999999-->
    <xsl:call-template name="isValidNumber">
      <xsl:with-param name="elementName">initialValue</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:initialValue"/>
      </xsl:with-param>
      <xsl:with-param name="minIncl">-9.99999999</xsl:with-param>
      <xsl:with-param name="maxIncl">9.99999999</xsl:with-param>
      <xsl:with-param name="maxDecs">8</xsl:with-param>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that buyer element value is present and equal to 'Receiver'-->
    <xsl:variable name="buyer">
      <xsl:value-of select="fpml:buyer"/>
    </xsl:variable>
    <xsl:if test="$buyer!='Receiver'">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** buyer must be present and equal to 'Receiver'. Value = '<xsl:value-of select="$buyer"/>'.</text>
      </error>
    </xsl:if>
    <!--Test that seller element value is present and equal to 'Payer'-->
    <xsl:variable name="seller">
      <xsl:value-of select="fpml:seller"/>
    </xsl:variable>
    <xsl:if test="$seller!='Payer'">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** seller must be present and equal to 'Payer'. Value = '<xsl:value-of select="$seller"/>'.</text>
      </error>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:stubCalculationPeriodAmount">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test that calculationPeriodDatesReference/@href value is equal to ../fpml:calculationPeriodDates/@id value-->
    <xsl:variable name="href">
      <xsl:value-of select="fpml:calculationPeriodDatesReference/@href"/>
    </xsl:variable>
    <xsl:variable name="id">
      <xsl:value-of select="../fpml:calculationPeriodDates/@id"/>
    </xsl:variable>
    <xsl:if test="$href!=$id">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Missing or invalid calculationPeriodDatesReference/@href value. Value is not equal to ../calculationPeriodDates/@id. Value of href = '<xsl:value-of select="$href"/>' and id = '<xsl:value-of select="$id"/>'.</text>
      </error>
    </xsl:if>
    <!--Test that initialStub and finalStub are not both present for any product except IRS-->
    <xsl:if test="fpml:initialStub and fpml:finalStub and not($productType='SingleCurrencyInterestRateSwap')">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** initialStub and finalStub must not both be present.</text>
      </error>
    </xsl:if>
    <!--Test that initialStub or finalStub is present-->
    <xsl:if test="not(//fpml:initialStub or fpml:finalStub)">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** initialStub or finalStub must be present.</text>
      </error>
    </xsl:if>
    <xsl:apply-templates select="fpml:initialStub">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:finalStub">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <!-- MWDEV-35433 - For AUD products, when 'AUD-RBA Cash Rate' is selected as stub index, linear interpolation is required -->
    <xsl:if test="($tradeCurrency = 'AUD' or $tradeCurrency2 = 'AUD') and (fpml:initialStub/fpml:floatingRate[1]/fpml:floatingRateIndex = 'AUD-RBA Cash Rate' or fpml:finalStub/fpml:floatingRate[1]/fpml:floatingRateIndex = 'AUD-RBA Cash Rate' ) ">
      <xsl:if test="(string-length(fpml:initialStub/fpml:floatingRate[2]/fpml:floatingRateIndex) &lt; 3) and (string-length(fpml:finalStub/fpml:floatingRate[2]/fpml:floatingRateIndex) &lt; 3)  ">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text> *** stub floatingRateIndex[1] value of 'AUD-RBA Cash Rate' is not valid without stub floatingRateIndex[2]. Linear interpolation is required.</text>
        </error>
      </xsl:if>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:initialStub">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test that there are zero, one or two floatingRate child elements-->
    <xsl:if test="count(fpml:floatingRate) &gt; 2">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Unexpected number of floatingRate child elements encountered. 0, 1 or 2 expected. <xsl:value-of select="count(fpml:floatingRate)"/> found.</text>
      </error>
    </xsl:if>
    <xsl:apply-templates select="fpml:floatingRate">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <!--Test that stubRate, if present, is a valid number and in the range -9.9999999 to 9.9999999-->
    <xsl:if test="fpml:stubRate">
      <xsl:call-template name="isValidNumber">
        <xsl:with-param name="elementName">stubRate</xsl:with-param>
        <xsl:with-param name="elementValue">
          <xsl:value-of select="fpml:stubRate"/>
        </xsl:with-param>
        <xsl:with-param name="minIncl">-9.9999999</xsl:with-param>
        <xsl:with-param name="maxIncl">9.9999999</xsl:with-param>
        <xsl:with-param name="maxDecs">7</xsl:with-param>
        <xsl:with-param name="context">
          <xsl:value-of select="$newContext"/>
        </xsl:with-param>
      </xsl:call-template>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:finalStub">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test that there are one or two floatingRate child elements-->
    <xsl:if test="not(count(fpml:floatingRate)=1 or count(fpml:floatingRate)=2)">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Unexpected number of floatingRate child elements encountered. 1 or 2 expected. <xsl:value-of select="count(fpml:floatingRate)"/> found.</text>
      </error>
    </xsl:if>
    <xsl:apply-templates select="fpml:floatingRate">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <!--Test that stubRate is not present-->
    <xsl:if test="fpml:stubRate">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** stubRate must not be present in this context.</text>
      </error>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:floatingRate">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>]</xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for empty or missing floatingRateIndex-->
    <xsl:variable name="floatingRateIndex">
      <xsl:value-of select="fpml:floatingRateIndex"/>
    </xsl:variable>
    <xsl:if test="$floatingRateIndex=''">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Empty or missing floatingRateIndex.</text>
      </error>
    </xsl:if>
    <!--Test that if floatingRate is contained within stubCalculationPeriodAmount that floatingRate/floatingRateIndex is equal to the stream calculationPeriodAmount/fpml:calculation/floatingRateCalculation/floatingRateIndex-->
    <xsl:if test="../../../fpml:stubCalculationPeriodAmount">
      <xsl:variable name="floatingRateIndex2">
        <xsl:value-of select="../../../fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:floatingRateIndex"/>
      </xsl:variable>
      <xsl:if test="$floatingRateIndex != $floatingRateIndex2">
        <xsl:variable name="interpTenor">
          <xsl:value-of select="fpml:indexTenor/fpml:periodMultiplier"/>
          <xsl:value-of select="fpml:indexTenor/fpml:period"/>
        </xsl:variable>
        <xsl:if test="$interpTenor != '1D' or position() != '1'">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** floatingRateIndex (<xsl:value-of select="$floatingRateIndex"/>) must equal ../../../calculationPeriodAmount/calculation/floatingRateCalculation/floatingRateIndex (<xsl:value-of select="$floatingRateIndex2"/>)</text>
          </error>
        </xsl:if>
      </xsl:if>
    </xsl:if>
    <!--Test that floatingRateIndex is valid for trade currency-->
    <xsl:if test="($tradeCurrency != 'PLN') and not($productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS')">
      <xsl:variable name="floatingRateIndexCurrency">
        <xsl:value-of select="substring($floatingRateIndex,1,3)"/>
      </xsl:variable>
      <xsl:if test="$tradeCurrency != $floatingRateIndexCurrency">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** floatingRateIndex value of '<xsl:value-of select="$floatingRateIndex"/>' is not valid for trade currency of '<xsl:value-of select="$tradeCurrency"/>'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <xsl:apply-templates select="fpml:indexTenor">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <!--Test that spreadSchedule is not present-->
    <xsl:if test="fpml:spreadSchedule">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** spreadSchedule must not be present in this context.</text>
      </error>
    </xsl:if>
  </xsl:template>
  <xsl:template mode="FRA" match="fpml:indexTenor">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>]</xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for empty or invalid period-->
    <xsl:call-template name="isValidPeriod">
      <xsl:with-param name="elementName">period</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:period"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that indexTenor is equal to 1W, 2W, 3W, 1M, 2M, 3M, 4M, 5M, 6M, 7M, 8M, 9M, 10M, 11M or 12M if product type is 'FRA'-->
    <xsl:variable name="indexTenor">
      <xsl:value-of select="fpml:periodMultiplier"/>
      <xsl:value-of select="fpml:period"/>
    </xsl:variable>
    <xsl:choose>
      <xsl:when test="$indexTenor='1W'"/>
      <xsl:when test="$indexTenor='2W'"/>
      <xsl:when test="$indexTenor='3W'"/>
      <xsl:when test="$indexTenor='1M'"/>
      <xsl:when test="$indexTenor='2M'"/>
      <xsl:when test="$indexTenor='3M'"/>
      <xsl:when test="$indexTenor='4M'"/>
      <xsl:when test="$indexTenor='5M'"/>
      <xsl:when test="$indexTenor='6M'"/>
      <xsl:when test="$indexTenor='7M'"/>
      <xsl:when test="$indexTenor='8M'"/>
      <xsl:when test="$indexTenor='9M'"/>
      <xsl:when test="$indexTenor='10M'"/>
      <xsl:when test="$indexTenor='11M'"/>
      <xsl:when test="$indexTenor='12M'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** indexTenor must be equal to 1W, 2W, 3W, 1M, 2M, 3M, 4M, 5M, 6M, 7M, 8M, 9M, 10M, 11M or 12M if product type is 'FRA'. Value = '<xsl:value-of select="$indexTenor"/>'.</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:template>
  <xsl:template match="fpml:spreadSchedule">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test that initialValue is a valid number and in the range -0.0999999 to 0.0999999-->
    <xsl:variable name="initialValue">
      <xsl:value-of select="fpml:initialValue"/>
    </xsl:variable>
    <xsl:call-template name="isValidNumber">
      <xsl:with-param name="elementName">initialValue</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="$initialValue"/>
      </xsl:with-param>
      <xsl:with-param name="minIncl">-0.09999999</xsl:with-param>
      <xsl:with-param name="maxIncl">0.09999999</xsl:with-param>
      <xsl:with-param name="maxDecs">8</xsl:with-param>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
  </xsl:template>
  <xsl:template match="fpml:otherPartyPayment">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>]</xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for payerPartyReference/@href value of 'partyA' or 'partyB'-->
    <xsl:variable name="href1">
      <xsl:value-of select="fpml:payerPartyReference/@href"/>
    </xsl:variable>
    <xsl:choose>
      <xsl:when test="$href1='partyA'"/>
      <xsl:when test="$href1='partyB'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Missing or invalid payerPartyReference/@href value. Value = '<xsl:value-of select="$href1"/>'.</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
    <!--Test that receiverPartyReference/@href value is not equal to 'partyA' or 'partyB'-->
    <xsl:variable name="href2">
      <xsl:value-of select="fpml:receiverPartyReference/@href"/>
    </xsl:variable>
    <xsl:if test="$href2='partyA' or $href2='partyB'">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Missing or invalid receiverPartyReference/@href value. Value = '<xsl:value-of select="$href2"/>'.</text>
      </error>
    </xsl:if>
    <!--Test that payerPartyReference and receiverPartyReference are not the same-->
    <xsl:if test="$href1=$href2">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** payerPartyReference/@href and receiverPartyReference/@href values must not be the same.</text>
      </error>
    </xsl:if>
    <!--Test that receiverPartyReference/@href value has a corresponding party/@id value-->
    <xsl:if test="not(/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:FpML/fpml:party[@id=$href2])">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** The receiverPartyReference/@href value does not match an id value for any party. Value = '<xsl:value-of select="$href2"/>'.</text>
      </error>
    </xsl:if>
    <!--Test that payment/amount is a valid number and in the range 0.00 to 999999999999.99-->
    <xsl:variable name="amount">
      <xsl:value-of select="fpml:paymentAmount/fpml:amount"/>
    </xsl:variable>
    <xsl:call-template name="isValidNumber">
      <xsl:with-param name="elementName">paymentAmount/amount</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="$amount"/>
      </xsl:with-param>
      <xsl:with-param name="minIncl">0.00</xsl:with-param>
      <xsl:with-param name="maxIncl">999999999999.99</xsl:with-param>
      <xsl:with-param name="maxDecs">2</xsl:with-param>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that paymentDate element is not present-->
    <xsl:if test="fpml:paymentDate">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Unexpected paymentDate element encountered in this context. Not expected for brokerage payment.</text>
      </error>
    </xsl:if>
    <!--Test that paymentType element is not present-->
    <xsl:if test="fpml:paymentType">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Unexpected paymentType element encountered in this context. Not expected for brokerage payment.</text>
      </error>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:calculationAgent">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!-- Test that if trade/calculationAgent that currency = BRL and productType is "IRS" -->
    <xsl:if test="parent::fpml:trade and not($productType='SingleCurrencyInterestRateSwap' and $tradeCurrency='BRL')">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Unexpected trade/calculationAgent element encountered.</text>
      </error>
    </xsl:if>
    <!--Test that there are zero, one or two calculationAgentPartyReference child elements-->
    <xsl:if test="count(fpml:calculationAgentPartyReference) &gt; 2">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Unexpected number of calculationAgentPartyReference child elements encountered. 0 to 2 expected.</text>
      </error>
    </xsl:if>
    <xsl:apply-templates select="fpml:calculationAgentPartyReference">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <!--Test for empty or invalid calculationAgentParty if present-->
    <xsl:if test="fpml:calculationAgentParty">
      <xsl:call-template name="isValidCalculationAgentParty">
        <xsl:with-param name="elementName">calculationAgentParty</xsl:with-param>
        <xsl:with-param name="elementValue">
          <xsl:value-of select="fpml:calculationAgentParty"/>
        </xsl:with-param>
        <xsl:with-param name="testNumber"/>
        <xsl:with-param name="context">
          <xsl:value-of select="$newContext"/>
        </xsl:with-param>
      </xsl:call-template>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:calculationAgentPartyReference">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>]</xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <xsl:variable name="href">
      <xsl:value-of select="@href"/>
    </xsl:variable>
    <!--Test that calculationAgentPartyReference/@href references a //fpml:FpML/fpml:party/@id-->
    <xsl:if test="not(//fpml:FpML/fpml:party[@id=$href])">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** calculationAgentPartyReference/@href does not reference a valid /FpML/party/@id. Value = '<xsl:value-of select="$href"/>'.</text>
      </error>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:documentation">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <xsl:apply-templates select="fpml:masterAgreement">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <!-- test for invalid contractualDefinitions if present-->
    <xsl:apply-templates select="fpml:contractualDefinitions">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <!--Test that there are zero to two contractualDefinitions elements-->
    <xsl:if test="count(fpml:contractualDefinitions) &gt; 2">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Unexpected number of contractualDefinitions  elements encountered. 0 to 2 expected.</text>
      </error>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:contractualDefinitions">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <xsl:call-template name="isValidContractualDefinitions">
      <xsl:with-param name="elementName">contractualDefinitions</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="."/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
  </xsl:template>
  <xsl:template match="fpml:masterAgreement">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for invalid masterAgreementType-->
    <xsl:call-template name="isValidMasterAgreementType">
      <xsl:with-param name="elementName">masterAgreementType</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:masterAgreementType"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test for missing or invalid masterAgreementType/@masterAgreementTypeScheme attribute value-->
    <xsl:if test="fpml:masterAgreementType/@masterAgreementTypeScheme!='http://www.swapswire.com/spec/2001/master-agreement-type-1-0'">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Missing or invalid masterAgreementType/@masterAgreementTypeScheme attribute. Value = '<xsl:value-of select="fpml:masterAgreementType/@masterAgreementTypeScheme"/>'.</text>
      </error>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:settlementRateSource">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <xsl:apply-templates select="fpml:informationSource">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:if test="fpml:cashSettlementReferenceBanks">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Unexpected cashSettlementReferenceBanks child element encountered. Not supported for Broker submission.</text>
      </error>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:informationSource">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for empty or invalid rateSource-->
    <xsl:call-template name="isValidInformationProvider">
      <xsl:with-param name="elementName">rateSource</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:rateSource"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that rateSourcePage is not empty if present-->
    <xsl:if test="fpml:rateSourcePage">
      <xsl:if test="fpml:rateSourcePage=''">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** rateSourcePage is empty.</text>
        </error>
      </xsl:if>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:cashSettlementReferenceBanks">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test that there are a maximum of 5 referenceBank child elements-->
    <xsl:if test="count(fpml:referenceBank) &gt; 5">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Unexpected number of referenceBank child elements encountered. 1 to 5 expected.</text>
      </error>
    </xsl:if>
    <xsl:apply-templates select="fpml:referenceBank">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:referenceBank">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>]</xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for empty referenceBankId-->
    <xsl:variable name="referenceBankId">
      <xsl:value-of select="fpml:referenceBankId"/>
    </xsl:variable>
    <xsl:if test="$referenceBankId=''">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Empty referenceBankId.</text>
      </error>
    </xsl:if>
    <!--Test for empty referenceBankName if present-->
    <xsl:if test="fpml:referenceBankName">
      <xsl:variable name="referenceBankName">
        <xsl:value-of select="fpml:referenceBankName"/>
      </xsl:variable>
      <xsl:if test="$referenceBankName=''">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Empty referenceBankName.</text>
        </error>
      </xsl:if>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:fra">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test that /SWBML/swbStructuredTradeDetails/swbProductType is equal to 'FRA'-->
    <xsl:if test="not($productType='FRA')">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** /SWBML/swbStructuredTradeDetails/swbProductType must be equal to 'FRA' if fra element is present.</text>
      </error>
    </xsl:if>
    <!--Test for buyerPartyReference/@href value of 'partyA' or 'partyB'-->
    <xsl:variable name="href1">
      <xsl:value-of select="fpml:buyerPartyReference/@href"/>
    </xsl:variable>
    <xsl:choose>
      <xsl:when test="$href1='partyA'"/>
      <xsl:when test="$href1='partyB'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Missing or invalid buyerPartyReference/@href value. Value = '<xsl:value-of select="$href1"/>'.</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
    <!--Test for sellerPartyReference/@href value of 'partyA' or 'partyB'-->
    <xsl:variable name="href2">
      <xsl:value-of select="fpml:sellerPartyReference/@href"/>
    </xsl:variable>
    <xsl:choose>
      <xsl:when test="$href2='partyA'"/>
      <xsl:when test="$href2='partyB'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Missing or invalid sellerPartyReference/@href value. Value = '<xsl:value-of select="$href2"/>'.</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
    <!--Test that buyerPartyReference and sellerPartyReference are not the same-->
    <xsl:if test="$href1=$href2">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** buyerPartyReference/@href and sellerPartyReference/@href values must not be the same.</text>
      </error>
    </xsl:if>
    <!--Test for empty or invalid adjustedEffectiveDate-->
    <xsl:call-template name="isValidDate">
      <xsl:with-param name="elementName">adjustedEffectiveDate</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:adjustedEffectiveDate"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test for empty or invalid adjustedTerminationDate-->
    <xsl:call-template name="isValidDate">
      <xsl:with-param name="elementName">adjustedTerminationDate</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:adjustedTerminationDate"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <xsl:apply-templates select="fpml:paymentDate">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <xsl:apply-templates select="fpml:fixingDateOffset">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <!--Test for empty or invalid dayCountFraction-->
    <xsl:call-template name="isValidDayCountFraction">
      <xsl:with-param name="elementName">dayCountFraction</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:dayCountFraction"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that calculationPeriodNumberOfDays is a valid number and in the range 1 to 99999-->
    <xsl:variable name="calculationPeriodNumberOfDays">
      <xsl:value-of select="fpml:calculationPeriodNumberOfDays"/>
    </xsl:variable>
    <xsl:call-template name="isValidIntegerNumber">
      <xsl:with-param name="elementName">calculationPeriodNumberOfDays</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="$calculationPeriodNumberOfDays"/>
      </xsl:with-param>
      <xsl:with-param name="minIncl">1</xsl:with-param>
      <xsl:with-param name="maxIncl">99999</xsl:with-param>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <xsl:apply-templates select="fpml:notional">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <!--Test that fixedRate is a valid number and in the range -9.99999999 to 9.99999999-->
    <xsl:variable name="fixedRate">
      <xsl:value-of select="fpml:fixedRate"/>
    </xsl:variable>
    <xsl:call-template name="isValidNumber">
      <xsl:with-param name="elementName">fixedRate</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="$fixedRate"/>
      </xsl:with-param>
      <xsl:with-param name="minIncl">-9.99999999</xsl:with-param>
      <xsl:with-param name="maxIncl">9.99999999</xsl:with-param>
      <xsl:with-param name="maxDecs">8</xsl:with-param>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test for empty or missing floatingRateIndex-->
    <xsl:variable name="floatingRateIndex">
      <xsl:value-of select="fpml:floatingRateIndex"/>
    </xsl:variable>
    <xsl:if test="$floatingRateIndex=''">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Empty or missing floatingRateIndex.</text>
      </error>
    </xsl:if>
    <!--Test that floatingRateIndex is valid for trade currency-->
    <xsl:if test="$tradeCurrency != 'PLN'">
      <xsl:variable name="floatingRateIndexCurrency">
        <xsl:value-of select="substring($floatingRateIndex,1,3)"/>
      </xsl:variable>
      <xsl:if test="$tradeCurrency != $floatingRateIndexCurrency">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** floatingRateIndex value of '<xsl:value-of select="$floatingRateIndex"/>' is not valid for trade currency of '<xsl:value-of select="$tradeCurrency"/>'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that there are one or two indexTenor child elements-->
    <xsl:if test="not(count(fpml:indexTenor)=1 or count(fpml:indexTenor)=2)">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Unexpected number of indexTenor child elements encountered. Exactly 1 or 2 expected.</text>
      </error>
    </xsl:if>
    <xsl:apply-templates select="fpml:indexTenor" mode="FRA">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <!--Test for empty or invalid fraDiscounting-->
    <xsl:call-template name="isValidFraDiscounting">
      <xsl:with-param name="elementName">fraDiscounting</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:fraDiscounting"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
  </xsl:template>
  <xsl:template match="fpml:paymentDate">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for empty or invalid unadjustedDate-->
    <xsl:call-template name="isValidDate">
      <xsl:with-param name="elementName">unadjustedDate</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:unadjustedDate"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <xsl:apply-templates select="fpml:dateAdjustments">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <!--Test that dateAdjustments/businessDayConvention is not equal to 'NONE'-->
    <xsl:variable name="businessDayConvention">
      <xsl:value-of select="fpml:dateAdjustments/fpml:businessDayConvention"/>
    </xsl:variable>
    <xsl:if test="$businessDayConvention='NONE'">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** dateAdjustments/businessDayConvention must not equal 'NONE' in this context.</text>
      </error>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:fixingDateOffset">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test that periodMultiplier is a valid number and in the range -99 to 0-->
    <xsl:variable name="periodMultiplier">
      <xsl:value-of select="fpml:periodMultiplier"/>
    </xsl:variable>
    <xsl:call-template name="isValidIntegerNumber">
      <xsl:with-param name="elementName">periodMultiplier</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="$periodMultiplier"/>
      </xsl:with-param>
      <xsl:with-param name="minIncl">-99</xsl:with-param>
      <xsl:with-param name="maxIncl">0</xsl:with-param>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that period is equal to 'D'-->
    <xsl:variable name="period">
      <xsl:value-of select="fpml:period"/>
    </xsl:variable>
    <xsl:if test="$period!='D'">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** period must be equal to 'D'. Value = '<xsl:value-of select="$period"/>'</text>
      </error>
    </xsl:if>
    <!--Test that dayType is not present if periodMultiplier is equal to '0' and period is equal to 'D'-->
    <!--Test that businessDayConvention is equal to 'PRECEDING' if periodMultiplier is equal to '0' and period is equal to 'D'-->
    <xsl:if test="$periodMultiplier='0' and $period='D'">
      <xsl:if test="fpml:dayType">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** dayType should not be present if periodMultiplier is '0' and period is 'D'.</text>
        </error>
      </xsl:if>
      <xsl:if test="not(fpml:businessDayConvention='PRECEDING')">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** businessDayConvention must equal 'PRECEDING' if periodMultiplier is '0' and period is 'D'. Value = '<xsl:value-of select="fpml:businessDayConvention"/>'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that businessDayConvention is equal to 'NONE' if period is equal to 'D' and periodMultiplier is not equal to '0' and dayType is equal to 'Business'-->
    <xsl:variable name="dayType">
      <xsl:value-of select="fpml:dayType"/>
    </xsl:variable>
    <xsl:if test="$periodMultiplier!='0' and $period='D' and $dayType='Business'">
      <xsl:if test="not(fpml:businessDayConvention='NONE')">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** businessDayConvention must equal 'NONE' if period is equal to 'D' and periodMultiplier is not equal to '0' and dayType is equal to 'Business'. Value = '<xsl:value-of select="fpml:businessDayConvention"/>'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test for empty or invalid dayType-->
    <xsl:if test="not($periodMultiplier='0' and $period='D')">
      <xsl:call-template name="isValidDayType">
        <xsl:with-param name="elementName">dayType</xsl:with-param>
        <xsl:with-param name="elementValue">
          <xsl:value-of select="fpml:dayType"/>
        </xsl:with-param>
        <xsl:with-param name="testNumber"/>
        <xsl:with-param name="context">
          <xsl:value-of select="$newContext"/>
        </xsl:with-param>
      </xsl:call-template>
    </xsl:if>
    <!--Test for empty or invalid businessDayConvention-->
    <xsl:variable name="businessDayConvention">
      <xsl:value-of select="fpml:businessDayConvention"/>
    </xsl:variable>
    <xsl:call-template name="isValidBusinessDayConvention">
      <xsl:with-param name="elementName">businessDayConvention</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="$businessDayConvention"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that businessCentersReference is not present-->
    <xsl:if test="fpml:businessCentersReference">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Unexpected element businessCentersReference encountered.</text>
      </error>
    </xsl:if>
    <!--Test that businessCenters are present if businessDayConvention is not equal to 'NONE'-->
    <xsl:if test="$businessDayConvention!='NONE'">
      <xsl:if test="not(fpml:businessCenters)">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Missing businessCenters. Needed when businessDayConvention not equal to 'NONE'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <!--Test that businessCenters are present if dayType is equal to 'Business'-->
    <xsl:if test="$dayType='Business'">
      <xsl:if test="not(fpml:businessCenters)">
        <error>
          <context>
            <xsl:value-of select="$newContext"/>
          </context>
          <text>*** Missing businessCenters. Needed when dayType is equal to 'Business'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <xsl:apply-templates select="fpml:businessCenters">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
    <!--Test that dateRelativeTo/@href value is equal to ../adjustedEffectiveDate/@id value-->
    <xsl:variable name="href">
      <xsl:value-of select="fpml:dateRelativeTo/@href"/>
    </xsl:variable>
    <xsl:variable name="id">
      <xsl:value-of select="../fpml:adjustedEffectiveDate/@id"/>
    </xsl:variable>
    <xsl:if test="$href!=$id">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>*** Missing or invalid dateRelativeTo/@href value. Value is not equal to ../adjustedEffectiveDate/@id. Value of href = '<xsl:value-of select="$href"/>' and id = '<xsl:value-of select="$id"/>'.</text>
      </error>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:notional">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!--<xsl:value-of select="$newContext"/>-->
    <!--Test for empty or invalid currency-->
    <xsl:call-template name="isValidCurrency">
      <xsl:with-param name="elementName">currency</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:currency"/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!--Test that amount is a valid number and in the range 0.01 to 3999999999999.99-->
    <xsl:variable name="amount">
      <xsl:value-of select="fpml:amount"/>
    </xsl:variable>
    <xsl:call-template name="isValidNumber">
      <xsl:with-param name="elementName">amount</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="$amount"/>
      </xsl:with-param>
      <xsl:with-param name="minIncl">0.01</xsl:with-param>
      <xsl:with-param name="maxIncl">3999999999999.99</xsl:with-param>
      <xsl:with-param name="maxDecs">2</xsl:with-param>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
  </xsl:template>
  <xsl:template name="isValidBoolean">
    <xsl:param name="elementName"/>
    <xsl:param name="elementValue"/>
    <xsl:param name="testNumber"/>
    <xsl:param name="context"/>
    <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
    <xsl:choose>
      <xsl:when test="$elementValue='true'"/>
      <xsl:when test="$elementValue='false'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$context"/>
          </context>
          <text>*** <xsl:value-of select="$errorText"/>
					</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:template>
  <xsl:template name="isValidBusinessDayConvention">
    <xsl:param name="elementName"/>
    <xsl:param name="elementValue"/>
    <xsl:param name="testNumber"/>
    <xsl:param name="context"/>
    <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
    <xsl:choose>
      <xsl:when test="$elementValue='MODFOLLOWING'"/>
      <xsl:when test="$elementValue='FOLLOWING'"/>
      <xsl:when test="$elementValue='PRECEDING'"/>
      <xsl:when test="$elementValue='NONE'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$context"/>
          </context>
          <text>*** <xsl:value-of select="$errorText"/>
					</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:template>
  <xsl:template name="isValidCalculationAgentParty">
    <xsl:param name="elementName"/>
    <xsl:param name="elementValue"/>
    <xsl:param name="testNumber"/>
    <xsl:param name="context"/>
    <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
    <xsl:choose>
      <xsl:when test="$elementValue='NonExercisingParty'">
        <!-- for BRL NDIRS, trade/calculationAgent/calculationAgentParty only valid value is 'AsSpecifiedInMasterAgreement' -->
        <xsl:if test="ancestor::fpml:trade/fpml:calculationAgent and ($productType='SingleCurrencyInterestRateSwap' and $tradeCurrency='BRL')">
          <error>
            <context>
              <xsl:value-of select="$context"/>
            </context>
            <text>*** <xsl:value-of select="$errorText"/>
						</text>
          </error>
        </xsl:if>
        <!-- for Swaptions, swaption/calculationAgent/calculationAgentParty only valid value is 'AsSpecifiedInMasterAgreement' -->
        <xsl:if test="ancestor::fpml:swaption/fpml:calculationAgent">
          <error>
            <context>
              <xsl:value-of select="$context"/>
            </context>
            <text>*** <xsl:value-of select="$errorText"/>
						</text>
          </error>
        </xsl:if>
      </xsl:when>
      <xsl:when test="$elementValue='AsSpecifiedInMasterAgreement'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$context"/>
          </context>
          <text>*** <xsl:value-of select="$errorText"/>
					</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:template>
  <xsl:template name="isValidCompoundingMethod">
    <xsl:param name="elementName"/>
    <xsl:param name="elementValue"/>
    <xsl:param name="testNumber"/>
    <xsl:param name="context"/>
    <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
    <xsl:choose>
      <xsl:when test="$elementValue='Flat'"/>
      <xsl:when test="$elementValue='Straight'"/>
      <xsl:when test="$elementValue='SpreadExclusive'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$context"/>
          </context>
          <text>*** <xsl:value-of select="$errorText"/>
					</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:template>
  <xsl:template name="isValidCurrency">
    <xsl:param name="elementName"/>
    <xsl:param name="elementValue"/>
    <xsl:param name="testNumber"/>
    <xsl:param name="context"/>
    <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> for product type of '<xsl:value-of select="$productType"/>'. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
    <xsl:choose>
      <xsl:when test="$productType='SingleCurrencyInterestRateSwap'">
        <xsl:choose>
          <xsl:when test="$elementValue='AUD'"/>
          <xsl:when test="$elementValue='BRL'"/>
          <xsl:when test="$elementValue='CAD'"/>
          <xsl:when test="$elementValue='CHF'"/>
          <xsl:when test="$elementValue='CLP'"/>
          <xsl:when test="$elementValue='CNY'"/>
          <xsl:when test="$elementValue='CZK'"/>
          <xsl:when test="$elementValue='DKK'"/>
          <xsl:when test="$elementValue='EUR'"/>
          <xsl:when test="$elementValue='GBP'"/>
          <xsl:when test="$elementValue='HKD'"/>
          <xsl:when test="$elementValue='HUF'"/>
          <xsl:when test="$elementValue='IDR'"/>
          <xsl:when test="$elementValue='ILS'"/>
          <xsl:when test="$elementValue='INR'"/>
          <xsl:when test="$elementValue='ISK'"/>
          <xsl:when test="$elementValue='KRW'"/>
          <xsl:when test="$elementValue='JPY'"/>
          <xsl:when test="$elementValue='MXN'"/>
          <xsl:when test="$elementValue='MYR'"/>
          <xsl:when test="$elementValue='NOK'"/>
          <xsl:when test="$elementValue='NZD'"/>
          <xsl:when test="$elementValue='PHP'"/>
          <xsl:when test="$elementValue='PLN'"/>
          <xsl:when test="$elementValue='RUB'"/>
          <xsl:when test="$elementValue='SEK'"/>
          <xsl:when test="$elementValue='SGD'"/>
          <xsl:when test="$elementValue='SKK'"/>
          <xsl:when test="$elementValue='THB'"/>
          <xsl:when test="$elementValue='TRY'"/>
          <xsl:when test="$elementValue='TWD'"/>
          <xsl:when test="$elementValue='USD'"/>
          <xsl:when test="$elementValue='ZAR'"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$context"/>
              </context>
              <text>*** <xsl:value-of select="$errorText"/>
							</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
      <xsl:when test="$productType='FRA'">
        <xsl:choose>
          <xsl:when test="$elementValue='AUD'"/>
          <xsl:when test="$elementValue='CAD'"/>
          <xsl:when test="$elementValue='CHF'"/>
          <xsl:when test="$elementValue='CZK'"/>
          <xsl:when test="$elementValue='DKK'"/>
          <xsl:when test="$elementValue='EUR'"/>
          <xsl:when test="$elementValue='GBP'"/>
          <xsl:when test="$elementValue='HKD'"/>
          <xsl:when test="$elementValue='HUF'"/>
          <xsl:when test="$elementValue='ILS'"/>
          <xsl:when test="$elementValue='JPY'"/>
          <xsl:when test="$elementValue='NOK'"/>
          <xsl:when test="$elementValue='PLN'"/>
          <xsl:when test="$elementValue='NZD'"/>
          <xsl:when test="$elementValue='RUB'"/>
          <xsl:when test="$elementValue='SEK'"/>
          <xsl:when test="$elementValue='SGD'"/>
          <xsl:when test="$elementValue='SKK'"/>
          <xsl:when test="$elementValue='USD'"/>
          <xsl:when test="$elementValue='ZAR'"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$context"/>
              </context>
              <text>*** <xsl:value-of select="$errorText"/>
							</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
      <xsl:when test="$productType='OIS'">
        <xsl:choose>
          <xsl:when test="$elementValue='AUD'"/>
          <xsl:when test="$elementValue='CAD'"/>
          <xsl:when test="$elementValue='CHF'"/>
          <xsl:when test="$elementValue='DKK'"/>
          <xsl:when test="$elementValue='EUR'"/>
          <xsl:when test="$elementValue='GBP'"/>
          <xsl:when test="$elementValue='HKD'"/>
          <xsl:when test="$elementValue='INR'"/>
          <xsl:when test="$elementValue='JPY'"/>
          <xsl:when test="$elementValue='NZD'"/>
          <xsl:when test="$elementValue='SEK'"/>
          <xsl:when test="$elementValue='SGD'"/>
          <xsl:when test="$elementValue='USD'"/>
          <xsl:when test="$elementValue='PLN'"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$context"/>
              </context>
              <text>*** <xsl:value-of select="$errorText"/>
							</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
      <xsl:when test="$productType='Swaption'">
        <xsl:choose>
          <xsl:when test="$elementValue='AUD'"/>
          <xsl:when test="$elementValue='CAD'"/>
          <xsl:when test="$elementValue='CHF'"/>
          <xsl:when test="$elementValue='CNY'"/>
          <xsl:when test="$elementValue='CZK'"/>
          <xsl:when test="$elementValue='DKK'"/>
          <xsl:when test="$elementValue='EUR'"/>
          <xsl:when test="$elementValue='GBP'"/>
          <xsl:when test="$elementValue='HKD'"/>
          <xsl:when test="$elementValue='HUF'"/>
          <xsl:when test="$elementValue='ILS'"/>
          <xsl:when test="$elementValue='INR'"/>
          <xsl:when test="$elementValue='ISK'"/>
          <xsl:when test="$elementValue='JPY'"/>
          <xsl:when test="$elementValue='KRW'"/>
          <xsl:when test="$elementValue='MXN'"/>
          <xsl:when test="$elementValue='MYR'"/>
          <xsl:when test="$elementValue='NOK'"/>
          <xsl:when test="$elementValue='NZD'"/>
          <xsl:when test="$elementValue='PLN'"/>
          <xsl:when test="$elementValue='RUB'"/>
          <xsl:when test="$elementValue='SEK'"/>
          <xsl:when test="$elementValue='SGD'"/>
          <xsl:when test="$elementValue='SKK'"/>
          <xsl:when test="$elementValue='THB'"/>
          <xsl:when test="$elementValue='TWD'"/>
          <xsl:when test="$elementValue='USD'"/>
          <xsl:when test="$elementValue='ZAR'"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$context"/>
              </context>
              <text>*** <xsl:value-of select="$errorText"/>
							</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
      <xsl:when test="$productType='CapFloor'">
        <xsl:choose>
          <xsl:when test="$elementValue='AUD'"/>
          <xsl:when test="$elementValue='CAD'"/>
          <xsl:when test="$elementValue='CZK'"/>
          <xsl:when test="$elementValue='CHF'"/>
          <xsl:when test="$elementValue='DKK'"/>
          <xsl:when test="$elementValue='EUR'"/>
          <xsl:when test="$elementValue='GBP'"/>
          <xsl:when test="$elementValue='HKD'"/>
          <xsl:when test="$elementValue='HUF'"/>
          <xsl:when test="$elementValue='ILS'"/>
          <xsl:when test="$elementValue='JPY'"/>
          <xsl:when test="$elementValue='MXN'"/>
          <xsl:when test="$elementValue='NOK'"/>
          <xsl:when test="$elementValue='NZD'"/>
          <xsl:when test="$elementValue='PLN'"/>
          <xsl:when test="$elementValue='SEK'"/>
          <xsl:when test="$elementValue='USD'"/>
          <xsl:when test="$elementValue='ZAR'"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$context"/>
              </context>
              <text>*** <xsl:value-of select="$errorText"/>
							</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
      <xsl:when test="$productType='ZC Inflation Swap'">
        <xsl:choose>
          <xsl:when test="$elementValue='AUD'"/>
          <xsl:when test="$elementValue='CAD'"/>
          <xsl:when test="$elementValue='DKK'"/>
          <xsl:when test="$elementValue='EUR'"/>
          <xsl:when test="$elementValue='GBP'"/>
          <xsl:when test="$elementValue='JPY'"/>
          <xsl:when test="$elementValue='SEK'"/>
          <xsl:when test="$elementValue='USD'"/>
          <xsl:when test="$elementValue='ZAR'"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$context"/>
              </context>
              <text>*** <xsl:value-of select="$errorText"/>
							</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
      <xsl:when test="$productType='Single Currency Basis Swap'">
        <xsl:choose>
          <xsl:when test="$elementValue='AUD'"/>
          <xsl:when test="$elementValue='CAD'"/>
          <xsl:when test="$elementValue='CHF'"/>
          <xsl:when test="$elementValue='CZK'"/>
          <xsl:when test="$elementValue='DKK'"/>
          <xsl:when test="$elementValue='EUR'"/>
          <xsl:when test="$elementValue='GBP'"/>
          <xsl:when test="$elementValue='HKD'"/>
          <xsl:when test="$elementValue='HUF'"/>
          <xsl:when test="$elementValue='IDR'"/>
          <xsl:when test="$elementValue='ILS'"/>
          <xsl:when test="$elementValue='JPY'"/>
          <xsl:when test="$elementValue='KRW'"/>
          <xsl:when test="$elementValue='NOK'"/>
          <xsl:when test="$elementValue='NZD'"/>
          <xsl:when test="$elementValue='PLN'"/>
          <xsl:when test="$elementValue='SEK'"/>
          <xsl:when test="$elementValue='SGD'"/>
          <xsl:when test="$elementValue='SKK'"/>
          <xsl:when test="$elementValue='THB'"/>
          <xsl:when test="$elementValue='TRY'"/>
          <xsl:when test="$elementValue='TWD'"/>
          <xsl:when test="$elementValue='USD'"/>
          <xsl:when test="$elementValue='ZAR'"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$context"/>
              </context>
              <text>*** <xsl:value-of select="$errorText"/>
							</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
      <xsl:when test="$productType='Cross Currency Basis Swap'">
        <xsl:choose>
          <xsl:when test="$elementValue='AUD'"/>
          <xsl:when test="$elementValue='CAD'"/>
          <xsl:when test="$elementValue='CHF'"/>
          <xsl:when test="$elementValue='CNY'"/>
          <xsl:when test="$elementValue='CZK'"/>
          <xsl:when test="$elementValue='DKK'"/>
          <xsl:when test="$elementValue='EUR'"/>
          <xsl:when test="$elementValue='GBP'"/>
          <xsl:when test="$elementValue='HKD'"/>
          <xsl:when test="$elementValue='HUF'"/>
          <xsl:when test="$elementValue='IDR'"/>
          <xsl:when test="$elementValue='ILS'"/>
          <xsl:when test="$elementValue='INR'"/>
          <xsl:when test="$elementValue='ISK'"/>
          <xsl:when test="$elementValue='KRW'"/>
          <xsl:when test="$elementValue='JPY'"/>
          <xsl:when test="$elementValue='MXN'"/>
          <xsl:when test="$elementValue='NOK'"/>
          <xsl:when test="$elementValue='NZD'"/>
          <xsl:when test="$elementValue='PHP'"/>
          <xsl:when test="$elementValue='PLN'"/>
          <xsl:when test="$elementValue='RUB'"/>
          <xsl:when test="$elementValue='SEK'"/>
          <xsl:when test="$elementValue='SGD'"/>
          <xsl:when test="$elementValue='SKK'"/>
          <xsl:when test="$elementValue='THB'"/>
          <xsl:when test="$elementValue='TRY'"/>
          <xsl:when test="$elementValue='TWD'"/>
          <xsl:when test="$elementValue='USD'"/>
          <xsl:when test="$elementValue='ZAR'"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$context"/>
              </context>
              <text>*** <xsl:value-of select="$errorText"/>
							</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
      <xsl:when test="$productType='Cross Currency IRS'">
        <xsl:choose>
          <xsl:when test="$elementValue='AUD'"/>
          <xsl:when test="$elementValue='CAD'"/>
          <xsl:when test="$elementValue='CHF'"/>
          <xsl:when test="$elementValue='CNY'"/>
          <xsl:when test="$elementValue='CZK'"/>
          <xsl:when test="$elementValue='DKK'"/>
          <xsl:when test="$elementValue='EUR'"/>
          <xsl:when test="$elementValue='GBP'"/>
          <xsl:when test="$elementValue='HKD'"/>
          <xsl:when test="$elementValue='HUF'"/>
          <xsl:when test="$elementValue='IDR'"/>
          <xsl:when test="$elementValue='ILS'"/>
          <xsl:when test="$elementValue='INR'"/>
          <xsl:when test="$elementValue='ISK'"/>
          <xsl:when test="$elementValue='KRW'"/>
          <xsl:when test="$elementValue='JPY'"/>
          <xsl:when test="$elementValue='MXN'"/>
          <xsl:when test="$elementValue='NOK'"/>
          <xsl:when test="$elementValue='NZD'"/>
          <xsl:when test="$elementValue='PHP'"/>
          <xsl:when test="$elementValue='PLN'"/>
          <xsl:when test="$elementValue='RUB'"/>
          <xsl:when test="$elementValue='SEK'"/>
          <xsl:when test="$elementValue='SGD'"/>
          <xsl:when test="$elementValue='SKK'"/>
          <xsl:when test="$elementValue='THB'"/>
          <xsl:when test="$elementValue='TRY'"/>
          <xsl:when test="$elementValue='TWD'"/>
          <xsl:when test="$elementValue='USD'"/>
          <xsl:when test="$elementValue='ZAR'"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$context"/>
              </context>
              <text>*** <xsl:value-of select="$errorText"/>
							</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
    </xsl:choose>
  </xsl:template>
  <xsl:template name="isValidDate">
    <xsl:param name="elementName"/>
    <xsl:param name="elementValue"/>
    <xsl:param name="testNumber"/>
    <xsl:param name="context"/>
    <xsl:variable name="errorText">Invalid date format for <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
    <xsl:if test="not(string-length($elementValue)=10)">
      <error>
        <context>
          <xsl:value-of select="$context"/>
        </context>
        <text>*** <xsl:value-of select="$errorText"/>
				</text>
      </error>
    </xsl:if>
    <!-- Tests for valid YYYY-MM-DD format. YYYY,MM,DD must be digits. Checks YYYY > 0, 0 < MM <= 12 and 0 < DD <= 31. Doesn't check day is valid for month, e.g. 29, 30, 31 tests. -->
    <xsl:choose>
      <xsl:when test="substring($elementValue,5,1)='-'">
        <xsl:choose>
          <xsl:when test="substring($elementValue,8,1)='-'">
            <xsl:choose>
              <xsl:when test="string(number(substring($elementValue,1,1)))!= 'NaN'">
                <xsl:choose>
                  <xsl:when test="string(number(substring($elementValue,2,1)))!= 'NaN'">
                    <xsl:choose>
                      <xsl:when test="string(number(substring($elementValue,3,1)))!= 'NaN'">
                        <xsl:choose>
                          <xsl:when test="string(number(substring($elementValue,4,1)))!= 'NaN'">
                            <xsl:choose>
                              <xsl:when test="string(number(substring($elementValue,6,1)))!= 'NaN'">
                                <xsl:choose>
                                  <xsl:when test="string(number(substring($elementValue,7,1)))!= 'NaN'">
                                    <xsl:choose>
                                      <xsl:when test="string(number(substring($elementValue,9,1)))!= 'NaN'">
                                        <xsl:choose>
                                          <xsl:when test="string(number(substring($elementValue,10,1)))!= 'NaN'">
                                            <xsl:choose>
                                              <xsl:when test="number(substring($elementValue,1,4)) != 0">
                                                <xsl:choose>
                                                  <xsl:when test="number(substring($elementValue,6,2)) != 0 and number(substring($elementValue,6,2)) &lt; 13">
                                                    <xsl:choose>
                                                      <xsl:when test="number(substring($elementValue,9,2)) != 0 and number(substring($elementValue,9,2)) &lt; 32">
                                                    </xsl:when>
                                                      <xsl:otherwise>
                                                        <error>
                                                          <context>
                                                            <xsl:value-of select="$context"/>
                                                          </context>
                                                          <text>*** <xsl:value-of select="$errorText"/>
																													</text>
                                                        </error>
                                                      </xsl:otherwise>
                                                    </xsl:choose>
                                                  </xsl:when>
                                                  <xsl:otherwise>
                                                    <error>
                                                      <context>
                                                        <xsl:value-of select="$context"/>
                                                      </context>
                                                      <text>*** <xsl:value-of select="$errorText"/>
																											</text>
                                                    </error>
                                                  </xsl:otherwise>
                                                </xsl:choose>
                                              </xsl:when>
                                              <xsl:otherwise>
                                                <error>
                                                  <context>
                                                    <xsl:value-of select="$context"/>
                                                  </context>
                                                  <text>*** <xsl:value-of select="$errorText"/>
																									</text>
                                                </error>
                                              </xsl:otherwise>
                                            </xsl:choose>
                                          </xsl:when>
                                          <xsl:otherwise>
                                            <error>
                                              <context>
                                                <xsl:value-of select="$context"/>
                                              </context>
                                              <text>*** <xsl:value-of select="$errorText"/>
																							</text>
                                            </error>
                                          </xsl:otherwise>
                                        </xsl:choose>
                                      </xsl:when>
                                      <xsl:otherwise>
                                        <error>
                                          <context>
                                            <xsl:value-of select="$context"/>
                                          </context>
                                          <text>*** <xsl:value-of select="$errorText"/>
																					</text>
                                        </error>
                                      </xsl:otherwise>
                                    </xsl:choose>
                                  </xsl:when>
                                  <xsl:otherwise>
                                    <error>
                                      <context>
                                        <xsl:value-of select="$context"/>
                                      </context>
                                      <text>*** <xsl:value-of select="$errorText"/>
																			</text>
                                    </error>
                                  </xsl:otherwise>
                                </xsl:choose>
                              </xsl:when>
                              <xsl:otherwise>
                                <error>
                                  <context>
                                    <xsl:value-of select="$context"/>
                                  </context>
                                  <text>*** <xsl:value-of select="$errorText"/>
																	</text>
                                </error>
                              </xsl:otherwise>
                            </xsl:choose>
                          </xsl:when>
                          <xsl:otherwise>
                            <error>
                              <context>
                                <xsl:value-of select="$context"/>
                              </context>
                              <text>*** <xsl:value-of select="$errorText"/>
															</text>
                            </error>
                          </xsl:otherwise>
                        </xsl:choose>
                      </xsl:when>
                      <xsl:otherwise>
                        <error>
                          <context>
                            <xsl:value-of select="$context"/>
                          </context>
                          <text>*** <xsl:value-of select="$errorText"/>
													</text>
                        </error>
                      </xsl:otherwise>
                    </xsl:choose>
                  </xsl:when>
                  <xsl:otherwise>
                    <error>
                      <context>
                        <xsl:value-of select="$context"/>
                      </context>
                      <text>*** <xsl:value-of select="$errorText"/>
											</text>
                    </error>
                  </xsl:otherwise>
                </xsl:choose>
              </xsl:when>
              <xsl:otherwise>
                <error>
                  <context>
                    <xsl:value-of select="$context"/>
                  </context>
                  <text>*** <xsl:value-of select="$errorText"/>
									</text>
                </error>
              </xsl:otherwise>
            </xsl:choose>
          </xsl:when>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$context"/>
              </context>
              <text>*** <xsl:value-of select="$errorText"/>
							</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$context"/>
          </context>
          <text>*** <xsl:value-of select="$errorText"/>
					</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:template>
  <xsl:template name="isValidDayCountFraction">
    <xsl:param name="elementName"/>
    <xsl:param name="elementValue"/>
    <xsl:param name="testNumber"/>
    <xsl:param name="context"/>
    <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> for product type of '<xsl:value-of select="$productType"/>'. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
    <xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='OIS' or $productType='CapFloor' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
      <xsl:if test="$tradeCurrency='GBP' or ($productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS' and ($tradeCurrency2='GBP'))">
        <xsl:choose>
          <xsl:when test="$elementValue='ACT/365.FIXED'"/>
          <xsl:when test="$elementValue='ACT/365.ISDA'"/>
          <xsl:when test="$elementValue='ACT/360'"/>
          <xsl:when test="$elementValue='30/360'"/>
          <xsl:when test="$elementValue='30E/360'"/>
          <xsl:when test="$elementValue='30E/360.ISDA'"/>
          <xsl:when test="$elementValue='ACT/ACT.ISMA'"/>
          <xsl:when test="$elementValue='ACT/ACT.ICMA'"/>
          <xsl:when test="$elementValue='ACT/ACT.ISDA'"/>
          <xsl:when test="$elementValue='ACT/365L'"/>
          <xsl:when test="(($elementValue='BUS/252') and ($tradeCurrency='BRL') and ($productType='SingleCurrencyInterestRateSwap'))"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$context"/>
              </context>
              <text>*** <xsl:value-of select="$errorText"/>
							</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:if>
      <xsl:if test="$tradeCurrency!='GBP' and (not($productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS') or $tradeCurrency2!='GBP')">
        <xsl:choose>
          <xsl:when test="$elementValue='ACT/365.FIXED'"/>
          <xsl:when test="$elementValue='ACT/365.ISDA'"/>
          <xsl:when test="$elementValue='ACT/360'"/>
          <xsl:when test="$elementValue='30/360'"/>
          <xsl:when test="$elementValue='30E/360'"/>
          <xsl:when test="$elementValue='30E/360.ISDA'"/>
          <xsl:when test="$elementValue='ACT/ACT.ISMA'"/>
          <xsl:when test="$elementValue='ACT/ACT.ICMA'"/>
          <xsl:when test="$elementValue='ACT/ACT.ISDA'"/>
          <xsl:when test="(($elementValue='BUS/252') and ($tradeCurrency='BRL') and ($productType='SingleCurrencyInterestRateSwap'))"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$context"/>
              </context>
              <text>*** <xsl:value-of select="$errorText"/>
							</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:if>
    </xsl:if>
    <xsl:if test="$productType='FRA'">
      <xsl:if test="$tradeCurrency='GBP'">
        <xsl:choose>
          <xsl:when test="$elementValue='ACT/365.FIXED'"/>
          <xsl:when test="$elementValue='ACT/360'"/>
          <xsl:when test="$elementValue='ACT/ACT.ISDA'"/>
          <xsl:when test="$elementValue='ACT/365L'"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$context"/>
              </context>
              <text>*** <xsl:value-of select="$errorText"/>
							</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:if>
      <xsl:if test="$tradeCurrency!='GBP'">
        <xsl:choose>
          <xsl:when test="$elementValue='ACT/365.FIXED'"/>
          <xsl:when test="$elementValue='ACT/360'"/>
          <xsl:when test="$elementValue='ACT/ACT.ISDA'"/>
          <xsl:when test="$elementValue='ACT/365.ISDA'"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$context"/>
              </context>
              <text>*** <xsl:value-of select="$errorText"/>
							</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:if>
    </xsl:if>
    <xsl:if test="$productType='ZC Inflation Swap'">
      <xsl:choose>
        <xsl:when test="$elementValue='1/1'"/>
        <xsl:otherwise>
          <error>
            <context>
              <xsl:value-of select="$context"/>
            </context>
            <text>*** <xsl:value-of select="$errorText"/>
						</text>
          </error>
        </xsl:otherwise>
      </xsl:choose>
    </xsl:if>
  </xsl:template>
  <xsl:template name="isValidDayType">
    <xsl:param name="elementName"/>
    <xsl:param name="elementValue"/>
    <xsl:param name="testNumber"/>
    <xsl:param name="context"/>
    <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
    <xsl:choose>
      <xsl:when test="$elementValue='Business'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$context"/>
          </context>
          <text>*** <xsl:value-of select="$errorText"/>
					</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:template>
  <xsl:template name="isValidFraDiscounting">
    <xsl:param name="elementName"/>
    <xsl:param name="elementValue"/>
    <xsl:param name="testNumber"/>
    <xsl:param name="context"/>
    <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
    <xsl:choose>
      <xsl:when test="$elementValue='ISDA'"/>
      <xsl:when test="$elementValue='NONE'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$context"/>
          </context>
          <text>*** <xsl:value-of select="$errorText"/>
					</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:template>
  <xsl:template name="isValidIMMCurrency">
    <xsl:param name="elementName"/>
    <xsl:param name="elementValue"/>
    <xsl:param name="testNumber"/>
    <xsl:param name="context"/>
    <xsl:variable name="errorText">rollConvention must not be equal to 'IMM' if trade currency is equal to '<xsl:value-of select="$elementValue"/>' (IMM Rolls not currently supported in MarkitWire for <xsl:value-of select="$elementValue"/>).</xsl:variable>
    <xsl:choose>
      <xsl:when test="$elementValue='AUD'"/>
      <xsl:when test="$elementValue='CAD'"/>
      <xsl:when test="$elementValue='CHF'"/>
      <xsl:when test="$elementValue='CLP'"/>
      <xsl:when test="$elementValue='CZK'"/>
      <xsl:when test="$elementValue='DKK'"/>
      <xsl:when test="$elementValue='EUR'"/>
      <xsl:when test="$elementValue='GBP'"/>
      <xsl:when test="$elementValue='HKD'"/>
      <xsl:when test="$elementValue='HUF'"/>
      <xsl:when test="$elementValue='IDR'"/>
      <xsl:when test="$elementValue='INR'"/>
      <xsl:when test="$elementValue='ILS'"/>
      <xsl:when test="$elementValue='JPY'"/>
      <xsl:when test="$elementValue='KRW'"/>
      <xsl:when test="$elementValue='MYR'"/>
      <xsl:when test="$elementValue='NOK'"/>
      <xsl:when test="$elementValue='NZD'"/>
      <xsl:when test="$elementValue='PLN'"/>
      <xsl:when test="$elementValue='SEK'"/>
      <xsl:when test="$elementValue='SGD'"/>
      <xsl:when test="$elementValue='SKK'"/>
      <xsl:when test="$elementValue='THB'"/>
      <xsl:when test="$elementValue='TWD'"/>
      <xsl:when test="$elementValue='USD'"/>
      <xsl:when test="$elementValue='ZAR'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$context"/>
          </context>
          <text>*** <xsl:value-of select="$errorText"/>
					</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:template>
  <xsl:template name="isValidIMMMonth">
    <xsl:param name="elementName"/>
    <xsl:param name="elementValue"/>
    <xsl:param name="calculationPeriodFrequency"/>
    <xsl:param name="testNumber"/>
    <xsl:param name="context"/>
    <xsl:variable name="errorText">When rollConvention is equal to 'IMM' and floating leg calculationPeriodFrequency is equal to '3M', '6M' or '1Y' <xsl:value-of select="$elementName"/> month must be Mar, Jun, Sep or Dec. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
    <xsl:variable name="month">
      <xsl:value-of select="substring($elementValue,6,2)"/>
    </xsl:variable>
    <xsl:choose>
      <xsl:when test="$calculationPeriodFrequency='3M' or $calculationPeriodFrequency='6M' or $calculationPeriodFrequency='1Y'">
        <xsl:choose>
          <xsl:when test="$month='03'"/>
          <xsl:when test="$month='06'"/>
          <xsl:when test="$month='09'"/>
          <xsl:when test="$month='12'"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$context"/>
              </context>
              <text>*** <xsl:value-of select="$errorText"/>
							</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
      <xsl:otherwise/>
    </xsl:choose>
  </xsl:template>
  <xsl:template name="isValidInformationProvider">
    <xsl:param name="elementName"/>
    <xsl:param name="elementValue"/>
    <xsl:param name="testNumber"/>
    <xsl:param name="context"/>
    <xsl:variable name="errorText">Missing, empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
    <xsl:choose>
      <xsl:when test="$elementValue='ISDA'"/>
      <xsl:when test="$elementValue='Telerate'"/>
      <xsl:when test="$elementValue='Reuters'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$context"/>
          </context>
          <text>*** <xsl:value-of select="$errorText"/>
					</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:template>
  <xsl:template name="isValidMasterAgreementType">
    <xsl:param name="elementName"/>
    <xsl:param name="elementValue"/>
    <xsl:param name="testNumber"/>
    <xsl:param name="context"/>
    <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
    <xsl:choose>
      <xsl:when test="$elementValue='ISDA'"/>
      <xsl:when test="$elementValue='AFB/FBF'"/>
      <xsl:when test="$elementValue='DERV'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$context"/>
          </context>
          <text>*** <xsl:value-of select="$errorText"/>
					</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:template>
  <xsl:template name="isValidContractualDefinitions">
    <xsl:param name="elementName"/>
    <xsl:param name="elementValue"/>
    <xsl:param name="testNumber"/>
    <xsl:param name="context"/>
    <xsl:variable name="errorText">Invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
    <xsl:choose>
      <xsl:when test="$elementValue='ISDA2000'"/>
      <xsl:when test="$elementValue='ISDA2006'"/>
      <xsl:when test="$elementValue='ISDA2006Inflation' and $productType='ZC Inflation Swap'"/>
      <xsl:when test="$elementValue='ISDA2008Inflation' and $productType='ZC Inflation Swap'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$context"/>
          </context>
          <text>*** <xsl:value-of select="$errorText"/>
					</text>
        </error>
      </xsl:otherwise>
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
          <error>
            <context>
              <xsl:value-of select="$context"/>
            </context>
            <text>*** <xsl:value-of select="$elementName"/> is outside allowable range; minIncl=<xsl:value-of select="$minIncl"/>, maxIncl=<xsl:value-of select="$maxIncl"/>. Value = '<xsl:value-of select="$elementValue"/>'.</text>
          </error>
        </xsl:if>
      </xsl:when>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$context"/>
          </context>
          <text>*** <xsl:value-of select="$elementName"/> is not a valid number. Value = '<xsl:value-of select="$elementValue"/>'.</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
    <xsl:if test="string-length(substring-after($elementValue,'.')) &gt; $maxDecs">
      <error>
        <context>
          <xsl:value-of select="$context"/>
        </context>
        <text>*** <xsl:value-of select="$elementName"/> has too many decimal places; maxDecs=<xsl:value-of select="$maxDecs"/>. Value = '<xsl:value-of select="$elementValue"/>'.</text>
      </error>
    </xsl:if>
  </xsl:template>
  <xsl:template name="isValidNumber2">
    <xsl:param name="elementName"/>
    <xsl:param name="elementValue"/>
    <xsl:param name="minIncl"/>
    <xsl:param name="maxIncl"/>
    <xsl:param name="maxDecs"/>
    <xsl:param name="context"/>
    <xsl:choose>
      <xsl:when test="string(number($elementValue)) !='NaN' and not(contains($elementValue,' ')) and not(contains($elementValue,'e'))">
        <xsl:if test="number($elementValue) &lt; $minIncl or number($elementValue) &gt; $maxIncl">
          <error>
            <context>
              <xsl:value-of select="$context"/>
            </context>
            <text>*** <xsl:value-of select="$elementName"/> is outside allowable range; minIncl=<xsl:value-of select="$minIncl"/>, maxIncl=<xsl:value-of select="$maxIncl"/>. Value = '<xsl:value-of select="$elementValue"/>'.</text>
          </error>
        </xsl:if>
        <xsl:if test="contains($elementValue,'.') and string-length(substring-after($elementValue,'.')) = 0">
          <error>
            <context>
              <xsl:value-of select="$context"/>
            </context>
            <text>*** <xsl:value-of select="$elementName"/> is not a valid number. At least one digit must follow decimal separator. Value = '<xsl:value-of select="$elementValue"/>'.</text>
          </error>
        </xsl:if>
        <xsl:if test="contains($elementValue,'.') and string-length(substring-before($elementValue,'.')) = 0">
          <error>
            <context>
              <xsl:value-of select="$context"/>
            </context>
            <text>*** <xsl:value-of select="$elementName"/> is not a valid number. At least one digit must precede decimal separator. Value = '<xsl:value-of select="$elementValue"/>'.</text>
          </error>
        </xsl:if>
      </xsl:when>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$context"/>
          </context>
          <text>*** <xsl:value-of select="$elementName"/> is not a valid number. Value = '<xsl:value-of select="$elementValue"/>'.</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
    <xsl:if test="string-length(substring-after($elementValue,'.')) &gt; $maxDecs">
      <error>
        <context>
          <xsl:value-of select="$context"/>
        </context>
        <text>*** <xsl:value-of select="$elementName"/> has too many decimal places; maxDecs=<xsl:value-of select="$maxDecs"/>. Value = '<xsl:value-of select="$elementValue"/>'.</text>
      </error>
    </xsl:if>
  </xsl:template>
  <xsl:template name="isValidIntegerNumber">
    <xsl:param name="elementName"/>
    <xsl:param name="elementValue"/>
    <xsl:param name="minIncl"/>
    <xsl:param name="maxIncl"/>
    <xsl:param name="context"/>
    <xsl:choose>
      <xsl:when test="string(number($elementValue)) !='NaN' and not(contains($elementValue,'.')) and not(contains($elementValue,' '))">
        <xsl:if test="number($elementValue) &lt; $minIncl or number($elementValue) &gt; $maxIncl">
          <error>
            <context>
              <xsl:value-of select="$context"/>
            </context>
            <text>*** <xsl:value-of select="$elementName"/> is outside allowable range; minIncl=<xsl:value-of select="$minIncl"/>, maxIncl=<xsl:value-of select="$maxIncl"/>. Value = '<xsl:value-of select="$elementValue"/>'.</text>
          </error>
        </xsl:if>
      </xsl:when>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$context"/>
          </context>
          <text>*** <xsl:value-of select="$elementName"/> is not a valid integer number. Value = '<xsl:value-of select="$elementValue"/>'.</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:template>
  <xsl:template name="isValidIntegerNumber2">
    <xsl:param name="elementName"/>
    <xsl:param name="elementValue"/>
    <xsl:param name="minIncl"/>
    <xsl:param name="maxIncl"/>
    <xsl:param name="maxDigits"/>
    <xsl:param name="context"/>
    <xsl:choose>
      <xsl:when test="string(number($elementValue)) !='NaN' and not(contains($elementValue,'.')) and not(contains($elementValue,' '))">
        <xsl:if test="number($elementValue) &lt; $minIncl or number($elementValue) &gt; $maxIncl">
          <error>
            <context>
              <xsl:value-of select="$context"/>
            </context>
            <text>*** The part of <xsl:value-of select="$elementName"/> left of fractional separator is outside allowable range; minIncl=<xsl:value-of select="$minIncl"/>, maxIncl=<xsl:value-of select="$maxIncl"/>. Value = '<xsl:value-of select="$elementValue"/>'.</text>
          </error>
        </xsl:if>
      </xsl:when>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$context"/>
          </context>
          <text>*** The part of <xsl:value-of select="$elementName"/> left of fractional separator is not a valid integer number. Value = '<xsl:value-of select="$elementValue"/>'.</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
    <xsl:if test="string-length($elementValue) &gt; $maxDigits">
      <error>
        <context>
          <xsl:value-of select="$context"/>
        </context>
        <text>*** <xsl:value-of select="$elementName"/> has too many digits to left of fractional separator; maxDigits=<xsl:value-of select="$maxDigits"/>. Value = '<xsl:value-of select="$elementValue"/>'.</text>
      </error>
    </xsl:if>
  </xsl:template>
  <xsl:template name="isValidPartyRef">
    <xsl:param name="elementName"/>
    <xsl:param name="attributeName"/>
    <xsl:param name="attributeValue"/>
    <xsl:param name="testNumber"/>
    <xsl:param name="context"/>
    <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>/@<xsl:value-of select="$attributeName"/> attribute value. Value = '<xsl:value-of select="$attributeValue"/>'.</xsl:variable>
    <xsl:choose>
      <xsl:when test="$attributeValue='partyA'"/>
      <xsl:when test="$attributeValue='partyB'"/>
      <xsl:when test="$attributeValue='broker'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$context"/>
          </context>
          <text>*** <xsl:value-of select="$errorText"/>
					</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:template>
  <xsl:template name="isValidPayRelativeTo">
    <xsl:param name="elementName"/>
    <xsl:param name="elementValue"/>
    <xsl:param name="testNumber"/>
    <xsl:param name="context"/>
    <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
    <xsl:choose>
      <xsl:when test="$elementValue='CalculationPeriodEndDate'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$context"/>
          </context>
          <text>*** <xsl:value-of select="$errorText"/>
					</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:template>
  <xsl:template name="isValidPeriod">
    <xsl:param name="elementName"/>
    <xsl:param name="elementValue"/>
    <xsl:param name="testNumber"/>
    <xsl:param name="context"/>
    <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> for product type of '<xsl:value-of select="$productType"/>'. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
    <xsl:choose>
      <xsl:when test="$productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
        <xsl:choose>
          <xsl:when test="$elementValue='W'"/>
          <xsl:when test="$elementValue='D'"/>
          <xsl:when test="$elementValue='M'"/>
          <xsl:when test="$elementValue='Y'"/>
          <xsl:when test="$elementValue='T'"/>
          <!-- T is supported only for OIS indexes.Trades with T and non overnight indexes will be rejected by the template rules-->
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$context"/>
              </context>
              <text>*** <xsl:value-of select="$errorText"/>
							</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
      <xsl:when test="$productType='FRA'">
        <xsl:choose>
          <xsl:when test="$elementValue='W'"/>
          <xsl:when test="$elementValue='D'"/>
          <xsl:when test="$elementValue='M'"/>
          <xsl:when test="$elementValue='Y'"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$context"/>
              </context>
              <text>*** <xsl:value-of select="$errorText"/>
							</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
      <xsl:when test="$productType='OIS'">
        <xsl:choose>
          <xsl:when test="$elementValue='D'"/>
          <xsl:when test="$elementValue='M'"/>
          <xsl:when test="$elementValue='Y'"/>
          <xsl:when test="$elementValue='T'"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$context"/>
              </context>
              <text>*** <xsl:value-of select="$errorText"/>
							</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
      <xsl:when test="$productType='CapFloor'">
        <xsl:choose>
          <xsl:when test="$elementValue='D'"/>
          <xsl:when test="$elementValue='W'"/>
          <xsl:when test="$elementValue='M'"/>
          <xsl:when test="$elementValue='Y'"/>
          <xsl:when test="$elementValue='T'"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$context"/>
              </context>
              <text>*** <xsl:value-of select="$errorText"/>
							</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
      <xsl:otherwise>
        <xsl:choose>
          <xsl:when test="$elementValue='W'"/>
          <xsl:when test="$elementValue='D'"/>
          <xsl:when test="$elementValue='M'"/>
          <xsl:when test="$elementValue='Y'"/>
          <xsl:when test="$elementValue='T'"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$context"/>
              </context>
              <text>*** <xsl:value-of select="$errorText"/>
							</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:template>
  <xsl:template name="isValidPriceType">
    <xsl:param name="elementName"/>
    <xsl:param name="elementValue"/>
    <xsl:param name="testNumber"/>
    <xsl:param name="context"/>
    <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
    <xsl:choose>
      <xsl:when test="$elementValue='F128'"/>
      <xsl:when test="$elementValue='D5'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$context"/>
          </context>
          <text>*** <xsl:value-of select="$errorText"/>
					</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:template>
  <xsl:template name="isValidProductType">
    <xsl:param name="elementName"/>
    <xsl:param name="elementValue"/>
    <xsl:param name="testNumber"/>
    <xsl:param name="context"/>
    <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> if SWBML version = "<xsl:value-of select="$version"/>". Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
    <xsl:if test="$version='1-0'">
      <xsl:choose>
        <xsl:when test="$elementValue='SingleCurrencyInterestRateSwap'"/>
        <xsl:otherwise>
          <error>
            <context>
              <xsl:value-of select="$context"/>
            </context>
            <text>*** <xsl:value-of select="$errorText"/>
						</text>
          </error>
        </xsl:otherwise>
      </xsl:choose>
    </xsl:if>
    <xsl:if test="$version='2-0'">
      <xsl:choose>
        <xsl:when test="$elementValue='SingleCurrencyInterestRateSwap'"/>
        <xsl:when test="$elementValue='OIS'"/>
        <xsl:when test="$elementValue='FRA'"/>
        <xsl:otherwise>
          <error>
            <context>
              <xsl:value-of select="$context"/>
            </context>
            <text>*** <xsl:value-of select="$errorText"/>
						</text>
          </error>
        </xsl:otherwise>
      </xsl:choose>
    </xsl:if>
    <xsl:if test="$version = '3-0'">
      <xsl:choose>
        <xsl:when test="$elementValue='SingleCurrencyInterestRateSwap'"/>
        <xsl:when test="$elementValue='OIS'"/>
        <xsl:when test="$elementValue='FRA'"/>
        <xsl:when test="$elementValue='CapFloor'"/>
        <xsl:when test="$elementValue='Swaption'"/>
        <xsl:otherwise>
          <error>
            <context>
              <xsl:value-of select="$context"/>
            </context>
            <text>*** <xsl:value-of select="$errorText"/>
						</text>
          </error>
        </xsl:otherwise>
      </xsl:choose>
    </xsl:if>
    <xsl:if test="$version = '4-2'">
      <xsl:choose>
        <xsl:when test="$elementValue='SingleCurrencyInterestRateSwap'"/>
        <xsl:when test="$elementValue='OIS'"/>
        <xsl:when test="$elementValue='FRA'"/>
        <xsl:when test="$elementValue='CapFloor'"/>
        <xsl:when test="$elementValue='Swaption'"/>
        <xsl:when test="$elementValue='ZC Inflation Swap'"/>
        <xsl:when test="$elementValue='Single Currency Basis Swap'"/>
        <xsl:when test="$elementValue='Cross Currency Basis Swap'"/>
        <xsl:when test="$elementValue='Cross Currency IRS'"/>
        <xsl:otherwise>
          <error>
            <context>
              <xsl:value-of select="$context"/>
            </context>
            <text>*** <xsl:value-of select="$errorText"/>
						</text>
          </error>
        </xsl:otherwise>
      </xsl:choose>
    </xsl:if>
  </xsl:template>
  <xsl:template name="isValidQuotationRateType">
    <xsl:param name="elementName"/>
    <xsl:param name="elementValue"/>
    <xsl:param name="testNumber"/>
    <xsl:param name="context"/>
    <xsl:variable name="errorText">Missing, empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
    <xsl:choose>
      <xsl:when test="$elementValue='Bid'"/>
      <xsl:when test="$elementValue='Ask'"/>
      <xsl:when test="$elementValue='Mid'"/>
      <xsl:when test="$elementValue='ExercisingPartyPays'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$context"/>
          </context>
          <text>*** <xsl:value-of select="$errorText"/>
					</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:template>
  <xsl:template name="isValidResetRelativeTo">
    <xsl:param name="elementName"/>
    <xsl:param name="elementValue"/>
    <xsl:param name="testNumber"/>
    <xsl:param name="context"/>
    <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> for product type '<xsl:value-of select="$productType"/>'. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
    <xsl:if test="$productType='SingleCurrencyInterestRateSwap' or $productType='CapFloor' or $productType='Swaption' or $productType='Single Currency Basis Swap' or $productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
      <xsl:choose>
        <xsl:when test="$elementValue='CalculationPeriodStartDate'"/>
        <xsl:when test="$elementValue='CalculationPeriodEndDate'"/>
        <xsl:otherwise>
          <error>
            <context>
              <xsl:value-of select="$context"/>
            </context>
            <text>*** <xsl:value-of select="$errorText"/>
						</text>
          </error>
        </xsl:otherwise>
      </xsl:choose>
    </xsl:if>
    <xsl:if test="$productType='OIS'">
      <xsl:choose>
        <xsl:when test="$elementValue='CalculationPeriodEndDate'"/>
        <xsl:otherwise>
          <error>
            <context>
              <xsl:value-of select="$context"/>
            </context>
            <text>*** <xsl:value-of select="$errorText"/>
						</text>
          </error>
        </xsl:otherwise>
      </xsl:choose>
    </xsl:if>
  </xsl:template>
  <xsl:template name="isValidRollConvention">
    <xsl:param name="elementName"/>
    <xsl:param name="elementValue"/>
    <xsl:param name="testNumber"/>
    <xsl:param name="context"/>
    <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> for product type of '<xsl:value-of select="$productType"/>'. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
    <xsl:if test="not($productType='OIS')">
      <xsl:choose>
        <xsl:when test="$elementValue='NONE'"/>
        <xsl:when test="$elementValue='EOM'"/>
        <xsl:when test="$elementValue='IMM'"/>
        <xsl:when test="$elementValue='IMMAUD'"/>
        <xsl:when test="$elementValue='IMMCAD'"/>
        <xsl:when test="$elementValue='IMMNZD'"/>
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
        <xsl:otherwise>
          <error>
            <context>
              <xsl:value-of select="$context"/>
            </context>
            <text>*** <xsl:value-of select="$errorText"/>
						</text>
          </error>
        </xsl:otherwise>
      </xsl:choose>
    </xsl:if>
    <xsl:if test="$productType='OIS'">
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
        <xsl:otherwise>
          <error>
            <context>
              <xsl:value-of select="$context"/>
            </context>
            <text>*** <xsl:value-of select="$errorText"/>
						</text>
          </error>
        </xsl:otherwise>
      </xsl:choose>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:swbStubLength">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>]</xsl:variable>
    <xsl:call-template name="isValidStubLength">
      <xsl:with-param name="elementName">swbStubLength[<xsl:number value="position()"/>]</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="."/>
      </xsl:with-param>
      <xsl:with-param name="testNumber"/>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!-- test for valid href attribute -->
    <!-- for CapFloor trades, test that swbStubLength/@href references //FpML/trade//capFloor/capFloorStream/@id-->
    <xsl:variable name="href">
      <xsl:value-of select="@href"/>
    </xsl:variable>
    <xsl:choose>
      <xsl:when test="$productType='CapFloor'">
        <xsl:if test="not(//fpml:FpML/fpml:trade//fpml:capFloor/fpml:capFloorStream[@id=$href])">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** swbStubLength[<xsl:number value="position()"/>]/@href does not reference a valid //FpML/trade//capFloor/capFloorStream/@id. Value = '<xsl:value-of select="$href"/>'.</text>
          </error>
        </xsl:if>
      </xsl:when>
      <xsl:otherwise>
        <xsl:if test="not(//fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[@id=$href])">
          <error>
            <context>
              <xsl:value-of select="$newContext"/>
            </context>
            <text>*** swbStubLength[<xsl:number value="position()"/>]/@href does not reference a valid //FpML/trade//swap/swapStream/@id. Value = '<xsl:value-of select="$href"/>'.</text>
          </error>
        </xsl:if>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:template>
  <xsl:template name="isValidStubLength">
    <xsl:param name="elementName"/>
    <xsl:param name="elementValue"/>
    <xsl:param name="testNumber"/>
    <xsl:param name="context"/>
    <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
    <xsl:choose>
      <xsl:when test="$elementValue='Short'"/>
      <xsl:when test="$elementValue='Long'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$context"/>
          </context>
          <text>*** <xsl:value-of select="$errorText"/>
					</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:template>
  <xsl:template name="isValidTime">
    <xsl:param name="elementName"/>
    <xsl:param name="elementValue"/>
    <xsl:param name="testNumber"/>
    <xsl:param name="context"/>
    <xsl:variable name="errorText">Missing, empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
    <xsl:choose>
      <xsl:when test="$elementValue='00:00:00'"/>
      <xsl:when test="$elementValue='01:00:00'"/>
      <xsl:when test="$elementValue='02:00:00'"/>
      <xsl:when test="$elementValue='03:00:00'"/>
      <xsl:when test="$elementValue='04:00:00'"/>
      <xsl:when test="$elementValue='05:00:00'"/>
      <xsl:when test="$elementValue='06:00:00'"/>
      <xsl:when test="$elementValue='07:00:00'"/>
      <xsl:when test="$elementValue='08:00:00'"/>
      <xsl:when test="$elementValue='09:00:00'"/>
      <xsl:when test="$elementValue='09:30:00'"/>
      <xsl:when test="$elementValue='09:55:00'"/>
      <xsl:when test="$elementValue='10:00:00'"/>
      <xsl:when test="$elementValue='10:30:00'"/>
      <xsl:when test="$elementValue='11:00:00'"/>
      <xsl:when test="$elementValue='11:10:00'"/>
      <xsl:when test="$elementValue='11:15:00'"/>
      <xsl:when test="$elementValue='11:30:00'"/>
      <xsl:when test="$elementValue='11:40:00'"/>
      <xsl:when test="$elementValue='12:00:00'"/>
      <xsl:when test="$elementValue='12:10:00'"/>
      <xsl:when test="$elementValue='12:15:00'"/>
      <xsl:when test="$elementValue='12:30:00'"/>
      <xsl:when test="$elementValue='12:40:00'"/>
      <xsl:when test="$elementValue='13:00:00'"/>
      <xsl:when test="$elementValue='13:15:00'"/>
      <xsl:when test="$elementValue='13:30:00'"/>
      <xsl:when test="$elementValue='14:00:00'"/>
      <xsl:when test="$elementValue='14:15:00'"/>
      <xsl:when test="$elementValue='14:30:00'"/>
      <xsl:when test="$elementValue='14:45:00'"/>
      <xsl:when test="$elementValue='15:00:00'"/>
      <xsl:when test="$elementValue='15:15:00'"/>
      <xsl:when test="$elementValue='15:30:00'"/>
      <xsl:when test="$elementValue='16:00:00'"/>
      <xsl:when test="$elementValue='16:30:00'"/>
      <xsl:when test="$elementValue='17:00:00'"/>
      <xsl:when test="$elementValue='18:00:00'"/>
      <xsl:when test="$elementValue='19:00:00'"/>
      <xsl:when test="$elementValue='20:00:00'"/>
      <xsl:when test="$elementValue='21:00:00'"/>
      <xsl:when test="$elementValue='22:00:00'"/>
      <xsl:when test="$elementValue='23:00:00'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$context"/>
          </context>
          <text>*** <xsl:value-of select="$errorText"/>
					</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:template>
  <xsl:template name="isValid32nd">
    <xsl:param name="elementName"/>
    <xsl:param name="elementValue"/>
    <xsl:param name="testNumber"/>
    <xsl:param name="context"/>
    <xsl:variable name="errorText"> If swbBondPrice is equal to 'F128' two characters to right of fractional separator in <xsl:value-of select="$elementName"/> are not in range 00 - 31. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
    <xsl:choose>
      <xsl:when test="$elementValue='00'"/>
      <xsl:when test="$elementValue='01'"/>
      <xsl:when test="$elementValue='02'"/>
      <xsl:when test="$elementValue='03'"/>
      <xsl:when test="$elementValue='04'"/>
      <xsl:when test="$elementValue='05'"/>
      <xsl:when test="$elementValue='06'"/>
      <xsl:when test="$elementValue='07'"/>
      <xsl:when test="$elementValue='08'"/>
      <xsl:when test="$elementValue='09'"/>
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
      <xsl:when test="$elementValue='31'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$context"/>
          </context>
          <text>*** <xsl:value-of select="$errorText"/>
					</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:template>
  <xsl:template name="isValid128th">
    <xsl:param name="elementName"/>
    <xsl:param name="elementValue"/>
    <xsl:param name="testNumber"/>
    <xsl:param name="context"/>
    <xsl:variable name="errorText"> If swbBondPrice is equal to 'F128' third character to right of fractional separator in <xsl:value-of select="$elementName"/> must be '2', '+' or '6'. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
    <xsl:choose>
      <xsl:when test="$elementValue=''"/>
      <xsl:when test="$elementValue='2'"/>
      <xsl:when test="$elementValue='+'"/>
      <xsl:when test="$elementValue='6'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$context"/>
          </context>
          <text>*** <xsl:value-of select="$errorText"/>
					</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:template>
  <xsl:template name="isValidFuture">
    <xsl:param name="elementName"/>
    <xsl:param name="elementValue"/>
    <xsl:param name="testNumber"/>
    <xsl:param name="context"/>
    <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> for product type of '<xsl:value-of select="$productType"/>' when currency is '<xsl:value-of select="$tradeCurrency"/>'. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
    <xsl:choose>
      <xsl:when test="$tradeCurrency='EUR'">
        <xsl:choose>
          <xsl:when test="$elementValue='Bobl'"/>
          <xsl:when test="$elementValue='Bund'"/>
          <xsl:when test="$elementValue='Schatz'"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$context"/>
              </context>
              <text>*** <xsl:value-of select="$errorText"/>
							</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
      <xsl:when test="$tradeCurrency='CHF'">
        <xsl:choose>
          <xsl:when test="$elementValue='Bobl'"/>
          <xsl:when test="$elementValue='Bund'"/>
          <xsl:when test="$elementValue='Schatz'"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$context"/>
              </context>
              <text>*** <xsl:value-of select="$errorText"/>
							</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
      <xsl:when test="$tradeCurrency='GBP'">
        <xsl:choose>
          <xsl:when test="$elementValue='Gilt'"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$context"/>
              </context>
              <text>*** <xsl:value-of select="$errorText"/>
							</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
      <xsl:otherwise>    
    </xsl:otherwise>
    </xsl:choose>
  </xsl:template>
  <xsl:template name="isValidAveragingMethod">
    <xsl:param name="elementName"/>
    <xsl:param name="elementValue"/>
    <xsl:param name="testNumber"/>
    <xsl:param name="context"/>
    <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
    <xsl:choose>
      <xsl:when test="$elementValue='Weighted'"/>
      <xsl:when test="$elementValue='Unweighted'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$context"/>
          </context>
          <text>*** <xsl:value-of select="$errorText"/>
					</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:template>
  <xsl:template name="isValidNonDeliverableCurrency">
    <xsl:param name="elementName"/>
    <xsl:param name="elementValue"/>
    <xsl:param name="testNumber"/>
    <xsl:param name="context"/>
    <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> for Non-deliverable product type of '<xsl:value-of select="$productType"/>'. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
    <xsl:choose>
      <xsl:when test="$productType='SingleCurrencyInterestRateSwap'">
        <xsl:choose>
          <xsl:when test="$elementValue='BRL'"/>
          <xsl:when test="$elementValue='CLP'"/>
          <xsl:when test="$elementValue='CNY'"/>
          <xsl:when test="$elementValue='IDR'"/>
          <xsl:when test="$elementValue='INR'"/>
          <xsl:when test="$elementValue='KRW'"/>
          <xsl:when test="$elementValue='MYR'"/>
          <xsl:when test="$elementValue='PHP'"/>
          <xsl:when test="$elementValue='THB'"/>
          <xsl:when test="$elementValue='TWD'"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$context"/>
              </context>
              <text>*** <xsl:value-of select="$errorText"/>
							</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
      <xsl:when test="$productType='Swaption'">
        <xsl:choose>
          <xsl:when test="$elementValue='CNY'"/>
          <xsl:when test="$elementValue='INR'"/>
          <xsl:when test="$elementValue='KRW'"/>
          <xsl:when test="$elementValue='MYR'"/>
          <xsl:when test="$elementValue='THB'"/>
          <xsl:when test="$elementValue='TWD'"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$context"/>
              </context>
              <text>*** <xsl:value-of select="$errorText"/>
							</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
      <xsl:when test="$productType='OIS'">
        <xsl:choose>
          <xsl:when test="$elementValue='INR'"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$context"/>
              </context>
              <text>*** <xsl:value-of select="$errorText"/>
							</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
      <xsl:when test="$productType='Cross Currency Basis Swap' or $productType='Cross Currency IRS'">
        <xsl:choose>
          <xsl:when test="$elementValue='CNY'"/>
          <xsl:when test="$elementValue='IDR'"/>
          <xsl:when test="$elementValue='INR'"/>
          <xsl:when test="$elementValue='KRW'"/>
          <xsl:when test="$elementValue='MYR'"/>
          <xsl:when test="$elementValue='PHP'"/>
          <xsl:when test="$elementValue='THB'"/>
          <xsl:when test="$elementValue='TWD'"/>
          <xsl:otherwise>
            <error>
              <context>
                <xsl:value-of select="$context"/>
              </context>
              <text>*** <xsl:value-of select="$errorText"/>
							</text>
            </error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
    </xsl:choose>
  </xsl:template>
  <xsl:template name="isValidWeeklyRollConvention">
    <xsl:param name="elementName"/>
    <xsl:param name="elementValue"/>
    <xsl:param name="testNumber"/>
    <xsl:param name="context"/>
    <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
    <xsl:choose>
      <xsl:when test="$elementValue='MON'"/>
      <xsl:when test="$elementValue='TUE'"/>
      <xsl:when test="$elementValue='WED'"/>
      <xsl:when test="$elementValue='THU'"/>
      <xsl:when test="$elementValue='FRI'"/>
      <xsl:when test="$elementValue='SAT'"/>
      <xsl:when test="$elementValue='SUN'"/>
      <xsl:when test="$elementValue='TBILL'"/>
      <xsl:otherwise>
        <error>
          <context>
            <xsl:value-of select="$context"/>
          </context>
          <text>*** <xsl:value-of select="$errorText"/>
					</text>
        </error>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:template>
  <!--Mandatory clearing check begin here-->
  <xsl:template match="fpml:swbMandatoryClearing|fpml:swbMandatoryClearingNewNovatedTrade">
    <xsl:param name="context"/>
    <!--Test that swbMandatoryClearingIndicator, if present, is equal to 'true' or 'false'-->
    <xsl:if test="fpml:swbMandatoryClearingIndicator">
      <xsl:call-template name="isValidBoolean">
        <xsl:with-param name="elementName">swbMandatoryClearingIndicator</xsl:with-param>
        <xsl:with-param name="elementValue">
          <xsl:value-of select="fpml:swbMandatoryClearingIndicator"/>
        </xsl:with-param>
        <xsl:with-param name="testNumber"/>
        <xsl:with-param name="context">
          <xsl:value-of select="$context"/>
        </xsl:with-param>
      </xsl:call-template>
    </xsl:if>
    <!--
				<xsl:if test="fpml:swbPartyExemption/fpml:swbExemption">
			<xsl:call-template name="isValidBoolean">
				<xsl:with-param name="elementName">swbExemption</xsl:with-param>
				<xsl:with-param name="elementValue">
					<xsl:value-of select="fpml:swbExemption"/>
				</xsl:with-param>
				<xsl:with-param name="testNumber"/>
				<xsl:with-param name="context">
					<xsl:value-of select="$context"/>
				</xsl:with-param>
			</xsl:call-template>
		</xsl:if>
-->
    <!--test if /swbExemption provided, is true or false -->
    <xsl:for-each select="fpml:swbPartyExemption/fpml:swbExemption">
      <xsl:call-template name="isValidBoolean">
        <xsl:with-param name="elementName">swbExemption</xsl:with-param>
        <xsl:with-param name="elementValue">
          <xsl:value-of select="current()"/>
        </xsl:with-param>
        <xsl:with-param name="testNumber"/>
        <xsl:with-param name="context">
          <xsl:value-of select="$context"/>
        </xsl:with-param>
      </xsl:call-template>
    </xsl:for-each>
    <!-- test that when two parties are provided, they are different -->
    <xsl:if test="fpml:swbPartyExemption[position()=1]/fpml:swbPartyReference/@href = fpml:swbPartyExemption[position()=2]/fpml:swbPartyReference/@href">
      <error>
        <context>
          <xsl:value-of select="$context"/>
        </context>
        <text>*** swbPartyExemption cannot be provided twice for the same party for the same clearing jurisdiction</text>
      </error>
    </xsl:if>
    <xsl:if test="current()[fpml:swbJurisdiction/text()='JFSA'][fpml:swbSupervisoryBodyCategory]">
      <error>
        <context>
          <xsl:value-of select="$context"/>
        </context>
        <text>*** swbSupervisoryBodyCategory not supported for JFSA clearing</text>
      </error>
    </xsl:if>
    <xsl:if test="current()[fpml:swbJurisdiction/text()='JFSA'][fpml:swbPartyExemption]">
      <error>
        <context>
          <xsl:value-of select="$context"/>
        </context>
        <text>*** swbPartyExemption cannot be provided for JFSA</text>
      </error>
    </xsl:if>
    <!-- check jurisdiction is in permitted list ';JFSA;DoddFrank;' where each jurisdiction is added as ';Jurisdiction;' -->
    <xsl:if test="not(contains(';JFSA;DoddFrank;', concat(';', fpml:swbJurisdiction/text(),';')))">
      <error>
        <context>
          <xsl:value-of select="$context"/>
        </context>
        <text>*** swbJurisdiction not in supported list for clearing. Value:'<xsl:value-of select="fpml:Jurisdiction"/>'.</text>
      </error>
    </xsl:if>
    <xsl:if test="current()[fpml:swbJurisdiction/text()='DoddFrank'][not(fpml:swbSupervisoryBodyCategory='BroadBased')]">
      <error>
        <context>
          <xsl:value-of select="$context"/>
        </context>
        <text>*** Invalid value: swbSupervisoryBodyCategory not in supported list. Value='<xsl:value-of select="fpml:swbSupervisoryBodyCategory/text()"/>'.</text>
      </error>
    </xsl:if>
    <!-- mandatory clearing structure is correct for the regime, now for regime specific (JFSA) tests -->
    <xsl:choose>
      <xsl:when test="current()[fpml:swbJurisdiction/text()='JFSA']">
        <!-- test that instance has parentnode  in swbTradeHeader -->
        <xsl:if test="not(parent::node()[local-name()='swbTradeHeader'])">
          <error>
            <context>
              <xsl:value-of select="$context"/>
            </context>
            <text>*** Mandatory Clearing details cannot be specified in this context for JFSA</text>
          </error>
        </xsl:if>
        <xsl:variable name="MandatoryClearingIndicator">
          <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails/fpml:swbExtendedTradeDetails/fpml:swbTradeHeader/fpml:swbMandatoryClearing/fpml:swbMandatoryClearingIndicator"/>
        </xsl:variable>
        <xsl:if test="$productType='IRS'">
          <xsl:variable name="floatingRateIndex">
            <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails//fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:floatingRateIndex"/>
          </xsl:variable>
          <xsl:variable name="FloatingRollFreq">
            <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails//fpml:FpML/fpml:trade//fpml:swap/fpml:swbapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:periodMultiplier"/>
            <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails//fpml:FpML/fpml:trade//fpml:swap/fpml:swbapStream[position()=$floatingLeg]/fpml:calculationPeriodDates/fpml:calculationPeriodFrequency/fpml:period"/>
          </xsl:variable>
          <xsl:if test="($MandatoryClearingIndicator='true' or $MandatoryClearingIndicator='false') and $productType='IRS'">
            <xsl:if test="not($productType='IRS' and $tradeCurrency='JPY' and $floatingRateIndex='JPY-LIBOR-BBA' and ($FloatingRollFreq='3M' or $FloatingRollFreq='6M') )">
              <error>
                <context>
                  <xsl:value-of select="$context"/>
                </context>
                <text>*** For JFSA, swbMandatoryClearingIndicator can only be set for an IRS where the trade currency is JPY, Floating Rate Index is JPY-LIBOR-BBA and the Floating Roll Frequency is either 3M or 6M</text>
              </error>
            </xsl:if>
          </xsl:if>
        </xsl:if>
        <xsl:if test="$productType='Single Currency Basis swap'">
          <xsl:variable name="floatingRateIndex1">
            <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails//fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:floatingRateIndex"/>
          </xsl:variable>
          <xsl:variable name="floatingRateIndex2">
            <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails//fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:floatingRateIndex"/>
          </xsl:variable>
          <xsl:variable name="DesignatedMaturity1">
            <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails//fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:indexTenor/fpml:periodMultiplier"/>
            <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails//fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:indexTenor/fpml:period"/>
          </xsl:variable>
          <xsl:variable name="DesignatedMaturity2">
            <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails//fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:indexTenor/fpml:periodMultiplier"/>
            <xsl:value-of select="/fpml:SWBML/fpml:swbStructuredTradeDetails//fpml:FpML/fpml:trade//fpml:swap/fpml:swapStream[position()=$floatingLeg2]/fpml:calculationPeriodAmount/fpml:calculation/fpml:floatingRateCalculation/fpml:indexTenor/fpml:period"/>
          </xsl:variable>
          <xsl:if test="($MandatoryClearingIndicator='true' or $MandatoryClearingIndicator='false') and $productType='Single Currency Basis Swap'">
            <xsl:if test="not($productType='Single Currency Basis Swap' and $tradeCurrency='JPY' and $floatingRateIndex1='JPY-LIBOR-BBA' and $floatingRateIndex2='JPY-LIBOR-BBA' and ($DesignatedMaturity1='3M' or $DesignatedMaturity1='6M') and ($DesignatedMaturity2='3M' or $DesignatedMaturity2='6M'))">
              <error>
                <context>
                  <xsl:value-of select="$context"/>
                </context>
                <text>*** For JFSA, swbMandatoryClearingIndicator can only be set for a Single Currency Basis swap where the trade currency is JPY, Floating Rate Index 1 is JPY-LIBOR-BBA, Floating Rate Index 2 is JPY-LIBOR-BBA, Designated Maturity 1 is either 3M or 6M and Designated Maturity 2 is either 3M or 6M</text>
              </error>
            </xsl:if>
          </xsl:if>
        </xsl:if>
      </xsl:when>
      <!-- general case - DoddFrank/CFTC -->
      <xsl:otherwise>
        <xsl:if test="parent::node()[local-name()='swbTradeHeader']">
          <!-- check that if reporting value for MC is also present, that they match -->
          <xsl:if test="/fpml:SWBML/fpml:swbTradeEventReportingDetails/fpml:swbReportingRegimeInformation[fpml:swbJurisdiction/text()=current()/fpml:swbJurisdiction/text()]/fpml:swbMandatoryClearingIndicator">
            <xsl:if test="not(/fpml:SWBML/fpml:swbTradeEventReportingDetails/fpml:swbReportingRegimeInformation[fpml:swbJurisdiction/text()=current()/fpml:swbJurisdiction/text()]/fpml:swbMandatoryClearingIndicator = current()/fpml:swbMandatoryClearingIndicator)">
              <error>
                <context>
                  <xsl:value-of select="$context"/>
                </context>
                <text>*** Different values have been specified for swbMandatoryClearingIndicator in reporting and clearing sections for jurisdiction '<xsl:value-of select="fpml:Jurisdiction"/>'.</text>
              </error>
            </xsl:if>
          </xsl:if>
        </xsl:if>
      </xsl:otherwise>
    </xsl:choose>
    <!-- Check that swbInterAffiliateExemption is only included under CFTC -->
    <xsl:if test="current()[fpml:swbInterAffiliateExemption]">
      <xsl:if test="not(current()[fpml:swbJurisdiction/text()='DoddFrank'])">
        <xsl:if test="not(current()[fpml:swbSupervisoryBodyCategory/text()='BroadBased'])">
          <error>
            <context>
              <xsl:value-of select="$context"/>
            </context>
            <text>*** May only provide a value for swbInterAffiliateExemption under CFTC (swbJurisdiction='DoddFrank' and swbSupervisoryBodyCategory='BroadBased'), value of '<xsl:value-of select="fpml:swbInterAffiliateExemption"/>' has been provided under jurisdiction '<xsl:value-of select="fpml:swbJurisdiction"/>'.</text>
          </error>
        </xsl:if>
      </xsl:if>
    </xsl:if>
  </xsl:template>
  <xsl:template match="fpml:swbBusinessConductDetails">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <xsl:apply-templates select="fpml:swbMidMarketPrice">
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:apply-templates>
  </xsl:template>
  <xsl:template match="fpml:swbMidMarketPrice">
    <xsl:param name="context"/>
    <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
    <!-- Check that Mid Market Price Type is one the values specified in Scheme-->
    <xsl:if test="fpml:swbUnit">
      <xsl:choose>
        <xsl:when test="fpml:swbUnit/text()='Price'"/>
        <xsl:when test="fpml:swbUnit/text()='BasisPoints'"/>
        <xsl:when test="fpml:swbUnit/text()='Percentage'"/>
        <xsl:when test="fpml:swbUnit/text()='Level'"/>
        <xsl:otherwise>
          <error>
            <context>
              <xsl:value-of select="$context"/>
            </context>
            <text>*** Invalid value submitted for <xsl:value-of select="local-name()"/>/fpml:swbUnit Value = '<xsl:value-of select="fpml:swbUnit/text()"/>'.</text>
          </error>
        </xsl:otherwise>
      </xsl:choose>
    </xsl:if>
    <!-- Check that Mid Market Price amount is valid-->
    <xsl:if test=" fpml:swbAmount and (string(number(fpml:swbAmount/text())) ='NaN' or contains(fpml:swbAmount/text(),'e') or  contains(fpml:swbAmount/text(),'E'))">
      <error>
        <context>
          <xsl:value-of select="$context"/>
        </context>
        <text>*** Invalid value submitted for <xsl:value-of select="local-name()"/>/swbAmount Value = '<xsl:value-of select="fpml:swbAmount/text()"/>'.</text>
      </error>
    </xsl:if>
    <!-- Check that Mid Market Price amount is valid-->
    <xsl:call-template name="isValidMidMarketAmount">
      <xsl:with-param name="elementName">fpml:swbAmount</xsl:with-param>
      <xsl:with-param name="elementValue">
        <xsl:value-of select="fpml:swbAmount"/>
      </xsl:with-param>
      <xsl:with-param name="minIncl">-9999999999.99999999</xsl:with-param>
      <xsl:with-param name="maxIncl">9999999999.99999999</xsl:with-param>
      <xsl:with-param name="maxDecs">8</xsl:with-param>
      <xsl:with-param name="context">
        <xsl:value-of select="$newContext"/>
      </xsl:with-param>
    </xsl:call-template>
    <!-- Check that Mid Market Price type is specified when Currency & Amount are not null-->
    <xsl:if test="not(string-length(fpml:swbUnit) &gt; 0) and (fpml:swbCurrency or fpml:swbAmount)">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>***Mid-Market Price Type is required.</text>
      </error>
    </xsl:if>
    <!--Check that Mid Market Price value is specified when Type is not null-->
    <xsl:if test="string-length(fpml:swbUnit) &gt; 0 and not (fpml:swbCurrency) and not (fpml:swbAmount)">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>***Mid-Market Price Value is required.</text>
      </error>
    </xsl:if>
    <!-- Check that Mid Market Price value is specified when Type and Currency are not null-->
    <xsl:if test="fpml:swbUnit/text() = 'Price' and  fpml:swbCurrency and not(fpml:swbAmount)">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>***Mid-Market Price Value is required.</text>
      </error>
    </xsl:if>
    <!--Check that Mid Market Price currency is not specified when type is not 'Price'-->
    <xsl:if test="not(fpml:swbUnit/text() = 'Price') and string-length(fpml:swbUnit) &gt; 0 and string-length(fpml:swbCurrency) &gt; 0">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>***Mid-Market Price Currency not allowed for type.</text>
      </error>
    </xsl:if>
    <!--Check that Mid Market Price currency is specified when type is 'Price'-->
    <xsl:if test=" fpml:swbUnit/text()= 'Price' and fpml:swbAmount and not(string-length(fpml:swbCurrency) &gt; 0)">
      <error>
        <context>
          <xsl:value-of select="$newContext"/>
        </context>
        <text>***Mid-Market Price currency cannot be blank.</text>
      </error>
    </xsl:if>
  </xsl:template>
  <xsl:template name="isValidMidMarketAmount">
    <xsl:param name="elementName"/>
    <xsl:param name="elementValue"/>
    <xsl:param name="minIncl"/>
    <xsl:param name="maxIncl"/>
    <xsl:param name="maxDecs"/>
    <xsl:param name="context"/>
    <xsl:if test="string(number($elementValue)) and (string(number($elementValue)) !='NaN' and not(contains($elementValue,'e')) and    not(contains($elementValue,'E')))">
      <xsl:if test="number($elementValue) &lt; $minIncl or number($elementValue) &gt; $maxIncl">
        <error>
          <context>
            <xsl:value-of select="$context"/>
          </context>
          <text>*** <xsl:value-of select="$elementName"/> is outside allowable range; minIncl=<xsl:value-of select="$minIncl"/>, maxIncl=<xsl:value-of select="$maxIncl"/>. Value = '<xsl:value-of select="$elementValue"/>'.</text>
        </error>
      </xsl:if>
    </xsl:if>
    <xsl:if test="string-length(substring-after($elementValue,'.')) &gt; $maxDecs">
      <error>
        <context>
          <xsl:value-of select="$context"/>
        </context>
        <text>*** <xsl:value-of select="$elementName"/> has too many decimal places; maxDecs=<xsl:value-of select="$maxDecs"/>. Value = '<xsl:value-of select="$elementValue"/>'.</text>
      </error>
    </xsl:if>
  </xsl:template>
</xsl:stylesheet>
