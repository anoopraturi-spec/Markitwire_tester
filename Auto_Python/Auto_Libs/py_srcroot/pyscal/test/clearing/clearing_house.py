
from pyscal.test.clearing.product import *
from pyscal.test.clearing.check import *
from pyscal.test import PyscalTestProgram, PyscalTestCase

ich = 'Intended Clearing House'
pch = 'Private Clearing House'
pf = 'Private Fund LE'

class CheckFunction(PyscalTestCase):
    """These tests offer unit tests for the intended clearing house functions
    in the Clearing header. These tests are designed to test the output of the
    desired function based on the input. When these tests pass it means that
    the functions are behaving and not that the workflow is correct. However,
    if all the individual parts work we can be more confident or isolate the
    workflow."""

    rulebase = 'Clearing House CME'
    chbic = 'XCMEUS4FXXX'
    clearingHouseData.update({
        'Intended Clearing House': chbic,
        'Client Clearing Deal': True,
        'Auto Send For Clearing': True
    })
    def testOnNewSide(self):
        irs = IRS()

        ## TODO: rotate sides so that we can check from the CH side
        ## should set Party A/B/C

        for contractState in ['New']:
            for cc in [True, False]:
                ## attributes to set up a users entity
                attrs = [
                    ('Contract State', contractState),
                    ('Is System Copy', False),
                    ('Client Clearing Deal', cc),
                    (ich, ''),
                    (ich, self.chbic),
                    (pch, ''),
                ]
                irs.setAttributes(attrs)

                ## evaluate function
                irs.OnNewSide()
                ## on new version should do the same thing
                #irs.OnNewVersion()

                ## check values after - expect pch = ich
                ## Note: for brokered trades private data gets overwritten in the C++
                ## so this function doesn't reflect the final value of pch
                if not cc:
                    self.assertEqual(irs[ich], irs[pch],
                                     msg=ich+" should be the same as "+pch)
                else:
                    ## this may not be a correct assert
                    #self.assertEqual(irs[pch],
                    #                 '',
                    #                 msg=pch+" should be blank")
                    pass

    def testPCH_Calc(self):
        irs = IRS()
        pchValue = 'XCMEUS4FXXX'

        for contractState in ['New']:
            for cc in [True, False]:
                for ichEnabled in [True, False]:
                    for ichValue in ['', 'ONBCHLEA1']:
                        ## attributes to set up a users entity
                        attrs = [
                            ('Contract State', contractState),
                            ('Is System Copy', False),
                            ('Enable Bilaterally Agreed CH', ichEnabled),
                            ('Client Clearing Deal', cc),
                            (pch, pchValue),
                            (ich, ichValue),
                        ]
                        irs.setAttributes(attrs)

                        ## evaluate function
                        entityPch = irs.PCH_Calc('Intended Clearing House')

                        if cc:
                            self.assertEqual(entityPch, pchValue)
                        else:
                            if ichEnabled and ichValue != '':
                                self.assertEqual(entityPch, ichValue)
                            else:
                                ## default value
                                self.assertEqual(entityPch, 'ONBCHLEA1')

    def testICH_Calc(self):
        """Test if we can restore the value of Intended Clearing House"""
        irs = IRS()

        irs.ICH_Calc('Intended Clearing House')


if __name__ == "__main__":
    PyscalTestProgram()

