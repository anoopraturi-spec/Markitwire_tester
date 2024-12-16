<?xml version="1.0" ?>
<xsl:stylesheet xmlns:xsl="http://www.w3.org/1999/XSL/Transform" version="1.0">


<xsl:variable name="version">
  <xsl:value-of select="/SWDMLTrade/@version"/>
</xsl:variable>

<xsl:variable name="productType">
  <xsl:choose>
    <xsl:when test="/SWDMLTrade[ProductType='Single Currency Interest Rate Swap']">IRS</xsl:when>
    <xsl:otherwise><xsl:value-of select="/SWDMLTrade/ProductType"/></xsl:otherwise>
  </xsl:choose>
</xsl:variable>


<xsl:variable name="SWDMLVersion">
  <xsl:value-of select="/SWDMLTrade/SWDMLVersion"/>
</xsl:variable>

<xsl:template match="SWDMLTrade">
  <xsl:variable name="newContext">In <xsl:value-of select="local-name()"/></xsl:variable>

  <results version="1.0">


  <!--Test that SWDMLTrade version attribute contains the value 1-0 -->
  <xsl:if test="not($version='1-0')">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Missing or invalid version attribute. Value = '<xsl:value-of select="$version"/>'.</text></error>
  </xsl:if>
      

  <!--Test that SWDMLVersion contains the value 'Match' (rather than 3-0) -->
  <xsl:if test="not($SWDMLVersion='Match')">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Missing or invalid SWDMLVersion attribute. Value = '<xsl:value-of select="$SWDMLVersion"/>'.</text></error>
  </xsl:if>
     

  <!--Test that ShortFormInput contains the value true or false -->
  <xsl:call-template name="isValidBoolean">
    <xsl:with-param name="elementName">ShortFormInput</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="ShortFormInput"/></xsl:with-param>
    <xsl:with-param name="testNumber"></xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>

<!--Test that ProductType contains the value 'Single Currency Interest Rate Swap', 'OIS', or 'FRA'-->
  <xsl:call-template name="isValidCSVProductType">
    <xsl:with-param name="elementName">ProductType</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="ProductType"/></xsl:with-param>
    <xsl:with-param name="testNumber"></xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>

<!--REMOVED For 'Single Currency Interest Rate Swap' Test that ParticipantSupplement contains the value 'Fannie Mae' or blank-->


<!--Test that that  ConditionPrecedentBondMaturity <> blank ConditionPrecedentBondId  is valid  value If  ParticipantSupplement='Fannie Mae' and ProductType='Single Currency Interest Rate Swap' or 'Swaption'   -->
  <xsl:if test="$productType='IRS' or $productType='Swaption'">
    <xsl:if test="/SWDMLTrade[ParticipantSupplement='Fannie Mae']">
      <xsl:if test="/SWDMLTrade[ConditionPrecedentBondId=''] and /SWDMLTrade[ConditionPrecedentBondMaturity !='']">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Missing or invalid terms in ConditionPrecedentBondId . Value = '<xsl:value-of select="/SWDMLTrade/ConditionPrecedentBondId"/>'.</text></error>
      </xsl:if>
      <xsl:if test="/SWDMLTrade[ConditionPrecedentBondId !=''] and /SWDMLTrade[ConditionPrecedentBondMaturity='']">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Missing or invalid terms in ConditionPrecedentBondMaturity . Value = '<xsl:value-of select="/SWDMLTrade/ConditionPrecedentBondMaturity"/>'.</text></error>
      </xsl:if>
      <xsl:if test="not(/SWDMLTrade[ConditionPrecedentBondMaturity=''])">
        <xsl:call-template name="isValidCSVDate">
          <xsl:with-param name="elementName">ConditionPrecedentBondMaturity</xsl:with-param>
          <xsl:with-param name="elementValue"><xsl:value-of select="ConditionPrecedentBondMaturity"/></xsl:with-param>
          <xsl:with-param name="testNumber"></xsl:with-param>
          <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
        </xsl:call-template>
      </xsl:if>
    </xsl:if>
  </xsl:if>
  
<!--Test that AllocatedTrade contains the value 'true' or 'false' -->
  <xsl:call-template name="isValidBoolean">
    <xsl:with-param name="elementName">AllocatedTrade</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="AllocatedTrade"/></xsl:with-param>
    <xsl:with-param name="testNumber"></xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>
  
<!--Check out allocations if present -->
  <xsl:if test="AllocatedTrade='true'">
    <xsl:apply-templates select="Allocation">
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:apply-templates> 
  </xsl:if>

<!--Test that PrimeBrokerTrade contains the value false or blank -->
  <xsl:if test="not(PrimeBrokerTrade='') and not(PrimeBrokerTrade='false')">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Invalid PrimeBrokerTrade content, must be blank or false. Value = '<xsl:value-of select="PrimeBrokerTrade"/>'.</text></error>
  </xsl:if>

<!--Test that PartyAId is NOT blank -->
  <xsl:call-template name="isValidCSVNotBlank">
    <xsl:with-param name="elementName">PartyAId</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="PartyAId"/></xsl:with-param>
    <xsl:with-param name="testNumber"></xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>

<!--Test that PartyBId is NOT blank -->
  <xsl:call-template name="isValidCSVNotBlank">
    <xsl:with-param name="elementName">PartyBId</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="PartyBId"/></xsl:with-param>
    <xsl:with-param name="testNumber"></xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>



<!--Test that PartyCId is blank -->
  <xsl:call-template name="isValidCSVBlank">
    <xsl:with-param name="elementName">PartyCId</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="PartyCId"/></xsl:with-param>
    <xsl:with-param name="testNumber"></xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>

<!--Test that PartyDId is blank -->
  <xsl:call-template name="isValidCSVBlank">
    <xsl:with-param name="elementName">PartyDId</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="PartyDId"/></xsl:with-param>
    <xsl:with-param name="testNumber"></xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>

<!--Test that DirectionA contains the value 'Pay' or 'Rec' if ProducType='Single Currency Interest Rate Swap'  or 'OIS' -->
  <xsl:if test="$productType='IRS' or $productType='OIS'">
    <xsl:if test="not(DirectionA='Pay') and not(DirectionA='Rec')">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** Invalid DirectionA content, must be Pay or Rec. Value = '<xsl:value-of select="DirectionA"/>'.</text></error>
    </xsl:if>
  </xsl:if>

<!--Test that DirectionA contains the value 'Buyer' or 'Sell' if ProducType='FRA' or 'Swaption'-->
  <xsl:if test="$productType='FRA'or $productType='Swaption'">
    <xsl:if test="not(DirectionA='Buy') and not(DirectionA='Sell')">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** Invalid DirectionA content, must be Buy or Sell. Value = '<xsl:value-of select="DirectionA"/>'.</text></error>
     </xsl:if>
   </xsl:if>


<!--Test that TradeDate is a valid date (Tests for other dates relative to TradeDate will be later on) -->
  <xsl:call-template name="isValidCSVDate">
    <xsl:with-param name="elementName">TradeDate</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="TradeDate"/></xsl:with-param>
    <xsl:with-param name="testNumber"></xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>

<!--Test that StartDateTenor  contains a valid tenor if ShortFormInput ='true', and ProductType='FRA' -->
  <xsl:if test="$productType='FRA' and ShortFormInput='true'">
    <xsl:call-template name="isValidCSVTenor">
      <xsl:with-param name="elementName">StartDateTenor</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="StartDateTenor"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>

<!--Test that EndDateTenor contains a valid tenor if ShortFormInput ='true', and ProductType='FRA' -->
  <xsl:if test="$productType='FRA' and ShortFormInput='true'">
    <xsl:call-template name="isValidCSVTenor">
      <xsl:with-param name="elementName">EndDateTenor</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="EndDateTenor"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>

<!--Removed: Test that StartDateDay contains a FRA roll convention that includes Spot as a possible value if ShortFormInput ='true', and ProductType='FRA' -->

<!--Test that Tenor contains a valid tenor if ProductType ='Single Currency Interest Rate Swap'  or 'OIS' or 'Swaption' -->
  <xsl:if test="$productType='IRS' or $productType='Swaption' or $productType='OIS'">
    <xsl:call-template name="isValidCSVTenor">
      <xsl:with-param name="elementName">Tenor</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="Tenor"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>

<!--Test that StartDate is a valid date and DO NOT TEST StartDate >= TradeDate if ShortFormInput='false' and ProductType= 'Single Currency Interest Rate Swap' or 'OIS' or 'Swaption'-->
  <xsl:if test="ShortFormInput='false' and ($productType='IRS' or $productType='Swaption' or $productType='OIS')">
    <xsl:call-template name="isValidCSVDate">
      <xsl:with-param name="elementName">StartDate</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="StartDate"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>


<!--Test for valid StartDate month if RollsType is equal to 'IMM'-->
    <xsl:if test="RollsType='IMM'">
      <xsl:call-template name="isValidCSVIMMMonth">
        <xsl:with-param name="elementName">StartDate</xsl:with-param>
        <xsl:with-param name="elementValue"><xsl:value-of select="StartDate"/></xsl:with-param>
        <xsl:with-param name="testNumber"></xsl:with-param>
        <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
      </xsl:call-template>
    </xsl:if>

  </xsl:if>
    

<!-- Test that FirstFixedPeriodStartDate is a valid date or blank, If not blank that ProductType='Single Currency Interest Rate Swap' or 'Swaption'  -->
  <xsl:if test="FirstFixedPeriodStartDate != ''">
    <xsl:if test="ShortFormInput='false' and ($productType='IRS' or $productType='Swaption')">
      <xsl:call-template name="isValidCSVDate">
        <xsl:with-param name="elementName">FirstFixedPeriodStartDate</xsl:with-param>
        <xsl:with-param name="elementValue"><xsl:value-of select="FirstFixedPeriodStartDate"/></xsl:with-param>
        <xsl:with-param name="testNumber"></xsl:with-param>
        <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
    </xsl:if>
  </xsl:if>
    

<!-- Test that FirstFloatPeriodStartDate is a valid date or blank, If not blank that ProductType='Single Currency Interest Rate Swap' or 'Swaption'  -->
  <xsl:if test="FirstFloatPeriodStartDate != ''">
    <xsl:if test="ShortFormInput='false' and ($productType='IRS' or $productType='Swaption')">
      <xsl:call-template name="isValidCSVDate">
        <xsl:with-param name="elementName">FirstFloatPeriodStartDate</xsl:with-param>
        <xsl:with-param name="elementValue"><xsl:value-of select="FirstFloatPeriodStartDate"/></xsl:with-param>
        <xsl:with-param name="testNumber"></xsl:with-param>
        <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
    </xsl:if>
  </xsl:if>

<!-- Test that EndDate is a valid date and EndDate >= StartDate if ShortFormInput='false' and ProductType= 'Single Currency Interest Rate Swap' or 'OIS' or 'Swaption' -->
  <xsl:if test="ShortFormInput='false' and ($productType='IRS' or $productType='Swaption' or $productType='OIS')">
    <xsl:call-template name="isValidCSVDate">
      <xsl:with-param name="elementName">EndDate</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="EndDate"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
    <xsl:call-template name="compareTwoCSVDates">
      <xsl:with-param name="elementName1">EndDate</xsl:with-param>
      <xsl:with-param name="elementValue1"><xsl:value-of select="EndDate"/></xsl:with-param>
      <xsl:with-param name="elementName2">StartDate</xsl:with-param>
      <xsl:with-param name="elementValue2"><xsl:value-of select="StartDate"/></xsl:with-param>
      <xsl:with-param name="operator"><xsl:value-of select="'greaterOrEqual'"/></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
    
<!--Test for valid StartDate month if RollsType is equal to 'IMM'-->
    <xsl:if test="RollsType='IMM'">
      <xsl:call-template name="isValidCSVIMMMonth">
        <xsl:with-param name="elementName">EndDate</xsl:with-param>
        <xsl:with-param name="elementValue"><xsl:value-of select="EndDate"/></xsl:with-param>
        <xsl:with-param name="testNumber"></xsl:with-param>
        <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
      </xsl:call-template>
    </xsl:if>
    
  </xsl:if>

<!--Test that FixedPaymentFreq is a valid tenor if ShortFormInput='false' and ProductType= 'Single Currency Interest Rate Swap' or 'OIS' or 'Swaption' -->
  <xsl:if test="ShortFormInput='false' and ($productType='IRS' or $productType='Swaption' or $productType='OIS')">
    <xsl:call-template name="isValidCSVTenor">
      <xsl:with-param name="elementName">FixedPaymentFreq</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="FixedPaymentFreq"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>

 
<!--Test that FloatPaymentFreq is a valid tenor if ShortFormInput='false' and ProductType= 'Single Currency Interest Rate Swap' or 'OIS' or 'Swaption' -->
  <xsl:if test="ShortFormInput='false' and ($productType='IRS' or $productType='Swaption' or $productType='OIS')">
    <xsl:call-template name="isValidCSVTenor">
      <xsl:with-param name="elementName">FloatPaymentFreq</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="FloatPaymentFreq"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>

<!--Test that it is a valid tenor if ShortFormInput='false' and ProductType= 'Single Currency Interest Rate Swap' or 'OIS' or 'Swaption' -->
  <xsl:if test="ShortFormInput='false' and ($productType='IRS' or $productType='Swaption' or $productType='OIS')">
    <xsl:call-template name="isValidCSVTenor">
      <xsl:with-param name="elementName">FloatRollFreq</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="FloatPaymentFreq"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>
 

<!--Test that RollsType is a value of 'Standard; or 'IMM' if ShortFormInput='false' and ProductType= 'Single Currency Interest Rate Swap' or 'OIS' or 'Swaption' -->
  <xsl:if test="$productType='IRS' or $productType='Swaption' or $productType='OIS'">
    <xsl:call-template name="isValidCSVRollsType">
      <xsl:with-param name="elementName">RollsType</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="RollsType"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>


<!--Test that RollDay is a value 1-31 or 'IMM' if ShortFormInput='false' and ProductType= 'Single Currency Interest Rate Swap' or 'OIS' or 'Swaption' -->
  <xsl:if test="ShortFormInput='false' and ($productType='IRS' or $productType='Swaption' or $productType='OIS')">
    <xsl:call-template name="isValidCSVRollConvention">
      <xsl:with-param name="elementName">RollDay</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="RollDay"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>

<!--Test that MonthEndRolls has a value of 'true' or 'false'. If ProductType='Single Currency Interest Rate Swap' and 'OIS' or 'Swaption' -->
  <xsl:if test="($productType='IRS' or $productType='Swaption' or $productType='OIS')">
    <xsl:call-template name="isValidBoolean">
      <xsl:with-param name="elementName">MonthEndRolls</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="MonthEndRolls"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>
    
<!--Test that fixedRate is a valid number and in the range 0 to 9.99999999-->
  <xsl:call-template name="isValidNumber">
    <xsl:with-param name="elementName">FixedRate</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="FixedRate"/></xsl:with-param>
    <xsl:with-param name="minIncl">0</xsl:with-param>
    <xsl:with-param name="maxIncl">9.99999999</xsl:with-param>
    <xsl:with-param name="maxDecs">8</xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>
   
