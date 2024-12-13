entity = LoadEntity('Equity Index Swap;1')

entity['Equity Name'] = 'FTSE 100 INDEX'
entity['Equity RIC'] = '.FTSE'
entity['Equity Exchange'] = 'LSE'
entity['Docs Type'] = 'European Master'
entity['Currency'] = 'GBP'
entity['Tenor'] =  '1y'

entity.nextButton()
entity['Docs Sub Type'] = '2005 ISDA'
entity['Final Price Indicator'] = True


