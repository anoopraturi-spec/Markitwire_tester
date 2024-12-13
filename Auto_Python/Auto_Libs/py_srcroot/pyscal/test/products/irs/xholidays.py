import pyscal
import _pyscal
import pyscal.factoryplus
from pyscal.test import Checker

from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

# boolean flag for controlling how exhaustive the hc checking is
# True - linear in number of currencies
# False - quadratic, grows as square of number of currencies
really_cheap = False
cheap = True

# currencies ranked and with holiday centres
currency_details = [
    ('USD', 'USNY'),
    ('EUR', 'EUTA'),
    ('GBP', 'GBLO'),
    ('JPY', 'JPTO'),
    ('CHF', 'CHZU'),
    ('CAD', 'CATO'),
    ('AUD', 'AUSY'),
    ('SGD', 'SGSI'),
    ('HKD', 'HKHK'),
    ('NZD', 'NZWE;NZAU'),
    ('SEK', 'SEST'),
    ('DKK', 'DKCO'),
    ('NOK', 'NOOS'),
    ('PLN', 'PLWA'),
    ('CZK', 'CZPR'),
    ('HUF', 'HUBU'),
    ('MXN', 'MXMC'),
    ('RUB', 'RUMO'),
    ('TRY', 'TRIS'),
    ('ILS', 'ILTA'),
    ('ZAR', 'ZAJO'),
    ('SKK', 'SKBR'),
    ('CNY', 'CNBE'),
    ('IDR', 'IDJA'),
    ('INR', 'INMU'),
    ('KRW', 'KRSE'),
    ('MYR', 'MYKL'),
    ('THB', 'THBA'),
    ('PHP', 'PHMA'),
    ('TWD', 'TWTA'),
]

# non-deliverable currencies
# these do not HAVE to be non-deliverable
# but they CAN be and they are all non-deliverable by default
non_deliverables = set([
        'CNY',
        'IDR',
        'INR',
        'KRW',
        'MYR',
        'THB',
        'PHP',
        'TWD' ])

class Currency(object):

    def __init__(self, ccy, centres, rank):

        self.ccy = ccy
        self.centres = centres
        self.rank = rank

    def is_non_deliverable(self):

        return self.ccy in non_deliverables

class Currencies(object):

    def __init__(self, details):

        self.currencies = {}
        for i, (ccy, hcs) in enumerate(details):
            self.currencies[ccy] = Currency(ccy, set(hcs.split(';')), i)

        self.usd = self['USD']
        self.gbp = self['GBP']

    def __getitem__(self, ccy):

        return self.currencies[ccy]

    def settle_ccy(self, ccy):

        return ccy.ccy in non_deliverables and self.usd or ccy

    def settle_centres(self, ccy):

        return self.settle_ccy(ccy).centres

    def major_ccy(self, ccy1, ccy2):

        return ccy1.rank < ccy2.rank and ccy1 or ccy2


currencies = Currencies(currency_details)


#Handle GBLO. In general if a trade has at least on leg with a libor index we add the GBLO Holiday Centre. That said according to MWDEV-31373
# trades of USD vs [CNY, THB, TWD, MYR, INR, IDR, SGD, PHP, KRW, MXN, RUB] should be an exception to this rule.
def index_centres(ccy1, ccy2, index1, index2):
    hcs = set()

    if index1 and '-LIBOR-' in index1:
        hcs.add('GBLO')

    if index2 and '-LIBOR-' in index2:
        hcs.add('GBLO')

    if ccy1 == 'USD' and ccy2 in ['CNY', 'THB', 'TWD', 'MYR', 'INR', 'IDR', 'SGD', 'PHP', 'KRW', 'MXN', 'RUB']:
        hcs.discard('GBLO')

    if ccy2 == 'USD' and ccy1 in ['CNY', 'THB', 'TWD', 'MYR', 'INR', 'IDR', 'SGD', 'PHP', 'KRW', 'MXN', 'RUB']:
        hcs.discard('GBLO')

    return hcs