<!-- Test that Currency is a valid currency for the product --> 
  <xsl:call-template name="isValidCurrency">
    <xsl:with-param name="elementName">Currency</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="Currency"/></xsl:with-param>
    <xsl:with-param name="testNumber"></xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>
  <!--Test that trade currency is supported for IMM rolls if RollsType is equal to 'IMM'-->
  <xsl:if test="RollsType='IMM'">
    <xsl:call-template name="isValidIMMCurrency">
      <xsl:with-param name="elementName">Currency</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="Currency"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>

<!--Test that Notional is a valid number and in the range 0.01 to 3999999999999.99 --> 
  <xsl:call-template name="isValidNumber">
    <xsl:with-param name="elementName">Notional</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="Notional"/></xsl:with-param>
    <xsl:with-param name="minIncl">0.01</xsl:with-param>
    <xsl:with-param name="maxIncl">3999999999999.99</xsl:with-param>
    <xsl:with-param name="maxDecs">2</xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>

<!--Test that FixedDayBasis has a valid daycount basis if ShortFormInput='false' and ProductType= 'Single Currency Interest Rate Swap' or 'OIS' or 'Swaption'-->
  <xsl:if test="ShortFormInput='false' and ($productType='IRS' or $productType='Swaption' or $productType='OIS')">
    <xsl:call-template name="isValidDayCountFraction">
      <xsl:with-param name="elementName">FixedDayBasis</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="FixedDayBasis"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>

<!--Test that FloatDayBasis has a valid daycount basis if ShortFormInput='false' and ProductType= 'Single Currency Interest Rate Swap' or 'OIS' and 'FRA' or 'Swaption' -->
  <xsl:if test="ShortFormInput='false' and ($productType='IRS' or $productType='Swaption' or $productType='OIS')">
    <xsl:call-template name="isValidDayCountFraction">
      <xsl:with-param name="elementName">FloatDayBasis</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="FloatDayBasis"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>



<!--Test that FixedConvention has a valid day convention. Test that it is populated for Longform 'Single Currency Interest Rate Swap' and 'OIS' or 'Swaption' -->
  <xsl:if test="ShortFormInput='false' and ($productType='IRS' or $productType='Swaption' or $productType='OIS')">
    <xsl:call-template name="isValidCSVBusinessDayConvention">
      <xsl:with-param name="elementName">FixedConvention</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="FixedConvention"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>

<!--Test that FixedTerminationDateConvention has a valid day convention. Test that it is populated for Longform 'Single Currency Interest Rate Swap' and 'OIS' or 'Swaption' -->
  <xsl:if test="ShortFormInput='false' and ($productType='IRS' or $productType='Swaption' or $productType='OIS')">
    <xsl:call-template name="isValidCSVBusinessDayConvention">
      <xsl:with-param name="elementName">FixedTerminationDateConvention</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="FixedTerminationDateConvention"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>     

<!--Test that FloatConvention has a valid day convention if ShortFormInput='false' and ProductType= 'Single Currency Interest Rate Swap' or 'OIS' or 'FRA' or 'Swaption'-->
  <xsl:if test="ShortFormInput='false' and ($productType='IRS' or $productType='Swaption' or $productType='OIS' or $productType='FRA')">
    <xsl:call-template name="isValidCSVBusinessDayConvention">
      <xsl:with-param name="elementName">FloatConvention</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="FloatConvention"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>
  
  <!--Test that FloatTerminationDateConvention has a valid day convention if ShortFormInput='false' and ProductType= 'Single Currency Interest Rate Swap' or 'OIS' or 'Swaption'-->
  <xsl:if test="ShortFormInput='false' and ($productType='IRS' or $productType='Swaption' or $productType='OIS')">
    <xsl:call-template name="isValidCSVBusinessDayConvention">
      <xsl:with-param name="elementName">FloatTerminationDateConvention</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="FloatTerminationDateConvention"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>

<!--Test for empty FloatingRateIndex if ShortFormInput='false' -->
<!--Test that floatingRateIndex, if present is valid for trade currency--> 
  <xsl:if test="ShortFormInput='false'">
    <xsl:if test="FloatingRateIndex=''">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** Invalid FloatingRateIndex content, must NOT be blank. Value = '<xsl:value-of select="FloatingRateIndex"/>'.</text></error>
    </xsl:if>

    <xsl:if test="Currency != 'PLN'">
      <xsl:if test="Currency != substring(FloatingRateIndex,1,3)">
        <error><context><xsl:value-of select="$newContext"/></context><text>*** floatingRateIndex value of '<xsl:value-of select="FloatingRateIndex"/>' is not valid for trade currency of '<xsl:value-of select="Currency"/>'.</text></error>
      </xsl:if>
    </xsl:if>
    
  </xsl:if>

<!-- Test that IndexTenor1 has a valid tenor and that it is not populated if ShortFormInput='true' or ProductType='OIS' or 'Swaption'--> 
  <xsl:if test="ShortFormInput='false'and ($productType='IRS' or $productType='Swaption')and not(IndexTenor1='')">
    <xsl:call-template name="isValidCSVTenor">
      <xsl:with-param name="elementName">IndexTenor1</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="IndexTenor1"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>
  <xsl:if test="ShortFormInput='true' and not(IndexTenor1='')">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Invalid IndexTenor1 content, must NOT be populated for ShortForm. Value = '<xsl:value-of select="IndexTenor1"/>'.</text></error>
  </xsl:if>
  <xsl:if test="not(IndexTenor1='') and $productType='OIS'">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Invalid IndexTenor1 content, must NOT be populated ProductType OIS. Value = '<xsl:value-of select="IndexTenor1"/>'.</text></error>
  </xsl:if>


<!--Test that LinearInterpolation contains the values 'true' or 'false' (assume blank=false) -->
  <xsl:if test="not(LinearInterpolation) !='' and ShortFormInput='false' and ($productType='IRS' or $productType='Swaption')">
    <xsl:call-template name="isValidBoolean">
      <xsl:with-param name="elementName">LinearInterpolation</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="LinearInterpolation"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>
     

<!--Test IndexTenor2 contains a valid tenor if LinearInterpolation='true' -->
  <xsl:if test="LinearInterpolation='true' and ShortFormInput='false' and ($productType='IRS' or $productType='Swaption')">
    <xsl:call-template name="isValidCSVTenor">
      <xsl:with-param name="elementName">IndexTenor2</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="IndexTenor2"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>

<!-- Test that SpreadOverIndex if not blank is a valid number and in the range -0.0999999 to 0.0999999 for longform IRS and Swaption-->
  <xsl:if test="ShortFormInput='false' and ($productType='IRS' or $productType='Swaption') and not(SpreadOverIndex='')">
    <xsl:call-template name="isValidNumber">
      <xsl:with-param name="elementName">SpreadOverIndex</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="SpreadOverIndex"/></xsl:with-param>
      <xsl:with-param name="minIncl">-0.0999999</xsl:with-param>
      <xsl:with-param name="maxIncl">0.0999999</xsl:with-param>
      <xsl:with-param name="maxDecs">7</xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>


<!-- Test that FirstFixingRate is a valid number and in the range -9.9999999 to 9.9999999 or blank if FirstFixingDifferent=true -->
  <xsl:if test="FirstFixingDifferent='true' and ($productType='IRS' or $productType='Swaption')">
    <xsl:call-template name="isValidNumber">
      <xsl:with-param name="elementName">FirstFixingRate</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="FirstFixingRate"/></xsl:with-param>
      <xsl:with-param name="minIncl">-9.9999999</xsl:with-param>
      <xsl:with-param name="maxIncl">9.9999999</xsl:with-param>
      <xsl:with-param name="maxDecs">7</xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>

  <!--Test that FixingDaysOffset is a valid number and in the range -99 to 0 if ShortFormInput='false'-->
  <xsl:if test="ShortFormInput='false' and ($productType='IRS' or $productType='Swaption')">
    <xsl:call-template name="isValidIntegerNumber">
      <xsl:with-param name="elementName">FixingDaysOffset</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="FixingDaysOffset"/></xsl:with-param>
      <xsl:with-param name="minIncl">-99</xsl:with-param>
      <xsl:with-param name="maxIncl">0</xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>

<!--Test that FixingHolidayCentres are valid holiday centres if ShortFormInput='false' -->
  <xsl:if test="ShortFormInput='false' and ($productType='IRS' or $productType='Swaption')">
    <xsl:call-template name="isValidCSVBusinessCenter">
      <xsl:with-param name="elementName">FixingHolidayCentres</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="FixingHolidayCentres"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>
 
<!--Test that ResetInArrears contains the values 'true' or 'false' if product=' Single Currency Interest Rate Swap' or 'Swaption' and ShortFormInput='false' -->
  <xsl:if test="ShortFormInput='false' and ($productType='IRS' or $productType='Swaption')">
    <xsl:call-template name="isValidBoolean">
      <xsl:with-param name="elementName">ResetInArrears</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="ResetInArrears"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>

<!--Test that FirstFixingDifferent contains the values 'true' or 'false' if product=' Single Currency Interest Rate Swap' or 'Swaption'-->
  <xsl:if test="ShortFormInput='false' and ($productType='IRS' or $productType='Swaption')">
    <xsl:call-template name="isValidBoolean">
      <xsl:with-param name="elementName">FirstFixingDifferent</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="FirstFixingDifferent"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>

<!--Test that FirstFixingDaysOffset is a valid number and in the range -99 to 0 if product=' Single Currency Interest Rate Swap' or 'Swaption' and ShortFormInput='false' -->
  <xsl:if test="FirstFixingDifferent='true' and ShortFormInput='false' and ($productType='IRS' or $productType='Swaption')">
    <xsl:call-template name="isValidNumber">
      <xsl:with-param name="elementName">FirstFixingDaysOffset</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="FirstFixingDaysOffset"/></xsl:with-param>
      <xsl:with-param name="minIncl">-99</xsl:with-param>
      <xsl:with-param name="maxIncl">0</xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>

<!--Test that FirstFixingHolidayCentres are valid holiday centres if product=' Single Currency Interest Rate Swap' or 'Swaption' and ShortFormInput='false' -->
  <xsl:if test="FirstFixingDifferent='true' and ShortFormInput='false' and ($productType='IRS' or $productType='Swaption')">
    <xsl:call-template name="isValidBusinessCenter">
      <xsl:with-param name="elementName">isValidCSVBusinessCenter</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="FixingHolidayCentres"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
    </xsl:call-template>
  </xsl:if>

<!--Test that PaymentHolidayCentres are valid holiday centres if ShortFormInput='false' -->
  <xsl:if test="ShortFormInput='false'">
    <xsl:call-template name="isValidCSVBusinessCenter">
      <xsl:with-param name="elementName">PaymentHolidayCentres</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="PaymentHolidayCentres"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
    </xsl:call-template>
  </xsl:if>
   
<!--Test that PaymentLag are is 0 or a valid integer if ProductType='Single Currency Interest Rate Swap' or 'OIS' or 'Swaption' and ShortFormInput='false' -->
  <xsl:if test="ShortFormInput='false' and ($productType='IRS' or $productType='Swaption' or $productType='OIS')">
    <xsl:call-template name="isValidIntegerNumber">
      <xsl:with-param name="elementName">PaymentLag</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="PaymentLag"/></xsl:with-param>
      <xsl:with-param name="minIncl">0</xsl:with-param>
      <xsl:with-param name="maxIncl">99</xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>
     
<!--Test that RollHolidayCentres is a valid holiday center  if ProductType='Single Currency Interest Rate Swap' or 'OIS' or 'Swaption' and ShortFormInput='false' -->
  <xsl:if test="ShortFormInput='false' and ($productType='IRS' or $productType='Swaption' or $productType='OIS')">
    <xsl:call-template name="isValidCSVBusinessCenter">
      <xsl:with-param name="elementName">RollHolidayCentres</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="RollHolidayCentres"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
    </xsl:call-template>
  </xsl:if>

<!--Test that AdjustFixedStartDate contains the values 'true' or 'false' if ProductType='Single Currency Interest Rate Swap' or 'OIS' or 'Swaption' and ShortFormInput='false' -->
  <xsl:if test="ShortFormInput='false' and ($productType='IRS' or $productType='Swaption' or $productType='OIS')">
    <xsl:call-template name="isValidBoolean">
      <xsl:with-param name="elementName">AdjustFixedStartDate</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="AdjustFixedStartDate"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>
     

<!--Test that AdjustFloatStartDate contains the values 'true' or 'false' if ProductType='Single Currency Interest Rate Swap' or 'OIS' or 'Swaption' and ShortFormInput='false' -->
  <xsl:if test="ShortFormInput='false' and ($productType='IRS' or $productType='Swaption' or $productType='OIS')">
    <xsl:call-template name="isValidBoolean">
      <xsl:with-param name="elementName">AdjustFloatStartDate</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="AdjustFloatStartDate"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>
    

<!--Test that AdjustRollEnd contains the values 'true' or 'false' if ProductType='Single Currency Interest Rate Swap' or 'OIS' or 'Swaption' and ShortFormInput='false' -->
  <xsl:if test="ShortFormInput='false' and ($productType='IRS' or $productType='Swaption' or $productType='OIS')">
    <xsl:call-template name="isValidBoolean">
      <xsl:with-param name="elementName">AdjustRollEnd</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="AdjustRollEnd"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>
       
 
<!--Test that AdjustFixedFinalRollEnd contains the values 'true' or 'false' if ProductType='Single Currency Interest Rate Swap' or 'OIS' or 'Swaption' and ShortFormInput='false' -->
  <xsl:if test="ShortFormInput='false' and ($productType='IRS' or $productType='Swaption' or $productType='OIS')">
    <xsl:call-template name="isValidBoolean">
      <xsl:with-param name="elementName">AdjustFixedFinalRollEnd</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="AdjustFixedFinalRollEnd"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>
   

<!--Test that AdjustFinalRollEnd contains the values 'true' or 'false' if ProductType='Single Currency Interest Rate Swap' or 'OIS' or 'Swaption' and ShortFormInput='false' -->
  <xsl:if test="ShortFormInput='false' and ($productType='IRS' or $productType='Swaption' or $productType='OIS')">
    <xsl:call-template name="isValidBoolean">
      <xsl:with-param name="elementName">AdjustFinalRollEnd</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="AdjustFinalRollEnd"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>

     
<!--Test that CompoundingMethod contains the values 'F' or 'S' or 'N' if ProductType='Single Currency Interest Rate Swap' or 'Swaption' and ShortFormInput='false' -->
  <xsl:if test="ShortFormInput='false' and ($productType='IRS' or $productType='Swaption')">
    <xsl:call-template name="isValidCSVCompoundingMethod">
      <xsl:with-param name="elementName">CompoundingMethod</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="CompoundingMethod"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>
    

