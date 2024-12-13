entity = LoadEntity('Equity Index Swap;1')

entity['Equity Name'] = 'TAIWAN SE BANK & INSURANCE INDEX'
entity['Equity RIC'] = '.TFNI'
entity['Equity Exchange'] = 'TAI'
entity['Docs Type'] = 'AEJ Master'
entity['Tenor'] =  '1y'

entity.nextButton()
entity['Docs Sub Type'] = '2005 ISDA'
entity['Final Price Indicator'] = True
