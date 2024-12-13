<?xml version="1.0" encoding="UTF-8"?>
<!--
    This stylesheet is used to transform recipient data in CSV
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
    xmlns:gx="http://www.markitserv.com/generic_xml_tools.xsl"
    exclude-result-prefixes="xsl gx">
  <xsl:import href="generic_xml_tools.xsl"/>

  <xsl:output method="xml" encoding="iso-8859-1" indent="yes"/>

  <xsl:variable name="xsl" select="document('')/xsl:stylesheet"/>

  <gx:template>
    <Recipient id="_1">
      <ParticipantId gx:data="participantname"/>
      <GroupId       gx:data="groups" gx:split=";"/>
      <UserId        gx:data="users"  gx:split=";"/>
    </Recipient>
  </gx:template>

  <xsl:template match="/SWGenericXML">
    <!-- This choice is intended to find the first match rather than
         all matches. -->
    <xsl:call-template name="gx:start">
        <xsl:with-param 
            name="row" 
            select="data[@name = 'Trade' or 
                    (@name = 'AdditionalPayment' and 
                     data[@name = 'addpayreason'] = 'Cancellation')]"/>
    </xsl:call-template>
  </xsl:template>

</xsl:stylesheet>