<!--Test that CalculationPeriodDays is a valid number and in the range 1 to 99999 If ProductType='FRA' and ShortFormInput='false' --> 
  <xsl:if test="ShortFormInput='false' and $productType='FRA'">
    <xsl:call-template name="isValidIntegerNumber">
      <xsl:with-param name="elementName">CalculationPeriodDays</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="CalculationPeriodDays"/></xsl:with-param>
      <xsl:with-param name="minIncl">1</xsl:with-param>
      <xsl:with-param name="maxIncl">99999</xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>
    
 
<!--Test that FraDiscounting is 'true' or 'false' If ProductType='FRA' and ShortFormInput='false' --> 
  <xsl:if test="ShortFormInput='false' and $productType='FRA'">
    <xsl:call-template name="isValidBoolean">
      <xsl:with-param name="elementName">FraDiscounting</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="FraDiscounting"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>
    
<!--Test that HasBreak is 'true' or 'false' If ProductType='Single Currency Interest Rate Swap' or 'Swaption'  --> 
  <xsl:if test="$productType='IRS' or $productType='Swaption'">
    <xsl:call-template name="isValidBoolean">
      <xsl:with-param name="elementName">HasBreak</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="HasBreak"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>
     
 
<!--Test that BreakFromSwap is 'true' or 'false' If HasBreak=true and ProductType='Single Currency Interest Rate Swap' or 'Swaption' --> 
  <xsl:if test="HasBreak='true' and ($productType='IRS' or $productType='Swaption')">
    <xsl:call-template name="isValidBoolean">
      <xsl:with-param name="elementName">BreakFromSwap</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="BreakFromSwap"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>
    

<!--Test that BreakOverride is 'true' or 'false' If HasBreak=true and ProductType='Single Currency Interest Rate Swap' or 'Swaption' --> 
  <xsl:if test="HasBreak='true' and ($productType='IRS' or $productType='Swaption')">
    <xsl:call-template name="isValidBoolean">
      <xsl:with-param name="elementName">BreakOverride</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="BreakOverride"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>
      

<!--Test that BreakCalculationMethod is 'Adjusted' or 'Unadjusted' or 'Standard' If HasBreak=true and ProductType='Single Currency Interest Rate Swap' or 'Swaption' --> 
 
  <xsl:if test="HasBreak='true' and ($productType='IRS' or $productType='Swaption')">
    <xsl:call-template name="isValidCSVBreakCalculationMethod">
      <xsl:with-param name="elementName">BreakCalculationMethod</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="BreakCalculationMethod"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>      

<!--Test that BreakFirstDateTenor is a valid tenor If BreakCalculationMethod='Adjusted' or 'Standard' and HasBreak=true and ProductType='Single Currency Interest Rate Swap' or 'Swaption' --> 
  <xsl:if test="HasBreak='true' and (BreakCalculationMethod='Adjusted' or BreakCalculationMethod='Standard') and ($productType='IRS' or $productType='Swaption')">
    <xsl:call-template name="isValidCSVTenor">
      <xsl:with-param name="elementName">BreakFirstDateTenor</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="BreakFirstDateTenor"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>      
    

<!--Test that BreakFrequency is a valid tenor or blank If HasBreak=true and ProductType='Single Currency Interest Rate Swap' or 'Swaption' -->
  <xsl:if test="not(BreakFrequency='') and HasBreak='true' and ($productType='IRS' or $productType='Swaption')">
    <xsl:call-template name="isValidCSVTenor">
      <xsl:with-param name="elementName">BreakFrequency</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="BreakFrequency"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>      
    
<!--Test that BreakOptionA is OM = Optional - Mutual; M = Mandatory; OUM = Optional - Unilateral My Option; OUO = Optional - Unilateral Other Party Option If HasBreak=true and ProductType='Single Currency Interest Rate Swap' or 'Swaption' -->
<xsl:if test="HasBreak='true' and ($productType='IRS' or $productType='Swaption')">
    <xsl:call-template name="isValidCSVBreakOptionA">
      <xsl:with-param name="elementName">BreakOptionA</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="BreakOptionA"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>     

<!--Test that BreakDate is a valid date If HasBreak=true and ProductType='Single Currency Interest Rate Swap' or 'Swaption' and BreakCalculationMethod='Unadjusted' -->
  <xsl:if test="HasBreak='true' and ($productType='IRS' or $productType='Swaption') and BreakCalculationMethod='Unadjusted'">
    <xsl:call-template name="isValidCSVDate">
      <xsl:with-param name="elementName">BreakDate</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="BreakDate"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>     

<!--Test that BreakExpirationDate is a valid negtive integer  If HasBreak=true and not Mandatory termination and ProductType='Single Currency Interest Rate Swap' or 'Swaption' and ShortFormInput='false' -->
  <xsl:if test="not(BreakOptionA='M') and ShortFormInput='false' and HasBreak='true' and ($productType='IRS' or $productType='Swaption')">
    <xsl:call-template name="isValidIntegerNumber">
      <xsl:with-param name="elementName">BreakExpirationDate</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="BreakExpirationDate"/></xsl:with-param>
      <xsl:with-param name="minIncl">-99</xsl:with-param>
      <xsl:with-param name="maxIncl">0</xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>     
    

<!--Test that BreakEarliestTime is a valid integer followed by 'am' or 'pm' If HasBreak=true and not mandatory termimation and ProductType='Single Currency Interest Rate Swap' or 'Swaption' and ShortFormInput='false' -->
  <xsl:if test="not(BreakOptionA='M') and ShortFormInput='false' and HasBreak='true' and ($productType='IRS' or $productType='Swaption')">
    <xsl:call-template name="isValidCSVTime">
      <xsl:with-param name="elementName">BreakEarliestTime</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="BreakEarliestTime"/></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>     
    
 

<!--Test that BreakCalcAgentA is 'As Specified in Master Agreement', 'Joint', 'My Entity', 'Other Entity' If HasBreak=true and BreakOptionA='M' and ProductType='Single Currency Interest Rate Swap' or 'Swaption' and ShortFormInput='false' -->
<!--Test that BreakCalcAgentA is 'As Specified in Master Agreement', 'Joint', 'My Entity', 'Non-Exercising Party' If HasBreak=true and BreakOptionA<>'M' and ProductType='Single Currency Interest Rate Swap' or 'Swaption' and ShortFormInput='false' -->
  <xsl:if test="ShortFormInput='false' and HasBreak='true' and ($productType='IRS' or $productType='Swaption')">
    <xsl:call-template name="isValidCSVBreakCalcAgentA">
      <xsl:with-param name="elementName">BreakCalcAgentA</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="BreakCalcAgentA"/></xsl:with-param>
      <xsl:with-param name="breakOptionA"><xsl:value-of select="BreakOptionA"/></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>     

 
<!--Test that BreakExpiryTime is a valid integer followed by 'am' or 'pm' If HasBreak=true and not mandatory termimation and ProductType='Single Currency Interest Rate Swap' or 'Swaption' and ShortFormInput='false' -->
  <xsl:if test="not(BreakOptionA='M') and ShortFormInput='false' and HasBreak='true' and ($productType='IRS' or $productType='Swaption')">
    <xsl:call-template name="isValidCSVTime">
      <xsl:with-param name="elementName">BreakExpiryTime</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="BreakExpiryTime"/></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>     
   
 
<!--Test that BreakLocation is a holiday center If HasBreak=true and not mandatory termimation and ProductType='Single Currency Interest Rate Swap' or 'Swaption' and ShortFormInput='false' -->
  <xsl:if test="not(BreakOptionA='M') and ShortFormInput='false' and HasBreak='true' and ($productType='IRS' or $productType='Swaption')">
    <xsl:call-template name="isValidCSVBusinessCenter">
      <xsl:with-param name="elementName">BreakLocation</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="BreakLocation"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
    </xsl:call-template>
  </xsl:if>     
    


<!--Test that BreakHolidayCentre is a holiday center and not mandatory termimation If HasBreak=true and ProductType='Single Currency Interest Rate Swap' or 'Swaption' and ShortFormInput='false' -->
  <xsl:if test="not(BreakOptionA='M') and ShortFormInput='false' and HasBreak='true' and ($productType='IRS' or $productType='Swaption')">
    <xsl:call-template name="isValidCSVBusinessCenter">
      <xsl:with-param name="elementName">BreakHolidayCentre</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="BreakHolidayCentre"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
    </xsl:call-template>
  </xsl:if>     
  

<!--Test that BreakSettlement is 'Cash Price' or  'Cash Price - Alternate Method' or 'Par Yield Curve - Adjusted' or  'Zero Coupon Yield - Adjusted' or 'Par Yield Curve - Unadjusted'If HasBreak=true and ProductType='Single Currency Interest Rate Swap' or 'Swaption' and ShortFormInput='false' -->
  <xsl:if test="ShortFormInput='false' and HasBreak='true' and ($productType='IRS' or $productType='Swaption')">
    <xsl:call-template name="isValidCSVBreakSettlement">
      <xsl:with-param name="elementName">BreakSettlement</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="BreakSettlement"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
    </xsl:call-template>
  </xsl:if>     
  
<!--Test that BreakValuationDate is a valid negative integer or 0 If HasBreak=true and ProductType='Single Currency Interest Rate Swap' or 'Swaption' and ShortFormInput='false' -->
  <xsl:if test="ShortFormInput='false' and HasBreak='true' and ($productType='IRS' or $productType='Swaption')">
    <xsl:call-template name="isValidIntegerNumber">
      <xsl:with-param name="elementName">BreakValuationDate</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="BreakValuationDate"/></xsl:with-param>
      <xsl:with-param name="minIncl">-99</xsl:with-param>
      <xsl:with-param name="maxIncl">0</xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>     

<!--Test that BreakValuationTime is a valid integer followed by 'am' or 'pm' If HasBreak=true and ProductType='Single Currency Interest Rate Swap' or 'Swaption' and ShortFormInput='false' -->
  <xsl:if test="ShortFormInput='false' and HasBreak='true' and ($productType='IRS' or $productType='Swaption')">
    <xsl:call-template name="isValidCSVTime">
      <xsl:with-param name="elementName">BreakValuationTime</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="BreakValuationTime"/></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>     

<!--Test that BreakSource contains 'Reference Banks' or 'ISDA Source' or string starting with ' Page ' If HasBreak=true and ProductType='Single Currency Interest Rate Swap' or 'Swaption' and ShortFormInput='false' -->
  <xsl:if test="ShortFormInput='false' and HasBreak='true' and ($productType='IRS' or $productType='Swaption')">
    <xsl:call-template name="isValidCSVBreakSource">
      <xsl:with-param name="elementName">BreakSource</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="BreakSource"/></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>     


<!--Test that BreakReferenceBanks contains no more than 5 semi colon deliminated reference banks If HasBreak=true and ProductType='Single Currency Interest Rate Swap' or 'Swaption' and ShortFormInput='false' -->
  <xsl:if test="ShortFormInput='false' and HasBreak='true' and ($productType='IRS' or $productType='Swaption')">
    <xsl:call-template name="isValidCSVBreakReferenceBanks">
      <xsl:with-param name="elementName">BreakReferenceBanks</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="BreakReferenceBanks"/></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>     


<!--Test that BreakQuotation contains 'Mid' or 'Bid' or 'Ask' or 'Exercising Party Pays' If HasBreak=true and ProductType='Single Currency Interest Rate Swap' or 'Swaption' and ShortFormInput='false' -->
  <xsl:if test="ShortFormInput='false' and HasBreak='true' and ($productType='IRS' or $productType='Swaption')">
    <xsl:call-template name="isValidQuotationRateType">
      <xsl:with-param name="elementName">BreakQuotation</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="BreakQuotation"/></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>     

<!--Test that ExchangeUnderlying is 'true' or 'false' If ProductType='Single Currency Interest Rate Swap'--> 
 <xsl:if test="$productType='IRS'">
    <xsl:call-template name="isValidBoolean">
      <xsl:with-param name="elementName">ExchangeUnderlying</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="ExchangeUnderlying"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>

<!--Test that is valid ExchangeUnderlying currency If ProductType='Single Currency Interest Rate Swap'--> 
  <xsl:if test="ExchangeUnderlying='true' and $productType='IRS'">
    <xsl:call-template name="isValidCSVExchangeUnderlyingCurrency">
      <xsl:with-param name="elementName">Currency</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="Currency"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>
  

<!--Test that SwapSpread is a valid number and in the range -0.0999999 to 0.0999999 If ExchangeUnderlying='true' and ProductType='Single Currency Interest Rate Swap' or 'Swaption'--> 
  <xsl:if test="ExchangeUnderlying='true' and ($productType='IRS' or $productType='Swaption') and not(SwapSpread='')">
    <xsl:call-template name="isValidNumber">
      <xsl:with-param name="elementName">SwapSpread</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="SwapSpread"/></xsl:with-param>
      <xsl:with-param name="minIncl">-9.9999999</xsl:with-param>
      <xsl:with-param name="maxIncl">9.9999999</xsl:with-param>
      <xsl:with-param name="maxDecs">7</xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>

<!--Test that BondId1 is not empty If ExchangeUnderlying='true' and ProductType='Single Currency Interest Rate Swap' or 'Swaption' --> 
  <xsl:if test="ExchangeUnderlying='true' and ($productType='IRS' or $productType='Swaption') and Currency='USD'">
    <xsl:call-template name="isValidBondId">
      <xsl:with-param name="elementName">BondId1</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="BondId1"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>

<!--Test that BondName1 is not empty If ExchangeUnderlying='true' and ProductType='Single Currency Interest Rate Swap' or 'Swaption' --> 
  <xsl:if test="ExchangeUnderlying='true' and ($productType='IRS' or $productType='Swaption')">
    <xsl:call-template name="isValidCSVNotBlank">
      <xsl:with-param name="elementName">BondName1</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="BondName1"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>

<!--Test that BondAmount1 is a valid number and in the range 1 to 999999999999 If ExchangeUnderlying='true' and ProductType='Single Currency Interest Rate Swap' or 'Swaption' --> 
  <xsl:if test="ExchangeUnderlying='true' and ($productType='IRS' or $productType='Swaption')">
    <xsl:call-template name="isValidIntegerNumber">
      <xsl:with-param name="elementName">BondAmount1</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="BondAmount1"/></xsl:with-param>
      <xsl:with-param name="minIncl">1</xsl:with-param>
      <xsl:with-param name="maxIncl">999999999999</xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>

<!--Test that BondPrice1 is a valid bond price for the currency If ExchangeUnderlying='true' and ProductType='Single Currency Interest Rate Swap' or 'Swaption'--> 
  <xsl:if test="ExchangeUnderlying='true' and ($productType='IRS' or $productType='Swaption')">
    <xsl:call-template name="isValidBondPrice">
      <xsl:with-param name="elementName">BondPrice1</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="BondPrice1"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>

<!--Test that BondName2 is not empty If BondId2 not blank and ExchangeUnderlying='true' and ProductType='Single Currency Interest Rate Swap' or 'Swaption' and currency = 'USD' --> 
  <xsl:if test="not(BondId2='') and ExchangeUnderlying='true' and ($productType='IRS' or $productType='Swaption') and Currency='USD'">
    <xsl:call-template name="isValidBondId">
      <xsl:with-param name="elementName">BondId2</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="BondId2"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>
  
