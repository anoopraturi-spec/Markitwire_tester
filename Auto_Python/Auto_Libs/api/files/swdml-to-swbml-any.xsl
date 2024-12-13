<?xml version="1.0"?>
<xsl:stylesheet xmlns:xsl="http://www.w3.org/1999/XSL/Transform"
                xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" 
                version="1.0">

    <xsl:output method="xml" encoding="iso-8859-1" indent="yes"/>
    <xsl:strip-space elements="*"/>

    <!-- Parameters for SWBML generation. Any full solution for generating SWBML would involve
         getting these broker specific values from somewhere -->
    <xsl:param name="broker_partyid" select="'ONBBKLEA1'"/>
    <xsl:param name="broker_partyname" select="'ONBBRA'"/>
    <xsl:param name="broker_tradeid" select="'_broker_tradeid_'"/>
    <xsl:param name="broker_tradeversionid" select="1"/>
    <xsl:param name="broker_tradesource" select="'Voice'"/>
    <xsl:param name="product_term_period_multiplier" select="1"/>
    <xsl:param name="product_term_period" select="'Y'"/>

    <!-- Identity -->
    <xsl:template match="@*|node()">
        <xsl:copy>
            <xsl:apply-templates select="@*|node()"/>
        </xsl:copy>
    </xsl:template>

    <!-- Copy FpML, inserting broker party element -->
    <xsl:template match="*[local-name() = 'FpML']">
        <xsl:copy>
            <xsl:apply-templates select="@*|node()"/>
            <xsl:element name="party" namespace="{namespace-uri()}">
                <xsl:attribute name="id">broker</xsl:attribute> 
                <xsl:element name="partyId" namespace="{namespace-uri()}"><xsl:value-of select="$broker_partyid"/></xsl:element>
                <xsl:element name="partyName" namespace="{namespace-uri()}"><xsl:value-of select="$broker_partyname"/></xsl:element>
            </xsl:element>
        </xsl:copy>
    </xsl:template>

    <!-- Strip out the swLongFormTrade container -->
    <xsl:template match="*[local-name() = 'swLongFormTrade']">
        <xsl:apply-templates select="@*|node()"/>
    </xsl:template>

    <!-- swOriginatorPartyReference not in swbml -->
    <xsl:template match="*[local-name() = 'swOriginatorPartyReference']"/>

    <xsl:template name="swb_recipient">
        <xsl:param name="id"/>
        <xsl:param name="href"/>
        <xsl:element name="swbRecipient" namespace="{namespace-uri()}">
            <xsl:attribute name="id"><xsl:value-of select="$id"/></xsl:attribute>
            <xsl:element name="partyReference" namespace="{namespace-uri()}">
                <xsl:attribute name="href"><xsl:value-of select="$href"/></xsl:attribute>
            </xsl:element>
        </xsl:element>
    </xsl:template>

    <xsl:template match="*[local-name() = 'swStructuredTradeDetails']">
        <xsl:element name="swbHeader" namespace="{namespace-uri()}">
            <xsl:element name="swbBrokerTradeId" namespace="{namespace-uri()}"><xsl:value-of select="$broker_tradeid"/></xsl:element>
            <xsl:element name="swbBrokerTradeVersionId" namespace="{namespace-uri()}"><xsl:value-of select="$broker_tradeversionid"/></xsl:element>
            <xsl:element name="swbTradeSource" namespace="{namespace-uri()}"><xsl:value-of select="$broker_tradesource"/></xsl:element>
            <xsl:call-template name="swb_recipient">
                <xsl:with-param name="id">_1</xsl:with-param>
                <xsl:with-param name="href">partyA</xsl:with-param>
            </xsl:call-template>
            <xsl:call-template name="swb_recipient">
                <xsl:with-param name="id">_2</xsl:with-param>
                <xsl:with-param name="href">partyB</xsl:with-param>
            </xsl:call-template>
        </xsl:element>
        <xsl:element name="swbStructuredTradeDetails" namespace="{namespace-uri()}">
            <xsl:apply-templates select="@*|node()"/>
        </xsl:element>
    </xsl:template>

    <xsl:template match="*[local-name() = 'swProductType']">
        <xsl:element name="swbProductType" namespace="{namespace-uri()}">
            <xsl:apply-templates select="@*|node()"/>
        </xsl:element>
    </xsl:template>

    <!-- Inject otherPartyPayment before documentation -->
    <xsl:template name="other_party_payment">
        <xsl:param name="href"/>
        <xsl:element name="otherPartyPayment" namespace="{namespace-uri()}">
            <xsl:element name="payerPartyReference" namespace="{namespace-uri()}">
                <xsl:attribute name="href"><xsl:value-of select="$href"/></xsl:attribute>
            </xsl:element>
            <xsl:element name="receiverPartyReference" namespace="{namespace-uri()}">
                <xsl:attribute name="href">broker</xsl:attribute>
            </xsl:element>
            <xsl:element name="paymentAmount" namespace="{namespace-uri()}">
                <xsl:element name="currency" namespace="{namespace-uri()}">USD</xsl:element>
                <xsl:element name="amount" namespace="{namespace-uri()}">10000</xsl:element>
            </xsl:element>
        </xsl:element>
    </xsl:template>
    <xsl:template match="*[local-name() = 'documentation']">
        <xsl:call-template name="other_party_payment">
            <xsl:with-param name="href">partyA</xsl:with-param>
        </xsl:call-template>
        <xsl:call-template name="other_party_payment">
            <xsl:with-param name="href">partyB</xsl:with-param>
        </xsl:call-template>
        <xsl:copy>
            <!-- product specific stuff for documentation -->
            <xsl:choose>
                <xsl:when test="//*[local-name() = 'swProductType'] = 'CDS Master'">
                    <xsl:element name="brokerConfirmation" namespace="{namespace-uri()}">
                        <xsl:element name="brokerConfirmationType" namespace="{namespace-uri()}">
                            <xsl:attribute name="brokerConfirmationTypeScheme">http://www.swapswire.com/spec/2004/broker-confirmation-type-1-0</xsl:attribute>EuropeanCorporate</xsl:element>
                    </xsl:element>
                </xsl:when>
                <xsl:otherwise>
                    <xsl:apply-templates select="@*|node()"/>
                </xsl:otherwise>
            </xsl:choose>
        </xsl:copy>
    </xsl:template>

    <!-- Change the schema location string by mapping 'swdml' to 'swbml' -->
    <xsl:template match="@xsi:schemaLocation">
        <xsl:attribute name="xsi:schemaLocation">
            <xsl:value-of select="concat(substring-before(., 'swdml'), 'swbml', substring-after(., 'swdml'))"/>
        </xsl:attribute>
    </xsl:template>

    <xsl:template match="*[local-name() = 'SWDML']">
        <xsl:element name="SWBML" namespace="{namespace-uri()}">
            <xsl:apply-templates select="@*|node()"/>
        </xsl:element>
    </xsl:template>

    <xsl:template match="*[local-name() = 'swExtendedTradeDetails']">
        <xsl:element name="swbExtendedTradeDetails" namespace="{namespace-uri()}">
            <xsl:element name="swbProductTerm" namespace="{namespace-uri()}">
                <xsl:element name="periodMultiplier" namespace="{namespace-uri()}"><xsl:value-of select="$product_term_period_multiplier"/></xsl:element>
                <xsl:element name="period" namespace="{namespace-uri()}"><xsl:value-of select="$product_term_period"/></xsl:element>
            </xsl:element>
        </xsl:element>
    </xsl:template>

</xsl:stylesheet>
