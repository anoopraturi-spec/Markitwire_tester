entity = LoadEntity('Equity Share Swap;1')

entity['Equity Name'] = 'ADDAX PETROLEUM CORPORATION ORD'
entity['Equity RIC'] = 'AXC.L'
entity['Equity Exchange'] = 'LSE'
entity['Equity ISIN'] = ''
entity['Docs Type'] = 'European Master'
entity['Default Docs Sub Type'] = "2009 ISDA"
entity['Master Confirm and Sub Type AB'] = " ; Private; 01 Sep 2009; 2009 ISDA; 19 Oct 2007; 2007 ISDA"
entity['Tenor'] =  '1y'
entity['Bullet Equity'] = False

entity.nextButton()

entity['Docs Sub Type'] = "2009 ISDA"
entity['Currency'] = "USD"
entity['Notional Currency'] = "GBP"
#entity['Contract State'] = 'PrimeBrokered'
