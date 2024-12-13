""" API test script for Bug 40986, temp paths """

from pyapi.util import PyAPITestCase, PyAPITestProgram, GetConfigFilePath
from swig_pyapi import SW_GetLibraryVersionEx
import subprocess, shutil, shlex, os
import unittest

@unittest.skipUnless(os.path.isfile(GetConfigFilePath('tms_server.ini')), "Platform or configuration not relevant for test")
class TestBug40986(PyAPITestCase):

    users = {'user': 'bug40986'}

    #FIXME: Shouldn't have to hardcode here SwapsWireAPI
    # API TMP path should reflect GetLibraryVersionEx
    def setUp(self):
        src, chainpath = None, None
        with open(GetConfigFilePath('tms_server.ini')) as f:
            for line in f:
                if line.startswith('src='):
                    src = line.split('=')[1].strip()
                elif line.startswith('chainfile='):
                    chainpath = line.split('=')[1].strip()
        chainpath = os.path.join(src, chainpath)
        if not os.path.isfile(chainpath):
            self.skipTest("Platform or configuration not relevant for test")

        openssl_cmd = 'openssl x509 -noout -in %s -subject' % (chainpath)
        commonName = subprocess.check_output(shlex.split(openssl_cmd)).split('CN=')[1].strip().replace(' ', '_').replace('.', '_')

        # GetAPIVersionString used for generating temp path uses build_minor instead of build_minor_patch,
        # so it doesn't contain A/B/C/D/... suffix
        path_version = ''.join([c for c in SW_GetLibraryVersionEx()[1][2:] if not c.isalpha()])
        self.pathToTempDir = '/tmp/MarkitWire/SwapsWireAPI%s/%s/%s' % (path_version, commonName, self._usernames['user'])
        # this only affects this process and all subprocesses and its done to avoid the api 'test' mode
        os.unsetenv('SW_UNIT_TEST_SRCROOT')
        os.unsetenv('SW_UNIT_TEST_BLDROOT')
        super(TestBug40986, self).setUp()

    def testBug40986(self):
        # This is post login therefore the dir must exist.
        self.assert_(os.path.isdir(self.pathToTempDir))
        shutil.rmtree(self.pathToTempDir)
        self.assert_(not os.path.isdir(self.pathToTempDir))

if __name__ == "__main__":
    PyAPITestProgram()
