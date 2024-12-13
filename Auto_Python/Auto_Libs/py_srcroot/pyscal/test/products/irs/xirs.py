import pyscal
import _pyscal
import pyscal.factoryplus
from pyscal.test import Checker

import datetime
import itertools
import time
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

def l(a):
    """pooscal array presentation method"""

    vs = isinstance(a, str) and [ s.strip() for s in a.split(';') ] or a

    return sorted(v for v in vs if v != None)

def createEntity(currency = 'GBP', currency2 = 'USD', tenor = '1y'):

    entity = pyscal.Entity('Cross Currency IRS;1', fw.factories)

    entity['Currency'] =  currency
    entity['Currency 2'] = currency2
    entity['Tenor'] = tenor

    entity.nextButton()

    return entity

class Base(Checker):

    def createEntity(self, **args):

        self.entity = createEntity(**args)
        return self.entity

        # ccy1,ccy2,index,rollholidaycentre
isda_holiday_text="""\
CAD,USD,USD-LIBOR-BBA,GBLO;USNY;CATO
USD,CAD,CAD-BA-CDOR,USNY;CATO
USD,CAD,CAD-LIBOR-BBA,GBLO;USNY;CATO
MXN,USD,USD-LIBOR-BBA,GBLO;MXMC;USNY
USD,MXN,MXN-TIIE-Banxico,MXMC;USNY
CHF,EUR,EUR-EURIBOR-Reuters,EUTA;CHZU
CHF,EUR,EUR-LIBOR-BBA,GBLO;EUTA;CHZU
EUR,CHF,CHF-LIBOR-BBA,GBLO;EUTA;CHZU
CHF,PLN,PLN-WIBOR-WIBO,PLWA;CHZU
PLN,CHF,CHF-LIBOR-BBA,GBLO;PLWA;CHZU
CHF,USD,USD-LIBOR-BBA,GBLO;USNY;CHZU
USD,CHF,CHF-LIBOR-BBA,GBLO;USNY;CHZU
CZK,EUR,EUR-EURIBOR-Reuters,CZPR;EUTA
CZK,EUR,EUR-LIBOR-BBA,GBLO;CZPR;EUTA
EUR,CZK,CZK-PRIBOR-PRBO,CZPR;EUTA
CZK,USD,USD-LIBOR-BBA,GBLO;USNY;CZPR
USD,CZK,CZK-PRIBOR-PRBO,USNY;CZPR
DKK,EUR,EUR-EURIBOR-Reuters,DKCO;EUTA
DKK,EUR,EUR-LIBOR-BBA,DKCO;GBLO;EUTA
EUR,DKK,DKK-CIBOR-DKNA13,DKCO;EUTA
EUR,DKK,DKK-CIBOR2-DKNA13,DKCO;EUTA
DKK,USD,USD-LIBOR-BBA,DKCO;GBLO;USNY
USD,DKK,DKK-CIBOR-DKNA13,DKCO;USNY
USD,DKK,DKK-CIBOR2-DKNA13,DKCO;USNY
EUR,USD,USD-LIBOR-BBA,GBLO;USNY;EUTA
USD,EUR,EUR-EURIBOR-Reuters,USNY;EUTA
USD,EUR,EUR-LIBOR-BBA,GBLO;USNY;EUTA
GBP,EUR,EUR-EURIBOR-Reuters,GBLO;EUTA
GBP,EUR,EUR-LIBOR-BBA,GBLO;EUTA
EUR,GBP,GBP-LIBOR-BBA,GBLO;EUTA
GBP,USD,USD-LIBOR-BBA,GBLO;USNY
USD,GBP,GBP-LIBOR-BBA,GBLO;USNY
HUF,EUR,EUR-EURIBOR-Reuters,HUBU;EUTA
HUF,EUR,EUR-LIBOR-BBA,HUBU;GBLO;EUTA
EUR,HUF,HUF-BUBOR-Reuters,HUBU;EUTA
HUF,USD,USD-LIBOR-BBA,HUBU;GBLO;USNY
USD,HUF,HUF-BUBOR-Reuters,HUBU;USNY
NOK,EUR,EUR-EURIBOR-Reuters,NOOS;EUTA
NOK,EUR,EUR-LIBOR-BBA,GBLO;NOOS;EUTA
EUR,NOK,NOK-NIBOR-NIBR,NOOS;EUTA
NOK,USD,USD-LIBOR-BBA,GBLO;USNY;NOOS
USD,NOK,NOK-NIBOR-NIBR,USNY;NOOS
PLN,EUR,EUR-EURIBOR-Reuters,EUTA;PLWA
PLN,EUR,EUR-LIBOR-BBA,GBLO;EUTA;PLWA
EUR,PLN,PLN-WIBOR-WIBO,EUTA;PLWA
PLN,USD,USD-LIBOR-BBA,GBLO;USNY;PLWA
USD,PLN,PLN-WIBOR-WIBO,USNY;PLWA
SEK,EUR,EUR-EURIBOR-Reuters,SEST;EUTA
SEK,EUR,EUR-LIBOR-BBA,GBLO;SEST;EUTA
EUR,SEK,SEK-STIBOR-SIDE,SEST;EUTA
TRY,EUR,EUR-EURIBOR-Reuters,TRIS;EUTA
TRY,EUR,EUR-LIBOR-BBA,TRIS;GBLO;EUTA
EUR,TRY,TRY-TRYIBOR-Reuters,TRIS;EUTA
TRY,USD,USD-LIBOR-BBA,TRIS;GBLO;USNY
USD,TRY,TRY-TRYIBOR-Reuters,TRIS;USNY
ZAR,EUR,EUR-EURIBOR-Reuters,ZAJO;EUTA
ZAR,EUR,EUR-LIBOR-BBA,ZAJO;GBLO;EUTA
EUR,ZAR,ZAR-JIBAR-SAFEX,ZAJO;EUTA
ZAR,USD,USD-LIBOR-BBA,ZAJO;GBLO;USNY
USD,ZAR,ZAR-JIBAR-SAFEX,ZAJO;USNY
AUD,USD,USD-LIBOR-BBA,GBLO;USNY;AUSY
USD,AUD,AUD-BBR-BBSW,USNY;AUSY
USD,AUD,AUD-LIBOR-BBA,GBLO;USNY;AUSY
HKD,EUR,EUR-EURIBOR-Reuters,HKHK;EUTA
HKD,EUR,EUR-LIBOR-BBA,HKHK;EUTA;GBLO
EUR,HKD,HKD-HIBOR-HKAB,HKHK;EUTA
EUR,HKD,HKD-HIBOR-HIBOR=,HKHK;EUTA
HKD,GBP,GBP-LIBOR-BBA,HKHK;GBLO
GBP,HKD,HKD-HIBOR-HKAB,HKHK;GBLO
GBP,HKD,HKD-HIBOR-HIBOR=,HKHK;GBLO
HKD,USD,USD-LIBOR-BBA,HKHK;GBLO;USNY
USD,HKD,HKD-HIBOR-HKAB,HKHK;USNY
USD,HKD,HKD-HIBOR-HIBOR=,HKHK;USNY
JPY,EUR,EUR-EURIBOR-Reuters,EUTA;JPTO
JPY,EUR,EUR-LIBOR-BBA,GBLO;EUTA;JPTO
EUR,JPY,JPY-LIBOR-BBA,GBLO;EUTA;JPTO
EUR,JPY,JPY-TIBOR-TIBM (5 Banks),EUTA;JPTO
EUR,JPY,JPY-TIBOR-TIBM (10 Banks),EUTA;JPTO
EUR,JPY,JPY-TIBOR-ZTIBOR,EUTA;JPTO
JPY,USD,USD-LIBOR-BBA,GBLO;USNY;JPTO
USD,JPY,JPY-LIBOR-BBA,GBLO;USNY;JPTO
USD,JPY,JPY-TIBOR-TIBM (5 Banks),USNY;JPTO
USD,JPY,JPY-TIBOR-TIBM (10 Banks),USNY;JPTO
USD,JPY,JPY-TIBOR-ZTIBOR,USNY;JPTO
NZD,USD,USD-LIBOR-BBA,NZAU;GBLO;USNY;NZWE
USD,NZD,NZD-BBR-FRA,NZAU;USNY;NZWE
SGD,GBP,GBP-LIBOR-BBA,GBLO;SGSI
GBP,SGD,SGD-SOR-Reuters,GBLO;SGSI
SGD,USD,USD-LIBOR-BBA,GBLO;USNY;SGSI
USD,SGD,SGD-SOR-Reuters,USNY;SGSI"""

