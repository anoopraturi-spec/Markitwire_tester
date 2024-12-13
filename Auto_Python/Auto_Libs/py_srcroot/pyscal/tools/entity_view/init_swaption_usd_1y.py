entity = LoadEntity('Swaption')
entity['Currency'] = 'USD'
entity['Tenor'] = '1Y'
entity['Option Expiration Tenor'] = '6m'
entity['Option Style'] = 'European'
entity['Option Type'] = 'Payers'
entity.nextButton()
entity['Direction A'] = 'Buy'
entity['Party A'] = pyscal.static_data.traderA.defaultLE.bic
entity['Party B'] = pyscal.static_data.traderB.defaultLE.bic
entity['Book ID'] = 'Book1'
entity['Strike' ] = 5.0
entity['Notional'] = 1000000
entity['Premium'] = 25
#entity['Option Settlement'] = 'Physical'
#entity['Contract State'] = 'Exercised-Physical'

