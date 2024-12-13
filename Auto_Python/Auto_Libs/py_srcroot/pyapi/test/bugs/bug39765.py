""" API test script for Bug 39765, wrong caching of XSL"""
import os.path

from pyapi.util import PyAPITestCase, PyAPITestProgram

class TestBug39765(PyAPITestCase):
    community_id = 79
    users = {'session': 'bankAdapi1'}
    def testTransformXMLCaching(self):
        root = self.srcFilePath('py_srcroot/pyapi/test/bugs/bug39765')
        xml = ('<?xml version="1.0"?>\n'
               '<trade><a/><b/></trade>')
        commas = os.path.join(root, 'commas.xsl')
        dots = os.path.join(root, 'dots.xsl')

        # Should correctly use dots.xsl to give us dots
        self.assertEquals(self.session.TransformXML(dots, 'bug39765_dots', xml), 'a.b.')
        self.assertEquals(self.session.TransformXML(commas, 'bug39765_commas', xml), 'a,b,')

if __name__ == "__main__":
    PyAPITestProgram()