def make_isda_array(s):

    return (tuple(t.split(',') for t in s.split('\n')))

isda_holidays = make_isda_array(isda_holiday_text)

# The Class below was used whilst trying to work out rules for holiday centres
# It was half code for doing empirical checking of what we had already and
# half code for testing if rules of thumb were consistent with the system as was
# There is now a pretty straightforward set of rules and these are covered by xholidays.py
# So commenting out the class below for now. Might need to refer to it again if there is
# subsequent holiday centre work.

# class XIRSHolidays(PyscalTestCase, Base):

#     def generateHolidayDefaults(self):
#         """A method to run when you want to create values for holiday defaults as are.

#         This can be a useful starting point for working out how a product (in this case xirs, but could easily adjust for other products) behaves.

#         The currencies are ISDA currency pairs specified in the ISDA matrix in
#         docs/Rates/CrossCurrencyIRS/Bug19556_XCCY_FixedFloat/Analysis/TradeMappingSpecs/Cross-Currency-Settlement-Matrix-06-Aug-2010.pdf
# """

#         currencyPairs = """\
# CAD	USD
# MXN	USD
# CHF	EUR
# CHF	PLN
# CHF	USD
# CZK	EUR
# CZK	USD
# DKK	EUR
# DKK	USD
# EUR	USD
# GBP	EUR
# GBP	USD
# HUF	EUR
# HUF	USD
# NOK	EUR
# NOK	USD
# PLN	EUR
# PLN	USD
# SEK	EUR
# TRY	EUR
# TRY	USD
# ZAR	EUR
# ZAR	USD
# AUD	USD
# HKD	EUR
# HKD	GBP
# HKD	USD
# JPY	EUR
# JPY	USD
# NZD	USD
# SGD	GBP
# SGD	USD"""

