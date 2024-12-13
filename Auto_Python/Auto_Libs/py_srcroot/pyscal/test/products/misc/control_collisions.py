import _pyscal
import pyscal
from pyscal.util import generateEntities
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

class TestControlCollisions(PyscalTestCase):

    collisionsDetected = False

    def check(self, entity):
        collisions = pyscal.util.validateViews(entity, entity.sideId)
        if collisions:
            errString = 'Error: Collisions detected.\nEntity type: %s\n%s' % (
                entity.compoundTypeName, '\n'.join([collision.description() for collision in collisions]))
            print errString
            self.collisionsDetected = True

    def testEverything(self):
        for aType in fw.getProductTypes(_pyscal.TC_AllTypeClassifications):
            if aType in ('Equity Index Option', 'Equity Share Option'):
                param = (('*Docs Type', ('Americas Master',)), )
            elif aType == 'Offline Trade Rates':
                param = (('*Offline Product Type', ('Cap', 'Cross Currency Basis Swap')), (('Is Novation Consent'), ('True',)))
            else:
                param = (('Currency', ('USD',)), )
            for entity in generateEntities(fw, aType, *param):
                self.check(entity)
        self.assertFalse(self.collisionsDetected, 'Collisions detected')


if __name__ == "__main__":
    PyscalTestProgram()
