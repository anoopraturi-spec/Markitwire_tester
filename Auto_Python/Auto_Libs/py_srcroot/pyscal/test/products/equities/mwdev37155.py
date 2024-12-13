import pyscal
import _pyscal
import pyscal.factoryplus
from pyapi.swxml import EvalXPath, Parse

from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

class TestMWDEV37155(PyscalTestCase):

    def createEntityAndEnv(self, productType, docsType, docsSubType):

        entity = pyscal.Entity(productType, fw.factories)
        entity['Docs Type'] = docsType
        entity['Tenor'] = '1y'
        entity.nextButton()

        entity['Docs Sub Type'] = docsSubType
        entity['Notional Currency'] = 'USD'

        return entity, _pyscal.ExpressionEnvironment(entity.entity, entity.sideId)

    def testSWML(self):

        def checkNodeAndAncestors(nodeName, value, ancestorNames):
            nodes = EvalXPath(dom, '//fpml:' + nodeName)
            self.assertEqual(len(nodes), 1)
            self.assertEqual(nodes[0].text, value)

            ancestor = nodes[0]
            for ancestorName in ancestorNames:
                ancestor = ancestor.getparent()
                tag = ancestor.tag
                if '}' in tag:
                    tag = tag.split('}')[1]
                self.assertEqual(tag, ancestorName)

        for productType, docsType, docsSubType in [ ('Equity Share Swap', 'Global Master', 'Private'),
                                                    ('Equity Index Swap', 'Global Master', 'Private'),
                                                    ('Equity Index Swap', 'European Master', '2007 ISDA'),
                                                    ('Equity Index Swap', 'European Master', '2009 ISDA'),
                                                    ('Equity Index Swap', 'Americas Master', '2009 ISDA') ]:
            entity, env = self.createEntityAndEnv(productType, docsType, docsSubType)

            # Make some changes and regenerate the swml
            entity['Declared Cash %'] = '12.34'
            swml = _pyscal.GenerateSWML(entity.entity, entity.sideId, '9999.0')
            dom = Parse(swml)

            checkNodeAndAncestors('declaredCashEquivalentDividendPercentage', '0.1234', ['dividendConditions', 'return', 'returnLeg'])
            checkNodeAndAncestors('declaredCashDividendPercentage', '0.1234', ['dividendConditions', 'return', 'returnLeg'])

            entity['Declared Cash Equiv %'] = '98.76'
            swml = _pyscal.GenerateSWML(entity.entity, entity.sideId, '9999.0')
            dom = Parse(swml)

            checkNodeAndAncestors('declaredCashEquivalentDividendPercentage', '0.9876', ['dividendConditions', 'return', 'returnLeg'])
            checkNodeAndAncestors('declaredCashDividendPercentage', '0.1234', ['dividendConditions', 'return', 'returnLeg'])

if __name__ == "__main__":
    PyscalTestProgram()