#         entity = self.createEntity()
#         all_indexes = entity.getValidValuesForAttribute("Floating Rate Index 2")

#         def get_valid_indexes(ccy):

#             def is_valid(index, ccy):
#                 return entity.evaluate('ListData("{Floating Rate Indexes}", "%s") == "%s"' % (index, ccy))

#             return (i for i in all_indexes if is_valid(i, ccy))

#         print 'Ccy 1|Ccy 2|Index|Roll Holiday Centres|Payment Holiday Centres|Break Holiday Centres|Fixing Holiday Centres|First Fixing Holiday Centres'

#         def make_array(s):

#             return (tuple(t.split() for t in s.split('\n')))

#         for xccy1, xccy2 in make_array(currencyPairs):

#             for ccy1, ccy2 in (xccy1, xccy2), (xccy2, xccy1):
#                 entity = self.createEntity(currency = ccy1, currency2 = ccy2)

#                 for index in get_valid_indexes(ccy2):

#                     entity['Floating Rate Index 2'] = index
#                     rhc = entity['Roll Holiday Centres']
#                     phc = entity['Payment Holiday Centres']
#                     fhc2 = entity['Fixing Holiday Centres 2']
#                     entity['Have Break'] = True
#                     bhc = entity['Break Holiday Centre']

#                     first_fhc2 = entity['First Fixing Holiday Centres 2']

