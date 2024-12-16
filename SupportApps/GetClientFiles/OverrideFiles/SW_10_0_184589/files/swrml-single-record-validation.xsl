<?xml version="1.0" ?>
<!-- v1.00 Initial version (Christian Kjaeldgaard) -->
<!-- v1.01 Changes required to make swrIssuer optional (Christian Kjaeldgaard) -->
<!-- v1.02 Various changes to tighten validation (Guy Gurden) -->

<xsl:stylesheet xmlns:xsl="http://www.w3.org/1999/XSL/Transform" version="1.0">

<xsl:template match="SWRML">
  <xsl:variable name="newContext">In <xsl:value-of select="local-name()"/></xsl:variable>
  <results>

    <xsl:apply-templates select="swrHeader">
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:apply-templates>

    <xsl:apply-templates select="swrReferenceEntity">
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:apply-templates>

    <xsl:apply-templates select="swrReferenceObligation">
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
    </xsl:apply-templates>
  </results>
</xsl:template>


<xsl:template match="swrHeader">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>

  <!-- Test that the data source name (swrDataSourceName) is not empty -->
  <xsl:if test="swrDataSourceName">
    <xsl:if test="string-length(swrDataSourceName) &lt; 1">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** swrDataSourceName element is present but empty.</text></error>
    </xsl:if>
  </xsl:if>

</xsl:template>


<xsl:template match="swrReferenceEntity">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>](<xsl:value-of select="swrEntityName"/>)</xsl:variable>

  <!-- Test that the internal entity identifier (swrInternalEntityId) is not empty -->
  <xsl:if test="swrInternalEntityId">
    <xsl:if test="string-length(swrInternalEntityId) &lt; 1">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** Internal entity identifier (swrInternalEntityId) element is present but empty.</text></error>
    </xsl:if>
  </xsl:if>

  <!-- Test that the internal entity identifier (swrInternalEntityId) is unique within the submission file -->
  <xsl:variable name="swrInternalEntityId"><xsl:value-of select="swrInternalEntityId"/></xsl:variable>
  <xsl:if test="count(/SWRML/swrReferenceEntity[swrInternalEntityId=$swrInternalEntityId]) &gt; 1">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Internal entity identifier (swrInternalEntityId) is not unique within the submission file. Value = '<xsl:value-of select="$swrInternalEntityId"/>'.</text></error>
  </xsl:if>

  <!-- Test that the reference entity name (swrEntityName) is not empty -->
  <xsl:if test="swrEntityName">
    <xsl:if test="string-length(swrEntityName) &lt; 1">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** Reference entity name (swrEntityName) element is present but empty.</text></error>
    </xsl:if>
  </xsl:if>

  <!-- Test that the reference entity name (swrEntityName) is unique within the submission file -->
  <xsl:variable name="swrEntityName"><xsl:value-of select="swrEntityName"/></xsl:variable>
  <xsl:if test="count(/SWRML/swrReferenceEntity[swrEntityName=$swrEntityName]) &gt; 1">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Reference entity name (swrEntityName) is not unique within the submission file. Value = '<xsl:value-of select="$swrEntityName"/>'.</text></error>
  </xsl:if>

  <!-- Test that the reference entity identifier (swrInternalEntityId) is referenced by a reference obligation, or if not, that exactly one reference entity exists -->
  <xsl:variable name="referenceEntityLookupCount"><xsl:value-of select="count(/SWRML/swrReferenceObligation/swrBond/swrIssuer[swrInternalEntityId=$swrInternalEntityId]/swrInternalEntityId) + count(/SWRML/swrReferenceObligation/swrBond/swrGuarantor[swrInternalEntityId=$swrInternalEntityId]/swrInternalEntityId)"/></xsl:variable>
  <xsl:variable name="referenceEntityCount"><xsl:value-of select="count(/SWRML/swrReferenceEntity)"/></xsl:variable>
  <xsl:if test="$referenceEntityLookupCount=0">
    <xsl:if test="$referenceEntityCount &gt; 1">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** Reference entity where swrInternalEntityId = '<xsl:value-of select="$swrInternalEntityId"/>' is not referenced by any reference obligation. If unreferenced, only one reference entity must be present in the submission file (<xsl:value-of select="$referenceEntityCount"/> found).</text></error>
    </xsl:if>
  </xsl:if>

  <xsl:if test="swrREDEntityId"> 
    <xsl:variable name="redEntity"><xsl:value-of select="swrREDEntityId"/></xsl:variable>

    <!-- Test that the RED entity identifier (swrREDEntityId) has the required 6 character length -->
    <xsl:if test="string-length($redEntity) &lt; 6">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** RED entity identifier (swrREDEntityId) string length is less than required 6 characters. Value = '<xsl:value-of select="$redEntity"/>', length = <xsl:value-of select="string-length($redEntity)"/>.</text></error>
    </xsl:if>

    <!-- Test that the RED entity identifier (swrREDEntityId) is unique within the submission file -->
    <xsl:if test="count(/SWRML/swrReferenceEntity[swrREDEntityId=$redEntity]) &gt; 1">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** RED entity identifier (swrREDEntityId) is not unique within the submission file. Value = '<xsl:value-of select="$redEntity"/>'.</text></error>
    </xsl:if>
  </xsl:if>

