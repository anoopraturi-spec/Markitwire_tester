#! /usr/bin/env python

from entities import *

import pyscal.factoryplus

class EntityFactory(object):

    def __init__(self):
        self.fw = pyscal.factoryplus.FactoriesWrapper()
        self.factories = self.fw.factories
        self.region = None
        self.type = None

    def createEquityIndexOption(self, equity_name, ric, exchange, docs_type, style, currency, primeBrokered=False):
        return createEquityIndexOption(self.factories, equity_name, ric, exchange, docs_type, style, currency, primeBrokered)

    def createEquityShareOption(self, equity_name, ric, exchange, isin, docs_type, style, currency, primeBrokered=False):
        return createEquityShareOption(self.factories, equity_name, ric, exchange, isin, docs_type, style, currency, primeBrokered)

    def createAnAmericanIndexOption(self):
        return createAnAmericanIndexOption(self.factories)

    def createAnAmericanShareOption(self):
        return createAnAmericanShareOption(self.factories)

    def createAEuropeanIndexOption(self):
        return createAEuropeanIndexOption(self.factories)

    def createAEuropeanShareOption(self):
        return createAEuropeanShareOption(self.factories)

    def createAnAejIndexOption(self):
        return createAnAejIndexOption(self.factories)

    def createAnAejShareOption(self):
        return createAnAejShareOption(self.factories)

    def createAJpyIndexOption(self):
        return createAJpyIndexOption(self.factories)

    def createAJpyShareOption(self):
        return createAJpyShareOption(self.factories)

    def createOption(self, region, type, primeBrokered=False):
        return createOption(self.factories, region, type, primeBrokered)

    def createEquityShareSwap(self, equity_name, ric, exchange, isin, docs_type, tenor, bullet_equity):
        return createEquityShareSwap(self.factories, equity_name, ric, exchange, isin, docs_type, tenor, bullet_equity)

    def createAEuropeanShareSwap(self):
        return createAEuropeanShareSwap(self.factories)

    def createSwap(self, region, type, primeBrokered=False):
        return createSwap(self.factories, region, type, primeBrokered)

    def createShareVarianceSwap(self, equity_name, ric, exchange, isin, docs_type, currency):
        return createShareVarianceSwap(self.factories, equity_name, ric, exchange, isin, docs_type, currency)

    def createAEuropeanShareVarianceSwap(self):
        return createAEuropeanShareVarianceSwap(self.factories)

    def createAnAmericanShareVarianceSwap(self):
        return createAnAmericanShareVarianceSwap(self.factories)

    def createAnAejShareVarianceSwap(self):
        return createAnAejShareVarianceSwap(self.factories)

    def createAJpyShareVarianceSwap(self):
        return createAJpyShareVarianceSwap(self.factories)

    def createIndexVarianceSwap(self, equity_name, ric, exchange, docs_type, currency):
        return createIndexVarianceSwap(self.factories, equity_name, ric, exchange, docs_type, currency)

    def createAnAmericanIndexVarianceSwap(self):
        return createAnAmericanIndexVarianceSwap(self.factories)

    def createAEuropeanIndexVarianceSwap(self):
        return createAEuropeanIndexVarianceSwap(self.factories)

    def createAnAejIndexVarianceSwap(self):
        return createAnAejIndexVarianceSwap(self.factories)

    def createAJpyIndexVarianceSwap(self):
        return createAJpyIndexVarianceSwap(self.factories)

    def createVarianceSwap(self, region, type, primeBrokered=False):
        return createVarianceSwap(self.factories, region, type, primeBrokered)
