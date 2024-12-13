""" Reporting Status Update XML """
from mwXMLObject import XMLObject

class deal(XMLObject):
    elements = [ 'dvh',
                 'reportTo',
                 'reportRegime',
                 'regulator',
                 'requestType',
                 'messageType',
                 'status',
                 'bicFrom',
                 'bicTo',
                 'idContext',
                 'idValue',
                 'reportType',
                 'transactionMode',
                 'transactionType',
                 'rcpESID',
                 'tradeFacet',
                 'initiatorESID',
                 'verificationStatus',
                 'eventId',
                 'errorMsg',
                 'externalErrorMsg' ]

class ReportingStatusUpdate(XMLObject):
    root = 'ReportingStatusUpdate'

    elements = [ ('deal', deal()),
                 'atomicUpdate']

