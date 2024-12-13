"""Test cases checking various settings in pyapi.ini"""
import os
import shutil
import time

from swig_pyapi import SWERR_InternalError, SWERR_InvalidXML
from pyapi.util import PyAPITestCase, GetSession, CleanSessions, AssertAPIError
import util
dir_suffix = '_corruption'

class TestApiDirCorruption(PyAPITestCase):
    userName = 'CORRUPTION_USER'

    @staticmethod
    def _write_contents(tempdir, filename, contents):
        path = os.path.join(tempdir, filename)
        f = file(path, 'r')
        old = f.read()
        f.close()
        f = file(path, 'w')
        f.write(contents)
        f.close()
        return old

    def _testCorruption(self, tempdir, expected_error):

        # Create files at the start/middle/end of the files list, plus a test
        # .ok file to verify the file pull down ignores them correctly.
        extra_names = [ 'aaaaa.xml', 'fffff.xml', 'zzzzz.xml', 'foo.ok' ]
        for name in extra_names:
            open(os.path.join(tempdir, name), 'w+').close()
        # Log in the user to get the files pulled down
        user = GetSession(self.userName)
        CleanSessions()

        # Corrupt the PrivateData.dtd file to verify the hash checks work
        self._write_contents(tempdir, 'PrivateData.dtd', 'syntax error')

        # Delete the dealListXML.dtd file to verify missing files are downloaded
        os.remove(os.path.join(tempdir, 'dealListXML.dtd'))

        # Then re-login to get the corrected files
        user = GetSession(self.userName)

        # dealListXML.dtd should now exist again
        val = open(os.path.join(tempdir, 'dealListXML.dtd'), 'r')
        val.close()

        # DTD validation works as it should, showing that PrivateData.dtd has been corrected.
        user.ValidateXML('<PrivateData/>')

        # Modify PrivateData.dtd  to test the corruption checks
        old_contents = self._write_contents(tempdir, 'PrivateData.dtd', 'syntax error')

        with AssertAPIError(expected_error):
            user.ValidateXML('<PrivateData/>')

        # restore correct dtd
        self._write_contents(tempdir, 'PrivateData.dtd', old_contents)

        # should work again
        user.ValidateXML('<PrivateData/>')

        # Delete the downloaded api files to test the corruption checks again
        for name in extra_names:
            os.remove(os.path.join(tempdir, name))
        shutil.rmtree(os.path.dirname(tempdir))

        # Now validation will return an internal error
        with AssertAPIError(expected_error):
            user.ValidateXML('<PrivateData/>')

    def testCorruption(self):
        print "starting testCorruption"
        tempdir = self.setupIniFile(dir_suffix)
        self._testCorruption(tempdir, SWERR_InternalError)
        print "end testCorruption"

    def testCorruptionBA(self):
        print "starting testCorruptionBA"
        tempdir = self.setupIniFile(dir_suffix, client={'BA': 'y'})
        self._testCorruption(tempdir, SWERR_InvalidXML)
        print "end testCorruptionBA"

if __name__ == '__main__':
    util.run_test_processes(TestApiDirCorruption)

