__author__ = 'Stephen.Swannell'

import unittest

from fx.fx_products import get_standard_product_name, get_standard_product_code


class FXProductTest(unittest.TestCase):
    def test_get_standard_product_name(self):
        self.assertEqual(get_standard_product_name('fxdigitaloption'), 'fxdigitaloption')

    def test_get_standard_product_code(self):
        self.assertEqual(get_standard_product_code('fxdigitaloption'), 'fxdo')


if __name__ == '__main__':
    unittest.main()