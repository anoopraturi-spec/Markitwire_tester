"""API test script for Bug 27668"""

from pyapi.util import PyAPITestCase, PyAPITestProgram
from pyapi.deal import CompleteDirectDeal, CompleteNovationDeal
from pyapi.swxml import *

# MWDEV-19317 - Headline 8.2 - XCCY - Add support to novate Cross Currency products (XCCY Basis Swap and XIRS)
class TestBug31622(PyAPITestCase):

    community_id = 53
    users = {'sender'  : 'bankAdapi1',
             'receiver': 'bankBdapi1',
             'incoming': 'bankCdapi1'}

    # Submit and novate a Brazilian IRS
    def testNovateCCBS(self):
        deal = CompleteDirectDeal(self.sender, self.receiver, '{{sample_trades/valid/swdml/4.2/Cross_Currency_Basis_Swap/bug31622.xml.swdml.xml}}')
        nov_path = '{{sample_trades/valid/swdml/4.2/Cross_Currency_Basis_Swap/XCBS_USD_GBP_MTM.xml.swdml.xml}}'
        def addPayments(xml):
            for paymentDate, tp in [
                    ('2011-06-30', ''),
                    ('2011-06-29', ''),
                    ('2011-06-28', ' Notional Exchange'),
                    ('2011-06-29', ' Notional Exchange')]:
                fragment = """
      <payment>
        <payerPartyReference href="partyB"/>
        <receiverPartyReference href="partyA"/>
        <paymentAmount>
          <currency>USD</currency>
          <amount>100000</amount>
        </paymentAmount>
        <paymentDate>
          <unadjustedDate>{}</unadjustedDate>
          <dateAdjustments>
            <businessDayConvention>MODFOLLOWING</businessDayConvention>
            <businessCenters>
              <businessCenter>USNY</businessCenter>
            </businessCenters>
          </dateAdjustments>
        </paymentDate>
        <paymentType>Novation{}</paymentType>
      </payment>""".format(paymentDate, tp)
                xml = ImportFragmentUnder(xml, 'novation', fragment, 'swml')
            return xml
        CompleteNovationDeal(self.sender, self.incoming, self.receiver, (deal['sender'], nov_path),
            partial=True, override=addPayments)

if __name__ == "__main__":
    PyAPITestProgram()
