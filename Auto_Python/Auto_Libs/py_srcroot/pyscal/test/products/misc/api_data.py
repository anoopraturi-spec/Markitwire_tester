#! /usr/bin/env python

""" A unit test for the API Data template"""

import pyscal
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

class EntityTypeTestBase(PyscalTestCase):
    def calcTimes(self, values) :
        code =  'numeric(0) row := HashCreate(); '
        for k, v in values.items():
            code += 'HashSet(row, "' + k + '", "' + v + '"); '
        code += 'API_CalcReportingTimes(row); '
        return self.entity.evaluate(code)

    def setUp(self):
        self.entity = pyscal.Entity("API Data", fw.factories)

    def test_NoExecutionTime(self):
        values = {
                'DEAL_STATE' : 'Pending'
                }
        self.assertEqual( self.calcTimes(values), [] )

        values['EXECUTION_TIME'] = ''
        self.assertEqual( self.calcTimes(values), [] )

    def test_NoReports(self):
        values = {
                'DEAL_STATE' : 'Pending',
                'EXECUTION_TIME' : '2012-10-23 18:00:00'
                }
        self.assertEqual( self.calcTimes(values), [] )

    # Test nothing done if not reporting side
    def test_NotReportingSide(self):
        values = {
                'DEAL_STATE' : 'Pending',
                'EXECUTION_TIME' : '2012-10-23 18:00:00',
                'DF_REPORT_PET' : 'Yes',
                'ES_ID' : '0xABCDEF',
                'DF_REPORTING_SIDE' : '0xABCDEF',
                }
        self.assertEqual( self.calcTimes(values), ['2012-10-23 18:30:00', 'PET', '2012-10-23 18:15:00', 'PET'] )

        values['DF_REPORTING_SIDE'] = '0x123456'
        self.assertEqual( self.calcTimes(values), [] )

    # Test when the deal goes to done we assume the reporting has been met
    def test_WhenDone(self):
        values = {
                'DEAL_STATE' : 'Done',
                'EXECUTION_TIME' : '2012-10-23 18:00:00',
                'DF_REPORT_RTR' : 'Yes',
                'DF_REPORT_CONF' : 'Yes',
                'DF_REPORT_LIFECYCLE' : 'Yes',
                'DF_REPORT_PET' : 'Yes'
                }
        self.assertEqual( self.calcTimes(values), [] )

    def test_RTR(self):
        # No reports, then include RTR times
        values = {
                'DEAL_STATE' : 'Pending',
                'EXECUTION_TIME' : '2012-10-23 18:00:00',
                'DF_REPORT_RTR' : 'Yes'
                }
        self.assertEqual( self.calcTimes(values), ['2012-10-23 18:15:00', 'RT', '2012-10-23 18:00:00', 'RT'] )

        # Check if reports have gone out, then no RTR times are included.
        values['REPORTS_SUMMARY'] = 'Some In Progress'
        self.assertEqual( self.calcTimes(values), [] )

    def test_PET(self):
        values = {
                'DEAL_STATE' : 'Pending',
                'EXECUTION_TIME' : '2012-10-23 18:00:00',
                'DF_REPORT_PET' : 'Yes'
                }
        self.assertEqual( self.calcTimes(values), ['2012-10-23 18:30:00', 'PET', '2012-10-23 18:15:00', 'PET'] )

        values['OFF_PLATFORM_VERIFIED'] = ''
        self.assertEqual( self.calcTimes(values), ['2012-10-23 18:30:00', 'PET', '2012-10-23 18:15:00', 'PET'] )

        values['OFF_PLATFORM_VERIFIED'] = 'Electronic'
        self.assertEqual( self.calcTimes(values), [] )

    def test_CONF(self):
        values = {
                'DEAL_STATE' : 'Pending',
                'EXECUTION_TIME' : '2012-10-23 18:00:00',
                'DF_REPORT_CONF' : 'Yes'
                }
        self.assertEqual( self.calcTimes(values), ['2012-10-23 23:59:59', 'CONF', '2012-10-23 21:59:59', 'CONF'] )

        values['OFF_PLATFORM_CONFIRMED'] = ''
        self.assertEqual( self.calcTimes(values), ['2012-10-23 23:59:59', 'CONF', '2012-10-23 21:59:59', 'CONF'] )

        values['OFF_PLATFORM_CONFIRMED'] = 'Electronic'
        self.assertEqual( self.calcTimes(values), [] )

    def test_CONT(self):
        values = {
                'DEAL_STATE' : 'Pending',
                'EXECUTION_TIME' : '2012-10-23 18:00:00',
                'DF_REPORT_LIFECYCLE' : 'Yes'
                }
        self.assertEqual( self.calcTimes(values), [] )

        # First major version won't report
        values['MAJOR'] = '1'
        self.assertEqual( self.calcTimes(values), [] )

        # Unless Novated
        values['CONTRACT_STATE'] = 'Novated'
        self.assertEqual( self.calcTimes(values), ['2012-10-23 23:59:59', 'CONT', '2012-10-23 21:59:59', 'CONT'] )

        # Check works if Major version > 1
        values['CONTRACT_STATE'] = 'New'
        self.assertEqual( self.calcTimes(values), [] )
        values['MAJOR'] = '2'
        self.assertEqual( self.calcTimes(values), ['2012-10-23 23:59:59', 'CONT', '2012-10-23 21:59:59', 'CONT'] )

    def test_All(self):
        values = {
                'DEAL_STATE' : 'Pending',
                'EXECUTION_TIME' : '2012-10-23 18:00:00',
                'DF_REPORT_RTR' : 'Yes',
                'DF_REPORT_CONF' : 'Yes',
                'DF_REPORT_LIFECYCLE' : 'Yes',
                'DF_REPORT_PET' : 'Yes',
                'CONTRACT_STATE' : 'Novated'
                }
        self.assertEqual( self.calcTimes(values), ['2012-10-23 18:15:00', 'RT', '2012-10-23 18:00:00', 'RT'] )

        values['DF_REPORT_RTR'] = 'No'
        self.assertEqual( self.calcTimes(values), ['2012-10-23 18:30:00', 'PET', '2012-10-23 18:15:00', 'PET'] )

        values['DF_REPORT_PET'] = 'No'
        self.assertEqual( self.calcTimes(values), ['2012-10-23 23:59:59', 'CONF', '2012-10-23 21:59:59', 'CONF'] )

        values['DF_REPORT_CONF'] = 'No'
        self.assertEqual( self.calcTimes(values), ['2012-10-23 23:59:59', 'CONT', '2012-10-23 21:59:59', 'CONT'] )

        values['DF_REPORT_LIFECYCLE'] = 'No'
        self.assertEqual( self.calcTimes(values), [] )

    def test_PETandCONF(self):
        values = {
                'DEAL_STATE' : 'Pending',
                'EXECUTION_TIME' : '2012-10-23 18:00:00',
                'DF_REPORT_CONF' : 'Yes',
                'DF_REPORT_PET' : 'Yes',
                }
        self.assertEqual( self.calcTimes(values), ['2012-10-23 18:30:00', 'PET', '2012-10-23 18:15:00', 'PET'] )

    # Test scenario where CONF threshold has already passed as execution times < 2hrs from end of day
    # In this case it will be instant amber with CONF threshold already passed and the PET target the earliest
    def test_PETandCONFnearEndOfDay(self):
        values = {
                'DEAL_STATE' : 'Pending',
                'EXECUTION_TIME' : '2012-10-23 23:00:00',
                'DF_REPORT_CONF' : 'Yes',
                'DF_REPORT_PET' : 'Yes',
                }
        self.assertEqual( self.calcTimes(values), ['2012-10-23 23:30:00', 'PET', '2012-10-23 21:59:59', 'CONF'] )

if __name__ == "__main__":
    PyscalTestProgram()
