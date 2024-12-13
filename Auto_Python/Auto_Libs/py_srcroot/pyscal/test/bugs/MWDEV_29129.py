#! /usr/bin/env python
"""Test for attributes that should be read only during a Corporate Action of an Equity Share Swap"""

import _pyscal
import pyscal
from pyscal.util import *
import datetime
import sys
import pyscal.factoryplus
from pyscal.test import Checker
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

class TestMwdev29129(PyscalTestCase, Checker):

    def createEntity(self, entityTypeName, equityName, equityRIC, equityExchange, equityISIN, equityCurrency, docsType, tenor):

        self.entity = pyscal.Entity(entityTypeName, fw.factories)

        self.entity['Equity Name'] = entityTypeName
        self.entity['Equity RIC'] = equityRIC
        self.entity['Equity Exchange'] = equityExchange
        self.entity['Equity ISIN'] = equityISIN
        self.entity['Docs Type'] = docsType
        self.entity['Currency'] = equityCurrency
        self.entity['Tenor'] = tenor

        self.entity.nextButton()

        self.allDocsType = [
            '2004 Interdealer',
            '2005 ISDA',
            '2005 Interdealer',
            '2006 ISDA',
            '2006 Interdealer',
            '2007 ISDA',
            '2008 ISDA',
            '2008 ISDA (Rev 1)',
            '2009 ISDA',
            '2009 ISDA (FVSS)',
            '2010 ISDA',
            'Private']

        return self.entity

    def checkAttrsEnabled(self):

        self.checkNotEnabled('Party A')
        self.checkNotEnabled('Party B')
        self.checkNotEnabled('Averaging Enabled')
        self.checkNotEnabled('Allocated')


    def amend(self, amendmentType = 'Corporate Action'):

        entity = self.entity.createNewMajorVersion()
        entity['Contract State'] = 'Amended'
        entity['Amendment Reason'] = amendmentType
        entity.AmendmentOkButtonLogic()
        return entity


    def checkCAInAmendList(self):

        list_values = []
        amendmentReasonsList = self.entity.entityType.FindList('Amendment Reasons', True)

        if amendmentReasonsList:
            for value in amendmentReasonsList.Values:
                list_values.append(value.GetName())

        self.assert_( ('Corporate Action' in list_values) )


    def testEurope(self):

        self.entity = self.createEntity('Equity Share Swap;1', 'AMUNDI ETF FTSE ETF', 'C1UGBP.S', 'SWX', 'FR0010910646',
        'GBP', 'European Master', '1y')

        for docsSubType in self.allDocsType:

            self.entity['Settlement Currency'] = 'GBP'
            self.entity['Docs Sub Type'] = docsSubType
            self.entity['Master Confirmation Date'] = datetime.date(2010, 7, 22)
            self.entity['Related Exchange'] = 'EUX'

            self.checkCAInAmendList()

            self.entity = self.amend('Corporate Action')

            self.checkAttrsEnabled()


    def testAmericas(self):

        self.entity = self.createEntity('Equity Share Swap;1', 'FIRST TRUST NASDAQ AUTO IDX ETF TC', 'CARZtc.OQ', 'NMS', 'US33734X3098',
        'USD', 'Americas Master', '1y')

        for docsSubType in self.allDocsType:

            self.entity['Settlement Currency'] = 'USD'
            self.entity['Docs Sub Type'] = docsSubType
            self.entity['Master Confirmation Date'] = datetime.date(2010, 7, 22)
            self.entity['Related Exchange'] = 'All Exchanges'

            self.checkCAInAmendList()

            self.entity = self.amend('Corporate Action')

            self.checkAttrsEnabled()


    def testAEJ(self):

        self.entity = self.createEntity('Equity Share Swap;1', 'ABC-MART KOREA ORD', '131210.KS', 'KSC', 'KR7131210007',
        'USD', 'AEJ Master', '1y')

        for docsSubType in self.allDocsType:

            self.entity['Settlement Currency'] = 'KRW'
            self.entity['Docs Sub Type'] = docsSubType
            self.entity['Master Confirmation Date'] = datetime.date(2010, 7, 22)
            self.entity['Related Exchange'] = 'All Exchanges'

            self.checkCAInAmendList()

            self.entity = self.amend('Corporate Action')

            self.checkAttrsEnabled()


    def testPanAsia(self):

        self.entity = self.createEntity('Equity Share Swap;1', 'iSHARES NIKKEI225 ETF', '1329.T', 'TYO', 'JP3027710007',
        'JPY', 'PanAsia Master', '1y')

        for docsSubType in self.allDocsType:

            self.entity['Settlement Currency'] = 'JPY'
            self.entity['Docs Sub Type'] = docsSubType
            self.entity['Master Confirmation Date'] = datetime.date(2010, 7, 22)
            self.entity['Related Exchange'] = 'All Exchanges'

            self.checkCAInAmendList()

            self.entity = self.amend('Corporate Action')

            self.checkAttrsEnabled()


    def testGlobal(self):

        self.entity = self.createEntity('Equity Share Swap;1', 'iSHARES NIKKEI225 ETF', '1329.T', 'TYO', 'JP3027710007',
        'JPY', 'Global Master', '1y')

        for docsSubType in self.allDocsType:

            self.entity['Settlement Currency'] = 'JPY'
            self.entity['Docs Sub Type'] = docsSubType
            self.entity['Master Confirmation Date'] = datetime.date(2010, 7, 22)
            self.entity['Related Exchange'] = 'All Exchanges'

            self.checkCAInAmendList()

            self.entity = self.amend('Corporate Action')

            self.checkAttrsEnabled()

if __name__ == '__main__':
    PyscalTestProgram()
