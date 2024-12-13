""" Exit XML """
from mwXMLObject import XMLObject
from datetime import date


class Exit(XMLObject):
    root = 'Exit'

    elements = ['swModificationTradeDate',
                'swModificationEffectiveDate',
                'swExitReason',
                # TODO: swNovationReporting
                ]

    defaults = { 'swModificationTradeDate': date.today(),
                 'swModificationEffectiveDate': date.today() }
