entity = LoadEntity('Equity Share Swap;1')

entity['Equity Name'] = 'PEPSIAMERICAS ORD'
entity['Equity RIC'] = 'PAS.N'
entity['Equity Exchange'] = 'NYS'
entity['Equity ISIN'] = ''
entity['Docs Type'] = 'Americas Master'
entity['Tenor'] =  '1y'
entity['Bullet Equity'] = False

entity.nextButton()

entity['Docs Sub Type'] = '2009 ISDA'
entity['Settlement Currency'] = 'CAD'
entity['DR Annex Type'] = 'Full'
