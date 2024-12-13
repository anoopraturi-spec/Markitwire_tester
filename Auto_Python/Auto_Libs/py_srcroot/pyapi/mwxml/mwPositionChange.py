""" Position Change XML """

from mwXMLObject import XMLObject
from mwsharedxml import *
from mwswBusinessConductDetails import *

class equityNotional(paymentAmount):
    root = 'equityNotional'

class newEquityNotional(paymentAmount):
    root = 'newEquityNotional'

class pricePerOption(paymentAmount):
    root = 'pricePerOption'

class price(paymentAmount):
    root = 'price'

class future(XMLObject):
    root = 'future'
    elements = ['maturity',
                'instrumentId',]

class positionChangeIndependentAmount(XMLObject):
    root = 'positionChangeIndependentAmount'
    elements = ['payerPartyReference',
                'receiverPartyReference',
                ('paymentAmount', paymentAmount())]

class deltaCross(XMLObject):
    root = 'deltaCross'
    elements = ['buyerPartyReference',
                'sellerPartyReference',
                ('future', future()),
                ('price', price()),
                'quantity',
                'delta',]

class terminationFee(XMLObject):
    root = 'terminationFee'
    elements = ['payerPartyReference',
                'receiverPartyReference',
                ('paymentAmount', paymentAmount()),
                'paymentDate',
                ('pricePerOption', pricePerOption())]

class positionChangeFee(XMLObject):
    root = 'positionChangeFee'
    elements = ['payerPartyReference',
                'receiverPartyReference',
                ('paymentAmount', paymentAmount()),
                'paymentDate',
                ('pricePerOption', pricePerOption())]

class equityPremium(XMLObject):
    root = 'equityPremium'
    elements = ['payerPartyReference',
                'receiverPartyReference',
                ('paymentAmount', paymentAmount()),
                'paymentDate',
                ('pricePerOption', pricePerOption())]

class equityOption(XMLObject):
    root = 'equityOption'
    elements = ['numberOfOptions',
                ('equityNotional', equityNotional()),
                'newNumberOfOptions',
                ('newEquityNotional', newEquityNotional()),
                ('equityPremium', equityPremium()),
                ('deltaCross', deltaCross())]

class varianceSwap(XMLObject):
    root = 'varianceSwap'
    elements = ['vegaNotionalAmount',
                ('equityNotional', equityNotional()),
                'newVegaNotionalAmount',
                ('newEquityNotional', newEquityNotional()),
                ('terminationFee', terminationFee()),
                ('deltaCross', deltaCross())]

class equitySwap(XMLObject):
    root = 'equitySwap'
    elements = ['effectiveDate',
                'numberOfUnits',
                ('equityNotional', equityNotional()),
                'newNumberOfUnits',
                ('newEquityNotional', newEquityNotional()),
                ('price', price()),
                'referencePrice',
                'referenceFXRate',
                ('positionChangeFee', positionChangeFee()),
                ('deltaCross', deltaCross())]

class equity(XMLObject):
    root = 'equity'
    elements = [('equityOption', equityOption()),
                ('equitySwap', equitySwap()),
                ('varianceSwap', varianceSwap())]

class PositionChange(XMLObject):
    root = 'PositionChange'
    root_attributes = 'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.fpml.org/2010/FpML-4-9 PositionChange.xsd" xmlns:dsig="http://www.w3.org/2000/09/xmldsig#"'

    elements = [('tradeDate', paymentDate()),
                ('effectiveDate', paymentDate()),
                'positionChangeType',
                'pcEntry',
                ('equity', equity()),
                ('positionChangeIndependentAmount', positionChangeIndependentAmount()),
                ('swBusinessConductDetails', swBusinessConductDetails())]

