
from pyscal.test.clearing.product import *
from pyscal.test.clearing.check import *

## class to evaluate arbitrary mark pascal code
class CheckFlow(SetAndCheckEntity):

    rulebase = 'Clearing House LCH'
    chbic = 'LCH'
    clearingHouseData.update({
        'Intended Clearing House': chbic,
        'Client Clearing Deal': True,
        'Auto Send For Clearing': True
    })

    def testButton(self):
        """Test if the button is correctly enabled/disabled"""

        ## create a product
        #irs = IRS(**{'Clearing House Rules': self.rulebase})
        irs = IRS()

        for draft in [True, False]:

            ## TODO: set this entity as draft - not possible?? requires an APPID
            ## fake a draft and assign an APPID, but then you'd have to hijack
            ## checking the rules to prevent a failure for a non-existant entity

            ## TODO: test button enabled - determine if clickable
            ## test button clickable for draft deal
            page,button = ('Clearing','Check')
            view = irs.entityType.FindViewDef('LFDT')
            page = view.FindPage(page)
            button = page.FindControl(button)
            assertType = self.assertTrue if draft else self.assertFalse
            #assertType(control.IsReadOnly(),
            #           msg='Button should be clickable only for draft')

    def testClearingLogic(self):
        """Test the result of the running clearing logic"""

        ## create a product
        irs = IRS()

        ## currently doing this runs a lot of code
        ## TODO: test each function here so we can identify where the
        ##       code breaks
        irs.checkClearingButtonAction()
        #self.assertEqual('Yes', irs['Clearing Check Clearer'],
        #                 msg='Clearing Check Clearer Msg')

    def testSetClearingCheckParties(self):
        #SetClearingCheckParties

        irs = IRS(factories=fw.factories)

        ## here the 'MarkitWire PartiesEligibility' clearing rules get run:
        ## setClearingCheckParties() -> Check_LELE_Eligibility() -> CheckRules()
        ## because this is a server function we have to do some
        ## jiggery pokery and call the version we have in the entity
        self.entity = irs
        self.rulebase = 'MarkitWire PartiesEligibility'

        ## override server functions
        c = fw.serverFunctionCache
        def checkRules():
            result = self.entity.checkClearingRules(self.rulebase)
            ## the CheckRules python wrapper returns a tuple templates
            ## expect a list of error messages
            return result[1].replace('\n',';')
        ## where did I get these from...
        ## pysrcroot/pyscal/static/server_functions.py
        c[defArgs('CheckRules', 2)] = checkRules()
        c[defArgs('GetAllowedClearingHouses', 3)] = ';LCH'
        c[defArgs('GetAllowedClearingHouses', 4)] = ';LCH'
        c[defArgs('CanTrade', 2)] = 'false'

        ## test top branch of function
        for contractState in ['PrimeBrokered', 'New']:

            ## set up parties and trade state
            attrs = {'Contract State': contractState,
                     'Clearing Client Adds CB Data': True,
                     'Different Client Facing LE': False,
                     'Party D': 'BIC1',
                     'Party E': 'BIC6'}
            irs.setAttributes(attrs)

            ## run the function logic
            irs.SetClearingCheckParties()

            ## TODO: only the value Yes is tested, maybe No should be tested too??
            ## we set this in templates so assert its still true
            if contractState == 'PrimeBrokered':
                self.assertEqual(irs['Clearing Check Parties'], 'Not Applicable')
            ## require (ie, set these in factory):
            ##  Party D and Party E can trade with CH
            ##  CH is valid for Party A and Party B
            self.assertEqual(irs['Clearing Check LEs A'], 'Yes')
            self.assertEqual(irs['Clearing Check LEs B'], 'Yes')

    def testCCPValidationOverride(self):
        """Try to submit an invalid product or template"""

        valid = {
            IRS: [('USD',)],
            OIS: [('USD',)],
            FRA: [('USD',)],
            BasisSwap: [('USD',)],
        }
        invalid = {
            CCBS: [('EUR', 'USD', '1y')],
            CDSIndex: [('CDX.NA.IG.13','13','1','21 Sep 2009',
                        '1','20 Dec 2019','USD','CDX')],
            CDSMatrix: [('VODAFONE GROUP PUBLIC LIMITED COMPANY',
                         'England and Wales',
                         'Europe','EUR',
                         'Standard European Corporate',
                         '5y','ISIN','XS0169888558')]
        }

        ## if CCP Validation Override is set to true, the eligible
        ## product check should fail
        ccpValidationOverride = {'CCP Validation Override': True}
        for product in valid:
            self.checkProduct(product, valid[product],
                              self.assertTrue,
                              extraParams=ccpValidationOverride)
        for product in invalid:
            self.checkProduct(product, invalid[product],
                              self.assertFalse,
                              extraParams=ccpValidationOverride)

        ## invalid currency but we override it
        invalid = {
            IRS: [("KRW",), ("TWD",)],
            OIS: [("KRW",), ("TWD",)],
            FRA: [("KRW",), ("TWD",)],
            BasisSwap: [("KRW",), ("TWD",)],
        }
        for product in invalid:
            self.checkProduct(product, invalid[product],
                              self.assertTrue,
                              extraParams={'CCP Validation Override': True})
            self.checkProduct(product, invalid[product],
                              self.assertFalse,
                              extraParams={'CCP Validation Override': False})

    def testCCPValidationOverrideSEF(self):
        """Test that CCP Rules are circumvented for Auto Action or Anonymous Trades in SEF"""

        irs = IRS()
        for auto_action, anonymous_trade, expected in [(True,True,True),
                                                      (True,False,True),
                                                      (False,True,True),
                                                      (False,False,False)]:
            irs["User Auto Actions"] = auto_action
            irs["Anonymous Trade"] = anonymous_trade
            #Commenting out as the entity doesnt appear to support the fns object anymore.
            """result = irs.fns.CCPValidationOverride()
            self.assertEqual(result, expected,
                             msg="Override is not doing the correct thing")"""


    def testSetClearingCheckClearer(self):
        ## this is the top level function
        ## it is set in 2 ways:
        ##      Check Eligibility button
        ##      Clearing Flag Updater attr changes
        #SetClearingCheckClearer
        pass

    def testClearingHouseRules(self):
        #ClearingHouseRules
        pass

    def testSetClearingCheckCpty(self):
        #SetClearingCheckCpty
        pass

    def testCheck_LELE_Eligibility(self):
        #Check_LELE_Eligibility
        pass

    def testSetClearingEligibility(self):
        #SetClearingEligibility
        pass

    def testSetAllocClearingCheck(self):
        #SetAllocClearingCheck
        pass

    def testSetClearingCheckOpen(self):
        #SetClearingCheckOpen
        pass

    def testDoClearingOpenCheck(self):
        #DoClearingOpenCheck
        pass

    def testSetClearingCheckSystem(self):
        #SetClearingCheckSystem
        pass

    def testSetClearingCheckPrivate(self):
        #SetClearingCheckPrivate
        pass

    def testSetClearingCheckCpty(self):
        #SetClearingCheckCpty
        pass

    def testSetClearingCheckPriv(self):
        #SetClearingCheckPrivA/B/D/E
        pass

if __name__ == "__main__":
    PyscalTestProgram()

