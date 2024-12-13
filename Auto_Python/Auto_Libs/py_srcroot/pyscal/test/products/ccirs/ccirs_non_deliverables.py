import pyscal
import pyscal.factoryplus
import _pyscal
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

class TestCcIrsNonDeliverables(PyscalTestCase):
    def testInitialExchange(self):
        """ test the default  behaviour of Initial Exchange when presented with non-deliverable and deliverable currencies"""
        currencyList1 = [('PHP', True), ('GBP', False), ('CNY', True)]
        currencyList2 = [('USD', False), ('THB', True), ('EUR', False)]

        for currency1, nonDeliverable1 in currencyList1:
            for currency2, nonDeliverable2 in currencyList2:

                entity = pyscal.Entity('Cross Currency IRS', fw.factories)
                entity['Currency'] = currency1
                entity['Currency 2'] = currency2
                entity['Tenor'] = '1y'
                entity.nextButton()

                env = _pyscal.ExpressionEnvironment(entity.entity, entity.sideId)
                initialExchange = entity['Initial Exchange']
                if not nonDeliverable1 and not nonDeliverable2:
                    self.assertEqual(initialExchange, True)
                elif nonDeliverable1 and nonDeliverable2:
                    self.assertEqual(initialExchange, False)
                elif nonDeliverable1 and not nonDeliverable2:
                    self.assertEqual(initialExchange, currency2 != entity['Settlement Currency'])
                    if entity.entityType.FindAttribute('Non Deliverable').IsEnabledIn(env):
                        entity["Non Deliverable"] = False
                        self.assertEqual(entity['Initial Exchange'], True)
                elif not nonDeliverable1 and nonDeliverable2:
                    self.assertEqual(initialExchange, currency1 != entity['Settlement Currency 2'])
                    if entity.entityType.FindAttribute('Non Deliverable 2').IsEnabledIn(env):
                        entity["Non Deliverable 2"] = False
                        self.assertEqual(entity['Initial Exchange'], True)

if __name__ == "__main__":
    PyscalTestProgram()

