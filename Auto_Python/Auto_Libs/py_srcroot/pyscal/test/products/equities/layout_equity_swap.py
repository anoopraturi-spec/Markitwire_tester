from layout import *

class Test_equity_swap(TestLayouts):
    def test_equity_swap(self):

        for entity in pyscal.util.generateEntities(g_entityFactory.fw, 'Equity (Index|Share) Swap', ('Docs Type', '*'), ('Tenor', ('1y',)), ('*Docs Sub Type', '*')):
            #print entity.compoundTypeName, entity['Docs Type'], entity['Docs Sub Type']

            collisions = self.checkCollisions(entity)
            if len(collisions) > 0:
                errString = 'Collisions detected.\nEntity type: %s\nDocs Sub Type: %s\n%s' % (
                    entity.compoundTypeName, entity['Docs Sub Type'], '\n'.join([collision.description() for collision in collisions]))
                self.assert_(False, errString)
            entity.purge()

if __name__ == "__main__":
    PyscalTestProgram()
