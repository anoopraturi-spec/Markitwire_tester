#! /usr/bin/env python
"""Test for attributes that should be read only during a Corporate Action of an Equity Share Dividend Swap"""

import _pyscal
from pyscal.util import *
import datetime
import sys
from pyscal.test import Checker
from pyscal.test import PyscalTestProgram, PyscalTestCase
import pyscal.factoryplus

fw = pyscal.factoryplus.FactoriesWrapper()

class TestMwdev29128(PyscalTestCase, Checker):

    def createEntity(self, entityTypeName, equityName, equityRIC, equityExchange, equityISIN, equityCurrency, docsType):

        entity_type_name = entityTypeName
        self.entity = pyscal.Entity(entity_type_name, fw.factories)

        self.entity['Equity Name'] = entityTypeName
        self.entity['Equity RIC'] = equityRIC
        self.entity['Equity Exchange'] = equityExchange
        self.entity['Equity ISIN'] = equityISIN
        self.entity['Docs Type'] = docsType
        self.entity['Currency'] = equityCurrency

        self.entity.nextButton()
        return self.entity

    def checkAttrsEnabled(self):
        #The Perform Break Out checkbox is only enabled when the Period Grid had > than 1 row. Call Div_CalcPeriodDates() to ensure just that
        self.entity.Div_CalcPeriodDates()

        self.checkNotEnabled('Party A')
        self.checkNotEnabled('Party B')
        self.checkEnabled('Trade Date')
        self.checkEnabled('Option Quantity')
        self.checkEnabled('Settlement Currency')
        self.checkEnabled('Option Payment Date')
        self.checkEnabled('Declared Cash %')
        self.checkEnabled('Declared Cash Equiv %')
        self.checkEnabled('Perform Break Out')
        self.checkEnabled('Eqty Backload Indicator')
        self.checkEnabled('Eqty Backload Migration Ref A')
        self.checkEnabled('Eqty Backload Migration Ref B')


    def amend(self, amendmentType = 'Corporate Action'):

        entity = self.entity.createNewMajorVersion()
        entity['Contract State'] = 'Amended'
        entity['Amendment Reason'] = amendmentType
        entity.AmendmentOkButtonLogic()
        return entity


    def testEurope(self):

        self.entity = self.createEntity('Equity Share Dividend Swap;1', 'AMUNDI ETF FTSE ETF', 'C1UGBP.S', 'SWX', 'FR0010910646',
        'GBP', 'European Master')

        self.entity['Settlement Currency'] = 'GBP'
        self.entity['Docs Sub Type'] = '2006 Interdealer'
        self.entity['Master Confirmation Date'] = datetime.date(2010, 7, 22)
        self.entity['Option Quantity'] = 12
        self.entity['Related Exchange'] = 'EUX'

        self.entity = self.amend('Corporate Action')

        self.checkAttrsEnabled()


    def testAmericas(self):

        self.entity = self.createEntity('Equity Share Dividend Swap;1', 'FIRST TRUST NASDAQ AUTO IDX ETF TC', 'CARZtc.OQ', 'NMS', 'US33734X3098',
        'USD', 'Americas Master')

        self.entity['Settlement Currency'] = 'USD'
        self.entity['Docs Sub Type'] = 'Private'
        self.entity['Master Confirmation Date'] = datetime.date(2010, 7, 22)
        self.entity['Option Quantity'] = 12
        self.entity['Related Exchange'] = 'All Exchanges'

        self.entity = self.amend('Corporate Action')

        self.checkAttrsEnabled()


if __name__ == '__main__':
    PyscalTestProgram()