<!--Test that BondName2 is not empty If BondId2 not blank and ExchangeUnderlying='true' and ProductType='Single Currency Interest Rate Swap' --> 
  <xsl:if test="not(BondId2='') and ExchangeUnderlying='true' and $productType='IRS'">
    <xsl:call-template name="isValidCSVNotBlank">
      <xsl:with-param name="elementName">BondName2</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="BondName2"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>

<!--Test that BondAmount2 is a valid number and in the range 1 to 999999999999 If BondId2 not blank and ExchangeUnderlying='true' and ProductType='Single Currency Interest Rate Swap' or 'Swaption'--> 
  <xsl:if test="not(BondId2='') and ExchangeUnderlying='true' and ($productType='IRS' or $productType='Swaption')">
    <xsl:call-template name="isValidIntegerNumber">
      <xsl:with-param name="elementName">BondAmount2</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="BondAmount2"/></xsl:with-param>
      <xsl:with-param name="minIncl">1</xsl:with-param>
      <xsl:with-param name="maxIncl">999999999999</xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>

<!--Test that BondPrice2 is a valid bond price for the currency If BondId2 not blank and ExchangeUnderlying='true' and ProductType='Single Currency Interest Rate Swap' or 'Swaption' --> 
  <xsl:if test="not(BondId2='') and ExchangeUnderlying='true' and ($productType='IRS' or $productType='Swaption')">
    <xsl:call-template name="isValidBondPrice">
      <xsl:with-param name="elementName">BondPrice2</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="BondPrice2"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>

<!--Test that StubAt has a value of 'Start' or 'End' if ProductType='Single Currency Interest Rate Swap' or 'OIS' or 'Swaption' -->
  <xsl:if test="$productType='IRS' or $productType='Swaption' or $productType='OIS'">
    <xsl:call-template name="isValidStubPosition">
      <xsl:with-param name="elementName">StubAt</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="StubAt"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
<!--Test that StubAt if present, is equal to 'Start' for IMM rolls-->
    <xsl:if test="RollsType='IMM' and not(StubAt='Start')">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** StubAt must be equal to 'Start' for IMM rolls.Value = '<xsl:value-of select="$StubAt"/>'.</text></error>
    </xsl:if>
  </xsl:if>

<!--Test that FixedStub has a value of 'Short' or 'Long' if ProductType='Single Currency Interest Rate Swap' or 'OIS' or 'Swaption' -->
  <xsl:if test="$productType='IRS' or $productType='Swaption' or $productType='OIS'">
    <xsl:call-template name="isValidStubLength">
      <xsl:with-param name="elementName">FixedStub</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="FixedStub"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
<!--Test that FixedStub, if present, is equal to 'Short' for IMM rolls-->  
    <xsl:if test="RollsType='IMM' and not(FixedStub='Short')">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** FixedStub must be equal to 'Short' for IMM rolls.Value = '<xsl:value-of select="$FixedStub"/>'.</text></error>
    </xsl:if>
  </xsl:if>

<!--Test that FloatStub has a value of 'Short' or 'Long' if ProductType='Single Currency Interest Rate Swap' or 'OIS' or 'Swaption' -->
  <xsl:if test="$productType='IRS' or $productType='Swaption' or $productType='OIS'">
    <xsl:call-template name="isValidStubLength">
      <xsl:with-param name="elementName">FloatStub</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="FloatStub"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
<!--Test that FloatStub, if present, is equal to 'Short' for IMM rolls-->  
    <xsl:if test="RollsType='IMM' and not(FloatStub='Short')">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** FloatStub must be equal to 'Short' for IMM rolls.Value = '<xsl:value-of select="$FloatStub"/>'.</text></error>
    </xsl:if>
  </xsl:if>
  
<!--Test that MasterAgreement has a value of 'ISDA' or 'AFB/FBF' or 'DERV' if ShortFormInput='false' -->
  <xsl:if test="ShortFormInput='false'">
    <xsl:call-template name="isValidMasterAgreementType">
      <xsl:with-param name="elementName">MasterAgreement</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="MasterAgreement"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>

  <!--Test for empty or invalid ContractualDefinitions-->
  <xsl:if test="ShortFormInput='false'">
    <xsl:call-template name="isValidContractualDefinitions">
      <xsl:with-param name="elementName">ContractualDefinitions</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="ContractualDefinitions"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>

<!--Test that ManualConfirm has a value of 'true' or 'false' if ShortFormInput='false' -->
  <xsl:if test="ShortFormInput='false'">
    <xsl:call-template name="isValidBoolean">
      <xsl:with-param name="elementName">ManualConfirm</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="ManualConfirm"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>

<!--Test that ExclFromClearing has a value of 'true' or 'false' if ShortFormInput='false' -->
  <xsl:if test="ShortFormInput='false'">
    <xsl:call-template name="isValidBoolean">
      <xsl:with-param name="elementName">ExclFromClearing</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="ExclFromClearing"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>


<!--Test that NonStdSettlInst has a value of 'true' or 'false' if ShortFormInput='false' -->
  <xsl:if test="ShortFormInput='false'">
    <xsl:call-template name="isValidBoolean">
      <xsl:with-param name="elementName">NonStdSettlInst</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="NonStdSettlInst"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>

<!--Test that Normalised is empty -->
  <xsl:call-template name="isValidCSVBlank">
    <xsl:with-param name="elementName">Normalised</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="Normalised"/></xsl:with-param>
    <xsl:with-param name="testNumber"></xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>


<!--Test that NormalisedStubLength is empty -->
  <xsl:call-template name="isValidCSVBlank">
    <xsl:with-param name="elementName">NormalisedStubLength</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="NormalisedStubLength"/></xsl:with-param>
    <xsl:with-param name="testNumber"></xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>

<!--Test that Novation has a value o 'false' if ShortFormInput='false' -->

<!--Test that FourWayNovation is empty -->
  <xsl:call-template name="isValidCSVBlank">
    <xsl:with-param name="elementName">FourWayNovation</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="FourWayNovation"/></xsl:with-param>
    <xsl:with-param name="testNumber"></xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>

<!--Test that NovationTradeDate is empty -->
  <xsl:call-template name="isValidCSVBlank">
    <xsl:with-param name="elementName">NovationTradeDate</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="NovationTradeDate"/></xsl:with-param>
    <xsl:with-param name="testNumber"></xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>

<!--Test that NovationDate is empty -->
  <xsl:call-template name="isValidCSVBlank">
    <xsl:with-param name="elementName">NovationDate</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="NovationDate"/></xsl:with-param>
    <xsl:with-param name="testNumber"></xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>

<!--Test that FullFirstCalculationPeriod is empty -->
  <xsl:call-template name="isValidCSVBlank">
    <xsl:with-param name="elementName">FullFirstCalculationPeriod</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="FullFirstCalculationPeriod"/></xsl:with-param>
    <xsl:with-param name="testNumber"></xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>

<!--Test that NonReliance is empty -->
  <xsl:call-template name="isValidCSVBlank">
    <xsl:with-param name="elementName">NonReliance</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="NonReliance"/></xsl:with-param>
    <xsl:with-param name="testNumber"></xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>

   <xsl:if test="$productType='Swaption'">
 <!--Test that OptionStyle is European -->
     <xsl:call-template name="isValidCSVOptionStyle">
       <xsl:with-param name="elementName">OptionStyle</xsl:with-param>
       <xsl:with-param name="elementValue"><xsl:value-of select="OptionStyle"/></xsl:with-param>
       <xsl:with-param name="testNumber"></xsl:with-param>
       <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
     </xsl:call-template>
   </xsl:if>

 <!--Test that OptionType is a valid type -->
   <xsl:if test="$productType='Swaption'">
     <xsl:call-template name="isValidCSVOptionType">
       <xsl:with-param name="elementName">OptionType</xsl:with-param>
       <xsl:with-param name="elementValue"><xsl:value-of select="OptionType"/></xsl:with-param>
       <xsl:with-param name="testNumber"></xsl:with-param>
       <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
     </xsl:call-template>
   </xsl:if>

 <!--Test that OptionExpirationDate is a valid date -->
   <xsl:if test="$productType='Swaption'">
     <xsl:call-template name="isValidCSVDate">
       <xsl:with-param name="elementName">OptionExpirationDate</xsl:with-param>
       <xsl:with-param name="elementValue"><xsl:value-of select="OptionExpirationDate"/></xsl:with-param>
       <xsl:with-param name="testNumber"></xsl:with-param>
       <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
     </xsl:call-template>
   </xsl:if>

<!--Test that OptionExpirationDateConvention is empty -->
   <xsl:if test="$productType='Swaption'and ShortFormInput='false'">
     <xsl:call-template name="isValidCSVBusinessDayConvention">
       <xsl:with-param name="elementName">OptionExpirationDateConvention</xsl:with-param>
       <xsl:with-param name="elementValue"><xsl:value-of select="OptionExpirationDateConvention"/></xsl:with-param>
       <xsl:with-param name="testNumber"></xsl:with-param>
       <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
     </xsl:call-template>
   </xsl:if>

<!--Test that OptionHolidayCenters is empty -->
   <xsl:if test="$productType='Swaption'and ShortFormInput='false'">
     <xsl:call-template name="isValidCSVBusinessCenter">
       <xsl:with-param name="elementName">OptionHolidayCenters</xsl:with-param>
       <xsl:with-param name="elementValue"><xsl:value-of select="OptionHolidayCenters"/></xsl:with-param>
       <xsl:with-param name="testNumber"></xsl:with-param>
       <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
     </xsl:call-template>
   </xsl:if>

 <!--Test that OptionEarliestTime is a valid am pm time -->
   <xsl:if test="$productType='Swaption'and ShortFormInput='false'">
     <xsl:call-template name="isValidCSVTime">
       <xsl:with-param name="elementName">OptionEarliestTime</xsl:with-param>
       <xsl:with-param name="elementValue"><xsl:value-of select="OptionEarliestTime"/></xsl:with-param>
       <xsl:with-param name="testNumber"></xsl:with-param>
       <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
     </xsl:call-template>
   </xsl:if>

 <!--Test that OptionExpiryTime is a valid am, pm time -->
   <xsl:if test="$productType='Swaption'and ShortFormInput='false'">
     <xsl:call-template name="isValidCSVTime">
       <xsl:with-param name="elementName">OptionExpiryTime</xsl:with-param>
       <xsl:with-param name="elementValue"><xsl:value-of select="OptionExpiryTime"/></xsl:with-param>
       <xsl:with-param name="testNumber"></xsl:with-param>
       <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
     </xsl:call-template>
  </xsl:if>

<!--Test that OptionLocation is empty -->
   <xsl:if test="$productType='Swaption'and ShortFormInput='false'">
     <xsl:call-template name="isValidCSVBusinessCenter">
       <xsl:with-param name="elementName">OptionLocation</xsl:with-param>
       <xsl:with-param name="elementValue"><xsl:value-of select="OptionLocation"/></xsl:with-param>
       <xsl:with-param name="testNumber"></xsl:with-param>
       <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
     </xsl:call-template>
   </xsl:if>

<!--Test that OptionCalcAgent is empty -->
   <xsl:if test="$productType='Swaption'and ShortFormInput='false'">
     <xsl:call-template name="isValidCSVOptionCalcAgent">
       <xsl:with-param name="elementName">OptionCalcAgent</xsl:with-param>
       <xsl:with-param name="elementValue"><xsl:value-of select="OptionCalcAgent"/></xsl:with-param>
       <xsl:with-param name="testNumber"></xsl:with-param>
       <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
     </xsl:call-template>
   </xsl:if>

 <!--Test that OptionAutomaticExercise is a valid boolean -->
   <xsl:if test="$productType='Swaption'and ShortFormInput='false'">
     <xsl:call-template name="isValidBoolean">
       <xsl:with-param name="elementName">OptionAutomaticExercise</xsl:with-param>
       <xsl:with-param name="elementValue"><xsl:value-of select="OptionAutomaticExercise"/></xsl:with-param>
       <xsl:with-param name="testNumber"></xsl:with-param>
       <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
     </xsl:call-template>
   </xsl:if>

 <!--Test that OptionThreshold is a valid number and in the range 0 to 9.9999999-->
   <xsl:if test="$productType='Swaption'and ShortFormInput='false'and OptionThreshold='true'">
     <xsl:call-template name="isValidNumber">
       <xsl:with-param name="elementName">OptionThreshold</xsl:with-param>
       <xsl:with-param name="elementValue"><xsl:value-of select="OptionThreshold"/></xsl:with-param>
       <xsl:with-param name="minIncl">0</xsl:with-param>
       <xsl:with-param name="maxIncl">9.9999999</xsl:with-param>
       <xsl:with-param name="maxDecs">7</xsl:with-param>
       <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
     </xsl:call-template>  
   </xsl:if>

 <!--Test that ManualExercise (if present) is a valid boolean -->
   <xsl:if test="$productType='Swaption'and ShortFormInput='false' and ManualExercise !=''">
     <xsl:call-template name="isValidBoolean">
       <xsl:with-param name="elementName">ManualExercise</xsl:with-param>
       <xsl:with-param name="elementValue"><xsl:value-of select="ManualExercise"/></xsl:with-param>
       <xsl:with-param name="testNumber"></xsl:with-param>
       <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
     </xsl:call-template>
   </xsl:if>

 <!--Test that OptionWrittenExerciseConf is a valid boolean -->
   <xsl:if test="$productType='Swaption'">
     <xsl:call-template name="isValidBoolean">
       <xsl:with-param name="elementName">OptionWrittenExerciseConf</xsl:with-param>
       <xsl:with-param name="elementValue"><xsl:value-of select="OptionWrittenExerciseConf"/></xsl:with-param>
       <xsl:with-param name="testNumber"></xsl:with-param>
       <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
     </xsl:call-template>
   </xsl:if>

 <!--Test that PremiumAmount is a valid number and in the range 0.01 to 999999999999.99 --> 
   <xsl:if test="$productType='Swaption'and ShortFormInput='false'">
     <xsl:call-template name="isValidNumber">
       <xsl:with-param name="elementName">PremiumAmount</xsl:with-param>
       <xsl:with-param name="elementValue"><xsl:value-of select="PremiumAmount"/></xsl:with-param>
       <xsl:with-param name="minIncl">0.01</xsl:with-param>
       <xsl:with-param name="maxIncl">999999999999.99</xsl:with-param>
       <xsl:with-param name="maxDecs">2</xsl:with-param>
       <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
     </xsl:call-template>
   </xsl:if>

  <!--Test that PremiumCurrency is a valid currency for the prouduct -->
   <xsl:if test="$productType='Swaption'and ShortFormInput='false'">
     <xsl:call-template name="isValidCurrency">
       <xsl:with-param name="elementName">PremiumCurrency</xsl:with-param>
       <xsl:with-param name="elementValue"><xsl:value-of select="PremiumCurrency"/></xsl:with-param>
       <xsl:with-param name="testNumber"></xsl:with-param>
       <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
     </xsl:call-template>
   </xsl:if>