</xsl:template>


<xsl:template match="swrReferenceObligation">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/></xsl:variable>

  <!-- Test that zero or one reference obligation (swrBond) is present within the submission file -->
  <xsl:variable name="referenceObligationCount"><xsl:value-of select="count(/SWRML/swrReferenceObligation/swrBond)"/></xsl:variable>
  <xsl:if test="$referenceObligationCount &gt; 1">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** At most one reference obligation (swrBond) can be present for a single record update (<xsl:value-of select="$referenceObligationCount"/> found).</text></error>
  </xsl:if>

  <xsl:apply-templates select="swrBond">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>
  
</xsl:template>


<xsl:template match="swrBond">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>]<xsl:choose><xsl:when test="swrIsin">(ISIN = '<xsl:value-of select="swrIsin"/>')</xsl:when><xsl:when test="swrCusip">(CUSIP = '<xsl:value-of select="swrCusip"/>')</xsl:when></xsl:choose></xsl:variable>

  <!-- Test that there is at least one of either swrIssuer or swrGuarantor present within swrBond -->
  <xsl:if test="count(swrIssuer) + count(swrGuarantor) = 0">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** At least one of either swrIssuer or swrGuarantor must be present within swrBond.</text></error>
  </xsl:if>

  <!-- Test that the currency code (swrCurrency) has the required 3 character length -->
  <xsl:variable name="ccy"><xsl:value-of select="swrCurrency"/></xsl:variable>
   <xsl:if test="string-length($ccy) &lt; 3">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** swrCurrency string length is less than required 3 characters. Value = '<xsl:value-of select="$ccy"/>', length = <xsl:value-of select="string-length($ccy)"/>.</text></error>
  </xsl:if>

  <xsl:if test="swrIsin"> 
    <!-- Test that the ISIN code (swrIsin) is unique within the submission file -->
    <xsl:variable name="isin"><xsl:value-of select="swrIsin"/></xsl:variable>
    <xsl:if test="count(/SWRML/swrReferenceObligation/swrBond[swrIsin=$isin]) &gt; 1">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** ISIN identifier (swrIsin) is not unique within the submission file. Value = '<xsl:value-of select="$isin"/>'.</text></error>
    </xsl:if>

    <!-- Test that the ISIN code (swrIsin) has a valid check digit -->
    <xsl:call-template name="validateIsinCheckDigit">
      <xsl:with-param name="elementName">swrIsin</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="$isin"/></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>    
    </xsl:call-template>

    <!-- Test that the ISIN code (swrIsin) has the required 12 character length -->
    <xsl:if test="string-length($isin) &lt; 12">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** ISIN identifier (swrIsin) string length is less than required 12 characters. Value = '<xsl:value-of select="$isin"/>', length = <xsl:value-of select="string-length($isin)"/>.</text></error>
    </xsl:if>
  </xsl:if>

  <xsl:if test="swrCusip">
    <!-- Test that the CUSIP code (swrCusip) has the required 9 character length -->
    <xsl:variable name="cusip"><xsl:value-of select="swrCusip"/></xsl:variable>
     <xsl:if test="string-length($cusip) &lt; 9">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** CUSIP identifier (swrCusip) string length is less than required 9 characters. Value = '<xsl:value-of select="$cusip"/>', length = <xsl:value-of select="string-length($cusip)"/>.</text></error>
    </xsl:if>

    <!-- Test that the CUSIP code (swrCusip) is unique within the submission file -->
    <xsl:if test="count(/SWRML/swrReferenceObligation/swrBond[swrCusip=$cusip]) &gt; 1">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** CUSIP identifier (swrCusip) is not unique within the submission file. Value = '<xsl:value-of select="$cusip"/>'.</text></error>
    </xsl:if>

    <!-- Test that the CUSIP code (swrCusip) has a valid check digit -->
    <xsl:call-template name="validateCusipCheckDigit">
      <xsl:with-param name="elementName">swrCusip</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="$cusip"/></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>    
    </xsl:call-template>
  </xsl:if>

  <!-- Test that either swrIsin or swrCusip is present within swrBond -->
  <xsl:if test="not(swrCusip or swrIsin)">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** Either ISIN or CUSIP identifier (swrIsin or swrCusip) must be present, but both were found to be missing or empty.</text></error>
  </xsl:if>

  <xsl:apply-templates select="swrIssuer">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>

  <xsl:apply-templates select="swrGuarantor">
    <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>
  </xsl:apply-templates>

</xsl:template>


