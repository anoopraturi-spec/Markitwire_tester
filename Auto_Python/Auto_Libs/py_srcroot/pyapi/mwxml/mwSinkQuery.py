""" Clearing XML """
from mwXMLObject import XMLObject

# Note sqPrivateData to distinguish from swPrivateData used in SinkUpdate.
# These can't share a common object because swPrivateDealSinkConfirmation and swBatchId are reversed :(
class sqPrivateData(XMLObject):
        elements = ['swPrivateProcessState',
                    'swPrivateBookingState',
                    'swPrivateTradeId',
                    'swPrivateDealSinkConfirmation',
                    'swBatchId',
                    'swPrivatePendingPTI']

class SinkQuery(XMLObject):
    root = 'SinkQuery'

    elements = ['ActivityStartDate',
                'ActivityEndDate',
                'NonDeliverable',
                'ClientClearing',
                'ExpiryOptionStartDate',
                'ExpiryOptionEndDate',
                'ContractState',
                'AllVersions',
                'tradeId',
                'EndTradeId',
                'ExtendedInfo',
                'activityType',
                'ResultBatchSize',
                'TradeIdType',
                'USI',
                'USINamespace',
                'PriorUSI',
                'PriorUSINamespace',
                'NetUSI',
                'NetUSINamespace',
                'BlockUSI',
                'BlockUSINamespace',
                'swObligationToClear',
                ('swPrivateData', sqPrivateData())]
