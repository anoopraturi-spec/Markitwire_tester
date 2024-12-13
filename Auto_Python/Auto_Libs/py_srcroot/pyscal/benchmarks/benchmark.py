import pyscal
import pyscal.factoryplus

fw = pyscal.factoryplus.FactoriesWrapper()

def Run(typeName, typeString, expression):
    fw.factories.typeFactory.CreateEntityTypeFromString(typeString, True)
    entity = pyscal.Entity(typeName, fw.factories)
    return entity, entity.evaluate(expression)

