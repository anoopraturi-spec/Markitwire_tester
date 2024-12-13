""" Cancellation Fee XML """
from mwXMLObject import XMLObject
from mwcancellationFee import *
from mwswBusinessConductDetails import *
from datetime import date

class cancellationFee2(cancellationFee):
    root = 'cancellationFee2'

class cancellation(XMLObject):
    root = 'cancellation'

    root_attributes = 'xmlns="http://www.fpml.org/2005/FpML-4-2" xmlns:dsig="http://www.w3.org/2000/09/xmldsig#" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.fpml.org/2005/FpML-4-2 Cancellation.xsd"'

    elements = [('cancellationFee', cancellationFee()),
                ('cancellationFee2', cancellationFee2()),
                'swCancellationType',
                'swNovationReporting',
                'swModificationTradeDate',
                'swModificationEffectiveDate',
                ('swBusinessConductDetails', swBusinessConductDetails())]

    defaults = { 'swModificationTradeDate': date.today(),
                 'swModificationEffectiveDate': date.today() }
