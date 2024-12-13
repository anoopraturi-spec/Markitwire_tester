import getpass
import os
from jira.client import JIRA
from core.logs import Logger, logged


class JIRAReport(JIRA):
    def __init__(self):
        username = getpass.getuser()

        with open(os.path.join(os.environ['USERPROFILE'], 'p.txt'), 'rt') as f:
            password = f.read()

        super(JIRAReport, self).__init__({'server': 'https://jira.markit.com'}, basic_auth=(username, password))

        self.log = Logger().get_logger()

    @logged()
    def __enter__(self, *args, **kwargs):
        return self

    @logged()
    def __exit__(self, *args, **kwargs):
        pass