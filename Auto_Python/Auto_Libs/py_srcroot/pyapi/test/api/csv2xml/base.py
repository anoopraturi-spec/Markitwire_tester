""" Base test case class for SW_CSVToXML """

from csv import reader
import os
import glob

import swig_pyapi

from pyapi.util import PyAPITestCase
from pyapi.swxml import MockSession, ReaddressDirectDeal, GenerateNewBrokeredDealId, PrivateData, EvalXPath, Parse
from test_common import CurryingTestMaker

class CSV2XMLTestCaseMetaClass(CurryingTestMaker):
    def testProcess(self):
        """CSVToXML test"""
        for case in self.CASES:
            cols, data_list, xmlType, exprs, kwargs = case
            for data in data_list:
                args = (xmlType, cols, data, exprs)
                expected = kwargs.get('expect_error')
                if expected:
                    self.assertAPIError(self._processCase, args, getattr(swig_pyapi, expected))
                else:
                    self._processCase(*args)


    def testGetCol(self):
        """CSVGetColumn test"""
        for i, case in enumerate(self.CASES): # skip very long n first cases
            cols, data_list = case[:2]
            for data in data_list:
                # compare each column in row
                for colName, colValue in zip(reader([cols]).next(), reader([data]).next()):
                    if not colName or colName[0] == '(':
                        continue
                    colValue = self._val(colValue)
                    if colName == '(Users)':
                        colValue = '' # optional column that is optional by default is meant to be skipped
                    self.assertEqual(self.user.CSVGetColumn(self.csvFamily, colName, cols, data), colValue)

    def testSetCol(self):
        """CSVSetColumn test"""
        rep = '___test___'
        for i, case in enumerate(self.CASES):
            cols, data_list = case[:2]
            cols_list = reader([cols]).next()
            for data in data_list:
                # try replacing each column separately
                for i, colName in enumerate(reader([cols]).next()):
                    if i > 0:
                        continue
                    if i >= len(reader([data]).next()):
                        continue
                    if self.csvFamily == 'Match':
                        num_repeat = 2
                    else:
                        # Backload doesn't support multiple lines
                        num_repeat = 1
                    if not colName:
                        continue
                    ret = self.user.CSVSetColumn(self.csvFamily, colName, rep, cols, '\n'.join([data]*num_repeat))

                    # replace data in our copy and compare results
                    rep_data = reader([data]).next()
                    rep_data[i] = rep
                    for j, col in enumerate(cols_list):
                        if col[0] == '(' and col[-1] == ')':
                            # optional column that is optional by default is meant to be skipped
                            rep_data[j] = None
                    rep_data = filter(lambda f: f is not None, rep_data)
                    rep_data = map(self._val, rep_data)
                    self.assertEqual(list(reader(ret.split('\n'))), [rep_data]*num_repeat)

    # NOTE: in methods below 'self' is metaclass, not instance
    @staticmethod
    def __initCASES(attrs):
        root = PyAPITestCase.srcFilePath('sample_trades/csv/'+attrs['csvFamily'])
        CASES = []
        userNum = [-1] # incrementing before each iteration -> start from 0 (referenced by isMatching below)
        for fname in glob.iglob(os.path.join(root, '*', '*.csv')):
            xmlType = os.path.split(os.path.split(fname)[0])[1]
            f = file(fname, 'r').readlines()
            checks = []
            kwargs = {}
            while filter(lambda prefix: f[0].startswith(prefix), ['check:', 'expect_error:', '#']):
                cur, f = f[0], f[1:]
                if cur[0] == '#':
                    continue
                def do_check(arg):
                    checks.append(arg.strip())
                def do_expect_error(arg):
                    kwargs['expect_error'] = arg.strip()
                cmd, arg = cur.split(':', 1)
                locals()['do_%s'%cmd](arg)
            def isMatching(line):
                """Check if current 'index mod userCount' is equal to userNum"""
                userNum[0] += 1
                if userNum[0] == attrs.get('usersCount'):
                    userNum[0] = 0
                return ('userNum' not in attrs) or (userNum[0] == attrs['userNum'])
            matchingLines = filter(isMatching, # filter out data lines for current user
                                   [l.strip('\n') for l in f[1:] if l[0] != '#'])
            if matchingLines:
                CASES.append((f[0].strip('\n'), # cols
                              matchingLines, # data for current user
                              xmlType, checks, kwargs))
        attrs['CASES'] = CASES

    @classmethod
    def __initMethods(self, attrs):
        for attr, val in self.__dict__.iteritems():
            # copy all test* methods references not listed in skip_methods
            if attr.startswith('test') and attr not in attrs.get('skip_methods', []):
                attrs[attr] = val

    def __new__(self, name, bases, attrs):
        if name != 'BaseCSV2XMLTestCase':
            if PyAPITestCase not in bases:
                # inherit from PyAPITestCase
                bases = bases + (PyAPITestCase,)
            self.__initMethods(attrs)
            self.__initCASES(attrs)
        return super(CSV2XMLTestCaseMetaClass, self).__new__(self, name, bases, attrs)

class BaseCSV2XMLTestCase(object):
    """Base class for CSV2XML test cases which allows defining custom TestCases doing similar tests.

       Uses metaclass to allow dynamically defining methods in subclass and not in parent class,
       so that they are not loaded by unittest twice.

       Adding class attribute skip_methods=['name1','name2',...,'name[n]'] to subclass makes
       the named methods not present in subclass.

       test* methods are defined in CSV2XMLTestCaseMetaClass."""

    __metaclass__ = CSV2XMLTestCaseMetaClass

    @staticmethod
    def _val(v):
        return v in ['TRUE', 'FALSE'] and v.lower() or v.strip() # FIXME: Bug 40337 should stripping be here?

    def _processCase(self, xmlType, cols, data, exprs):
        xml = self.user.CSVToXML(xmlType, '4-2', self.csvFamily, cols, data)

        self.user.ValidateXML(xml)

        def checkXml(xml):
            # do specified xpath validation
            xml = Parse(xml)
            for expr in exprs:
                ret = EvalXPath(xml, expr)
                self.assertTrue(ret, '%s returned %s, which evaluates to False, expected True' % (expr, ret))
        checkXml(xml)

        receiver = MockSession('ONBBKB',
                               'ONBBKLEB1',
                               'onb_csv2xml_receiver')

        if self.csvFamily == swig_pyapi.SW_CSV_FAMILY_BACKLOAD:
            xml = ReaddressDirectDeal(xml, self.user, receiver)
            dvh = self.user.SubmitBackloadDeal(xml, PrivateData(self.user, swPrivateTradeId=GenerateNewBrokeredDealId()), receiver, '')
            xml = self.user.DealGetSWML(swig_pyapi.SWML_RECOMMENDED, dvh)
            checkXml(xml)
