# fx confirmation exception field repository
fx_confirmation_exception_fields = [
    # Internal Testing Field lookups:
    {'field_name': 'Message Id',                          'xpath': r'//fpml:header/fpml:messageId'},
    {'field_name': 'InReplyTo',                           'xpath': r'//fpml:header/fpml:inReplyTo'},
    {'field_name': 'SentBy',                              'xpath': r'//fpml:header/fpml:sentBy'},
    {'field_name': 'SendTo',                              'xpath': r'//fpml:header/fpml:sendTo'},
    {'field_name': 'sendTo_messageAddressScheme',         'xpath': r'//fpml:header/fpml:sendTo/@messageAddressScheme'},
    {'field_name': 'CopyTo',                              'xpath': r'//fpml:header/fpml:copyTo'},
    {'field_name': 'Reason Code',                         'xpath': r'//fpml:reason[1]/fpml:reasonCode'},
    {'field_name': 'Location',                            'xpath': r'//fpml:reason[1]/fpml:location'},
    {'field_name': 'Description',                         'xpath': r'//fpml:reason[1]/fpml:description'},
    {'field_name': 'Validation Rule Id',                  'xpath': r'//fpml:reason[1]/fpml:validationRuleId'},
    {'field_name': 'Additional Data Mime Type',           'xpath': r'//fpml:additionalData/fpml:mimeType'},
    {'field_name': 'Additional Data String',              'xpath': r'//fpml:additionalData/fpml:string'},
    {'field_name': 'CDATA Message Id',                    'xpath': r'will look up in actual product field repo'},
    {'field_name': 'CDATA tradeId_TradeRefNbr',           'xpath': r'will look up in actual product field repo'},
    {'field_name': 'CAUSE tradeId_TradeRefNbr',           'xpath': r'will look up in actual product field repo'},
]

# if fx product lookup fails it will default to this product
fx_default_product_fields = [
    {'field_name': 'Message Id',                          'xpath': r'//fpml:header/fpml:messageId'},
    {'field_name': 'InReplyTo',                           'xpath': r'//fpml:header/fpml:inReplyTo'},
    {'field_name': 'SentBy',                              'xpath': r'//fpml:header/fpml:sentBy'},
    {'field_name': 'SendTo',                              'xpath': r'//fpml:header/fpml:sendTo'},
    {'field_name': 'CopyTo',                              'xpath': r'//fpml:header/fpml:copyTo'},
    {'field_name': 'Status',                              'xpath': r'//fpml:status'},
    {'field_name': 'tradeId_TradeRefNbr',                 'xpath': r'//fpml:partyTradeIdentifier/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]'},
    {'field_name': 'assertedEvent_tradeId_TradeRefNbr',   'xpath': r'//fpml:assertedEvent/fpml:trade/fpml:tradeHeader/fpml:partyTradeIdentifier/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]'},
    {'field_name': 'proposedMatch_tradeId_TradeRefNbr',   'xpath': r'//fpml:proposedMatch/fpml:trade/fpml:tradeHeader/fpml:partyTradeIdentifier/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]'},
    {'field_name': 'allegedEvent_tradeId_TradeRefNbr',    'xpath': r'//fpml:allegedEvent/fpml:trade/fpml:tradeHeader/fpml:partyTradeIdentifier/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]'},
    {'field_name': 'Product Type',                        'xpath': r'//fpml:productType[@productTypeScheme="http://www.fpml.org/coding-scheme/product-type-simple"]'},
    {'field_name': 'isCorrection',                        'xpath': r'//fpml:isCorrection'},
    {'field_name': 'partyTradeIdentifier_partyReference', 'xpath': r'//fpml:partyTradeIdentifier/fpml:partyReference/@href'},
    {'field_name': 'Post Trade Effective Date',           'xpath': r'//fpml:effectiveDate'},
    # Cancellation
    {'field_name': 'cancellation_assertedEvent_tradeId_TradeRefNbr',    'xpath': r'//fpml:assertedEvent/fpml:withdrawal/fpml:partyTradeIdentifier/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]'},
    {'field_name': 'cancellation_proposedMatch_tradeId_TradeRefNbr',    'xpath': r'//fpml:proposedMatch/fpml:withdrawal/fpml:partyTradeIdentifier/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]'},
    {'field_name': 'cancellation_allegedEvent_tradeId_TradeRefNbr',     'xpath': r'//fpml:allegedEvent/fpml:withdrawal/fpml:partyTradeIdentifier/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]'},
    {'field_name': 'Transaction Type cancellation',                     'xpath': r'//fpml:withdrawal'},
    {'field_name': 'cancellation_tradeId_TradeRefNbr',                  'xpath': r'//fpml:withdrawal/fpml:partyTradeIdentifier/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]'},
    {'field_name': 'optionExercise_tradeId_TradeRefNbr',                'xpath': r'//fpml:optionExercise/fpml:tradeIdentifier/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]'},
    {'field_name': 'optionExercise_tradeId_TradeRefNbrSupplement',      'xpath': r'//fpml:optionExercise/fpml:tradeIdentifier/fpml:tradeId[@tradeIdScheme="TradeRefNbrSupplement"]'},

]