<!--Test that PremiumPaymentDate (if populated) is a valid date -->
   <xsl:if test="/SWDMLTrade/PremiumPaymentDate !=''">
     <xsl:call-template name="isValidCSVDate">
       <xsl:with-param name="elementName">PremiumPaymentDate</xsl:with-param>
       <xsl:with-param name="elementValue"><xsl:value-of select="PremiumPaymentDate"/></xsl:with-param>
       <xsl:with-param name="testNumber"></xsl:with-param>
       <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
     </xsl:call-template>
   </xsl:if>

<!--Test that Strike is a valid number and in the range -9.9999999 to 9.9999999 -->
   <xsl:if test="$productType='Swaption'">
       <xsl:call-template name="isValidNumber">
         <xsl:with-param name="elementName">Strike</xsl:with-param>
         <xsl:with-param name="elementValue"><xsl:value-of select="Strike"/></xsl:with-param>
         <xsl:with-param name="minIncl">-9.9999999</xsl:with-param>
         <xsl:with-param name="maxIncl">9.9999999</xsl:with-param>
         <xsl:with-param name="maxDecs">7</xsl:with-param>
         <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
       </xsl:call-template>
   </xsl:if>

 <!--Test that OptionSettlement is a valid option settlement value -->
   <xsl:if test="$productType='Swaption'and ShortFormInput='false'">
     <xsl:call-template name="isValidCSVOptionSettlement">
       <xsl:with-param name="elementName">OptionSettlement</xsl:with-param>
       <xsl:with-param name="elementValue"><xsl:value-of select="OptionSettlement"/></xsl:with-param>
       <xsl:with-param name="testNumber"></xsl:with-param>
       <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
     </xsl:call-template>
   </xsl:if>

 <!--Test that OptionCashSettlementValuationTime is a valid time -->
  <xsl:if test="$productType='Swaption'and OptionSettlement='Cash' and ShortFormInput='false'">
     <xsl:call-template name="isValidCSVTime">
       <xsl:with-param name="elementName">OptionCashSettlementValuationTime</xsl:with-param>
       <xsl:with-param name="elementValue"><xsl:value-of select="OptionCashSettlementValuationTime"/></xsl:with-param>
       <xsl:with-param name="testNumber"></xsl:with-param>
       <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
     </xsl:call-template>
   </xsl:if>

 <!--Test that OptionCashSettlementValuationDate is a valid date -->
   <xsl:if test="$productType='Swaption'and OptionSettlement='Cash' and ShortFormInput='false'">
     <xsl:call-template name="isValidIntegerNumber">
       <xsl:with-param name="elementName">OptionCashSettlementValuationDate</xsl:with-param>
       <xsl:with-param name="elementValue"><xsl:value-of select="OptionCashSettlementValuationDate"/></xsl:with-param>
       <xsl:with-param name="minIncl">0</xsl:with-param>
       <xsl:with-param name="maxIncl">99</xsl:with-param>
       <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
     </xsl:call-template>
   </xsl:if>

 <!--Test that OptionCashSettlementPaymentDate is a valid date -->
   <xsl:if test="$productType='Swaption'and OptionSettlement='Cash' and ShortFormInput='false'">
     <xsl:call-template name="isValidIntegerNumber">
       <xsl:with-param name="elementName">OptionCashSettlementPaymentDate</xsl:with-param>
       <xsl:with-param name="elementValue"><xsl:value-of select="OptionCashSettlementPaymentDate"/></xsl:with-param>
       <xsl:with-param name="minIncl">0</xsl:with-param>
       <xsl:with-param name="maxIncl">99</xsl:with-param>
       <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
     </xsl:call-template>
   </xsl:if>

 <!--Test that OptionCashSettlementMethod is a valid option cash settlement method -->
   <xsl:if test="$productType='Swaption'and OptionSettlement='Cash' and ShortFormInput='false'">
     <xsl:call-template name="isValidCSVOptionCashSettlementMethod">
       <xsl:with-param name="elementName">OptionCashSettlementMethod</xsl:with-param>
       <xsl:with-param name="elementValue"><xsl:value-of select="OptionCashSettlementMethod"/></xsl:with-param>
       <xsl:with-param name="testNumber"></xsl:with-param>
       <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
     </xsl:call-template>
   </xsl:if>

 <!--Test that OptionCashSettlementQuotationRate is a valid rate type -->
   <xsl:if test="$productType='Swaption'and OptionSettlement='Cash' and ShortFormInput='false'">
     <xsl:call-template name="isValidCSVOptionCashSettlementQuotationRate">
       <xsl:with-param name="elementName">OptionCashSettlementQuotationRate</xsl:with-param>
       <xsl:with-param name="elementValue"><xsl:value-of select="OptionCashSettlementQuotationRate"/></xsl:with-param>
       <xsl:with-param name="testNumber"></xsl:with-param>
       <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
     </xsl:call-template>
   </xsl:if>

 <!--Test that OptionCashSettlementRateSource is a valid cash settlement source -->
   <xsl:if test="$productType='Swaption'and OptionSettlement='Cash' and ShortFormInput='false'">
     <xsl:call-template name="isValidCSVOptionCashSettlementRateSource">
       <xsl:with-param name="elementName">OptionCashSettlementRateSource</xsl:with-param>
       <xsl:with-param name="elementValue"><xsl:value-of select="OptionCashSettlementRateSource"/></xsl:with-param>
       <xsl:with-param name="testNumber"></xsl:with-param>
       <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
     </xsl:call-template>
   </xsl:if>

 <!--Test that OptionCashSettlementReferenceBanks contains valid reference banks -->
   <xsl:if test="$productType='Swaption'and OptionSettlement='Cash' and ShortFormInput='false'">
     <xsl:call-template name="isValidCSVBreakReferenceBanks">
       <xsl:with-param name="elementName">OptionCashSettlementReferenceBanks</xsl:with-param>
       <xsl:with-param name="elementValue"><xsl:value-of select="OptionCashSettlementReferenceBanks"/></xsl:with-param>
       <xsl:with-param name="testNumber"></xsl:with-param>
       <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
     </xsl:call-template>
   </xsl:if>

<!--Test that DocsType is empty -->
  <xsl:call-template name="isValidCSVBlank">
    <xsl:with-param name="elementName">DocsType</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="DocsType"/></xsl:with-param>
    <xsl:with-param name="testNumber"></xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>

<!--Test that IndexName is empty -->
  <xsl:call-template name="isValidCSVBlank">
    <xsl:with-param name="elementName">IndexName</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="IndexName"/></xsl:with-param>
    <xsl:with-param name="testNumber"></xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>

<!--Test that IndexId is empty -->
  <xsl:call-template name="isValidCSVBlank">
    <xsl:with-param name="elementName">IndexId</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="IndexId"/></xsl:with-param>
    <xsl:with-param name="testNumber"></xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>

<!--Test that IndexAnnexDate is empty -->
  <xsl:call-template name="isValidCSVBlank">
    <xsl:with-param name="elementName">IndexAnnexDate</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="IndexAnnexDate"/></xsl:with-param>
    <xsl:with-param name="testNumber"></xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>

<!--Test that UpfrontFee is a valid boolean -->
  <xsl:call-template name="isValidBoolean">
    <xsl:with-param name="elementName">UpfrontFee</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="UpfrontFee"/></xsl:with-param>
    <xsl:with-param name="testNumber"></xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>

<!--Test that UpfrontFeeAmount is empty -->
  <xsl:call-template name="isValidCSVBlank">
    <xsl:with-param name="elementName">UpfrontFeeAmount</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="UpfrontFeeAmount"/></xsl:with-param>
    <xsl:with-param name="testNumber"></xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>

<!--Test that UpfrontFeePayer is empty -->
  <xsl:call-template name="isValidCSVBlank">
    <xsl:with-param name="elementName">UpfrontFeePayer</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="UpfrontFeePayer"/></xsl:with-param>
    <xsl:with-param name="testNumber"></xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>

  <xsl:if test="count(AdditionalPayment) &gt; 4">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected number of AdditionalPayment child elements encountered. 0 to 4 expected.</text></error>
  </xsl:if>

  <!--Test that if there are three AdditionalPayment child elements that one is an Independent Amount or Cancellation-->
  <xsl:if test="count(AdditionalPayment) = 3">
    <xsl:if test="not(AdditionalPayment[Reason = 'Independent Amount'] or AdditionalPayment[Reason = 'Cancellation'])">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** If three AdditionalPayment child elements are present then one must be identified as an Independent Amount (Reason = 'Independent Amount') or Cancellation (Reason = 'Cancellation').</text></error>
    </xsl:if>
  </xsl:if>

  <!--Test that if there are four AdditionalPayment child elements that one is an Independent Amount and one a Cancellation-->
  <xsl:if test="count(AdditionalPayment) = 4">
    <xsl:if test="not(AdditionalPayment[Reason = 'Independent Amount'] and AdditionalPayment[Reason = 'Cancellation'])">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** If four AdditionalPayment child elements are present then one must be identified as an Independent Amount (Reason = 'Independent Amount') and one a Cancellation (Reason = 'Independent Amount').</text></error>
    </xsl:if>
  </xsl:if>

  <!--Test that there is not more than one AdditionalPayment child element that is an Independent Amount-->
  <xsl:if test="count(AdditionalPayment[Reason = 'Independent Amount']) &gt; 1">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** A maximum of one AdditionalPayment child element can be identified as an Independent Amount (Reason = 'Independent Amount').</text></error>
  </xsl:if>

  <!--Test that there is not more than one AdditionalPayment child element that is a Cancellation-->
  <xsl:if test="count(AdditionalPayment[Reason = 'Cancellation']) &gt; 1">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** A maximum of one AdditionalPayment child element can be identified as a Cancellation (Reason = 'Cancellation').</text></error>
  </xsl:if>

  <!--Test that there is not more than one AdditionalPayment child element that is a Cash Exercise-->
  <xsl:if test="count(AdditionalPayment[Reason = 'Cash Exercise']) &gt; 1">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** A maximum of one AdditionalPayment child element can be identified as an Exercise (Reason = 'Cash Exercise').</text></error>
  </xsl:if>

  <xsl:apply-templates select="AdditionalPayment">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates> 

 <!--Test that SettlementRate is a valid number and in the range -9.9999999 to 9.9999999 -->
   <xsl:if test="RecordType='SwaptionExercise' and OptionSettlement='Cash' and SettlementRate !='' ">
     <xsl:call-template name="isValidNumber">
       <xsl:with-param name="elementName">SettlementRate</xsl:with-param>
       <xsl:with-param name="elementValue"><xsl:value-of select="SettlementRate"/></xsl:with-param>
       <xsl:with-param name="minIncl">-9.9999999</xsl:with-param>
       <xsl:with-param name="maxIncl">9.9999999</xsl:with-param>
       <xsl:with-param name="maxDecs">7</xsl:with-param>
       <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
     </xsl:call-template>
   </xsl:if>
 
 <!--Test that CreateAffirmReleaseSwap is empty -->
   <xsl:if test="RecordType='SwaptionExercise' and OptionSettlement='Physical'">
     <xsl:call-template name="isValidBoolean">
       <xsl:with-param name="elementName">CreateAffirmReleaseSwap</xsl:with-param>
       <xsl:with-param name="elementValue"><xsl:value-of select="CreateAffirmReleaseSwap"/></xsl:with-param>
       <xsl:with-param name="testNumber"></xsl:with-param>
       <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
     </xsl:call-template>
   </xsl:if>
 
 <!--Don't test that SwapBook is empty -->
   
 <!--Test that Straddle is empty -->
   <xsl:if test="RecordType='SwaptionExercise' and Straddle !=''">
     <xsl:call-template name="isValidCSVStraddle">
       <xsl:with-param name="elementName">Straddle</xsl:with-param>
       <xsl:with-param name="elementValue"><xsl:value-of select="Straddle"/></xsl:with-param>
       <xsl:with-param name="testNumber"></xsl:with-param>
       <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
     </xsl:call-template>
   </xsl:if>

  </results>
</xsl:template>

<xsl:template match="AdditionalPayment">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->


<!-- Test that AdditionalPayment/PaymentDirectionA has a value of 'Pay' or 'Rec' -->
  <xsl:call-template name="isValidCSVPayRec">
    <xsl:with-param name="elementName">PaymentDirectionA</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="PaymentDirectionA"/></xsl:with-param>
    <xsl:with-param name="testNumber"></xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>


<!--Do not test  AdditionalPayment/Reason  (It is optional) -->


<!-- Test that AdditionalPayment/Currency is a valid currency -->
  <xsl:call-template name="isValidCurrency">
    <xsl:with-param name="elementName">Currency</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="Currency"/></xsl:with-param>
    <xsl:with-param name="testNumber"></xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>


<!-- Test that AdditionalPayment/amount is a valid number in the range 0.01 to 999999999999.99 with a max 2 decimal places -->
  <xsl:call-template name="isValidNumber">
    <xsl:with-param name="elementName">Amount</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="Amount"/></xsl:with-param>
    <xsl:with-param name="minIncl">0.01</xsl:with-param>
    <xsl:with-param name="maxIncl">999999999999.99</xsl:with-param>
    <xsl:with-param name="maxDecs">2</xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>

 
  <xsl:if test="not(Reason='Independent Amount')">
<!-- Test that AdditionalPayment/Date is a valid date and additional payment >= TradeDate -->
    <xsl:call-template name="isValidCSVDate">
      <xsl:with-param name="elementName">Date</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="Date"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
    <xsl:call-template name="compareTwoCSVDates">
      <xsl:with-param name="elementName1">Date</xsl:with-param>
      <xsl:with-param name="elementValue1"><xsl:value-of select="Date"/></xsl:with-param>
      <xsl:with-param name="elementName2">TradeDate</xsl:with-param>
      <xsl:with-param name="elementValue2"><xsl:value-of select="../TradeDate"/></xsl:with-param>
      <xsl:with-param name="operator"><xsl:value-of select="'greaterOrEqual'"/></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>


 
<!-- Test that AdditionalPayment/Convention has a value of 'MODF' or 'FOLL' or 'PREC' -->
    <xsl:call-template name="isValidCSVBusinessDayConvention">
      <xsl:with-param name="elementName">Convention</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="Convention"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>



<!-- Test that AdditionalPayment/Holidays are valid holiday centers. -->
    <xsl:call-template name="isValidCSVBusinessCenter">
      <xsl:with-param name="elementName">Holidays</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="Holidays"/></xsl:with-param>
      <xsl:with-param name="testNumber"></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>
   

  </xsl:if>

  
</xsl:template>


<xsl:template name="isValidBondId">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>
  <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>

  <xsl:choose>
    <xsl:when test="$elementValue='USD.OTR.2Y'"/>
    <xsl:when test="$elementValue='USD.OTR.3Y'"/>
    <xsl:when test="$elementValue='USD.OTR.5Y'"/>
    <xsl:when test="$elementValue='USD.OTR.7Y'"/>
    <xsl:when test="$elementValue='USD.OTR.10Y'"/>
    <xsl:when test="$elementValue='USD.OTR.30Y'"/>
    <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
  </xsl:choose>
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
    <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
  </xsl:choose>
