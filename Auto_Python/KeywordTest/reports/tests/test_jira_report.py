import unittest
from reports import jira_report


class JIRAReportTest(unittest.TestCase):
    def test_search_issues(self):
        with jira_report.JIRAReport() as j:
            j.search_issues('project = FRA AND reporter in ("peter.lockwood") '
                            'AND created >= "2015-01-01"  AND created <= "2015-01-02"')


if __name__ == '__main__':
    unittest.main()
