import datetime

entity = LoadEntity('Single Currency Interest Rate Swap;1')
entity['Currency'] = 'BRL'
entity['Brazilian End Date'] = datetime.date.today() + datetime.timedelta(1)
entity.nextButton()

