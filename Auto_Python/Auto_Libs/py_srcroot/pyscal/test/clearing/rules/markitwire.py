
from pyscal.test.clearing.product import *
from pyscal.test.clearing.check import *

## class to evaluate arbitrary mark pascal code
class CheckRules(SetAndCheckEntity):

    rulebase = 'MarkitWire Clearing'
    chbic = 'LCH'
    clearingHouseData.update({
        'Intended Clearing House': chbic,
        'Client Clearing Deal': True,
        'Auto Send For Clearing': True
    })

    ## The following rules are tested elsewhere
    ## rule: Main Parties Set Up For Clearing
    ## rule: Main Parties Can Trade With Clearing House

    def testBookingState(self):
        """Test that only trades with a contract state of New-Match or client
        clearing trades are eligible for clearing"""

        self.cbMap = ''
        ## override server functions
        fw = pyscal.factoryplus.FactoriesWrapper()
        c = fw.serverFunctionCache
        ## where did I get these from...
        ## pysrcroot/pyscal/static/server_functions.py
        c[defArgs('GetAllowedClearingHouses', 3)] = 'LCH;LCH'
        c[defArgs('GetAllowedClearingHouses', 4)] = 'LCH;LCH'

        irs = IRS(factories=fw.factories)

        ## valid trade states for clearing
        for cs in ['New','New-Match']:
            self.attrTest(irs, 'Contract State', cs, self.assertTrue,
                          extraParams={'Private Booking State': 'Released'})

        ## invalid trade states for clearing
        for cs in ['Cancelled',
                   'Exit',
                   'Clearing',
                   'Publishing',
                   'PrimeBrokered',
                   'Novated']:
            self.attrTest(irs, 'Contract State', cs, self.assertFalse,
                          extraParams={'Private Booking State': 'Released'})

        ## additional tests
        for attr,state,extraParams in [('Private Booking State','Cleared',{}),
                                       ('Contract State','Allocated',{'Allocated':True}),
                                       ('Excl from Clearing',True,{})]:
            self.attrTest(irs, 'Contract State', cs, self.assertFalse,
                          extraParams=extraParams)

        cdi = CDSIndex(factories=fw.factories)
        ## TODO: test credit/vcon
        #Not Single Sided Unless Credit Or VCON  IsCreditProduct() or
        #                                        {VCON Trade Or Clearing House} or
        #                                        (not {Single Sided} and not {Manual Confirm})


if __name__ == "__main__":
    PyscalTestProgram()

