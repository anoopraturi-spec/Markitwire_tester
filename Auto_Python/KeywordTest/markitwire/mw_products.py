import os
from core import utils

class Products(object):
    """ A class for converting between MarkitWire product names. """

    def __init__(self, base_path):
        product_path = os.path.join(base_path, 'SupportFiles\\Products')

        self.notification_name = utils.load_csv_as_dictionary(os.path.join(product_path,
                                                                           'ProductNotificationName.csv'))

        self.broker_notification_name = utils.load_csv_as_dictionary(os.path.join(product_path,
                                                                                  'ProductBrokerNotificationName.csv'))

        self.short_code = utils.load_csv_as_dictionary(os.path.join(product_path, 'ProductShortName.csv'))

        self.blotter_name = utils.load_csv_as_dictionary(os.path.join(product_path, 'ProductBlotterName.csv'))

        self.OR_product = utils.load_csv_as_dictionary(os.path.join(product_path, 'ProductORName.csv'))

        self.standard_name = utils.load_csv_as_dictionary(os.path.join(product_path, 'ProductLookup.csv'))

        self.permission_name = utils.load_csv_as_dictionary(os.path.join(product_path, 'ProductPermissionName.csv'))

    def get_notification_name(self, product):
        """ Convert to the MarkitWire notification name. """

        product = self.get_standard_product_name(product)
        
        return self.notification_name[product.lower()]

    def get_broker_notification_name(self, product):
        """ Convert to the MarkitWire broker notification name. """

        product = self.get_standard_product_name(product)
        
        return self.broker_notification_name[product.lower()]

    def get_short_code(self, product):
        """ Convert to the MarkitWire short product name. """

        product = self.get_standard_product_name(product)
        
        return self.short_code[product.lower()]

    def get_blotter_column_name(self, product):
        """ Convert to the MarkitWire blotter name. """

        product = self.get_standard_product_name(product)
        
        return self.blotter_name[product.lower()]

    def get_or_product_name(self, product):
        """ Convert to the MarkitWire object repository name. """

        product = self.get_standard_product_name(product)
        
        return self.OR_product[product.lower()]

    def get_standard_product_name(self, product):
        """ Convert to the MarkitWire permission name. """

        return self.standard_name[product.lower()]

    def get_permission_name(self, product):
        """ Convert to the MarkitWire standard name. """

        product = self.get_standard_product_name(product)

        return self.permission_name[product.lower()]

    def is_swap_matched(self, product):
        """ Returns if the product is swap matched. """

        return product in ['ESS', 'EIS']
    
    def is_equity_product(self, product):
        """ Return if the product is in the equity asset class. """
        
        product = self.get_short_code(product)
        
        return product in ['ESO', 'EIO', 'ESS', 'EIS', 'IDS', 'SDS', 'IVS', 'SVS', 'SVO', 'IVO', 'DVS', 'EIVOS']
        
    def is_repo_product(self, product):
        """ Return if the product is in the equity asset class. """
        
        product = self.get_short_code(product)
        
        return product in ['repurchase']
        
    
    def is_rates_product(self, product):
        """ Return if the product is in the rates asset class. """
        
        product = self.get_short_code(product)
        
        return product in ['IRS', 'OIS', 'FRA', 'CFL', 'SWP', 'ZCIS', 'BSW', 'XBS', 'XIRS']
    
    def is_credit_product(self, product):
        """ Return if the product is in the credit asset class. """
        
        product = self.get_short_code(product)
        
        return product in ['CDS', 'CIX', 'CMX', 'CMS', 'OTCS', 'OTC', 'CIXSWP']

    def is_commodity_product(self, product):
        """ Return if the product is in the commodity asset class. """
        
        product = self.get_short_code(product)
        
        return product in ['COP', 'CSP', 'CFW', 'CSW']

    def get_asset_class_of_product(self, product):
        """ Return asset class of product. """
        if self.is_rates_product(product):
            return 'RATES'
        if self.is_equity_product(product):
            return 'EQUITY'
        if self.is_credit_product(product):
            return 'CREDIT'
        if self.is_repo_product(product):
            return 'REPO'            
        if product == 'Generic Product':
            return 'RATES'
        raise NotImplementedError('Unsupported product: {p}')

    def get_product_list_from_asset_class(self,ProductList):
        """" Return product from Asset Class"""
        if ProductList == "Class=Rate":
            ProductList = "IRS;OIS;FRA;CFL;SWP;ZCIS;BSW;XBS;XIRS"
        elif ProductList == "Class=Credit":
            ProductList = "CDS;CIX;CMX;CMS;OTCS;OTC;CIXSWP"
        elif ProductList == "Class=Equity":
            ProductList = "ESO;EIO;ESS;EIS;IDS;SDS;IVS;SVS;SVO;IVO;DVS"
        elif ProductList == "Class=Repo":
            ProductList = "repurchase"            
        elif ProductList == "Class=Commodity":
            ProductList = "COP;CSP;CFW;CSW"
        else:
            raise Exception(
                'Invalid Entry of class. Expected: Class=Rate/Equity/Credit/Repo/Commodity Actual: {ProductList}'.format(
                    ProductList=ProductList))
        return ProductList