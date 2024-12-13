entity = LoadEntity('Equity Share Swap;1')

entity['Equity Name'] = 'HONG LONG HLDGS ORD'
entity['Equity RIC'] = '1383.HK'
entity['Equity Exchange'] = 'HKG'
entity['Equity ISIN'] = 'KYG4594J1058'
entity['Docs Type'] = 'PanAsia Master'
entity['Default Docs Sub Type'] = "2009 ISDA"
entity['Master Confirm and Sub Type AB'] = "01 Jan 2009; 2009 ISDA"
entity['Tenor'] =  '1y'
entity['Bullet Equity'] = False

entity.nextButton()

entity['Docs Sub Type'] = "2009 ISDA"
entity['DR Annex Type'] = "Full"
#entity['Contract State'] = 'PrimeBrokered'