#                     t = (ccy1, ccy2, index, rhc, phc, bhc, fhc2, first_fhc2)
#                     t = tuple(';'.join(l(x)) for x in t)

#                     format_str = "|".join(["%s"]*len(t))
#                     print format_str % t

#     def check(self, cache, ccy1, ccy2, index, expectedRhc):

#         def check(hc1, hc2, break_hc = False):

#             hc1, hc2 =  sorted(l(hc1)), sorted(l(hc2))

#             if break_hc:
#                 # the expected needs grooming to add GBLO unless it is
#                 # EURHKD

#                 hc2 = set(hc2)

#                 if (ccy1, ccy2) in [ ('EUR', 'HKD'), ('HKD', 'EUR') ]:
#                     if 'GBLO' in hc2:
#                         hc2.remove('GBLO')
#                 else:
#                     hc2.add('GBLO')

#                 hc2 = sorted(hc2)

#             self.assertEqual(hc1, hc2)

#         entity = cache.get_value(ccy1, ccy2)

#         entity['Floating Rate Index 2'] = index

#         rhc = entity['Roll Holiday Centres']
#         rhc2 = entity['Roll Holiday Centres 2']

#         check(rhc, expectedRhc)
#         check(rhc, rhc2)

#         phc = entity['Payment Holiday Centres']
#         phc2 = entity['Payment Holiday Centres 2']

#         check(phc, expectedRhc)
#         check(phc, phc2)

#         entity['Have Break'] = True
#         bhc = entity['Break Holiday Centre']

#         # bhc is basically rhc + GBLO
#         # the only exception to this is HKD/EUR

#         check(bhc, expectedRhc, break_hc = True)

#     def testIsda(self):

#         class Cache(object):

#             def __init__(self):

#                 self.value = None

#             def get_value(self, currency, currency2):

#                 if self.value:
#                     ccy1 = self.value['Currency']
#                     ccy2 = self.value['Currency 2']
#                     if (ccy1, ccy2) == (currency, currency2):
#                         return self.value

#                 self.value = createEntity(currency, currency2)
#                 return self.value

#         cache = Cache()

#         for ccy1, ccy2, index, expectedRhc in isda_holidays:
#             self.check(cache, ccy1, ccy2, index, expectedRhc)

#     def non_deliv(self, entity):

#         return entity['Non Deliverable'] or entity['Non Deliverable 2']

#     def sometimesTestNonIsda(self):
#         """This is a test that is too expensive to run the whole time.

#         It looks at the non-isda (MTM) pairs and decides if their holiday centres is reasonably constructed from irs defaults."""

#         isda_pairs = set((ccy1, ccy2) for (ccy1, ccy2, index, expectedRhc) in isda_holidays)

#         # what are the currencies we need to test
#         entity = self.createEntity()
#         currencies = entity.getValidValuesForAttribute('Currency')

#         # for each currency, get the irs
#         class IrsHC(object):

#             def __init__(self, test, currency):

#                 ind = lhs and 'Floating Rate Index' or 'Floating Rate Index 2'
#                 fhc = lhs and 'Fixing Holiday Centres' or 'Fixing Holiday Centres 2'
#                 ffhc = lhs and 'First Fixing Holiday Centres' or 'First Fixing Holiday Centres 2'
#                 self.test = test
#                 self.currency = irs['Currency']
#                 self.index = irs[ind]
#                 self.roll = l(irs['Roll Holiday Centres'])
#                 self.pay = l(irs['Payment Holiday Centres'])
#                 self.breakhc = l(irs['Break Holiday Centre'])
#                 self.fixing = l(irs[fhc])
#                 self.first_fixing = l(irs[ffhc])

#             def write(self):

#                 def s(a):
#                     return ';'.join(a)

#                 vals = [
#                     self.currency,
#                     self.index,
#                     s(self.roll),
#                     s(self.pay),
#                     s(self.breakhc),
#                     s(self.fixing),
#                     s(self.first_fixing) ]

