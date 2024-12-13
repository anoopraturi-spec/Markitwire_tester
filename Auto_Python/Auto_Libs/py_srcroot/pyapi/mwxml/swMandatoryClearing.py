""" Mandatory clearing SWDML fragment """
from mwXMLObject import XMLObject

class swPartyExemption(XMLObject):
    root = 'swPartyExemption'

    elements = ['swPartyReference', 'swExemption']

class swMandatoryClearing(XMLObject):
    root = 'swMandatoryClearing'

    elements = ['swJurisdiction',
                'swSupervisoryBodyCategory',
                'swMandatoryClearingIndicator',
                ('swPartyExemption', swPartyExemption())]

    attributes = {'swSupervisoryBodyCategory': {'swSupervisoryBodyCategoryScheme': 'http://www.markitwire.com/spec/2012/coding-scheme/supervisory-body-category'}}
