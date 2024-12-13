import pyscal
import pyscal.factoryplus
import _pyscal

from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

def getHeaders(productType):
    ostream = _pyscal.ostringstream()
    csvWrite = _pyscal.Csv(productType, _pyscal.CsvFilter(_pyscal.std_vector_string()))
    csvWrite.AddHeader(ostream)
    return ostream.str().split(',')

class TestCsv(PyscalTestCase):

    def testAllProducts(self):

        errors = []
        for productType in fw.getProductTypes():
            entity = pyscal.Entity(productType, fw.factories)
            headers = getHeaders(entity.entityType)
            for header in set(headers):
                headers.remove(header)
            for header in headers:
                errors.append('Duplicate csv header "%s" in "%s"' % (header, productType))
        self.assertEqual([], errors)

if __name__ == "__main__":
    PyscalTestProgram()
