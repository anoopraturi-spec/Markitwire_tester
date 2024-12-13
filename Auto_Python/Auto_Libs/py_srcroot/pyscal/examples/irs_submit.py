from pyscal.pyapi_bridge import sendTrade

import datetime

sendTrade(
   {'username': 'jk4', 'LE': 'BIC1', 'participant': 'Swapswire Limited'},
   {'username': 'jkr', 'LE': 'BIC6', 'participant': 'Russ Org'},
   'Single Currency Interest Rate Swap',
   [
       ('Currency', 'GBP'),
       ('Tenor',    '1y'),
   ],
   [
       ('Direction A', 'Pay'),
       ('Fixed Rate',  5.2),
       ('Notional',    1000000),
       ('Book ID',     'Book 1'),
   ],
   '<PrivateData/>',
   'irs trade sent from pyscal %s' % datetime.datetime.now()
   )