</xsl:template>


<xsl:template name="isValidBusinessCenter">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>
  <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>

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
    <xsl:when test="$elementValue='IEDU'"/>
    <xsl:when test="$elementValue='ILTA'"/>
    <xsl:when test="$elementValue='ITMI'"/>
    <xsl:when test="$elementValue='ITRO'"/>
    <xsl:when test="$elementValue='KRSE'"/>
    <xsl:when test="$elementValue='LBBE'"/>
    <xsl:when test="$elementValue='LULU'"/>
    <xsl:when test="$elementValue='MXMC'"/>
    <xsl:when test="$elementValue='MYKL'"/>
    <xsl:when test="$elementValue='NLAM'"/>
    <xsl:when test="$elementValue='NYFD'"/>
    <xsl:when test="$elementValue='NYSE'"/>
    <xsl:when test="$elementValue='NZAU'"/>
    <xsl:when test="$elementValue='NZWE'"/>
    <xsl:when test="$elementValue='PAPC'"/>
    <xsl:when test="$elementValue='PHMA'"/>
    <xsl:when test="$elementValue='PLWA'"/>
    <xsl:when test="$elementValue='PTLI'"/>
    <xsl:when test="$elementValue='RUMO'"/>
    <xsl:when test="$elementValue='SARI'"/>
    <xsl:when test="$elementValue='SGSI'"/>
    <xsl:when test="$elementValue='SKBR'"/>
    <xsl:when test="$elementValue='THBA'"/>
    <xsl:when test="$elementValue='TRAN'"/>
    <xsl:when test="$elementValue='TWTA'"/>
    <xsl:when test="$elementValue='USCH'"/>
    <xsl:when test="$elementValue='USGS'"/>
    <xsl:when test="$elementValue='USLA'"/>
    <xsl:when test="$elementValue='ZAJO'"/>
    <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
  </xsl:choose>

</xsl:template>



<xsl:template name="isValidCalculationAgentParty">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>
  <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>

  <xsl:choose>
    <xsl:when test="$elementValue='NonExercisingParty'"/>
    <xsl:when test="$elementValue='AsSpecifiedInMasterAgreement'"/>
    <xsl:otherwise>
      <error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error>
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
    <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
  </xsl:choose>
</xsl:template>


<xsl:template name="isValidCurrency">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>
  <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> for product type of '<xsl:value-of select="$productType"/>'. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>

  <xsl:choose>
    <xsl:when test="$productType='IRS'">    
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
        <xsl:when test="$elementValue='KRW'"/>
        <xsl:when test="$elementValue='JPY'"/>
        <xsl:when test="$elementValue='MXN'"/>
        <xsl:when test="$elementValue='NOK'"/>
        <xsl:when test="$elementValue='NZD'"/>
        <xsl:when test="$elementValue='PLN'"/>
        <xsl:when test="$elementValue='SEK'"/>
        <xsl:when test="$elementValue='SGD'"/>
        <xsl:when test="$elementValue='SKK'"/>
        <xsl:when test="$elementValue='THB'"/>
        <xsl:when test="$elementValue='USD'"/>
        <xsl:when test="$elementValue='ZAR'"/>
        <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
      </xsl:choose>
    </xsl:when>
    <xsl:when test="$productType='Swaption'">    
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
        <xsl:when test="$elementValue='JPY'"/>
        <xsl:when test="$elementValue='NOK'"/>
        <xsl:when test="$elementValue='NZD'"/>        
        <xsl:when test="$elementValue='PLN'"/>
        <xsl:when test="$elementValue='SEK'"/>
        <xsl:when test="$elementValue='SKK'"/>        
        <xsl:when test="$elementValue='USD'"/>
        <xsl:when test="$elementValue='ZAR'"/>
        <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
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
        <xsl:when test="$elementValue='JPY'"/>
        <xsl:when test="$elementValue='NOK'"/>
        <xsl:when test="$elementValue='NZD'"/>        
        <xsl:when test="$elementValue='PLN'"/>
        <xsl:when test="$elementValue='SEK'"/>
        <xsl:when test="$elementValue='SGD'"/>
        <xsl:when test="$elementValue='SKK'"/>        
        <xsl:when test="$elementValue='USD'"/>
        <xsl:when test="$elementValue='ZAR'"/>
        <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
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
        <xsl:when test="$elementValue='JPY'"/>
        <xsl:when test="$elementValue='NZD'"/>
        <xsl:when test="$elementValue='SEK'"/>
        <xsl:when test="$elementValue='SGD'"/>
        <xsl:when test="$elementValue='USD'"/>
        <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
      </xsl:choose>
    </xsl:when>
    <xsl:otherwise>    
    </xsl:otherwise>
  </xsl:choose>

</xsl:template>



<xsl:template name="isValidDayCountFraction">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>
  <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> for product type of '<xsl:value-of select="$productType"/>'. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>

  <xsl:if test="$productType='IRS' or $productType='OIS' or $productType='Swaption'">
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
      <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
    </xsl:choose>
  </xsl:if>

  <xsl:if test="$productType='FRA'">
    <xsl:choose>
      <xsl:when test="$elementValue='ACT/365.FIXED'"/>
      <xsl:when test="$elementValue='ACT/360'"/>
      <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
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
    <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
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
    <xsl:otherwise>
      <error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error>
    </xsl:otherwise>
  </xsl:choose>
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
        <error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$elementName"/> is outside allowable range; minIncl=<xsl:value-of select="$minIncl"/>, maxIncl=<xsl:value-of select="$maxIncl"/>. Value = '<xsl:value-of select="$elementValue"/>'.</text></error>
      </xsl:if>
    </xsl:when>
    <xsl:otherwise>
      <error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$elementName"/> is not a valid integer number. Value = '<xsl:value-of select="$elementValue"/>'.</text></error>
    </xsl:otherwise>
  </xsl:choose>

</xsl:template>


<xsl:template name="isValidIMMCurrency">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>
  <xsl:variable name="errorText">rollConvention must not be equal to 'IMM' if trade currency is equal to '<xsl:value-of select="$elementValue"/>' (IMM Rolls not currently supported in SwapsWire for <xsl:value-of select="$elementValue"/>).</xsl:variable>
  <xsl:choose>
        <xsl:when test="$elementValue='AUD'"/>
        <xsl:when test="$elementValue='CAD'"/>
        <xsl:when test="$elementValue='CZK'"/>
        <xsl:when test="$elementValue='CHF'"/>
        <xsl:when test="$elementValue='DKK'"/>
        <xsl:when test="$elementValue='EUR'"/>
        <xsl:when test="$elementValue='GBP'"/>
        <xsl:when test="$elementValue='HKD'"/>
        <xsl:when test="$elementValue='IDR'"/>
        <xsl:when test="$elementValue='ILS'"/>
        <xsl:when test="$elementValue='INR'"/>
        <xsl:when test="$elementValue='HUF'"/>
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
    <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
  </xsl:choose>

</xsl:template>


<xsl:template name="isValidCSVIMMMonth">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="calculationPeriodFrequency"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>
  <xsl:variable name="errorText">When rollConvention is equal to 'IMM' and floating leg calculationPeriodFrequency is equal to '3M', '6M' or '1Y' <xsl:value-of select="$elementName"/> month must be Mar, Jun, Sep or Dec. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>

  <xsl:variable name="month"><xsl:value-of select="substring($elementValue,4,3)"/></xsl:variable>
  <xsl:choose>
      <xsl:when test="$calculationPeriodFrequency='3M' or $calculationPeriodFrequency='6M' or $calculationPeriodFrequency='1Y'">
        <xsl:choose>
          <xsl:when test="$month='Mar'"/>
          <xsl:when test="$month='Jun'"/>
          <xsl:when test="$month='Sep'"/>
          <xsl:when test="$month='Dec'"/>
         <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
      </xsl:choose>
    </xsl:when>
    <xsl:otherwise/>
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
        <error><context><xsl:value-of select="$context"/></context><text>*** The part of <xsl:value-of select="$elementName"/> left of fractional separator is outside allowable range; minIncl=<xsl:value-of select="$minIncl"/>, maxIncl=<xsl:value-of select="$maxIncl"/>. Value = '<xsl:value-of select="$elementValue"/>'.</text></error>
      </xsl:if>
    </xsl:when>
    <xsl:otherwise>
      <error><context><xsl:value-of select="$context"/></context><text>*** The part of <xsl:value-of select="$elementName"/> left of fractional separator is not a valid integer number. Value = '<xsl:value-of select="$elementValue"/>'.</text></error>
    </xsl:otherwise>
  </xsl:choose>

  <xsl:if test="string-length($elementValue) &gt; $maxDigits"><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$elementName"/> has too many digits to left of fractional separator; maxDigits=<xsl:value-of select="$maxDigits"/>. Value = '<xsl:value-of select="$elementValue"/>'.</text></error></xsl:if>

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
    <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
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
    <xsl:when test="$elementValue=''"/>
    <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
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
    <xsl:when test="string(number($elementValue)) !='NaN' and not(contains($elementValue,' ')) and not(contains($elementValue,'e')) and not(contains($elementValue,'E'))">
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


<xsl:template name="isValidNumber2">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="minIncl"/>
  <xsl:param name="maxIncl"/>
  <xsl:param name="maxDecs"/>
  <xsl:param name="context"/>

  <xsl:choose>
    <xsl:when test="string(number($elementValue)) !='NaN' and not(contains($elementValue,' ')) and not(contains($elementValue,'e')) and not(contains($elementValue,'E'))">
      <xsl:if test="number($elementValue) &lt; $minIncl or number($elementValue) &gt; $maxIncl">
        <error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$elementName"/> is outside allowable range; minIncl=<xsl:value-of select="$minIncl"/>, maxIncl=<xsl:value-of select="$maxIncl"/>. Value = '<xsl:value-of select="$elementValue"/>'.</text></error>
      </xsl:if>
      <xsl:if test="contains($elementValue,'.') and string-length(substring-after($elementValue,'.')) = 0">
        <error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$elementName"/> is not a valid number. At least one digit must follow decimal separator. Value = '<xsl:value-of select="$elementValue"/>'.</text></error>
      </xsl:if>
      <xsl:if test="contains($elementValue,'.') and string-length(substring-before($elementValue,'.')) = 0">
        <error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$elementName"/> is not a valid number. At least one digit must precede decimal separator. Value = '<xsl:value-of select="$elementValue"/>'.</text></error>
      </xsl:if>
    </xsl:when>  
    <xsl:otherwise>
      <error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$elementName"/> is not a valid number. Value = '<xsl:value-of select="$elementValue"/>'.</text></error>
    </xsl:otherwise>
  </xsl:choose>

  <xsl:if test="string-length(substring-after($elementValue,'.')) &gt; $maxDecs"><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$elementName"/> has too many decimal places; maxDecs=<xsl:value-of select="$maxDecs"/>. Value = '<xsl:value-of select="$elementValue"/>'.</text></error></xsl:if>

</xsl:template>


<xsl:template name="isValidPayRelativeTo">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>
  <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>

  <xsl:choose>
    <xsl:when test="$elementValue='CalculationPeriodEndDate'"/>
    <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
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
    <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
  </xsl:choose>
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
    <xsl:when test="$elementValue='Exercising Party Pays'"/>
    <xsl:otherwise>
      <error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error>
    </xsl:otherwise>
  </xsl:choose>
</xsl:template>


<xsl:template name="isValidResetRelativeTo">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>

  <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> for product type is '<xsl:value-of select="$productType"/>'. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>

  <xsl:if test="$productType='IRS' or $productType='CapFloor' or $productType='Swaption'">
    <xsl:choose>
      <xsl:when test="$elementValue='CalculationPeriodStartDate'"/>
      <xsl:when test="$elementValue='CalculationPeriodEndDate'"/>      
      <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
    </xsl:choose>
  </xsl:if>

  <xsl:if test="$productType='OIS'">
    <xsl:choose>
      <xsl:when test="$elementValue='CalculationPeriodEndDate'"/>
      <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
    </xsl:choose>
  </xsl:if>

</xsl:template>


<xsl:template name="isValidCSVRollConvention">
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
      <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
    </xsl:choose>
  </xsl:if>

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
    <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
  </xsl:choose>
</xsl:template>


<xsl:template name="isValidStubPosition">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>
  <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>

  <xsl:choose>
    <xsl:when test="$elementValue='Start'"/>
    <xsl:when test="$elementValue='End'"/>
    <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
  </xsl:choose>
</xsl:template>



<xsl:template name="isValid32nd">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>
  <xsl:variable name="errorText"> If swBondPrice is equal to 'F128' two characters to right of fractional separator in <xsl:value-of select="$elementName"/> are not in range 00 - 31. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>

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
    <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
  </xsl:choose>
</xsl:template>


<xsl:template name="isValid128th">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>
  <xsl:variable name="errorText"> If swBondPrice is equal to 'F128' third character to right of fractional separator in <xsl:value-of select="$elementName"/> must be '2', '+' or '6'. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>

  <xsl:choose>
    <xsl:when test="$elementValue=''"/>
    <xsl:when test="$elementValue='2'"/>
    <xsl:when test="$elementValue='+'"/>
    <xsl:when test="$elementValue='6'"/>
    <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
  </xsl:choose>
</xsl:template>


<xsl:template match="Allocation">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->

<!--Test that Allocation/DirectionReversed contains the value 'true' or 'false' if AllocatedTrade='true' -->
  <xsl:call-template name="isValidBoolean">
    <xsl:with-param name="elementName">DirectionReversed</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="DirectionReversed"/></xsl:with-param>
    <xsl:with-param name="testNumber"></xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>

<!-- Test that Allocation/Payer is NOT blank if AllocatedTrade='true' --> 
  <xsl:if test="Payer=''">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Missing Payer content. Value = '<xsl:value-of select="Payer"/>'.</text></error>
  </xsl:if>
<!-- Test that Allocation/Receiver is NOT blank if AllocatedTrade='true' -->
  <xsl:if test="Receiver=''">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Missing Receiver content. Value = '<xsl:value-of select="Receiver"/>'.</text></error>
  </xsl:if>

<!-- Test that Allocation/Amount is in the range 0.01 to 3999999999999.99 if AllocatedTrade='true' --> 
  <xsl:call-template name="isValidNumber">
    <xsl:with-param name="elementName">Amount</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="Amount"/></xsl:with-param>
    <xsl:with-param name="minIncl">0.01</xsl:with-param>
    <xsl:with-param name="maxIncl">3999999999999.99</xsl:with-param>
    <xsl:with-param name="maxDecs">2</xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>


