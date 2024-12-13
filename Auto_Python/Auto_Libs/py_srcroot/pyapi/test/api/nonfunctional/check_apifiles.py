"""Make sure all files from api/files/release.txt are downloaded by
API when using temp dir"""

import os

from pyapi.util import PyAPITestCase, GetSession, PyAPITestProgram

class CheckApifilesTestCase(PyAPITestCase):
    userName = 'APIFILES_USER'

    def test_apifiles(self):
        tempdir = self.setupIniFile('apifiles')
        GetSession(self.userName)  # login to download api files
        for filename in open(self.srcFilePath('api/files/release.txt')):
            filename = filename.strip()
            if not os.path.isfile(os.path.join(tempdir, filename)):
                # skip directories
                continue
            if filename.endswith('.readme'):
                # skip *.readme, as they are not downloaded from server
                continue
            self.assertTrue(os.path.isfile(os.path.join(tempdir, filename)),
                msg=filename)


if __name__ == "__main__":
    PyAPITestProgram()
