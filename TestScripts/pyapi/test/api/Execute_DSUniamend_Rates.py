# Configure what trades to use and what users to use then run all tests
import os, inspect

cmd_folder = os.path.realpath(os.path.abspath(os.path.split(inspect.getfile( inspect.currentframe() ))[0]))
print cmd_folder

import site
site.addsitedir(os.path.join(cmd_folder, 'trades'))
site.addsitedir(os.path.join(cmd_folder, 'dealsink'))

import __builtin__
from Trades import rates_swdml as trades
from Trades import rates_clearingElig_swdml as clearingElig_trades
__builtin__.test_trades = trades
__builtin__.clearingElig_trades = clearingElig_trades

from DealSink_Uniamend import *

if __name__ in ['__main__']:
    main_test()


#FIXME: Turn on verbose?
