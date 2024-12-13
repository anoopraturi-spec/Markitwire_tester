"""Test cases checking various settings in pyapi.ini"""
import shutil
import os
import stat

from swig_pyapi import SWERR_TempDirFail
from pyapi.util import PyAPITestCase, APITestSession, AssertAPIError
from util import run_test_processes
suffix = '_settings'

class TestSettings(PyAPITestCase):
    userName = 'FT_SETTINGS_USER'

    def _setReadOnly(self, path):
        os.chmod(path, stat.S_IXUSR | stat.S_IREAD) # read-only for Windows

    def _assertTempDirFail(self):
        session = APITestSession()
        with AssertAPIError(SWERR_TempDirFail):
            session.Login(self.userName, self.userName)

    def testReadOnlyCustomDir(self):
        self.setupIniFile(suffix, init_dir=self._setReadOnly, tempdir_level=2)
        # Connection should return an internal error when having read only dir as TempDir
        self._assertTempDirFail()

    def testReadOnlyParentCustomDir(self):
        self.setupIniFile(suffix, init_dir=self._setReadOnly, tempdir_level=1)
        self._assertTempDirFail()

    def testReadOnlyTempDir(self):
        self.setupIniFile(suffix, init_dir=self._setReadOnly,
                     dir_to_environ=True, # put dir into TEMP, not config
                     tempdir_level=2)
        self._assertTempDirFail()

    def testReadOnlyParentTempDir(self):
        self.setupIniFile(suffix, init_dir=self._setReadOnly,
                     dir_to_environ=True, # put dir into TEMP, not config
                     tempdir_level=1)
        self._assertTempDirFail()

if __name__ == '__main__':
    run_test_processes(TestSettings)
