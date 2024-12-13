from pyscal.test.reporting.rates import *
from reporting import gtr
from lxml import objectify, etree
import pprint
from pyscal.test import PyscalTestProgram, PyscalTestCase

cache = fw.serverFunctionCache

def GetRegimePreferencesForLE(user,fn_and_args):
    name, BIC, regime = fn_and_args
    if regime == 'HKMA' and BIC == 'ONBBKLEA1':
        r='Corporate;;;;;;;;'
    elif regime == 'HKMA':
        r='Individual;;;;;;;;'
    elif regime == 'ESMA':
        r='AssuranceUndertaking;;;;;;;;'
    else:
        r=';;;;;;;;'
    return r


cache[('GetRegimePreferencesForLE', '*', '*')] = GetRegimePreferencesForLE

class TestClassification(PyscalTestCase):

    def setUp(self):
        self.gtr = gtr.GTR()
        previous_reports = []

    def testIndustryClassification(self):
        entity = createIRS()

        # DF
        entity['DF Report CONF'] = 'Yes if RCP'
        entity['DF Report LIFECYCLE'] = 'Yes if RCP'
        entity['DF Reporting Side'] = entity['Originator']
        entity['DF Within Jurisdiction'] = True
        entity['DF Regulatory Reportable'] = True

        # ESMA
        entity['ES Within Jurisdiction'] = True
        entity['ES Report CONF'] = 'Yes if ESMA'
        entity['ES UTI Namespace'] = '0000452A'

        # JFSA
        entity['JF Within Jurisdiction'] = True
        entity['JF Report CONF'] = 'Yes if JFSA'
        entity['JF UTI Namespace'] = '0000452A'

        # HKMA
        entity['HK Within Jurisdiction'] = True
        entity['HK Report CONF'] = 'Yes if HKMA'
        entity['HK Intermediary Via'] = 'DTCCGTR'
        entity['HK UTI Namespace'] = '0000452A'

        entity['USI To UTI Copy Enabled'] = True

        entity = CompleteDirectDeal(entity)
        requests = GetReportRequests(entity, 'Originator', action='Feed')
        reports = [GenerateReport(request, entity) for request in requests]
        for rep in reports:
            self.gtr.submit(rep)
            orep = objectify.fromstring(rep)
            for pty in ['partyA', 'partyB']:
                xp = "//fpml:party[@id = '{}']/fpml:classification[@industryClassificationScheme]/text()".format(pty)
                classifications = orep.xpath(xp, namespaces = fpml_namespace)
                self.assertTrue(len(classifications), 2) # one for HKMA, one for ESMA
                for c in classifications:# check it is one of the values supplied in fn above
                    self.assertIn(c, ["Corporate","Individual","AssuranceUndertaking"])


if __name__ == "__main__":
    PyscalTestProgram()
