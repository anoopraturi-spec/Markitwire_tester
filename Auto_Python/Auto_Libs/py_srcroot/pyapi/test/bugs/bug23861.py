"""API test script for MWDEV-15617"""

from pyapi.util import *
from pyapi.deal import CompleteDirectDeal
from pyapi.swxml import MockSession, RemoveNode, ImportFragmentAfter
from pyapi.mwxml.mwpremium import MakePremium

def ChangePremium(swdml, currency, centres):
    """ Change the premium on a swaption """
    swdml = RemoveNode(swdml, '//fpml:swaption/fpml:premium')
    premium = MakePremium(900, currency, '2008-12-19', centres, 'FOLLOWING', '#').toxml()
    return ImportFragmentAfter(swdml, '//fpml:swaption/fpml:sellerPartyReference', premium, namespace='fpml')

class TestMWDEV_15617(PyAPITestCase):

    community_id = 29
    users = {'sender': 'bankAdapi1',
             'receiver': 'bankBdapi1'}

    path = '{{sample_trades/valid/swdml/3.0/Swaption/MWDEV_15617.xml.swdml.xml}}'

    def Submit(self, currency, centres):
        """ Submit the generic swaption with the given ccy and holiday centres """
        changeFn = lambda swdml: ChangePremium(swdml, currency, centres)
        deal = CompleteDirectDeal(self.sender, self.receiver, self.path, override=changeFn, submitOnly=True)
        self.sender.DealWithdraw(deal['sender'])

    def testMandatoryCentresPresent(self):
        """ Submitting given currencies with just the mandatory holiday centres should succeed"""
        for ccy, centres in [ [ "AUD","AUSY" ], # Australian Dollar/Sydney
                              [ "CAD","CATO" ], # Canadian dollar/Toronto
                              [ "CHF","CHZU" ], # Swiss Franc/Zurich
                              [ "CZK","CZPR" ], # Czech Koruna/Prague
                              [ "DKK","DKCO" ], # Danish Krone/Copenhagen
                              [ "EUR","EUTA" ], # Euro/EUTA
                              [ "GBP","GBLO" ], # GB Pound/London
                              [ "HKD","HKHK" ], # HK Dollar/Hong Kong
                              [ "HUF","HUBU" ], # Hungarian Forint/Budapest
                              [ "IDR","IDJA" ], # Indonesian Rupiah/Jakarta
                              [ "KRW","KRSE" ], # South Korean Won/Seoul
                              [ "MXN","MXMC" ], # Mexican Peso/Mexico City
                              [ "NOK","NOOS" ], # Norwegian Krone/Oslo
                              [ "PLN","PLWA" ], # Polish Zloty/Warsaw
                              [ "SEK","SEST" ], # Swedish Krona/Stockholm
                              [ "SGD","SGSI" ], # Singapore Dollar/Singapore
                              [ "SKK","SKBR" ], # Slovakian Koruna/Bratislava
                              [ "THB","THBA" ], # Thai Baht/Bangkok
                              [ "ZAR","ZAJO" ], # South African Rand/Jo'burg
                              # Special case: Default holiday centres != mandatory holidays,
                              # Tokyo & London are default; Only Tokyo is mandatory
                              [ "JPY",["GBLO","JPTO"] ], # Default
                              [ "JPY","JPTO" ],      # Mandatory only
                              # Special case: Default holiday centres != mandatory holidays,
                              # New York & London are default; Only New York is mandatory
                              [ "USD",["GBLO","USNY"] ], # Default
                              [ "USD","USNY" ],      # Mandatory only
                              # Special case: More than one mandatory holiday centre
                              # Auckland & Wellington are mandatory
                              [ "NZD", ["NZAU","NZWE"] ] ]:
            self.Submit(ccy, centres)

    def testMandatoryCentresNotPresent(self):
        """ Submitting given currencies without the mandatory holiday centres should fail """
        for ccy, centres in [ [ "AUD","AUME" ], # Australian Dollar/Melbourne
                              [ "NZD","NZAU" ], # New Zealand Dollar/Auckland only
                              [ "NZD","NZWE" ], # New Zealand Dollar/Wellington only
                            ]:
            self.assertAPIError(self.Submit, (ccy, centres), swig_pyapi.SWERR_InvalidDeal)

    def testNoMandatoryCentres(self):
        """ Submitting with no mandatory holiday centres configured should succeed """
        for ccy, centres in [ [ "BRL","BRRJ" ], # Brazilian Real/Rio de Janeiro
                            # [ "ISK","NOOS" ], # Icelandic Krona/Oslo (HC in a different country)
                            ]:
            self.Submit(ccy, centres)

if __name__ == "__main__":
    PyAPITestProgram()
