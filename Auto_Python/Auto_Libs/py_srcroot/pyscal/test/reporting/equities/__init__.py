from pyscal.test.reporting import *

import _pyscal
import pyscal
import pyscal.factoryplus

from pyscal.test.products.equities.entities import (
        createAnAmericanIndexVarianceSwap,
        createAnAmericanShareOption,
        createAEuropeanShareSwap,
        createAnAmericanDividendSwap,
        )

import datetime
import os

import lxml.objectify

# The novation process is somewhat sensitive to the current
# date. Let today be Monday 12th June 2006
fw.factories.typeFactory.SetToday(2006, 6, 12)

fw.maskedLEs = []
fw.issuers = {}

c = fw.serverFunctionCache
c[('GetReportingLevelForLE','*','*','*')] = 'MSP;false;;;'
c[('GetReportingEntityTypePreferences','*','*','*','*')] = 'true;true;true;true'

def GetBestIssuerLEI(user, parms):
    party = parms[1]
    if party in fw.issuers:
        issuer = fw.issuers[party].replace(" ", "_")
        return "{};LEI_FOR_{}_{}".format(issuer, party, issuer)
    return "ISSUER_FOR_{};LEI_FOR_{}_ISSUER_FOR_{}".format(parms[1], parms[1], parms[1])

c[('GetBestIssuerLEI', '*', '*', '*')] = GetBestIssuerLEI

c[('CheckLEMasked','*','*','*','*')] = lambda u,p: 'Y' if p[1:] in fw.maskedLEs else ''
c[('GetLEReportingEligibility','*','*')] = 'T'
# FIXME: This is the wrong way around. The default for mergin is true,
# this should be overridden the other way where required.
gac = fw.globalAttributeCache
gac['EQICommitDateODRF'] = '2005-01-01'
gac['EQSCommitDateODRF'] = '2005-01-01'
gac['MergeDFODRFReports'] = 'F'

def getOnBehalfOfs(report):
    return [obo.partyReference.get('href') for obo in report.onBehalfOf]

class Multijurisdiction(object):

    def setUp(self):
        fw.globalAttributeCache['MergeDFODRFReports'] = 'T'
        super(Multijurisdiction, self).setUp()

    def tearDown(self):
        super(Multijurisdiction, self).tearDown()
        fw.globalAttributeCache['MergeDFODRFReports'] = 'F'

