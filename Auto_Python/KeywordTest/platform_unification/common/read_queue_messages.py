import re
import os
from core.logs import Logger, logged

base_path = r"\\filerc-wyn\robots\Unification\MQMessages\A1.qamaster.OUT.1"


@logged()
def read_output_messages(**kwargs):
    """
    Message format = messagetype__status__copyTo__inReplyTo__sentBy__sendTo__TradeRefNbr__36alphanumcode.xml
    """
    regex0 = "(confirmationstatus__)({st}__)".format(st=kwargs['status'])
    regex1 = "([A-z]{4}__)"
    regex2 = "([0-9a-z]{30}__)"
    regex3 = "(MarkitSERV__{pt}__)".format(pt=kwargs['sendTo'])
    #regex4 = "([0-9a-z]{40}__)"
    regex4 = "({refnbr}__)".format(refnbr=kwargs['tradeId_TradeRefNbr'])
    regex5 = "([0-9-a-z]{36})"

    rg = re.compile(regex0+regex1+regex2+regex3+regex4+regex5)
    for items in os.listdir(base_path):
        if re.match(rg, items):
            file_path = base_path + '\\' + items
            with open(file_path, 'rb') as r_obj:
                file_ = r_obj.read()
            r_obj.close()
            return file_


@logged()
def sample_check_messages():
    response_data = {'status':              'Alleged',
                     'sendTo':              'MSERV_PARTYB_10',
                     'tradeId_TradeRefNbr': '2cd2787b63e844fcab4bf9923abb231461770498'}
    r1 = read_output_messages(**response_data)
    print r1

    response_data = {'status':              'Unconfirmed',
                     'sendTo':              'MSERV_PARTYA_10',
                     'tradeId_TradeRefNbr': '2cd2787b63e844fcab4bf9923abb231461770498'}
    r2 = read_output_messages(**response_data)
    print r2

    response_data = {'status':              'Confirmed',
                     'sendTo':              'MSERV_PARTYA_10',
                     'tradeId_TradeRefNbr': '2cd2787b63e844fcab4bf9923abb231461770498'}
    r3 = read_output_messages(**response_data)
    print r3

if __name__ == '__main__':
    sample_check_messages()