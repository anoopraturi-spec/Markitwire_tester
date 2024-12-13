import unittest
from reports import alm_report


class ALMReportTest(unittest.TestCase):
    def test_get_execution_start_date(self):
        with alm_report.ALMReport() as alm:
            alm.get_execution_start_date(cfolder_l1='~~Release 12.0 Rig 4')

    def test_get_execution_end_date(self):
        with alm_report.ALMReport() as alm:
            alm.get_execution_end_date(cfolder_l1='~~Release 12.0 Rig 4')

    def test_get_latest_cycle_folder(self):
        with alm_report.ALMReport() as alm:
            alm.get_latest_cycle_folder('~~Release 12.0 Rig 4')

    def test_get_distinct_test_status(self):
        with alm_report.ALMReport() as alm:
            alm.get_distinct_test_status(cfolder_l2='~~Release 12.0 Rig 4~~06. QTP Cycle 6')

    def test_get_mwdev_incidents_for_release(self):
        with alm_report.ALMReport() as alm:
            alm.get_mwdev_incidents_for_release('~~Release 12.0 Rig 4~~06. QTP Cycle 6')