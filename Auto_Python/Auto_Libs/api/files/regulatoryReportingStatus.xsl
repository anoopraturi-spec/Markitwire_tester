<xsl:stylesheet version="1.0" 
                xmlns:xsl="http://www.w3.org/1999/XSL/Transform"
                xmlns:lcl="http://www.markitserv.com/regulatoryReporting.xsl">

  <xsl:output method="xml" indent="yes"/>

  <xsl:variable name="input"         select="/"/>
  <xsl:variable name="rows"          select="/SWGenericXML/data"/>
  <xsl:variable name="lcl:templates" select="document('')/xsl:stylesheet"/>

  <lcl:rowElements>
      <RegulatoryReportingStatus>
        <trade>
          <tradeID lcl:data="TradeID"/>
          <reportingStatusData>
            <regulatoryReportingTradeIdentifier>
              <swIssuer  lcl:data="IDContext"/>
              <swTradeId lcl:data='ID'/>
            </regulatoryReportingTradeIdentifier>
            <majorVersion    lcl:data='MajorVersion'/>
            <minorVersion    lcl:data='MinorVersion'/>
            <dvh             lcl:data='DVH'/>
            <eventId         lcl:data='EventID'/>
            <counterpartyId  lcl:data='CptyLEID'/>
            <ownPartyId      lcl:data='OurLEID'/>
            <reporterId      lcl:data='ReporterLE'/>
            <initiatorId     lcl:data='InitiatorLE'/>
            <repositoryId    lcl:data='Venue'
                             repositoryIdScheme="http://www.markitserv.com/spec/2012/repository-id-1-0"/>
            <jurisdiction    lcl:data='Regime'/>
            <regulator       lcl:data='Regulator'/>
            <assetClass      lcl:data='AssetClass'/>
            <facet           lcl:data='Facet'/>
            <reportType      lcl:data='Type'/>
            <messageType     lcl:data='MsgType'/>
            <transactionType lcl:data='TransactionType'/>
            <transactionMode lcl:data='TransactionMode'/>
            <verification    lcl:data='Verification'/>
            <reportingStatus>
              <status                    lcl:data='Status'/>
              <failureReason             lcl:data='Error'/>
              <initiatedTimestamp        lcl:data='InitiatedAt'/>
              <responseReceivedTimestamp lcl:data='ResponseReceivedAt'/>
            </reportingStatus>
          </reportingStatusData>
        </trade>
      </RegulatoryReportingStatus>
  </lcl:rowElements>

  <xsl:template match="trade">
      <xsl:param name="row"/>
      <xsl:variable name="currentPosition" select="."/>

      <!-- Find unique trades. -->
      <xsl:variable 
          name="trades"
          select="$rows[not(data[@name = 'TradeID'] = preceding-sibling::data/data[@name = 'TradeID'])]"/>

      <!-- Iterate over them. -->
      <xsl:for-each select="$trades">
          <trade>
              <xsl:apply-templates select="$currentPosition/*">
                  <xsl:with-param name="row" select="."/>
              </xsl:apply-templates>
          </trade>
      </xsl:for-each>
  </xsl:template>

  <xsl:template match="reportingStatusData">
      <xsl:param name="row"/>
      <xsl:variable name="currentPosition" select="."/>

      <xsl:variable name="tradeId" select="$row/data[@name='TradeID']"/>


      <!-- Iterate over reporting data with the same trade ID. -->
      <xsl:for-each select="$rows[data[@name = 'TradeID'] = $tradeId]">
          <reportingStatusData>
              <xsl:apply-templates select="$currentPosition/*">
                  <xsl:with-param name="row" select="."/>
              </xsl:apply-templates>
          </reportingStatusData>
      </xsl:for-each>
  </xsl:template>

  <!-- Identity transform. -->
  <xsl:template match="*|@*">
    <xsl:param name="row"/>
    <xsl:copy>
      <xsl:apply-templates select="*|@*">
        <xsl:with-param name="row" select="$row"/>
      </xsl:apply-templates>
    </xsl:copy>
  </xsl:template>

  <!-- Strip local attributes. -->
  <xsl:template match="@lcl:*"/>

  <!-- Fill in elements with data source elements. -->
  <xsl:template match="*[@lcl:data]">
      <xsl:param name="row"/>
      
      <xsl:variable name="value"
                    select="$row/data[@name = current()/@lcl:data]"/>

      <xsl:if test="$value or @lcl:keep">
          <xsl:copy>
              <xsl:apply-templates select="@*"/>
              <xsl:value-of select="$value"/>
          </xsl:copy>
      </xsl:if>
  </xsl:template>

  <xsl:template match="/">
      <xsl:apply-templates select="$lcl:templates/lcl:rowElements/*">
          <xsl:with-param name="row" select="$rows[1]"/>
      </xsl:apply-templates>
  </xsl:template>

</xsl:stylesheet>