<xsl:template match="swrIssuer|swrGuarantor">
  <xsl:param name="context"/>
  <xsl:variable name="newContext"><xsl:value-of select="$context"/>/<xsl:value-of select="local-name()"/>[<xsl:number value="position()"/>]</xsl:variable>

  <!-- Test that the internal id (swrInternalEntityId) exists on a reference entity within the submission file -->
  <!-- Test that the internal entity identifier (swrInternalEntityId) is not empty -->
  <xsl:variable name="internalId"><xsl:value-of select="swrInternalEntityId"/></xsl:variable>
  <xsl:choose>
    <xsl:when test="not($internalId = '')">
      <xsl:variable name="entityLookup"><xsl:value-of select="/SWRML/swrReferenceEntity[swrInternalEntityId=$internalId]/swrInternalEntityId"/></xsl:variable>
      <xsl:if test="$entityLookup = ''">
        <error><context><xsl:value-of select="$newContext"/></context><text>*** No corresponding reference entity (/SWRML/swrReferenceEntity/swrInternalEntityId) found for internal entity identifier code of '<xsl:value-of select="$internalId"/>'.</text></error>
      </xsl:if>
    </xsl:when>
    <xsl:otherwise>
        <error><context><xsl:value-of select="$newContext"/></context><text>*** Internal entity identifier (swrInternalEntityId) element is present but empty.</text></error>
    </xsl:otherwise>
  </xsl:choose>

  <!-- Test that the internal pair identifier (swrInternalPairId) is not empty -->
  <xsl:if test="swrInternalPairId">
    <xsl:if test="string-length(swrInternalPairId) &lt; 1">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** Internal pair identifier (swrInternalPairId) element is present but empty.</text></error>
    </xsl:if>
  </xsl:if>

  <!-- Test that the internal pair identifier (swrInternalPairId) is unique within the submission file -->  
  <xsl:variable name="internalPairId"><xsl:value-of select="swrInternalPairId"/></xsl:variable>  
  <xsl:if test="(count(/SWRML/swrReferenceObligation/swrBond/swrGuarantor[swrInternalPairId=$internalPairId]) + count(/SWRML/swrReferenceObligation/swrBond/swrIssuer[swrInternalPairId=$internalPairId])) &gt; 1">
    <error><context><xsl:value-of select="$newContext"/></context><text>*** Internal pair identifier (swrInternalPairId) is not unique within the submission file. Value = '<xsl:value-of select="$internalPairId"/>'.</text></error>
  </xsl:if>

  <xsl:if test="swrREDPairId">
    <xsl:variable name="red"><xsl:value-of select="swrREDPairId"/></xsl:variable>

    <!-- Test that the RED pair identifier (swrREDPairId) has the required 9 character length -->
    <xsl:if test="$red!=''">
      <xsl:if test="string-length($red) &lt; 9">
        <error><context><xsl:value-of select="$newContext"/></context><text>*** RED pair identifier (swrREDPairId) string length is less than required 9 characters. Value = '<xsl:value-of select="$red"/>', length = <xsl:value-of select="string-length($red)"/>.</text></error>
      </xsl:if>
    </xsl:if>
    
    <!-- Test that the RED pair identifier (swrREDPairId) is unique within the submission file -->  
    <xsl:if test="(count(/SWRML/swrReferenceObligation/swrBond/swrGuarantor[swrREDPairId=$red]) + count(/SWRML/swrReferenceObligation/swrBond/swrIssuer[swrREDPairId=$red])) &gt; 1">
      <error><context><xsl:value-of select="$newContext"/></context><text>*** RED pair identifier (swrREDPairId) is not unique within the submission file. Value = '<xsl:value-of select="$red"/>'.</text></error>
    </xsl:if>

    <!-- Test that the RED pair identifier code (swrREDPairId) has a valid check digit per the CUSIP algorithm -->
    <xsl:call-template name="validateCusipCheckDigit">
      <xsl:with-param name="elementName">swrREDPairId</xsl:with-param>
      <xsl:with-param name="elementValue"><xsl:value-of select="$red"/></xsl:with-param>
      <xsl:with-param name="context"><xsl:value-of select="$newContext"/></xsl:with-param>    
    </xsl:call-template>

  </xsl:if>

</xsl:template>


<xsl:template name="validateCusipCheckDigit">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="context"/>
   
    <xsl:variable name="pos1">
      <xsl:call-template name="singleAdd">
        <xsl:with-param name="char"><xsl:value-of select="substring($elementValue,1,1)"/></xsl:with-param>
      </xsl:call-template>
    </xsl:variable>
    <xsl:variable name="pos2">
      <xsl:call-template name="doubleAdd">
        <xsl:with-param name="char"><xsl:value-of select="substring($elementValue,2,1)"/></xsl:with-param>
      </xsl:call-template>
    </xsl:variable>
    <xsl:variable name="pos3">
      <xsl:call-template name="singleAdd">
        <xsl:with-param name="char"><xsl:value-of select="substring($elementValue,3,1)"/></xsl:with-param>
      </xsl:call-template>
    </xsl:variable>
    <xsl:variable name="pos4">
      <xsl:call-template name="doubleAdd">
        <xsl:with-param name="char"><xsl:value-of select="substring($elementValue,4,1)"/></xsl:with-param>
      </xsl:call-template>
    </xsl:variable>
    <xsl:variable name="pos5">
      <xsl:call-template name="singleAdd">
        <xsl:with-param name="char"><xsl:value-of select="substring($elementValue,5,1)"/></xsl:with-param>
      </xsl:call-template>
    </xsl:variable>
    <xsl:variable name="pos6">
      <xsl:call-template name="doubleAdd">
        <xsl:with-param name="char"><xsl:value-of select="substring($elementValue,6,1)"/></xsl:with-param>
      </xsl:call-template>
    </xsl:variable>
    <xsl:variable name="pos7">
      <xsl:call-template name="singleAdd">
        <xsl:with-param name="char"><xsl:value-of select="substring($elementValue,7,1)"/></xsl:with-param>
      </xsl:call-template>
    </xsl:variable>
    <xsl:variable name="pos8">
      <xsl:call-template name="doubleAdd">
        <xsl:with-param name="char"><xsl:value-of select="substring($elementValue,8,1)"/></xsl:with-param>
      </xsl:call-template>
    </xsl:variable>    
      
    <xsl:variable name="sumOfProdsDigits">
      <xsl:value-of select="$pos1 + $pos2 + $pos3 + $pos4 + $pos5 + $pos6 + $pos7 + $pos8"/>
    </xsl:variable>
     
    <xsl:variable name="len"><xsl:value-of select="string-length($sumOfProdsDigits)"/></xsl:variable>

    <xsl:variable name="checkDigit">
      <xsl:choose>
        <xsl:when test="substring($sumOfProdsDigits,$len,1)!='0'">
          <xsl:value-of select="10-substring($sumOfProdsDigits,$len,1)"/>
        </xsl:when>
        <xsl:otherwise>0</xsl:otherwise>
      </xsl:choose>
    </xsl:variable> 

    <xsl:if test="not($checkDigit=substring($elementValue,9,1))">
      <error><context><xsl:value-of select="$context"/></context><text>*** <xsl:value-of select="$elementName"/> identifier fails check digit validation '<xsl:value-of select="$elementValue"/>'. Calculated check digit = '<xsl:value-of select="$checkDigit"/>'.</text></error>    
    </xsl:if>

