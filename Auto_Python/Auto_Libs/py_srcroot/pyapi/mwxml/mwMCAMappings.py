""" MCA mappoings for SW_GetStaticData """
from mwXMLObject import XMLObject

class MCAMappings(XMLObject):
    root = 'MCAMappings'

    elements = ['PartyA',
                'PartyB',
                'Broker',
                'ProductType']

