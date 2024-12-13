""" Transfer Recipient XML """
from mwXMLObject import XMLObject

class TransferRecipient(XMLObject):
    root = 'TransferRecipient'

    elements = [ 'GroupId', 'UserId' ]

