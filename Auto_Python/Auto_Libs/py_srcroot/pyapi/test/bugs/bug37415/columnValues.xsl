<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
    <xsl:output method="xml" omit-xml-declaration="yes"/>
    <xsl:template match="/">
        <xsl:element name="xsl:stylesheet"><xsl:attribute name="version">1.0</xsl:attribute>
            <xsl:element name="xsl:output"><xsl:attribute name="method">text</xsl:attribute></xsl:element>
            <xsl:element name="xsl:template"><xsl:attribute name="match">/</xsl:attribute>
                <xsl:apply-templates select="//trade/*"/>
                <xsl:text></xsl:text>
            </xsl:element>
        </xsl:element>
    </xsl:template>
    <xsl:template match="*[1]"><xsl:copy-of select="*"/></xsl:template>
    <xsl:template match="*[position()>1]">,<xsl:copy-of select="*"/></xsl:template>
</xsl:stylesheet>