#                 print '|'.join(v if v!=None else '' for v in vals)

#         ccy_irs = {}

#         def get_irs(currency):

#             if currency in ccy_irs:
#                 return ccy_irs[currency]

#             irs = pyscal.Entity('Single Currency Interest Rate Swap;1', fw.factories)
#             irs['Currency'] = currency
#             irs['Tenor'] = '1y'
#             irs.nextButton()

#             irs['Have Break'] = True

#             ccy_irs[currency] = irs

#             return irs

#         def get_indexes(xirs):

#             all_indexes = xirs.getValidValuesForAttribute("Floating Rate Index 2")
#             def is_valid(index, ccy):
#                 return xirs.evaluate('ListData("{Floating Rate Indexes}", "%s") == "%s"' % (index, ccy))
#             ccy2 = xirs['Currency 2']
#             return (i for i in all_indexes if is_valid(i, ccy2))

#         def check(xirs):

#             def s(hc):
#                 return set(l(hc))

#             ccy1 = xirs['Currency']
#             ccy2 = xirs['Currency 2']
#             irs1 = get_irs(ccy1)
#             irs2 = get_irs(ccy2)
#             index = irs2['Floating Rate Index']

#             print ccy1, ccy2, index

#             xirs['Floating Rate Index 2'] = index

#             def joint(v):
#                 return s(irs1[v]) | s(irs2[v])

#             # roll tests
#             print 'non deliv: ', xirs.IsNonDeliverable()
#             roll = s(xirs['Roll Holiday Centres'])
#             roll2 = s(xirs['Roll Holiday Centres 2'])

#             print 'roll: ', roll
#             print 'roll2: ', roll2
#             self.assertEqual(roll, roll2)
#             predicted_roll = joint('Roll Holiday Centres')

#             if self.non_deliv(xirs):
#                 settlement_hol = xirs['Settlement Holiday']
#                 predicted_roll.add(settlement_hol)

#             if '-LIBOR-' in irs1['Floating Rate Index'] and ccy1 != 'GBP':
#                 if 'GBLO' in predicted_roll:
#                     predicted_roll.remove('GBLO')
#             if '-LIBOR-' in index:
#                 predicted_roll.add('GBLO')

#             self.assertEqual(roll, predicted_roll)

#             # payment centre tests
#             pay = s(xirs['Payment Holiday Centres'])
#             pay2 = s(xirs['Payment Holiday Centres 2'])

#             self.assertEqual(pay, pay2)
#             self.assertEqual(pay, roll)

#             # fixing checks
#             fixing_ccy2 = s(irs2['Fixing Holiday Centres'])
#             fixing = s(xirs['Fixing Holiday Centres 2'])
#             first_fixing = s(xirs['First Fixing Holiday Centres 2'])

#             self.assertEqual(fixing, fixing_ccy2)
#             if ccy2 != 'USD':
#                 self.assertEqual(fixing, first_fixing)

#             # break check
#             xirs['Have Break'] = True
#             breakhc = s(xirs['Break Holiday Centre'])

#             #expected_break = set(pay)
#             expected_break = s(xirs.HolidayDefaultsFirstLeg()) | s(xirs.HolidayDefaultsSecondLeg())
#             gblo_exceptions = set([
#                     'CNYUSD',
#                     'IDRUSD',
#                     'INRUSD',
#                     'KRWUSD',
#                     'PHPUSD',
#                     'THBUSD',
#                     'TWDUSD',
#                     'CNYEUR',
#                     'HKDEUR',
#                     'SGDEUR' ])

#             if ccy1+ccy2 in gblo_exceptions or ccy2+ccy1 in gblo_exceptions:
#                 if 'GBLO' in expected_break:
#                     print 'removing gblo'
#                     expected_break.remove('GBLO')
#             else:
#                 print 'adding gblo'
#                 expected_break.add('GBLO')

