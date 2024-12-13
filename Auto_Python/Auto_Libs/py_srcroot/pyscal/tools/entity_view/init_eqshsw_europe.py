entity = LoadEntity('Equity Share Swap;1')

entity['Equity Name'] = 'ADDAX PETROLEUM CORPORATION ORD'
entity['Equity RIC'] = 'AXC.L'
entity['Equity Exchange'] = 'LSE'
entity['Equity ISIN'] = ''
entity['Docs Type'] = 'European Master'
entity['Tenor'] =  '1y'
entity['Bullet Equity'] = False

entity.nextButton()

entity['Contract State'] = 'PrimeBrokered'
