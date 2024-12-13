
from pyscal.test.clearing.product import *
from pyscal.test.clearing.check import *
from pyscal.test import PyscalTestProgram, PyscalTestCase
import copy

## TODO: extend to test publishing??? ie does trade go to publishing
## if these rules fail

## class to evaluate arbitrary mark pascal code
class CheckHours(SetAndCheckEntity):

    def _checkOpeningHours(self, chbic):
        """
        Test the opening hours rules. Check that if the clearing house is close
        or on holiday a new trade still passes the clearing rules, but if that
        trade is in a Done state checking the rules will fail the opening hours
        rules.
        NB: This test sets fake static and global data
        """

        alwaysOpen = ('00:00:00','23:59:59')
        restrictedHours = ('09:00:00','09:00:01')
        fw = pyscal.factoryplus.FactoriesWrapper()

        for chHoliday in ['T','F']:
            ## default CH current time is 12:00:00
            for chHours in [alwaysOpen, restrictedHours]:

                ## set the clearing house hours
                self.chHoliday,self.chHours = chHoliday, chHours
                self.chBic = chbic

                ## override server functions
                def OverrideExecuteServerFunction(user, useCache, functionName, parms):
                    if functionName == 'ClearingHouseOpeningHoursData':
                        ## 1. T/F       Depending on whether the clearing house is on holiday or not (T == Holiday)
                        ## 2. hh:mm:ss  Current Time *in the clearing house timezone*
                        ## 3. hh:mm:ss  Clearing house opening time *in the clearing house timezone*
                        ## 4. hh:mm:ss  Clearing house closing time *in the clearing house timezone*
                        return ';'.join([self.chHoliday, '12:00:00', ';'.join(self.chHours)])
                    elif functionName == 'GetAllowedClearingHouses':
                        return self.chBic+";"
                    else:
                        return fw.ExecuteServerFunction(user,
                                                        useCache,
                                                        functionName,
                                                        parms)
                fw.factories.entityFactory.ExecuteServerFunction = \
                        OverrideExecuteServerFunction

                ## test the rules when the trade is: -Pending, ie ititial submission and
                ## opening hours rules don't get run if the CH is closed the trade is
                ## still valid. -Done, ie test opening hours rules
                for state in ['Pending', 'Done']:

                    cds = CDSIndex(factories=fw.factories,
                                   **{'Contract State': 'New-Match'})

                    ## put the trade in a state to check the opening hours
                    cds.setAttributes([('Private Booking State', state),
                                       ('Clearing Flag Updater', True)])

                    ## assert true if CH not on holiday, closed and trade is pending
                    assertType = ( chHoliday == 'F' and chHours == alwaysOpen or state == 'Pending' ) \
                            and self.assertTrue \
                            or self.assertFalse

                    result, message = cds.checkClearingRules(self.rulebase)
                    self.doAssert(cds, result, message, assertType)

                    del cds

    def testICED2DOpeningHours(self):
        """ check the opening hours and holiday tests work correctly for ICED2D clearing rules """
        self.rulebase = 'Clearing House ICED2D'
        chbic = 'ICETUS33'
        clearingHouseData.update({
            'Intended Clearing House': chbic,
            'Client Clearing Deal': False,
            'Auto Send For Clearing': True
        })
        self._checkOpeningHours(chbic)

    def testLCHSAOpeningHours(self):
        """ check the opening hours and holiday tests work correctly for LCH.SA clearing rules """
        self.rulebase = 'Clearing House LCH.SA'
        chbic = 'LCH.SA'
        clearingHouseData.update({
            'Intended Clearing House': chbic,
            'Client Clearing Deal': True,
            'Auto Send For Clearing': True
        })
        self._checkOpeningHours(chbic)


if __name__ == "__main__":
    PyscalTestProgram()

