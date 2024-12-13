entity = LoadEntity('Single Currency Interest Rate Swap')
entity['Currency'] = 'USD'
entity['Tenor'] = '1Y'
entity.nextButton()
entity['Direction A'] = 'Pay'
entity['Party A'] = pyscal.static_data.traderA.defaultLE.bic
entity['Party B'] = pyscal.static_data.traderB.defaultLE.bic
entity['Book ID'] = 'Book1'
entity['Fixed Rate' ] = 5.0
entity['Notional'] = 1000000
# Check if this entity is valid and if not, what are missing
# print entity.isValid(), entity.validate()
