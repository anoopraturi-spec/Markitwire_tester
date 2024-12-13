""" Reporting status query XML """
from mwXMLObject import XMLObject

class deals(XMLObject):
    root = 'deals'
    elements = ['dvh', 'tradeId' ]

class ReportingStatusQuery(XMLObject):
    root = 'ReportingStatusQuery'

    elements = [('deals', deals()),
                'reportRegime',
                'regulator',
                'reportVenue',
                'reportId',
                'reportIdContext',
                'messageType',
                'queryType']

