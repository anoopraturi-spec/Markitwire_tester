
from pyscal.test.clearing.product import *
from pyscal.test.clearing.check import *
from pyapi.swxml import Parse, Print, GetNodes, GetValues
from pyscal.test import PyscalTestProgram

defaultCB = 'BIC1'
fund = 'AAA12345'

## class to evaluate arbitrary mark pascal code
class TestXml(SetAndCheckEntity):
    ## TODO: add pyscal hook for DealGetXML()
    """Test the generation of the swml and clearing xml. This will
    test that the correct parties exist in the xml"""

    rulebase = 'MarkitWire Clearing'
    chbic = 'LCH'
    clearingHouseData.update({
        'Intended Clearing House': chbic,
        'Client Clearing Deal': True,
        'Auto Send For Clearing': True
    })

    ## TODO: get pyscal to dump cxml and not assert
    def _DISABLE_testClearingXml(self):
        """Set up some entities and dump the cxml and compare
        the resulting parties based on membership and fund
        information"""
        irs = IRS(**{'Contract State': 'Clearing',
                     'Private Clearing Trade ID': 1})

        ## side 1 Member -> Non-Member
        side1Attrs = {
        }
        side2Attrs = {
            'Clearing Broker': defaultCB
        }

        for attrs in [side1Attrs, side2Attrs]:
            irs.setAttributes(attrs)

            xml = Parse(irs.generateSwml(swmlVersion='4.2', cxml=True))
            ## collect the parties in the trade
            parties = []
            for party in GetValues(xml, '//swExecutingBroker/partyId'):
                self.assertNotNone(party)
                parties.append(party)
            self.assertNotEqual(parties[0], parties[1])

            for party in GetValues(xml, '//swClient/partyId'):
                self.assertNotNone(party)
                parties.append(party)
            self.assertNotEqual(parties[0], parties[1])


if __name__ == "__main__":
    PyscalTestProgram()

