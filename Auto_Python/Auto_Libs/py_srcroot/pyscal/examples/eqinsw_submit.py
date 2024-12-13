from pyscal.pyapi_bridge import sendTrade

import datetime

sendTrade(
    {'username': 'jk4', 'LE': 'BIC1', 'participant': 'Swapswire Limited'},
    {'username': 'jkr', 'LE': 'BIC6', 'participant': 'Russ Org'},
    'Equity Index Swap',
    (
        ('Currency', 'KRW'),
        ('Tenor', '1y'),
        ('Equity RIC', '.KS200'),
        ('Docs Type', 'AEJ Master'),
        ('Equity Exchange', 'KSC'),
        ('Equity Name', 'KOREA SE KOSPI 200 INDEX'),
    ),
    (
        ('Book ID', 'Book 1'),
        ('Direction A', 'Pay'),
        ('Docs Sub Type', '2005 ISDA'),
        ('Master Confirmation Date', datetime.date(9999, 1, 1)),
        ('Equity Holiday Centre', 'KSC'),
        ('Equity Notional', 1000000.0),
        ('Number Of Shares', 20),
    ),
    '<PrivateData><swTradingBookId>Book 1</swTradingBookId></PrivateData>',
    'equity index swap trade sent from pyscal %s' % datetime.datetime.now()
    )
