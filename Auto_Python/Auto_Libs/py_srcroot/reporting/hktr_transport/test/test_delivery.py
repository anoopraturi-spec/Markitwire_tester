import sys
import os
import os.path
import shutil
import unittest
import ConfigParser
import cx_Oracle
import time

TEST_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(TEST_DIR)

settings_path = os.path.join(BASE_DIR, 'delivery.ini')
settings = ConfigParser.SafeConfigParser()
settings.read(settings_path)

TEST_FILE = """<?xml version="1.0" encoding="UTF-8"?>
<trdoc:tradeEventRequestDocument xmlns:trdoc="http://www.hkicl.com.hk/tr-doc" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
    xsi:schemaLocation="http://www.hkicl.com.hk/tr-doc ../extended/hkicl-tr-trade-event-doc.xsd">
    <trdoc:requestDocumentHeader>
        <trdoc:version>5.2</trdoc:version>
        <trdoc:fileReference>NTD_BSS_1370334200864</trdoc:fileReference>
        <trdoc:submittingParty partyIdScheme="http://www.hkicl.com.hk/scheme/hktr/tr-entity-id">TRADEPARTY01</trdoc:submittingParty>
        <trdoc:reportingParty partyIdScheme="http://www.hkicl.com.hk/scheme/hktr/tr-entity-id">TRADEPARTY01</trdoc:reportingParty>
        <trdoc:numItems>1</trdoc:numItems>
        <trdoc:purpose>Reporting</trdoc:purpose>
    </trdoc:requestDocumentHeader>
    <trdoc:requestDocumentDetails>

<tr:eventActivityReport xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:fpml="http://www.fpml.org/FpML-5/recordkeeping" xmlns:tr="http://www.hkicl.com.hk/tr" xmlns:tr-cp="http://www.hkicl.com.hk/tr-cp" xmlns:tr-ext="http://www.hkicl.com.hk/tr-ext" xmlns:ns6="http://www.w3.org/2000/09/xmldsig#" xmlns="http://www.fpml.org/FpML-5/reporting" fpmlVersion="5-2" xsi:schemaLocation="http://www.hkicl.com.hk/tr sdr/schema/hkma/ext/hkicl-tr-main.xsd">
  <header>
    <messageId messageIdScheme="http://www.markitserv.com/msg_id">ABCDEF</messageId>
    <sentBy messageAddressScheme="http://www.dtcc.com/coding-scheme/party-id">0000452A</sentBy>
    <sendTo>DTCC</sendTo>
    <creationTimestamp>2013-11-01T10:55:21Z</creationTimestamp>
  </header>
  <onBehalfOf>
    <partyReference href="partyA"/>
  </onBehalfOf>
  <originatingEvent>Trade</originatingEvent>
  <tr:newTrade>
    <trade>
      <tradeHeader>
        <partyTradeIdentifier>
          <partyReference href="partyA"/>
        </partyTradeIdentifier>
        <partyTradeInformation xsi:type="tr:PartyTradeInformation">
          <partyReference href="partyA"/>
          <tr:industrialSector>Corporate</tr:industrialSector>
        </partyTradeInformation>
        <partyTradeInformation xsi:type="tr:PartyTradeInformation">
          <partyReference href="partyB"/>
          <tr:industrialSector>Corporate</tr:industrialSector>
        </partyTradeInformation>
        <tradeDate>2013-11-01</tradeDate>
      </tradeHeader>
      <swap>
        <productType productTypeScheme="http://www.fpml.org/coding-scheme/product-type-simple">InterestRateSwap</productType>
        <productId productIdScheme="http://www.dtcc.com/coding-scheme/external/GTR-Product-Id">InterestRate:IRSwap:FixedFloat</productId>
        <assetClass/>
        <swapStream id="floatingLeg">
          <payerPartyReference href="partyB"/>
          <receiverPartyReference href="partyA"/>
          <calculationPeriodDates id="floatingLegCalcPeriodDates">
            <effectiveDate>
              <unadjustedDate>2013-11-05</unadjustedDate>
              <dateAdjustments>
                <businessDayConvention>NONE</businessDayConvention>
              </dateAdjustments>
            </effectiveDate>
            <terminationDate>
              <unadjustedDate>2014-11-05</unadjustedDate>
              <dateAdjustments>
                <businessDayConvention>MODFOLLOWING</businessDayConvention>
                <businessCenters>
                  <businessCenter businessCenterScheme="http://www.fpml.org/coding-scheme/business-center">GBLO</businessCenter>
                  <businessCenter businessCenterScheme="http://www.fpml.org/coding-scheme/business-center">USNY</businessCenter>
                </businessCenters>
              </dateAdjustments>
            </terminationDate>
            <calculationPeriodDatesAdjustments>
              <businessDayConvention>MODFOLLOWING</businessDayConvention>
              <businessCenters>
                <businessCenter businessCenterScheme="http://www.fpml.org/coding-scheme/business-center">GBLO</businessCenter>
                <businessCenter businessCenterScheme="http://www.fpml.org/coding-scheme/business-center">USNY</businessCenter>
              </businessCenters>
            </calculationPeriodDatesAdjustments>
            <calculationPeriodFrequency>
              <periodMultiplier>3</periodMultiplier>
              <period>M</period>
              <rollConvention>5</rollConvention>
            </calculationPeriodFrequency>
          </calculationPeriodDates>
          <paymentDates id="floatingLegPaymentDates">
            <calculationPeriodDatesReference href="floatingLegCalcPeriodDates"/>
            <paymentFrequency>
              <periodMultiplier>3</periodMultiplier>
              <period>M</period>
            </paymentFrequency>
            <payRelativeTo>CalculationPeriodEndDate</payRelativeTo>
            <paymentDatesAdjustments>
              <businessDayConvention>MODFOLLOWING</businessDayConvention>
              <businessCenters>
                <businessCenter businessCenterScheme="http://www.fpml.org/coding-scheme/business-center">GBLO</businessCenter>
                <businessCenter businessCenterScheme="http://www.fpml.org/coding-scheme/business-center">USNY</businessCenter>
              </businessCenters>
            </paymentDatesAdjustments>
          </paymentDates>
          <resetDates id="floatingLegResetDates">
            <calculationPeriodDatesReference href="floatingLegCalcPeriodDates"/>
            <resetRelativeTo>CalculationPeriodStartDate</resetRelativeTo>
            <fixingDates>
              <periodMultiplier>-2</periodMultiplier>
              <period>D</period>
              <dayType>Business</dayType>
              <businessDayConvention>NONE</businessDayConvention>
              <businessCenters>
                <businessCenter businessCenterScheme="http://www.fpml.org/coding-scheme/business-center">GBLO</businessCenter>
              </businessCenters>
              <dateRelativeTo href="floatingLegResetDates"/>
            </fixingDates>
            <resetFrequency>
              <periodMultiplier>3</periodMultiplier>
              <period>M</period>
            </resetFrequency>
            <resetDatesAdjustments>
              <businessDayConvention>MODFOLLOWING</businessDayConvention>
              <businessCenters>
                <businessCenter businessCenterScheme="http://www.fpml.org/coding-scheme/business-center">GBLO</businessCenter>
                <businessCenter businessCenterScheme="http://www.fpml.org/coding-scheme/business-center">USNY</businessCenter>
              </businessCenters>
            </resetDatesAdjustments>
          </resetDates>
          <calculationPeriodAmount>
            <calculation>
              <notionalSchedule>
                <notionalStepSchedule>
                  <initialValue>1000000</initialValue>
                  <currency>USD</currency>
                </notionalStepSchedule>
              </notionalSchedule>
              <floatingRateCalculation>
                <floatingRateIndex floatingRateIndexScheme="http://www.fpml.org/coding-scheme/floating-rate-index">USD-LIBOR-BBA</floatingRateIndex>
                <indexTenor>
                  <periodMultiplier>3</periodMultiplier>
                  <period>M</period>
                </indexTenor>
              </floatingRateCalculation>
              <dayCountFraction dayCountFractionScheme="http://www.fpml.org/coding-scheme/day-count-fraction">ACT/360</dayCountFraction>
            </calculation>
          </calculationPeriodAmount>
        </swapStream>
        <swapStream id="fixedLeg">
          <payerPartyReference href="partyA"/>
          <receiverPartyReference href="partyB"/>
          <calculationPeriodDates id="fixedLegCalcPeriodDates">
            <effectiveDate>
              <unadjustedDate>2013-11-05</unadjustedDate>
              <dateAdjustments>
                <businessDayConvention>NONE</businessDayConvention>
              </dateAdjustments>
            </effectiveDate>
            <terminationDate>
              <unadjustedDate>2014-11-05</unadjustedDate>
              <dateAdjustments>
                <businessDayConvention>MODFOLLOWING</businessDayConvention>
                <businessCenters>
                  <businessCenter businessCenterScheme="http://www.fpml.org/coding-scheme/business-center">GBLO</businessCenter>
                  <businessCenter businessCenterScheme="http://www.fpml.org/coding-scheme/business-center">USNY</businessCenter>
                </businessCenters>
              </dateAdjustments>
            </terminationDate>
            <calculationPeriodDatesAdjustments>
              <businessDayConvention>MODFOLLOWING</businessDayConvention>
              <businessCenters>
                <businessCenter businessCenterScheme="http://www.fpml.org/coding-scheme/business-center">GBLO</businessCenter>
                <businessCenter businessCenterScheme="http://www.fpml.org/coding-scheme/business-center">USNY</businessCenter>
              </businessCenters>
            </calculationPeriodDatesAdjustments>
            <calculationPeriodFrequency>
              <periodMultiplier>1</periodMultiplier>
              <period>Y</period>
              <rollConvention>5</rollConvention>
            </calculationPeriodFrequency>
          </calculationPeriodDates>
          <paymentDates id="fixedLegPaymentDates">
            <calculationPeriodDatesReference href="fixedLegCalcPeriodDates"/>
            <paymentFrequency>
              <periodMultiplier>1</periodMultiplier>
              <period>Y</period>
            </paymentFrequency>
            <payRelativeTo>CalculationPeriodEndDate</payRelativeTo>
            <paymentDatesAdjustments>
              <businessDayConvention>MODFOLLOWING</businessDayConvention>
              <businessCenters>
                <businessCenter businessCenterScheme="http://www.fpml.org/coding-scheme/business-center">GBLO</businessCenter>
                <businessCenter businessCenterScheme="http://www.fpml.org/coding-scheme/business-center">USNY</businessCenter>
              </businessCenters>
            </paymentDatesAdjustments>
          </paymentDates>
          <calculationPeriodAmount>
            <calculation>
              <notionalSchedule>
                <notionalStepSchedule>
                  <initialValue>1000000</initialValue>
                  <currency>USD</currency>
                </notionalStepSchedule>
              </notionalSchedule>
              <fixedRateSchedule>
                <initialValue>0.05</initialValue>
              </fixedRateSchedule>
              <dayCountFraction dayCountFractionScheme="http://www.fpml.org/coding-scheme/day-count-fraction">ACT/360</dayCountFraction>
            </calculation>
          </calculationPeriodAmount>
        </swapStream>
      </swap>
      <documentation>
        <masterAgreement>
          <masterAgreementType masterAgreementTypeScheme="http://www.fpml.org/coding-scheme/master-agreement-type">ISDA</masterAgreementType>
        </masterAgreement>
        <contractualDefinitions contractualDefinitionsScheme="http://www.fpml.org/coding-scheme/contractual-definitions">ISDA2006</contractualDefinitions>
      </documentation>
    </trade>
    <tr:tradeParty1 href="partyA"/>
    <tr:tradeParty2 href="partyB"/>
    <tr:utiIndicator>true</tr:utiIndicator>
    <tr:bilateralComments/>
    <tr:partyEventInformation>
      <partyReference href="partyA"/>
      <tr:eventId eventIdScheme="http://www.hkicl.com.hk/scheme/hktr/agent-event-ref">
          FOOBARBAZ
          </tr:eventId>
      <tr:confirmed>true</tr:confirmed>
      <tr:remarks/>
    </tr:partyEventInformation>
  </tr:newTrade>
  <party id="MarkitSERV">
    <partyId partyIdScheme="http://www.dtcc.com/coding-scheme/party-id">0000452A</partyId>
  </party>
  <party id="partyA">
    <partyId partyIdScheme="http://www.markitwire.com/spec/2012/coding-scheme/legal-entity-name">LEI_FOR_ONBBKLEA1_ISSUER_FOR_ONBBKLEA1</partyId>
  </party>
  <party id="partyB">
    <partyId partyIdScheme="http://www.markitwire.com/spec/2012/coding-scheme/legal-entity-name">LEI_FOR_ONBBKLEB1_ISSUER_FOR_ONBBKLEB1</partyId>
  </party>
  <tr:reportingFor>
    <tr:tradePartyReference href="partyA"/>
    <tr:reportingPartyReference href="MarkitSERV"/>
  </tr:reportingFor>
</tr:eventActivityReport>


    </trdoc:requestDocumentDetails>
    </trdoc:tradeEventRequestDocument>"""


