entity = LoadEntity('CapFloor')
entity['Currency'] = 'USD'
entity['Tenor'] = '1Y'
entity['Option Type'] = 'Cap'
entity.nextButton()
entity['Direction A'] = 'Buy'
entity['Party A'] = pyscal.static_data.traderA.defaultLE.bic
entity['Party B'] = pyscal.static_data.traderB.defaultLE.bic
entity['Book ID'] = 'Book1'
entity['Notional'] = 1000000
entity['Premium'] = 100
entity['Strike'] = 100

#print entity.isValid(), entity.validate()
