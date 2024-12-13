""" Exercise XML """
from mwXMLObject import XMLObject
from mwsharedxml import swUniqueTransactionId
from datetime import date

# FIXME: incomplete

class swaptionExerciseReportingDetails(XMLObject):
    elements = ['swJurisdiction',
                ('swUniqueTransactionId', swUniqueTransactionId())]

class physicalExercise(XMLObject):
    elements = ['createAffirmReleaseSwap',
                'book',
                'firstFixingRate',
                ('swaptionExerciseReportingDetails', swaptionExerciseReportingDetails())]

class settlementPayment(XMLObject):
    elements = ['amount', 'amountCurrency', 'date', 'businessConvention', 'businessCenters']

class cashExercise(XMLObject):
    elements = ['settlementRate',
                ('settlementPayment', settlementPayment())]

class swaptionExerciseType(XMLObject):
    elements = [('physicalExercise', physicalExercise()),
                ('cashExercise', cashExercise())]

class Swaption(XMLObject):
    elements = [('swaptionExerciseType',swaptionExerciseType()), 'straddleType']

class PaymentAmount(XMLObject):
    elements = ['currency',
                'amount',
                'swIAPercentage']

class IndependentAmount(XMLObject):
    elements = ['payerPartyReference',
                'receiverPartyReference',
                'paymentAmount']

class EquityOptionExercise(XMLObject):
    elements = ['exerciseNumberOfOptions',
                'exerciseNumberOfShares',
                'remainingNumberOfOptions',
                'deltaCross',
                'swExercisePrice',
                'independentAmount']

class Equity(XMLObject):
    elements = ['exerciseType',
                ('equityOptionExercise', EquityOptionExercise())]

class Exercise(XMLObject):
    root = 'Exercise'
    elements = ['exerciseDate',
                ('Swaption', Swaption()),
                ('Equity', Equity())]

def _getExerciseParent(child, exDate):
    return Exercise(Swaption(swaptionExerciseType(child)), exerciseDate=exDate)

def GetPhysicalExerciseXml(session, oneStep=True, exDate=date.today(), firstFixingRate=None):
    if firstFixingRate is None:
        pe = physicalExercise(createAffirmReleaseSwap=oneStep, book=session.books[0])
    else:
        pe = physicalExercise(createAffirmReleaseSwap=oneStep, book=session.books[0], firstFixingRate=firstFixingRate)
    return _getExerciseParent(pe, exDate)

def GetCashExerciseXml(settlementRate='10', exDate=date.today()):
    ce = cashExercise(settlementRate=settlementRate)
    return _getExerciseParent(ce, exDate)

def GetEquityExerciseXml(exType, exNumOpt, remOpt, exDate):
    return Exercise(Equity(exerciseType=exType,
                           equityOptionExercise=EquityOptionExercise(exerciseNumberOfOptions=exNumOpt, remainingNumberOfOptions=remOpt)),
                    exerciseDate=exDate)

