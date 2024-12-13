<xsl:transform xmlns:xsl="http://www.w3.org/1999/XSL/Transform" version="1.0">
    <xsl:template match="/">
        <StylesheetVersion>1.1.402</StylesheetVersion>
        <trade>
            <TradeId>
                <xsl:text>"</xsl:text>
                <xsl:value-of select="/SWML/swHeader/tradeId"/>
                <xsl:text>"</xsl:text>
            </TradeId>
            <BrokerTradeId>
                <xsl:text>"</xsl:text>
                <xsl:value-of select="//swBrokerTradeId"/>
                <xsl:text>"</xsl:text>
            </BrokerTradeId>
            <TradeSource>
                <xsl:text>"</xsl:text>
                <xsl:value-of select="/SWML/swHeader/swTradeSource"/>
                <xsl:text>"</xsl:text>
            </TradeSource>
            <MajorVersion>
                <xsl:text>"</xsl:text>
                <xsl:value-of select="/SWML/swHeader/swTradeVersionId"/>
                <xsl:text>"</xsl:text>
            </MajorVersion>
            <Trader>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swTrader[partyReference/@href=//swPrivateData/partyReference/@href]/swUserName"/>
	                    <xsl:text>"</xsl:text>
            </Trader>
            <BlockTradeId>
                        <xsl:text>"</xsl:text>
                        <xsl:value-of select="//swBlockTradeId"/>
                        <xsl:text>"</xsl:text>
            </BlockTradeId>
            <BatchId>
                        <xsl:text>"</xsl:text>
                        <xsl:value-of select="//swBatchId"/>
                        <xsl:text>"</xsl:text>
            </BatchId>
            <PrivateBookingState>
                        <xsl:text>"</xsl:text>
                        <xsl:value-of select="//swPrivateData/swPrivateBookingState"/>
                        <xsl:text>"</xsl:text>
            </PrivateBookingState>
            <PrivateProcessState>
                        <xsl:text>"</xsl:text>
                        <xsl:value-of select="//swPrivateData/swPrivateProcessState"/>
                        <xsl:text>"</xsl:text>
            </PrivateProcessState>
            <BookId>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swPrivateData/swTradingBookId"/>
	                    <xsl:text>"</xsl:text>
            </BookId>
            <BusinessDayConvention>
                            <xsl:text>"</xsl:text>
                            <xsl:value-of select="//calculationPeriodDates/calculationPeriodDatesAdjustments/businessDayConvention"/> 
                            <xsl:text>"</xsl:text>
	   </BusinessDayConvention>
            <CounterPartyBIC>
	                    <xsl:text>"</xsl:text>
	                    <xsl:choose>
	                        <xsl:when test="//swPrivateData/partyReference[@href='#partyA'] | //swPrivateData/partyReference[@href='partyA']">
	                            <xsl:value-of select="//party[@id!='partyA']/partyId"/>
	                        </xsl:when>
	                        <xsl:when test="//swPrivateData/partyReference[@href='#partyB'] | //swPrivateData/partyReference[@href='partyB']">
	                            <xsl:value-of select="//party[@id!='partyB']/partyId"/>
	                        </xsl:when>
	                        <xsl:when test="//swPrivateData/partyReference[@href='#partyC'] | //swPrivateData/partyReference[@href='partyC']">
	                            <xsl:value-of select="//party[@id!='partyC']/partyId"/>
	                        </xsl:when>
	                        <xsl:when test="//swPrivateData/partyReference[@href='#partyD'] | //swPrivateData/partyReference[@href='partyD']">
	                            <xsl:value-of select="//party[@id!='partyD']/partyId"/>
	                        </xsl:when>
	                        <xsl:when test="//swPrivateData/partyReference[@href='#partyE'] | //swPrivateData/partyReference[@href='partyE']">
	                            <xsl:value-of select="//party[@id!='partyE']/partyId"/>
	                        </xsl:when>
	                        <xsl:otherwise/>
	                    </xsl:choose>
	                    <xsl:text>"</xsl:text>
            </CounterPartyBIC>
            <CounterPartyLE>
	                    <xsl:text>"</xsl:text>
	                    <xsl:choose>
	                        <xsl:when test="//swPrivateData/partyReference[@href='#partyA'] | //swPrivateData/partyReference[@href='partyA']">
	                            <xsl:value-of select="//party[@id!='partyA']/partyName"/>
	                        </xsl:when>
	                        <xsl:when test="//swPrivateData/partyReference[@href='#partyB'] | //swPrivateData/partyReference[@href='partyB']">
	                            <xsl:value-of select="//party[@id!='partyB']/partyName"/>
	                        </xsl:when>
	                        <xsl:when test="//swPrivateData/partyReference[@href='#partyC'] | //swPrivateData/partyReference[@href='partyC']">
	                            <xsl:value-of select="//party[@id!='partyC']/partyName"/>
	                        </xsl:when>
	                        <xsl:when test="//swPrivateData/partyReference[@href='#partyD'] | //swPrivateData/partyReference[@href='partyD']">
	                            <xsl:value-of select="//party[@id!='partyD']/partyName"/>
	                        </xsl:when>
	                        <xsl:when test="//swPrivateData/partyReference[@href='#partyE'] | //swPrivateData/partyReference[@href='partyE']">
	                            <xsl:value-of select="//party[@id!='partyE']/partyName"/>
	                        </xsl:when>
	                        <xsl:otherwise/>
	                    </xsl:choose>
	                    <xsl:text>"</xsl:text>
            </CounterPartyLE>
            <Currency>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swapStream[@id='fixedLeg']/calculationPeriodAmount/calculation/notionalSchedule/notionalStepSchedule/currency | //swapStream[@id='floatingLeg']/calculationPeriodAmount/calculation/notionalSchedule/notionalStepSchedule/currency | //capFloorStream/calculationPeriodAmount/calculation/notionalSchedule/notionalStepSchedule/currency | //equityPremium/paymentAmount/currency | //variance/varianceAmount/currency | //fra/notional/currency"/>
	                    <xsl:text>"</xsl:text>
            </Currency>
            <ContractState>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swTradeStatus"/>
	                    <xsl:text>"</xsl:text>
            </ContractState>
            <ProductType>
	                    <xsl:text>"</xsl:text>
	                    <xsl:choose>
	                        <xsl:when test="/SWML/swStructuredTradeDetails/swProductType[.='Single Currency Basis Swap']">Basis Swap</xsl:when>
	                        <xsl:when test="/SWML/swStructuredTradeDetails/swProductType[.='SingleCurrencyInterestRateSwap']">IRS</xsl:when>
	                        <xsl:when test="/SWML/swBlockAction">
	                            <xsl:value-of select="//SWML/swBlockAction/swProductType"/>
	                        </xsl:when>
	                        <xsl:otherwise>
	                            <xsl:value-of select="/SWML/swStructuredTradeDetails/swProductType"/>
	                        </xsl:otherwise>
	                    </xsl:choose>
	                    <xsl:text>"</xsl:text>
            </ProductType>
            <LEBIC>
	                    <xsl:text>"</xsl:text>
	                    <xsl:choose>
	                        <xsl:when test="//swPrivateData/partyReference[@href='#partyA'] | //swPrivateData/partyReference[@href='partyA']">
	                            <xsl:value-of select="//party[@id='partyA']/partyId"/>
	                        </xsl:when>
	                        <xsl:when test="//swPrivateData/partyReference[@href='#partyB'] | //swPrivateData/partyReference[@href='partyB']">
	                            <xsl:value-of select="//party[@id='partyB']/partyId"/>
	                        </xsl:when>
	                        <xsl:when test="//swPrivateData/partyReference[@href='#partyC'] | //swPrivateData/partyReference[@href='partyC']">
	                            <xsl:value-of select="//party[@id='partyC']/partyId"/>
	                        </xsl:when>
	                        <xsl:when test="//swPrivateData/partyReference[@href='#partyD'] | //swPrivateData/partyReference[@href='partyD']">
	                            <xsl:value-of select="//party[@id='partyD']/partyId"/>
	                        </xsl:when>
	                        <xsl:when test="//swPrivateData/partyReference[@href='#partyE'] | //swPrivateData/partyReference[@href='partyE']">
	                            <xsl:value-of select="//party[@id='partyE']/partyId"/>
	                        </xsl:when>
	                        <xsl:otherwise/>
	                    </xsl:choose>
	                    <xsl:text>"</xsl:text>
            </LEBIC>
            <InternalTradeId>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swPrivateTradeId"/>
	                    <xsl:text>"</xsl:text>
            </InternalTradeId>
            <Notional>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swapStream[@id='fixedLeg']/calculationPeriodAmount/calculation/notionalSchedule/notionalStepSchedule/initialValue | //swapStream[@id='floatingLeg']/calculationPeriodAmount/calculation/notionalSchedule/notionalStepSchedule/initialValue | //capFloorStream/calculationPeriodAmount/calculation/notionalSchedule/notionalStepSchedule/initialValue | //fra/notional/amount"/>
	                    <xsl:text>"</xsl:text>
            </Notional>
            <Rate>
	                    <!-- RTSTR:7700: Added xpath for Cap / Floor -->
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//fixedRateSchedule/initialValue | //fra/fixedRate"/>
	                    <xsl:text>"</xsl:text>
            </Rate>
            <TradeDate>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//tradeHeader/tradeDate"/>
	                    <xsl:text>"</xsl:text>
            </TradeDate>
            <StartDate>
	                    <!-- RTSTR-7700: Modifications for Basis and Cross Currency Swaps -->
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swapStream[@id='fixedLeg']/calculationPeriodDates/effectiveDate/unadjustedDate | //capFloorStream/calculationPeriodDates/effectiveDate/unadjustedDate | //observationsStartDate/adjustableDate/unadjustableDate | //fra/adjustedEffectiveDate | //swapStream[@id='floatingLeg']/calculationPeriodDates/effectiveDate/unadjustedDate"/>
	                    <xsl:text>"</xsl:text>
	    </StartDate>
	    <EndDate>
	                    <!-- RTSTR-7700: Modifications for Basis and Cross Currency Swaps -->
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swapStream[@id='fixedLeg']/calculationPeriodDates/terminationDate/unadjustedDate | //capFloorStream/calculationPeriodDates/terminationDate/unadjustedDate | //valuationDate/adjustableDate/unadjustedDate | //fra/adjustedTerminationDate | //swapStream[@id='floatingLeg']/calculationPeriodDates/terminationDate/unadjustedDate"/>
	                    <xsl:text>"</xsl:text>
            </EndDate>
            <OptionCalculationAgent>
                        <xsl:text>"</xsl:text>
                        <xsl:choose><xsl:when test="/SWML/swStructuredTradeDetails/swProductType[.='Swaption']">
                            <xsl:value-of select="//swaption/calculationAgent/calculationAgentParty"/>
                        </xsl:when></xsl:choose>
                        <xsl:text>"</xsl:text>
            </OptionCalculationAgent>
            <DealDate>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swTradeVersionTimestamp"/>
	                    <xsl:text>"</xsl:text>
            </DealDate>
            <ManualConfirm>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swTradeHeader/swManualConfirmationRequired"/>
	                    <xsl:text>"</xsl:text>
            </ManualConfirm>
            <ClearingNotRequired>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swTradeHeader/swClearingNotRequired"/>
	                    <xsl:text>"</xsl:text>
	    </ClearingNotRequired>
	    <EligibleForClearing>
	                    <xsl:text>"</xsl:text>
                        <xsl:choose>
                            <xsl:when test="//swClearing/swEligibleForClearing">
                                <xsl:value-of select="//swClearing/swEligibleForClearing"/>
                            </xsl:when>
                            <xsl:otherwise>false</xsl:otherwise>
                        </xsl:choose>
	                    <xsl:text>"</xsl:text>
            </EligibleForClearing>
            <FixedLegDirection>
	                    <xsl:text>"</xsl:text>
	                    <xsl:choose>
	                        <xsl:when test="//fra/buyerPartyReference[@href=//swPrivateData/partyReference/@href]">Buy</xsl:when>
	                        <xsl:when test="//fra/sellerPartyReference[@href=//swPrivateData/partyReference/@href]">Sell</xsl:when>
	                        <xsl:when test="//swapStream[@id='fixedLeg']/payerPartyReference[@href=//swPrivateData/partyReference/@href]">Pay</xsl:when>
	                        <xsl:when test="//swapStream[@id='fixedLeg']/receiverPartyReference[@href=//swPrivateData/partyReference/@href]">Receive</xsl:when>
                            <xsl:otherwise>
                                <xsl:choose>
                                    <xsl:when test="/SWML/swStructuredTradeDetails/swProductType[.='Single Currency Basis Swap']"></xsl:when>
                                    <xsl:when test="/SWML/swStructuredTradeDetails/swProductType[.='Cross Currency Basis Swap']"></xsl:when>
                                    <xsl:when test="/SWML/swStructuredTradeDetails/swProductType[.='CapFloor']"></xsl:when>
                                    <xsl:otherwise>
                                        <xsl:choose>
                                            <xsl:when test="//buyerPartyReference[@href=//swPrivateData/partyReference/@href]">Buy</xsl:when>
                                            <xsl:when test="//sellerPartyReference[@href=//swPrivateData/partyReference/@href]">Sell</xsl:when>
                                        </xsl:choose>
                                    </xsl:otherwise>
                                </xsl:choose>
                            </xsl:otherwise>
	                    </xsl:choose>
	                    <xsl:text>"</xsl:text>
            </FixedLegDirection>
            <FloatLegDirection>
                        <xsl:text>"</xsl:text>
                        <xsl:choose>
                            <xsl:when test="//fra/buyerPartyReference[@href=//swPrivateData/partyReference/@href]">Sell</xsl:when>
                            <xsl:when test="//fra/sellerPartyReference[@href=//swPrivateData/partyReference/@href]">Buy</xsl:when>
                            <!-- RTSTR-7700: Modifications for Basis and Cross Currency Swaps -->
                            <xsl:when test="//swapStream[@id='floatingLeg']/payerPartyReference[@href=//swPrivateData/partyReference/@href]">Pay</xsl:when>
                            <xsl:when test="//swapStream[@id='floatingLeg']/receiverPartyReference[@href=//swPrivateData/partyReference/@href]">Receive</xsl:when>
                            <!-- CapFloor -->
                            <xsl:when test="//capFloorStream[@id='floatingLeg']/payerPartyReference[@href=//swPrivateData/partyReference/@href]">Buy</xsl:when>
                            <xsl:when test="//capFloorStream[@id='floatingLeg']/receiverPartyReference[@href=//swPrivateData/partyReference/@href]">Sell</xsl:when>
                        </xsl:choose>
                        <xsl:text>"</xsl:text>
            </FloatLegDirection>
            <OptionDirection>
                        <xsl:text>"</xsl:text>
                        <xsl:choose>
                            <xsl:when test="//capFloorStream[@id='floatingLeg']/payerPartyReference[@href=//swPrivateData/partyReference/@href]">
                                <xsl:choose>
                                    <xsl:when test="//capFloorStream/calculationPeriodAmount/calculation/floatingRateCalculation//buyer='Payer'">Buy</xsl:when>
                                    <xsl:when test="//capFloorStream/calculationPeriodAmount/calculation/floatingRateCalculation//seller='Payer'">Sell</xsl:when>
                                </xsl:choose>
                            </xsl:when>
                            <!-- RTSTR-7700: Modifications for Cap and Floors -->
                            <xsl:when test="//capFloorStream[@id='floatingLeg']/receiverPartyReference[@href=//swPrivateData/partyReference/@href]">
                                <xsl:choose>
                                    <xsl:when test="//capFloorStream/calculationPeriodAmount/calculation/floatingRateCalculation//buyer='Receiver'">Buy</xsl:when>
                                    <xsl:when test="//capFloorStream/calculationPeriodAmount/calculation/floatingRateCalculation//seller='Receiver'">Sell</xsl:when>
                                </xsl:choose>
                            </xsl:when>
                            <xsl:when test="//swaption/buyerPartyReference[@href=//swPrivateData/partyReference/@href]">Buy</xsl:when>
                            <xsl:when test="//swaption/sellerPartyReference[@href=//swPrivateData/partyReference/@href]">Sell</xsl:when>
                        </xsl:choose>
                        <xsl:text>"</xsl:text>
            </OptionDirection>
            <initialExchange>
	                    </initialExchange>
            <MarkToMarket>
            	<xsl:choose>
	        	<xsl:when test="//swapStream[2]/calculationPeriodAmount/calculation/fxLinkedNotionalSchedule">"true"</xsl:when>
	        	<xsl:otherwise>"false"</xsl:otherwise>
	        </xsl:choose>
            </MarkToMarket>
            <FRateIndex>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//floatingRateIndex"/>
	                    <xsl:text>"</xsl:text>
            </FRateIndex>
            <SpreadOverFloating><xsl:value-of select="//swapStream[@id='floatingLeg']//spreadSchedule/initialValue | //capFloorStream[@id='floatingLeg']//spreadSchedule/initialValue"/></SpreadOverFloating>
            <initialExchangeDate>
            <xsl:choose><xsl:when test="//swProductType='Cross Currency Basis Swap'">
	    	                    <xsl:value-of select="//swapStream[@id='floatingLeg2']/calculationPeriodDates/effectiveDate/unadjustedDate"/>
            </xsl:when></xsl:choose>
	    </initialExchangeDate>
            <finalExchangeDate>
	    	                    <xsl:value-of select="//swapStream[@id='floatingLeg2']/calculationPeriodDates/terminationDate/unadjustedDate"/>
            </finalExchangeDate>
            <PrivateBookingState>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swPrivateBookingState"/>
	                    <xsl:text>"</xsl:text>
            </PrivateBookingState>
            <FixedDayBasis>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swapStream[@id='fixedLeg']/calculationPeriodAmount/calculation/dayCountFraction"/>
	                    <xsl:text>"</xsl:text>
	    </FixedDayBasis>
	    <FloatingDayBasis>
	                    <xsl:text>"</xsl:text>
	                    <!--  RTSTR-7700: Modifiied xpath to consider capFloor trades as well -->
	                    <xsl:value-of select="//swapStream[@id='floatingLeg']/calculationPeriodAmount/calculation/dayCountFraction | //capFloor/capFloorStream/calculationPeriodAmount/calculation/dayCountFraction"/>
	                    <xsl:text>"</xsl:text>
            </FloatingDayBasis>
            <FixedConvention>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swapStream[@id='fixedLeg']/paymentDates/paymentDatesAdjustments/businessDayConvention"/>
	                    <xsl:text>"</xsl:text>
	    </FixedConvention>
	    <FloatingConvention>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//self::node()[(name()='swapStream' or name()='capFloorStream') and @id='floatingLeg']/paymentDates/paymentDatesAdjustments/businessDayConvention"/>
	                    <xsl:text>"</xsl:text>
            </FloatingConvention>
            <FirstFixingRate>
	                    <xsl:text>"</xsl:text>
	                    <xsl:choose>
	                        <xsl:when test="//swapStream[@id='floatingLeg']//floatingRateCalculation/initialRate">
	                            <xsl:value-of select="//swapStream[@id='floatingLeg']//floatingRateCalculation/initialRate"/>
	                        </xsl:when>
	                        <xsl:otherwise>
	                            <xsl:choose>
	                                <xsl:when test="//swapStream[@id='floatingLeg']//stubCalculationPeriodAmount/initialStub/stubRate">
	                                    <xsl:value-of select="//swapStream[@id='floatingLeg']//stubCalculationPeriodAmount/initialStub/stubRate"/>
	                                </xsl:when>
	                            </xsl:choose>
	                        </xsl:otherwise>
	                    </xsl:choose>
	                    <xsl:text>"</xsl:text>
            </FirstFixingRate>
            <FixingDateHolidayCentres>
	                    <xsl:text>"</xsl:text>
	                    <xsl:choose>
	                        <xsl:when test="//fra/fixingDateOffset/businessCenters">
	                            <xsl:for-each select="//fra/fixingDateOffset/businessCenters/businessCenter[1]">
	                                <xsl:value-of select="."/>
	                            </xsl:for-each>
	                            <xsl:for-each select="//fra/fixingDateOffset/businessCenters/businessCenter[position()>1]">
	                                <xsl:text>;</xsl:text>
                                    <xsl:value-of select="."/>
                                </xsl:for-each>
	                        </xsl:when>
	                        <xsl:otherwise>
	                            <xsl:for-each select="(//fixingDates)[1]/businessCenters/businessCenter[1]">
	                                <xsl:value-of select="."/>
	                            </xsl:for-each>
	                            <xsl:for-each select="(//fixingDates)[1]/businessCenters/businessCenter[position()>1]">
	                                <xsl:text>;</xsl:text>
                                    <xsl:value-of select="."/>
                                </xsl:for-each>
	                        </xsl:otherwise>
	                    </xsl:choose>
	                    <xsl:text>"</xsl:text>
            </FixingDateHolidayCentres>
            <FixingDateHolidayCentres2>
                        <xsl:text>"</xsl:text>
                        <xsl:for-each select="(//fixingDates)[2]/businessCenters/businessCenter[1]">
                            <xsl:value-of select="."/>
                        </xsl:for-each>
                        <xsl:for-each select="(//fixingDates)[2]/businessCenters/businessCenter[position()>1]">
                            <xsl:text>;</xsl:text>
                            <xsl:value-of select="."/>
                        </xsl:for-each>
                        <xsl:text>"</xsl:text>
            </FixingDateHolidayCentres2>
            <PaymentDateHolidayCentres>
                        <xsl:text>"</xsl:text>
                        <xsl:value-of select="(//paymentDates)[1]/paymentDatesAdjustments/businessCenters/businessCenter[1]"/>
                        <xsl:for-each select="(//paymentDates)[1]/paymentDatesAdjustments/businessCenters/businessCenter[position()>1]">
                            <xsl:text>;</xsl:text>
                            <xsl:value-of select="."/>
                        </xsl:for-each>
                        
                        <xsl:value-of select="//fra/paymentDate/dateAdjustments/businessCenters/businessCenter[1]"/>
                        <xsl:for-each select="//fra/paymentDate/dateAdjustments/businessCenters/businessCenter[position()>1]">
                            <xsl:text>;</xsl:text>
                            <xsl:value-of select="."/>
                        </xsl:for-each>
                        <xsl:text>"</xsl:text>
            </PaymentDateHolidayCentres>
            <FixedRollFrequency>
                        <xsl:text>"</xsl:text>
                        <xsl:value-of select="//swapStream[@id='fixedLeg']/calculationPeriodDates/calculationPeriodFrequency/periodMultiplier"/>
                        <xsl:value-of select="//swapStream[@id='fixedLeg']/calculationPeriodDates/calculationPeriodFrequency/period"/>
                        <!--
                        <xsl:value-of select="//swapStream[@id='fixedLeg']/paymentDates/paymentFrequency/periodMultiplier"/>
                        <xsl:value-of select="//swapStream[@id='fixedLeg']/paymentDates/paymentFrequency/period"/>
                        -->
                        <xsl:text>"</xsl:text>
            </FixedRollFrequency>
            <FixedPaymentFrequency>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swapStream[@id='fixedLeg']/paymentDates/paymentFrequency/periodMultiplier"/>
	                    <xsl:value-of select="//swapStream[@id='fixedLeg']/paymentDates/paymentFrequency/period"/>
	                    <xsl:text>"</xsl:text>
            </FixedPaymentFrequency>
            <FloatingPaymentFrequency>
	                    <xsl:text>"</xsl:text>
	                    <!-- RTSTR-7700: Addition of XPath for Cap / Floor trades-->
	                    <xsl:value-of select="//swapStream[@id='floatingLeg']/paymentDates/paymentFrequency/periodMultiplier | //capFloor/capFloorStream/paymentDates/paymentFrequency/periodMultiplier"/>
	                    <xsl:value-of select="//swapStream[@id='floatingLeg']/paymentDates/paymentFrequency/period | //capFloor/capFloorStream/paymentDates/paymentFrequency/period"/>
	                    <xsl:text>"</xsl:text>
            </FloatingPaymentFrequency>
            <FloatingPaymentFrequency2>
                        <xsl:text>"</xsl:text>
                        <xsl:value-of select="//swapStream[@id='floatingLeg2']/paymentDates/paymentFrequency/periodMultiplier"/>
                        <xsl:value-of select="//swapStream[@id='floatingLeg2']/paymentDates/paymentFrequency/period"/>
                        <xsl:text>"</xsl:text>
            </FloatingPaymentFrequency2>
            <FloatingRollFrequency2>
	                    <xsl:choose>
	                        <!--RTSTR-7700: Addition for Basis and Cross Currency Swaps -->
	                        <xsl:when test="/SWML/swStructuredTradeDetails/swProductType[.='Single Currency Basis Swap'] or /SWML/swStructuredTradeDetails/swProductType[.='Cross Currency Basis Swap']">
	                            <xsl:text>"CalculationPeriodFrequency-</xsl:text>
	                            <xsl:value-of select="//swapStream[@id='floatingLeg2']/calculationPeriodDates/calculationPeriodFrequency/periodMultiplier"/>
	                            <xsl:value-of select="//swapStream[@id='floatingLeg2']/calculationPeriodDates/calculationPeriodFrequency/period"/>
	                            <xsl:text>|ResetFrequency-</xsl:text>
	                            <xsl:value-of select="//swapStream[@id='floatingLeg2']/resetDates/resetFrequency/periodMultiplier"/>
	                            <xsl:value-of select="//swapStream[@id='floatingLeg2']/resetDates/resetFrequency/period"/>
	                            <xsl:text>|IndexTenor-</xsl:text>
	                            <xsl:value-of select="//swapStream[@id='floatingLeg2']/calculationPeriodAmount/calculation/floatingRateCalculation/indexTenor/periodMultiplier"/>
	                            <xsl:value-of select="//swapStream[@id='floatingLeg2']/calculationPeriodAmount/calculation/floatingRateCalculation/indexTenor/period"/>
	                            <xsl:text>"</xsl:text>
	                        </xsl:when>
	                    </xsl:choose>
            </FloatingRollFrequency2> 
            <FloatingRollFrequency>
                        <xsl:choose>
                            <xsl:when test="/SWML/swStructuredTradeDetails/swProductType[.='FRA']">
                            <!--not supported for FRA-->
                                <xsl:text>""</xsl:text>
                            </xsl:when>
	                        <!--RTSTR-7700: Addition for Cap / Floor trades -->
	                        <xsl:when test="/SWML/swStructuredTradeDetails/swProductType[.='CapFloor']">
	                            <xsl:text>"CalculationPeriodFrequency-</xsl:text>
	                            <xsl:value-of select="//capFloor/capFloorStream/calculationPeriodDates/calculationPeriodFrequency/periodMultiplier"/>
	                            <xsl:value-of select="//capFloor/capFloorStream/calculationPeriodDates/calculationPeriodFrequency/period"/>
	                            <xsl:text>|ResetFrequency-</xsl:text>
	                            <xsl:value-of select="//capFloor/capFloorStream/resetDates/resetFrequency/periodMultiplier"/>
	                            <xsl:value-of select="//capFloor/capFloorStream/resetDates/resetFrequency/period"/>
	                            <xsl:text>|IndexTenor-</xsl:text>
	                            <xsl:value-of select="//capFloor/capFloorStream/calculationPeriodAmount/calculation/floatingRateCalculation/indexTenor/periodMultiplier"/>
	                            <xsl:value-of select="//capFloor/capFloorStream/calculationPeriodAmount/calculation/floatingRateCalculation/indexTenor/period"/>
	                            <xsl:text>"</xsl:text>
	                        </xsl:when>
	                        <xsl:otherwise>
	                            <xsl:text>"CalculationPeriodFrequency-</xsl:text>
	                            <xsl:value-of select="//swapStream[@id='floatingLeg']/calculationPeriodDates/calculationPeriodFrequency/periodMultiplier"/>
	                            <xsl:value-of select="//swapStream[@id='floatingLeg']/calculationPeriodDates/calculationPeriodFrequency/period"/>
	                            <xsl:text>|ResetFrequency-</xsl:text>
	                            <xsl:value-of select="//swapStream[@id='floatingLeg']/resetDates/resetFrequency/periodMultiplier"/>
	                            <xsl:value-of select="//swapStream[@id='floatingLeg']/resetDates/resetFrequency/period"/>
	                            <xsl:text>|IndexTenor-</xsl:text>
	                            <xsl:value-of select="//swapStream[@id='floatingLeg']/calculationPeriodAmount/calculation/floatingRateCalculation/indexTenor/periodMultiplier"/>
	                            <xsl:value-of select="//swapStream[@id='floatingLeg']/calculationPeriodAmount/calculation/floatingRateCalculation/indexTenor/period"/>
	                            <xsl:text>"</xsl:text>
	                        </xsl:otherwise>
	                    </xsl:choose>
            </FloatingRollFrequency>
            <FloatingResetFrequency>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swapStream[@id='floatingLeg']/resetDates/resetFrequency/periodMultiplier"/>
	                    <xsl:value-of select="//swapStream[@id='floatingLeg']/resetDates/resetFrequency/period"/>
	                    <xsl:text>"</xsl:text>
            </FloatingResetFrequency>
            <RollDay>
	                    <xsl:text>"</xsl:text>
	                    <xsl:choose>
                            <xsl:when test="/SWML/swStructuredTradeDetails/swProductType[.='ZC Inflation Swap']"></xsl:when>
    	                    <xsl:otherwise><xsl:value-of select="//self::node()[(name()='swapStream' or name()='capFloorStream') and @id='floatingLeg']/calculationPeriodDates/calculationPeriodFrequency/rollConvention"/></xsl:otherwise>
    	                </xsl:choose>
	                    <xsl:text>"</xsl:text>
            </RollDay>
            <NovationDate>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//novation/novationDate"/>
	                    <xsl:text>"</xsl:text>
	    </NovationDate>
	    <NovationTradeDate>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//novation/novationTradeDate"/>
	                    <xsl:text>"</xsl:text>
            </NovationTradeDate>
            <AdditionalField1>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swAdditionalField[@sequence='1']"/>
	                    <xsl:text>"</xsl:text>
	                </AdditionalField1>
	                <AdditionalField2>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swAdditionalField[@sequence='2']"/>
	                    <xsl:text>"</xsl:text>
	                </AdditionalField2>
	                <AdditionalField3>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swAdditionalField[@sequence='3']"/>
	                    <xsl:text>"</xsl:text>
	                </AdditionalField3>
	                <AdditionalField4>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swAdditionalField[@sequence='4']"/>
	                    <xsl:text>"</xsl:text>
	                </AdditionalField4>
	                <AdditionalField5>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swAdditionalField[@sequence='5']"/>
	                    <xsl:text>"</xsl:text>
	                </AdditionalField5>
	                <AdditionalField6>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swAdditionalField[@sequence='6']"/>
	                    <xsl:text>"</xsl:text>
	                </AdditionalField6>
	                <AdditionalField7>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swAdditionalField[@sequence='7']"/>
	                    <xsl:text>"</xsl:text>
	                </AdditionalField7>
	                <AdditionalField8>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swAdditionalField[@sequence='8']"/>
	                    <xsl:text>"</xsl:text>
	                </AdditionalField8>
	                <AdditionalField9>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swAdditionalField[@sequence='9']"/>
	                    <xsl:text>"</xsl:text>
            </AdditionalField9>
            <NotificationPeriodConvention>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swaption/europeanExercise/expirationDate/adjustableDate/dateAdjustments/businessDayConvention"/>
	                    <xsl:text>"</xsl:text>
	                </NotificationPeriodConvention>
	                <NotificationPeriodCalendars>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swaption/europeanExercise/expirationDate/adjustableDate/dateAdjustments/businessCenters/businessCenter[1]"/>
	                    <xsl:for-each select="//swaption/europeanExercise/expirationDate/adjustableDate/dateAdjustments/businessCenters/businessCenter[position() > 1]">
	                        <xsl:text>;</xsl:text>
	                        <xsl:value-of select="."/>
	                    </xsl:for-each>
	                    <xsl:text>"</xsl:text>
	                </NotificationPeriodCalendars>                
                    <OptionExpirationDate>
                                <xsl:text>"</xsl:text>
                                <xsl:value-of select="//expirationDate/adjustableDate/unadjustedDate"/>
                                <xsl:text>"</xsl:text>
                    </OptionExpirationDate>
	                <OptionExpirationTime>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swaption/europeanExercise/expirationTime/hourMinuteTime"/>
	                    <xsl:text>"</xsl:text>
	                </OptionExpirationTime>
	                <OptionEarliestExerciseTime>
	                   <xsl:text>"</xsl:text>
                        <xsl:value-of select="//swaption/europeanExercise/earliestExerciseTime/hourMinuteTime"/>
                        <xsl:text>"</xsl:text>
	                </OptionEarliestExerciseTime>
	                <OptionExpirationLocation>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swaption/europeanExercise/earliestExerciseTime/businessCenter"/>
	                    <xsl:text>"</xsl:text>            
            </OptionExpirationLocation>
            <FixingDaysOffset>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swap/swapStream[@id='floatingLeg']/resetDates/fixingDates/periodMultiplier | //fra/fixingDateOffset/periodMultiplier | //capFloorStream[@id='floatingLeg']/resetDates/fixingDates/periodMultiplier"/>
	                    <xsl:value-of select="//swap/swapStream[@id='floatingLeg']/resetDates/fixingDates/period | //fra/fixingDateOffset/period | //capFloorStream[@id='floatingLeg']/resetDates/fixingDates/period"/>
	                    <xsl:text>"</xsl:text>            
            </FixingDaysOffset>
            <FixedCalculationFrequency>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swaption/swap/swapStream[@id='fixedLeg']/calculationPeriodDates/calculationPeriodFrequency/periodMultiplier"/>
	                    <xsl:value-of select="//swaption/swap/swapStream[@id='fixedLeg']/calculationPeriodDates/calculationPeriodFrequency/period"/>
	                    <xsl:text>"</xsl:text>            
	                </FixedCalculationFrequency>
	                <FloatingCalculationFrequency>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swaption/swap/swapStream[@id='floatingLeg']/calculationPeriodDates/calculationPeriodFrequency/periodMultiplier"/>
	                    <xsl:value-of select="//swaption/swap/swapStream[@id='floatingLeg']/calculationPeriodDates/calculationPeriodFrequency/period"/>
	                    <xsl:text>"</xsl:text>
	                </FloatingCalculationFrequency>
	                <FeeAmounts>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//self::node()[name()='swaption' or name()='capFloor']/node()[name()='premium' or (name()='additionalPayment' and paymentType='Premium')]/paymentAmount/amount"/>
	                    <xsl:text>"</xsl:text>
	                </FeeAmounts>
	                <FeeDates>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//self::node()[name()='swaption' or name()='capFloor']/node()[name()='premium' or (name()='additionalPayment' and paymentType='Premium')]/paymentDate/unadjustedDate"/>
	                    <xsl:text>"</xsl:text>            
            </FeeDates>
            <FloatingDayBasis2>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swapStream[@id='floatingLeg2']/calculationPeriodAmount/calculation/dayCountFraction"/>
	                    <xsl:text>"</xsl:text>
	                </FloatingDayBasis2>
	                <FixedConvention2>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swapStream[@id='fixedLeg2']/paymentDates/paymentDatesAdjustments/businessDayConvention"/>
	                    <xsl:text>"</xsl:text>
	                </FixedConvention2>
	                <FloatingConvention2>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swapStream[@id='floatingLeg2']/paymentDates/paymentDatesAdjustments/businessDayConvention"/>
	                    <xsl:text>"</xsl:text>
	                </FloatingConvention2>
	                <FRateIndex2>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swapStream[@id='floatingLeg2']/calculationPeriodAmount/calculation/floatingRateCalculation/floatingRateIndex"/>
	                    <xsl:text>"</xsl:text>
	                </FRateIndex2>
	                <FloatingResetFrequency2>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swapStream[@id='floatingLeg2']/resetDates/resetFrequency/periodMultiplier"/>
	                    <xsl:value-of select="//swapStream[@id='floatingLeg2']/resetDates/resetFrequency/period"/>
	                    <xsl:text>"</xsl:text>
	                </FloatingResetFrequency2>
	                <SpreadOverFloating2>
	                    <xsl:text>"</xsl:text>
	                    <xsl:choose>
	                        <xsl:when test="/SWML/swStructuredTradeDetails/swProductType[.='Single Currency Basis Swap']">
	                            <xsl:value-of select="//swapStream[@id='floatingLeg2']/calculationPeriodAmount/calculation/floatingRateCalculation/spreadSchedule/initialValue"/>
	                        </xsl:when>
	                        <xsl:when test="/SWML/swStructuredTradeDetails/swProductType[.='Cross Currency Basis Swap']">
	                            <xsl:value-of select="//swapStream[@id='floatingLeg2']/calculationPeriodAmount/calculation/floatingRateCalculation/spreadSchedule/initialValue"/>
	                        </xsl:when>
	                        <xsl:otherwise>
	                            <xsl:value-of select="//swapStream[@id='floatingLeg2']//spreadSchedule/initialValue"/>
	                        </xsl:otherwise>
	                    </xsl:choose>
	                    <xsl:text>"</xsl:text>
	                </SpreadOverFloating2>
	                <Currency2>
	                    <xsl:text>"</xsl:text>
	                    <xsl:choose><xsl:when test="/SWML/swStructuredTradeDetails/swProductType[.='Cross Currency Basis Swap']">
	                       <xsl:value-of select="//swapStream[@id='floatingLeg2']/calculationPeriodAmount/calculation/notionalSchedule/notionalStepSchedule/currency | //swapStream[@id='floatingLeg2']/calculationPeriodAmount/calculation/fxLinkedNotionalSchedule/varyingNotionalCurrency"/>
	                    </xsl:when></xsl:choose>
	                    <xsl:text>"</xsl:text>
            </Currency2>
	            <finalExchangeDate>
	            <xsl:choose>
                            <xsl:when test="/SWML/swStructuredTradeDetails/swProductType[.='Cross Currency Basis Swap']">
	    	    	                    <xsl:value-of select="//swapStream[@id='floatingLeg2']/calculationPeriodDates/terminationDate/unadjustedDate"/>
	    	    	        </xsl:when>
    	        </xsl:choose>
            </finalExchangeDate>
            <RateSource>
                        <xsl:value-of select="//swapStream[@id='floatingLeg2']/calculationPeriodAmount/calculation/fxLinkedNotionalSchedule/fxSpotRateSource/primaryRateSource/rateSource"/>
                    </RateSource>
            <SourcePage>
	                    <xsl:value-of select="//swapStream[@id='floatingLeg2']/calculationPeriodAmount/calculation/fxLinkedNotionalSchedule/fxSpotRateSource/primaryRateSource/rateSourcePage"/>
	                </SourcePage>
	    <FixingDaysOffset2>
	                    <xsl:text>"</xsl:text>
	                    <xsl:value-of select="//swapStream[@id='floatingLeg2']/resetDates/fixingDates/periodMultiplier"/>
	                    <xsl:value-of select="//swapStream[@id='floatingLeg2']/resetDates/fixingDates/period"/>
	                    <xsl:text>"</xsl:text>              
            </FixingDaysOffset2>   
            <InitialExchangeDirection1>
	    			<xsl:text>"</xsl:text>
	    			<xsl:choose>
                            <xsl:when test="//swProductType='Cross Currency Basis Swap'">
	    	                    <xsl:choose>
	    	                        <xsl:when test="//swapStream[@id='floatingLeg']/payerPartyReference[@href=//swPrivateData/partyReference/@href]">Pay</xsl:when>
	    	                        <xsl:when test="//swapStream[@id='floatingLeg']/receiverPartyReference[@href=//swPrivateData/partyReference/@href]">Receive</xsl:when>
	    	                    </xsl:choose>
	    	                </xsl:when>
	                </xsl:choose>
	                    	<xsl:text>"</xsl:text>
	    </InitialExchangeDirection1>
            <InitialExchangeNotional1>
	    	<xsl:text>"</xsl:text>
	    	<xsl:choose>
			<xsl:when test="//swapStream[1]/calculationPeriodAmount/calculation/fxLinkedNotionalSchedule">Variable</xsl:when>
	        	<xsl:otherwise><xsl:value-of select="//swapStream[1]/calculationPeriodAmount/calculation/notionalSchedule/notionalStepSchedule/initialValue"/></xsl:otherwise>
	        </xsl:choose>
	    	<xsl:text>"</xsl:text>
	    </InitialExchangeNotional1>
	    <InitialExchangeCurrency1>
	    	<xsl:text>"</xsl:text>
	    	<xsl:choose>
	    		<xsl:when test="//swapStream[1]/calculationPeriodAmount/calculation/fxLinkedNotionalSchedule"><xsl:value-of select="//swapStream[1]/calculationPeriodAmount/calculation/fxLinkedNotionalSchedule/varyingNotionalCurrency"/></xsl:when>
	    	        <xsl:otherwise><xsl:value-of select="//swapStream[1]/calculationPeriodAmount/calculation/notionalSchedule/notionalStepSchedule/currency"/></xsl:otherwise>                    
	    	</xsl:choose>
	    	<xsl:text>"</xsl:text>
	    </InitialExchangeCurrency1>
	    <InitialExchangeNotional2>
	    	<xsl:text>"</xsl:text>
	    	<xsl:choose>
                <xsl:when test="//swProductType='Cross Currency Basis Swap'">
		              <xsl:value-of select=" //swapStream[2]/calculationPeriodAmount/calculation/notionalSchedule/notionalStepSchedule/initialValue"/>
		        </xsl:when>
		    </xsl:choose>
	    	<xsl:text>"</xsl:text>
	    </InitialExchangeNotional2>
	    <InitialExchangeCurrency2>
	    	<xsl:text>"</xsl:text>
            <xsl:choose>
	    		<xsl:when test="//swProductType='Cross Currency Basis Swap'"><xsl:value-of select="//swapStream[1]/calculationPeriodAmount/calculation/fxLinkedNotionalSchedule/varyingNotionalCurrency"/>
                    <xsl:value-of select="//swapStream[@id='floatingLeg2']/calculationPeriodAmount/calculation/notionalSchedule/notionalStepSchedule/currency"/>
            </xsl:when>
            </xsl:choose>
	    	<xsl:text>"</xsl:text>
	    </InitialExchangeCurrency2>
	    <FinalExchangeDirection1>
	    	<xsl:text>"</xsl:text>
	    	<xsl:choose>
                <xsl:when test="//swProductType='Cross Currency Basis Swap'">
                    <xsl:choose>
        			<xsl:when test="//swapStream[@id='floatingLeg']/payerPartyReference[@href=//swPrivateData/partyReference/@href]">Receive</xsl:when>
        			<xsl:when test="//swapStream[@id='floatingLeg']/receiverPartyReference[@href=//swPrivateData/partyReference/@href]">Pay</xsl:when>
            		</xsl:choose>
                </xsl:when>
            </xsl:choose>
	    	<xsl:text>"</xsl:text>
	    </FinalExchangeDirection1>
	    <FinalExchangeNotional1>
	    	<xsl:text>"</xsl:text>
	    	<xsl:value-of select="//swapStream[@id='floatingLeg']/calculationPeriodAmount/calculation/notionalSchedule/notionalStepSchedule/initialValue"/>
	    	<xsl:text>"</xsl:text>
	    </FinalExchangeNotional1>
	    <FinalExchangeCurrency1>
	    	<xsl:text>"</xsl:text>
	    	<xsl:value-of select="//swapStream[@id='floatingLeg']/calculationPeriodAmount/calculation/notionalSchedule/notionalStepSchedule/currency"/>
	    	<xsl:text>"</xsl:text>
	    </FinalExchangeCurrency1>
	    <FinalExchangeCurrency2>
	    	<xsl:text>"</xsl:text>
	    	<xsl:choose>
	    		<xsl:when test="//swapStream[2]/calculationPeriodAmount/calculation/fxLinkedNotionalSchedule"><xsl:value-of select="//swapStream[2]/calculationPeriodAmount/calculation/fxLinkedNotionalSchedule/varyingNotionalCurrency"/></xsl:when>
	    		<xsl:otherwise><xsl:value-of select="//swapStream[2]/calculationPeriodAmount/calculation/notionalSchedule/notionalStepSchedule/currency"/></xsl:otherwise>
	    	</xsl:choose>
	    	<xsl:text>"</xsl:text>
	    </FinalExchangeCurrency2>
        </trade>
    </xsl:template>
</xsl:transform>
