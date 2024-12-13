import _pyscal
import pyscal
import pyscal.factoryplus
import csv
import StringIO
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

# Allow creation of overflow attributes, since our example contains names not used elsewhere
pyscal.setCfg('PDF/AllowOverflowAttributes=y')

testEntityTypeStr = """
name: Test Entity Type;1
type: Product Type

string: Trader
{
!    prompt: Trader Name
    default: Joe Bloggs
}

string: LE
{
    default: MarkitWire
}

numeric: Total Notional
{
    default: 10000000
}

string: Commodity
{
    default: Bicycle Oil
}

string: Commodity Category
{
    default: Oil
}
"""

# The name of the CSV test file to output for use in tests
attributes = ['LE', 'Trader', 'Total Notional', 'Commodity', 'Commodity Category']
filteredAttributes = ['LE', 'Trader']
remainingAttributes = ['Total Notional', 'Commodity', 'Commodity Category']
entityAttributes = [ {'LE': 'McDonalds', 'Trader':'Ronald McDonald', 'Total Notional': '2.95', 'Commodity': 'Big Mac', 'Commodity Category':'Fast Food'},
                     {'LE': 'Burger King', 'Trader':'The King', 'Total Notional': '3.95', 'Commodity': 'Whopper', 'Commodity Category':'Fast Food'},
                     {'LE': 'KFC', 'Trader':'Colonel Sanders', 'Total Notional': '4.50', 'Commodity': 'Half Chicken', 'Commodity Category':'Fast Food'},
                     {'LE': 'Pizza Hut', 'Trader':'Pizza Head', 'Total Notional': '9.99', 'Commodity': 'Pizza', 'Commodity Category':'Fast Food'},
                     {'LE': 'Subway', 'Trader':'Sandwich Man', 'Total Notional': '5.95', 'Commodity': 'Sandwich', 'Commodity Category':'Fast Food'} ]
resultCSVFile     = [ ['Commodity', 'Commodity Category', 'LE', 'Total Notional', 'Trader' ],
                    ['Bicycle Oil', 'Oil', 'MarkitWire', '10000000.00', 'Joe Bloggs' ],
                    ['Big Mac', 'Fast Food', 'McDonalds', '2.95', 'Ronald McDonald' ],
                    ['Whopper', 'Fast Food', 'Burger King', '3.95', 'The King' ],
                    ['Half Chicken', 'Fast Food', 'KFC', '4.50', 'Colonel Sanders' ],
                    ['Pizza', 'Fast Food', 'Pizza Hut', '9.99', 'Pizza Head' ],
                    ['Sandwich', 'Fast Food', 'Subway', '5.95', 'Sandwich Man' ] ]
resultFilteredCSVFile     = [ ['Commodity', 'Commodity Category', 'Total Notional' ],
                            ['Bicycle Oil', 'Oil', '10000000.00' ],
                            ['Big Mac', 'Fast Food', '2.95' ],
                            ['Whopper', 'Fast Food', '3.95' ],
                            ['Half Chicken', 'Fast Food', '4.50' ],
                            ['Pizza', 'Fast Food', '9.99' ],
                            ['Sandwich', 'Fast Food', '5.95' ] ]

def createCsvFilter(attributesToRemove):
    vector = _pyscal.std_vector_string()
    for attribute in attributesToRemove:
        vector.append( attribute )
    return _pyscal.CsvFilter(vector)

def getCsvData(entityType, entities, attributesToRemove=[]):
    ostream = _pyscal.ostringstream()
    csvWrite = _pyscal.Csv( entityType, createCsvFilter( attributesToRemove ) )
    csvWrite.AddHeader( ostream )
    for entity in entities:
        csvWrite.AddEntity( ostream, entity.entity, entity.sideId )
    return ostream.str()

class TestCSVUtils(PyscalTestCase):
    """ Contains a set of utility methods used by the derived CSV test classes.  """

    entityNumber = 0

    def createDefaultEntity(self):
        """ Creates a entity from the 'Entity Type;1' overlay using the default value of attributes.  """
        self.entityNumber += 1
        typeName = 'Entity Type%i;1' % self.entityNumber
        fw.factories.typeFactory.CreateEntityTypeFromString(testEntityTypeStr.replace('Test Entity Type;1', typeName), True)
        entity = pyscal.Entity(typeName, fw.factories)
        return entity;

    def createEntityList(self):
        """
        Creates a list of entity of type 'Entity Type;1'.
        """
        entities = []
        entities.append( self.createDefaultEntity() ) # Create entity 1, just a plain vanilla default entity

        # Create entities using non defualt values
        for currentAttributes in entityAttributes:
            entity = self.createDefaultEntity()
            self.setEntityAttributes( entity, currentAttributes )
            entities.append( entity )
        return entities;

    def setEntityAttributes(self, entity, valuesToSet):
        """
        Sets the attributes of an entity from a given dictionary of values.
        """
        for attribute, value in valuesToSet.iteritems():
            entity.__setitem__( attribute, value)

    def checkCsvOutput(self, expectedResult, attributesToRemove=[]):
        entities = self.createEntityList()
        data = getCsvData( entities[0].entityType, entities , attributesToRemove )
        reader = csv.reader( StringIO.StringIO(data), dialect='excel' )
        for actualRow, expectedRow in zip( reader, expectedResult ):
            self.assertEqual( actualRow, expectedRow )

class TestCSV(TestCSVUtils):

    def testWritingCSVFile(self):
        self.checkCsvOutput(resultCSVFile)

    def testProductHeaders(self):
        errors = []
        for product in fw.getProductTypes():

            wrappedEntity = pyscal.Entity(product, fw.factories)
            data = getCsvData( wrappedEntity.entityType, entities=[])
            reader = csv.reader( StringIO.StringIO( data ), dialect='excel' )
            headers = reader.next()

            for header in set( headers ):
                headers.remove( header)
            if len( headers ) > 0:
                errors.append('%s has %s duplicate csv headers: %s' % (product, len( headers ), headers ))

        self.assertEqual( [], errors )

class TestCSVFilter(TestCSVUtils):

    def testCSVAttributeRemoval(self):
        """
        Check that a filter successfully removes attributes from the CSV output.
        """
        self.checkCsvOutput(resultFilteredCSVFile, filteredAttributes)

    def testCSVRemovalNonExsitantAttribute(self):
        """
        Check that a filter successfully removes attributes from the CSV output
        even when its attempting to remove non existant elements.
        """
        self.checkCsvOutput(resultFilteredCSVFile, filteredAttributes + ['Non Existant Attribute',])

if __name__ == "__main__":
    PyscalTestProgram()