</xsl:template>


<xsl:template name="validateIsinCheckDigit">
  <xsl:param name="elementName"/>
  <xsl:param name="elementValue"/>
  <xsl:param name="context"/>
  
    <xsl:variable name="chars1">
      <xsl:call-template name="expandAlphas">
        <xsl:with-param name="char"><xsl:value-of select="substring($elementValue,1,1)"/></xsl:with-param>
      </xsl:call-template>
    </xsl:variable>
    <xsl:variable name="chars2">
      <xsl:call-template name="expandAlphas">
        <xsl:with-param name="char"><xsl:value-of select="substring($elementValue,2,1)"/></xsl:with-param>
      </xsl:call-template>
    </xsl:variable>
    <xsl:variable name="chars3">
      <xsl:call-template name="expandAlphas">
        <xsl:with-param name="char"><xsl:value-of select="substring($elementValue,3,1)"/></xsl:with-param>
      </xsl:call-template>
    </xsl:variable>
    <xsl:variable name="chars4">
      <xsl:call-template name="expandAlphas">
        <xsl:with-param name="char"><xsl:value-of select="substring($elementValue,4,1)"/></xsl:with-param>
      </xsl:call-template>
    </xsl:variable>
    <xsl:variable name="chars5">
      <xsl:call-template name="expandAlphas">
        <xsl:with-param name="char"><xsl:value-of select="substring($elementValue,5,1)"/></xsl:with-param>
      </xsl:call-template>
    </xsl:variable>
    <xsl:variable name="chars6">
      <xsl:call-template name="expandAlphas">
        <xsl:with-param name="char"><xsl:value-of select="substring($elementValue,6,1)"/></xsl:with-param>
      </xsl:call-template>
    </xsl:variable>
    <xsl:variable name="chars7">
      <xsl:call-template name="expandAlphas">
        <xsl:with-param name="char"><xsl:value-of select="substring($elementValue,7,1)"/></xsl:with-param>
      </xsl:call-template>
    </xsl:variable>
    <xsl:variable name="chars8">
      <xsl:call-template name="expandAlphas">
        <xsl:with-param name="char"><xsl:value-of select="substring($elementValue,8,1)"/></xsl:with-param>
      </xsl:call-template>
    </xsl:variable>
    <xsl:variable name="chars9">
      <xsl:call-template name="expandAlphas">
        <xsl:with-param name="char"><xsl:value-of select="substring($elementValue,9,1)"/></xsl:with-param>
      </xsl:call-template>
    </xsl:variable>
    <xsl:variable name="chars10">
      <xsl:call-template name="expandAlphas">
        <xsl:with-param name="char"><xsl:value-of select="substring($elementValue,10,1)"/></xsl:with-param>
      </xsl:call-template>
    </xsl:variable>
    <xsl:variable name="chars11">
      <xsl:call-template name="expandAlphas">
        <xsl:with-param name="char"><xsl:value-of select="substring($elementValue,11,1)"/></xsl:with-param>
      </xsl:call-template>
    </xsl:variable>

    <xsl:variable name="expandedIsin">
      <xsl:value-of select="concat($chars1,$chars2,$chars3,$chars4,$chars5,$chars6,$chars7,$chars8,$chars9,$chars10,$chars11)"/>
    </xsl:variable>

    <xsl:variable name="lenExpandedIsin"><xsl:value-of select="string-length($expandedIsin)"/></xsl:variable>

    <xsl:variable name="pos22">
      <xsl:call-template name="doubleDigit">
        <xsl:with-param name="char"><xsl:value-of select="substring($expandedIsin,$lenExpandedIsin,1)"/></xsl:with-param>
      </xsl:call-template>
    </xsl:variable>
    <xsl:variable name="pos21">
        <xsl:value-of select="substring($expandedIsin,$lenExpandedIsin - 1,1)"/>
    </xsl:variable>
    <xsl:variable name="pos20">
      <xsl:call-template name="doubleDigit">
        <xsl:with-param name="char"><xsl:value-of select="substring($expandedIsin,$lenExpandedIsin - 2,1)"/></xsl:with-param>
      </xsl:call-template>
    </xsl:variable>
    <xsl:variable name="pos19">
        <xsl:value-of select="substring($expandedIsin,$lenExpandedIsin - 3,1)"/>
    </xsl:variable>
    <xsl:variable name="pos18">
      <xsl:call-template name="doubleDigit">
        <xsl:with-param name="char"><xsl:value-of select="substring($expandedIsin,$lenExpandedIsin - 4,1)"/></xsl:with-param>
      </xsl:call-template>
    </xsl:variable>
    <xsl:variable name="pos17">
        <xsl:value-of select="substring($expandedIsin,$lenExpandedIsin - 5,1)"/>
    </xsl:variable>
    <xsl:variable name="pos16">
      <xsl:call-template name="doubleDigit">
        <xsl:with-param name="char"><xsl:value-of select="substring($expandedIsin,$lenExpandedIsin - 6,1)"/></xsl:with-param>
      </xsl:call-template>
    </xsl:variable>    
    <xsl:variable name="pos15">
        <xsl:value-of select="substring($expandedIsin,$lenExpandedIsin - 7,1)"/>
    </xsl:variable>
    <xsl:variable name="pos14">
      <xsl:call-template name="doubleDigit">
        <xsl:with-param name="char"><xsl:value-of select="substring($expandedIsin,$lenExpandedIsin - 8,1)"/></xsl:with-param>
      </xsl:call-template>
    </xsl:variable>
    <xsl:variable name="pos13">
        <xsl:value-of select="substring($expandedIsin,$lenExpandedIsin - 9,1)"/>
    </xsl:variable>
    <xsl:variable name="pos12">
      <xsl:call-template name="doubleDigit">
        <xsl:with-param name="char"><xsl:value-of select="substring($expandedIsin,$lenExpandedIsin - 10,1)"/></xsl:with-param>
      </xsl:call-template>
    </xsl:variable>
    <xsl:variable name="pos11">
        <xsl:value-of select="substring($expandedIsin,$lenExpandedIsin - 11,1)"/>
    </xsl:variable>
    <xsl:variable name="pos10">
        <xsl:call-template name="doubleDigit">
          <xsl:with-param name="char"><xsl:value-of select="substring($expandedIsin,$lenExpandedIsin - 12,1)"/></xsl:with-param>
        </xsl:call-template>
    </xsl:variable>
    <!-- expandedIsin will be at least 13 chars since first 2 chars of isin are alpha and so expand to 4 plus 9 alphanumeric equals at least 13 -->
    <xsl:variable name="pos9">
      <xsl:choose>
        <xsl:when test="$lenExpandedIsin &gt; 13">
            <xsl:value-of select="substring($expandedIsin,$lenExpandedIsin - 13,1)"/>
        </xsl:when>
        <xsl:otherwise>0</xsl:otherwise>
      </xsl:choose>
    </xsl:variable>
    <xsl:variable name="pos8">
      <xsl:choose>
        <xsl:when test="$lenExpandedIsin &gt; 14">
          <xsl:call-template name="doubleDigit">
            <xsl:with-param name="char"><xsl:value-of select="substring($expandedIsin,$lenExpandedIsin - 14,1)"/></xsl:with-param>
          </xsl:call-template>
        </xsl:when>
        <xsl:otherwise>0</xsl:otherwise>
      </xsl:choose>
    </xsl:variable>
    <xsl:variable name="pos7">
      <xsl:choose>
        <xsl:when test="$lenExpandedIsin &gt; 15">
            <xsl:value-of select="substring($expandedIsin,$lenExpandedIsin - 15,1)"/>
        </xsl:when>
        <xsl:otherwise>0</xsl:otherwise>
      </xsl:choose>
    </xsl:variable>
    <xsl:variable name="pos6">
      <xsl:choose>
        <xsl:when test="$lenExpandedIsin &gt; 16">
          <xsl:call-template name="doubleDigit">
            <xsl:with-param name="char"><xsl:value-of select="substring($expandedIsin,$lenExpandedIsin - 16,1)"/></xsl:with-param>
          </xsl:call-template>
        </xsl:when>
        <xsl:otherwise>0</xsl:otherwise>
      </xsl:choose>
    </xsl:variable>
    <xsl:variable name="pos5">
      <xsl:choose>
        <xsl:when test="$lenExpandedIsin &gt; 17">
            <xsl:value-of select="substring($expandedIsin,$lenExpandedIsin - 17,1)"/>
        </xsl:when>
        <xsl:otherwise>0</xsl:otherwise>
      </xsl:choose>
    </xsl:variable>
    <xsl:variable name="pos4">
      <xsl:choose>
        <xsl:when test="$lenExpandedIsin &gt; 18">
          <xsl:call-template name="doubleDigit">
            <xsl:with-param name="char"><xsl:value-of select="substring($expandedIsin,$lenExpandedIsin - 18,1)"/></xsl:with-param>
          </xsl:call-template>
        </xsl:when>
        <xsl:otherwise>0</xsl:otherwise>
      </xsl:choose>
    </xsl:variable>
    <xsl:variable name="pos3">
      <xsl:choose>
        <xsl:when test="$lenExpandedIsin &gt; 19">
            <xsl:value-of select="substring($expandedIsin,$lenExpandedIsin - 19,1)"/>
        </xsl:when>
        <xsl:otherwise>0</xsl:otherwise>
      </xsl:choose>
    </xsl:variable>
    <xsl:variable name="pos2">
      <xsl:choose>
        <xsl:when test="$lenExpandedIsin &gt; 20">
          <xsl:call-template name="doubleDigit">
            <xsl:with-param name="char"><xsl:value-of select="substring($expandedIsin,$lenExpandedIsin - 20,1)"/></xsl:with-param>
          </xsl:call-template>
        </xsl:when>
        <xsl:otherwise>0</xsl:otherwise>
      </xsl:choose>
    </xsl:variable>
    <xsl:variable name="pos1">
      <xsl:choose>
        <xsl:when test="$lenExpandedIsin &gt; 21">
            <xsl:value-of select="substring($expandedIsin,$lenExpandedIsin - 21,1)"/>
        </xsl:when>
        <xsl:otherwise>0</xsl:otherwise>
      </xsl:choose>
    </xsl:variable>

    <!-- Pad out concatenation of prods with extra zeros so min length will be 44 chars -->
    <xsl:variable name="concatOfProds">
      <xsl:value-of select="concat($pos1,
                                   $pos2,
                                   $pos3,
                                   $pos4,
                                   $pos5,
                                   $pos6,
                                   $pos7,
                                   $pos8,
                                   $pos9,
                                   $pos10,
                                   $pos11,
                                   $pos12,
                                   $pos13,
                                   $pos14,
                                   $pos15,
                                   $pos16,
                                   $pos17,
                                   $pos18,
                                   $pos19,
                                   $pos20,
                                   $pos21,
                                   $pos22,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0)"/>
    </xsl:variable>
    
    <xsl:variable name="lenSignificantConcatOfProds">
      <xsl:value-of select="string-length($concatOfProds) - 22"/>   
    </xsl:variable>
      
    <xsl:variable name="sumOfProdsDigits">
      <xsl:value-of select="substring($concatOfProds,1,1) +
                            substring($concatOfProds,2,1) +
                            substring($concatOfProds,3,1) +
                            substring($concatOfProds,4,1) +
                            substring($concatOfProds,5,1) +
                            substring($concatOfProds,6,1) +
                            substring($concatOfProds,7,1) +
                            substring($concatOfProds,8,1) +
                            substring($concatOfProds,9,1) +
                            substring($concatOfProds,10,1) +
                            substring($concatOfProds,11,1) +
                            substring($concatOfProds,12,1) +
                            substring($concatOfProds,13,1) +
                            substring($concatOfProds,14,1) +
                            substring($concatOfProds,15,1) +
                            substring($concatOfProds,16,1) +
                            substring($concatOfProds,17,1) +
                            substring($concatOfProds,18,1) +
                            substring($concatOfProds,19,1) +
                            substring($concatOfProds,20,1) +
                            substring($concatOfProds,21,1) +
                            substring($concatOfProds,22,1) +
                            substring($concatOfProds,23,1) +
                            substring($concatOfProds,24,1) +
                            substring($concatOfProds,25,1) +
                            substring($concatOfProds,26,1) +
                            substring($concatOfProds,27,1) +
                            substring($concatOfProds,28,1) +
                            substring($concatOfProds,29,1) +
                            substring($concatOfProds,30,1) +
                            substring($concatOfProds,31,1) +
                            substring($concatOfProds,32,1) +
                            substring($concatOfProds,33,1) +
                            substring($concatOfProds,34,1) +
                            substring($concatOfProds,35,1) +
                            substring($concatOfProds,36,1) +
                            substring($concatOfProds,37,1) +
                            substring($concatOfProds,38,1) +
                            substring($concatOfProds,39,1) +
                            substring($concatOfProds,40,1) +
                            substring($concatOfProds,41,1) +
                            substring($concatOfProds,42,1) +
                            substring($concatOfProds,43,1) +
                            substring($concatOfProds,44,1)"/>
    </xsl:variable>
     
    <xsl:variable name="len"><xsl:value-of select="string-length($sumOfProdsDigits)"/></xsl:variable>

    <xsl:variable name="checkDigit">
      <xsl:choose>
        <xsl:when test="substring($sumOfProdsDigits,$len,1)!='0'">
          <xsl:value-of select="10-substring($sumOfProdsDigits,$len,1)"/>
        </xsl:when>
        <xsl:otherwise>0</xsl:otherwise>
      </xsl:choose>
    </xsl:variable> 

    <xsl:if test="not($checkDigit=substring($elementValue,12,1))">
      <error><context><xsl:value-of select="$context"/></context>
        <text>*** <xsl:value-of select="$elementName"/> identifier fails check digit validation '<xsl:value-of select="$elementValue"/>'. Calculated check digit = '<xsl:value-of select="$checkDigit"/>'.</text>
