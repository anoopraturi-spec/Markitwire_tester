import _pyscal
import pyscal
import pyscal.factoryplus
import os
from pyscal.test import PyscalTestProgram, PyscalTestCase

# Various server functions that we need to mock up
fw = pyscal.factoryplus.FactoriesWrapper()
factories = fw.factories


OVERRIDES = {}

def override(fn):
    OVERRIDES[fn.__name__] = fn


BUYSIDE_DETERMINATION = "T"

@override
def GetGlobalAttributeForName(parms):
    #for i in parms: print i
    global BUYSIDE_DETERMINATION
    #print BUYSIDE_DETERMINATION
    return BUYSIDE_DETERMINATION

@override
def GetReportingEntityTypePreferences(parms):
    return 'true;true;true;true'

@override
def GetReportingLevelForLE (parms):
    if parms[0] in ['ONBBKLEA1', 'ONBSSLEA1'] :
        return 'FIN'
    elif parms[0] in ['ONBBKLEB1','ONBSSLEB1']:
        return 'NON'
    else:
        return 'SD'

@override
def GetBestIssuer (parms):
    return "ISSUER_FOR_{}".format(parms[0])
@override
def GetLEI (parms):
    return "LEI_FOR_{}_{}".format(parms[0], parms[1])


oldExecuteServerFunction = fw.factories.entityFactory.ExecuteServerFunction
def MyExecuteServerFunction(user, useCache, functionName, parms):
    try:
        return OVERRIDES[functionName](parms)
    except KeyError:
        return fw.ExecuteServerFunction(user, useCache, functionName, parms)

fw.factories.entityFactory.ExecuteServerFunction = MyExecuteServerFunction



class TestCase(PyscalTestCase):


    def test_IRS_BS_ON(self):
        sd1 = "ONBBKLEC1"#SD
        sd2 = "ONBBKLED1"#SD
        fin1= "ONBBKLEA1"#FIN
        non1= "ONBBKLEB1"#NON
        self._testIRS_BS("T", ((sd1, sd2, True), (sd1,fin1, True), (fin1, sd1, True), (fin1, non1, True)))

    def test_IRS_BS_OFF(self):
        sd1 = "ONBBKLEC1"#SD
        sd2 = "ONBBKLED1"#SD
        fin1= "ONBBKLEA1"#FIN
        non1= "ONBBKLEB1"#NON
        self._testIRS_BS("F", ((sd1,sd2, True), (sd1, fin1, True), (fin1, sd1, True), (fin1, non1, False)))

    def _testIRS_BS(self, flag, cases):
        global BUYSIDE_DETERMINATION
        BUYSIDE_DETERMINATION = flag

        for pty, cpty, expected in cases:
            self._test_irs_jurisdiction(pty, cpty, expected)

    def _test_irs_jurisdiction(self, pty, cpty, expected):
        #print pty, cpty
        irs = pyscal.Entity("Single Currency Interest Rate Swap", fw.factories)

        irs['Currency'] = 'USD'
        irs['Tenor'] = '1y'
        irs.nextButton()
        attrs = [
            ('Direction A', 'Pay'),
            ('Party A', pty),
            ('Party B', cpty),
            ('Book ID', 'Book 1'),
            ('Fixed Rate' , 5.0),
            ('Notional', 1000000),
            # Attributes of an IRS to do with reporting
            ('USI', 'foobarbaz'),
            ('USI Namespace', '101MARKSRV'),
            ('Price Forming Event', True),
        ]
        for name, value in attrs:
            irs[name] = value
        irs['Process State'] = 'Done'
        #print irs["Party A"], irs["Party B"], irs["DF Within Jurisdiction"], irs["DF Reporting Side Role"], irs["DF Reporting Party"]
        self.assert_(irs["DF Within Jurisdiction"] == expected)




if __name__ == "__main__":
    PyscalTestProgram()

