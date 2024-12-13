entity = LoadEntity('Equity Share Option;1')

import pyscal

entity['Docs Type'] = 'European Master'
entity['Docs Sub Type'] = '2007 ISDA'
entity.nextButton()
entity['Contract State'] = 'Amended'
entity['Amendment Reason'] = 'Corporate Action'