<!--        <text>expandedIsin = <xsl:value-of select="$expandedIsin"/>.</text> -->
<!--        <text>concatOfProds = <xsl:value-of select="number(substring($concatOfProds,1,$lenSignificantConcatOfProds))"/>.</text> -->
<!--        <text>sumOfProdsDigits = <xsl:value-of select="$sumOfProdsDigits"/>.</text> -->
      </error>    
   </xsl:if>
    
</xsl:template>


<xsl:template name="singleAdd">
  <xsl:param name="char"/>

  <xsl:choose>
    <xsl:when test="$char='0'">0</xsl:when>
    <xsl:when test="$char='1'">1</xsl:when>
    <xsl:when test="$char='2'">2</xsl:when>
    <xsl:when test="$char='3'">3</xsl:when>
    <xsl:when test="$char='4'">4</xsl:when>
    <xsl:when test="$char='5'">5</xsl:when>
    <xsl:when test="$char='6'">6</xsl:when>
    <xsl:when test="$char='7'">7</xsl:when>
    <xsl:when test="$char='8'">8</xsl:when>
    <xsl:when test="$char='9'">9</xsl:when>
    <xsl:when test="$char='A'">1</xsl:when>  <!-- A=10 1+0=1 -->
    <xsl:when test="$char='B'">2</xsl:when>  <!-- B=11 1+1=2 -->
    <xsl:when test="$char='C'">3</xsl:when>  <!-- C=12 1+2=3 -->
    <xsl:when test="$char='D'">4</xsl:when>  <!-- D=13 1+3=4 -->
    <xsl:when test="$char='E'">5</xsl:when>  <!-- E=14 1+4=5 -->
    <xsl:when test="$char='F'">6</xsl:when>  <!-- F=15 1+5=6 -->
    <xsl:when test="$char='G'">7</xsl:when>  <!-- G=16 1+6=7 -->
    <xsl:when test="$char='H'">8</xsl:when>  <!-- H=17 1+7=8 -->
    <xsl:when test="$char='I'">9</xsl:when>  <!-- I=18 1+8=9 -->
    <xsl:when test="$char='J'">10</xsl:when> <!-- J=19 1+9=10 -->
    <xsl:when test="$char='K'">2</xsl:when>  <!-- K=20 2+0=2 -->
    <xsl:when test="$char='L'">3</xsl:when>  <!-- L=21 2+1=3 -->
    <xsl:when test="$char='M'">4</xsl:when>  <!-- M=22 2+2=4 -->
    <xsl:when test="$char='N'">5</xsl:when>  <!-- N=23 2+3=5 -->
    <xsl:when test="$char='O'">6</xsl:when>  <!-- O=24 2+4=6 -->
    <xsl:when test="$char='P'">7</xsl:when>  <!-- P=25 2+5=7 -->
    <xsl:when test="$char='Q'">8</xsl:when>  <!-- Q=26 2+6=8 -->
    <xsl:when test="$char='R'">9</xsl:when>  <!-- R=27 2+7=9 -->
    <xsl:when test="$char='S'">10</xsl:when> <!-- S=28 2+8=10 -->
    <xsl:when test="$char='T'">11</xsl:when> <!-- T=29 2+9=11 -->
    <xsl:when test="$char='U'">3</xsl:when>  <!-- U=30 3+0=3 -->
    <xsl:when test="$char='V'">4</xsl:when>  <!-- V=31 3+1=4 -->
    <xsl:when test="$char='W'">5</xsl:when>  <!-- W=32 3+2=5 -->
    <xsl:when test="$char='X'">6</xsl:when>  <!-- X=33 3+3=6 -->
    <xsl:when test="$char='Y'">7</xsl:when>  <!-- Y=34 3+4=7 -->
    <xsl:when test="$char='Z'">8</xsl:when>  <!-- Z=35 3+5=8 -->   
  </xsl:choose>
