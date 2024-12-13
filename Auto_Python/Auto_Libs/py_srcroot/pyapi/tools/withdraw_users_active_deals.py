"""Withdraws all active deals of given user"""

import sys

from pyapi.util import GetSession
from pyapi.swxml import Parse, EvalXPath

def progress_decorator(msg):
    def decorator(fun):
        def wrapper(*args, **kwargs):
            print msg, args[-1]+'...',
            try:
                fun(*args, **kwargs)
            except Exception, e:
                print 'Failed:', str(e)
            else:
                print 'OK'
        return wrapper
    return decorator
    
@progress_decorator('Withdrawing brokered trade')
def withdraw_brokered(s, brokerId):
    s.DealWithdraw(brokerId)
    s.DealTerminate(brokerId)
    
@progress_decorator('Withdrawing dealer trade')
def withdraw_dealer(s, DVH):
    s.DealWithdraw(DVH)
    

def main():
    s = GetSession(sys.argv[1])
    for deal in EvalXPath(Parse(s.GetActiveDealInfo()), '//Deal'):
        brokerId, DVH = [EvalXPath(deal, k) for k in ('//BrokerTradeId', '//DealVersionHandle')]
        if brokerId:
            withdraw_brokered(s, brokerId[0].text)
        else:
            withdraw_dealer(s, DVH[0].text)


if __name__ == '__main__':
    main()
