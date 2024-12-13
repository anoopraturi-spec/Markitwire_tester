import pyscal
from pyscal.util import generateEntities
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

class TestControlCollisions(PyscalTestCase):

    def check(self, entity):
        collisions = pyscal.util.validateViews(entity, entity.sideId)
        if len(collisions) > 0:
            errString = 'Collisions detected.\nEntity type: %s\n%s' % (
                entity.compoundTypeName, '\n'.join([collision.description() for collision in collisions]))
            self.assert_(False, errString)

    def _testSummary(self):
        for entity in generateEntities(fw, 'Offline Trade Credit Summary', ('*Offline Product Type', '*')):
            entity.nextButton()
            self.check(entity)

    def testDetail(self):
        for entity in generateEntities(fw, 'Offline Trade Credit', ('*Offline Product Type', '*')):
            entity.nextButton()
            self.check(entity)

if __name__ == "__main__":
    PyscalTestProgram()