class TestDelivery(unittest.TestCase):

    conn = cx_Oracle.connect(settings.get('Database', 'Database'))

    reports = [
        ({'Id': 1, 'MsgId': 'ABCDEF', 'Payload': TEST_FILE},
         {'Status': 'Sent'})
    ]

    def setUp(self):
        cursor = self.conn.cursor()
        cursor.execute('DELETE FROM hkmadeliverytest_state')
        self.conn.commit()

    def _insert(self, report):
        cursor = self.conn.cursor()
        sql = '''
                INSERT INTO hkmadeliverytest_state
                   (file_id, report_msg_id, payload, status)
                VALUES
                   (:Id, :MsgId, :Payload, 'Ready')
            '''
        cursor.execute(sql, report)
        self.conn.commit()

    def _wait_for_done(self):
        sql = "SELECT count(*) FROM hkmadeliverytest_state WHERE Status = 'Ready'"
        cursor = self.conn.cursor()
        while True:
            time.sleep(1)
            rows = cursor.execute(sql)
            self.conn.commit()
            for row in rows:
                if row[0] == 0:
                    return

    def _exists(self, dirpath, filename):
        return os.path.exists(os.path.join(dirpath, filename))

    def _test_db(self, report, expected):
        sql = "SELECT file_id, status, error FROM hkmadeliverytest_state"
        cursor = self.conn.cursor()
        rows = list(cursor.execute(sql))
        self.conn.commit()

        found = False
        for dbid, status, error_detail in rows:
            if dbid == report['Id']:
                found = True
                self.assertEqual(status, expected['Status'])
                self.assertEqual(error_detail, expected.get('ErrorDetail'))
        self.assertTrue(found, report['Id'])

    def test_delivery(self):
        for report, expected in self.reports:
            self._insert(report)
        self._wait_for_done()
        for report, expected in self.reports:
            self._test_db(report, expected)


if __name__ == '__main__':
    unittest.main()