</xsl:template>


<xsl:template name="doubleAdd">
  <xsl:param name="char"/>

  <xsl:choose>
    <xsl:when test="$char='0'">0</xsl:when>  <!-- 0*2=0 -->
    <xsl:when test="$char='1'">2</xsl:when>  <!-- 1*2=2 -->
    <xsl:when test="$char='2'">4</xsl:when>  <!-- 2*2=4 -->
    <xsl:when test="$char='3'">6</xsl:when>  <!-- 3*2=6 -->
    <xsl:when test="$char='4'">8</xsl:when>  <!-- 4*2=8 -->
    <xsl:when test="$char='5'">1</xsl:when>  <!-- 5*2=10 1+0=1 -->
    <xsl:when test="$char='6'">3</xsl:when>  <!-- 6*2=12 1+2=3 -->
    <xsl:when test="$char='7'">5</xsl:when>  <!-- 7*2=14 1+4=5 -->
    <xsl:when test="$char='8'">7</xsl:when>  <!-- 8*2=16 1+6=7 -->
    <xsl:when test="$char='9'">9</xsl:when>  <!-- 9*2=18 1+8=9 -->
    <xsl:when test="$char='A'">2</xsl:when>  <!-- A=10*2=20 2+0=2 -->
    <xsl:when test="$char='B'">4</xsl:when>  <!-- B=11*2=22 2+2=4 -->
    <xsl:when test="$char='C'">6</xsl:when>  <!-- C=12*2=24 2+4=6 -->
    <xsl:when test="$char='D'">8</xsl:when>  <!-- D=13*2=26 2+6=8 -->
    <xsl:when test="$char='E'">10</xsl:when> <!-- E=14*2=28 2+8=10 -->
    <xsl:when test="$char='F'">3</xsl:when>  <!-- F=15*2=30 3+0=3 -->
    <xsl:when test="$char='G'">5</xsl:when>  <!-- G=16*2=32 3+2=5 -->
    <xsl:when test="$char='H'">7</xsl:when>  <!-- H=17*2=34 3+4=7 -->
    <xsl:when test="$char='I'">9</xsl:when>  <!-- I=18*2=36 3+6=9 -->
    <xsl:when test="$char='J'">11</xsl:when> <!-- J=19*2=38 3+8=11 -->
    <xsl:when test="$char='K'">4</xsl:when>  <!-- K=20*2=40 4+0=4 -->
    <xsl:when test="$char='L'">6</xsl:when>  <!-- L=21*2=42 4+2=6 -->
    <xsl:when test="$char='M'">8</xsl:when>  <!-- M=22*2=44 4+4=8 -->
    <xsl:when test="$char='N'">10</xsl:when> <!-- N=23*2=46 4+6=10 -->
    <xsl:when test="$char='O'">12</xsl:when> <!-- O=24*2=48 4+8=12 -->
    <xsl:when test="$char='P'">5</xsl:when>  <!-- P=25*2=50 5+0=5 -->
    <xsl:when test="$char='Q'">7</xsl:when>  <!-- Q=26*2=52 5+2=7 -->
    <xsl:when test="$char='R'">9</xsl:when>  <!-- R=27*2=54 5+4=9 -->
    <xsl:when test="$char='S'">11</xsl:when> <!-- S=28*2=56 5+6=11-->
    <xsl:when test="$char='T'">13</xsl:when> <!-- T=29*2=58 5+8=13 -->
    <xsl:when test="$char='U'">6</xsl:when>  <!-- U=30*2=60 6+0=6 -->
    <xsl:when test="$char='V'">8</xsl:when>  <!-- V=31*2=62 6+2=8 -->
    <xsl:when test="$char='W'">10</xsl:when> <!-- W=32*2=64 6+4=10 -->
    <xsl:when test="$char='X'">12</xsl:when> <!-- X=33*2=66 6+6=12 -->
    <xsl:when test="$char='Y'">14</xsl:when> <!-- Y=34*2=68 6+8=14 -->
    <xsl:when test="$char='Z'">7</xsl:when>  <!-- Z=35*2=70 7+0=7 -->
  </xsl:choose>
