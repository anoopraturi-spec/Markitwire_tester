
from pyscal.test.clearing.product import *
from pyscal.test.clearing.check import *

## class to evaluate arbitrary mark pascal code
class CheckFlow(PyscalTestCase):

    rulebase = 'Clearing House ICE'
    chbic = 'ICE'
    clearingHouseData.update({
        'Intended Clearing House': chbic,
        'Client Clearing Deal': True,
        'Auto Send For Clearing': True
    })

    ### override server functions
    c = fw.serverFunctionCache

    def _test_North_American_Corp(self, func):
        """expected input =
           function depends on = restructuring
           expected output = clearing house"""

        cds = CDSMatrix(factories=fw.factories, **{'Contract State': 'New-Match'})

        for restructuring,restr in [(True,'Y'), (True,'MMR'),
                                    (True,'MR'), (True,'R'),
                                    (False,'N'), (False,'N/A')]:
            cds['Restructuring'] = restructuring
            self.validRestr = restr
            ## set up server function return values
            for f in [10,12]:
                self.c[defArgs('CheckICEEligibilityRules', f)] = 'ICE'+self.validRestr

            ## test the output of this function based on fake ICE dynamic rules
            # we do not specify clearing house
            le_ch = ''
            ch = getattr(cds, func)(le_ch)

            self.assertEqual(ch, 'ICE'+restr) ## an incorrect CH string was returned

    ## do not test the following functions, they only call sprocs
    #function: ICE_GetCH_RED6(string restr): string
    #function: ICE_GetCH_RED9(string restr): string

    #function: ICE_GetCH_Standard_North_American_Corporation_RED6(): string
    def testICE_GetCH_Standard_North_American_Corporation_RED6(self):
        self._test_North_American_Corp('ICE_GetCH_Standard_North_American_Corporation_RED6')

    #function: ICE_GetCH_Standard_North_American_Corporation_RED9(): string
    def testICE_GetCH_Standard_North_American_Corporation_RED9(self):
        self._test_North_American_Corp('ICE_GetCH_Standard_North_American_Corporation_RED9')

    #function: ICE_GetCHString(): string
    def testICE_GetCHString(self):

        cdi = CDSIndex(factories=fw.factories, **{'Contract State': 'New-Match'})
        cdm = CDSMatrix(factories=fw.factories, **{'Contract State': 'New-Match'})

        snac = 'Standard North American Corporate'
        for product in [cdi, cdm]:
            for clientClearing,redId,docsType in [(True,'RED6_1', snac),
                                                  (False,'RED6_1', snac),
                                                  (True,'RED6_1', 'docs'),
                                                  (False,'RED6_1', 'docs'),
                                                  (True,'RED9_1234', snac),
                                                  (False,'RED9_1234', snac),
                                                  (True,'RED9_1234', 'docs'),
                                                  (False,'RED9_1234', 'docs')]:

                ## set attributes and fake data to test all code paths in this function
                self.productName = product.name
                self.clientClearing = clientClearing
                ## where did I get these from...
                ## pysrcroot/pyscal/static/server_functions.py
                def iceRules():
                    if hasattr(self, 'productName') and self.productName != '':
                        ## test product specific code
                        return self.productName+('cc' if self.clientClearing else 'd2d')
                    return ''
                ## set up server function return values
                for numArgs in [4,6,8,10,12,14]:
                    self.c[defArgs('CheckICEEligibilityRules',
                                   numArgs)] = iceRules()
                product.setAttributes({'Client Clearing Deal': clientClearing,
                                       'Docs Type': docsType})
                if product.name == 'CDS Matrix':
                    product.setAttributes({'Ref Ent Display ID': redId})

                ## test the output of this function based on fake ICE dynamic rules
                ch = product.ICE_GetCHString()
                productName = product.name+('cc' if clientClearing else 'd2d')
                self.assertEqual(ch, productName.lower()) ## an incorrect CH string was returned

    #function: PCH_Calc_Credit(string Trigger): string
    def no_testPCH_Calc_Credit(self):
        pass

    #function: API_SetPrivateAttributes(): boolean
    def no_testAPI_SetPrivateAttributes(self):
        pass


if __name__ == "__main__":
    PyscalTestProgram()


