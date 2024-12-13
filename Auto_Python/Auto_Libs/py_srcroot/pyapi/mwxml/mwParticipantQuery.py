""" Participant Query XML """
from mwXMLObject import XMLObject


class LegalEntity(XMLObject):
    root = 'LegalEntity'

    elements = ['LegalEntityBIC']


class ParticipantQuery(XMLObject):
    root = 'ParticipantQuery'

    elements = [('LegalEntity', LegalEntity())]
