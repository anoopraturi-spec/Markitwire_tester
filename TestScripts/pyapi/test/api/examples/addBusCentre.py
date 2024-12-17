from swig_pyapi import *
from pyapi.util import *
from pyapi.swxml import *
from pyapi.deal import CompleteDirectDeal

class Test_AddBusCentre(PyAPITestCase):

    users = { 'sender'      : 'SWDWS042bankAdapi1',
              'receiver'    : 'SWDWS042bankBdapi1'}

    trade = r'{{M:\MarkitWire_QTP\TradeData\SWDML\BasisSwap\4.2\Valid\STORM_BS_THB_023.xml.swdml.xml}}'

    def testAddBusCentre(self):
        self.sender.defaultLE = 'DWS042BKLEA1'
        self.receiver.defaultLE = 'DWS042BKLEB1'
        deal = CompleteDirectDeal(self.sender, self.receiver, self.trade)[0]

        # Get SWDML
        swdml = self.sender.DealGetSWDML(swig_pyapi.SWML_RECOMMENDED, deal['sender'])
        # Output current Business Centers
        xpath = '//fpml:resetDates[@id=\'floatingLegResetDates\']/fpml:fixingDates/fpml:businessCenters'
        busCentrs = EvalXPath(swdml, xpath + '/fpml:businessCenter')
        for busCnt in busCentrs:
            print busCnt.text
        # Update Business Centres
        updBusCentre = '<businessCenter>TEST</businessCenter>'
        swdml = ImportFragmentUnder(swdml, xpath , updBusCentre, namespace='fpml')
        # Output current Business Centers
        busCentrs = EvalXPath(swdml, xpath + '/fpml:businessCenter')
        for busCnt in busCentrs:
            print busCnt.text
        
if __name__ == "__main__":
    main_test()
