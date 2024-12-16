<?xml version="1.0" encoding="UTF-8"?>
<!--
    This stylesheet is used to transform private data in CSV
    format into XML. 
   
    The CSV file is first transformed by C++ code into SWGenericXML 
    format. This is directly equivalent to the CSV format where:
   
    * The outer document tag is "SWGenericXML".

    * All other elements have "data" tags and are identified by "name" 
      attributes.

    * Each CSV row is mapped to a data element with the value of it's
      name attribute from the recordtype CSV column.
   
    * Each row has an idx element which identifies it's position
      within the document.
   
    * Each column in each row is mapped to a data element with name 
      attribute set to the CSV column name converted to lowercase.
   
    * Empty columns are not output in SWGenericXML.
   
    So the following CSV file:
   
    Version,ShortFormInput,RecordType,InternalTradeId,TradeId,
    1,false,Trade,wibble,42
   
    Would map to:
   
    <SWGenericXML version="1-0">
      <data name="Trade">
        <data name="version">1</data>
        <data name="shortforminput">false</data>
        <data name="recordtype">Trade</data>
        <data name="internaltradeid">wibble</data>
        <data name="tradeid">42</data>
      </data>
    </SWGenericXML>
   
    The set of legal column names is taken from MatchCSVHeaders.txt.
  -->
<xsl:stylesheet
    version="1.0"
    xmlns:xsl="http://www.w3.org/1999/XSL/Transform"
    xmlns:lcl="http://www.markitserv.com/local/csv2privateData.xsl"
    xmlns:gx="http://www.markitserv.com/generic_xml_tools.xsl"
    exclude-result-prefixes="xsl gx">

    <xsl:import href="generic_xml_tools.xsl"/>

    <xsl:output method="xml" encoding="iso-8859-1" indent="yes"/>

    <xsl:variable name="xsl" select="document('')/xsl:stylesheet"/>

    <gx:template>
        <PrivateData>
            <swPrivateTradeId gx:data="internaltradeid"/>
            <swTradingBookId gx:data="book"/>
        </PrivateData>
    </gx:template>

    <xsl:template match="/">
        <xsl:if test="count($rows) != 1">
            <xsl:message terminate="yes">
                There should be 1 and only 1 trade record specified
            </xsl:message>
        </xsl:if>
        <xsl:call-template name="gx:start"/>
    </xsl:template>

</xsl:stylesheet>