<!-- Test that Allocation/IndependentAmount/Amount is in the range 0.01 to 999999999999.99 if present and AllocatedTrade='true' -->
  <xsl:if test="IndependentAmount">
    <xsl:call-template name="isValidNumber">
      <xsl:with-param name="elementName">IndependentAmount/Amount</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="IndependentAmount/Amount"/></xsl:with-param>
      <xsl:with-param name="minIncl">0.01</xsl:with-param>
      <xsl:with-param name="maxIncl">999999999999.99</xsl:with-param>
      <xsl:with-param name="maxDecs">2</xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>  
  </xsl:if>
  
  <xsl:if test="AllocAdditionalPayment">

<!-- Test that there no more than 2 Allocation/AllocAdditionalPayment if AllocatedTrade='true' -->
    <xsl:if test="count(AllocAdditionalPayment)>2">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** Unexpected number of AllocAdditionalPayment elements encountered. 0, 1 or 2 expected.</text></error>
    </xsl:if>
    
    <xsl:apply-templates select="AllocAdditionalPayment">
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:apply-templates> 

  </xsl:if>

<!--  Ignore Allocation/AdditionalField -->

</xsl:template>


<xsl:template match="AllocAdditionalPayment">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->


<!-- Test that Allocation/AllocAdditionalPayment/AddPaySequence is in the range 1 to 2 if AllocatedTrade='true' -->
    <xsl:call-template name="isValidNumber">
      <xsl:with-param name="elementName">AddPaySequence</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="AddPaySequence"/></xsl:with-param>
      <xsl:with-param name="minIncl">1</xsl:with-param>
      <xsl:with-param name="maxIncl">2</xsl:with-param>
      <xsl:with-param name="maxDecs">0</xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:call-template>  

<!-- Test that Allocation/AllocAdditionalPayment/DirectionReversed contains the value 'true' or 'false' --> 
  <xsl:call-template name="isValidBoolean">
    <xsl:with-param name="elementName">DirectionReversed</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="DirectionReversed"/></xsl:with-param>
    <xsl:with-param name="testNumber"></xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>
  
<!-- Test that Allocation/AllocAdditionalPayment/Amount is in the range 0.01 to 999999999999.99 if AllocatedTrade='true' -->
  <xsl:call-template name="isValidNumber">
    <xsl:with-param name="elementName">Amount</xsl:with-param>
    <xsl:with-param name="elementValue"><xsl:value-of select="Amount"/></xsl:with-param>
    <xsl:with-param name="minIncl">0.01</xsl:with-param>
    <xsl:with-param name="maxIncl">999999999999.99</xsl:with-param>
    <xsl:with-param name="maxDecs">2</xsl:with-param>
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:call-template>

</xsl:template>

<xsl:template name="isValidCSVDate">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>
  <xsl:variable name="errorText">Invalid date format for <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>


  <!--Tests for valid DD-MMMM-YYYY format. YYYY,DD must be digits. Checks YYYY gt 0, MMM is valid value and 0 lt DD lt= 31. Doesn't check day is valid for month, e.g. 29, 30, 31 tests.-->

  <xsl:choose>
    <xsl:when test="substring($elementValue,3,1)='-'">
      <xsl:choose>
        <xsl:when test="substring($elementValue,7,1)='-'">
          <xsl:choose>
            <xsl:when test="string(number(substring($elementValue,1,1)))!= 'NaN'">
              <xsl:choose>
                <xsl:when test="string(number(substring($elementValue,2,1)))!= 'NaN'">
                  <xsl:choose>
                    <xsl:when test="string(number(substring($elementValue,8,1)))!= 'NaN'">
                      <xsl:choose>
                        <xsl:when test="string(number(substring($elementValue,9,1)))!= 'NaN'">
                          <xsl:choose>
                            <xsl:when test="string(number(substring($elementValue,10,1)))!= 'NaN'">
                              <xsl:choose>
                                <xsl:when test="string(number(substring($elementValue,11,1)))!= 'NaN'">
                                  <xsl:choose>
                                    <xsl:when test="number(substring($elementValue,8,4)) != 0">
                                      <xsl:choose>
                                        <xsl:when test="number(substring($elementValue,1,2)) != 0 and number(substring($elementValue,1,2)) &lt; 32">
                                          <xsl:choose>
                                            <xsl:when test="substring($elementValue,4,3)='Jan'"/>
                                            <xsl:when test="substring($elementValue,4,3)='Feb'"/>
                                            <xsl:when test="substring($elementValue,4,3)='Mar'"/>
                                            <xsl:when test="substring($elementValue,4,3)='Apr'"/>
                                            <xsl:when test="substring($elementValue,4,3)='May'"/>
                                            <xsl:when test="substring($elementValue,4,3)='Jun'"/>
                                            <xsl:when test="substring($elementValue,4,3)='Jul'"/>
                                            <xsl:when test="substring($elementValue,4,3)='Aug'"/>
                                            <xsl:when test="substring($elementValue,4,3)='Sep'"/>
                                            <xsl:when test="substring($elementValue,4,3)='Oct'"/>
                                            <xsl:when test="substring($elementValue,4,3)='Nov'"/>
                                            <xsl:when test="substring($elementValue,4,3)='Dec'"/>
                                            <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
                                          </xsl:choose>
                                        </xsl:when>
                                        <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
                                      </xsl:choose>
                                    </xsl:when>
                                    <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
                                  </xsl:choose>
                                </xsl:when>
                                <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
                              </xsl:choose>
                            </xsl:when>
                            <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
                          </xsl:choose>
                        </xsl:when>
                        <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
                      </xsl:choose>
                    </xsl:when>
                    <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
                  </xsl:choose>
                </xsl:when>
                <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
              </xsl:choose>
            </xsl:when>
            <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
          </xsl:choose>
        </xsl:when>
        <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
      </xsl:choose>
    </xsl:when>
    <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
  </xsl:choose>



</xsl:template>

<xsl:template name="isValidCSVProductType">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>

  <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> if SWDML version = "<xsl:value-of select="$version"/>". Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>

  <xsl:if test="$version='1-0'">
    <xsl:choose>
      <xsl:when test="$elementValue='Single Currency Interest Rate Swap'"/>
      <xsl:when test="$elementValue='FRA'"/>
      <xsl:when test="$elementValue='OIS'"/>
      <xsl:when test="$elementValue='Swaption'"/>
      <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
    </xsl:choose>
  </xsl:if>

</xsl:template>

<xsl:template name="isValidCSVTenor">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>
  <xsl:variable name="errorText">Empty or invalid value <xsl:value-of select="$elementName"/> for product type of '<xsl:value-of select="$productType"/>'. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>

  <xsl:if test="string-length($elementValue)=2 or string-length($elementValue)=3 or string-length($elementValue)=4 or string-length($elementValue)=5 or string-length($elementValue)=6">
    <xsl:variable name="periodValue">
      <xsl:if test="string-length($elementValue)=2">
        <xsl:value-of select="substring($elementValue,2,1)"/>
      </xsl:if>
      <xsl:if test="string-length($elementValue)=3">
        <xsl:value-of select="substring($elementValue,3,1)"/>
      </xsl:if>
      <xsl:if test="string-length($elementValue)=4">
        <xsl:value-of select="substring($elementValue,4,1)"/>
      </xsl:if>
      <xsl:if test="string-length($elementValue)=5">
        <xsl:value-of select="substring($elementValue,5,1)"/>
      </xsl:if>
      <xsl:if test="string-length($elementValue)=6">
        <xsl:value-of select="substring($elementValue,6,1)"/>
      </xsl:if>
    </xsl:variable>
    <xsl:variable name="errorText1">Empty or invalid period value for element <xsl:value-of select="$elementName"/> for product type of '<xsl:value-of select="$productType"/>'. Value = '<xsl:value-of select="$periodValue"/>'.</xsl:variable>

    <xsl:variable name="multiplierValue">
      <xsl:if test="string-length($elementValue)=2">
        <xsl:value-of select="substring($elementValue,1,1)"/>
      </xsl:if>
      <xsl:if test="string-length($elementValue)=3">
        <xsl:value-of select="substring($elementValue,1,2)"/>
      </xsl:if>
      <xsl:if test="string-length($elementValue)=4">
        <xsl:value-of select="substring($elementValue,1,3)"/>
      </xsl:if>
      <xsl:if test="string-length($elementValue)=5">
        <xsl:value-of select="substring($elementValue,1,4)"/>
      </xsl:if>
      <xsl:if test="string-length($elementValue)=6">
        <xsl:value-of select="substring($elementValue,1,5)"/>
      </xsl:if>
    </xsl:variable>

    <xsl:if test="not($productType='OIS')">
      <xsl:choose>
        <xsl:when test="$periodValue='D'"/>
        <xsl:when test="$periodValue='W'"/>
        <xsl:when test="$periodValue='M'"/>
        <xsl:when test="$periodValue='Y'"/>
        <xsl:when test="$periodValue='T'"/>
        <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText1"/></text></error></xsl:otherwise>
      </xsl:choose>
    </xsl:if>

    <xsl:if test="$productType='OIS'">
      <xsl:choose>
        <xsl:when test="$periodValue='D'"/>
        <xsl:when test="$periodValue='M'"/>
        <xsl:when test="$periodValue='Y'"/>
        <xsl:when test="$periodValue='T'"/>
        <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText1"/></text></error></xsl:otherwise>
      </xsl:choose>
    </xsl:if>

    <xsl:variable name="errorText2">Empty or invalid period multiplier for element <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>

    <xsl:choose>
      <xsl:when test="not(contains($multiplierValue,'.')) and not(contains($multiplierValue,'e')) and not(contains($multiplierValue,'E'))">
        <xsl:if test="string(number($multiplierValue)) ='NaN'">
          <error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText2"/></text></error>
        </xsl:if>
      </xsl:when>
      <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText2"/></text></error></xsl:otherwise>
    </xsl:choose>

  </xsl:if>

  <xsl:if test="not(string-length($elementValue)=2) and not(string-length($elementValue)=3) and not(string-length($elementValue)=4) and not(string-length($elementValue)=5) and not(string-length($elementValue)=6)">
    <error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error>
  </xsl:if>
  
</xsl:template>

<xsl:template name="formatCSVDateForComparison">
  <xsl:param name="date"/>

  <xsl:variable name="month">
    <xsl:value-of select="substring($date,4,3)"/>
  </xsl:variable>
  <xsl:value-of select="substring($date,8,4)"/><xsl:choose>
    <xsl:when test="$month='Jan'">01</xsl:when>
    <xsl:when test="$month='Feb'">02</xsl:when>
    <xsl:when test="$month='Mar'">03</xsl:when>
    <xsl:when test="$month='Apr'">04</xsl:when>
    <xsl:when test="$month='May'">05</xsl:when>
    <xsl:when test="$month='Jun'">06</xsl:when>
    <xsl:when test="$month='Jul'">07</xsl:when>
    <xsl:when test="$month='Aug'">08</xsl:when>
    <xsl:when test="$month='Sep'">09</xsl:when>
    <xsl:when test="$month='Oct'">10</xsl:when>
    <xsl:when test="$month='Nov'">11</xsl:when>
    <xsl:when test="$month='Dec'">12</xsl:when>
    <xsl:otherwise>???</xsl:otherwise>
  </xsl:choose><xsl:value-of select="substring($date,1,2)"/>

</xsl:template>

<xsl:template name="isValidCSVRollsType">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>
  <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>

  <xsl:choose>
    <xsl:when test="$elementValue='Standard'"/>
    <xsl:when test="$elementValue='IMM'"/>
    <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
  </xsl:choose>
</xsl:template>

<xsl:template name="isValidCSVBusinessDayConvention">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>
  <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>

  <xsl:choose>
    <xsl:when test="$elementValue='MODF'"/>
    <xsl:when test="$elementValue='FOLL'"/>
    <xsl:when test="$elementValue='PREC'"/>
    <xsl:when test="$elementValue='NONE'"/>
    <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
  </xsl:choose>
</xsl:template>

<xsl:template name="isValidCSVBusinessCenter">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>
  <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
  <xsl:variable name="elementValueRemainder">
    <xsl:choose>
      <xsl:when test="contains($elementValue,';')">
        <xsl:value-of select="substring-after($elementValue,';')"/>
      </xsl:when>
      <xsl:otherwise>
        <xsl:value-of select="$elementValue"/>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:variable>
  
  <xsl:variable name="initialTestBit">
    <xsl:choose>
      <xsl:when test="contains($elementValue,';')">
        <xsl:value-of select="substring-before($elementValue,';')"/>
      </xsl:when>
      <xsl:otherwise>
        <xsl:choose>
          <xsl:when test="contains($elementValue,' ')">
            <xsl:value-of select="substring-after($elementValue,' ')"/>
          </xsl:when>
          <xsl:otherwise>
            <xsl:value-of select="$elementValue"/>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:variable>

  <xsl:variable name="testBit">
    <xsl:choose>
      <xsl:when test="contains($initialTestBit,' ')">
        <xsl:value-of select="substring-after($initialTestBit,' ')"/>
      </xsl:when>
      <xsl:otherwise>
        <xsl:value-of select="$initialTestBit"/>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:variable>
  
  <xsl:choose>
    <xsl:when test="contains($elementValue,';')">
        <xsl:call-template name="isValidBusinessCenter">
          <xsl:with-param name="elementName"><xsl:value-of select="$elementName"/></xsl:with-param>
          <xsl:with-param name="elementValue"><xsl:value-of select="$testBit"/></xsl:with-param>
          <xsl:with-param name="testNumber"></xsl:with-param>
        </xsl:call-template>
        <xsl:call-template name="isValidCSVBusinessCenter">
          <xsl:with-param name="elementName"><xsl:value-of select="$elementName"/></xsl:with-param>
          <xsl:with-param name="elementValue"><xsl:value-of select="$elementValueRemainder"/></xsl:with-param>
          <xsl:with-param name="testNumber"></xsl:with-param>
        </xsl:call-template>
    </xsl:when>
    <xsl:otherwise>
      <xsl:call-template name="isValidBusinessCenter">
        <xsl:with-param name="elementName"><xsl:value-of select="$elementName"/></xsl:with-param>
        <xsl:with-param name="elementValue"><xsl:value-of select="$testBit"/></xsl:with-param>
        <xsl:with-param name="testNumber"></xsl:with-param>
      </xsl:call-template>
    </xsl:otherwise>
  </xsl:choose>

</xsl:template>

<xsl:template name="isValidCSVCompoundingMethod">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>
  <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>

  <xsl:choose>
    <xsl:when test="$elementValue='F'"/>
    <xsl:when test="$elementValue='S'"/>
    <xsl:when test="$elementValue='N'"/>
    <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
  </xsl:choose>
</xsl:template>

<xsl:template name="isValidCSVBreakCalculationMethod">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>
  <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>

  <xsl:choose>
    <xsl:when test="$elementValue='Adjusted'"/>
    <xsl:when test="$elementValue='Unadjusted'"/>
    <xsl:when test="$elementValue='Standard'"/>
    <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
  </xsl:choose>
</xsl:template>

<xsl:template name="isValidCSVBreakOptionA">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>
  <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>

  <xsl:choose>
    <xsl:when test="$elementValue='OM'"/>
    <xsl:when test="$elementValue='M'"/>
    <xsl:when test="$elementValue='OUM'"/>
    <xsl:when test="$elementValue='OUO'"/>
    <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
  </xsl:choose>
