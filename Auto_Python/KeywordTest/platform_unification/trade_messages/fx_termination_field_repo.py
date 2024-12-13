# fx termination field repository
fx_termination_fields = [
    # Internal Testing Field lookups:
    {'field_name': 'Message Id',                          'xpath': r'//fpml:header/fpml:messageId'},
    {'field_name': 'InReplyTo',                           'xpath': r'//fpml:header/fpml:inReplyTo'},
    {'field_name': 'SentBy',                              'xpath': r'//fpml:header/fpml:sentBy'},
    {'field_name': 'SendTo',                              'xpath': r'//fpml:header/fpml:sendTo'},
    {'field_name': 'CopyTo',                              'xpath': r'//fpml:header/fpml:copyTo'},
    {'field_name': 'Status',                              'xpath': r'//fpml:status'},
    {'field_name': 'isCorrection',                        'xpath': r'//fpml:isCorrection'},
    {'field_name': 'Currency',                            'xpath': r'//fpml:termination/fpml:payment/fpml:paymentAmount/fpml:currency'},
    {'field_name': 'term_changeInNotional',               'xpath': r'//fpml:termination/fpml:changeInNotionalAmount'},
    {'field_name': 'term_changeInNotionalAmount',         'xpath': r'//fpml:termination/fpml:changeInNotionalAmount/fpml:amount'},
    {'field_name': 'term_outstandingNotional',            'xpath': r'//fpml:termination/fpml:outstandingNotionalAmount'},
    {'field_name': 'term_outstandingNotionalAmount',      'xpath': r'//fpml:termination/fpml:outstandingNotionalAmount/fpml:amount'},
    {'field_name': 'trade_reference',                     'xpath': r'//fpml:tradeIdentifier/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]'},
    {'field_name': 'termTradeIdentifier_partyReference',  'xpath': r'//fpml:tradeIdentifier/fpml:partyReference/@href'},
    {'field_name': 'partyTradeIdentifier_partyReference', 'xpath': r'//fpml:tradeIdentifier/fpml:partyReference/@href'},
    {'field_name': 'tradeId_TradeRefNbr',                 'xpath': r'//fpml:termination/fpml:tradeIdentifier/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]'},
    {'field_name': 'assertedEvent_tradeId_TradeRefNbr',   'xpath': r'//fpml:assertedEvent/fpml:termination/fpml:tradeIdentifier/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]'},
    {'field_name': 'proposedMatch_tradeId_TradeRefNbr',   'xpath': r'//fpml:proposedMatch/fpml:termination/fpml:tradeIdentifier/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]'},
    {'field_name': 'allegedEvent_tradeId_TradeRefNbr',    'xpath': r'//fpml:allegedEvent/fpml:termination/fpml:tradeIdentifier/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]'},
    {'field_name': 'term_allegedEvent_traderefnbr',       'xpath': r'//fpml:allegedEvent/fpml:termination/fpml:tradeIdentifier/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]'},
    {'field_name': 'term_assertedEvent_traderefnbr',      'xpath': r'//fpml:assertedEvent/fpml:termination/fpml:tradeIdentifier/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]'},
    {'field_name': 'term_proposedMatch_traderefnbr',      'xpath': r'//fpml:proposedMatch/fpml:termination/fpml:tradeIdentifier/fpml:tradeId[@tradeIdScheme="TradeRefNbr"]'}

]
