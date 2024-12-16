<?xml version="1.0"?>
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
	<xsl:output method="xml" encoding="iso-8859-1"/>
	<xsl:template match="/">
		<SinkUpdate>
			<swPrivateData>
				<xsl:if test="SinkUpdate/swPrivateData/swPrivateBookingState">
					<swPrivateBookingState>
						<xsl:value-of select="SinkUpdate/swPrivateData/swPrivateBookingState"/>
					</swPrivateBookingState>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swPrivateDealSinkComment">
					<swPrivateDealSinkComment>
						<xsl:value-of select="SinkUpdate/swPrivateData/swPrivateDealSinkComment"/>
					</swPrivateDealSinkComment>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swPrivateDealSinkConfirmation">
					<swPrivateDealSinkConfirmation>
						<xsl:value-of select="SinkUpdate/swPrivateData/swPrivateDealSinkConfirmation"/>
					</swPrivateDealSinkConfirmation>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swPrivateTradeId">
					<swPrivateTradeId>
						<xsl:value-of select="SinkUpdate/swPrivateData/swPrivateTradeId"/>
					</swPrivateTradeId>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swTradingBookId">
					<swTradingBookId>
						<xsl:value-of select="SinkUpdate/swPrivateData/swTradingBookId"/>
					</swTradingBookId>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swBrokerPartyId">
					<swBrokerPartyId>
						<xsl:value-of select="SinkUpdate/swPrivateData/swBrokerPartyId"/>
					</swBrokerPartyId>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swBrokerTradeId">
					<swBrokerTradeId>
						<xsl:value-of select="SinkUpdate/swPrivateData/swBrokerTradeId"/>
					</swBrokerTradeId>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swSalesCredit">
					<swSalesCredit>
						<xsl:value-of select="SinkUpdate/swPrivateData/swSalesCredit"/>
					</swSalesCredit>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swBrokerageAmount">
					<swBrokerageAmount>
						<xsl:if test="SinkUpdate/swPrivateData/swBrokerageAmount/currency">
							<currency>
								<xsl:value-of select="SinkUpdate/swPrivateData/swBrokerageAmount/currency"/>
							</currency>
						</xsl:if>
						<xsl:if test="SinkUpdate/swPrivateData/swBrokerageAmount/amount">
							<amount>
								<xsl:value-of select="SinkUpdate/swPrivateData/swBrokerageAmount/amount"/>
							</amount>
						</xsl:if>
					</swBrokerageAmount>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swExecutionMode">
					<swExecutionMode>
						<xsl:value-of select="SinkUpdate/swPrivateData/swExecutionMode"/>
					</swExecutionMode>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swSendForClearing">
					<swSendForClearing>
						<xsl:value-of select="SinkUpdate/swPrivateData/swSendForClearing"/>
					</swSendForClearing>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swBatchId">
					<swBatchId>
						<xsl:value-of select="SinkUpdate/swPrivateData/swBatchId"/>
					</swBatchId>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swAssociatedFuture">
					<swAssociatedFuture>
						<xsl:if test="SinkUpdate/swPrivateData/swAssociatedFuture/swFutureName">
							<swFutureName>
								<xsl:value-of select="SinkUpdate/swPrivateData/swAssociatedFuture/swFutureName"/>
							</swFutureName>
						</xsl:if>
						<xsl:if test="SinkUpdate/swPrivateData/swAssociatedFuture/swQuantity">
							<swQuantity>
								<xsl:value-of select="SinkUpdate/swPrivateData/swAssociatedFuture/swQuantity"/>
							</swQuantity>
						</xsl:if>
						<xsl:if test="SinkUpdate/swPrivateData/swAssociatedFuture/swMaturity">
							<swMaturity>
								<xsl:value-of select="SinkUpdate/swPrivateData/swAssociatedFuture/swMaturity"/>
							</swMaturity>
						</xsl:if>
						<xsl:if test="SinkUpdate/swPrivateData/swAssociatedFuture/swDescription">
							<swDescription>
								<xsl:value-of select="SinkUpdate/swPrivateData/swAssociatedFuture/swDescription"/>
							</swDescription>
						</xsl:if>
						<xsl:if test="SinkUpdate/swPrivateData/swAssociatedFuture/swPrice">
							<swPrice>
								<xsl:value-of select="SinkUpdate/swPrivateData/swAssociatedFuture/swPrice"/>
							</swPrice>
						</xsl:if>
					</swAssociatedFuture>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swNettingString">
					<swNettingString>
						<xsl:value-of select="SinkUpdate/swPrivateData/swNettingString"/>
					</swNettingString>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swAdditionalField">
					<xsl:for-each select="SinkUpdate/swPrivateData/swAdditionalField[@sequence]">
						<swAdditionalField>
							<xsl:attribute name="sequence">
								<xsl:value-of select="@sequence" />
							</xsl:attribute>
							<xsl:value-of select="." />
						</swAdditionalField>
					</xsl:for-each>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swInterOpTradeId">
					<swInterOpTradeId>
						<xsl:value-of select="SinkUpdate/swPrivateData/swInterOpTradeId"/>
					</swInterOpTradeId>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swOtherPartyInterOpTradeId">
					<swOtherPartyInterOpTradeId>
						<xsl:value-of select="SinkUpdate/swPrivateData/swOtherPartyInterOpTradeId"/>
					</swOtherPartyInterOpTradeId>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swClearingBrokerId">
					<swClearingBrokerId>
						<xsl:value-of select="SinkUpdate/swPrivateData/swClearingBrokerId"/>
					</swClearingBrokerId>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swPrivateFundId">
					<swPrivateFundId>
						<xsl:value-of select="SinkUpdate/swPrivateData/swPrivateFundId"/>
					</swPrivateFundId>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swClearingBatchId">
					<swClearingBatchId>
						<xsl:value-of select="SinkUpdate/swPrivateData/swClearingBatchId"/>
					</swClearingBatchId>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swMarginRunPreference">
					<swMarginRunPreference>
						<xsl:value-of select="SinkUpdate/swPrivateData/swMarginRunPreference"/>
					</swMarginRunPreference>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swClearingHouseId">
					<swClearingHouseId>
						<xsl:value-of select="SinkUpdate/swPrivateData/swClearingHouseId"/>
					</swClearingHouseId>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swDSMatchWorkflowFields">
					<swDSMatchWorkflowFields>
						<xsl:if test="SinkUpdate/swPrivateData/swDSMatchWorkflowFields/swDSMatchComment">
							<swDSMatchComment>
								<xsl:value-of select="SinkUpdate/swPrivateData/swDSMatchWorkflowFields/swDSMatchComment"/>
							</swDSMatchComment>
						</xsl:if>
						<xsl:if test="SinkUpdate/swPrivateData/swDSMatchWorkflowFields/swDSMatchSuperId">
							<swDSMatchSuperId>
								<xsl:value-of select="SinkUpdate/swPrivateData/swDSMatchWorkflowFields/swDSMatchSuperId"/>
							</swDSMatchSuperId>
						</xsl:if>
						<xsl:if test="SinkUpdate/swPrivateData/swDSMatchWorkflowFields/swDSMatchDeskId">
							<swDSMatchDeskId>
								<xsl:value-of select="SinkUpdate/swPrivateData/swDSMatchWorkflowFields/swDSMatchDeskId"/>
							</swDSMatchDeskId>
						</xsl:if>
						<xsl:if test="SinkUpdate/swPrivateData/swDSMatchWorkflowFields/swDSMatchDesignatedPartyId">
							<swDSMatchDesignatedPartyId>
								<xsl:value-of select="SinkUpdate/swPrivateData/swDSMatchWorkflowFields/swDSMatchDesignatedPartyId"/>
							</swDSMatchDesignatedPartyId>
						</xsl:if>
						<xsl:if test="SinkUpdate/swPrivateData/swDSMatchWorkflowFields/swDSMatchBrokerName">
							<swDSMatchBrokerName>
								<xsl:value-of select="SinkUpdate/swPrivateData/swDSMatchWorkflowFields/swDSMatchBrokerName"/>
							</swDSMatchBrokerName>
						</xsl:if>
					</swDSMatchWorkflowFields>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swClearIfEligible">
					<swClearIfEligible>
						<xsl:value-of select="SinkUpdate/swPrivateData/swClearIfEligible"/>
					</swClearIfEligible>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swSendForConfirmation">
					<swSendForConfirmation>
						<xsl:value-of select="SinkUpdate/swPrivateData/swSendForConfirmation"/>
					</swSendForConfirmation>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swTraderId">
					<swTraderId>
						<xsl:value-of select="SinkUpdate/swPrivateData/swTraderId"/>
					</swTraderId>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swPriceFormingEvent">
					<swPriceFormingEvent>
						<xsl:value-of select="SinkUpdate/swPrivateData/swPriceFormingEvent"/>
					</swPriceFormingEvent>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swExecutionDateTime">
					<swExecutionDateTime>
						<xsl:value-of select="SinkUpdate/swPrivateData/swExecutionDateTime"/>
					</swExecutionDateTime>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swExecutionVenueType">
					<swExecutionVenueType>
						<xsl:value-of select="SinkUpdate/swPrivateData/swExecutionVenueType"/>
					</swExecutionVenueType>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swBrokerLocation">
					<swBrokerLocation>
						<xsl:value-of select="SinkUpdate/swPrivateData/swBrokerLocation"/>
					</swBrokerLocation>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swDeskLocation">
					<swDeskLocation>
						<xsl:value-of select="SinkUpdate/swPrivateData/swDeskLocation"/>
					</swDeskLocation>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swTraderLocation">
					<swTraderLocation>
						<xsl:value-of select="SinkUpdate/swPrivateData/swTraderLocation"/>
					</swTraderLocation>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swSalesLocation">
					<swSalesLocation>
						<xsl:value-of select="SinkUpdate/swPrivateData/swSalesLocation"/>
					</swSalesLocation>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swOffPlatformVerificationType">
					<swOffPlatformVerificationType>
						<xsl:value-of select="SinkUpdate/swPrivateData/swOffPlatformVerificationType"/>
					</swOffPlatformVerificationType>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swOffPlatformConfirmationType">
					<swOffPlatformConfirmationType>
						<xsl:value-of select="SinkUpdate/swPrivateData/swOffPlatformConfirmationType"/>
					</swOffPlatformConfirmationType>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swOffPlatformConfirmedTimestamp">
					<swOffPlatformConfirmedTimestamp>
						<xsl:value-of select="SinkUpdate/swPrivateData/swOffPlatformConfirmedTimestamp"/>
					</swOffPlatformConfirmedTimestamp>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swNonStandardTerms">
					<swNonStandardTerms>
						<xsl:value-of select="SinkUpdate/swPrivateData/swNonStandardTerms"/>
					</swNonStandardTerms>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swCollateralized">
					<swCollateralized>
						<xsl:value-of select="SinkUpdate/swPrivateData/swCollateralized"/>
					</swCollateralized>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swDFReporting">
					<swDFReporting>
						<xsl:if test="SinkUpdate/swPrivateData/swDFReporting/swEventIdentifier">
							<swEventIdentifier>
								<xsl:value-of select="SinkUpdate/swPrivateData/swDFReporting/swEventIdentifier"/>
							</swEventIdentifier>
						</xsl:if>
						<xsl:if test="SinkUpdate/swPrivateData/swDFReporting/swEndUserException">
							<swEndUserException>
								<xsl:value-of select="SinkUpdate/swPrivateData/swDFReporting/swEndUserException"/>
							</swEndUserException>
						</xsl:if>
						<xsl:if test="SinkUpdate/swPrivateData/swDFReporting/swReportRT">
							<swReportRT>
								<xsl:value-of select="SinkUpdate/swPrivateData/swDFReporting/swReportRT"/>
							</swReportRT>
						</xsl:if>
						<xsl:if test="SinkUpdate/swPrivateData/swDFReporting/swReportPET">
							<swReportPET>
								<xsl:value-of select="SinkUpdate/swPrivateData/swDFReporting/swReportPET"/>
							</swReportPET>
						</xsl:if>
						<xsl:if test="SinkUpdate/swPrivateData/swDFReporting/swReportCONF">
							<swReportCONF>
								<xsl:value-of select="SinkUpdate/swPrivateData/swDFReporting/swReportCONF"/>
							</swReportCONF>
						</xsl:if>
						<xsl:if test="SinkUpdate/swPrivateData/swDFReporting/swReportLIFECYCLE">
							<swReportLIFECYCLE>
								<xsl:value-of select="SinkUpdate/swPrivateData/swDFReporting/swReportLIFECYCLE"/>
							</swReportLIFECYCLE>
						</xsl:if>
						<xsl:if test="SinkUpdate/swPrivateData/swDFReporting/swUSI">
							<swUSI>
								<xsl:value-of select="SinkUpdate/swPrivateData/swDFReporting/swUSI"/>
							</swUSI>
						</xsl:if>
						<xsl:if test="SinkUpdate/swPrivateData/swDFReporting/swUSINamespace">
							<swUSINamespace>
								<xsl:value-of select="SinkUpdate/swPrivateData/swDFReporting/swUSINamespace"/>
							</swUSINamespace>
						</xsl:if>
						<xsl:if test="SinkUpdate/swPrivateData/swDFReporting/swPriorUSI">
							<swPriorUSI>
								<xsl:value-of select="SinkUpdate/swPrivateData/swDFReporting/swPriorUSI"/>
							</swPriorUSI>
						</xsl:if>
						<xsl:if test="SinkUpdate/swPrivateData/swDFReporting/swPriorUSINamespace">
							<swPriorUSINamespace>
								<xsl:value-of select="SinkUpdate/swPrivateData/swDFReporting/swPriorUSINamespace"/>
							</swPriorUSINamespace>
						</xsl:if>
						<xsl:if test="SinkUpdate/swPrivateData/swDFReporting/swBlockUSI">
							<swBlockUSI>
								<xsl:value-of select="SinkUpdate/swPrivateData/swDFReporting/swBlockUSI"/>
							</swBlockUSI>
						</xsl:if>
						<xsl:if test="SinkUpdate/swPrivateData/swDFReporting/swBlockUSINamespace">
							<swBlockUSINamespace>
								<xsl:value-of select="SinkUpdate/swPrivateData/swDFReporting/swBlockUSINamespace"/>
							</swBlockUSINamespace>
						</xsl:if>
						<xsl:if test="SinkUpdate/swPrivateData/swDFReporting/swGTRBulkEventProcessingID">
							<swGTRBulkEventProcessingID>
								<xsl:value-of select="SinkUpdate/swPrivateData/swDFReporting/swGTRBulkEventProcessingID"/>
							</swGTRBulkEventProcessingID>
						</xsl:if>
						<xsl:if test="SinkUpdate/swPrivateData/swDFReporting/swReportingTRs">
							<swReportingTRs>
								<xsl:if test="SinkUpdate/swPrivateData/swDFReporting/swReportingTRs/swRoute1Destination">
									<swRoute1Destination>
										<xsl:value-of select="SinkUpdate/swPrivateData/swDFReporting/swReportingTRs/swRoute1Destination"/>
									</swRoute1Destination>
								</xsl:if>
								<xsl:if test="SinkUpdate/swPrivateData/swDFReporting/swReportingTRs/swRoute1Intermediary">
									<swRoute1Intermediary>
										<xsl:value-of select="SinkUpdate/swPrivateData/swDFReporting/swReportingTRs/swRoute1Intermediary"/>
									</swRoute1Intermediary>
								</xsl:if>
							</swReportingTRs>
						</xsl:if>
						<xsl:if test="SinkUpdate/swPrivateData/swDFReporting/swRegulatoryReportable">
							<swRegulatoryReportable>
								<xsl:value-of select="SinkUpdate/swPrivateData/swDFReporting/swRegulatoryReportable"/>
							</swRegulatoryReportable>
						</xsl:if>
					</swDFReporting>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swFeeDFReporting">
					<swFeeDFReporting>
						<xsl:if test="SinkUpdate/swPrivateData/swFeeDFReporting/swReportRT">
							<swReportRT>						
								<xsl:value-of select="SinkUpdate/swPrivateData/swFeeDFReporting/swReportRT"/>
							</swReportRT>
						</xsl:if>
						<xsl:if test="SinkUpdate/swPrivateData/swFeeDFReporting/swUSI">
							<swUSI>						
								<xsl:value-of select="SinkUpdate/swPrivateData/swFeeDFReporting/swUSI"/>
							</swUSI>
						</xsl:if>
						<xsl:if test="SinkUpdate/swPrivateData/swFeeDFReporting/swUSINamespace">
							<swUSINamespace>						
								<xsl:value-of select="SinkUpdate/swPrivateData/swFeeDFReporting/swUSINamespace"/>
							</swUSINamespace>
						</xsl:if>
						<xsl:if test="SinkUpdate/swPrivateData/swFeeDFReporting/swPriorUSI">
							<swPriorUSI>						
								<xsl:value-of select="SinkUpdate/swPrivateData/swFeeDFReporting/swPriorUSI"/>
							</swPriorUSI>
						</xsl:if>
						<xsl:if test="SinkUpdate/swPrivateData/swFeeDFReporting/swPriorUSINamespace">
							<swPriorUSINamespace>						
								<xsl:value-of select="SinkUpdate/swPrivateData/swFeeDFReporting/swPriorUSINamespace"/>
							</swPriorUSINamespace>
						</xsl:if>
						<xsl:if test="SinkUpdate/swPrivateData/swFeeDFReporting/swBlockUSI">
							<swBlockUSI>						
								<xsl:value-of select="SinkUpdate/swPrivateData/swFeeDFReporting/swBlockUSI"/>
							</swBlockUSI>
						</xsl:if>
						<xsl:if test="SinkUpdate/swPrivateData/swFeeDFReporting/swBlockUSINamespace">
							<swBlockUSINamespace>						
								<xsl:value-of select="SinkUpdate/swPrivateData/swFeeDFReporting/swBlockUSINamespace"/>
							</swBlockUSINamespace>
						</xsl:if>
						<xsl:if test="SinkUpdate/swPrivateData/swFeeDFReporting/swGTRBulkEventProcessingID">
							<swGTRBulkEventProcessingID>						
								<xsl:value-of select="SinkUpdate/swPrivateData/swFeeDFReporting/swGTRBulkEventProcessingID"/>
							</swGTRBulkEventProcessingID>
						</xsl:if>
						<xsl:if test="SinkUpdate/swPrivateData/swFeeDFReporting/swReportingTRs">
							<swReportingTRs>						
								<xsl:if test="SinkUpdate/swPrivateData/swDFReporting/swReportingTRs/swRoute1Destination">
									<swRoute1Destination>
										<xsl:value-of select="SinkUpdate/swPrivateData/swDFReporting/swReportingTRs/swRoute1Destination"/>
									</swRoute1Destination>
								</xsl:if>
								<xsl:if test="SinkUpdate/swPrivateData/swDFReporting/swReportingTRs/swRoute1Intermediary">
									<swRoute1Intermediary>
										<xsl:value-of select="SinkUpdate/swPrivateData/swDFReporting/swReportingTRs/swRoute1Intermediary"/>
									</swRoute1Intermediary>
								</xsl:if>
							</swReportingTRs>
						</xsl:if>
						<xsl:if test="SinkUpdate/swPrivateData/swFeeDFReporting/swExecutionDateTime">
							<swExecutionDateTime>						
								<xsl:value-of select="SinkUpdate/swPrivateData/swFeeDFReporting/swExecutionDateTime"/>
							</swExecutionDateTime>
						</xsl:if>
						<xsl:if test="SinkUpdate/swPrivateData/swFeeDFReporting/swBrokerLocation">
							<swBrokerLocation>						
								<xsl:value-of select="SinkUpdate/swPrivateData/swFeeDFReporting/swBrokerLocation"/>
							</swBrokerLocation>
						</xsl:if>
						<xsl:if test="SinkUpdate/swPrivateData/swFeeDFReporting/swDeskLocation">
							<swDeskLocation>						
								<xsl:value-of select="SinkUpdate/swPrivateData/swFeeDFReporting/swDeskLocation"/>
							</swDeskLocation>
						</xsl:if>
						<xsl:if test="SinkUpdate/swPrivateData/swFeeDFReporting/swTraderLocation">
							<swTraderLocation>						
								<xsl:value-of select="SinkUpdate/swPrivateData/swFeeDFReporting/swTraderLocation"/>
							</swTraderLocation>
						</xsl:if>
						<xsl:if test="SinkUpdate/swPrivateData/swFeeDFReporting/swSalesLocation">
							<swSalesLocation>						
								<xsl:value-of select="SinkUpdate/swPrivateData/swFeeDFReporting/swSalesLocation"/>
							</swSalesLocation>
						</xsl:if>
						<xsl:if test="SinkUpdate/swPrivateData/swFeeDFReporting/swRegulatoryReportable">
							<swRegulatoryReportable>						
								<xsl:value-of select="SinkUpdate/swPrivateData/swFeeDFReporting/swRegulatoryReportable"/>
							</swRegulatoryReportable>
						</xsl:if>					
					</swFeeDFReporting>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swNovationExecutionTradeId">
					<swNovationExecutionTradeId>
						<xsl:value-of select="SinkUpdate/swPrivateData/swNovationExecutionTradeId"/>
					</swNovationExecutionTradeId>
				</xsl:if>
				<xsl:if test="SinkUpdate/swPrivateData/swPBClientDFReporting">
					<swPBClientDFReporting>
						<xsl:if test="SinkUpdate/swPrivateData/swPBClientDFReporting/swEndUserException">
							<swEndUserException>						
								<xsl:value-of select="SinkUpdate/swPrivateData/swPBClientDFReporting/swEndUserException"/>
							</swEndUserException>
						</xsl:if>	
						<xsl:if test="SinkUpdate/swPrivateData/swPBClientDFReporting/swReportPET">
							<swReportPET>						
								<xsl:value-of select="SinkUpdate/swPrivateData/swPBClientDFReporting/swReportPET"/>
							</swReportPET>
						</xsl:if>	
						<xsl:if test="SinkUpdate/swPrivateData/swPBClientDFReporting/swReportCONF">
							<swReportCONF>						
								<xsl:value-of select="SinkUpdate/swPrivateData/swPBClientDFReporting/swReportCONF"/>
							</swReportCONF>
						</xsl:if>	
						<xsl:if test="SinkUpdate/swPrivateData/swPBClientDFReporting/swUSI">
							<swUSI>						
								<xsl:value-of select="SinkUpdate/swPrivateData/swPBClientDFReporting/swUSI"/>
							</swUSI>
						</xsl:if>	
						<xsl:if test="SinkUpdate/swPrivateData/swPBClientDFReporting/swUSINamespace">
							<swUSINamespace>						
								<xsl:value-of select="SinkUpdate/swPrivateData/swPBClientDFReporting/swUSINamespace"/>
							</swUSINamespace>
						</xsl:if>	
						<xsl:if test="SinkUpdate/swPrivateData/swPBClientDFReporting/swPriorUSI">
							<swPriorUSI>						
								<xsl:value-of select="SinkUpdate/swPrivateData/swPBClientDFReporting/swPriorUSI"/>
							</swPriorUSI>
						</xsl:if>	
						<xsl:if test="SinkUpdate/swPrivateData/swPBClientDFReporting/swPriorUSINamespace">
							<swPriorUSINamespace>						
								<xsl:value-of select="SinkUpdate/swPrivateData/swPBClientDFReporting/swPriorUSINamespace"/>
							</swPriorUSINamespace>
						</xsl:if>	
						<xsl:if test="SinkUpdate/swPrivateData/swPBClientDFReporting/swBlockUSI">
							<swBlockUSI>						
								<xsl:value-of select="SinkUpdate/swPrivateData/swPBClientDFReporting/swBlockUSI"/>
							</swBlockUSI>
						</xsl:if>	
						<xsl:if test="SinkUpdate/swPrivateData/swPBClientDFReporting/swBlockUSINamespace">
							<swBlockUSINamespace>						
								<xsl:value-of select="SinkUpdate/swPrivateData/swPBClientDFReporting/swBlockUSINamespace"/>
							</swBlockUSINamespace>
						</xsl:if>	
						<xsl:if test="SinkUpdate/swPrivateData/swPBClientDFReporting/swGTRBulkEventProcessingID">
							<swGTRBulkEventProcessingID>						
								<xsl:value-of select="SinkUpdate/swPrivateData/swPBClientDFReporting/swGTRBulkEventProcessingID"/>
							</swGTRBulkEventProcessingID>
						</xsl:if>	
						<xsl:if test="SinkUpdate/swPrivateData/swPBClientDFReporting/swReportingTRs">
							<swReportingTRs>						
								<xsl:if test="SinkUpdate/swPrivateData/swDFReporting/swReportingTRs/swRoute1Destination">
									<swRoute1Destination>
										<xsl:value-of select="SinkUpdate/swPrivateData/swDFReporting/swReportingTRs/swRoute1Destination"/>
									</swRoute1Destination>
								</xsl:if>
								<xsl:if test="SinkUpdate/swPrivateData/swDFReporting/swReportingTRs/swRoute1Intermediary">
									<swRoute1Intermediary>
										<xsl:value-of select="SinkUpdate/swPrivateData/swDFReporting/swReportingTRs/swRoute1Intermediary"/>
									</swRoute1Intermediary>
								</xsl:if>
							</swReportingTRs>
						</xsl:if>	
						<xsl:if test="SinkUpdate/swPrivateData/swPBClientDFReporting/swExecutionDateTime">
							<swExecutionDateTime>						
								<xsl:value-of select="SinkUpdate/swPrivateData/swPBClientDFReporting/swExecutionDateTime"/>
							</swExecutionDateTime>
						</xsl:if>	
						<xsl:if test="SinkUpdate/swPrivateData/swPBClientDFReporting/swExecutionVenueType">
							<swExecutionVenueType>						
								<xsl:value-of select="SinkUpdate/swPrivateData/swPBClientDFReporting/swExecutionVenueType"/>
							</swExecutionVenueType>
						</xsl:if>	
						<xsl:if test="SinkUpdate/swPrivateData/swPBClientDFReporting/swBrokerLocation">
							<swBrokerLocation>						
								<xsl:value-of select="SinkUpdate/swPrivateData/swPBClientDFReporting/swBrokerLocation"/>
							</swBrokerLocation>
						</xsl:if>	
						<xsl:if test="SinkUpdate/swPrivateData/swPBClientDFReporting/swDeskLocation">
							<swDeskLocation>						
								<xsl:value-of select="SinkUpdate/swPrivateData/swPBClientDFReporting/swDeskLocation"/>
							</swDeskLocation>
						</xsl:if>	
						<xsl:if test="SinkUpdate/swPrivateData/swPBClientDFReporting/swTraderLocation">
							<swTraderLocation>						
								<xsl:value-of select="SinkUpdate/swPrivateData/swPBClientDFReporting/swTraderLocation"/>
							</swTraderLocation>
						</xsl:if>	
						<xsl:if test="SinkUpdate/swPrivateData/swPBClientDFReporting/swSalesLocation">
							<swSalesLocation>						
								<xsl:value-of select="SinkUpdate/swPrivateData/swPBClientDFReporting/swSalesLocation"/>
							</swSalesLocation>
						</xsl:if>	
						<xsl:if test="SinkUpdate/swPrivateData/swPBClientDFReporting/swOffPlatformVerificationType">
							<swOffPlatformVerificationType>						
								<xsl:value-of select="SinkUpdate/swPrivateData/swPBClientDFReporting/swOffPlatformVerificationType"/>
							</swOffPlatformVerificationType>
						</xsl:if>	
						<xsl:if test="SinkUpdate/swPrivateData/swPBClientDFReporting/swOffPlatformConfirmationType">
							<swOffPlatformConfirmationType>						
								<xsl:value-of select="SinkUpdate/swPrivateData/swPBClientDFReporting/swOffPlatformConfirmationType"/>
							</swOffPlatformConfirmationType>
						</xsl:if>	
						<xsl:if test="SinkUpdate/swPrivateData/swPBClientDFReporting/swOffPlatformConfirmedTimestamp">
							<swOffPlatformConfirmedTimestamp>						
								<xsl:value-of select="SinkUpdate/swPrivateData/swPBClientDFReporting/swOffPlatformConfirmedTimestamp"/>
							</swOffPlatformConfirmedTimestamp>
						</xsl:if>	
						<xsl:if test="SinkUpdate/swPrivateData/swPBClientDFReporting/swNonStandardTerms">
							<swNonStandardTerms>						
								<xsl:value-of select="SinkUpdate/swPrivateData/swPBClientDFReporting/swNonStandardTerms"/>
							</swNonStandardTerms>
						</xsl:if>	
						<xsl:if test="SinkUpdate/swPrivateData/swPBClientDFReporting/swCollateralized">
							<swCollateralized>						
								<xsl:value-of select="SinkUpdate/swPrivateData/swPBClientDFReporting/swCollateralized"/>
							</swCollateralized>
						</xsl:if>	
						<xsl:if test="SinkUpdate/swPrivateData/swPBClientDFReporting/swRegulatoryReportable">
							<swRegulatoryReportable>						
								<xsl:value-of select="SinkUpdate/swPrivateData/swPBClientDFReporting/swRegulatoryReportable"/>
							</swRegulatoryReportable>
						</xsl:if>	
					</swPBClientDFReporting>
				</xsl:if>
                <xsl:if test="SinkUpdate/swPrivateData/swMTMMessageId">
					<swMTMMessageId>
						<xsl:value-of select="SinkUpdate/swPrivateData/swMTMMessageId"/>
					</swMTMMessageId>
				</xsl:if>
				<!--CeqC Novation Mandatory clearing tags-->
                <xsl:if test="SinkUpdate/swPrivateData/swCreditNovationClearingStatus">
					<swCreditNovationClearingStatus>
						<xsl:if test="SinkUpdate/swPrivateData/swCreditNovationClearingStatus/swCCPClearingStatus">
							<swCCPClearingStatus>
								<xsl:value-of select="SinkUpdate/swPrivateData/swCreditNovationClearingStatus/swCCPClearingStatus"/>
							</swCCPClearingStatus>
						</xsl:if>
                        <xsl:if test="SinkUpdate/swPrivateData/swCreditNovationClearingStatus/swCCPClearingFailureReason">
							<swCCPClearingFailureReason>
								<xsl:value-of select="SinkUpdate/swPrivateData/swCreditNovationClearingStatus/swCCPClearingFailureReason"/>
							</swCCPClearingFailureReason>
						</xsl:if>
                        <xsl:if test="SinkUpdate/swPrivateData/swCreditNovationClearingStatus/swEECCPTradeId">
							<swEECCPTradeId>
								<xsl:value-of select="SinkUpdate/swPrivateData/swCreditNovationClearingStatus/swEECCPTradeId"/>
							</swEECCPTradeId>
						</xsl:if>
                        <xsl:if test="SinkUpdate/swPrivateData/swCreditNovationClearingStatus/swRPCCPTradeId">
							<swRPCCPTradeId>
								<xsl:value-of select="SinkUpdate/swPrivateData/swCreditNovationClearingStatus/swRPCCPTradeId"/>
							</swRPCCPTradeId>
						</xsl:if>
                        <xsl:if test="SinkUpdate/swPrivateData/swCreditNovationClearingStatus/swEEClearedTradeUSI">
							<swEEClearedTradeUSI>
								<xsl:value-of select="SinkUpdate/swPrivateData/swCreditNovationClearingStatus/swEEClearedTradeUSI"/>
							</swEEClearedTradeUSI>
						</xsl:if>
                        <xsl:if test="SinkUpdate/swPrivateData/swCreditNovationClearingStatus/swEEClearedTradeUSINamespace">
							<swEEClearedTradeUSINamespace>
								<xsl:value-of select="SinkUpdate/swPrivateData/swCreditNovationClearingStatus/swEEClearedTradeUSINamespace"/>
							</swEEClearedTradeUSINamespace>
						</xsl:if>
                        <xsl:if test="SinkUpdate/swPrivateData/swCreditNovationClearingStatus/swRPClearedTradeUSI">
							<swRPClearedTradeUSI>
								<xsl:value-of select="SinkUpdate/swPrivateData/swCreditNovationClearingStatus/swRPClearedTradeUSI"/>
							</swRPClearedTradeUSI>
						</xsl:if>
                        <xsl:if test="SinkUpdate/swPrivateData/swCreditNovationClearingStatus/swRPClearedTradeUSINamespace">
							<swRPClearedTradeUSINamespace>
								<xsl:value-of select="SinkUpdate/swPrivateData/swCreditNovationClearingStatus/swRPClearedTradeUSINamespace"/>
							</swRPClearedTradeUSINamespace>
						</xsl:if>
                    </swCreditNovationClearingStatus>    
                </xsl:if>
			</swPrivateData>
		</SinkUpdate>
	</xsl:template>
</xsl:stylesheet>
