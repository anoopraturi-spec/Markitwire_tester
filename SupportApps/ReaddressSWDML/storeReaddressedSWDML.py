""" A little script to readdress swdml files and save them """

import glob
from pyapi.util import *
from pyapi.swxml import ReaddressDirectDeal, Print

GlobalSessions = []
extension = '.xml.swdml.xml'

def main(sender, receiver, directory, destination):
    """ main executing function to log users in, readdress a deal and save updated SWDML """  

    def _buildTradeList(dir, extension):
        """ Build list of all trades in a dir """
        trades = []
        trades.extend(glob.glob(os.path.join(dir, '*' + extension)))
        return trades

    def _readdressAndSave(sender, receiver, trade, destination):
        """ Run a direct deal to completion """
        swdml = ReaddressDirectDeal(open(trade).read(), sender, receiver)
        path, name = os.path.split(trade)
        readdressedFile = os.path.join(destination, name)
        if not os.path.exists(destination):
            os.makedirs(destination)
        with open(readdressedFile, 'w+') as f:
            f.write(Print(swdml))
        return swdml
    
    try:
        senderpassword = sender
        receiverpassword = receiver
        sendersession = APITestSession()
        sendersession.Login(sender, senderpassword)
        GlobalSessions.append(sendersession)
        receiversession = APITestSession()
        receiversession.Login(receiver, receiverpassword)
        GlobalSessions.append(receiversession)
        for trade in _buildTradeList(directory, extension):
            swdml = _readdressAndSave(sendersession, receiversession, trade, destination)
    finally:
        for session in GlobalSessions:
            session.Logout()
            session.Disconnect()

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(usage = """ %prog [options] <Sender> <Receiver>""")

    parser.add_argument('-s', '--sender',
                      help = 'sender username. E.g. SWDWS001bankAdapi1')
    parser.add_argument('-r', '--receiver',
                      help = 'receiver username. E.g. SWDWS001bankBdapi1')
    parser.add_argument('-d', '--directory',
                      help = 'directory of trades to readdress. E.g. X:\Perforce\dev\sample_trades\valid\swdml\4.2\SingleCurrencyInterestRateSwap')
    parser.add_argument('-o', '--destination',
                      help = 'destination directory of trades once readdressed. E.g. X:\Perforce\dev\sample_trades\valid\swdml\4.2\SingleCurrencyInterestRateSwap\Readdressed')
    args = parser.parse_args()
    if args.sender and args.receiver:
        print "Using sender: " + args.sender
        print "Using receiver: " + args.receiver
        print "Using source directory: " + args.directory
        print "Using destination directory: " + args.destination
        main(args.sender, args.receiver, args.directory, args.destination)
    else:
        print "Please supply required usernames"
