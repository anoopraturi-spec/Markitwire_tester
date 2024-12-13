#! /usr/bin/env python

"""Tests the behaviour of OIS LIBOR Basis Swap. It also tests that options available only for OIS Libors
        do not affect normal Basis Swaps.
"""

from _pyscal import *
from pyscal.util import *
from pyscal import *
import pyscal.factoryplus
from pyscal.test import PyscalTestProgram, PyscalTestCase

fw = pyscal.factoryplus.FactoriesWrapper()

class TestMWDEV31588(PyscalTestCase):
    #--------------------------------------------------------
    # ALL tests are called from this routine
    def testBug22511(self):
        ois_indices = [("EUR","EUR-EONIA-OIS-COMPOUND"), ("GBP","GBP-WMBA-SONIA-COMPOUND"), \
                       ("GBP","GBP-WMBA-RONIA-COMPOUND"), ("JPY","JPY-TONA-OIS-COMPOUND"), \
                       ("USD","USD-Federal Funds-H.15-OIS-COMPOUND"), \
                       ("AUD", "AUD-AONIA-OIS-COMPOUND")]
        for (currency,index) in ois_indices:
            self.ois_libor_test(1, '6m', currency, index) #Leg , tenor, currency, index
            self.ois_libor_test(1, '1y', currency, index)
            self.ois_libor_test(2, '6m', currency, index)
            self.ois_libor_test(2, '1y', currency, index)

    #--------------------------------------------------------
    #Make sure that 1T is never available for the non-OIS leg
    def non_ois_test(self, entity, name_table):
        entity[name_table.float_payment_freq] = '1t'
        error_message = u'1t is not a valid Float Payment Freq{0} value for this index.'
        error_message = error_message.format(name_table.suffix)
        hasFailed =  reduce(lambda x,y: x or y, map(lambda x: error_message in x, entity.errors(name_table.float_payment_freq, ES_Error)))
        self.assertEqual(hasFailed,True)

        entity[name_table.float_roll_freq] = '1t'
        error_message = u'1t is not a valid Float Roll Freq{0} value for this index.'
        error_message = error_message.format(name_table.suffix)
        hasFailed =  reduce(lambda x,y: x or y, map(lambda x: error_message in x, entity.errors(name_table.float_roll_freq, ES_Error)))
        self.assertEqual(hasFailed,True)

        error_message = u'1t is not a valid Float Reset Freq{0} value for this index.'
        error_message = error_message.format(name_table.suffix)
        hasFailed =  reduce(lambda x,y: x or y, map(lambda x: error_message in x, entity.errors(name_table.float_reset_freq, ES_Error)))
        self.assertEqual(hasFailed,True)

    #--------------------------------------------------------
    #Check that the tested fields are defaulted properly after we set an OIS index
    def ois_libor_defaulting_test(self, entity, name_table):
        self.assertEqual(entity[name_table.averaging_method], 'N')
        self.assertEqual(entity[name_table.compounding_method],'N')
        self.assertEqual(entity[name_table.designated_maturity],None)
        self.assertEqual(entity[name_table.reset_in_arrears],True)
        self.assertEqual(entity[name_table.spread_over_index], 0)
        self.assertEqual(entity[name_table.first_fixing_rate], None)

    #--------------------------------------------------------
    #Check that Payment,Roll and Reset Frequencies are driven by the 'designated maturity' of the other leg
    #for standard freqs of 'designated maturity'/ For non-standard freqs of designated maturity we will default to the frequency of the ois index
    def ois_libor_freq_test(self, entity, name_table):
        tenor = entity['Tenor']
        index_freq = 'unset'
        if tenor == '1y':
            index_freq = '1y'
            maturity_range = ['1m','3m','6m','1y']
        elif tenor == '6m':
            index_freq = '1t'
            maturity_range = ['1m','3m','6m']
        else:
            raise Exception("Unexpected frequency")

        for maturity in maturity_range: #standard freqs
            entity[name_table.opposite_leg_designated_maturity] = maturity
            self.assertEqual(entity[name_table.float_payment_freq], maturity)
            self.assertEqual(entity[name_table.float_roll_freq], maturity)
            self.assertEqual(entity[name_table.float_reset_freq], maturity)

        entity[name_table.opposite_leg_designated_maturity] = '2m' #non-standard freq
        self.assertEqual(entity[name_table.float_payment_freq], index_freq)
        self.assertEqual(entity[name_table.float_roll_freq], index_freq)
        self.assertEqual(entity[name_table.float_reset_freq], index_freq)

    #--------------------------------------------------------
    #Make sure that 1T is always available for the OIS leg and propagates properly
    def ois_lebor_1T_available(self, entity, name_table):
        entity[name_table.float_payment_freq] = '1t'
        self.assertEqual(entity[name_table.float_roll_freq], '1t')
        self.assertEqual(entity[name_table.float_reset_freq], '1t')
        hasFailed = len(entity.errors(name_table.float_payment_freq, ES_Error)) != 0\
        or                   len(entity.errors(name_table.float_roll_freq, ES_Error)) != 0\
        or           len(entity.errors(name_table.float_reset_freq, ES_Error)) != 0
        self.assertEqual(hasFailed,False)

    #--------------------------------------------------------
    #Attribute names must have the suffix " 2" if they belong to the second leg
    def make_attribute_names(self, leg):
        suffix = (leg == 2 and ' 2' or '')
        opposite_leg_suffix = (leg == 1 and ' 2' or '')
        class NameTable(object):
            pass
        nt = NameTable()
        nt.averaging_method = "Averaging Method" + suffix
        nt.compounding_method = "Compounding Method" + suffix
        nt.designated_maturity = "Designated Maturity" + suffix
        nt.opposite_leg_designated_maturity = "Designated Maturity" + opposite_leg_suffix
        nt.reset_in_arrears = "Reset In Arrears" + suffix
        nt.spread_over_index = "Spread Over Index" + suffix
        nt.first_fixing_rate = "Init 1st Fixing Rate" + suffix
        nt.float_payment_freq = "Float Payment Freq" + suffix
        nt.float_roll_freq = "Float Roll Freq" + suffix
        nt.float_reset_freq = "Float Reset Freq" + suffix
        nt.ois_flag = (leg==1 and "OIS Index 1" or "OIS Index 2")
        nt.index = 'Floating Rate Index' + suffix
        nt.leg = unicode(leg)
        nt.suffix = suffix
        return nt


     #--------------------------------------------------------
     # This is the main test routine. Will test both OIS and non-OIS legs,
    def ois_libor_test(self, leg, tenor, currency, index):
        #create an attribute name table depending on leg
        nt = self.make_attribute_names(leg)

        #Initialize Entity
        entity = Entity('Single Currency Basis Swap;1', fw.factories)
        entity['Currency'] = currency
        entity['Tenor'] = tenor
        entity['Start Date'] = '01 Sep 2012'

        #Check the non-ois behaviour before we set the entity to an ois index
        self.non_ois_test(entity, nt)

        #Default the entity to some wrong values for OIS indexes
        entity[nt.averaging_method] = 'W'
        entity[nt.compounding_method] = 'F'
        entity[nt.designated_maturity] = '3m'
        entity[nt.reset_in_arrears] = False
        entity[nt.first_fixing_rate] = 0.02

        #Set the index to OIS
        entity[nt.index] = index

        #Check that the index is recognized as OIS
        self.assertEqual(entity[nt.ois_flag], True)

        #Make the OIS tests
        self.ois_libor_defaulting_test(entity, nt)
        self.ois_libor_freq_test(entity, nt)
        self.ois_lebor_1T_available(entity, nt)


if __name__ == "__main__":
    PyscalTestProgram()

