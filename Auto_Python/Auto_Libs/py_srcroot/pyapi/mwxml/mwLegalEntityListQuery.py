""" Legal Entity List Query XML """
from mwXMLObject import XMLObject


class LegalEntityListQuery(XMLObject):
    root = 'LegalEntityListQuery'

    elements = ['ParticipantId']