class EntityAsShouldBe(object):

    def __init__(self, ccy1, ccy2, index1, index2):

        self.ccy1 = currencies[ccy1]
        self.ccy2 = currencies[ccy2]
        self.index1 = index1
        self.index2 = index2

        self.major_ccy = currencies.major_ccy(self.ccy1, self.ccy2)
        self.major_centres = self.major_ccy.centres

        # for cancel 2
        self.minor_ccy = self.major_ccy == self.ccy1 and self.ccy2 or self.ccy1
        self.minor_centres = self.minor_ccy.centres

        self.non_deliv = self.ccy1.is_non_deliverable() and self.ccy2.is_non_deliverable()

        # one off payments and fees
        if self.non_deliv:
            self.one_off_ccy = currencies.usd
            self.one_off_centres = self.major_ccy.centres | usd.centres
        else:
            self.one_off_ccy = self.major_ccy
            self.one_off_centres = self.major_ccy.centres

        self.pay_hcs = self.ccy1.centres | self.ccy2.centres | index_centres(ccy1, ccy2, index1, index2) |  currencies.settle_centres(self.ccy1) | currencies.settle_centres(self.ccy2)

    def pay_centres(self): return self.pay_hcs
    def pay_centres2(self): return self.pay_hcs

    def roll_centres(self): return self.pay_hcs
    def roll_centres2(self): return self.pay_hcs

    def ia_ccy(self): return self.one_off_ccy.ccy
    def ia_centres(self): return self.one_off_centres

    def cancel_ccy(self): return self.one_off_ccy.ccy
    def cancel_centres(self): return self.one_off_centres

    def cancel_ccy2(self): return self.non_deliv and self.usd.ccy or self.minor_ccy.ccy
    def cancel_centres2(self):
        if self.non_deliv:
            return self.minor_centres | self.usd.centres
        else:
            return self.minor_centres

    def addl_ccy(self): return self.one_off_ccy.ccy
    def addl_centres(self): return self.one_off_centres

    def break_ccy(self): return self.one_off_ccy.ccy
    def break_centres(self):
        """Centres that you would want if ISDA not overriding


        In reality, this seems to be what ISDA does anyway (the spec is at isda.org) which is why
        we follow this behaviour."""

        return self.ccy1.centres | self.ccy2.centres | gblo

class EntityAsIs(object):

    def __init__(self, entity):

        self.entity = entity

        # set up independent amount
        entity['Independent Amount Required'] = True
        entity['Indep Amount Date Required'] = False
        entity['Indep Amount Date Required'] = True

        # set up cancellations
        entity['Cancellation Fee'] = True
        entity['Cancellation Fee 2'] = True
        # set up additional payments
        # additional payments
        for i in xrange(1,7):
            entity['Additional Payment %d' % i] = False
            entity['Additional Payment %d' % i] = True

        # breaks
        entity['Have Break'] = True

    def pay_centres(self): return S(self.entity['Payment Holiday Centres'])
    def pay_centres2(self): return S(self.entity['Payment Holiday Centres 2'])

    def roll_centres(self): return S(self.entity['Roll Holiday Centres'])
    def roll_centres2(self): return S(self.entity['Roll Holiday Centres 2'])

    def ia_ccy(self): return self.entity['Independent Amount Currency']
    def ia_centres(self): return S(self.entity['Independent Amount Holidays'])

    def cancel_ccy(self): return self.entity['Cancellation Fee Currency']
    def cancel_centres(self): return S(self.entity['Cancellation Fee Holidays'])

    def cancel_ccy2(self): return self.entity['Cancellation Fee 2 Currency']
    def cancel_centres2(self): return S(self.entity['Cancellation Fee 2 Holidays'])

    def addl_ccy(self, n):
        return self.entity["Add'l Payment %d Currency" % n]
    def addl_centres(self, n):
        return S(self.entity["Add'l Payment %d Holidays" %n])

    def break_ccy(self): return self.entity['Break Cash Settle Ccy']
    def break_centres(self): return S(self.entity['Break Holiday Centre'])


