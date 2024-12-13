import swig_pyapi
from pyapi.util import PyAPITestCase, PyAPITestProgram
from pyapi.deal import CompleteDirectDeal, CompleteNovationDeal
from pyapi.swxml import ImportFragmentUnder, GetPartyRoleHrefMap, GetValue

payment_xml = '''
  <payment>
    <payerPartyReference href="#{outgoing}"/>
    <receiverPartyReference href="#{incoming}"/>
    <paymentAmount>
      <currency>EUR</currency>
      <amount>500.00</amount>
    </paymentAmount>
    <paymentDate>
      <unadjustedDate>2009-02-06</unadjustedDate>
      <dateAdjustments>
        <businessDayConvention>MODFOLLOWING</businessDayConvention>
        <businessCenters>
          <businessCenter>GBLO</businessCenter>
        </businessCenters>
      </dateAdjustments>
    </paymentDate>
    <paymentType>Novation</paymentType>
  </payment>
'''

# MWDEV-17447 - Unified API ignores override to Novation Fee Date
class TestBug27639(PyAPITestCase):

    community_id = 31
    users = {'sender': 'bankAdapi1',
             'receiver': 'bankBdapi1',
             'incoming': 'bankCdapi1'}

    # Submit a novated trade with an over-ridden novation holiday centre and an over-ridden novation fee
    def testNovationFeeDateOverride(self):
        path = '{{sample_trades/valid/swdml/3.0/SingleCurrencyInterestRateSwap/bug27639.xml.swdml.xml}}'
        def override(swdml):
            href_map = GetPartyRoleHrefMap(swdml)
            return ImportFragmentUnder(swdml, 'novation',
                    payment_xml.format(outgoing=href_map['transferor'], incoming=href_map['transferee']),
                    namespace='swml')

        deal = CompleteDirectDeal(self.sender, self.receiver, path)
        novData = CompleteNovationDeal(self.sender, self.incoming, self.receiver, (deal['sender'], ''), override=override)
        conf = novData['confirmation']
        swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, conf['outgoing'])
        for xpath, expected in {
                '//swml:novation//swml:unadjustedDate': '2009-02-06',
                '//swml:novation//swml:businessCenter': 'GBLO',
                '//swml:novation//swml:payment//swml:amount': '500'}.items():
            self.assertEqual(expected, GetValue(swdml, xpath))

if __name__ == "__main__":
    PyAPITestProgram()