</xsl:template>

<xsl:template name="isValidCSVBreakSettlement">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>
  <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>

  <xsl:choose>
    <xsl:when test="$elementValue='Cash Price'"/>
    <xsl:when test="$elementValue='Cash Price - Alternate Method'"/>
    <xsl:when test="$elementValue='Par Yield Curve - Unadjusted'"/>
    <xsl:when test="$elementValue='Par Yield Curve - Adjusted'"/>
    <xsl:when test="$elementValue='Zero Coupon Yield - Adjusted'"/>
    <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
  </xsl:choose>
</xsl:template>

<xsl:template name="isValidCSVBreakSource">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>
  <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>

  <xsl:choose>
    <xsl:when test="$elementValue='Reference Banks'"/>
    <xsl:when test="$elementValue='ISDA Source'"/>
<!-- Commenting out as an aside to ISDA 2006 enhancements. Unknown why this is here. If no advers effects from it being commented it can be deleted
    <xsl:when test="$elementValue=' Page '"/>
-->
    <xsl:when test="starts-with($elementValue,'Telerate Page ')"/>
    <xsl:when test="starts-with($elementValue,'Reuters Page ')"/>
    <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
  </xsl:choose>
</xsl:template>

<xsl:template name="isValidCSVBreakReferenceBanks">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>
  <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
  
  <xsl:choose>
    <xsl:when test="contains($elementValue,'Agreed on exercise')">
    </xsl:when>
    <xsl:otherwise>
      <xsl:if test="contains($elementValue,';')">
        <xsl:variable name="remainder1"><xsl:value-of select="substring-after($elementValue,';')"/></xsl:variable>
        <xsl:if test="contains($remainder1,';')">
          <xsl:variable name="remainder2"><xsl:value-of select="substring-after($remainder1,';')"/></xsl:variable>
          <xsl:if test="contains($remainder2,';')">
            <xsl:variable name="remainder3"><xsl:value-of select="substring-after($remainder2,';')"/></xsl:variable>
            <xsl:if test="contains($remainder3,';')">
              <xsl:variable name="remainder4"><xsl:value-of select="substring-after($remainder3,';')"/></xsl:variable>
              <xsl:if test="contains($remainder4,';')">
                <xsl:variable name="remainder5"><xsl:value-of select="substring-after($remainder4,';')"/></xsl:variable>
                <xsl:if test="contains($remainder5,';')">
                  <error><context><xsl:value-of select="$context"/></context><text>*** Too many reference banks</text></error>
                </xsl:if>
              </xsl:if>
            </xsl:if>
          </xsl:if>
        </xsl:if>
      </xsl:if>
    </xsl:otherwise>
  </xsl:choose>

</xsl:template>

<xsl:template name="isValidCSVBreakCalcAgentA">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="breakOptionA"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>
  <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>

  <xsl:choose>
    <xsl:when test="$breakOptionA='M'">
      <xsl:choose>
        <xsl:when test="$elementValue='As Specified in Master Agreement'"/>
        <xsl:when test="$elementValue='Joint'"/>
        <xsl:when test="$elementValue='My Entity'"/>
        <xsl:when test="$elementValue='Other Entity'"/>
        <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
      </xsl:choose>
    </xsl:when>
    <xsl:when test="$breakOptionA='OM'">
      <xsl:choose>
        <xsl:when test="$elementValue='As Specified in Master Agreement'"/>
        <xsl:when test="$elementValue='Joint'"/>
        <xsl:when test="$elementValue='My Entity'"/>
        <xsl:when test="$elementValue='Non-Exercising Party'"/>
        <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
      </xsl:choose>
    </xsl:when>
  </xsl:choose>
</xsl:template>


<xsl:template name="compareTwoCSVDates">
  <xsl:param name="elementName1"/>
  <xsl:param name="elementValue1"/>
  <xsl:param name="elementName2"/>
  <xsl:param name="elementValue2"/>
  <xsl:param name="operator"/>
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>
  <!--<xsl:value-of select="$newContext"/>-->
  <xsl:variable name="errorText"><xsl:value-of select="$elementName1"/> should be <xsl:value-of select="$operator"/> then <xsl:value-of select="$elementName2"/>. Value1 = '<xsl:value-of select="$elementValue1"/>' not <xsl:value-of select="$operator"/> than Value2 = '<xsl:value-of select="$elementValue2"/>'.</xsl:variable>


  <xsl:variable name="value1">
    <xsl:call-template name="formatCSVDateForComparison">
      <xsl:with-param name="date">
        <xsl:value-of select="$elementValue1"/>
      </xsl:with-param>
    </xsl:call-template>
  </xsl:variable>

  <xsl:variable name="value2">
    <xsl:call-template name="formatCSVDateForComparison">
      <xsl:with-param name="date">
        <xsl:value-of select="$elementValue2"/>
      </xsl:with-param>
    </xsl:call-template>
  </xsl:variable>

  <xsl:choose>
    <xsl:when test="$operator='greater'">
      <xsl:if test="not(number($value1) &gt; number($value2))">
<error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error>
      </xsl:if>
    </xsl:when>
    <xsl:when test="$operator='greaterOrEqual'">
      <xsl:if test="not(number($value1) &gt;= number($value2))">
<error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error>
      </xsl:if>
    </xsl:when>
    <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** In compareTwoCSVDates: unsupported operator "<xsl:value-of select="$operator"/>"</text></error></xsl:otherwise>
  </xsl:choose>

</xsl:template>


<xsl:template name="isValidCSVTime">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>
  <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>

  <xsl:choose>
    <xsl:when test="$elementValue='12am'"/>
    <xsl:when test="$elementValue='1am'"/>
    <xsl:when test="$elementValue='2am'"/>
    <xsl:when test="$elementValue='3am'"/>
    <xsl:when test="$elementValue='4am'"/>
    <xsl:when test="$elementValue='5am'"/>
    <xsl:when test="$elementValue='6am'"/>
    <xsl:when test="$elementValue='7am'"/>
    <xsl:when test="$elementValue='8am'"/>
    <xsl:when test="$elementValue='9am'"/>
    <xsl:when test="$elementValue='10am'"/>
    <xsl:when test="$elementValue='11am'"/>
    <xsl:when test="$elementValue='12pm'"/>
    <xsl:when test="$elementValue='12noon'"/>
    <xsl:when test="$elementValue='1pm'"/>
    <xsl:when test="$elementValue='2pm'"/>
    <xsl:when test="$elementValue='3pm'"/>
    <xsl:when test="$elementValue='4pm'"/>
    <xsl:when test="$elementValue='5pm'"/>
    <xsl:when test="$elementValue='6pm'"/>
    <xsl:when test="$elementValue='7pm'"/>
    <xsl:when test="$elementValue='8pm'"/>
    <xsl:when test="$elementValue='9pm'"/>
    <xsl:when test="$elementValue='10pm'"/>
    <xsl:when test="$elementValue='11pm'"/>
    <xsl:otherwise>
      <error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error>
    </xsl:otherwise>
  </xsl:choose>
</xsl:template>

<xsl:template name="isValidCSVBlank">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>
  <xsl:variable name="errorText">Invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'. Should be blank</xsl:variable>

  <xsl:choose>
    <xsl:when test="$elementValue=''"/>
    <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
  </xsl:choose>
</xsl:template>

<xsl:template name="isValidCSVNotBlank">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>
  <xsl:variable name="errorText">Invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'. Should not be blank</xsl:variable>

  <xsl:choose>
    <xsl:when test="not($elementValue='')"/>
    <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
  </xsl:choose>
</xsl:template>

<xsl:template name="isValidCSVExchangeUnderlyingCurrency">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>
  <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/> to assoicate bonds. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>

  <xsl:choose>
    <xsl:when test="$elementValue='USD'"/>
    <xsl:when test="$elementValue='CAD'"/>
    <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
  </xsl:choose>
</xsl:template>

<xsl:template name="isValidCSVPayRec">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>
  <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>

  <xsl:choose>
    <xsl:when test="$elementValue='Pay'"/>
    <xsl:when test="$elementValue='Rec'"/>
    <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
  </xsl:choose>
</xsl:template>

<xsl:template name="isValidBondPrice">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="testNumber"/>
  <xsl:param name="context"/>
  <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
  
  <xsl:if test="Currency='USD'">
    <xsl:choose>

      <xsl:when test="not($elementValue='')">
        <xsl:choose>

          <xsl:when test="contains($elementValue,'-')">

            <xsl:call-template name="isValidIntegerNumber2">
              <xsl:with-param name="elementName">$elementName</xsl:with-param>
              <xsl:with-param name="elementValue"><xsl:value-of select="substring-before($elementValue,'-')"/></xsl:with-param>
              <xsl:with-param name="minIncl">0</xsl:with-param>
              <xsl:with-param name="maxIncl">999</xsl:with-param>
              <xsl:with-param name="maxDigits">3</xsl:with-param>
              <xsl:with-param name="context"><xsl:value-of select="$context"/></xsl:with-param>
            </xsl:call-template>

            <xsl:call-template name="isValid32nd">
              <xsl:with-param name="elementName">$elementName</xsl:with-param>
              <xsl:with-param name="elementValue"><xsl:value-of select="substring(substring-after($elementValue,'-'),1,2)"/></xsl:with-param>
              <xsl:with-param name="testNumber"></xsl:with-param>
              <xsl:with-param name="context"><xsl:value-of select="$context"/></xsl:with-param>
            </xsl:call-template>

            <xsl:call-template name="isValid128th">
              <xsl:with-param name="elementName">$elementName</xsl:with-param>
              <xsl:with-param name="elementValue"><xsl:value-of select="substring(substring-after($elementValue,'-'),3)"/></xsl:with-param>
              <xsl:with-param name="testNumber"></xsl:with-param>
              <xsl:with-param name="context"><xsl:value-of select="$context"/></xsl:with-param>
            </xsl:call-template>

          </xsl:when>
          <xsl:otherwise>
		  <error><context><xsl:value-of select="$context"/></context><text>*** If Currency is equal to 'USD' <xsl:value-of select="$elementName"/> must contain '-' fractional separator. Value = '<xsl:value-of select="$elementValue"/>'.</text></error>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:when>
      <xsl:otherwise>
        <error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error>
      </xsl:otherwise>
    </xsl:choose>
  </xsl:if>

  <xsl:if test="Currency='CAD'">
    <xsl:call-template name="isValidNumber2">
      <xsl:with-param name="elementName">$elementName</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="$elementValue"/></xsl:with-param>
      <xsl:with-param name="minIncl">0</xsl:with-param>
      <xsl:with-param name="maxIncl">999.99999</xsl:with-param>
      <xsl:with-param name="maxDecs">5</xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$context"/></xsl:with-param>
    </xsl:call-template>
  </xsl:if>
</xsl:template>

 <xsl:template name="isValidCSVOptionStyle">
   <xsl:param name="elementName"/>
   <xsl:param name="elementValue"/>
   <xsl:param name="testNumber"/>
   <xsl:param name="context"/>
   <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
 
   <xsl:choose>
     <xsl:when test="$elementValue='European'"/>
     <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
   </xsl:choose>
 </xsl:template>
 
 <xsl:template name="isValidCSVOptionType">
   <xsl:param name="elementName"/>
   <xsl:param name="elementValue"/>
   <xsl:param name="testNumber"/>
   <xsl:param name="context"/>
   <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
 
   <xsl:choose>
     <xsl:when test="$elementValue='Straddle'"/>
     <xsl:when test="$elementValue='Payers'"/>
     <xsl:when test="$elementValue='Receivers'"/>
     <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
   </xsl:choose>
 </xsl:template>
 
 <xsl:template name="isValidCSVOptionCalcAgent">
   <xsl:param name="elementName"/>
   <xsl:param name="elementValue"/>
   <xsl:param name="testNumber"/>
   <xsl:param name="context"/>
   <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
 
   <xsl:choose>
     <xsl:when test="$elementValue='Joint'"/>
     <xsl:when test="$elementValue='Buyer'"/>
     <xsl:when test="$elementValue='Seller'"/>
     <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
   </xsl:choose>
 </xsl:template>
 
 <xsl:template name="isValidCSVOptionSettlement">
   <xsl:param name="elementName"/>
   <xsl:param name="elementValue"/>
   <xsl:param name="testNumber"/>
   <xsl:param name="context"/>
   <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
 
   <xsl:choose>
     <xsl:when test="$elementValue='Cash'"/>
     <xsl:when test="$elementValue='Physical'"/>
     <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
   </xsl:choose>
 
 </xsl:template>
 
 <xsl:template name="isValidCSVOptionCashSettlementMethod">
   <xsl:param name="elementName"/>
   <xsl:param name="elementValue"/>
   <xsl:param name="testNumber"/>
   <xsl:param name="context"/>
   <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
 
   <xsl:choose>
     <xsl:when test="$elementValue='Cash Price'"/>
     <xsl:when test="$elementValue='Cash Price - Alternate Method'"/>
     <xsl:when test="$elementValue='Par Yield Curve - Adjusted'"/>
     <xsl:when test="$elementValue='Zero Coupon Yield - Adjusted'"/>
     <xsl:when test="$elementValue='Par Yield Curve - Unadjusted'"/>
     <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
   </xsl:choose>
 </xsl:template>
 
 <xsl:template name="isValidCSVOptionCashSettlementQuotationRate">
   <xsl:param name="elementName"/>
   <xsl:param name="elementValue"/>
   <xsl:param name="testNumber"/>
   <xsl:param name="context"/>
   <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
 
   <xsl:choose>
     <xsl:when test="$elementValue='Bid'"/>
     <xsl:when test="$elementValue='Ask'"/>
     <xsl:when test="$elementValue='Mid'"/>
     <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
   </xsl:choose>
 
 </xsl:template>
 
 <xsl:template name="isValidCSVOptionCashSettlementRateSource">
   <xsl:param name="elementName"/>
   <xsl:param name="elementValue"/>
   <xsl:param name="testNumber"/>
   <xsl:param name="context"/>
   <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
 
   <xsl:choose>
     <xsl:when test="starts-with($elementValue,'Page')"/>
     <xsl:when test="$elementValue='ISDA Source'"/>
     <xsl:when test="$elementValue='Reference Banks'"/>
     <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
   </xsl:choose>

 </xsl:template>
 
 <xsl:template name="isValidCSVStraddle">
   <xsl:param name="elementName"/>
   <xsl:param name="elementValue"/>
   <xsl:param name="testNumber"/>
   <xsl:param name="context"/>
   <xsl:variable name="errorText">Empty or invalid <xsl:value-of select="$elementName"/>. Value = '<xsl:value-of select="$elementValue"/>'.</xsl:variable>
 
   <xsl:choose>
     <xsl:when test="$elementValue='Put'"/>
     <xsl:when test="$elementValue='Call'"/>
     <xsl:otherwise><error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$errorText"/></text></error></xsl:otherwise>
   </xsl:choose>
 
 </xsl:template>

</xsl:stylesheet>