</xsl:template>


<xsl:template name="doubleDigit">
  <xsl:param name="char"/>

  <xsl:choose>
    <xsl:when test="$char='0'">0</xsl:when>
    <xsl:when test="$char='1'">2</xsl:when>
    <xsl:when test="$char='2'">4</xsl:when>
    <xsl:when test="$char='3'">6</xsl:when>
    <xsl:when test="$char='4'">8</xsl:when>
    <xsl:when test="$char='5'">10</xsl:when>
    <xsl:when test="$char='6'">12</xsl:when>
    <xsl:when test="$char='7'">14</xsl:when>
    <xsl:when test="$char='8'">16</xsl:when>
    <xsl:when test="$char='9'">18</xsl:when>
  </xsl:choose>
</xsl:template>


<xsl:template name="expandAlphas">
  <xsl:param name="char"/>
   
  <!-- If A-Z replace with numeric equivalent (A=10, B=11 etc) otherwise return char -->
  <xsl:choose>
    <xsl:when test="$char='A'">10</xsl:when>
    <xsl:when test="$char='B'">11</xsl:when>
    <xsl:when test="$char='C'">12</xsl:when>
    <xsl:when test="$char='D'">13</xsl:when>
    <xsl:when test="$char='E'">14</xsl:when>
    <xsl:when test="$char='F'">15</xsl:when>
    <xsl:when test="$char='G'">16</xsl:when>
    <xsl:when test="$char='H'">17</xsl:when>
    <xsl:when test="$char='I'">18</xsl:when>
    <xsl:when test="$char='J'">19</xsl:when>
    <xsl:when test="$char='K'">20</xsl:when>
    <xsl:when test="$char='L'">21</xsl:when>
    <xsl:when test="$char='M'">22</xsl:when>
    <xsl:when test="$char='N'">23</xsl:when>
    <xsl:when test="$char='O'">24</xsl:when>
    <xsl:when test="$char='P'">25</xsl:when>
    <xsl:when test="$char='Q'">26</xsl:when>
    <xsl:when test="$char='R'">27</xsl:when>
    <xsl:when test="$char='S'">28</xsl:when>
    <xsl:when test="$char='T'">29</xsl:when>
    <xsl:when test="$char='U'">30</xsl:when>
    <xsl:when test="$char='V'">31</xsl:when>
    <xsl:when test="$char='W'">32</xsl:when>
    <xsl:when test="$char='X'">33</xsl:when>
    <xsl:when test="$char='Y'">34</xsl:when>
    <xsl:when test="$char='Z'">35</xsl:when>
    <xsl:otherwise><xsl:value-of select="$char"/></xsl:otherwise>
  </xsl:choose>
</xsl:template>

</xsl:stylesheet>