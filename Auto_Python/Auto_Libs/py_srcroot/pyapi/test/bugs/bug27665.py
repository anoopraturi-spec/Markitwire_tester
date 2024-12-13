"""API test script for Bug 27665"""

from pyapi.util import *
import swig_pyapi

header='Version,RecordType,Action,InternalTradeId,Book,ParticipantName,Users,Groups,MessageText,ShortFormInput,ProductType,ParticipantSupplement,ConditionPrecedentBondId,ConditionPrecedentBondMaturity,PartyAId,PartyBId,DirectionA,TradeDate,TradeId,StartDateTenor,EndDateTenor,FixedRate,Currency,Notional,StartDateDay,Tenor,StartDate,FirstFixedPeriodStartDate,FirstFloatPeriodStartDate,EndDate,FixedPaymentFreq,FloatPaymentFreq,FloatRollFreq,RollsType,RollDay,MonthEndRolls,FixedDayBasis,FloatDayBasis,FixedConvention,FloatConvention,FloatingRateIndex,IndexTenor1,LinearInterpolation,IndexTenor2,SpreadOverIndex,FirstFixingRate,FixingDaysOffset,FixingHolidayCentres,ResetInArrears,FirstFixingDifferent,FirstFixingDaysOffset,FirstFixingHolidayCentres,PaymentHolidayCentres,PaymentLag,RollHolidayCentres,AdjustFixedStartDate,AdjustFloatStartDate,AdjustFixedRollEnd,AdjustFixedFinalRollEnd,AdjustFloatFinalRollEnd,CompoundingMethod,CalculationPeriodDays,FraDiscounting,HasBreak,BreakOffsetFromSwap,BreakOverride,BreakCalculationMethod,BreakFirstDateTenor,BreakFrequency,BreakOptionA,BreakDate,BreakExpirationDate,BreakEarliestTime,BreakCalcAgentA,BreakExpiryTime,BreakLocation,BreakHolidayCentre,BreakSettlement,BreakValuationDate,BreakValuationTime,BreakSource,BreakReferenceBanks,BreakQuotation,ExchangeUnderlying,SwapSpread,BondId1,BondName1,BondAmount1,BondPrice1,BondId2,BondName2,BondAmount2,BondPrice2,StubAt,FixedStub,FloatStub,MasterAgreement,ManualConfirm,ExclFromClearing,NonStdSettlInst,AddPayDirectionA,AddPayReason,AddPayCurrency,AddPayAmount,AddPayDate,AddPayConvention,AddPayHolidays,AllocDirectionReversed,AllocBuyer,AllocSeller,AllocAmount,AllocIndependentAmount,AllocSalesCredit, AllocAddpayment1,AllocAddPayAmount1,AllocAddPayDirectionReversed1,AllocAddpayment2,AllocAddPayAmount2,AllocAddPayDirectionReversed2,'
data='1,Trade,amendedupdate,PJR_3,,Russ Org,PJRROPI1,,Test Message,false,Single Currency Interest Rate Swap,,,,BIC1,BIC6,Pay,13-Aug-2003,71986,,,0.0225,USD,10000001.6,,12M,15-Aug-2003,,,15-Aug-2004,1Y,3M,3M,Standard,15,false,ACT/360,ACT/360,MODF,MODF,USD-LIBOR-BBA,,,,0,,-2,GBLO,false,false,,,GBLO; USNY,0,GBLO; USNY,false,false,true,true,true,N,,,false,false,false,Adjusted,,,,,,,,,,,,,,,,,false,,,,,,,,,,Start,Short,Short,ISDA,false,false,false,,,,,,,,,,,,,,,,,,,,'

class TestBug27665(PyAPITestCase):

    community_id = 32
    users = {'session': 'bankAdapi1'}

    def testCSVToXML(self):
        # this should succeed. If it doesn't, someone has updated the trade dtd
        # without following the comment that says that MatchCSVHeaders.txt must
        # be updated in step.
        xml = self.session.CSVToXML(swig_pyapi.SW_XMLTYPE_TRADE_XML, '3.0', swig_pyapi.SW_CSV_FAMILY_MATCH, header, data)

if __name__ == "__main__":
    PyAPITestProgram()
