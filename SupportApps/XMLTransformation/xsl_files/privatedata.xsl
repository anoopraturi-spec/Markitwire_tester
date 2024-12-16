<?xml version="1.0"?>
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
	<xsl:template match="/">	
		<PrivateData>			
			<xsl:if test="PrivateData/swPrivateTradeId">
				<swPrivateTradeId>
					<xsl:value-of select="PrivateData/swPrivateTradeId"/>
				</swPrivateTradeId>
			</xsl:if>
			<xsl:if test="PrivateData/swTradingBookId">
				<swTradingBookId>
					<xsl:value-of select="PrivateData/swTradingBookId"/>
				</swTradingBookId>
			</xsl:if>
			<xsl:if test="PrivateData/swBrokerPartyId">
				<swBrokerPartyId>
					<xsl:value-of select="PrivateData/swBrokerPartyId"/>
				</swBrokerPartyId>
			</xsl:if>				
			<xsl:if test="PrivateData/swBrokerTradeId">
				<swBrokerTradeId>
					<xsl:value-of select="PrivateData/swBrokerTradeId"/>
				</swBrokerTradeId>
			</xsl:if>
			<xsl:if test="PrivateData/swSalesCredit">
				<swSalesCredit>
					<xsl:value-of select="PrivateData/swSalesCredit"/>
				</swSalesCredit>
			</xsl:if>	
			<xsl:if test="PrivateData/swBrokerageAmount">
				<swBrokerageAmount>
					<xsl:if test="PrivateData/swBrokerageAmount/currency">
						<currency>
							<xsl:value-of select="PrivateData/swBrokerageAmount/currency"/>
						</currency>
					</xsl:if>
					<xsl:if test="PrivateData/swBrokerageAmount/amount">
						<amount>
							<xsl:value-of select="PrivateData/swBrokerageAmount/amount"/>
						</amount>
					</xsl:if>
				</swBrokerageAmount>
			</xsl:if>			
			<xsl:if test="PrivateData/swExecutionMode">
				<swExecutionMode>
					<xsl:value-of select="PrivateData/swExecutionMode"/>
				</swExecutionMode>
			</xsl:if>			
			<xsl:if test="PrivateData/swNormalisation">
				<swNormalisation>
					<xsl:if test="PrivateData/swNormalisation/swNormalisationDate">
						<swNormalisationDate>
							<xsl:value-of select="PrivateData/swNormalisation/swNormalisationDate"/>
						</swNormalisationDate>
					</xsl:if>
					<xsl:if test="PrivateData/swNormalisation/swOriginalTradeDate">
						<swOriginalTradeDate>
							<xsl:value-of select="PrivateData/swNormalisation/swOriginalTradeDate"/>
						</swOriginalTradeDate>
					</xsl:if>
					<xsl:if test="PrivateData/swNormalisation/swOriginalEffectiveDate">
						<swOriginalEffectiveDate>
							<xsl:value-of select="PrivateData/swNormalisation/swOriginalEffectiveDate"/>
						</swOriginalEffectiveDate>
					</xsl:if>
					<xsl:if test="PrivateData/swNormalisation/swOriginalTerminationDate">
						<swOriginalTerminationDate>
							<xsl:value-of select="PrivateData/swNormalisation/swOriginalTerminationDate"/>
						</swOriginalTerminationDate>
					</xsl:if>
				</swNormalisation>
			</xsl:if>			
			<xsl:if test="PrivateData/swBatchId">
				<swBatchId>
					<xsl:value-of select="PrivateData/swBatchId"/>
				</swBatchId>
			</xsl:if>			
			<xsl:if test="PrivateData/swAssociatedFuture">
				<swAssociatedFuture>
					<xsl:if test="PrivateData/swAssociatedFuture/swFutureName">
						<swFutureName>
							<xsl:value-of select="PrivateData/swAssociatedFuture/swFutureName"/>
						</swFutureName>
					</xsl:if>
					<xsl:if test="PrivateData/swAssociatedFuture/swQuantity">
						<swQuantity>
							<xsl:value-of select="PrivateData/swAssociatedFuture/swQuantity"/>
						</swQuantity>
					</xsl:if>
					<xsl:if test="PrivateData/swAssociatedFuture/swMaturity">
						<swMaturity>
							<xsl:value-of select="PrivateData/swAssociatedFuture/swMaturity"/>
						</swMaturity>
					</xsl:if>
					<xsl:if test="PrivateData/swAssociatedFuture/swDescription">
						<swDescription>
							<xsl:value-of select="PrivateData/swAssociatedFuture/swDescription"/>
						</swDescription>
					</xsl:if>
					<xsl:if test="PrivateData/swAssociatedFuture/swPrice">
						<swPrice>
							<xsl:value-of select="PrivateData/swAssociatedFuture/swPrice"/>
						</swPrice>
					</xsl:if>
				</swAssociatedFuture>
			</xsl:if>			
			<xsl:if test="PrivateData/swSwaptionExercise">
				<swSwaptionExercise>
					<xsl:if test="PrivateData/swSwaptionExercise/swTradingBookId">
						<swTradingBookId>
							<xsl:value-of select="PrivateData/swSwaptionExercise/swTradingBookId"/>
						</swTradingBookId>
					</xsl:if>
				</swSwaptionExercise>
			</xsl:if>			
			<xsl:if test="PrivateData/swAdditionalField">
				<xsl:for-each select="PrivateData/swAdditionalField">
					<swAdditionalField>
						<xsl:attribute name="sequence">
							<xsl:value-of select="@sequence" />
						</xsl:attribute>
						<xsl:value-of select="text()" />
					</swAdditionalField>
				</xsl:for-each>
			</xsl:if>			
			<xsl:if test="PrivateData/swReAffirmNotRequired">
				<swReAffirmNotRequired>
					<xsl:value-of select="PrivateData/swReAffirmNotRequired"/>
				</swReAffirmNotRequired>
			</xsl:if>
			<xsl:if test="PrivateData/swInterOpTradeId">
				<swInterOpTradeId>
					<xsl:value-of select="PrivateData/swInterOpTradeId"/>
				</swInterOpTradeId>
			</xsl:if>
			<xsl:if test="PrivateData/swOtherPartyInterOpTradeId">
				<swOtherPartyInterOpTradeId>
					<xsl:value-of select="PrivateData/swOtherPartyInterOpTradeId"/>
				</swOtherPartyInterOpTradeId>
			</xsl:if>
			<xsl:if test="PrivateData/swInterOpSupplementId">
				<swInterOpSupplementId>
					<xsl:value-of select="PrivateData/swInterOpSupplementId"/>
				</swInterOpSupplementId>
			</xsl:if>
			<xsl:if test="PrivateData/swOldPrivateTradeId">
				<swOldPrivateTradeId>
					<xsl:value-of select="PrivateData/swOldPrivateTradeId"/>
				</swOldPrivateTradeId>
			</xsl:if>
			<xsl:if test="PrivateData/swDSMatchSupplementId">
				<swDSMatchSupplementId>
					<xsl:value-of select="PrivateData/swDSMatchSupplementId"/>
				</swDSMatchSupplementId>
			</xsl:if>
			<xsl:if test="PrivateData/swNettingString">
				<swNettingString>
					<xsl:value-of select="PrivateData/swNettingString"/>
				</swNettingString>
			</xsl:if>
			<xsl:if test="PrivateData/swClearingBrokerId">
				<swClearingBrokerId>
					<xsl:value-of select="PrivateData/swClearingBrokerId"/>
				</swClearingBrokerId>
			</xsl:if>
			<xsl:if test="PrivateData/swPrivateFundId">
				<swPrivateFundId>
					<xsl:value-of select="PrivateData/swPrivateFundId"/>
				</swPrivateFundId>
			</xsl:if>
			<xsl:if test="PrivateData/swClearingBatchId">
				<swClearingBatchId>
					<xsl:value-of select="PrivateData/swClearingBatchId"/>
				</swClearingBatchId>
			</xsl:if>
			<xsl:if test="PrivateData/swMarginRunPreference">
				<swMarginRunPreference>
					<xsl:value-of select="PrivateData/swMarginRunPreference"/>
				</swMarginRunPreference>
			</xsl:if>
			<xsl:if test="PrivateData/swOutgoingReAffirmsNovation">
				<swOutgoingReAffirmsNovation>
					<xsl:value-of select="PrivateData/swOutgoingReAffirmsNovation"/>
				</swOutgoingReAffirmsNovation>
			</xsl:if>
			<xsl:if test="PrivateData/swClearingHouseId">
				<swClearingHouseId>
					<xsl:value-of select="PrivateData/swClearingHouseId"/>
				</swClearingHouseId>
			</xsl:if>
			
			<xsl:if test="PrivateData/swDSMatchWorkflowFields">
				<swDSMatchWorkflowFields>
					<xsl:if test="PrivateData/swDSMatchWorkflowFields/swDSMatchComment">
						<swDSMatchComment>
							<xsl:value-of select="PrivateData/swDSMatchWorkflowFields/swDSMatchComment"/>
						</swDSMatchComment>
					</xsl:if>
					<xsl:if test="PrivateData/swDSMatchWorkflowFields/swDSMatchSuperId">
						<swDSMatchSuperId>
							<xsl:value-of select="PrivateData/swDSMatchWorkflowFields/swDSMatchSuperId"/>
						</swDSMatchSuperId>
					</xsl:if>
					<xsl:if test="PrivateData/swDSMatchWorkflowFields/swDSMatchDeskId">
						<swDSMatchDeskId>
							<xsl:value-of select="PrivateData/swDSMatchWorkflowFields/swDSMatchDeskId"/>
						</swDSMatchDeskId>
					</xsl:if>
					<xsl:if test="PrivateData/swDSMatchWorkflowFields/swDSMatchDesignatedPartyId">
						<swDSMatchDesignatedPartyId>
							<xsl:value-of select="PrivateData/swDSMatchWorkflowFields/swDSMatchDesignatedPartyId"/>
						</swDSMatchDesignatedPartyId>
					</xsl:if>
					<xsl:if test="PrivateData/swDSMatchWorkflowFields/swDSMatchBrokerName">
						<swDSMatchBrokerName>
							<xsl:value-of select="PrivateData/swDSMatchWorkflowFields/swDSMatchBrokerName"/>
						</swDSMatchBrokerName>
					</xsl:if>
				</swDSMatchWorkflowFields>
			</xsl:if>			
			<xsl:if test="PrivateData/swClearIfEligible">
				<swClearIfEligible>
					<xsl:value-of select="PrivateData/swClearIfEligible"/>
				</swClearIfEligible>
			</xsl:if>
			<xsl:if test="PrivateData/swSendForConfirmation">
				<swSendForConfirmation>
					<xsl:value-of select="PrivateData/swSendForConfirmation"/>
				</swSendForConfirmation>
			</xsl:if>
			<xsl:if test="PrivateData/swTraderId">
				<swTraderId>
					<xsl:value-of select="PrivateData/swTraderId"/>
				</swTraderId>
			</xsl:if>											
			<xsl:if test="PrivateData/swOriginatingEvent">
				<swOriginatingEvent>
					<xsl:value-of select="PrivateData/swOriginatingEvent"/>
				</swOriginatingEvent>
			</xsl:if>
			<xsl:if test="PrivateData/swPriceFormingEvent">
				<swPriceFormingEvent>
					<xsl:value-of select="PrivateData/swPriceFormingEvent"/>
				</swPriceFormingEvent>
			</xsl:if>
			<xsl:if test="PrivateData/swExecutionDateTime">
				<swExecutionDateTime>
					<xsl:value-of select="PrivateData/swExecutionDateTime"/>
				</swExecutionDateTime>
			</xsl:if>
			<xsl:if test="PrivateData/swExecutionVenueType">
				<swExecutionVenueType>
					<xsl:value-of select="PrivateData/swExecutionVenueType"/>
				</swExecutionVenueType>
			</xsl:if>
			<xsl:if test="PrivateData/swBrokerLocation">
				<swBrokerLocation>
					<xsl:value-of select="PrivateData/swBrokerLocation"/>
				</swBrokerLocation>
			</xsl:if>
			<xsl:if test="PrivateData/swDeskLocation">
				<swDeskLocation>
					<xsl:value-of select="PrivateData/swDeskLocation"/>
				</swDeskLocation>
			</xsl:if>
			<xsl:if test="PrivateData/swTraderLocation">
				<swTraderLocation>
					<xsl:value-of select="PrivateData/swTraderLocation"/>
				</swTraderLocation>
			</xsl:if>
			<xsl:if test="PrivateData/swSalesLocation">
				<swSalesLocation>
					<xsl:value-of select="PrivateData/swSalesLocation"/>
				</swSalesLocation>
			</xsl:if>
			<xsl:if test="PrivateData/swBranchLocation">
				<swBranchLocation>
					<xsl:value-of select="PrivateData/swBranchLocation"/>
				</swBranchLocation>
			</xsl:if>
			<xsl:if test="PrivateData/swBranchId">
				<swBranchId>
					<xsl:value-of select="PrivateData/swBranchId"/>
				</swBranchId>
			</xsl:if>
			<xsl:if test="PrivateData/swBeneficiaryIdPrefix">
				<swBeneficiaryIdPrefix>
					<xsl:value-of select="PrivateData/swBeneficiaryIdPrefix"/>
				</swBeneficiaryIdPrefix>
			</xsl:if>
			<xsl:if test="PrivateData/swBeneficiaryIdValue">
				<swBeneficiaryIdValue>
					<xsl:value-of select="PrivateData/swBeneficiaryIdValue"/>
				</swBeneficiaryIdValue>
			</xsl:if>
			<xsl:if test="PrivateData/swOffPlatformVerificationType">
				<swOffPlatformVerificationType>
					<xsl:value-of select="PrivateData/swOffPlatformVerificationType"/>
				</swOffPlatformVerificationType>
			</xsl:if>
			<xsl:if test="PrivateData/swOffPlatformConfirmationType">
				<swOffPlatformConfirmationType>
					<xsl:value-of select="PrivateData/swOffPlatformConfirmationType"/>
				</swOffPlatformConfirmationType>
			</xsl:if>
			<xsl:if test="PrivateData/swOffPlatformConfirmedTimestamp">
				<swOffPlatformConfirmedTimestamp>
					<xsl:value-of select="PrivateData/swOffPlatformConfirmedTimestamp"/>
				</swOffPlatformConfirmedTimestamp>
			</xsl:if>
			<xsl:if test="PrivateData/swNonStandardTerms">
				<swNonStandardTerms>
					<xsl:value-of select="PrivateData/swNonStandardTerms"/>
				</swNonStandardTerms>
			</xsl:if>
			<xsl:if test="PrivateData/swCollateralized">
				<swCollateralized>
					<xsl:value-of select="PrivateData/swCollateralized"/>
				</swCollateralized>
			</xsl:if>
			<xsl:if test="PrivateData/swCollateralPortfolioCode">
				<swCollateralPortfolioCode>
					<xsl:value-of select="PrivateData/swCollateralPortfolioCode"/>
				</swCollateralPortfolioCode>
			</xsl:if>	
			<xsl:if test="PrivateData/swEventIdentifier">
				<swEventIdentifier>
					<xsl:value-of select="PrivateData/swEventIdentifier"/>
				</swEventIdentifier>
			</xsl:if>
			<xsl:if test="PrivateData/swGTRBulkEventProcessingID">
				<swGTRBulkEventProcessingID>
					<xsl:value-of select="PrivateData/swGTRBulkEventProcessingID"/>
				</swGTRBulkEventProcessingID>
			</xsl:if>
			<xsl:if test="PrivateData/swCommercialActivity">
				<swCommercialActivity>
					<xsl:value-of select="PrivateData/swCommercialActivity"/>
				</swCommercialActivity>
			</xsl:if>
			<xsl:if test="PrivateData/swTradingCapacity">
				<swTradingCapacity>
					<xsl:value-of select="PrivateData/swTradingCapacity"/>
				</swTradingCapacity>
			</xsl:if>								
			<xsl:if test="PrivateData/swMTMMessageId">
				<swMTMMessageId>
					<xsl:value-of select="PrivateData/swMTMMessageId"/>
				</swMTMMessageId>
			</xsl:if>				
			<xsl:if test="PrivateData/swPriorReporting">
				<swPriorReporting>
					<xsl:if test="PrivateData/swPriorReporting/swEventIdentifier">
						<swEventIdentifier>
							<xsl:value-of select="PrivateData/swPriorReporting/swEventIdentifier"/>
						</swEventIdentifier>
					</xsl:if>
					<xsl:if test="PrivateData/swPriorReporting/swGTRBulkEventProcessingID">
						<swGTRBulkEventProcessingID>
							<xsl:value-of select="PrivateData/swPriorReporting/swGTRBulkEventProcessingID"/>
						</swGTRBulkEventProcessingID>
					</xsl:if>
					<xsl:if test="PrivateData/swPriorReporting/swExecutionDateTime">
						<swExecutionDateTime>
							<xsl:value-of select="PrivateData/swPriorReporting/swExecutionDateTime"/>
						</swExecutionDateTime>
					</xsl:if>
					<xsl:if test="PrivateData/swPriorReporting/swBrokerLocation">
						<swBrokerLocation>
							<xsl:value-of select="PrivateData/swPriorReporting/swBrokerLocation"/>
						</swBrokerLocation>
					</xsl:if>
					<xsl:if test="PrivateData/swPriorReporting/swDeskLocation">
						<swDeskLocation>
							<xsl:value-of select="PrivateData/swPriorReporting/swDeskLocation"/>
						</swDeskLocation>
					</xsl:if>
					<xsl:if test="PrivateData/swPriorReporting/swTraderLocation">
						<swTraderLocation>
							<xsl:value-of select="PrivateData/swPriorReporting/swTraderLocation"/>
						</swTraderLocation>
					</xsl:if>
					<xsl:if test="PrivateData/swPriorReporting/swSalesLocation">
						<swSalesLocation>
							<xsl:value-of select="PrivateData/swPriorReporting/swSalesLocation"/>
						</swSalesLocation>
					</xsl:if>
					<xsl:if test="PrivateData/swPriorReporting/swOffPlatformVerificationType">
						<swOffPlatformVerificationType>
							<xsl:value-of select="PrivateData/swPriorReporting/swOffPlatformVerificationType"/>
						</swOffPlatformVerificationType>
					</xsl:if>
					<xsl:if test="PrivateData/swPriorReporting/swOffPlatformConfirmationType">
						<swOffPlatformConfirmationType>
							<xsl:value-of select="PrivateData/swPriorReporting/swOffPlatformConfirmationType"/>
						</swOffPlatformConfirmationType>
					</xsl:if>
					<xsl:if test="PrivateData/swPriorReporting/swOffPlatformConfirmedTimestamp">
						<swOffPlatformConfirmedTimestamp>
							<xsl:value-of select="PrivateData/swPriorReporting/swOffPlatformConfirmedTimestamp"/>
						</swOffPlatformConfirmedTimestamp>
					</xsl:if>
				</swPriorReporting>
			</xsl:if>			
			<xsl:if test="PrivateData/swPBClientReporting">
				<swPBClientReporting>
					<xsl:if test="PrivateData/swPBClientReporting/swGTRBulkEventProcessingID">
						<swGTRBulkEventProcessingID>						
							<xsl:value-of select="PrivateData/swPBClientReporting/swGTRBulkEventProcessingID"/>
						</swGTRBulkEventProcessingID>
					</xsl:if>	
					<xsl:if test="PrivateData/swPBClientReporting/swExecutionDateTime">
						<swExecutionDateTime>						
							<xsl:value-of select="PrivateData/swPBClientReporting/swExecutionDateTime"/>
						</swExecutionDateTime>
					</xsl:if>	
					<xsl:if test="PrivateData/swPBClientReporting/swExecutionVenueType">
						<swExecutionVenueType>						
							<xsl:value-of select="PrivateData/swPBClientReporting/swExecutionVenueType"/>
						</swExecutionVenueType>
					</xsl:if>	
					<xsl:if test="PrivateData/swPBClientReporting/swBrokerLocation">
						<swBrokerLocation>						
							<xsl:value-of select="PrivateData/swPBClientReporting/swBrokerLocation"/>
						</swBrokerLocation>
					</xsl:if>	
					<xsl:if test="PrivateData/swPBClientReporting/swDeskLocation">
						<swDeskLocation>						
							<xsl:value-of select="PrivateData/swPBClientReporting/swDeskLocation"/>
						</swDeskLocation>
					</xsl:if>	
					<xsl:if test="PrivateData/swPBClientReporting/swTraderLocation">
						<swTraderLocation>						
							<xsl:value-of select="PrivateData/swPBClientReporting/swTraderLocation"/>
						</swTraderLocation>
					</xsl:if>	
					<xsl:if test="PrivateData/swPBClientReporting/swSalesLocation">
						<swSalesLocation>						
							<xsl:value-of select="PrivateData/swPBClientReporting/swSalesLocation"/>
						</swSalesLocation>
					</xsl:if>	
					<xsl:if test="PrivateData/swPBClientReporting/swOffPlatformVerificationType">
						<swOffPlatformVerificationType>						
							<xsl:value-of select="PrivateData/swPBClientReporting/swOffPlatformVerificationType"/>
						</swOffPlatformVerificationType>
					</xsl:if>	
					<xsl:if test="PrivateData/swPBClientReporting/swOffPlatformConfirmationType">
						<swOffPlatformConfirmationType>						
							<xsl:value-of select="PrivateData/swPBClientReporting/swOffPlatformConfirmationType"/>
						</swOffPlatformConfirmationType>
					</xsl:if>	
					<xsl:if test="PrivateData/swPBClientReporting/swOffPlatformConfirmedTimestamp">
						<swOffPlatformConfirmedTimestamp>						
							<xsl:value-of select="PrivateData/swPBClientReporting/swOffPlatformConfirmedTimestamp"/>
						</swOffPlatformConfirmedTimestamp>
					</xsl:if>
					<xsl:if test="PrivateData/swPBClientReporting/swCollateralized">
						<swCollateralized>						
							<xsl:value-of select="PrivateData/swPBClientReporting/swCollateralized"/>
						</swCollateralized>
					</xsl:if>	
				</swPBClientReporting>
			</xsl:if>					
			<xsl:if test="PrivateData/swDFReporting">
				<swDFReporting>
					<xsl:if test="PrivateData/swDFReporting/swEventIdentifier">
						<swEventIdentifier>
							<xsl:value-of select="PrivateData/swDFReporting/swEventIdentifier"/>
						</swEventIdentifier>
					</xsl:if>
					<xsl:if test="PrivateData/swDFReporting/swEndUserException">
						<swEndUserException>
							<xsl:value-of select="PrivateData/swDFReporting/swEndUserException"/>
						</swEndUserException>
					</xsl:if>
					<xsl:if test="PrivateData/swDFReporting/swReportRT">
						<swReportRT>
							<xsl:value-of select="PrivateData/swDFReporting/swReportRT"/>
						</swReportRT>
					</xsl:if>
					<xsl:if test="PrivateData/swDFReporting/swReportPET">
						<swReportPET>
							<xsl:value-of select="PrivateData/swDFReporting/swReportPET"/>
						</swReportPET>
					</xsl:if>
					<xsl:if test="PrivateData/swDFReporting/swReportCONF">
						<swReportCONF>
							<xsl:value-of select="PrivateData/swDFReporting/swReportCONF"/>
						</swReportCONF>
					</xsl:if>
					<xsl:if test="PrivateData/swDFReporting/swReportLIFECYCLE">
						<swReportLIFECYCLE>
							<xsl:value-of select="PrivateData/swDFReporting/swReportLIFECYCLE"/>
						</swReportLIFECYCLE>
					</xsl:if>
					<xsl:if test="PrivateData/swDFReporting/swUSI">
						<swUSI>
							<xsl:value-of select="PrivateData/swDFReporting/swUSI"/>
						</swUSI>
					</xsl:if>
					<xsl:if test="PrivateData/swDFReporting/swUSINamespace">
						<swUSINamespace>
							<xsl:value-of select="PrivateData/swDFReporting/swUSINamespace"/>
						</swUSINamespace>
					</xsl:if>
					<xsl:if test="PrivateData/swDFReporting/swPriorUSI">
						<swPriorUSI>
							<xsl:value-of select="PrivateData/swDFReporting/swPriorUSI"/>
						</swPriorUSI>
					</xsl:if>
					<xsl:if test="PrivateData/swDFReporting/swPriorUSINamespace">
						<swPriorUSINamespace>
							<xsl:value-of select="PrivateData/swDFReporting/swPriorUSINamespace"/>
						</swPriorUSINamespace>
					</xsl:if>
					<xsl:if test="PrivateData/swDFReporting/swBlockUSI">
						<swBlockUSI>
							<xsl:value-of select="PrivateData/swDFReporting/swBlockUSI"/>
						</swBlockUSI>
					</xsl:if>
					<xsl:if test="PrivateData/swDFReporting/swBlockUSINamespace">
						<swBlockUSINamespace>
							<xsl:value-of select="PrivateData/swDFReporting/swBlockUSINamespace"/>
						</swBlockUSINamespace>
					</xsl:if>
					<xsl:if test="PrivateData/swDFReporting/swGTRBulkEventProcessingID">
						<swGTRBulkEventProcessingID>
							<xsl:value-of select="PrivateData/swDFReporting/swGTRBulkEventProcessingID"/>
						</swGTRBulkEventProcessingID>
					</xsl:if>
					<xsl:if test="PrivateData/swDFReporting/swReportingTRs">
						<swReportingTRs>
							<xsl:if test="PrivateData/swDFReporting/swReportingTRs/swRoute1Destination">
								<swRoute1Destination>
									<xsl:value-of select="PrivateData/swDFReporting/swReportingTRs/swRoute1Destination"/>
								</swRoute1Destination>
							</xsl:if>
							<xsl:if test="PrivateData/swDFReporting/swReportingTRs/swRoute1Intermediary">
								<swRoute1Intermediary>
									<xsl:value-of select="PrivateData/swDFReporting/swReportingTRs/swRoute1Intermediary"/>
								</swRoute1Intermediary>
							</xsl:if>
						</swReportingTRs>
					</xsl:if>
					<xsl:if test="PrivateData/swDFReporting/swRegulatoryReportable">
						<swRegulatoryReportable>
							<xsl:value-of select="PrivateData/swDFReporting/swRegulatoryReportable"/>
						</swRegulatoryReportable>
					</xsl:if>
				</swDFReporting>
			</xsl:if>			
			<xsl:if test="PrivateData/swFeeDFReporting">
				<swFeeDFReporting>
					<xsl:if test="PrivateData/swFeeDFReporting/swReportRT">
						<swReportRT>						
							<xsl:value-of select="PrivateData/swFeeDFReporting/swReportRT"/>
						</swReportRT>
					</xsl:if>
					<xsl:if test="PrivateData/swFeeDFReporting/swUSI">
						<swUSI>						
							<xsl:value-of select="PrivateData/swFeeDFReporting/swUSI"/>
						</swUSI>
					</xsl:if>
					<xsl:if test="PrivateData/swFeeDFReporting/swUSINamespace">
						<swUSINamespace>						
							<xsl:value-of select="PrivateData/swFeeDFReporting/swUSINamespace"/>
						</swUSINamespace>
					</xsl:if>
					<xsl:if test="PrivateData/swFeeDFReporting/swPriorUSI">
						<swPriorUSI>						
							<xsl:value-of select="PrivateData/swFeeDFReporting/swPriorUSI"/>
						</swPriorUSI>
					</xsl:if>
					<xsl:if test="PrivateData/swFeeDFReporting/swPriorUSINamespace">
						<swPriorUSINamespace>						
							<xsl:value-of select="PrivateData/swFeeDFReporting/swPriorUSINamespace"/>
						</swPriorUSINamespace>
					</xsl:if>
					<xsl:if test="PrivateData/swFeeDFReporting/swBlockUSI">
						<swBlockUSI>						
							<xsl:value-of select="PrivateData/swFeeDFReporting/swBlockUSI"/>
						</swBlockUSI>
					</xsl:if>
					<xsl:if test="PrivateData/swFeeDFReporting/swBlockUSINamespace">
						<swBlockUSINamespace>						
							<xsl:value-of select="PrivateData/swFeeDFReporting/swBlockUSINamespace"/>
						</swBlockUSINamespace>
					</xsl:if>
					<xsl:if test="PrivateData/swFeeDFReporting/swGTRBulkEventProcessingID">
						<swGTRBulkEventProcessingID>						
							<xsl:value-of select="PrivateData/swFeeDFReporting/swGTRBulkEventProcessingID"/>
						</swGTRBulkEventProcessingID>
					</xsl:if>
					<xsl:if test="PrivateData/swFeeDFReporting/swReportingTRs">
						<swReportingTRs>						
							<xsl:if test="PrivateData/swFeeDFReporting/swReportingTRs/swRoute1Destination">
								<swRoute1Destination>
									<xsl:value-of select="PrivateData/swFeeDFReporting/swReportingTRs/swRoute1Destination"/>
								</swRoute1Destination>
							</xsl:if>
							<xsl:if test="PrivateData/swFeeDFReporting/swReportingTRs/swRoute1Intermediary">
								<swRoute1Intermediary>
									<xsl:value-of select="PrivateData/swFeeDFReporting/swReportingTRs/swRoute1Intermediary"/>
								</swRoute1Intermediary>
							</xsl:if>
						</swReportingTRs>
					</xsl:if>
					<xsl:if test="PrivateData/swFeeDFReporting/swExecutionDateTime">
						<swExecutionDateTime>						
							<xsl:value-of select="PrivateData/swFeeDFReporting/swExecutionDateTime"/>
						</swExecutionDateTime>
					</xsl:if>
					<xsl:if test="PrivateData/swFeeDFReporting/swBrokerLocation">
						<swBrokerLocation>						
							<xsl:value-of select="PrivateData/swFeeDFReporting/swBrokerLocation"/>
						</swBrokerLocation>
					</xsl:if>
					<xsl:if test="PrivateData/swFeeDFReporting/swDeskLocation">
						<swDeskLocation>						
							<xsl:value-of select="PrivateData/swFeeDFReporting/swDeskLocation"/>
						</swDeskLocation>
					</xsl:if>
					<xsl:if test="PrivateData/swFeeDFReporting/swTraderLocation">
						<swTraderLocation>						
							<xsl:value-of select="PrivateData/swFeeDFReporting/swTraderLocation"/>
						</swTraderLocation>
					</xsl:if>
					<xsl:if test="PrivateData/swFeeDFReporting/swSalesLocation">
						<swSalesLocation>						
							<xsl:value-of select="PrivateData/swFeeDFReporting/swSalesLocation"/>
						</swSalesLocation>
					</xsl:if>								
				</swFeeDFReporting>
			</xsl:if>						
			<xsl:if test="PrivateData/swPriorDFReporting">
				<swPriorDFReporting>
					<xsl:if test="PrivateData/swPriorDFReporting/swEventIdentifier">
						<swEventIdentifier>
							<xsl:value-of select="PrivateData/swPriorDFReporting/swEventIdentifier"/>
						</swEventIdentifier>
					</xsl:if>
					<xsl:if test="PrivateData/swPriorDFReporting/swEndUserException">
						<swEndUserException>
							<xsl:value-of select="PrivateData/swPriorDFReporting/swEndUserException"/>
						</swEndUserException>
					</xsl:if>
					<xsl:if test="PrivateData/swPriorDFReporting/swReportLIFECYCLE">
						<swReportLIFECYCLE>
							<xsl:value-of select="PrivateData/swPriorDFReporting/swReportLIFECYCLE"/>
						</swReportLIFECYCLE>
					</xsl:if>
					<xsl:if test="PrivateData/swPriorDFReporting/swBlockUSI">
						<swBlockUSI>
							<xsl:value-of select="PrivateData/swPriorDFReporting/swBlockUSI"/>
						</swBlockUSI>
					</xsl:if>
					<xsl:if test="PrivateData/swPriorDFReporting/swBlockUSINamespace">
						<swBlockUSINamespace>
							<xsl:value-of select="PrivateData/swPriorDFReporting/swBlockUSINamespace"/>
						</swBlockUSINamespace>
					</xsl:if>
					<xsl:if test="PrivateData/swPriorDFReporting/swGTRBulkEventProcessingID">
						<swGTRBulkEventProcessingID>
							<xsl:value-of select="PrivateData/swPriorDFReporting/swGTRBulkEventProcessingID"/>
						</swGTRBulkEventProcessingID>
					</xsl:if>
					<xsl:if test="PrivateData/swPriorDFReporting/swExecutionDateTime">
						<swExecutionDateTime>
							<xsl:value-of select="PrivateData/swPriorDFReporting/swExecutionDateTime"/>
						</swExecutionDateTime>
					</xsl:if>
					<xsl:if test="PrivateData/swPriorDFReporting/swBrokerLocation">
						<swBrokerLocation>
							<xsl:value-of select="PrivateData/swPriorDFReporting/swBrokerLocation"/>
						</swBrokerLocation>
					</xsl:if>
					<xsl:if test="PrivateData/swPriorDFReporting/swDeskLocation">
						<swDeskLocation>
							<xsl:value-of select="PrivateData/swPriorDFReporting/swDeskLocation"/>
						</swDeskLocation>
					</xsl:if>
					<xsl:if test="PrivateData/swPriorDFReporting/swTraderLocation">
						<swTraderLocation>
							<xsl:value-of select="PrivateData/swPriorDFReporting/swTraderLocation"/>
						</swTraderLocation>
					</xsl:if>
					<xsl:if test="PrivateData/swPriorDFReporting/swSalesLocation">
						<swSalesLocation>
							<xsl:value-of select="PrivateData/swPriorDFReporting/swSalesLocation"/>
						</swSalesLocation>
					</xsl:if>
					<xsl:if test="PrivateData/swPriorDFReporting/swOffPlatformVerificationType">
						<swOffPlatformVerificationType>
							<xsl:value-of select="PrivateData/swPriorDFReporting/swOffPlatformVerificationType"/>
						</swOffPlatformVerificationType>
					</xsl:if>
					<xsl:if test="PrivateData/swPriorDFReporting/swOffPlatformConfirmationType">
						<swOffPlatformConfirmationType>
							<xsl:value-of select="PrivateData/swPriorDFReporting/swOffPlatformConfirmationType"/>
						</swOffPlatformConfirmationType>
					</xsl:if>
					<xsl:if test="PrivateData/swPriorDFReporting/swOffPlatformConfirmedTimestamp">
						<swOffPlatformConfirmedTimestamp>
							<xsl:value-of select="PrivateData/swPriorDFReporting/swOffPlatformConfirmedTimestamp"/>
						</swOffPlatformConfirmedTimestamp>
					</xsl:if>						
					<xsl:if test="PrivateData/swPriorDFReporting/swRegulatoryReportable">
						<swRegulatoryReportable>
							<xsl:value-of select="PrivateData/swPriorDFReporting/swRegulatoryReportable"/>
						</swRegulatoryReportable>
					</xsl:if>
				</swPriorDFReporting>
			</xsl:if>												
			<xsl:if test="PrivateData/swPBClientDFReporting">
				<swPBClientDFReporting>
					<xsl:if test="PrivateData/swPBClientDFReporting/swEndUserException">
						<swEndUserException>
							<xsl:value-of select="PrivateData/swPBClientDFReporting/swEndUserException"/>
						</swEndUserException>
					</xsl:if>
					<xsl:if test="PrivateData/swPBClientDFReporting/swReportPET">
						<swReportPET>
							<xsl:value-of select="PrivateData/swPBClientDFReporting/swReportPET"/>
						</swReportPET>
					</xsl:if>
					<xsl:if test="PrivateData/swPBClientDFReporting/swReportCONF">
						<swReportCONF>
							<xsl:value-of select="PrivateData/swPBClientDFReporting/swReportCONF"/>
						</swReportCONF>
					</xsl:if>
					<xsl:if test="PrivateData/swPBClientDFReporting/swUSI">
						<swUSI>
							<xsl:value-of select="PrivateData/swPBClientDFReporting/swUSI"/>
						</swUSI>
					</xsl:if>
					<xsl:if test="PrivateData/swPBClientDFReporting/swUSINamespace">
						<swUSINamespace>
							<xsl:value-of select="PrivateData/swPBClientDFReporting/swUSINamespace"/>
						</swUSINamespace>
					</xsl:if>
					<xsl:if test="PrivateData/swPBClientDFReporting/swPriorUSI">
						<swPriorUSI>
							<xsl:value-of select="PrivateData/swPBClientDFReporting/swPriorUSI"/>
						</swPriorUSI>
					</xsl:if>
					<xsl:if test="PrivateData/swPBClientDFReporting/swPriorUSINamespace">
						<swPriorUSINamespace>
							<xsl:value-of select="PrivateData/swPBClientDFReporting/swPriorUSINamespace"/>
						</swPriorUSINamespace>
					</xsl:if>
					<xsl:if test="PrivateData/swPBClientDFReporting/swBlockUSI">
						<swBlockUSI>
							<xsl:value-of select="PrivateData/swPBClientDFReporting/swBlockUSI"/>
						</swBlockUSI>
					</xsl:if>
					<xsl:if test="PrivateData/swPBClientDFReporting/swBlockUSINamespace">
						<swBlockUSINamespace>
							<xsl:value-of select="PrivateData/swPBClientDFReporting/swBlockUSINamespace"/>
						</swBlockUSINamespace>
					</xsl:if>
					<xsl:if test="PrivateData/swPBClientDFReporting/swGTRBulkEventProcessingID">
						<swGTRBulkEventProcessingID>
							<xsl:value-of select="PrivateData/swPBClientDFReporting/swGTRBulkEventProcessingID"/>
						</swGTRBulkEventProcessingID>
					</xsl:if>
					<xsl:if test="PrivateData/swPBClientDFReporting/swReportingTRs">
						<swReportingTRs>						
							<xsl:if test="PrivateData/swPBClientDFReporting/swReportingTRs/swRoute1Destination">
								<swRoute1Destination>
									<xsl:value-of select="PrivateData/swPBClientDFReporting/swReportingTRs/swRoute1Destination"/>
								</swRoute1Destination>
							</xsl:if>
							<xsl:if test="PrivateData/swPBClientDFReporting/swReportingTRs/swRoute1Intermediary">
								<swRoute1Intermediary>
									<xsl:value-of select="PrivateData/swPBClientDFReporting/swReportingTRs/swRoute1Intermediary"/>
								</swRoute1Intermediary>
							</xsl:if>
						</swReportingTRs>
					</xsl:if>
					<xsl:if test="PrivateData/swPBClientDFReporting/swExecutionDateTime">
						<swExecutionDateTime>
							<xsl:value-of select="PrivateData/swPBClientDFReporting/swExecutionDateTime"/>
						</swExecutionDateTime>
					</xsl:if>						
					<xsl:if test="PrivateData/swPBClientDFReporting/swExecutionVenueType">
						<swExecutionVenueType>
							<xsl:value-of select="PrivateData/swPBClientDFReporting/swExecutionVenueType"/>
						</swExecutionVenueType>
					</xsl:if>
					<xsl:if test="PrivateData/swPBClientDFReporting/swBrokerLocation">
						<swBrokerLocation>
							<xsl:value-of select="PrivateData/swPBClientDFReporting/swBrokerLocation"/>
						</swBrokerLocation>
					</xsl:if>
					<xsl:if test="PrivateData/swPBClientDFReporting/swDeskLocation">
						<swDeskLocation>
							<xsl:value-of select="PrivateData/swPBClientDFReporting/swDeskLocation"/>
						</swDeskLocation>
					</xsl:if>
					<xsl:if test="PrivateData/swPBClientDFReporting/swTraderLocation">
						<swTraderLocation>
							<xsl:value-of select="PrivateData/swPBClientDFReporting/swTraderLocation"/>
						</swTraderLocation>
					</xsl:if>
					<xsl:if test="PrivateData/swPBClientDFReporting/swSalesLocation">
						<swSalesLocation>
							<xsl:value-of select="PrivateData/swPBClientDFReporting/swSalesLocation"/>
						</swSalesLocation>
					</xsl:if>
					<xsl:if test="PrivateData/swPBClientDFReporting/swOffPlatformVerificationType">
						<swOffPlatformVerificationType>
							<xsl:value-of select="PrivateData/swPBClientDFReporting/swOffPlatformVerificationType"/>
						</swOffPlatformVerificationType>
					</xsl:if>
					<xsl:if test="PrivateData/swPBClientDFReporting/swOffPlatformConfirmationType">
						<swOffPlatformConfirmationType>
							<xsl:value-of select="PrivateData/swPBClientDFReporting/swOffPlatformConfirmationType"/>
						</swOffPlatformConfirmationType>
					</xsl:if>
					<xsl:if test="PrivateData/swPBClientDFReporting/swOffPlatformConfirmedTimestamp">
						<swOffPlatformConfirmedTimestamp>
							<xsl:value-of select="PrivateData/swPBClientDFReporting/swOffPlatformConfirmedTimestamp"/>
						</swOffPlatformConfirmedTimestamp>
					</xsl:if>	
					<xsl:if test="PrivateData/swPBClientDFReporting/swNonStandardTerms">
						<swNonStandardTerms>
							<xsl:value-of select="PrivateData/swPBClientDFReporting/swNonStandardTerms"/>
						</swNonStandardTerms>
					</xsl:if>
					<xsl:if test="PrivateData/swPBClientDFReporting/swCollateralized">
						<swCollateralized>
							<xsl:value-of select="PrivateData/swPBClientDFReporting/swCollateralized"/>
						</swCollateralized>
					</xsl:if>						
					<xsl:if test="PrivateData/swPBClientDFReporting/swRegulatoryReportable">
						<swRegulatoryReportable>
							<xsl:value-of select="PrivateData/swPBClientDFReporting/swRegulatoryReportable"/>
						</swRegulatoryReportable>
					</xsl:if>
				</swPBClientDFReporting>
			</xsl:if>			
			<xsl:if test="PrivateData/swAllocationDFReporting">
				<swAllocationDFReporting>
					<xsl:if test="PrivateData/swAllocationDFReporting/swAllocation">
						<swAllocation>
							<xsl:if test="PrivateData/swAllocationDFReporting/swAllocation/swObligatoryReporting">
								<swObligatoryReporting>
									<xsl:value-of select="PrivateData/swAllocationDFReporting/swAllocation/swObligatoryReporting"/>
								</swObligatoryReporting>
							</xsl:if>
							<xsl:if test="PrivateData/swAllocationDFReporting/swAllocation/swCollateralized">
								<swCollateralized>
									<xsl:value-of select="PrivateData/swAllocationDFReporting/swAllocation/swCollateralized"/>
								</swCollateralized>
							</xsl:if>
						</swAllocation>
					</xsl:if>
				</swAllocationDFReporting>	
			</xsl:if>					
			<xsl:if test="PrivateData/swJFSAReporting">
				<swJFSAReporting>
					<xsl:if test="PrivateData/swJFSAReporting/swObligatoryReporting">
						<swObligatoryReporting>
							<xsl:value-of select="PrivateData/swJFSAReporting/swObligatoryReporting"/>
						</swObligatoryReporting>
					</xsl:if>	
					<xsl:if test="PrivateData/swJFSAReporting/swEndUserException">
						<swEndUserException>
							<xsl:value-of select="PrivateData/swJFSAReporting/swEndUserException"/>
						</swEndUserException>
					</xsl:if>	
					<xsl:if test="PrivateData/swJFSAReporting/swReportPTC">
						<swReportPTC>
							<xsl:value-of select="PrivateData/swJFSAReporting/swReportPTC"/>
						</swReportPTC>
					</xsl:if>	
					<xsl:if test="PrivateData/swJFSAReporting/swReportCONF">
						<swReportCONF>
							<xsl:value-of select="PrivateData/swJFSAReporting/swReportCONF"/>
						</swReportCONF>
					</xsl:if>	
					<xsl:if test="PrivateData/swJFSAReporting/swPriorUTI">
						<swPriorUTI>
							<xsl:value-of select="PrivateData/swJFSAReporting/swPriorUTI"/>
						</swPriorUTI>
					</xsl:if>	
					<xsl:if test="PrivateData/swJFSAReporting/swPriorUTINamespace">
						<swPriorUTINamespace>
							<xsl:value-of select="PrivateData/swJFSAReporting/swPriorUTINamespace"/>
						</swPriorUTINamespace>
					</xsl:if>	
					<xsl:if test="PrivateData/swJFSAReporting/swBlockUTI">
						<swBlockUTI>
							<xsl:value-of select="PrivateData/swJFSAReporting/swBlockUTI"/>
						</swBlockUTI>
					</xsl:if>	
					<xsl:if test="PrivateData/swJFSAReporting/swBlockUTINamespace">
						<swBlockUTINamespace>
							<xsl:value-of select="PrivateData/swJFSAReporting/swBlockUTINamespace"/>
						</swBlockUTINamespace>
					</xsl:if>	
					<xsl:if test="PrivateData/swJFSAReporting/swReportingTRs">
						<swReportingTRs>						
							<xsl:if test="PrivateData/swJFSAReporting/swReportingTRs/swRoute1Destination">
								<swRoute1Destination>
									<xsl:value-of select="PrivateData/swJFSAReporting/swReportingTRs/swRoute1Destination"/>
								</swRoute1Destination>
							</xsl:if>
							<xsl:if test="PrivateData/swJFSAReporting/swReportingTRs/swRoute1Intermediary">
								<swRoute1Intermediary>
									<xsl:value-of select="PrivateData/swJFSAReporting/swReportingTRs/swRoute1Intermediary"/>
								</swRoute1Intermediary>
							</xsl:if>
						</swReportingTRs>
					</xsl:if>	
				</swJFSAReporting>
			</xsl:if>			
			<xsl:if test="PrivateData/swPriorJFSAReporting">
				<swPriorJFSAReporting>
					<xsl:if test="PrivateData/swPriorJFSAReporting/swObligatoryReporting">
						<swObligatoryReporting>
							<xsl:value-of select="PrivateData/swPriorJFSAReporting/swObligatoryReporting"/>
						</swObligatoryReporting>
					</xsl:if>	
					<xsl:if test="PrivateData/swPriorJFSAReporting/swEndUserException">
						<swEndUserException>
							<xsl:value-of select="PrivateData/swPriorJFSAReporting/swEndUserException"/>
						</swEndUserException>
					</xsl:if>	
					<xsl:if test="PrivateData/swPriorJFSAReporting/swReportPTC">
						<swReportPTC>
							<xsl:value-of select="PrivateData/swPriorJFSAReporting/swReportPTC"/>
						</swReportPTC>
					</xsl:if>	
					<xsl:if test="PrivateData/swPriorJFSAReporting/swReportCONF">
						<swReportCONF>
							<xsl:value-of select="PrivateData/swPriorJFSAReporting/swReportCONF"/>
						</swReportCONF>
					</xsl:if>	
					<xsl:if test="PrivateData/swPriorJFSAReporting/swBlockUTI">
						<swBlockUTI>
							<xsl:value-of select="PrivateData/swPriorJFSAReporting/swBlockUTI"/>
						</swBlockUTI>
					</xsl:if>	
					<xsl:if test="PrivateData/swPriorJFSAReporting/swBlockUTINamespace">
						<swBlockUTINamespace>
							<xsl:value-of select="PrivateData/swPriorJFSAReporting/swBlockUTINamespace"/>
						</swBlockUTINamespace>
					</xsl:if>	
					<xsl:if test="PrivateData/swPriorJFSAReporting/swReportingTRs">
						<swReportingTRs>						
							<xsl:if test="PrivateData/swPriorJFSAReporting/swReportingTRs/swRoute1Destination">
								<swRoute1Destination>
									<xsl:value-of select="PrivateData/swPriorJFSAReporting/swReportingTRs/swRoute1Destination"/>
								</swRoute1Destination>
							</xsl:if>
							<xsl:if test="PrivateData/swPriorJFSAReporting/swReportingTRs/swRoute1Intermediary">
								<swRoute1Intermediary>
									<xsl:value-of select="PrivateData/swPriorJFSAReporting/swReportingTRs/swRoute1Intermediary"/>
								</swRoute1Intermediary>
							</xsl:if>
						</swReportingTRs>
					</xsl:if>	
				</swPriorJFSAReporting>
			</xsl:if>			
			<xsl:if test="PrivateData/swPBClientJFSAReporting">
				<swPBClientJFSAReporting>
					<xsl:if test="PrivateData/swPBClientJFSAReporting/swEndUserException">
						<swEndUserException>
							<xsl:value-of select="PrivateData/swPBClientJFSAReporting/swEndUserException"/>
						</swEndUserException>
					</xsl:if>	
					<xsl:if test="PrivateData/swPBClientJFSAReporting/swObligatoryReporting">
						<swObligatoryReporting>
							<xsl:value-of select="PrivateData/swPBClientJFSAReporting/swObligatoryReporting"/>
						</swObligatoryReporting>
					</xsl:if>							
					<xsl:if test="PrivateData/swPBClientJFSAReporting/swReportPTC">
						<swReportPTC>
							<xsl:value-of select="PrivateData/swPBClientJFSAReporting/swReportPTC"/>
						</swReportPTC>
					</xsl:if>	
					<xsl:if test="PrivateData/swPBClientJFSAReporting/swReportCONF">
						<swReportCONF>
							<xsl:value-of select="PrivateData/swPBClientJFSAReporting/swReportCONF"/>
						</swReportCONF>
					</xsl:if>	
					<xsl:if test="PrivateData/swPBClientJFSAReporting/swPriorUTI">
						<swPriorUTI>
							<xsl:value-of select="PrivateData/swPBClientJFSAReporting/swPriorUTI"/>
						</swPriorUTI>
					</xsl:if>	
					<xsl:if test="PrivateData/swPBClientJFSAReporting/swPriorUTINamespace">
						<swPriorUTINamespace>
							<xsl:value-of select="PrivateData/swPBClientJFSAReporting/swPriorUTINamespace"/>
						</swPriorUTINamespace>
					</xsl:if>	
					<xsl:if test="PrivateData/swPBClientJFSAReporting/swBlockUTI">
						<swBlockUTI>
							<xsl:value-of select="PrivateData/swPBClientJFSAReporting/swBlockUTI"/>
						</swBlockUTI>
					</xsl:if>	
					<xsl:if test="PrivateData/swPBClientJFSAReporting/swBlockUTINamespace">
						<swBlockUTINamespace>
							<xsl:value-of select="PrivateData/swPBClientJFSAReporting/swBlockUTINamespace"/>
						</swBlockUTINamespace>
					</xsl:if>	
					<xsl:if test="PrivateData/swPBClientJFSAReporting/swReportingTRs">
						<swReportingTRs>						
							<xsl:if test="PrivateData/swPBClientJFSAReporting/swReportingTRs/swRoute1Destination">
								<swRoute1Destination>
									<xsl:value-of select="PrivateData/swPBClientJFSAReporting/swReportingTRs/swRoute1Destination"/>
								</swRoute1Destination>
							</xsl:if>
							<xsl:if test="PrivateData/swPBClientJFSAReporting/swReportingTRs/swRoute1Intermediary">
								<swRoute1Intermediary>
									<xsl:value-of select="PrivateData/swPBClientJFSAReporting/swReportingTRs/swRoute1Intermediary"/>
								</swRoute1Intermediary>
							</xsl:if>
						</swReportingTRs>
					</xsl:if>	
				</swPBClientJFSAReporting>
			</xsl:if>						
			<xsl:if test="PrivateData/swAllocationJFSAReporting">
				<swAllocationJFSAReporting>
					<xsl:if test="PrivateData/swAllocationJFSAReporting/swAllocation">
						<swAllocation>
							<xsl:if test="PrivateData/swAllocationJFSAReporting/swAllocation/swObligatoryReporting">
								<swObligatoryReporting>
									<xsl:value-of select="PrivateData/swAllocationJFSAReporting/swAllocation/swObligatoryReporting"/>
								</swObligatoryReporting>
							</xsl:if>
							<xsl:if test="PrivateData/swAllocationJFSAReporting/swAllocation/swCollateralized">
							<swCollateralized>
								<xsl:value-of select="PrivateData/swAllocationJFSAReporting/swAllocation/swCollateralized"/>
							</swCollateralized>
							</xsl:if>
						</swAllocation>
					</xsl:if>
				</swAllocationJFSAReporting>
			</xsl:if>				
			<xsl:if test="PrivateData/swESMAReporting">
				<swESMAReporting>
					<xsl:if test="PrivateData/swESMAReporting/swObligatoryReporting">
						<swObligatoryReporting>
							<xsl:value-of select="PrivateData/swESMAReporting/swObligatoryReporting"/>
						</swObligatoryReporting>
					</xsl:if>							
					<xsl:if test="PrivateData/swESMAReporting/swReportPTC">
						<swReportPTC>
							<xsl:value-of select="PrivateData/swESMAReporting/swReportPTC"/>
						</swReportPTC>
					</xsl:if>	
					<xsl:if test="PrivateData/swESMAReporting/swReportCONF">
						<swReportCONF>
							<xsl:value-of select="PrivateData/swESMAReporting/swReportCONF"/>
						</swReportCONF>
					</xsl:if>	
					<xsl:if test="PrivateData/swESMAReporting/swPriorUTI">
						<swPriorUTI>
							<xsl:value-of select="PrivateData/swESMAReporting/swPriorUTI"/>
						</swPriorUTI>
					</xsl:if>	
					<xsl:if test="PrivateData/swESMAReporting/swPriorUTINamespace">
						<swPriorUTINamespace>
							<xsl:value-of select="PrivateData/swESMAReporting/swPriorUTINamespace"/>
						</swPriorUTINamespace>
					</xsl:if>	
					<xsl:if test="PrivateData/swESMAReporting/swBlockUTI">
						<swBlockUTI>
							<xsl:value-of select="PrivateData/swESMAReporting/swBlockUTI"/>
						</swBlockUTI>
					</xsl:if>	
					<xsl:if test="PrivateData/swESMAReporting/swBlockUTINamespace">
						<swBlockUTINamespace>
							<xsl:value-of select="PrivateData/swESMAReporting/swBlockUTINamespace"/>
						</swBlockUTINamespace>
					</xsl:if>	
					<xsl:if test="PrivateData/swESMAReporting/swReportingTRs">
						<swReportingTRs>						
							<xsl:if test="PrivateData/swESMAReporting/swReportingTRs/swRoute1Destination">
								<swRoute1Destination>
									<xsl:value-of select="PrivateData/swESMAReporting/swReportingTRs/swRoute1Destination"/>
								</swRoute1Destination>
							</xsl:if>
							<xsl:if test="PrivateData/swESMAReporting/swReportingTRs/swRoute1Intermediary">
								<swRoute1Intermediary>
									<xsl:value-of select="PrivateData/swESMAReporting/swReportingTRs/swRoute1Intermediary"/>
								</swRoute1Intermediary>
							</xsl:if>
						</swReportingTRs>
					</xsl:if>	
				</swESMAReporting>
			</xsl:if>			
			<xsl:if test="PrivateData/swPriorESMAReporting">
				<swPriorESMAReporting>
					<xsl:if test="PrivateData/swPriorESMAReporting/swObligatoryReporting">
						<swObligatoryReporting>
							<xsl:value-of select="PrivateData/swPriorESMAReporting/swObligatoryReporting"/>
						</swObligatoryReporting>
					</xsl:if>							
					<xsl:if test="PrivateData/swPriorESMAReporting/swReportPTC">
						<swReportPTC>
							<xsl:value-of select="PrivateData/swPriorESMAReporting/swReportPTC"/>
						</swReportPTC>
					</xsl:if>	
					<xsl:if test="PrivateData/swPriorESMAReporting/swReportCONF">
						<swReportCONF>
							<xsl:value-of select="PrivateData/swPriorESMAReporting/swReportCONF"/>
						</swReportCONF>
					</xsl:if>	
					<xsl:if test="PrivateData/swPriorESMAReporting/swBlockUTI">
						<swBlockUTI>
							<xsl:value-of select="PrivateData/swPriorESMAReporting/swBlockUTI"/>
						</swBlockUTI>
					</xsl:if>	
					<xsl:if test="PrivateData/swPriorESMAReporting/swBlockUTINamespace">
						<swBlockUTINamespace>
							<xsl:value-of select="PrivateData/swPriorESMAReporting/swBlockUTINamespace"/>
						</swBlockUTINamespace>
					</xsl:if>	
					<xsl:if test="PrivateData/swPriorESMAReporting/swReportingTRs">
						<swReportingTRs>						
							<xsl:if test="PrivateData/swPriorESMAReporting/swReportingTRs/swRoute1Destination">
								<swRoute1Destination>
									<xsl:value-of select="PrivateData/swPriorESMAReporting/swReportingTRs/swRoute1Destination"/>
								</swRoute1Destination>
							</xsl:if>
							<xsl:if test="PrivateData/swPriorESMAReporting/swReportingTRs/swRoute1Intermediary">
								<swRoute1Intermediary>
									<xsl:value-of select="PrivateData/swPriorESMAReporting/swReportingTRs/swRoute1Intermediary"/>
								</swRoute1Intermediary>
							</xsl:if>
						</swReportingTRs>
					</xsl:if>	
				</swPriorESMAReporting>
			</xsl:if>						
			<xsl:if test="PrivateData/swPBClientESMAReporting">
				<swPBClientESMAReporting>
					<xsl:if test="PrivateData/swPBClientESMAReporting/swObligatoryReporting">
						<swObligatoryReporting>
							<xsl:value-of select="PrivateData/swPBClientESMAReporting/swObligatoryReporting"/>
						</swObligatoryReporting>
					</xsl:if>							
					<xsl:if test="PrivateData/swPBClientESMAReporting/swReportPTC">
						<swReportPTC>
							<xsl:value-of select="PrivateData/swPBClientESMAReporting/swReportPTC"/>
						</swReportPTC>
					</xsl:if>	
					<xsl:if test="PrivateData/swPBClientESMAReporting/swReportCONF">
						<swReportCONF>
							<xsl:value-of select="PrivateData/swPBClientESMAReporting/swReportCONF"/>
						</swReportCONF>
					</xsl:if>	
					<xsl:if test="PrivateData/swPBClientESMAReporting/swPriorUTI">
						<swPriorUTI>
							<xsl:value-of select="PrivateData/swPBClientESMAReporting/swPriorUTI"/>
						</swPriorUTI>
					</xsl:if>	
					<xsl:if test="PrivateData/swPBClientESMAReporting/swPriorUTINamespace">
						<swPriorUTINamespace>
							<xsl:value-of select="PrivateData/swPBClientESMAReporting/swPriorUTINamespace"/>
						</swPriorUTINamespace>
					</xsl:if>	
					<xsl:if test="PrivateData/swPBClientESMAReporting/swBlockUTI">
						<swBlockUTI>
							<xsl:value-of select="PrivateData/swPBClientESMAReporting/swBlockUTI"/>
						</swBlockUTI>
					</xsl:if>	
					<xsl:if test="PrivateData/swPBClientESMAReporting/swBlockUTINamespace">
						<swBlockUTINamespace>
							<xsl:value-of select="PrivateData/swPBClientESMAReporting/swBlockUTINamespace"/>
						</swBlockUTINamespace>
					</xsl:if>	
					<xsl:if test="PrivateData/swPBClientESMAReporting/swReportingTRs">
						<swReportingTRs>						
							<xsl:if test="PrivateData/swPBClientESMAReporting/swReportingTRs/swRoute1Destination">
								<swRoute1Destination>
									<xsl:value-of select="PrivateData/swPBClientESMAReporting/swReportingTRs/swRoute1Destination"/>
								</swRoute1Destination>
							</xsl:if>
							<xsl:if test="PrivateData/swPBClientESMAReporting/swReportingTRs/swRoute1Intermediary">
								<swRoute1Intermediary>
									<xsl:value-of select="PrivateData/swPBClientESMAReporting/swReportingTRs/swRoute1Intermediary"/>
								</swRoute1Intermediary>
							</xsl:if>
						</swReportingTRs>
					</xsl:if>	
				</swPBClientESMAReporting>
			</xsl:if>			
			<xsl:if test="PrivateData/swAllocationESMAReporting">
				<swAllocationESMAReporting>
					<xsl:if test="PrivateData/swAllocationESMAReporting/swAllocation">
						<swAllocation>
							<xsl:if test="PrivateData/swAllocationESMAReporting/swAllocation/swObligatoryReporting">
								<swObligatoryReporting>
									<xsl:value-of select="PrivateData/swAllocationESMAReporting/swAllocation/swObligatoryReporting"/>
								</swObligatoryReporting>
							</xsl:if>
							<xsl:if test="PrivateData/swAllocationESMAReporting/swAllocation/swCollateralized">
							<swCollateralized>
								<xsl:value-of select="PrivateData/swAllocationESMAReporting/swAllocation/swCollateralized"/>
							</swCollateralized>
							</xsl:if>
						</swAllocation>
					</xsl:if>
				</swAllocationESMAReporting>
			</xsl:if>		
			<xsl:if test="PrivateData/swNovationExecutionTradeId">
				<swNovationExecutionTradeId>
					<xsl:value-of select="PrivateData/swNovationExecutionTradeId"/>
				</swNovationExecutionTradeId>
			</xsl:if>			
			<xsl:if test="PrivateData/swCANReporting">
				<swCANReporting>
					<xsl:if test="PrivateData/swCANReporting/swReportPTC">
						<swReportPTC>
							<xsl:value-of select="PrivateData/swCANReporting/swReportPTC"/>
						</swReportPTC>
					</xsl:if>	
					<xsl:if test="PrivateData/swCANReporting/swReportCONF">
						<swReportCONF>
							<xsl:value-of select="PrivateData/swCANReporting/swReportCONF"/>
						</swReportCONF>
					</xsl:if>
				</swCANReporting>
			</xsl:if>		
		</PrivateData>
	</xsl:template> 
</xsl:stylesheet>
