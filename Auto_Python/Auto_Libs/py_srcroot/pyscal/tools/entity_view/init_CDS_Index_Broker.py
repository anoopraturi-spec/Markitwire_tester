import pyscal.factoryplus
fw = pyscal.factoryplus.FactoriesWrapper()

entity = LoadEntity('CDS Index', factories, groupId=swGroup)
entity['Index Name'] = 'Foo'
entity['Index Series'] = 10
entity.nextButton()

