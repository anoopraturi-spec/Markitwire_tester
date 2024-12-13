""" Tests for SW_CSVToXML with csvFamily="Backload"

This file serves as generic single user case, and as userNum=0 (empty suffix) case"""

from pyapi.util import PyAPITestProgram
from base import BaseCSV2XMLTestCase
import swig_pyapi
import glob
import os

def get_suffix(filepath):
    return filepath.split('backload')[-1].split('.')[0]

SUFFIXES = map(get_suffix, glob.iglob(os.path.join(os.path.dirname(__file__), 'backload*.py')))

if __name__ == 'backload':
    from sys import argv
    userSuffix = get_suffix(argv[0])
else:
    userSuffix = ''

class TestBackload(BaseCSV2XMLTestCase):
    users = {'user': 'onb_csv2xml_backload'+userSuffix}
    csvFamily = swig_pyapi.SW_CSV_FAMILY_BACKLOAD
    userNum = SUFFIXES.index(userSuffix)
    usersCount = len(SUFFIXES)

if __name__ in ['__main__', 'backload']:
    PyAPITestProgram(__name__)
