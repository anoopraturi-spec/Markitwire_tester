"""API test script for seeding required trades for testing Tracker search functionality """

from swig_pyapi import *
from pyapi.util import *
from pyapi.swxml import *
from pyapi.mwxml.mwSinkUpdate import *
from pyapi.mwxml.mwExercise import GetPhysicalExerciseXml, GetCashExerciseXml
from pyapi.deal import CompleteDirectDeal
from copy import deepcopy
import time

class TestTrackerTradeSeeding(PyAPITestCase):

    users = { 'sender'      : 'TST069bankAdapi1',
              'receiver'    : 'TST069enduserAeut1'}

    allocate = {'/sample_trades/o_USD_VANILLA_REC.xml.swdml.xml'}
    
    def dealOutput(self, user, deal, comment):
        """ Output deal details to srceen or file """
        print user,deal['dealId'],comment

    def testAllocated(self):
        """ Workflow which covers
            ContractState=Allocated 
            ContractState=New-Allocation
            BookingState=Released
        """
        for cur_file in self.allocate:
            self.sender.verbose = True
            self.receiver.verbose = True
            fname = PyAPITestCase.srcFilePath(cur_file)
            kwArgs = {'allocations':[{} for i in xrange(2)]}
            deal = CompleteDirectDeal(self.sender, self.receiver, '{{'+fname+'}}', **kwArgs)[0]
            for cs in ('New', 'Allocated'):
                self.dealOutput(self.sender.userName, deal, 'Contract State|' + cs + ';Booking State|is|Released')
            self.assertEqual(self.sender.waitFor({'dealId': deal['dealId'], 'majorVer': 2, 'newStateStr': 'Released'})['contractState'], 'Allocated')
            child = self.sender.waitFor({'newStateStr': 'Released', 'swAllocatedParentTradeId': deal['dealId']})
            self.dealOutput(self.sender.userName, child, 'Contract State|New-Allocation;Booking State|is|Released')
            self.assertEqual(child['contractState'], 'New-Allocation')
            #FIXME: Would be nice to test Block Novation and Block Amend here but they dont work so cant.

if __name__ == "__main__":
    main_test()
