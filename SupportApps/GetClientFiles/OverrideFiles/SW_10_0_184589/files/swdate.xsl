<?xml version="1.0" encoding="UTF-8"?>
<xsl:stylesheet
    version="1.0"
    xmlns:xsl="http://www.w3.org/1999/XSL/Transform"
    xmlns:fn="http://www.w3.org/2005/02/xpath-functions"
    xmlns:swx="http://com.swapswire.ExternalFunction"
    xmlns:exdt="http://exslt.org/dates-and-times"
    exclude-result-prefixes="swx fn exdt">
  <!--
      This little template formats dates into the style used by
      SwapsWire. The old C++ code use to do this by creating an
      Comn::Date from the field value and then outputting it in the
      format %d-%b-%Y. ie 21-11-2007. I've implemented an external
      function to do the same formatting. Since this will only work
      when used with a XSLT processor with this loaded, I've wrapped
      the call in a template which checks if the external function is
      available. This allows the stylesheet to be tested using a
      standard XSLT processor.
      
      NB I use the mode attribute when applying this tempalte.
    -->
  <xsl:template match="*" mode="SWDate">
      <xsl:choose>
          <xsl:when test="function-available('exdt:format-date')">
              <xsl:value-of select="exdt:format-date(., 'YYY-MM-DD')"/>
          </xsl:when>
          <xsl:when test="function-available('swx:date')">
              <xsl:value-of select="swx:date(.)"/>
          </xsl:when>
          <xsl:otherwise>
              <xsl:value-of select="."/>
          </xsl:otherwise>
      </xsl:choose>
  </xsl:template>
</xsl:stylesheet>
