""" A little script to readdress swdml files and submit them """

import glob
from pyapi.util import *
from pyapi.deal import CompleteDirectDeal
from pyapi.swxml import RemoveNode, ImportFragmentUnder, GetValue
from pyapi.mwxml.mwXMLObject import XMLObject

class Example_Login(PyAPITestCase):
    def test_Example_Login(self):
        APISession.api_is_initialised = False
        self.sender = APISession(iniFile=GetConfigFilePath('pyapi.ini'))
        self.sender.verbose = True
        self.sender.Connect(os.getenv('SW_UNIT_TEST_HOST'), 240, None)
        self.sender.Login('PC036bankAt11', 'PC036bankAt11')

        APISession.api_is_initialised = False
        self.receiver = APISession(iniFile=GetConfigFilePath('pyapi.ini'))
        self.receiver.verbose = True
        self.receiver.Connect(os.getenv('SW_UNIT_TEST_HOST'), 240, None)
        self.receiver.Login('PC036bankBt11', 'PC036bankBt11')
        
            
if __name__ == '__main__':
    main_test()