irs_cache = {}
xirs_cache = {}
xbswap_cache = {}

def S(l):
    l = isinstance(l, str) and [ s.strip() for s in l.split(';') ] or l
    return set(v for v in l if v != None)

def is_index_libor(index):
    return index and '-LIBOR-' in index

gblo = set(['GBLO'])
usny = set(['USNY'])

class Base(Checker):

    def __init__(self):

        self.irs_cache = irs_cache

    def test(self):

        for entity, ccy1, ccy2, index1, index2 in self.get_test_entities():

            have = EntityAsIs(entity)
            want = EntityAsShouldBe(ccy1, ccy2, index1, index2)

            self.assertEqual(have.pay_centres(), have.pay_centres2())
            self.assertEqual(have.pay_centres(), want.pay_centres())

            self.assertEqual(have.roll_centres(), have.roll_centres2())
            self.assertEqual(have.roll_centres(), want.roll_centres())

            self.assertEqual(have.ia_ccy(), want.ia_ccy())
            self.assertEqual(have.ia_centres(), want.ia_centres())

            self.assertEqual(have.cancel_ccy(), want.cancel_ccy())
            self.assertEqual(have.cancel_centres(), want.cancel_centres())

            self.assertEqual(have.cancel_ccy2(), want.cancel_ccy2())
            self.assertEqual(have.cancel_centres2(), want.cancel_centres2())

            for i in xrange(1,7):
                self.assertEqual(have.addl_ccy(i), want.addl_ccy())
                self.assertEqual(have.addl_centres(i), want.addl_centres())

            is_isda = entity.evaluate(
                'ListContains("{Break Defaults Currency Pair}", "%s") or ListContains("{Break Defaults Currency Pair}", "%s")' % (ccy1+ccy2, ccy2+ccy1))

            self.assertEqual(have.break_ccy(), want.break_ccy())
            if not is_isda:
                self.assertEqual(have.break_centres(), want.break_centres())

    def testIrsBehaviour(self):

        for entity, ccy1, ccy2, index1, index2 in self.get_test_entities():
            self.check_irs_based_behaviour(entity, ccy1, ccy2, index1, index2)

    def check_irs_based_behaviour(self, entity, ccy1, ccy2, index1, index2):

        def get_irs(ccy):

            irs_cache = self.irs_cache
            if ccy in irs_cache:
                return irs_cache[ccy]

            irs = pyscal.Entity('Single Currency Interest Rate Swap;1', fw.factories)
            irs['Currency'] = ccy
            irs['Tenor'] = '1y'
            irs.nextButton()
            irs_cache[ccy] = irs
            return irs

        def check_fixing_side(irs, fhc, first_fhc):

            def ih(attr):
                return S(irs[attr])

            # fixing
            irs_fhc = ih('Fixing Holiday Centres')
            irs_first_fhc = ih('First Fixing Holiday Centres')

            self.assertEqual(fhc, irs_fhc)
            self.assertEqual(first_fhc, irs_first_fhc)

        irs1 = get_irs(ccy1)
        irs2 = get_irs(ccy2)

        def h(attr):
            return S(entity[attr])

        if index1:
            irs1['Floating Rate Index'] = index1
            fhc = h('Fixing Holiday Centres')
            first_fhc = h('First Fixing Holiday Centres')
            check_fixing_side(irs1, fhc, first_fhc)

        irs2['Floating Rate Index'] = index2
        fhc = h('Fixing Holiday Centres 2')
        first_fhc = h('First Fixing Holiday Centres 2')
        check_fixing_side(irs2, fhc, first_fhc)

        def check_valuation_side(irs, vdhc):

            irs_vdhc = S(irs['Valuation Date Holiday Centres'])
            self.assertEqual(vdhc, irs_vdhc)

        # non-deliverable valuation date hcs

        nd1, nd2 = entity['Non Deliverable'], entity['Non Deliverable 2']

        if nd1:
            vdhc = h('Valuation Date Holiday Centres')
            check_valuation_side(irs1, vdhc)

        if nd2:
            vdhc = h('Valuation Date Hol Centres 2')
            check_valuation_side(irs2, vdhc)

    def get_test_entities(self):

        for ccy1, ccy2 in self.get_currency_pairs():
            entity = self.get_entity(ccy1, ccy2)
            for index1, index2 in self.get_indexes(entity):

                if index1:
                    entity['Floating Rate Index'] = index1
                entity['Floating Rate Index 2'] = index2

                yield (entity, ccy1, ccy2, index1, index2)

    def get_entity(self, ccy1, ccy2):

        if (ccy1, ccy2) in self.cache:
            entity = self.cache[(ccy1, ccy2)]
        else:
            entity = self.cache[(ccy1, ccy2)] = self.create_entity(ccy1, ccy2)

        return entity

    def get_indexes(self, entity):
        for index1 in self.get_ccy1_indexes(entity):
            for index2 in self.get_ccy2_indexes(entity):
                yield (index1, index2)

    def get_currency_pairs(self):

        currencies = self.get_currencies()

        if really_cheap:
            currencies = [ 'CAD', 'AUD' ]

        if cheap:
            for i in xrange(len(currencies)):
                yield (currencies[i], currencies[i-1])
        else:
            for ccy1 in currencies:
                for ccy2 in currencies:
                    if ccy1 != ccy2:
                        yield (ccy1, ccy2)

    def get_currencies(self):

        entity = self.get_entity('CAD', 'AUD')
        return sorted(entity.getValidValuesForAttribute('Currency'))

    def is_non_deliverable(self, entity):
        return entity.IsNonDeliverable()

    def get_ccy2_indexes(self, entity):

        all_indexes = entity.getValidValuesForAttribute('Floating Rate Index 2')
        ccy = entity['Currency 2']

        def is_valid(index, ccy):
            return entity.evaluate('ListData("{Floating Rate Indexes}", "%s") == "%s"' % (index, ccy))

        return (i for i in all_indexes if is_valid(i, ccy))

    def create_entity(self, ccy1, ccy2):
        raise NotImplementedError

    def get_ccy1_indexes(self, entity):
        raise NotImplementedError

