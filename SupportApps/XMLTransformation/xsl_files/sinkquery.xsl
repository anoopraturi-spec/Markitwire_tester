<?xml version="1.0"?>
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
	<xsl:output method="xml" encoding="iso-8859-1"/>
	<xsl:template match="/">
		<SinkQuery>
			<xsl:if test="SinkQuery/ActivityStartDate">
				<ActivityStartDate>
					<xsl:value-of select="SinkQuery/ActivityStartDate"/>
				</ActivityStartDate>
			</xsl:if>
			<xsl:if test="SinkQuery/ActivityEndDate">
				<ActivityEndDate>
					<xsl:value-of select="SinkQuery/ActivityEndDate"/>
				</ActivityEndDate>
			</xsl:if>
			<xsl:if test="SinkQuery/NonDeliverable">
				<NonDeliverable>
					<xsl:value-of select="SinkQuery/NonDeliverable"/>
				</NonDeliverable>
			</xsl:if>
			<xsl:if test="SinkQuery/ClientClearing">
				<ClientClearing>
					<xsl:value-of select="SinkQuery/ClientClearing"/>
				</ClientClearing>
			</xsl:if>
			<xsl:if test="SinkQuery/ExpiryOptionStartDate">
				<ExpiryOptionStartDate>
					<xsl:value-of select="SinkQuery/ExpiryOptionStartDate"/>
				</ExpiryOptionStartDate>
			</xsl:if>
			<xsl:if test="SinkQuery/ExpiryOptionEndDate">
				<ExpiryOptionEndDate>
					<xsl:value-of select="SinkQuery/ExpiryOptionEndDate"/>
				</ExpiryOptionEndDate>
			</xsl:if>
			<xsl:if test="SinkQuery/ContractState">
				<ContractState>
					<xsl:value-of select="SinkQuery/ContractState"/>
				</ContractState>
			</xsl:if>
			<xsl:if test="SinkQuery/AllVersions">
				<AllVersions>
					<xsl:value-of select="SinkQuery/AllVersions"/>
				</AllVersions>
			</xsl:if>
			<xsl:if test="SinkQuery/tradeId">
				<tradeId>
					<xsl:value-of select="SinkQuery/tradeId"/>
				</tradeId>
			</xsl:if>
			<xsl:if test="SinkQuery/EndTradeId">
				<EndTradeId>
					<xsl:value-of select="SinkQuery/EndTradeId"/>
				</EndTradeId>
			</xsl:if>
			<xsl:if test="SinkQuery/ExtendedInfo">
				<ExtendedInfo>
					<xsl:value-of select="SinkQuery/ExtendedInfo"/>
				</ExtendedInfo>
			</xsl:if>
			<xsl:if test="SinkQuery/activityType">
				<activityType>
					<xsl:value-of select="SinkQuery/activityType"/>
				</activityType>
			</xsl:if>
			<xsl:if test="SinkQueryResultBatchSize">
				<ResultBatchSize>
					<xsl:value-of select="SinkQuery/ResultBatchSize"/>
				</ResultBatchSize>
			</xsl:if>
			<xsl:if test="SinkQuery/USI">
				<USI>
					<xsl:value-of select="SinkQuery/USI"/>
				</USI>
			</xsl:if>
			<xsl:if test="SinkQuery/USINamespace">
				<USINamespace>
					<xsl:value-of select="SinkQuery/USINamespace"/>
				</USINamespace>
			</xsl:if>
			<xsl:if test="SinkQuery/PriorUSI">
				<PriorUSI>
					<xsl:value-of select="SinkQuery/PriorUSI"/>
				</PriorUSI>
			</xsl:if>
			<xsl:if test="SinkQuery/PriorUSINamespace">
				<PriorUSINamespace>
					<xsl:value-of select="SinkQuery/PriorUSINamespace"/>
				</PriorUSINamespace>
			</xsl:if>
			<xsl:if test="SinkQuery/NetUSI">
				<NetUSI>
					<xsl:value-of select="SinkQuery/NetUSI"/>
				</NetUSI>
			</xsl:if>
			<xsl:if test="SinkQuery/NetUSINamespace">
				<NetUSINamespace>
					<xsl:value-of select="SinkQuery/NetUSINamespace"/>
				</NetUSINamespace>
			</xsl:if>
			<xsl:if test="SinkQuery/BlockUSI">
				<BlockUSI>
					<xsl:value-of select="SinkQuery/BlockUSI"/>
				</BlockUSI>
			</xsl:if>
			<xsl:if test="SinkQuery/BlockUSINamespace">
				<BlockUSINamespace>
					<xsl:value-of select="SinkQuery/BlockUSINamespace"/>
				</BlockUSINamespace>
			</xsl:if>
			<xsl:if test="SinkQuery/AssociatedTradeRelationship">
				<AssociatedTradeRelationship>
					<xsl:value-of select="SinkQuery/AssociatedTradeRelationship"/>
				</AssociatedTradeRelationship>
			</xsl:if>
			<xsl:if test="SinkQuery/swPrivateData">
				<swPrivateData>
					<xsl:if test="SinkQuery/swPrivateData/swPrivateProcessState">
						<swPrivateProcessState>
							<xsl:value-of select="SinkQuery/swPrivateData/swPrivateProcessState"/>
						</swPrivateProcessState>
					</xsl:if>
					<xsl:if test="SinkQuery/swPrivateData/swPrivateBookingState">
						<swPrivateBookingState>
							<xsl:value-of select="SinkQuery/swPrivateData/swPrivateBookingState"/>
						</swPrivateBookingState>
					</xsl:if>
					<xsl:if test="SinkQuery/swPrivateData/swPrivateTradeId">
						<swPrivateTradeId>
							<xsl:value-of select="SinkQuery/swPrivateData/swPrivateTradeId"/>
						</swPrivateTradeId>
					</xsl:if>
					<xsl:if test="SinkQuery/swPrivateData/swPrivateDealSinkConfirmation">
						<swPrivateDealSinkConfirmation>
							<xsl:value-of select="SinkQuery/swPrivateData/swPrivateDealSinkConfirmation"/>
						</swPrivateDealSinkConfirmation>
					</xsl:if>
					<xsl:if test="SinkQuery/swPrivateData/swBatchId">
						<swBatchId>
							<xsl:value-of select="SinkQuery/swPrivateData/swBatchId"/>
						</swBatchId>
					</xsl:if>
					<xsl:if test="SinkQuery/swPrivateData/swPrivatePendingPTI">
						<swPrivatePendingPTI>
							<xsl:value-of select="SinkQuery/swPrivateData/swPrivatePendingPTI"/>
						</swPrivatePendingPTI>
					</xsl:if>
				</swPrivateData>
			</xsl:if>
		</SinkQuery>
	</xsl:template>
</xsl:stylesheet>