#             if xirs.IsNonDeliverable() and ccy1 != 'USD' and ccy2 != 'USD' and 'USNY' in expected_break:
#                 expected_break.remove('USNY')

#             print 'break: ', breakhc
#             print 'expected: ', expected_break

#             # we have some known exceptions where explicitly
#             # define non-standard defaults. see XC IRS Break Defaults include
#             break_exceptions = [ ('EUR', 'SKK'), ('EUR', 'CNY'), ('EUR', 'TRY'), ('EUR', 'ZAR') ]
#             if (ccy1, ccy2) not in break_exceptions and (ccy2, ccy1) not in break_exceptions:
#                 self.assertEqual(breakhc, expected_break)


#             # addl payment checks
#             for x in xrange(1,7):
#                 on = "Additional Payment %d" % x
#                 hols ="Add'l Payment %d Holidays" % x
#                 xirs[on] = True
#                 aphc = s(xirs[hols])
#                 self.assertEqual(aphc, pay)

#         def skip(ccy1, ccy2):

#             return False
#             # the currencies have GBLO in roll holiday centres - they have
#             # a LIBOR index, so plausible
#             # however, CHF has a libor index but does not have GBLO
#             #if ccy == 'JPY':
#             #    return True

#             # the following fail because they have USNY in their roll and pay defaults
#             # see develop/dev/irs_defaults.log
#             # for non-deliverables the roll and payment holiday centres should
#             # contain the settlement currency

#             #nds  = set(['CNY', 'IDR', 'MYR', 'PHP', 'THB', 'KRW', 'TWD'])

#             #if ccy1 in nds or ccy2 in nds:
#             #    return True

#             # the following are not considered ISDA in the spec we used for 8.0.1
#             # but satisfy IsMTMPair()
#             #semi_isda = [ 'CHFDKK', 'AUDEUR', 'AUDNZD', 'CADEUR', 'CHFSEK', 'EURNZD' ]
#             #semi_isda1 = [ (cp[0:3], cp[3:6]) for cp in semi_isda ]
#             #semi_isda2 = [ (c2, c1) for (c1, c2) in semi_isda1 ]
#             #if (ccy1, ccy2) in semi_isda1 + semi_isda2:
#             #    return True


#         def tmp_skip(ccy, ccy2):
#             """To work through currencies a bit more quickly"""
#             return False

#             #v = ccy < 'CNY' or ccy >= 'CNY' and ccy2 <= ccy or ccy == 'CNY' and ccy2 < 'KRW'
#             #v = ccy2 <= ccy

#             #if v:
#             #    print 'skip: ', ccy, ccy2
#             #return v

#         for currency in currencies:
#             for currency2 in currencies:
#                 if currency == currency2:
#                     continue

#                 if (currency, currency2) in isda_pairs:
#                     continue

#                 # exception list
#                 if skip(currency, currency2):
#                     continue
#                 if tmp_skip(currency, currency2):
#                     continue
#                 xirs = createEntity(currency, currency2)
#                 if not self.non_deliv(xirs):
#                     continue
#                 check(xirs)

