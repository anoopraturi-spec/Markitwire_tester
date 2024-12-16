<xsl:stylesheet xmlns:xsl="http://www.w3.org/1999/XSL/Transform" version="1.0">
    <!-- Use the reusable getStylesheet template. -->
    <xsl:import href="process_api_control.xsl"/>
    <!-- Use the identity transform to pass through the rest of the document.
    -->
    <xsl:import href="identity.xsl"/>

    <!-- We're going to be producing XML. -->
    <xsl:output method="xml" encoding="UTF-8"/>

    <xsl:template match="*" mode="implementation">
        <xsl:apply-templates mode="makePI" select="key('files', @validation)"/>
        <xsl:apply-templates select="$input/*"/>
    </xsl:template>
</xsl:stylesheet>
