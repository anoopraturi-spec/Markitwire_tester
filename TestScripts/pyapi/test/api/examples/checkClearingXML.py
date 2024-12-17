# Some example ClearingXML Checks

from pyapi.util import *
from pyapi.swxml import SetValue, EvalXPath, GetValue, Parse, Print
from lxml import objectify

class Examples_checkClearingXML(PyAPITestCase):
    clearingXml = 'C:\\MSTestConfig\\brokerclearing.xml'

    def testExamples_checkClearingXML(self):
        """
        """
        print '\ntestExamples_checkClearingXML'
        cXML = open(self.clearingXml).read()
        #print cXML

        clearingXML = objectify.fromstring(cXML)
        self.assertEqual('CLR001BKLEC3', clearingXML.swPartyClearingBroker.swClearingBroker.partyId)

        xpath = "//swPartyClearingBroker[1]/swClearingBroker/partyId"
        print clearingXML.swPartyClearingBroker[0].swClearingBroker.partyId
        print clearingXML.swPartyClearingBroker[1].swClearingBroker.partyId
        


        #print GetValue(cXML, '//fpml:documentation/fpml:contractualDefinitions')
        #print GetValue(cXML, '//fpml:ClearingXML/fpml:swPartyClearingBroker/fpml:swClearingBroker/fpml:partyId')
        #print GetValue(cXML, '//ClearingXML/swPartyClearingBroker/swClearingBroker/partyId')
        #print GetValue(cXML, '//fpml:swClearingBroker/fpml:partyId')
        
        #swml = session.DealSinkGetSWML(swig_pyapi.SWML_RECOMMENDED, dealId, -1, -1)
        #self.assertEqual(GetValue(swml, '//swml:swTradeHeader/swml:swClearingBroker/fpml:partyId'), expectedCB)

if __name__ == "__main__":
    main_test()