class XIRS(PyscalTestCase, Base):

    def testNotional2Clean(self):

        entity = self.createEntity()

        # fixed side
        entity['Direction A'] = 'Pay'
        entity['Notional'] = 1000000

        # float side
        entity['Notional 2'] = 2000000
        self.checkClean('Notional 2')

    def testOverlaysAreGettingApplied(self):

        """Check that the USD 2 overlay is getting pulled in.

        Floating Rate Index 2 is used as the name of a list.
        The list only gets pulled in with the overlays so this is a good way of ensuring that the overlay mechanism has kicked off.

        So in this case below there should be a list called 'USD-LIBOR-BBA' and it includes tenors (used in Designated Maturity 2)."""
        ulb = 'USD-LIBOR-BBA'
        entity = self.createEntity()
        entity['Floating Rate Index 2'] = ulb
        self.check('Has Float Maturities 2', True)
        self.assert_(entity.evaluate("""ListContains("{"+ {Floating Rate Index 2} + "}", '11m')"""))

    def maybeTestRolls(self):

        entity = self.createEntity(currency = 'EUR', currency2 = 'USD', tenor = '108m')

        entity['Floating Rate Index 2'] = 'USD-LIBOR-BBA'
        entity['Rolls Type'] = 'Standard'
        entity['Trade Date'] = '25-Jan-2011'
        entity['Start Date'] = '27-Jan-2011'
        entity['Stub At'] = 'End'
        entity['Float Roll Freq 2'] = '3m'
        self.check('Roll Day', '27')

        print entity['Float Roll Periods 2']
        print entity.SI_IndexTenors2()
        print entity['Interp Index Tenors 2']
        print 'linear interpolation? ', entity['Linear Interpolation 2']
        self.checkEnabled('Linear Interpolation 2')

    def testCurrencyReadOnly(self):
        """Bug 43530"""

        entity = self.createEntity()

        currencies = entity.getValidValuesForAttribute("Currency")

        for i, currency in enumerate(currencies):

            currency2 = currencies[i-1]
            entity = self.createEntity(
                currency = currency,
                currency2 = currency2)

            self.checkNotEnabled("Currency")

    def testFixedStartDate(self):
        """Bug 43535"""

        xirs = self.createEntity(tenor = '1y')
        irs = pyscal.Entity('Single Currency Interest Rate Swap;1', fw.factories)

        irs['Currency'] =  'GBP'
        irs['Tenor'] = '1y'

        irs.nextButton()

        for e in xirs, irs:
            e['Trade Date'] = datetime.date(2011, 3, 23)
            e['Start Date'] = e['Trade Date']
            e['Fixed Payment Freq'] = '6m'

        def checkSomeAttributes():
            for v in 'Fixed Payment Periods', 'Fixed Payment Freq', 'Month End Rolls', 'Stub At', '1st Fixed Period Start Date', 'Adj 1st Fixed Period Start', 'Derived Fixed Start Date':
                self.assertEqual(irs[v], xirs[v])
                self.entity = irs
                self.checkClean(v)
                self.entity = xirs
                self.checkClean(v)

        checkSomeAttributes()

        for e in irs, xirs:
            e['1st Fixed Period Start Date'] = datetime.date(2011, 3, 1)

        checkSomeAttributes()

        self.check('Has Stub', True)
        self.check('Has Any Stub', True)

        self.checkInformation('Start Date', 'Fixed Start Date')

    def testBreakCashSettleCcy(self):

        ccy_centres = [
          ('GBP', 'CNY', 'GBP'),
          ('CNY', 'GBP', 'GBP'),
          ('GBP', 'ILS', 'GBP'),
          ('ILS', 'GBP', 'GBP'),
          ('CNY', 'INR', 'USD'),
          ('ILS', 'CNY', 'ILS')
          ]

        for ccy, ccy2, ccy3  in ccy_centres:
            entity = self.createEntity(currency = ccy, currency2 = ccy2)
            self.check('Break Cash Settle Ccy', ccy3)



        ccy_centres_non_del = [
          ('INR', 'CNY', 'CNY'), # this needs checking but right according to current spec
          ('INR', 'GBP', 'GBP'),
      ]

        for ccy, ccy2, ccy3  in ccy_centres_non_del:
            entity = self.createEntity(currency = ccy, currency2 = ccy2)
            entity["Non Deliverable"] = False
            self.check('Break Cash Settle Ccy', ccy3)


        ccy_centres_non_del_2 = [
          ('CNY', 'INR', 'CNY'), # modified because test was trying to set an
        ]

        for ccy, ccy2, ccy3  in ccy_centres_non_del_2:
            entity = self.createEntity(currency = ccy, currency2 = ccy2)
            self.check('Break Cash Settle Ccy', 'USD')
            entity["Non Deliverable 2"] = False
            self.check('Break Cash Settle Ccy', ccy3)

    def testSettlementRateOption(self):

        ccy = [('KRW', 'INR', 'KRW.KFTC18/KRW02', 'INR.RBIB/INR01')]

        for ccy, ccy2, sr1, sr2 in ccy:
            entity = self.createEntity(currency = ccy, currency2 = ccy2)
            self.check('Settlement Rate Option', sr1)
            self.check('Settlement Rate Option 2', sr2)

    def testBreakSettlementDefault(self):
        """Bug 43536
        Looks like breaking because pulling in JPY defaults.
        """

        ccy_pairs = [
            ('GBP', 'USD'),
            ('JPY', 'PLN'),
            ('JPY', 'USD'),
            ('USD', 'JPY') ]

        tenor = '1y'

        for ccy, ccy2 in ccy_pairs:

            xirs = self.createEntity(currency = ccy, currency2 = ccy2, tenor = tenor)
            ccbs = pyscal.Entity('Cross Currency Basis Swap;1', fw.factories)
            ccbs['Currency'] = ccy
            ccbs['Currency 2'] = ccy2
            ccbs['Tenor'] = '1y'
            ccbs.nextButton()

            self.assertEqual(xirs['Break Settlement'], ccbs['Break Settlement'])

    def testInitialNotionalForMTM(self):


        entity = self.createEntity(currency = 'GBP', currency2 = 'USD')

        self.assert_(entity.IsMTMPair())

        self.check('Mark To Market', True)

        self.check('Variable Notional 2', 'Variable')
        self.checkRelevant('Variable Notional 2')
        self.checkNotEnabled('Notional 2')
        self.checkEnabled('Initial Notional 2')
        entity['Initial Notional 2'] = 1000000

        entity['Mark To Market'] = False
        self.checkMandatory('Notional 2')
        self.checkNotEnabled('Initial Notional 2')
        entity['Notional 2'] = 2000000
        # check that value is forgotten after toggle back and forth
        entity['Mark To Market'] = True
        self.check('Initial Notional 2', None)

        entity['Mark To Market'] = True
        self.check('Notional 2', None)

    def testRollTypeNotEnabled(self):

        entity = self.createEntity()
        self.checkNotEnabled('Rolls Type')

    def testAcrossCurrencies(self):
        """Bundle some expensive tests together."""

        def checkFixedDayBasisHasDefaults(entity):

            fdb = entity['Fixed Day Basis']
            fdbDefault = entity.evaluate('DefaultValue({Fixed Day Basis})')

            self.assert_(fdb)
            self.assert_(fdbDefault)

        def checkNonDeliverableDefaults(entity):

            # taken from spec
            # list of currencies which can be non-deliverable
            # if non_deliv[ccy] then the currency can also be delivered
            non_deliv = {
                'INR': True,
                'CNY': True,
                'MYR': False,
                'PHP': False,
                'IDR': True,
                'KRW': True,
                'TWD': True,
                'THB': True
                }

            ccy1 = entity['Currency']
            ccy2 = entity['Currency 2']

            nd1 = entity['Non Deliverable']
            nd2 = entity['Non Deliverable 2']

            def check(ccy, nd):
                ccy = entity[ccy]
                is_non_deliv = entity[nd]

                self.assertEqual(is_non_deliv, ccy in non_deliv)

                if ccy in non_deliv:
                    self.checkEnabled(nd, non_deliv[ccy])

                else:
                    self.checkEnabled(nd, False)

            check('Currency', 'Non Deliverable')
            check('Currency 2', 'Non Deliverable 2')

        entity = self.createEntity()

        currencies = entity.getValidValuesForAttribute("Currency")

        for i, currency in enumerate(currencies):

            currency2 = currencies[i-1]
            entity = self.createEntity(
                currency = currency,
                currency2 = currency2)

            checkFixedDayBasisHasDefaults(entity)
            checkNonDeliverableDefaults(entity)

if __name__ == '__main__':
    PyscalTestProgram()