class XIRS(PyscalTestCase, Base):

    def __init__(self, name):

        self.cache = irs_cache
        PyscalTestCase.__init__(self, name)
        Base.__init__(self)

    def create_entity(self, ccy1, ccy2):

        entity = pyscal.Entity('Cross Currency IRS;1', fw.factories)

        entity['Currency'] = ccy1
        entity['Currency 2'] = ccy2
        entity['Tenor'] = '1y'

        entity.nextButton()

        return entity


    def get_ccy1_indexes(self, entity):

        return [ None ]

class XBSWAP(PyscalTestCase, Base):

    def __init__(self, name):

        self.cache = xbswap_cache
        PyscalTestCase.__init__(self, name)
        Base.__init__(self)

    def create_entity(self, ccy1, ccy2):

        entity = pyscal.Entity('Cross Currency Basis Swap;1', fw.factories)

        entity['Currency'] = ccy1
        entity['Currency 2'] = ccy2
        entity['Tenor'] = '1y'

        entity.nextButton()

        return entity

    def get_ccy1_indexes(self, entity):

        all_indexes = entity.getValidValuesForAttribute('Floating Rate Index')
        ccy = entity['Currency']

        def is_valid(index, ccy):
            return entity.evaluate('ListData("{Floating Rate Indexes}", "%s") == "%s"' % (index, ccy))

        return (i for i in all_indexes if is_valid(i, ccy))


if __name__ == '__main__':
    PyscalTestProgram()
