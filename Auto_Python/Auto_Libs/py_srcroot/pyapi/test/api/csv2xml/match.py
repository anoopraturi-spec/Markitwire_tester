""" Tests for SW_CSVToXML with csvFamily="Match" """

from pyapi.util import PyAPITestProgram
from base import BaseCSV2XMLTestCase
import swig_pyapi

class TestMatch(BaseCSV2XMLTestCase):
    users = {'user': 'onb_csv2xml_match'}
    csvFamily = swig_pyapi.SW_CSV_FAMILY_MATCH

if __name__ == '__main__':
    PyAPITestProgram()
