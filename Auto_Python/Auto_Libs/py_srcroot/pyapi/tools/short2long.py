
"""Convert short form swdml to long form, using pyapi"""


def process(sender, receiver, options, filename):

    from pyapi.util import APITestSession
    from pyapi.swxml import ReaddressDirectDeal

    def login_session(username, password=None):
        if password is None:
            password = username

        session = APITestSession(verbose=options.verbose)
        session.Login(username, password)
        return session

    sender = login_session(sender, options.sender_password)
    receiver = login_session(receiver, options.receiver_password)

    short_form = open(filename).read()
    if not options.no_readdress:
        short_form = ReaddressDirectDeal(short_form, sender, receiver)
    long_form = sender.GetLongFromShortSWDML(short_form, receiver)

    print long_form

if __name__ == "__main__":

    from optparse import OptionParser

    parser = OptionParser(usage='Usage:\n\t %prog [options] sender receiver filename', description=__doc__)

    parser.add_option('--sender-password', dest='sender_password', help='Password for sender. Defaults to username')
    parser.add_option('--receiver-password', dest='receiver_password', help='Password for receiver. Defaults to username')
    parser.add_option('--no-readdress', action='store_true', dest='no_readdress')
    parser.add_option('-v', '--verbose', action='store_true', dest='verbose', help='Verbose output')

    (options, args) = parser.parse_args()
    if len(args) != 3:
        parser.error("Not enough arguments given")

    process(args[0], args[1], options, args[2])
